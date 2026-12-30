"""Dated inputs, fixed investable set and local exchange clocks for IL-R003."""

from __future__ import annotations

import hashlib
import json
import math
import re
from bisect import bisect_right
from datetime import UTC, date, datetime, timedelta
from functools import lru_cache

import pandas_market_calendars as mcal

STRATEGY = "buy_the_dip_global_cycle_v1"
VERSION = "2026-12-30.research.1"
# MIC -> (calendar, currency, region, incremental buy bps, incremental sell bps).
# Research cost assumptions. All input prices are in currency units, never pence.
MARKETS = {
    "XNYS": ("NYSE", "USD", "America", 0, 0),
    "XNAS": ("NASDAQ", "USD", "America", 0, 0),
    "XTSE": ("XTSE", "CAD", "America", 0, 0),
    "XLON": ("XLON", "GBP", "Europe", 50, 0),
    "XPAR": ("XPAR", "EUR", "Europe", 40, 0),
    "XTKS": ("XTKS", "JPY", "AsiaPacific", 0, 0),
    "XASX": ("XASX", "AUD", "AsiaPacific", 0, 0),
}


class Unavailable(ValueError):
    """No usable observation. Preserve the reason for the research report."""


def digest(obj):
    raw = json.dumps(obj, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(raw.encode()).hexdigest()


def number(x, name, low=-math.inf, high=math.inf):
    if type(x) not in (int, float) or not math.isfinite(x) or not low <= x <= high:
        raise Unavailable(f"invalid:{name}")
    return x


def positive(x, name):
    if number(x, name) <= 0:
        raise Unavailable(f"non_positive:{name}")
    return x


def day(raw):
    if not isinstance(raw, str) or not re.fullmatch(r"\d{4}-\d\d-\d\d", raw):
        raise ValueError(f"Invalid date {raw!r}")
    return date.fromisoformat(raw)


def instant(raw):
    if not isinstance(raw, str) or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", raw):
        raise ValueError(f"Expected UTC to the second, got {raw!r}")
    return datetime.fromisoformat(raw[:-1]).replace(tzinfo=UTC)


def stamp(moment):
    return moment.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


@lru_cache(maxsize=64)
def _schedule(mic, year):
    cal = mcal.get_calendar(MARKETS[mic][0])
    rows = cal.schedule(f"{year - 1}-12-01", f"{year + 1}-01-31")
    return tuple(
        (d.date(), o.to_pydatetime(), c.to_pydatetime())
        for d, o, c in rows[["market_open", "market_close"]].itertuples()
    )


def session(mic, when, column, offset):
    """Select by open (1) or close (2) in UTC, including holidays and half days."""
    rows = _schedule(mic, when.year)
    i = bisect_right(rows, when, key=lambda row: row[column]) - 1 + offset
    if not 0 <= i < len(rows):
        raise ValueError("Exchange clock outside calendar coverage")
    return rows[i]


def decision_clock(d):
    # At 22:00 UTC even the winter New York session has closed.
    when = instant(d + "T22:00:00Z")
    if session("XNYS", when, 2, 0)[0] != day(d):
        raise ValueError("Not an XNYS close")
    return when, session("XNYS", when, 2, 1)[0].month != when.month


def validate_source(doc, mode):
    if not re.fullmatch(r"[a-f0-9]{64}", str(doc.get("sha256", ""))):
        raise Unavailable("source_hash_missing")
    url = doc.get("source", "")
    if not isinstance(url, str):
        raise Unavailable("invalid_source")
    if mode == "synthetic":
        if doc.get("license") != "synthetic" or not url.startswith("fixture://"):
            raise Unavailable("mixed_input_classes")
    elif mode == "research":
        if doc.get("license") not in ("public_domain", "internal_research") or not re.fullmatch(
            r"https://[^\s/]+/\S+", url
        ):
            raise Unavailable("rights_or_source_unverified")
    else:
        raise ValueError("Unsupported mode")
    if not isinstance(doc.get("data"), dict):
        raise Unavailable("missing_payload")


def vintage(records, cutoff, mode, max_days, *, subject, expected=None):
    """Newest period, then latest available revision. Never fall back on a bad revision."""
    eligible = []
    for doc in records:
        available = instant(doc["available_at"])
        if available > cutoff:
            continue
        period, published = day(doc["period"]), instant(doc["published_at"])
        if not period <= published.date() or published > available:
            raise Unavailable("inconsistent_chronology")
        if type(doc["revision"]) is not int or doc["revision"] < 0:
            raise Unavailable("invalid_revision")
        eligible.append((period, doc["revision"], doc))
    if not eligible:
        raise Unavailable("not_available_at_cutoff")
    period, rev, selected = max(eligible, key=lambda row: row[:2])
    if sum((p, r) == (period, rev) for p, r, _ in eligible) != 1:
        raise Unavailable("ambiguous_revision")
    if (cutoff.date() - period).days > max_days or (expected and period != expected):
        raise Unavailable("stale_or_wrong_period")
    validate_source(selected, mode)
    if selected.get("subject") != subject:
        raise Unavailable("subject_mismatch")
    return selected


def freeze(manifest, cutoff, mode):
    """Pin one membership snapshot before the first ranking, preserving exclusions."""
    doc = vintage([manifest], cutoff, mode, 35, subject="universe")
    securities, excluded, issuers, listings = {}, {}, set(), set()
    for item in doc["data"]["members"]:
        key, issuer, mic = item["id"], item["issuer"], item["mic"]
        for field in ("id", "issuer", "ticker", "industry"):
            if not isinstance(item[field], str) or not item[field].strip():
                raise ValueError("Empty identifier")
        listing = (mic, item["ticker"])
        if key in securities or key in excluded or issuer in issuers or listing in listings:
            raise ValueError("Duplicate security, issuer or listing")
        issuers.add(issuer)
        listings.add(listing)
        if mic not in MARKETS or item["currency"] != MARKETS[mic][1]:
            raise ValueError("Unrecognised MIC or trading currency")
        if type(item["lot"]) is not int or item["lot"] < 1:
            raise ValueError("Invalid local trading lot")
        if not 250e6 <= positive(item["cap_usd"], "cap") <= 15e9:
            excluded[key] = "size"
        elif positive(item["adv60_usd"], "adv60") < 2e6:
            excluded[key] = "liquidity"
        else:
            securities[key] = item
    if len({MARKETS[x["mic"]][2] for x in securities.values()}) < 2:
        raise ValueError("Insufficient global coverage")
    return securities, excluded


def closing_quote(records, item, cutoff, mode):
    d, _, closed = session(item["mic"], cutoff, 2, 0)
    doc = vintage(records, cutoff, mode, 7, subject=item["id"], expected=d)
    if instant(doc["published_at"]) < closed:
        raise Unavailable("quote_before_close")
    q = doc["data"]
    if q["currency"] != item["currency"]:
        raise Unavailable("quote_currency")
    positive(q["close"], "close")
    positive(q["fx"], "fx")
    if q["currency"] == "USD" and q["fx"] != 1:
        raise Unavailable("usd_fx")
    fx_time = instant(q["fx_at"])
    if not closed - timedelta(minutes=15) <= fx_time <= instant(doc["available_at"]):
        raise Unavailable("stale_or_future_fx")
    return doc
