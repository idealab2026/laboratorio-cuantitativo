"""Append-only, hash-linked recovery of absent bars. Never revise an observed bar."""
from __future__ import annotations

import copy
import json
import os
import tempfile
from datetime import datetime
from pathlib import Path

from market_data.snapshot import _digest, load_snapshot, normalize_bar, provider_symbol, snapshot_path

SCHEMA = "midas.xnys_missing_revision.v1"

# Both listings were halted before the 2-Dec opening on completion of their
# cash mergers. A same-symbol vendor row after that point is not evidence of
# a tradable XNYS/Nasdaq bar, even when its OHLC/date fields look valid.
# AES: https://www.sec.gov/Archives/edgar/data/874761/000114036126046489/ef20086798_8k.htm
# TECH: https://www.nasdaqtrader.com/TraderNews.aspx?id=ECA2026-890
# MKTX was halted on the 18th. Keep the previously sealed source identity
# intact and exclude the symbol prospectively from Nasdaq suspension.
from market_data.mktx import SUSPENDED as MKTX_SUSPENDED

SUSPENDED = {"AES": "2026-12-02", "TECH": "2026-12-02", "MKTX": MKTX_SUSPENDED}
VIEW_POLICY = "midas.xnys_suspension_view.v1"


def unavailable_symbols(session):
    """Symbol-level exclusions; never invent successor prices or trade fills."""
    blocked = {symbol for symbol, first in SUSPENDED.items() if session >= first}
    # The first common view using the reviewed catalogue is Monday 21.
    # Never infer a suspension from a gap, or change a sealed historical view.
    if session >= "2026-12-21":
        catalog = json.loads(Path(__file__).with_name("symbol_lifecycle_review.json").read_text())
        if catalog.get("schema") != "midas.symbol_lifecycle_review.v1":
            raise ValueError("Invalid reviewed listing registry")
        for ticker, row in catalog["retired"].items():
            first = row.get("exclude_from", row["effective"])
            if first < row["effective"] or not row["source"].startswith("https://"):
                raise ValueError("Invalid reviewed suspension")
            if session >= first:
                blocked.add(ticker)
    return blocked


def _timestamp(text):
    stamp = datetime.fromisoformat(text.replace("Z", "+00:00"))
    if stamp.tzinfo is None or stamp.utcoffset().total_seconds() != 0:
        raise ValueError("Revision timestamp must be UTC")
    return stamp


def revision_dir(root, session):
    return snapshot_path(root, session).with_suffix(".revisions")


def reviewed_cash_action(root, session, symbol, row):
    """Only issuer-reviewed cash events may accompany a missing-bar revision.
    The original raw vendor value is retained; splits remain prohibited.
    """
    if row.get("split"):
        raise ValueError("Revision corporate action requires separate review")
    if not row.get("dividend"):
        return None
    from classic_sp500.recovery import reviewed_dividend_action
    path = Path(root).parent / "corporate_action_reviews.json"
    if not path.is_file():
        raise ValueError("Revision corporate action requires separate review")
    review = reviewed_dividend_action(
        json.loads(path.read_text(encoding="utf-8")), symbol, session, row["dividend"])
    if not review:
        raise ValueError("Revision corporate action requires separate review")
    return review


