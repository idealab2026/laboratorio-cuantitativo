"""Prospective common XNYS daily OHLC capture; never executes orders or backfills."""
from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from market_data.snapshot import (make_snapshot, normalize_bar, provider_symbol,
                                  write_immutable, load_snapshot, snapshot_path)  # noqa: E402
from timesfm_strategy.run import _download, _last_row, calendar, load_universe  # noqa: E402
from market_data.revisions import append_missing, load_effective

UNIVERSE = "weekly_ml/universe_sp500_2026-09-29.csv"
SNAPSHOTS = ROOT / "market_data" / "snapshots"
MAX_RETRIES = 18
# Recovery runs after the immutable capture. A frozen universe can contain
# delisted symbols; those must not exhaust the budget before a live holding
# later in alphabetical order gets its isolated provider retry.
MAX_RECOVERY_RETRIES = 48


def extract(frame, session: str, ticker: str) -> dict:
    """Use one exact-date RAW provider row, not adjusted/forward-filled closes."""
    row = _last_row(frame, session, ticker)
    return {
        "date": session, "open": row.get("Open"), "high": row.get("High"),
        "low": row.get("Low"), "close": row.get("Close"),
        "volume": row.get("Volume"),
        "dividend": row.get("Dividends", 0),
        "split": row.get("Stock Splits", 0),
    }


def collect(session: str, symbols: list[str], *,
            downloader=_download, attempts: int = MAX_RETRIES,
            include_benchmark=True) -> tuple[dict, dict]:
    requested = sorted(set(symbols) | ({"SPY"} if include_benchmark else set()))
    translate = {symbol: provider_symbol(symbol, session) for symbol in requested}
    provider_names = sorted(set(translate.values()))
    start = (datetime.fromisoformat(session) - timedelta(days=6)).date().isoformat()
    end = (datetime.fromisoformat(session) + timedelta(days=1)).date().isoformat()
    panel = downloader(provider_names, start, end, allow_missing=True)
    found, missing = {}, {}

    for symbol in requested:
        source = translate[symbol]
        try:
            normalized = normalize_bar(extract(panel[source], session, source), session, source)
            found[symbol] = {k: v for k, v in normalized.items() if k != "provider_symbol"}
        except (ValueError, KeyError, TypeError) as exc:
            missing[symbol] = type(exc).__name__ + ": " + str(exc)[:120]

    # Do not permit a bad Yahoo batch to suppress unaffected instruments.
    # Recover missing provider tickers individually with a fixed cap; no stale
    # closes, cross-ticker substitutions, fake bars or unbounded Yahoo traffic.
    attempted = 0
    for source in sorted({translate[s] for s in missing}):
        if attempted >= attempts:
            break
        attempted += 1
        try:
            recovered = downloader([source], start, end, allow_missing=True)
            normalized = normalize_bar(extract(recovered[source], session, source), session, source)
            value = {k: v for k, v in normalized.items() if k != "provider_symbol"}
            for symbol in requested:
                if translate[symbol] == source and symbol in missing:
                    found[symbol] = value.copy()
                    del missing[symbol]
        except (ValueError, KeyError, TypeError) as exc:
            for symbol in requested:
                if translate[symbol] == source and symbol in missing:
                    missing[symbol] = "isolated_retry_" + type(exc).__name__
    return found, missing


def run():
    when = calendar()
    if when is None:
        return {"status": "session_not_eligible"}
    return capture_dated_close(*when[:3])


def capture_dated_close(session, previous, next_session):
    symbols = load_universe(UNIVERSE)
    if len(symbols) != 503:
        raise ValueError("Frozen 503-symbol universe changed")
    existing_path = snapshot_path(SNAPSHOTS, session)
    if existing_path.exists():
        # A retry consumes the original bytes, including original missing bars.
        # Genuine recovery/revisions require a separate provenance-bearing file.
        existing = load_snapshot(existing_path, session=session)
        if set(existing["requested_symbols"]) != set(symbols) | {"SPY"}:
            raise ValueError("Existing snapshot differs from frozen universe")
        return {"status": "snapshot_already_exists", "session": session,
                "path": str(existing_path.relative_to(ROOT)),
                "sha256": existing["sha256"],
                "observed": existing["coverage"]["observed"],
                "missing_count": len(existing["missing"]),
                "missing_symbols": sorted(existing["missing"]),
                "frozen_coverage": existing["coverage"]["frozen_constituents_observed"],
                "previous_session": previous, "next_session": next_session}
    found, missing = collect(session, symbols)
    # Do not persist a misleading canonical snapshot during major outages.
    count = sum(symbol in found for symbol in symbols)
    if count < math.ceil(len(symbols) * 0.90):
        raise ValueError("Provider outage: too few dated constituent OHLC " +
                         str(count) + "/503; no snapshot committed")
    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    snapshot = make_snapshot(session, symbols, found, missing,
                             captured_at_utc=timestamp)
    path, created = write_immutable(SNAPSHOTS, snapshot)
    return {"status": "snapshot_written" if created else "snapshot_already_exists",
            "session": session, "path": str(path.relative_to(ROOT)),
            "sha256": load_snapshot(path, session=session)["sha256"], "observed": len(found),
            "missing_count": len(missing),
            "missing_symbols": sorted(missing), "frozen_coverage": count,
            "previous_session": previous, "next_session": next_session}


