"""Cheap, fail-closed preflight; do not spend time evolving an existing session."""
import argparse
import os
import json
import sys
from datetime import timedelta
from datetime import datetime, timezone
from pathlib import Path
from copy import deepcopy

from forward_portfolio import (FILE_NAME, ensure_before_next_open, latest_completed_session,
                               load, save, mark_inactive_sessions, settle_observed_close)


def session_due(path, session, check_open=ensure_before_next_open):
    if not Path(path).is_file():
        raise RuntimeError("Canonical forward diary missing; refusing to restart")
    state = load(path)
    if state["last_session"] == session:
        return False
    if not state["last_session"] or state["last_session"] > session:
        raise RuntimeError("Canonical diary does not precede the requested session")
    check_open(session)
    require_adjacent_sessions(state["last_session"], session)
    return True


def require_adjacent_sessions(previous, session):
    import pandas_market_calendars as calendars
    schedule = calendars.get_calendar("XNYS").schedule(start_date=previous, end_date=session)
    if [str(day.date()) for day in schedule.index] != [previous, session]:
        raise RuntimeError("Missed or invalid exchange session; reconcile the diary before training")


ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def common_quotes(root, session):
    from market_data.revisions import load_effective
    record = load_effective(Path(root) / "market_data/snapshots", session)
    if "SPY" not in record["bars"]:
        raise ValueError("Missing SPY in the common XNYS close")
    if datetime.fromisoformat(record["last_captured_at_utc"].replace("Z", "+00:00")) > datetime.now(timezone.utc):
        raise ValueError("Common capture is from the future")
    bars = {ticker: {"Open": row["open"], "High": row["high"], "Low": row["low"],
                     "Close": row["close"], "Dividends": row["dividend"],
                     "Stock Splits": row["split"]} for ticker, row in record["bars"].items()}
    return bars, {"session": session, "snapshot_sha256": record["base"]["sha256"],
                  "effective_sha256": record["effective_sha256"]}


def outage_window(last_session, now):
    import pandas_market_calendars as calendars
    schedule = calendars.get_calendar("XNYS").schedule(
        start_date=last_session, end_date=(now + timedelta(days=12)).date())
    closed = [str(day.date()) for day, row in schedule.iterrows()
              if row["market_close"].to_pydatetime() + timedelta(minutes=90) <= now
              and str(day.date()) > last_session]
    future = [str(day.date()) for day, row in schedule.iterrows()
              if row["market_open"].to_pydatetime() > now]
    if not future:
        raise ValueError("Future XNYS opening not verified")
    return closed, future[0]


# The shared clock may freeze the plan from 07:17 New York time. Publish
# training signals before 07:00, with enough runway for the full original GA.
SIGNAL_PUBLICATION_MARGIN = timedelta(minutes=150)
MIN_TRAINING_RUNWAY = timedelta(minutes=120)


def next_opening_after(session):
    import pandas_market_calendars as calendars
    start = datetime.fromisoformat(session).date() + timedelta(days=1)
    schedule = calendars.get_calendar("XNYS").schedule(
        start_date=start, end_date=start + timedelta(days=12))
    if schedule.empty:
        raise ValueError("No verified future XNYS opening")
    return str(schedule.index[0].date()), schedule.iloc[0]["market_open"].to_pydatetime()


def ensure_signal_window(session, *, root=ROOT, now=None):
    clock = now or datetime.now(timezone.utc)
    target, opening = next_opening_after(session)
    deadline = opening - SIGNAL_PUBLICATION_MARGIN
    lock_path = Path(root) / "forward_open_state/global-lock.json"
    if lock_path.is_file():
        lock = json.loads(lock_path.read_text())
        if lock.get("session") == target:
            raise RuntimeError("Next-session opening plan already frozen; no new signals")
    if clock >= deadline:
        raise RuntimeError("Genetic signal deadline passed; no retrospective signals")
    return deadline



def recovered_signal_due(state, session):
    """Only a documented failed-training mark can request a future signal retry."""
    mark = state.get("equity_provenance", {}).get(session, {})
    # A normal inactive close can legitimately produce zero orders. Only an
    # explicit failure of this session's campaign may reopen signal generation.
    failed_inactive = (mark.get("kind") == "inactive_holding_mark_only"
                       and mark.get("signal_status") == "failed"
                       and mark.get("trades_executed") == 0
                       and session in state.get("inactive_sessions", []))
    return (state.get("last_session") == session
            and (mark.get("kind") == "observed_forward_mark_no_new_signals" or failed_inactive)
            and state.get("pending") == {"buys": {}, "sells": []}
            and session not in state.get("recovered_signal_receipts", {}))


