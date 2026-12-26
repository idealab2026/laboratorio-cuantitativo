"""Observed, prospective paper rebalances for the separate GS-inspired cohort.

No broker integration, auction-price claim, retroactive fill or extra provider.
Each book independently needs a frozen decision and every required fresh quote.
"""
from __future__ import annotations

import copy
import math
from datetime import datetime, timedelta
from pathlib import Path

from operational_clock import _quote_valid, timestamp, verify_lock
from native_forward_settlement import _source_at
import gs_quant_paper as gs
from market_data import mktx, cash_rights

ROOT = Path(__file__).resolve().parents[1]
LEDGER = "data/gs-quant-paper.json"
OPEN_WINDOW = timedelta(minutes=30)


def freeze_cohort(state, source, market, now):
    """Freeze independently eligible books and their exact previous closes."""
    gs.validate(state)
    if now.tzinfo is None or now >= market["open"]:
        raise ValueError("GS decisions must be frozen before opening")
    if source["base"]["session"] != market["previous"]:
        raise ValueError("GS source must match the preceding session")
    available = datetime.fromisoformat(source["last_captured_at_utc"].replace("Z", "+00:00"))
    if available > now:
        raise ValueError("GS source was unavailable when frozen")
    import pandas_market_calendars as calendars
    previous_close = calendars.get_calendar("XNYS").schedule(
        start_date=market["previous"], end_date=market["previous"]).iloc[0]["market_close"].to_pydatetime()
    _, previous, target, opening = gs.dates_for(market["previous"])
    if target != market["session"] or opening != market["open"]:
        raise ValueError("GS target does not match the exchange calendar")
    universe = set(source["base"]["requested_symbols"])
    lanes = {}
    for slot, book in state["books"].items():
        lane = {"ready": False, "reason": "no_eligible_decision"}
        pending = book.get("pending")
        try:
            if not isinstance(pending, dict) or book["last_session"] != market["previous"]:
                lanes[slot] = lane
                continue
            if (pending.get("signal_session") != market["previous"] or
                    pending.get("target_session") != market["session"] or
                    pending.get("sha256") != gs.sha({k:v for k,v in pending.items() if k != "sha256"}) or
                    not book["signals"] or book["signals"][-1] != pending):
                raise ValueError("signal_provenance")
            issued = datetime.fromisoformat(pending["issued_at_utc"].replace("Z", "+00:00"))
            if issued.tzinfo is None or not previous_close <= issued <= now < market["open"]:
                raise ValueError("signal_time")
            gs.validate_targets(slot, pending["weights"], universe)
            required, weights, scope = gs.execution_scope(
                slot, book["positions"], pending["weights"], market["session"], market["previous"])
            if scope and not required:
                lanes[slot] = {"ready": False, "reason": "listing_suspended_corporate_action",
                               **scope, "signal_sha256": pending["sha256"]}
                continue
            if not required or not required <= source["bars"].keys():
                raise ValueError("missing_previous_closes")
            refs = {t: source["bars"][t]["close"] for t in sorted(required)}
            lanes[slot] = {"ready": True, "reason": None,
                           **scope, "book_sha256": gs.sha(book), "signal_sha256": pending["sha256"],
                           "required_tickers": sorted(required), "previous_closes": refs,
                           "source_view_sha256": source["view_sha256"]}
        except (ValueError, KeyError, TypeError, OverflowError):
            lanes[slot] = {"ready": False, "reason": "invalid_or_missing_gs_evidence"}
    return lanes


def _read(path):
    import json
    return json.loads((ROOT / path).read_text(encoding="utf8"))


