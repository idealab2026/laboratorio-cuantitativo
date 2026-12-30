"""Pure, chronological research replay. No production writer, clock or broker."""

from __future__ import annotations

import hashlib
import json
import math
from collections import defaultdict
from datetime import timedelta
from importlib.metadata import version
from pathlib import Path

from .inputs import (
    MARKETS,
    STRATEGY,
    VERSION,
    Unavailable,
    closing_quote,
    decision_clock,
    digest,
    freeze,
    instant,
    number,
    positive,
    session,
    stamp,
    validate_source,
)
from .model import select

INITIAL = 100_000.0
BENCHMARK = "VT"
COST_BPS = {"commission": 10, "slippage": 5, "fx_non_usd": 10}


def contract(manifest):
    here = Path(__file__).parent
    return digest(
        {
            "version": VERSION,
            "universe": manifest,
            "calendar_versions": {
                name: version(name) for name in ("exchange-calendars", "pandas-market-calendars")
            },
            "code": {
                file: (here / file).read_text(encoding="utf-8")
                for file in ("inputs.py", "model.py", "paper.py")
            },
        }
    )


def opening(doc, item, at, mode):
    validate_source(doc, mode)
    if (
        doc.get("subject") != item["id"]
        or doc["period"] != session(item["mic"], at, 1, 0)[0].isoformat()
    ):
        raise Unavailable("wrong_auction_identity")
    seen = instant(doc["available_at"])
    if not at <= instant(doc["published_at"]) <= seen <= at + timedelta(minutes=5):
        raise Unavailable("late_or_early_open")
    data = doc["data"]
    if instant(data["open_at"]) != at or data["currency"] != item["currency"]:
        raise Unavailable("wrong_auction_or_currency")
    if not at - timedelta(minutes=15) <= instant(data["fx_at"]) <= at:
        raise Unavailable("stale_or_future_open_fx")
    if item["currency"] == "USD" and data["fx"] != 1:
        raise Unavailable("usd_fx")
    for field in ("price", "fx", "split"):
        positive(data[field], field)
    number(data["net_dividend"], "net_dividend", 0)
    return data


def trade(book, key, item, units, price, at, order):
    """Lot-sized delta. Credit only simultaneous or earlier sales, including all costs."""
    buy = units > 0
    bps = COST_BPS["commission"] + COST_BPS["slippage"]
    bps += MARKETS[item["mic"]][3 if buy else 4]
    if item["currency"] != "USD":
        bps += COST_BPS["fx_non_usd"]
    lot = item["lot"]
    before = book["positions"].get(key, 0)
    if buy:
        affordable = math.floor(book["cash"] / (price * (1 + bps / 1e4) * lot)) * lot
        units = min(units, affordable)
        if not before:
            group = item["industry"]
            occupied = book["positions"]
            if len(occupied) >= 10 or sum(book["industries"][k] == group for k in occupied) >= 3:
                units = 0
    if not units:
        return
    fee = abs(units) * price * bps / 1e4
    book["cash"] -= units * price + fee
    if book["cash"] < -1e-7 or before + units < 0:
        raise ValueError("Invalid cash or position")
    book["cash"] = max(0.0, book["cash"])
    if before + units:
        book["positions"][key] = before + units
    else:
        book["positions"].pop(key)
    book["trades"].append(
        dict(
            id=key,
            at=stamp(at),
            decision=order["decision"],
            units=units,
            price_usd=price,
            cost_usd=fee,
            bps=bps,
        )
    )