def freeze_recovered_close_signals(path, session, buys, sells, stop_pct=None,
                                   target_pct=None, *, root=ROOT, now=None):
    """Freeze future orders without repeating or rewriting an observed close."""
    from forward_portfolio import _freeze_after_inactive_close
    original = load(path)
    if not recovered_signal_due(original, session):
        raise ValueError("Recovered close is not eligible for a signal retry")
    clock = now or datetime.now(timezone.utc)
    ensure_signal_window(session, root=root, now=clock)
    # The marked source must still be the same verified immutable source.
    _, identity = common_quotes(root, session)
    if identity != original["equity_provenance"][session].get("quote_identity"):
        raise ValueError("Recovered close source identity changed")
    target, _ = next_opening_after(session)
    updated = _freeze_after_inactive_close(deepcopy(original), buys, sells,
                                           stop_pct, target_pct)
    updated.setdefault("recovered_signal_receipts", {})[session] = {
        "kind": "future_signal_after_recovered_mark", "target_session": target,
        "recorded_at_utc": clock.isoformat(timespec="seconds"),
        "quote_identity": identity}
    # Recheck after source verification, before writing; no historical fills.
    ensure_signal_window(session, root=root, now=now or datetime.now(timezone.utc))
    save(path, updated)
    return updated


def signal_download_end(session, *, now=None):
    """Include the eligible close even when its receipt arrives before UTC midnight."""
    today = (now or datetime.now(timezone.utc)).astimezone(timezone.utc).date()
    day = datetime.strptime(session, "%Y-%m-%d").date()
    if day > today:
        raise ValueError("Signal session cannot be in the future")
    # The daily provider excludes the end date. Preserve the scheduled window.
    return max(today, day + timedelta(days=1)).isoformat()


def automatic_plan(path, *, root=ROOT, now=None):
    if not Path(path).is_file():
        raise ValueError("Canonical diary missing; refusing to restart")
    original = load(path)
    clock = now or datetime.now(timezone.utc)
    sessions, _ = outage_window(original["last_session"], clock)
    retry_signal = not sessions and recovered_signal_due(original, original["last_session"])
    if not sessions and not retry_signal:
        return {"due": False, "recover": False, "session": original["last_session"],
                "reason": "already_valued"}
    day = original["last_session"] if retry_signal else sessions[-1]
    result = {"due": False, "recover": not retry_signal, "session": day}
    if retry_signal:
        result["retry_recovered_signal"] = True
    if sessions and len(sessions) != 1:
        return {**result, "reason": "missed_sessions"}
    try:
        deadline = ensure_signal_window(day, root=root, now=clock)
    except RuntimeError:
        return {**result, "reason": "signal_window_closed"}
    if deadline - clock < MIN_TRAINING_RUNWAY:
        return {**result, "reason": "insufficient_training_runway"}
    return {**result, "due": True, "recover": False,
            "reason": "recovered_close_signal_due" if retry_signal else "training_due"}


