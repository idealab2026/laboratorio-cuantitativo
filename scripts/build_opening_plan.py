"""Read-only NYSE opening plans reconstructed from pre-opening Git trees."""
from datetime import date as calendar_date, timedelta
from functools import lru_cache
import json
import subprocess
import sys
from zoneinfo import ZoneInfo

from build_operations_audit import ROOT, date, pending_signals, signal_book, source_book, source_for

# Audit packaging invokes this module as 'python scripts/build_operations_audit.py':
# sys.path then contains only scripts/, while the shared claim verifier imports
# classic_sp500 from the fixed repository root. Add that trusted root once.
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# These engines consume a pending order on the next XNYS session, even
# when its ledger only stores signal_date. Archived weekly engines are excluded.
NEXT_OPEN = {*range(10, 28), 40, 41, 42, 43, 57, 68}
LEGACY = set(range(28, 37))


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf8")


def plan_track(slot, book, target, previous):
    if not isinstance(book, dict) or (slot in ("IL-057", "IL-068") and not book.get("equity")):
        return {"status": "unavailable", "session": None, "orders": [], "holdings": [], "undated": 0}
    history = book.get("equity") or []
    last = date(history[-1].get("date")) if history else date(book.get("last_session"))
    code = int(slot[3:])
    if code == 40 and book.get("pending_exit"):
        # A missing Friday exit does NOT authorize a new buy or a fictitious
        # Friday fill. This dated, verified-close book may only unwind held
        # positions at a later actual preclose observation, one by one.
        pending_exit = book["pending_exit"]
        holdings = sorted(book.get("positions", {}))
        due = (isinstance(pending_exit, dict) and
               pending_exit.get("execution_policy") == "next_verified_preclose_exit_only"
               and isinstance(pending_exit.get("from_session"), str)
               and pending_exit["from_session"] < target
               and last == previous and bool(holdings)
               and not book.get("pending"))
        return {"status": "recorded" if due else "paused",
                "session": last, "orders": [], "holdings": holdings,
                "exit_only_due": bool(due), "undated": 0}
    if code == 37:
        # AHP closes its signal on Friday and enters the following XNYS
        # opening. During the week, its official incremental book supplies
        # the verified prior close for next-open portfolio stop orders.
        forward = book.get("forward_book")
        if isinstance(forward, dict):
            if forward.get("status") != "open":
                return {"status": "recorded" if forward.get("status") == "closed" else "paused",
                        "session": previous, "orders": [], "holdings": [], "undated": 0}
            holdings = sorted(forward.get("positions", {}))
            latest = forward.get("last_mark_session")
            if forward.get("recovery_exit_pending") is not None:
                from tfg_ahp.forward import recovery_exit
                recovery = recovery_exit(forward, target)
                eligible = latest == previous and bool(holdings) and recovery is not None
                orders = ([{"ticker": t, "action": "sell",
                            "decision_session": recovery["decision_session"],
                            "target_session": target, "target_weight": 0,
                            "limit_price": None,
                            "recovery_decided_at_utc": recovery["decided_at_utc"]}
                           for t in holdings] if eligible else [])
                return {"status": "recorded" if eligible else "stale", "session": latest,
                        "orders": orders, "holdings": holdings, "undated": 0,
                        "recovery_exit_pending": recovery if eligible else None}
            eligible = latest == previous and not forward.get("unresolved_exit")
            orders = ([{"ticker": t, "action": "sell", "decision_session": previous,
                        "target_session": target, "target_weight": 0,
                        "limit_price": None}
                       for t in holdings] if eligible and forward.get("stop_due") else [])
            return {"status": "recorded" if eligible else "stale",
                    "session": latest, "orders": orders, "holdings": holdings,
                    "undated": 0}
        signal = book.get("pending_signal")
        decision = signal.get("asof") if isinstance(signal, dict) else None
        eligible = (decision == previous and decision >= "2026-11-13"
                    and book.get("last_signal_session") == decision)
        selections = signal.get("selections", []) if isinstance(signal, dict) else []
        orders = ([{"ticker": x["ticker"], "action": "buy",
                    "decision_session": decision, "target_session": target,
                    "target_weight": float(x["weight"]), "limit_price": None}
                   for x in selections] if eligible else [])
        return {"status": "recorded" if eligible else "stale",
                "session": decision, "orders": orders, "holdings": [], "undated": 0}
    if code == 44:
        # Original genetic diary stores pending buy parameters without dates.
        # Its last_session is the only valid decision timestamp. No guessing.
        source_day = book.get("last_session")
        pending = book.get("pending", {})
        buys = pending.get("buys", {}) if isinstance(pending, dict) else {}
        sells = pending.get("sells", []) if isinstance(pending, dict) else []
        holdings = sorted(book.get("positions", {}))
        # Recovering yesterday's NAV cannot reopen a session already frozen.
        if "outage_control" in book:
            control = book["outage_control"]
            first = control.get("first_trading_session") if isinstance(control, dict) else None
            try:
                allowed = calendar_date.fromisoformat(first).isoformat() == first and target >= first
            except (TypeError, ValueError):
                allowed = False
            if not allowed:
                return {"status": "paused", "session": source_day, "orders": [],
                        "holdings": holdings, "undated": 0}
        valid = (source_day == previous and isinstance(buys, dict)
                 and isinstance(sells, list)
                 and not (set(buys) & set(sells))
                 and all(t in book.get("positions", {}) for t in sells)
                 and not book.get("paused_missing_quotes"))
        orders = []
        if valid:
            for ticker, order in sorted(buys.items()):
                if not isinstance(order, dict) or "weight" not in order:
                    return {"status":"paused", "session":source_day, "orders":[],
                            "holdings":holdings, "undated":0}
                orders.append({"ticker":ticker, "action":"buy",
                               "decision_session":source_day,"target_session":target,
                               "target_weight":order["weight"], "limit_price":None,
                               "funding":"conditional_on_sales" if sells else "available_at_execution"})
            for ticker in sorted(sells):
                orders.append({"ticker":ticker, "action":"sell",
                               "decision_session":source_day,"target_session":target,
                               "target_weight":0.0,"limit_price":None})
        return {"status":"recorded" if valid else "stale",
                "session":source_day, "orders":orders,
                "holdings":holdings, "undated":0}
    if code in (10, 12, 13, 15, 17, 57, 68):
        # A current NAV alone does not make either classical book executable.
        # Mirror its existing settlement gate before advertising readiness.
        from classic_forward_settlement import classic_claims_allow_forward
        holdings = sorted(book.get("positions") or {})
        outage = book.get("outage_control")
        boundary = outage.get("first_trading_session") if isinstance(outage, dict) else None
        safe_boundary = (not outage or (
            isinstance(boundary, str) and date(boundary) == boundary
            and target >= boundary))
        permitted_claim = classic_claims_allow_forward(slot, book, previous)
        if (book.get("paused_missing_quotes") or last != previous
                or not safe_boundary or not permitted_claim):
            return {"status": "paused" if last == previous else "stale",
                    "session": last, "orders": [], "holdings": holdings,
                    "undated": 0}
    if slot == "IL-068" and book.get("pending"):
        from classic_sp500.ichimoku import weekly_window
        if book.get("last_signal_session") != previous or not weekly_window(previous):
            return {"status": "stale", "session": last, "orders": [],
                    "holdings": sorted(book.get("positions") or {}), "undated": 0}
    rows = pending_signals(book)
    orders, holdings, undated = [], [], 0
    for row in rows:
        if row["action"] == "hold":
            holdings.append(row["ticker"])
            continue
        if code in LEGACY:
            continue
        decision, execution = row["decision_session"], row["target_session"]
        if decision and decision >= target:
            continue
        if execution is None and code in NEXT_OPEN and decision == previous:
            execution = target
        if execution == target and decision:
            orders.append({**row, "target_session": execution})
        elif execution is None:
            undated += 1
    status = ("archived" if code in LEGACY else "paused" if book.get("paused_missing_quotes")
              else "recorded" if last == previous else "stale")
    result = {"status": status, "session": last, "orders": orders, "holdings": holdings, "undated": undated}
    pause = book.get("paused_missing_quotes")
    if (code in range(19, 28) and status == "paused" and last == previous
            and isinstance(pause, dict) and pause.get("reason") == "unobserved_weekly_exit"
            and isinstance(pause.get("date"), str)
            and date(pause["date"]) == pause["date"] and pause["date"] < target
            and isinstance(pause.get("missed_exit_sessions"), list)
            and bool(pause["missed_exit_sessions"])
            and all(isinstance(day, str) and date(day) == day and day <= pause["date"]
                    for day in pause["missed_exit_sessions"])
            and holdings and not orders and not book.get("pending")):
        result["recovery_exit_due"] = True
    return result


