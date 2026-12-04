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
SUSPENDED = {"AES": "2026-12-02", "TECH": "2026-12-02"}


class SuspendedListingConflict(ValueError):
    def __init__(self, session, symbols):
        self.session = session
        self.symbols = tuple(sorted(symbols))
        super().__init__("Source contains bars after confirmed listing suspension: " +
                         session + " " + ",".join(self.symbols))


class OpenSourceIncident(ValueError):
    def __init__(self, session, affected):
        self.session = session
        self.affected = tuple(sorted(affected))
        super().__init__("Earlier source sessions remain under review: " + ",".join(self.affected))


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
    conflicts = [symbol for symbol, first_day in SUSPENDED.items()
                 if session >= first_day and symbol in bars]
    if conflicts:
        # Do not silently drop a row or change the meaning of the recorded
        # source hash. The immutable capture remains available for audit.
        raise SuspendedListingConflict(session, conflicts)
    incident_path = Path(root).parent / "source_quarantine.json"
    if incident_path.is_file():
        incident = json.loads(incident_path.read_text(encoding="utf-8"))
        if (incident.get("schema") != "midas.source_quarantine.v1" or
                incident.get("status") != "open" or
                not isinstance(incident.get("sessions"), list) or not incident["sessions"]):
            raise ValueError("Invalid source quarantine incident")
        days = [entry.get("session") if isinstance(entry, dict) else None
                for entry in incident["sessions"]]
        if any(not isinstance(day, str) or len(day) != 10 for day in days):
            raise ValueError("Invalid source quarantine chronology")
        if session > max(days):
            # A clean current quote does not undo the possible influence of
            # disputed past bars on histories, signals and saved positions.
            raise OpenSourceIncident(session, days)
    return {"base": base, "bars": bars, "missing": missing,
            "effective_sha256": head, "revision_hashes": used,
            "last_captured_at_utc": timestamp.isoformat(), "observation_methods": methods}


def append_missing(root, session, observations, *, captured_at_utc, observation_evidence=None):
    effective = load_effective(root, session)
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
