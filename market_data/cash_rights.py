"""Recognise reviewed all-cash mergers separately from trades and spendable cash.

The ledger owns the lot. The institutional register owns the terms. No
vendor price, inferred conversion, dividend or settlement credit is used.
"""
from datetime import date, datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from functools import lru_cache
import hashlib
import json
from pathlib import Path
from urllib.parse import urlparse


@lru_cache(maxsize=1)
def _terms():
    catalog = json.loads(Path(__file__).with_name("symbol_lifecycle_review.json").read_text())
    if catalog["schema"] != "midas.symbol_lifecycle_review.v1":
        raise ValueError("Invalid corporate action register")
    reviewed = {}
    for symbol, row in catalog["retired"].items():
        terms = row.get("cash_terms")
        if terms is None:
            continue
        # Older corporate actions have their own audited conversion records.
        # This policy is prospective and requires two official references.
        first, previous = row["exclude_from"], terms["previous_session"]
        if not isinstance(terms.get("usd_per_share"), str):
            raise ValueError("Cash terms must be exact decimal strings")
        price = Decimal(terms["usd_per_share"])
        if (row["reason"] not in ("acquired", "taken_private")
                or terms["kind"] != "all_cash" or row.get("successor")
                or not price.is_finite() or price <= 0
                or symbol in ("MKTX", "AES", "TECH", "KVUE")
                or first <= "2026-12-21" or previous >= first
                or not previous <= row["effective"] <= first
                or any(date.fromisoformat(d).isoformat() != d for d in (first,previous,row["effective"]))
                or not row["source"].startswith("https://www.sec.gov/Archives/")
                or urlparse(terms["notice"]).scheme != "https"
                or urlparse(terms["notice"]).hostname not in ("www.nasdaqtrader.com","www.nyse.com")):
            raise ValueError("Cash merger lacks verified dated terms")
        reviewed[symbol] = row
    return reviewed


def due(day):
    return {t for t,row in _terms().items() if row["exclude_from"] == day}


def _timestamp():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _receipt(ticker, lot, stamp=None):
    row = _terms()[ticker]
    terms = row["cash_terms"]
    qty = lot.get("shares", lot.get("quantity")) if isinstance(lot, dict) else lot
    if isinstance(lot, dict) and (lot.get("entry_date") or "") > terms["previous_session"]:
        raise ValueError("Ineligible corporate action lot")
    if type(qty) not in (int,float) or not Decimal(str(qty)).is_finite() or qty <= 0:
        raise ValueError("Cash merger requires a verified long position")
    value = (Decimal(str(qty)) * Decimal(terms["usd_per_share"])).quantize(Decimal(".01"), rounding=ROUND_HALF_UP)
    if stamp is not None:
        ts = datetime.fromisoformat(stamp)
        if ts.tzinfo != timezone.utc or ts.date().isoformat() < row["exclude_from"]:
            raise ValueError("Invalid cash merger receipt time")
    record = {"recorded_at_utc":stamp, "ticker":ticker, "date":row["exclude_from"], "effective_session":row["effective"],
              "type":"corporate_merger_entitlement", "original_position":lot,
              "terms":terms, "source_url":row["source"], "fixed_usd":str(value),
              "status":"unsettled", "cash_credited":0, "trades_executed":0}
    raw = json.dumps(record, sort_keys=True, separators=(",",":"), allow_nan=False)
    return {**record, "sha256":hashlib.sha256(raw.encode()).hexdigest()}


def opening_value(ticker, lot, day, previous):
    if ticker not in due(day) or _terms()[ticker]["cash_terms"]["previous_session"] != previous:
        raise ValueError("No matching verified cash merger")
    return _receipt(ticker,lot)["fixed_usd"]


def value(book, day, *, fx=1.):
    """Mark the USD claim with the book's actual USD-per-EUR rate, if needed."""
    if not book.get("cash_rights"):
        return 0.
    total = Decimal(0)
    for ticker, record in book.get("cash_rights", {}).items():
        if (ticker not in _terms() or record["date"] > day
                or not record.get("recorded_at_utc")
                or record != _receipt(ticker, record["original_position"], record["recorded_at_utc"])
                or ticker in book.get("positions", {}) or ticker in book.get("holdings", {})):
            raise ValueError("Unreconciled cash merger entitlement")
        total += Decimal(record["fixed_usd"])
    rate = Decimal(str(fx))
    if not rate.is_finite() or rate <= 0:
        raise ValueError("Invalid cash merger FX")
    return float(total / rate)


def recognize(book, day, previous, *, positions="positions", owner=None):
    """Operate only on the caller's working copy at a verified session boundary."""
    owner = book if owner is None else owner
    held = book[positions]
    names = sorted(set(held) & due(day)) if held else []
    receipts = {}
    for t in names:
        if t in owner.get("cash_rights", {}):
            raise ValueError("Duplicate merger entitlement")
        opening_value(t, held[t], day, previous)
        receipts[t] = _receipt(t,held[t],_timestamp())
    value(owner, day)
    for t, receipt in receipts.items():
        owner.setdefault("cash_rights", {})[t] = receipt
        del held[t]
    return set(names)