def resume_outage(path=None, *, root=ROOT, write=False, now=None, failed_signal_session=None):
    root = Path(root)
    path = Path(path) if path else root / "AGENTE/genetic_invest_agent/registro_historico" / FILE_NAME
    if not path.is_file():
        raise ValueError("Canonical diary missing; recovery cannot restart capital")
    original = load(path)
    clock = now or datetime.now(timezone.utc)
    sessions, first_trading = outage_window(original["last_session"], clock)
    if not sessions:
        return {"status": "already_valued", "written": False,
                "session": original["last_session"]}
    reviews = json.loads((root / "market_data/corporate_action_reviews.json").read_text())
    recorded_at = clock.isoformat(timespec="seconds")
    # Already-observed fills must survive a failed training job. An inactive
    # recovery cannot reconstruct earlier inventory when fills span a gap.
    filled = [t for t in original["trades"] if t.get("session") in sessions]
    if filled:
        if len(sessions) != 1 or any(t.get("execution") != "forward_observed_paper" for t in filled):
            raise ValueError("Recovery with fills across a gap requires audited reconciliation")
        day = sessions[0]
        bars, identity = common_quotes(root, day)
        required = set(original["positions"]) | set(original.get("preopen_inventory", {}).get(day, {}))
        if not required <= set(bars) or any(bars[t]["Dividends"] or bars[t]["Stock Splits"] for t in required):
            raise ValueError("Recovery with observed fills and corporate actions requires review")
        updated = settle_observed_close(original, day, bars, {}, [])
        updated.setdefault("equity_provenance", {})[day] = {
            "kind": "observed_forward_mark_no_new_signals", "quote_identity": identity,
            "recorded_at_utc": recorded_at, "trades_executed": len(filled)}
        updated.setdefault("outage_events", []).append({
            "date": day, "type": "valuation_recovered_no_new_signals",
            "recorded_at_utc": recorded_at, "preserved_observed_fills": len(filled)})
    else:
        updated = mark_inactive_sessions(original, sessions, lambda day: common_quotes(root, day),
            recorded_at=recorded_at, reviews=reviews)
    lock_path = root / "forward_open_state/global-lock.json"
    if lock_path.is_file():
        lock = json.loads(lock_path.read_text())
        if lock.get("session") == first_trading:
            # Never amend a plan already locked before this recovery.
            first_trading, _ = next_opening_after(first_trading)
    if (not filled and sessions == [failed_signal_session]
            and first_trading == next_opening_after(failed_signal_session)[0]):
        updated["equity_provenance"][failed_signal_session]["signal_status"] = "failed"
    updated["outage_control"] = {"previous_last_session": original["last_session"],
        "registered_at_utc": clock.isoformat(timespec="seconds"),
        "first_trading_session": first_trading,
        "policy": "retain_holdings_no_outage_fills_resume_at_future_open"}
    if (updated["trades"] != original["trades"] or updated["initial_capital"] != original["initial_capital"]
            or any(updated["equity_history"][d] != v for d, v in original["equity_history"].items())
            or updated["positions"] != original["positions"]):
        raise ValueError("Inactive recovery changed original portfolio economics or history")
    if write:
        save(path, updated)
    return {"status": "outage_reconciled_no_trades" if write else "verified_outage_recoverable",
            "sessions": sessions, "first_trading_session": first_trading,
            "positions": len(updated["positions"]), "trades_unchanged": True,
            "capital_preserved": True, "written": write,
            "last_nav": updated["equity_history"][updated["last_session"]]}


def check_resume_publication(path=None, *, now=None):
    import pandas_market_calendars as calendars
    path = Path(path) if path else ROOT / "AGENTE/genetic_invest_agent/registro_historico" / FILE_NAME
    state = load(path)
    first = state["outage_control"]["first_trading_session"]
    schedule = calendars.get_calendar("XNYS").schedule(start_date=first, end_date=first)
    clock = now or datetime.now(timezone.utc)
    if len(schedule) != 1 or clock >= schedule.iloc[0]["market_open"].to_pydatetime():
        raise ValueError("Resume publication missed its first prospective opening")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--verify-only", action="store_true")
    parser.add_argument("--resume-check", action="store_true")
    parser.add_argument("--resume-outage", action="store_true")
    parser.add_argument("--check-resume-window", action="store_true")
    parser.add_argument("--automatic-plan", action="store_true")
    parser.add_argument("--check-signal-window", metavar="SESSION")
    args = parser.parse_args()
    if args.verify_only:
        return
    if args.check_signal_window:
        ensure_signal_window(args.check_signal_window)
        return
    if args.automatic_plan:
        plan = automatic_plan(Path(__file__).parent / "registro_historico" / FILE_NAME)
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            for key, value in plan.items():
                output.write(f"{key}={str(value).lower() if isinstance(value, bool) else value}\n")
        print(json.dumps(plan, sort_keys=True))
        return
    if args.check_resume_window:
        check_resume_publication()
        return
    if args.resume_check or args.resume_outage:
        result = resume_outage(write=args.resume_outage,
                               failed_signal_session=os.getenv("MIDAS_FAILED_SIGNAL_SESSION"))
        print(json.dumps(result, sort_keys=True))
        return
    session = latest_completed_session(datetime.now(timezone.utc).date().isoformat())
    due = session_due(Path(__file__).parent / "registro_historico" / FILE_NAME, session)
    with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
        output.write(f"due={str(due).lower()}\nsession={session}\n")
    print(f"Simulated session {session}: {'due' if due else 'already recorded'}")


if __name__ == "__main__":
    main()
