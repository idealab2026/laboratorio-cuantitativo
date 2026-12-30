"""Expose public paper source quality separately from consumer/runtime results."""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from market_data.health import inspect_source

LEDGERS = {"classic_sp500": "classic_sp500_state/ledger.json",
           "buy_the_dip_strategy": "buy_the_dip_state/ledger.json",
           "capital_cycle": "capital_cycle_state/ledger.json",
           "weekly_ml_daily": "weekly_ml_daily_state/ledger.json",
           "timesfm_daily": "timesfm_state/ledger.json",
           "timesfm_one_day": "timesfm_daily_state/ledger.json"}


def summarize(root, session, outcomes, *, now=None):
    now = now or datetime.now(timezone.utc)
    result = inspect_source(root / "market_data/snapshots", session, now=now)
    result["checked_at_utc"] = now.isoformat()
    result["consumers"] = {}
    for name, relative in LEDGERS.items():
        status = outcomes.get("consume-" + name, {}).get("result", "not_observed")
        info = {"workflow_outcome": status, "updated_books": None, "paused_books": None,
                "ledger_status": "unavailable"}
        try:
            state = json.loads((root / relative).read_text())
            books = state.get("books", state.get("strategies"))
            if books is None:
                books = {name: state}
            if name == "classic_sp500":
                from classic_sp500.ichimoku import before_first_close
                books = {k: b for k, b in books.items() if not before_first_close(
                    k, b, state.get("last_session"), state.get("initial_capital"))}
            dates = {key: (book.get("equity") or [{}])[-1].get("date", state.get("last_session"))
                     for key, book in books.items()}
            paused = [key for key, book in books.items()
                      if book.get("paused_missing_quotes") or dates[key] != session]
            info.update(updated_books=len(books) - len(paused), paused_books=len(paused),
                        paused_book_ids=sorted(paused), ledger_status="observed",
                        valuation_sessions=dates)
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            pass
        result["consumers"][name] = info
    return result


def refresh_observed(root, prior, *, now=None, run_id=None):
    """Refresh the same session's source/ledger facts, not historical CI outcomes."""
    if prior.get("schema") != "midas.xnys_source_health.v1":
        raise ValueError("Invalid previous source health schema")
    day = prior["expected_session"]
    previous_consumers = prior["consumers"]
    outcomes = {"consume-" + name: {"result": info["workflow_outcome"]}
                for name, info in previous_consumers.items()}
    result = summarize(root, day, outcomes, now=now)
    if result["status"] != "snapshot_verified":
        raise ValueError("Cannot refresh a rejected or absent common snapshot")
    fields = ("status", "effective_sha256", "view_sha256", "coverage", "missing_symbols", "missing_classification", "consumers")
    if all(result.get(k) == prior.get(k) for k in fields):
        return prior
    # Retain the identity and outcome of the original capture/consumer run.
    # A successful late mark does not transform a failed workflow into success.
    result["run_id"] = prior.get("run_id")
    result["trigger_event"] = prior.get("trigger_event")
    result["pipeline_checked_at_utc"] = prior.get("pipeline_checked_at_utc",
                                                  prior.get("checked_at_utc"))
    result["reconciled_at_utc"] = result["checked_at_utc"]
    result["recovery_run_id"] = run_id
    for key in ("prior_source_observation", "prior_pipeline_source_status", "quarantined_base_sha256",
                "quarantined_effective_sha256", "reconciliation_reason"):
        if key in prior:
            result[key] = prior[key]
    return result


def main():
    if sys.argv[1:] == ["--refresh-observed"]:
        path = ROOT / "market_data/source_health.json"
        prior = json.loads(path.read_text())
        result = refresh_observed(ROOT, prior, run_id=os.environ.get("GITHUB_RUN_ID"))
        if result != prior:
            path.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
        print(json.dumps(result, sort_keys=True))
        return
    if sys.argv[1:]:
        raise ValueError("Unknown source health argument")
    result = summarize(ROOT, os.environ["COMMON_SESSION"], json.loads(os.environ["COMMON_RESULTS"]))
    result["run_id"] = os.environ.get("GITHUB_RUN_ID")
    result["trigger_event"] = os.environ.get("GITHUB_EVENT_NAME")
    path = ROOT / "market_data/source_health.json"
    path.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