def settle_gs(lock, now, market, quotes, *, read=_read, original=_source_at, omitted=None, only_slots=None):
    """Return canonical paper state and diagnostics; writes belong to the clock."""
    verify_lock(lock, market, now)
    lanes = lock.get("gs_lanes")
    if lanes is None:
        return {}, {}
    if not isinstance(lanes, dict) or set(lanes) != set(gs.NAMES):
        raise ValueError("Invalid GS cohort lock")
    current = read(LEDGER)
    frozen = original(lock["source_commit"], LEDGER)
    gs.validate(current)
    gs.validate(frozen)
    updated = copy.deepcopy(current)
    results = {}
    omitted = omitted or {}
    for slot, lane in lanes.items():
        if only_slots is not None and slot not in only_slots:
            continue
        book, source_book = current["books"][slot], frozen["books"][slot]
        marker = book.get("forward_executions", {}).get(market["session"])
        if marker:
            if marker.get("lock_sha256") != lock["lock_sha256"]:
                raise ValueError("Conflicting GS execution lock")
            results[slot] = {"status": "already_settled", "fills": marker["fills_count"]}
            continue
        if not lane.get("ready"):
            results[slot] = {"status": "not_ready", "fills": 0,
                             **{k:lane[k] for k in ("reason","suspended_symbols") if k in lane}}
            continue
        if slot in omitted:
            results[slot] = {"status": "quote_capacity_blocked", "fills": 0}
            continue
        if not market["open"] <= now <= market["open"] + OPEN_WINDOW:
            results[slot] = {"status": "opening_window_missed", "fills": 0}
            continue
        pending = source_book.get("pending") or {}
        try:
            required, weights, scope = gs.execution_scope(
                slot, source_book["positions"], pending["weights"], market["session"], market["previous"])
        except (ValueError, KeyError, TypeError):
            results[slot] = {"status": "corporate_action_review_required", "fills": 0}
            continue
        if (gs.sha(source_book) != lane.get("book_sha256") or book != source_book or
                pending.get("sha256") != lane.get("signal_sha256") or
                not required or any(lane.get(k) != scope.get(k)
                    for k in ("suspended_symbols", "reserved_claims", "excluded_targets")) or
                required != set(lane.get("required_tickers", [])) or
                set(lane.get("previous_closes", {})) != required):
            results[slot] = {"status": "source_changed", "fills": 0}
            continue
        found = {t: quotes[t] for t in required
                 if t in quotes and _quote_valid(quotes[t], now, market)}
        missing = sorted(required - found.keys())
        if missing:
            results[slot] = {"status": "awaiting_fresh_quotes", "fills": 0, "missing": missing}
            continue
        # A large overnight discontinuity may be an unreviewed split. Do not
        # turn it into a return, change quantities or guess the corporate action.
        if any(not .70 <= found[t]["price"] / lane["previous_closes"][t] <= 1.30 for t in required):
            results[slot] = {"status": "corporate_action_review_required", "fills": 0}
            continue
        reserved = scope.get("reserved_claims", {})
        nav = (book["cash"] + sum(q * found[t]["price"] for t,q in book["positions"].items()
                                  if t not in reserved) + sum(map(float, reserved.values())))
        # Entitlements contribute to NAV only. The cash constraint below
        # continues to use settled cash and the observed fills exclusively.
        nav += mktx.verified_amount(slot, book, market["previous"]) + cash_rights.value(book, market["previous"])
        if not math.isfinite(nav) or nav <= 0:
            results[slot] = {"status": "invalid_opening_nav", "fills": 0}
            continue
        desired = {t: math.trunc(nav * w / found[t]["price"] * 1e6) / 1e6
                   for t,w in weights.items()}
        fills = []
        for ticker in sorted(required):
            delta = desired.get(ticker, 0.) - book["positions"].get(ticker, 0.)
            if abs(delta) < 1e-9:
                continue
            price = found[ticker]["price"] * (1 + gs.SLIP if delta > 0 else 1 - gs.SLIP)
            fee = abs(delta) * price * gs.FEE
            fills.append({"date": market["session"], "ticker": ticker, "shares": delta,
                          "price": price, "fee": fee, "signal_sha256": pending["sha256"],
                          "source_commit": lock["source_commit"], "lock_sha256": lock["lock_sha256"],
                          "quote_at_utc": found[ticker]["quote_at_utc"],
                          "observed_at_utc": found[ticker]["observed_at_utc"],
                          "recorded_at_utc": timestamp(now), "execution": "forward_observed_paper"})
        cash = book["cash"] - sum(f["shares"] * f["price"] + f["fee"] for f in fills)
        if not math.isfinite(cash) or cash < 0:
            results[slot] = {"status": "insufficient_paper_cash", "fills": 0}
            continue
        result = updated["books"][slot]
        result["cash"] = cash
        result["positions"] = {t:q for t,q in desired.items() if q}
        # Keep every validated lot intact until the closing corporate action.
        result["positions"].update({t: book["positions"][t] for t in reserved})
        result["trades"].extend(fills)
        result["pending"] = None
        result.setdefault("forward_executions", {})[market["session"]] = {
            "lock_sha256": lock["lock_sha256"], "source_commit": lock["source_commit"],
            "signal_sha256": pending["sha256"], "prior_close_positions": copy.deepcopy(book["positions"]),
            "prior_cash": book["cash"], "opening_nav": nav, "target_weights": copy.deepcopy(weights),
            "source_view_sha256": lane["source_view_sha256"],
            "previous_closes": copy.deepcopy(lane["previous_closes"]),
            "quote_evidence": {t: {"price": found[t]["price"],
                                   "quote_at_utc": found[t]["quote_at_utc"],
                                   "observed_at_utc": found[t]["observed_at_utc"]} for t in sorted(required)},
            **scope, "target_count": len(weights), "fills_count": len(fills),
            "fees": sum(f["fee"] for f in fills), "observed_at_utc": timestamp(now),
            "execution": "forward_observed_paper"}
        if scope:
            gs._opening_context(result, market["session"], slot)
        results[slot] = {"status": "settled_native_paper", "fills": len(fills)}
    gs.validate(updated)
    return ({LEDGER: updated} if updated != current else {}), results


def verify_published():
    """Detect loss of observed GS executions during a concurrent rebase."""
    import json
    import subprocess
    local = _read(LEDGER)
    proc = subprocess.run(["git", "show", "origin/main:" + LEDGER], cwd=ROOT,
                          check=True, text=True, capture_output=True)
    remote = json.loads(proc.stdout)
    gs.validate(local)
    gs.validate(remote)
    count = 0
    for slot, book in local["books"].items():
        published = remote["books"][slot]
        for day, marker in book.get("forward_executions", {}).items():
            if published.get("forward_executions", {}).get(day) != marker:
                raise ValueError("Published GS observation was lost")
            local_fills = [x for x in book["trades"]
                           if x.get("date") == day and x.get("lock_sha256") == marker["lock_sha256"]]
            remote_fills = [x for x in published["trades"]
                            if x.get("date") == day and x.get("lock_sha256") == marker["lock_sha256"]]
            if local_fills != remote_fills or len(local_fills) != marker["fills_count"]:
                raise ValueError("Published GS fills differ from observed fills")
            count += 1
    return count