def explain_inactive_plan(slot, book, track, target, previous, week_close):
    """Explain a documented absence in the UI only. Never change eligibility."""
    if not isinstance(book, dict) or track["orders"] or book.get("paused_missing_quotes"):
        return
    if slot == "IL-037" and week_close and not track["holdings"]:
        decision = book.get("pending_signal")
        if (isinstance(decision, dict) and decision.get("asof") == week_close
                and book.get("last_signal_session") == week_close == track["session"]
                and decision.get("status") in {"insufficient_technical_candidates", "insufficient_stage2_candidates"}
                and decision.get("selections") == [] and book.get("forward_book") is None
                and not book.get("positions") and not book.get("pending")
                and any(r.get("date") == week_close and r.get("decision_recorded") is True
                        for r in book.get("equity", []))):
            track["inactivity"] = "weekly_no_selection"
    if slot == "IL-044" and track["status"] == "paused" and track["session"] == previous:
        control = book.get("outage_control")
        first = control.get("first_trading_session") if isinstance(control, dict) else None
        if (isinstance(first, str) and first > target
                and control.get("policy") == "retain_holdings_no_outage_fills_resume_at_future_open"
                and book.get("pending") == {"buys": {}, "sells": []}):
            try:
                if calendar_date.fromisoformat(first).isoformat() == first:
                    track["inactive_until"] = first
            except ValueError:
                return