def auctions(book, securities, observations, previous, cutoff, mode):
    groups = defaultdict(list)
    for key in sorted(book["positions"].keys() | book["pending"].keys()):
        item = securities[key]
        at = session(item["mic"], previous, 1, 1)[1]
        while at <= cutoff:
            groups[at].append(key)
            at = session(item["mic"], at, 1, 1)[1]
    for at, keys in sorted(groups.items()):
        batch = []
        for key in keys:
            old = book["positions"].get(key, 0)
            order = book["pending"].get(key)
            if not old and not order:
                continue
            if order and order["due"] != stamp(at):
                raise ValueError("Missed local opening")
            item = securities[key]
            doc = observations.get(stamp(at), {}).get(key)
            try:
                if not doc:
                    raise Unavailable("opening_absent")
                data = opening(doc, item, at, mode)
            except Unavailable as exc:
                if old:
                    raise ValueError(f"{key}: cannot verify held corporate actions") from exc
                book["events"].append(dict(at=stamp(at), id=key, event="expired", reason=str(exc)))
                del book["pending"][key]
                continue
            shares = old * data["split"]
            if not math.isclose(shares, round(shares), abs_tol=1e-8, rel_tol=0):
                raise ValueError("Unresolved cash in lieu")
            shares = round(shares)
            dividend = shares * data["net_dividend"] * data["fx"]
            if old:
                book["positions"][key] = shares
                book["cash"] += dividend
            book["events"].append(
                dict(
                    at=stamp(at),
                    id=key,
                    event="auction",
                    receipt=digest(doc),
                    split=data["split"],
                    dividend_usd=dividend,
                )
            )
            if order:
                price = data["price"] * data["fx"]
                desired = math.floor(order["budget"] / (price * item["lot"])) * item["lot"]
                # Odd residuals after splits may be sold when exiting.
                delta = desired - shares
                batch.append((delta > 0, key, delta, price, order))
                del book["pending"][key]
        for _, key, delta, price, order in sorted(batch):
            before = book["positions"].get(key, 0)
            trade(book, key, securities[key], delta, price, at, order)
            actual = book["positions"].get(key, 0) - before
            if delta != actual:
                book["events"].append(
                    dict(
                        at=stamp(at),
                        id=key,
                        event="unfilled",
                        units=delta - actual,
                        reason="cash_or_slot_limit",
                    )
                )


def mark(book, securities, panel, cutoff, mode):
    values, receipts = {}, {}
    for key, units in sorted(book["positions"].items()):
        obs = closing_quote(panel["quotes"].get(key, []), securities[key], cutoff, mode)
        q = obs["data"]
        values[key] = units * q["close"] * q["fx"]
        receipts[key] = digest(obs)
    nav = book["cash"] + sum(values.values())
    book["history"].append(
        dict(
            date=cutoff.date().isoformat(),
            nav=nav,
            cash=book["cash"],
            positions=book["positions"].copy(),
            values=values,
            receipts=receipts,
        )
    )
    return nav


def rebalance(book, securities, panel, cutoff, mode, nav, ablate):
    if book["pending"]:
        raise ValueError("Unresolved prior decision")
    result = select(securities, panel, cutoff, mode, book["positions"], ablate=ablate)
    result["orders"] = {}
    if result["targets"] is not None:
        for key in sorted(result["targets"].keys() | book["positions"].keys()):
            item = securities[key]
            target = result["targets"].get(key, 0)
            budget = target * nav
            if target:
                q = closing_quote(panel["quotes"][key], item, cutoff, mode)["data"]
                budget = min(budget, 0.005 * q["adv60_usd"])
            due = session(item["mic"], cutoff, 1, 1)[1]
            result["orders"][key] = dict(
                due=stamp(due), decision=stamp(cutoff), weight=target, budget=budget
            )
        book["pending"] = result["orders"].copy()
    book["decisions"].append(result)


def comparison(history, references, mode):
    """Common USD close dates only. Never fill gaps, splice other campaigns or rank them."""
    dates = [r["date"] for r in history]
    result = {}
    for name in (BENCHMARK, "IL-038", "IL-039"):
        rows = references.get(name, {})
        if len(dates) < 2 or any(d not in rows for d in dates):
            result[name] = {"status": "insufficient_dates"}
            continue
        levels = []
        for d in dates:
            obs = rows[d]
            validate_source(obs, mode)
            if obs.get("subject") != name or obs["period"] != d or obs["data"]["currency"] != "USD":
                raise ValueError("Reference series date or currency mismatch")
            if obs["data"]["kind"] != ("total_return" if name == BENCHMARK else "nav"):
                raise ValueError("Invalid reference basis")
            when, _ = decision_clock(d)
            if (
                not session("XNYS", when, 2, 0)[2]
                <= instant(obs["published_at"])
                <= instant(obs["available_at"])
            ):
                raise ValueError("Invalid reference publication date")
            levels.append(positive(obs["data"]["level"], "reference"))
        result[name] = {
            "status": "descriptive_only",
            "dates": dates,
            "return_pct": 100 * (levels[-1] / levels[0] - 1),
            "receipts": {d: digest(rows[d]) for d in dates},
        }
    return result


