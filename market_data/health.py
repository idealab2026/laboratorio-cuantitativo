"""Read-only source health, independent of strategy accounting/runtime success."""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from market_data.snapshot import load_snapshot, snapshot_path
from market_data.revisions import load_effective, unavailable_symbols


def classify_missing(session, missing):
    """Classify missing frozen constituents without changing source coverage."""
    review = json.loads((ROOT / "market_data/symbol_lifecycle_review.json").read_text())
    groups = {"corporate_unavailable": {}, "same_security_alias_pending": {},
              "unclassified": []}
    for ticker in sorted(missing):
        retired = review["retired"].get(ticker)
        alias = review["same_security_aliases"].get(ticker)
        # Strictly after a closing transaction avoids guessing its last trading day.
        if retired and (session > retired["effective"] or ticker in unavailable_symbols(session)):
            groups["corporate_unavailable"][ticker] = retired
        elif alias and session >= alias["effective"]:
            groups["same_security_alias_pending"][ticker] = alias
        else:
            groups["unclassified"].append(ticker)
    return groups


def inspect_source(root: Path, session: str, *, now=None) -> dict:
    """Inspect an explicitly expected session; never substitute an older file."""
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None:
        raise ValueError("Health check time must be timezone-aware")
    path = snapshot_path(root, session)
    result = {"schema": "midas.xnys_source_health.v1", "market": "XNYS",
              "expected_session": session, "sha256": None,
              "captured_at_utc": None, "age_seconds": None,
              "coverage": None, "missing_symbols": None,
              "policy": "common_raw_daily_primary",
              "engine_health": "not_assessed"}
    if not path.is_file():
        return {**result, "status": "snapshot_absent"}
    try:
        effective = load_effective(root, session)
        record = effective["base"]
        stamp = datetime.fromisoformat(record["captured_at_utc"].replace("Z", "+00:00"))
        if stamp.tzinfo is None or stamp.utcoffset().total_seconds() != 0:
            raise ValueError("Capture timestamp is not UTC")
        age = (now - stamp).total_seconds()
        if age < 0:
            raise ValueError("Capture timestamp is in the future")
        if (now - _stamp(effective["last_captured_at_utc"])).total_seconds() < 0:
            raise ValueError("Revision timestamp is in the future")
    except (ValueError, OSError, KeyError, TypeError, AttributeError):
        return {**result, "status": "snapshot_rejected"}
    return {**result, "status": "snapshot_verified",
            "sha256": record["sha256"], "captured_at_utc": record["captured_at_utc"],
            "effective_sha256": effective["effective_sha256"],
            "view_policy": effective["view_policy"], "view_sha256": effective["view_sha256"],
            "excluded_provider_rows": effective["excluded_provider_rows"],
            "unavailable_symbols": effective["unavailable_symbols"],
            "revision_hashes": effective["revision_hashes"],
            "recovered_bar_methods": effective["observation_methods"],
            "age_seconds": int(age), "coverage": {
                "observed": len(effective["bars"]), "requested": 504,
                "missing": len(effective["missing"]),
                "frozen_constituents_observed": len(effective["bars"]) - int("SPY" in effective["bars"])},
            "missing_symbols": sorted(effective["missing"]),
            "missing_classification": classify_missing(session, effective["missing"])}


def verified_capture_parent(root: Path, run_id: str, *, now=None) -> bool:
    """Only a full coordinated capture may wake independent paper engines."""
    from timesfm_strategy.run import calendar
    clock = now or datetime.now(timezone.utc)
    receipt = json.loads((root.parent / "source_health.json").read_text())
    # A capture-only dispatch or a superseded run has no matching receipt.
    if not run_id.isdigit() or str(receipt.get("run_id")) != run_id:
        return False
    if receipt.get("trigger_event") not in {"schedule", "workflow_dispatch", "workflow_run"}:
        return False
    try:
        eligible = calendar(clock)
    except ValueError as exc:
        if str(exc).startswith("Next session already open"):
            return False
        raise
    if not eligible or receipt.get("expected_session") != eligible[0]:
        return False
    current = inspect_source(root, eligible[0], now=clock)
    if (receipt.get("status") != "snapshot_verified" or current["status"] != "snapshot_verified"
            or not current.get("view_sha256") or current["view_sha256"] != receipt.get("view_sha256")):
        raise ValueError("Completed XNYS capture does not match the published market view")
    return True


def _stamp(text):
    return datetime.fromisoformat(text.replace("Z", "+00:00"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--session")
    group.add_argument("--completed-run")
    group.add_argument("--eligible", action="store_true")
    parser.add_argument("--root", type=Path, default=ROOT / "market_data/snapshots")
    args = parser.parse_args()
    if args.completed_run is not None:
        verified = verified_capture_parent(args.root, args.completed_run)
        print("verified=" + str(verified).lower())
        return 0
    session = args.session
    if args.eligible:
        from timesfm_strategy.run import calendar
        when = calendar()
        if when is None:
            print(json.dumps({"status": "no_eligible_closed_session"}))
            return 2
        session = when[0]
    result = inspect_source(args.root, session)
    print(json.dumps(result, sort_keys=True))
    return 0 if result["status"] == "snapshot_verified" else 2


if __name__ == "__main__":
    raise SystemExit(main())