def missed_close_context(now=None):
    """Only the immediately preceding XNYS close after its next open.

    This context is for immutable DATA recovery, not for order settlement or
    signal generation. Never change the actual capture timestamp.
    """
    import pandas_market_calendars as calendars
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise ValueError("Timezone-aware recovery time required")
    schedule = calendars.get_calendar("XNYS").schedule(
        start_date=(now - timedelta(days=14)).date(),
        end_date=(now + timedelta(days=2)).date())
    opened = [i for i, (_, row) in enumerate(schedule.iterrows())
              if row["market_open"].to_pydatetime() <= now]
    if not opened or opened[-1] < 2:
        return None
    i = opened[-1]
    row = schedule.iloc[i]
    if now >= row["market_close"].to_pydatetime() + timedelta(minutes=90):
        return None
    days = [str(x.date()) for x in schedule.index]
    return days[i-1], days[i-2], days[i]


def capture_missed_close():
    context = missed_close_context()
    if context is None:
        return {"status": "missed_close_not_eligible"}
    result = capture_dated_close(*context)
    result["scope"] = "late_source_recovery_only_no_historical_orders"
    return result


def recover_missing(session=None):
    if session is None:
        when = calendar()
        if when is None:
            return {"status": "session_not_eligible"}
        session = when[0]
    effective = load_effective(SNAPSHOTS, session)
    missing = sorted(set(effective["missing"]) - set(effective["unavailable_symbols"]))
    if not missing:
        return {"status": "no_missing_bars", "session": session}
    found, failures = collect(session, missing, include_benchmark=False,
                              attempts=MAX_RECOVERY_RETRIES)
    # Independent chart receipts recover only missing observations. Invalid daily
    # ranges need a complete regular tape with matching RAW opening/closing anchors.
    from market_data.verified_chart import fetch_verified_bar, fetch_verified_close
    from market_data.close_marks import append_marks, load_marks
    raw_daily = {}
    existing_closes, _, _ = load_marks(SNAPSHOTS, session, raw_daily=raw_daily)
    evidence = {}
    for symbol in sorted(failures)[:MAX_RECOVERY_RETRIES]:
        try:
            bar, receipt = fetch_verified_bar(symbol, session, archived_daily=raw_daily.get(symbol))
            found[symbol] = {k:v for k,v in bar.items() if k != "provider_symbol"}
            evidence[symbol] = receipt
            failures.pop(symbol, None)
        except Exception as exc:
            failures[symbol] = "verified_chart_rejected_" + type(exc).__name__
    # Passive buy-and-hold NAV needs only a cross-checked dated close. These
    # records stay separate and can never provide an opening fill or stop range.
    for symbol in set(found) & set(existing_closes):
        if found[symbol]["close"] != existing_closes[symbol]["close"]:
            del found[symbol]
            failures[symbol] = "conflicting_verified_close"
    passive_held = set()
    config_path = ROOT / "classic_sp500/config.json"
    ledger_path = ROOT / "classic_sp500_state/ledger.json"
    if config_path.exists() and ledger_path.exists():
        cfg = json.loads(config_path.read_text())
        ledger = json.loads(ledger_path.read_text())
        for name, book in ledger.get("books", {}).items():
            if cfg.get("strategies", {}).get(name, {}).get("kind") == "equal_weight_hold":
                passive_held.update(book.get("positions", {}))
    closes, close_evidence = {}, {}
    for symbol in sorted(set(failures) & passive_held - set(existing_closes)):
        try:
            mark, receipt = fetch_verified_close(symbol, session)
            closes[symbol], close_evidence[symbol] = mark, receipt
        except Exception:
            pass  # Absent/conflicting closing evidence remains blocked.
    if closes:
        append_marks(SNAPSHOTS, session, closes, close_evidence,
                     captured_at_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    review = sorted(s for s, r in found.items() if r["dividend"] or r["split"])
    found = {s: r for s, r in found.items() if s not in review}
    if not found:
        return {"status": "passive_close_marks_written" if closes else "missing_bars_not_recovered", "session": session,
                "passive_closes": sorted(closes),
                "missing_symbols": missing, "corporate_review_required": review}
    path, record = append_missing(SNAPSHOTS, session, found,
                                 captured_at_utc=datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                 observation_evidence={s:e for s,e in evidence.items() if s in found})
    return {"status": "missing_revision_written", "session": session,
            "sha256": record["sha256"], "parent_sha256": record["parent_sha256"],
            "path": str(path.relative_to(ROOT)), "recovered": sorted(found),
            "corporate_review_required": review, "still_missing": sorted(failures),
            "passive_closes": sorted(closes)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=("check", "capture", "recover",
                                            "capture-missed-close", "recover-missed-close"),
                        default="check")
    args = parser.parse_args()
    try:
        if args.phase == "check":
            symbols = load_universe(UNIVERSE)
            if len(symbols) != 503 or len(set(symbols)) != 503:
                raise ValueError("Unusable frozen universe")
            print(json.dumps({"status": "valid", "frozen_universe": 503}))
            return 0
        if args.phase == "capture-missed-close":
            result = capture_missed_close()
        elif args.phase == "recover-missed-close":
            context = missed_close_context()
            result = recover_missing(context[0]) if context else {"status": "missed_close_not_eligible"}
        else:
            result = recover_missing() if args.phase == "recover" else run()
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    except Exception as exc:
        print("MIDAS COMMON OHLC ERROR: " + repr(exc))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