def native_comparisons(history):
    """Read the recorded IL-038 and IL-039 marks only as ex-post descriptive controls."""
    root = Path(__file__).resolve().parents[1]
    dates = [r["date"] for r in history]
    results = {}
    for slot, folder, strategy in (
        ("IL-038", "capital_cycle_state", "capital_cycle_inflection_2026"),
        ("IL-039", "buy_the_dip_state", "buy_the_dip_corpus_2026_v0"),
    ):
        path = root / folder / "ledger.json"
        if not path.is_file():
            results[slot] = {"status": "unavailable"}
            continue
        raw = path.read_bytes()
        book = json.loads(raw)
        if book["strategy_id"] != strategy or book["currency"] != "USD":
            raise ValueError("Invalid native comparison identity")
        series = {x["date"]: positive(x["nav"], "nav") for x in book["equity"]}
        if len(series) != len(book["equity"]):
            raise ValueError("Duplicate reference date")
        if len(dates) < 2 or not set(dates) <= series.keys():
            results[slot] = {"status": "insufficient_dates"}
            continue
        results[slot] = {
            "status": "descriptive_only",
            "dates": dates,
            "return_pct": 100 * (series[dates[-1]] / series[dates[0]] - 1),
            "ledger_sha256": hashlib.sha256(raw).hexdigest(),
        }
    return results


def verify_extension(old, new):
    """An extension must reproduce every prior decision, position, receipt and fill."""
    if any(old[k] != new[k] for k in ("mode", "strategy", "version", "contract_sha256")):
        raise ValueError("Mismatched prior journal")
    for variant, book in new["books"].items():
        prior = old["books"][variant]
        if prior["journal_sha256"] != digest(
            {k: v for k, v in prior.items() if k != "journal_sha256"}
        ):
            raise ValueError("Corrupt prior journal")
        if len(book["history"]) < len(prior["history"]):
            raise ValueError("Journal truncation")
        for field in ("decisions", "trades", "events", "history"):
            if book[field][: len(prior[field])] != prior[field]:
                raise ValueError(f"History changed: {field}")


def replay(bundle, previous_report=None):
    """Rebuild two isolated journals from immutable inputs, month-end to last supplied date."""
    mode = bundle["mode"]
    if bundle["strategy"] != STRATEGY or bundle["version"] != VERSION:
        raise ValueError("Wrong campaign or version")
    start, monthly = decision_clock(bundle["dates"][0])
    if not monthly:
        raise ValueError("Start on the last XNYS close of a month")
    universe = bundle["universe"]
    pin = contract(universe)
    if pin != bundle["contract_sha256"]:
        raise ValueError("Changed model or universe")
    securities, excluded = freeze(universe, start, mode)
    report = dict(
        strategy=STRATEGY,
        id="IL-R003",
        version=VERSION,
        mode=mode,
        contract_sha256=pin,
        universe_sha256=digest(universe),
        excluded=excluded,
        universe_size=len(securities),
        currency="USD",
        initial=INITIAL,
        production=False,
        books={},
    )
    for variant in ("full", "company_only"):
        book = dict(
            cash=INITIAL,
            positions={},
            pending={},
            events=[],
            decisions=[],
            trades=[],
            history=[],
            industries={k: s["industry"] for k, s in securities.items()},
        )
        previous = None
        for d in bundle["dates"]:
            cutoff, monthly = decision_clock(d)
            if previous:
                if session("XNYS", previous, 2, 1)[0] != cutoff.date():
                    raise ValueError("Missing or repeated XNYS session")
                auctions(book, securities, bundle["openings"], previous, cutoff, mode)
            nav = mark(book, securities, bundle["panel"], cutoff, mode)
            if monthly:
                rebalance(
                    book, securities, bundle["panel"], cutoff, mode, nav, variant == "company_only"
                )
            previous = cutoff
        book["journal_sha256"] = digest(book)
        report["books"][variant] = book
    primary, control = report["books"].values()
    history = primary["history"]
    complete = all(d["status"] != "abstain" for b in (primary, control) for d in b["decisions"])
    report["references"] = {}
    report["ablation_pp"] = None
    if complete and len(history) > 1:
        report["references"] = comparison(history, bundle.get("references", {}), mode)
        if mode == "research":
            report["references"].update(native_comparisons(history))
        report["ablation_pp"] = 100 * (history[-1]["nav"] - control["history"][-1]["nav"]) / INITIAL
    if previous_report is not None:
        verify_extension(previous_report, report)
    return report
