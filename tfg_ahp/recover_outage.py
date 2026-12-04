"""Reconcile a bounded AHP mark outage without reconstructing any execution."""
from __future__ import annotations

import argparse
import copy
import json
import math
import os
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
import sys
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from market_data.consume import canonical
from market_data.revisions import load_effective
from tfg_ahp.forward import _ensure_state, mark_close, recovery_exit, reviewed_recovery_actions

SCHEMA = "midas.ahp_outage_exit.v1"
MAX_MISSED_SESSIONS = 10


def reconcile(state, config, snapshots, reviews, now, *, calendar=None):
    """Return a new ledger; no orders or fills are generated during recovery.

    Past closes are recovered marks, with their actual data-availability and
    recording timestamps. A stop calculated from these marks is a finding,
    not an assertion that the stop was observed at the historical close.
    """
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("Timezone-aware recovery time required")
    now = now.astimezone(timezone.utc)
    _ensure_state(state, config)
    book = state.get("forward_book")
    if not isinstance(book, dict) or book.get("status") != "open" or not book.get("positions"):
        raise ValueError("Recovery requires an open AHP forward book")
    try:
        cash, prior_nav = float(book["cash"]), float(book["nav_before"])
        quantities = [float(pos["quantity"]) for pos in book["positions"].values()]
        if (not math.isfinite(cash) or cash < 0 or not math.isfinite(prior_nav) or prior_nav <= 0 or
                any(not math.isfinite(qty) or qty <= 0 for qty in quantities)):
            raise ValueError
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise ValueError("Invalid AHP cash, initial NAV or held quantity") from exc
    last = book.get("last_mark_session")
    if not isinstance(last, str):
        raise ValueError("Missing prior mark session")
    marks, operations = book.get("equity_marks"), book.get("operations")
    if (not isinstance(marks, list) or not isinstance(operations, list) or
            (marks and (not isinstance(marks[-1], dict) or marks[-1].get("date") != last))):
        raise ValueError("Later operations or inconsistent prior marks require separate review")
    try:
        last_day = datetime.fromisoformat(last).date()
        if (any(datetime.fromisoformat(op["date"]).date() > last_day for op in operations) or
                any(datetime.fromisoformat(pos["entry_date"]).date() > last_day
                    for pos in book["positions"].values())):
            raise ValueError
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        raise ValueError("Later operations or inconsistent prior marks require separate review") from exc
    if calendar is None:
        import pandas_market_calendars as mcal
        calendar = mcal.get_calendar("XNYS").schedule(
            start_date=last, end_date=(now + timedelta(days=14)).date())
    rows = [(str(day.date()), row["market_open"].to_pydatetime(),
             row["market_close"].to_pydatetime()) for day, row in calendar.iterrows()]
    dates = [d for d, _, _ in rows]
    if last not in dates:
        raise ValueError("Prior mark is not an XNYS session")
    completed = [(d, op, cl) for d, op, cl in rows
                 if d > last and now >= cl + timedelta(minutes=90)]
    pending = book.get("recovery_exit_pending")
    if pending is not None:
        if not isinstance(pending, dict) or recovery_exit(book, pending.get("earliest_session")) is None:
            raise ValueError("Existing outage decision is malformed")
        if len(completed) > 1:
            raise ValueError("Existing outage decision has further missing marks")
        return copy.deepcopy(state), {"status": "recovery_exit_already_pending", "fills": 0}
    if book.get("stop_due"):
        raise ValueError("An existing stop decision must not be rewritten")
    if not completed:
        return copy.deepcopy(state), {"status": "no_outage_gap"}
    last_completed_idx = dates.index(completed[-1][0])
    if last_completed_idx + 1 >= len(rows):
        raise ValueError("Next exchange opening is unavailable")
    # A single close still inside its ordinary next-open window belongs to the
    # normal daily marker. Once that opening has passed it is an outage too.
    if len(completed) == 1 and now < rows[last_completed_idx + 1][1]:
        return copy.deepcopy(state), {"status": "no_outage_gap"}
    if len(completed) > MAX_MISSED_SESSIONS:
        raise ValueError("AHP outage exceeds bounded recovery")
    future = [(d, op) for d, op, _ in rows if op > now]
    if not future:
        raise ValueError("Next exchange opening is unavailable")
    result = copy.deepcopy(state)
    findings, recovered = [], []
    previous_exit = book.get("unresolved_exit")
    if previous_exit is not None:
        if (not isinstance(previous_exit, dict) or not isinstance(previous_exit.get("date"), str) or
                previous_exit["date"] > last):
            raise ValueError("Invalid previously recorded unresolved exit")
        findings.append({"session": previous_exit["date"], "kind": "previously_recorded_unresolved_exit",
                         "reason": previous_exit.get("reason")})
    previous = last
    stamp = now.isoformat()
    for day, _, closing in completed:
        source = load_effective(snapshots, day)
        captured = datetime.fromisoformat(source["last_captured_at_utc"].replace("Z", "+00:00"))
        base_captured = datetime.fromisoformat(source["base"]["captured_at_utc"].replace("Z", "+00:00"))
        if (captured.tzinfo is None or base_captured.tzinfo is None or captured > now or
                base_captured < closing + timedelta(minutes=90)):
            raise ValueError("Historical source was not available at recovery time")
        positions = result["forward_book"]["positions"]
        bars, identity = canonical(day, positions, snapshots)
        if identity["missing"] or identity["independent_symbols"] or set(bars) != set(positions):
            raise ValueError("Missing exact held marks during outage")
        actions = reviewed_recovery_actions(bars, day, reviews, now)
        before_ops = len(result["forward_book"]["operations"])
        # A recovered Friday close may flag a missed exit; no liquidation is made.
        idx = dates.index(day)
        week_end = idx + 1 < len(dates) and datetime.fromisoformat(day).isocalendar()[:2] != datetime.fromisoformat(dates[idx + 1]).isocalendar()[:2]
        result, changed = mark_close(result, config, day, previous, bars,
                                     week_end=week_end, evidence=identity)
        if not changed:
            raise ValueError("Expected an AHP mark")
        current = result["forward_book"]
        mark = current["equity_marks"][-1]
        mark.update(recovered_at_utc=stamp, source_available_at_utc=captured.isoformat(),
                    valuation_kind="late_recovered_mark_no_execution", corporate_action_reviews=actions)
        for event in current["operations"][before_ops:]:
            event.update(recorded_at_utc=stamp, recovery_source="verified_historical_action")
        unresolved = current.get("unresolved_exit")
        if current.get("stop_due") or (isinstance(unresolved, dict) and unresolved.get("date") == day):
            findings.append({"session": day, "return_pct": mark["return_pct"],
                             "source_available_at_utc": captured.isoformat(),
                             "source_sha256": identity["effective_sha256"],
                             "kind": "historical_threshold_or_unobserved_week_end"})
        # This stop was just computed from late data; it was not observed on
        # that date. Retain the finding, not a fictional live stop decision.
        current["stop_due"] = False
        current["stop_observed_date"] = None
        recovered.append(day)
        previous = day
    report = {"status": "outage_marks_reconciled", "recovered_sessions": recovered,
              "historical_findings": findings, "fills": 0}
    if findings:
        decision_day = now.astimezone(ZoneInfo("America/New_York")).date().isoformat()
        result["forward_book"]["recovery_exit_pending"] = {
            "schema": SCHEMA, "decided_at_utc": stamp, "decision_session": decision_day,
            "earliest_session": future[0][0], "basis": "unobserved_outage_risk_exit",
            "recovered_sessions": recovered, "historical_findings": findings,
            "note": "Historical stop/weekly exit was not asserted as an observed execution.",
        }
        report.update(status="outage_marks_reconciled_exit_pending", earliest_session=future[0][0])
    return result, report


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--phase", required=True, choices=("check", "recover"))
    p.add_argument("--state", type=Path, default=ROOT / "tfg_state/ledger.json")
    args = p.parse_args()
    config = json.loads((ROOT / "tfg_ahp/config.json").read_text())
    reviews = json.loads((ROOT / "market_data/corporate_action_reviews.json").read_text())
    state = json.loads(args.state.read_text())
    try:
        result, report = reconcile(state, config, ROOT / "market_data/snapshots", reviews,
                                   datetime.now(timezone.utc))
        if args.phase == "recover" and result != state:
            with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=args.state.parent, delete=False) as f:
                json.dump(result, f, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False)
                f.write("\n")
                name = f.name
            os.replace(name, args.state)
        print(json.dumps(report, sort_keys=True))
    except (ValueError, KeyError, OSError, TypeError) as exc:
        print("AHP OUTAGE RECOVERY ERROR: " + repr(exc))
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