def load_effective(root, session):
    base = load_snapshot(snapshot_path(root, session), session=session)
    bars, missing = copy.deepcopy(base["bars"]), copy.deepcopy(base["missing"])
    children, records = {}, []
    for path in revision_dir(root, session).glob("*.json"):
        item = json.loads(path.read_text(encoding="utf-8"))
        if (item.get("schema") != SCHEMA or item.get("session") != session
                or item.get("base_sha256") != base["sha256"]
                or item.get("source") != base["source"]
                or item.get("sha256") != _digest(item)
                or path.stem != item["sha256"] or not item.get("bars")):
            raise ValueError("Invalid source revision identity")
        evidence = item.get("observation_evidence", {})
        if not isinstance(evidence, dict) or not set(evidence) <= set(item["bars"]):
            raise ValueError("Unexpected recovery evidence")
        if evidence:
            from market_data.verified_chart import reconstruct
            for symbol, receipt in evidence.items():
                if (receipt.get("session") != session or
                    receipt.get("provider_symbol") != provider_symbol(symbol, session) or
                    reconstruct(receipt) != item["bars"][symbol]):
                    raise ValueError("Recovery observation and receipt disagree")
        actions = item.get("corporate_action_reviews", {})
        if not isinstance(actions, dict) or set(actions) != {
                symbol for symbol,row in item["bars"].items() if row.get("dividend")}:
            raise ValueError("Revision corporate action requires separate review")
        for symbol, row in item["bars"].items():
            if reviewed_cash_action(root, session, symbol, row) != actions.get(symbol):
                raise ValueError("Revision corporate action review mismatch")
        parent = item["parent_sha256"]
        if parent in children:
            raise ValueError("Ambiguous source revision branch")
        children[parent] = item
        records.append(item)
    head = base["sha256"]
    timestamp = _timestamp(base["captured_at_utc"])
    used = []
    methods = {}
    while head in children:
        item = children[head]
        newer = _timestamp(item["captured_at_utc"])
        if newer < timestamp or not set(item["bars"]) <= set(missing):
            raise ValueError("Revision rewrites existing data or capture chronology")
        for symbol, row in item["bars"].items():
            normalized = normalize_bar(row, session, provider_symbol(symbol, session))
            if normalized != row or row["split"]:
                raise ValueError("Revision corporate action requires separate review")
            bars[symbol] = normalized
            del missing[symbol]
        methods.update({symbol:receipt["method"] for symbol,receipt in item.get("observation_evidence",{}).items()})
        head, timestamp = item["sha256"], newer
        used.append(head)
    if len(used) != len(records):
        raise ValueError("Unlinked source revision")
    unavailable = unavailable_symbols(session) & set(base["requested_symbols"])
    excluded = sorted(unavailable & set(bars))
    for symbol in unavailable:
        bars.pop(symbol, None)
        missing[symbol] = {"provider_symbol": provider_symbol(symbol, session),
                           "reason": "listing_suspended_corporate_action"}
    # Bind the derived view separately. The original source SHA remains the
    # identity of the unchanged provider bytes and revision chain.
    view_sha = _digest({"schema": VIEW_POLICY, "session": session,
                        "raw_effective_sha256": head, "unavailable": sorted(unavailable)})
    return {"base": base, "bars": bars, "missing": missing,
            "effective_sha256": head, "revision_hashes": used,
            "view_policy": VIEW_POLICY, "view_sha256": view_sha,
            "unavailable_symbols": sorted(unavailable), "excluded_provider_rows": excluded,
            "last_captured_at_utc": timestamp.isoformat(), "observation_methods": methods}


def append_missing(root, session, observations, *, captured_at_utc, observation_evidence=None):
    effective = load_effective(root, session)
    if set(observations) & set(effective["unavailable_symbols"]):
        raise ValueError("Suspended security cannot be restored as a market quote")
    if not observations or not set(observations) <= set(effective["missing"]):
        raise ValueError("Revision must contain only genuinely missing symbols")
    base = effective["base"]
    if _timestamp(captured_at_utc) < _timestamp(effective["last_captured_at_utc"]):
        raise ValueError("Revision predates base capture")
    bars = {s: normalize_bar(r, session, provider_symbol(s, session))
            for s, r in observations.items()}
    actions = {}
    for symbol, row in bars.items():
        review = reviewed_cash_action(root, session, symbol, row)
        if review:
            actions[symbol] = review
    item = {"schema": SCHEMA, "session": session, "base_sha256": base["sha256"],
            "parent_sha256": effective["effective_sha256"],
            "captured_at_utc": captured_at_utc, "bars": bars,
            "source": base["source"].copy()}
    if actions:
        item["corporate_action_reviews"] = actions
    if observation_evidence:
        from market_data.verified_chart import reconstruct
        if not set(observation_evidence) <= set(bars):
            raise ValueError("Unexpected recovery evidence")
        for symbol, receipt in observation_evidence.items():
            if (receipt.get("session") != session or
                receipt.get("provider_symbol") != provider_symbol(symbol, session) or
                reconstruct(receipt) != bars[symbol]):
                raise ValueError("Recovery observation and receipt disagree")
        item["observation_evidence"] = observation_evidence
    item["sha256"] = _digest(item)
    folder = revision_dir(root, session)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / (item["sha256"] + ".json")
    # Exclusive creation: an existing file is never overwritten, even on races.
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=folder, delete=False) as stream:
        temp = Path(stream.name)
        json.dump(item, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    try:
        os.link(temp, path)
    finally:
        temp.unlink(missing_ok=True)
    # A concurrent branch/conflict remains visible and fails closed on read.
    load_effective(root, session)
    return path, item
