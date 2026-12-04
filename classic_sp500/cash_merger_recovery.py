"""Explicit, passive-only reconciliation of two completed cash mergers.

This path never creates a fill, credits spendable cash, changes a sealed mark,
uses a synthetic price, or runs automatically. Every missed session still needs
an immutable common snapshot and individually reviewed corporate actions.
"""
from __future__ import annotations

import argparse
import copy
import json
import math
import subprocess
import sys
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from classic_sp500 import run as classic
from classic_sp500.corporate_actions import recovery_window
from classic_sp500.recovery import recover_passive_books
from market_data.close_marks import passive_marks

EFFECTIVE = "2026-12-02"
LAST_VERIFIED = "2026-12-01"
BOOK = "buy_hold_equal_weight"
ACTIONS = {
    "AES": ("AES_CASH_2026-12-02", Decimal("15.00"),
            "https://www.sec.gov/Archives/edgar/data/874761/000114036126046489/ef20086798_8k.htm"),
    "TECH": ("TECH_CASH_2026-12-02", Decimal("73.00"),
             "https://www.sec.gov/Archives/edgar/data/842023/000114036126046493/ef20086889_8k.htm"),
}
AES_STUB = "AES_STUB_DIVIDEND_2026-12-02"


def convert(name, book, day, *, recorded_at):
    if name != BOOK:
        return
    if day != EFFECTIVE:
        if day > EFFECTIVE and any(ticker in book["positions"] for ticker in ACTIONS):
            raise ValueError("Missed cash-merger effective session")
        return
    if book["equity"][-1]["date"] != LAST_VERIFIED:
        raise ValueError("Cash conversion requires the last verified pre-merger book")
    if not set(ACTIONS) <= set(book["positions"]):
        raise ValueError("Expected both held cash-merger positions")
    for ticker, (action_id, price, source) in ACTIONS.items():
        if action_id in book.get("receivables", {}):
            raise ValueError("Cash merger already recorded")
        pos = copy.deepcopy(book["positions"][ticker])
        shares = Decimal(str(pos["shares"]))
        cost = float(pos["cost"])
        if (not shares.is_finite() or shares <= 0 or not math.isfinite(cost) or cost < 0
                or pos.get("stop") is not None or pos.get("target") is not None):
            raise ValueError("Cash merger requires an unprotected valid passive position")
        # Fractional paper shares are model quantities, not a broker statement.
        fixed = (shares * price).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        book.setdefault("receivables", {})[action_id] = {
            "action_id": action_id, "status": "unsettled", "symbol": ticker,
            "fixed_cash": str(fixed), "fractional_shares": "0", "allocated_cost": cost,
            "source_url": source, "valuation_reference_url": source,
            "valuation_policy": "contract_cash_right_not_spendable_until_payment_verified",
            "effective_session": day, "recorded_at_utc": recorded_at}
        del book["positions"][ticker]
        book["events"].append({"date": day, "type": "corporate_merger_entitlement",
            "action_id": action_id, "original_position": pos, "fixed_cash_receivable": str(fixed),
            "source_url": source, "recorded_at_utc": recorded_at,
            "cash_credited": 0., "trades_executed": 0})
        if ticker == "AES":
            # The issuer also declared a conditional stub-period dividend for
            # holders of record on Dec 1, payable Dec 7 after consummation.
            # The sealed Dec 1 position proves entitlement; model it as a
            # separate non-spendable right, not as already received cash.
            if AES_STUB in book["receivables"]:
                raise ValueError("Stub dividend already recorded")
            dividend = (shares * Decimal("0.06369")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            book["receivables"][AES_STUB] = {
                "action_id": AES_STUB, "status": "unsettled", "symbol": ticker,
                "fixed_cash": str(dividend), "fractional_shares": "0", "allocated_cost": 0.,
                "source_url": source, "valuation_reference_url": source,
                "valuation_policy": "issuer_declared_stub_dividend_not_spendable_until_payment_verified",
                "effective_session": day, "record_date": LAST_VERIFIED,
                "announced_payment_date": "2026-12-07", "recorded_at_utc": recorded_at}
            book["events"].append({"date": day, "type": "corporate_dividend_entitlement",
                "action_id": AES_STUB, "fixed_cash_receivable": str(dividend),
                "source_url": source, "recorded_at_utc": recorded_at, "cash_credited": 0.})


def reconcile(state, config, sessions_after, loader, *, now, reviews):
    original = copy.deepcopy(state)
    old = original["books"][BOOK]
    if not old.get("paused_missing_quotes"):
        raise ValueError("Only the quarantined passive book can be reconciled")
    if old["equity"][-1]["date"] != LAST_VERIFIED:
        raise ValueError("Unexpected last verified book session")
    first_trading = recovery_window(original["last_session"], now)
    updated, completed, blocked = recover_passive_books(
        config, original, sessions_after, loader, recorded_at=now.isoformat(timespec="seconds"),
        reviews=reviews, corporate_action=convert)
    # No partial conversion is published: every intervening mark and dividend
    # must be verified before either entitlement reaches the canonical book.
    if blocked or completed != [BOOK]:
        return None, {"status": "blocked", "reasons": blocked, "completed": completed}
    book = updated["books"][BOOK]
    if (updated["last_session"] != original["last_session"] or
            book["trades"] != old["trades"] or
            book["equity"][:len(old["equity"])] != old["equity"] or
            book["cash"] < old["cash"] or
            set(old["positions"]) - set(book["positions"]) != set(ACTIONS) or
            set(book["positions"]) - set(old["positions"])):
        raise ValueError("Reconciliation changed protected accounting history")
    for name in set(original["books"]) - {BOOK}:
        if updated["books"][name] != original["books"][name]:
            raise ValueError("Reconciliation changed another paper book")
    for ticker, old_pos in old["positions"].items():
        if ticker not in ACTIONS:
            new_pos = book["positions"][ticker]
            if ({k: v for k, v in old_pos.items() if k != "dividends"} !=
                    {k: v for k, v in new_pos.items() if k != "dividends"}):
                raise ValueError("Reconciliation changed an unaffected holding")
    old_cost = sum(float(p["cost"]) for p in old["positions"].values())
    new_cost = sum(float(p["cost"]) for p in book["positions"].values()) + sum(
        float(book["receivables"][action_id]["allocated_cost"])
        for action_id, _, _ in ACTIONS.values())
    if not math.isclose(old_cost, new_cost, rel_tol=0, abs_tol=1e-7):
        raise ValueError("Reconciliation lost original position cost")
    book["outage_control"] = {"first_trading_session": first_trading,
                              "registered_at_utc": now.isoformat(timespec="seconds")}
    return updated, {"status": "verified_provisional_reconciliation", "first_trading_session": first_trading,
                     "session": original["last_session"], "trades_unchanged": True,
                     "cash_entitlements_spendable": False, "valuations_provisional": True}


def run(root=ROOT, *, write=False, now=None):
    import pandas_market_calendars as calendars
    root = Path(root)
    now = now or datetime.now(timezone.utc)
    config = classic.market.read(root / "classic_sp500/config.json")
    classic.verify_config(config)
    path = root / "classic_sp500_state/ledger.json"
    state = classic.market.read(path)
    classic.validate_state(state, config)
    reviews = classic.market.read(root / "market_data/corporate_action_reviews.json")
    reviews["reviews"] = [item for item in reviews.get("reviews", [])
                          if isinstance(item.get("verified_on"), str)
                          and item["verified_on"] <= now.date().isoformat()]
    def sessions_after(start, end):
        return [str(d.date()) for d in calendars.get_calendar("XNYS").valid_days(start_date=start, end_date=end)
                if str(d.date()) > start]
    def loader(day):
        from market_data.revisions import load_effective
        snapshots = root / "market_data/snapshots"
        effective = load_effective(snapshots, day)
        captured = datetime.fromisoformat(effective["last_captured_at_utc"].replace("Z", "+00:00"))
        if captured.tzinfo is None or captured > now:
            raise ValueError("Source capture is not available at reconciliation time")
        bars, identity = passive_marks(snapshots, day)
        for digest in identity["closing_mark_hashes"]:
            evidence = classic.market.read(snapshots / "XNYS" / (day + ".closes") / (digest + ".json"))
            stamp = datetime.fromisoformat(evidence["captured_at_utc"].replace("Z", "+00:00"))
            if stamp.tzinfo is None or stamp > now:
                raise ValueError("Passive close evidence is from the future")
        return bars, identity
    updated, report = reconcile(state, config, sessions_after, loader, now=now, reviews=reviews)
    if updated is not None:
        classic.validate_state(updated, config)
        if write:
            classic.market.atomic_write(path, updated)
    return {**report, "written": bool(write and updated is not None)}


def verify_published(root=ROOT):
    """Detect lost state after publication races or conflict resolution."""
    root = Path(root)
    relative = "classic_sp500_state/ledger.json"
    local = classic.market.read(root / relative)["books"][BOOK]
    remote = json.loads(subprocess.run(
        ["git", "show", "origin/main:" + relative], cwd=root, text=True,
        check=True, capture_output=True).stdout)["books"][BOOK]
    ids = {action[0] for action in ACTIONS.values()} | {AES_STUB}
    if (not ids <= set(local.get("receivables", {})) or
            any(remote.get("receivables", {}).get(i) != local["receivables"][i] for i in ids) or
            remote["trades"][:len(local["trades"])] != local["trades"] or
            remote["equity"][:len(local["equity"])] != local["equity"] or
            any(ticker in remote["positions"] for ticker in ACTIONS)):
        raise ValueError("Cash merger recovery did not survive canonical publication")
    return {"status": "published_and_verified", "claims": sorted(ids)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--phase", choices=("check", "recover", "verify-published"), default="check")
    args = parser.parse_args()
    if args.phase == "verify-published":
        print(json.dumps(verify_published(), sort_keys=True))
        return 0
    report = run(write=args.phase == "recover")
    print(json.dumps(report, sort_keys=True))
    return 0 if report["status"] == "verified_provisional_reconciliation" else 2


if __name__ == "__main__":
    raise SystemExit(main())
