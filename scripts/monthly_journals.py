"""Identify internal monthly outputs from recorded decisions, never Pages assets."""
import json
from datetime import date


def _read(path):
    if path.is_symlink() or not path.is_file():
        return None
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return value if isinstance(value, dict) else None


def monthly_sources(root):
    for engine in ("capital_cycle_state", "buy_the_dip_state"):
        directory = root / engine
        ledger = _read(directory / "ledger.json")
        if not ledger or not isinstance(ledger.get("signals"), list):
            continue
        for signal in ledger["signals"]:
            if not isinstance(signal, dict) or not isinstance(signal.get("selected"), list):
                continue
            session = signal.get("date")
            try:
                if date.fromisoformat(session).isoformat() != session:
                    continue
            except (TypeError, ValueError):
                continue
            path = directory / "signals" / f"{session}.json"
            decision = _read(path)
            if not decision or not isinstance(decision.get("sectors"), dict):
                continue
            # The engine stores signal_date as date and leaves sectors out of the ledger.
            expected = dict(signal)
            expected["signal_date"] = expected.pop("date")
            expected["sectors"] = decision["sectors"]
            if decision != expected:
                continue
            yield path.relative_to(root).as_posix()
            if engine != "buy_the_dip_state":
                continue
            path = directory / "universe_reviews" / path.name
            review = _read(path)
            if (review and set(review) == {
                    "config_hash", "decision_session", "eligible_count", "note", "rows",
                    "schema_version", "scored_count", "selected_count", "universe_count", "universe_hash"}
                    and review["schema_version"] == 1
                    and review.get("decision_session") == session
                    and review["universe_hash"] and review["universe_hash"] == ledger.get("universe_hash")
                    and isinstance(review.get("rows"), list)
                    and len(review["rows"]) == review.get("universe_count")
                    and review.get("selected_count") == len(signal["selected"])):
                yield path.relative_to(root).as_posix()