def plan_at(commit, target, previous, *, display_week_close=None, blocked=None):
    @lru_cache(maxsize=None)
    def read(path):
        result = git("show", f"{commit}:{path}")
        return (json.loads(result.stdout), None) if result.returncode == 0 else (None, None)

    registry, _ = read("data/original-track-map.json")
    dashboard, _ = read("strategy_state/dashboard.json")
    if not registry or not dashboard:
        return {}
    tracks = {}
    for original in dashboard["tracks"]:
        source_id = original["id"]
        slot = registry.get(source_id)
        if not slot or not (10 <= int(slot[3:]) <= 44 or slot in ("IL-057", "IL-068")):
            continue
        # Historical exports stay strict. Only the live clock can quarantine a
        # single broken data source, preserving the original Git snapshot.
        if blocked is not None and (slot in blocked or 28 <= int(slot[3:]) <= 36):
            continue
        try:
            filename, key = source_for(source_id)
            doc, _ = read(filename) if filename else (None, None)
            book, _, _ = signal_book(source_id, source_book(doc, filename, key) if filename else None,
                                     filename, doc, read_source=read)
            tracks[slot] = plan_track(slot, book, target, previous)
            if display_week_close:
                explain_inactive_plan(slot, book, tracks[slot], target, previous, display_week_close)
        except Exception as exc:
            if blocked is None:
                raise
            from clock_guard import block
            block(blocked, [slot], "plan_failed", exc)
    return tracks


def opening_plans(now):
    import pandas_market_calendars as calendars

    local = now.astimezone(ZoneInfo("America/New_York")).date()
    schedule = calendars.get_calendar("XNYS").schedule(
        start_date=local - timedelta(days=24), end_date=local + timedelta(days=10))
    days = [(index.date().isoformat(), row["market_open"].to_pydatetime())
            for index, row in schedule.iterrows()]
    pivot = next(i for i, (day, _) in enumerate(days) if day > local.isoformat())
    plans = {}
    for i in range(max(1, pivot - 5), pivot + 1):
        day, opens_at = days[i]
        previous = days[i - 1][0]
        cutoff = min(now, opens_at - timedelta(seconds=1))
        commit = git("rev-list", "-1", "--first-parent", f"--before={cutoff.isoformat()}", "HEAD")
        commit.check_returncode()
        sha = commit.stdout.strip()
        if not sha:
            continue
        # Last actual XNYS close of the preceding week, including holiday weeks.
        target = calendar_date.fromisoformat(day)
        monday = target - timedelta(days=target.weekday())
        week_close = next((d for d, _ in reversed(days[:i])
                           if (monday - timedelta(days=7)).isoformat() <= d < monday.isoformat()), None)
        plans[day] = {"opens_at": opens_at.isoformat(), "previous_session": previous,
                      "source_commit": sha, "tracks": plan_at(sha, day, previous, display_week_close=week_close)}
    return plans
