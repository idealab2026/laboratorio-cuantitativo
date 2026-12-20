"""Reviewed MarketAxess cash merger. Only the five sealed lots qualify.

The 18 Dec zero-volume provider row and all prior NAVs remain archived.
Recognize the claim on the first suspension session, never as a trade,
spendable cash, successor shares or a replacement for a market price.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP

ISSUER = "https://www.sec.gov/Archives/edgar/data/1278021/000119312526502190/d192178d8k.htm"
NOTICE = "https://www.nasdaqtrader.com/TraderNews.aspx?id=ECA2026-940"
CLOSED = "2026-12-18"
SUSPENDED = "2026-12-21"
ACTION = "MKTX_CASH_2026-12-18"
PRICE = Decimal("167.00")
# SHA-256 of positions.MKTX (sorted compact JSON). Identical at the 17 Dec
# close (4c96a2457) and the 18 Dec close (3d86da4b5), including protections.
LOTS = {
    "buy_hold_equal_weight": "337ec8bf6cedc83bbb2a2ab5798cc0acc721fc9f5da14e5071f31bfe5604bf20",
    "macd_12_26_9": "1b69df863142e5cad1ebe52596e72f5a124933e49cf8d439e8946b19e1d7a0b8",
    "bollinger_breakout_20": "a1ff18edf36788270b370939b4cf63765933a7ad3d8ead8191c6e27ec3273a04",
    "turtle_55_20_long": "5d76a6844ec01fb8f2f73c118b6a87243d49c05ddc9cdef74c0b7a0ceb36b523",
    "GS-01": "0f73266524d428b8a629654e121e46f9de89f598d1ae0f8ebaa1296432d2dc9c",
}


def _verified_lot(name, lot):
    encoded = json.dumps(lot, sort_keys=True, separators=(",", ":"), allow_nan=False)
    if hashlib.sha256(encoded.encode()).hexdigest() != LOTS.get(name):
        raise ValueError("Unreviewed MKTX position")
    shares = lot if name == "GS-01" else lot["shares"]
    fixed = (Decimal(str(shares)) * PRICE).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return fixed


def opening_value(name, lot, session):
    """Value locked by the agreement, never an executable price or spendable cash."""
    if session != SUSPENDED:
        raise ValueError("Wrong effective opening for MKTX")
    return str(_verified_lot(name, lot))


def _records(name, lot, stamp):
    recorded = datetime.fromisoformat(stamp)
    if recorded.tzinfo != timezone.utc or recorded < datetime(2026, 12, 21, 21, tzinfo=timezone.utc):
        raise ValueError("MKTX recognition requires the suspension close")
    fixed = _verified_lot(name, lot)
    claim = {"action_id": ACTION, "symbol": "MKTX", "status": "unsettled",
             "effective_session": CLOSED, "recognized_session": SUSPENDED,
             "recorded_at_utc": stamp, "source_url": ISSUER, "suspension_url": NOTICE,
             "valuation_reference_url": ISSUER, "fixed_cash": str(fixed),
             "fractional_shares": "0", "currency": "USD",
             "valuation_policy": "contract_cash_right_not_spendable_until_payment_verified"}
    if name != "GS-01":
        claim["allocated_cost"] = lot["cost"]
    event = {"action_id": ACTION, "ticker": "MKTX", "type": "corporate_merger_entitlement",
             "date": SUSPENDED, "merger_date": CLOSED, "original_position": lot,
             "source_url": ISSUER, "fixed_cash_receivable": str(fixed),
             "cash_credited": 0., "trades_executed": 0, "recorded_at_utc": stamp}
    return claim, event


def verified_amount(name, book, session):
    """Validate both sides of the entry before counting or isolating it."""
    claims = book.get("receivables", {})
    events = [e for e in book.get("events", []) if e.get("action_id") == ACTION]
    if ACTION not in claims and not events:
        return 0.
    if (session < SUSPENDED or len(events) != 1 or "MKTX" in book["positions"]
            or "MKTX" in (book.get("pending") or {})):
        raise ValueError("Conflicting MKTX evidence")
    claim, event = _records(name, events[0]["original_position"], events[0]["recorded_at_utc"])
    if claims.get(ACTION) != claim or events != [event]:
        raise ValueError("Altered MKTX entitlement")
    return float(claim["fixed_cash"])


def _protected_opening(book, session):
    marker = book["forward_executions"][session]
    lot = book["positions"]["MKTX"]
    return (marker.get("prior_close_positions", {}).get("MKTX") == lot
            and marker.get("reserved_claims", {}).get("MKTX") == opening_value("GS-01", lot, session)
            and "MKTX" in marker.get("suspended_symbols", [])
            and "MKTX" not in marker.get("quote_evidence", {})
            and "MKTX" not in marker.get("target_weights", {})
            and not any(t["ticker"] == "MKTX" and t["date"] >= CLOSED for t in book["trades"]))


def recognize(name, book, session, now):
    if session < SUSPENDED:
        return
    if "MKTX" not in book["positions"]:
        verified_amount(name, book, session)
        return
    history = book["history"] if name == "GS-01" else book["equity"]
    if (session != SUSPENDED or [r["date"] for r in history[-2:]] != ["2026-12-17", CLOSED]
            or ACTION in book.get("receivables", {}) or book.get("paused_missing_quotes")
            or any(e.get("action_id") == ACTION for e in book.get("events", []))
            or "MKTX" in (book.get("pending") or {})
            or (name == "GS-01" and session in book.get("forward_executions", {}) and
                not _protected_opening(book, session))):
        raise ValueError("MKTX recognition requires the sealed pre-suspension lot")
    claim, event = _records(name, book["positions"]["MKTX"], now.isoformat(timespec="seconds"))
    book["positions"].pop("MKTX")
    book.setdefault("receivables", {})[ACTION] = claim
    book.setdefault("events", []).append(event)
