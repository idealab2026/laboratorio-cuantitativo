"""Forward-only competition journal. No broker, no historical performance import."""

from __future__ import annotations

import argparse
import copy
import json
import os
from datetime import timedelta
from pathlib import Path

from .feed import clock, collect
from .inputs import closing_quote, decision_clock, digest, freeze, instant, session, stamp
from .model import select
from .paper import INITIAL, auctions, contract, mark, rebalance

HERE = Path(__file__).parent
STATE = HERE / "ledger.json"
CAMPAIGN = "a9c2d4d9fa43c0d2409eaa04ef656d5318276c0e0cf9585eb8cb665ec2af93bc"
SCHEMA = "midas.il-r003.prospective.v1"
SLOT = "IL-R003"


def configuration():
    d = json.loads((HERE / "campaign.json").read_text())
    if digest(d) != CAMPAIGN:
        raise ValueError("Membership changed")
    start, monthly = decision_clock(d["start"])
    securities, excluded = freeze(d["universe"], start, "research")
    if not monthly or excluded != d["excluded"] or len(securities) != 8:
        raise ValueError("Unexpected coverage")
    return d, securities


def empty_book(securities):
    return dict(
        cash=INITIAL,
        positions={},
        pending={},
        events=[],
        decisions=[],
        trades=[],
        history=[],
        industries={k: s["industry"] for k, s in securities.items()},
    )


def seal(doc):
    doc["sha256"] = digest({k: v for k, v in doc.items() if k != "sha256"})
    return doc


def admit(now):
    config, securities = configuration()
    if not instant(config["universe"]["available_at"]) <= now < decision_clock(config["start"])[0]:
        raise ValueError("Invalid admission date")
    return seal(
        dict(
            schema=SCHEMA,
            id=SLOT,
            mode="paper",
            campaign=CAMPAIGN,
            admitted_at=stamp(now),
            inspections=[],
            stage=None,
            flow=None,
            closes=[],
            books={name: empty_book(securities) for name in ("full", "company_only")},
        )
    )


def verify(doc):
    config, securities = configuration()
    if (doc["schema"], doc["id"], doc["mode"], doc["campaign"]) != (
        SCHEMA,
        SLOT,
        "paper",
        CAMPAIGN,
    ):
        raise ValueError("Wrong competition")
    if doc["sha256"] != digest({k: v for k, v in doc.items() if k != "sha256"}):
        raise ValueError("Corrupt journal")
    first = instant(doc["admitted_at"])
    if (
        not instant(config["universe"]["available_at"])
        <= first
        < decision_clock(config["start"])[0]
    ):
        raise ValueError("Admission outside window")
    last = first
    for i, probe in enumerate(doc["inspections"]):
        at = instant(probe["at"])
        if (
            at < last
            or (i and at == last)
            or not 0 <= probe["ranked"] <= probe["quotes"] <= len(securities)
        ):
            raise ValueError("Invalid inspection")
        last = at
    dates = [c["date"] for c in doc["closes"]]
    if dates != sorted(set(dates)) or any(d < config["start"] for d in dates):
        raise ValueError("Non-monotone close")
    for date, entry in zip(dates, doc["closes"]):
        cutoff, monthly = decision_clock(date)
        if (
            not cutoff <= instant(entry["confirmed"]) < cutoff + timedelta(hours=2)
            or monthly != entry["monthly"]
        ):
            raise ValueError("Outside close window")
    if set(doc["books"]) != {"full", "company_only"}:
        raise ValueError("Missing control")
    for book in doc["books"].values():
        if [p["date"] for p in book["history"]] != dates or book["cash"] < 0:
            raise ValueError("Unmatched NAV")
        if not (set(book["positions"]) | set(book["pending"])) <= securities.keys():
            raise ValueError("Unregistered holding")
        if book["history"] and (
            book["history"][-1]["positions"] != book["positions"]
            or book["history"][-1]["cash"] != book["cash"]
        ):
            raise ValueError("Position mismatch")
        if not book["trades"] and (book["positions"] or book["cash"] != INITIAL):
            raise ValueError("Unexplained exposure")
        for p in book["history"]:
            if abs(p["nav"] - p["cash"] - sum(p["values"].values())) > 1e-6 or p["nav"] <= 0:
                raise ValueError("Unreconciled NAV")
        if [d["as_of"][:10] for d in book["decisions"]] != [
            c["date"] for c in doc["closes"] if c["monthly"]
        ]:
            raise ValueError("Unmatched decisions")
        for d in book["decisions"]:
            if d["status"] == "abstain" and (d["targets"] is not None or d["orders"]):
                raise ValueError("An abstention cannot issue orders")
        for trade in book["trades"]:
            if (
                trade["id"] not in securities
                or not any(
                    d["as_of"] == trade["decision"]
                    and d["orders"].get(trade["id"], {}).get("due") == trade["at"]
                    for d in book["decisions"]
                )
                or instant(trade["at"]) <= instant(trade["decision"])
            ):
                raise ValueError("Trade without prior order")
    return config, securities


def observe(doc, now, quotes, flow, issues, supplement):
    config, securities = verify(doc)
    panel = dict(
        quotes=quotes,
        statements=supplement["statements"],
        physical=copy.deepcopy(supplement["physical"]),
        capital=supplement["capital"],
    )
    if flow:
        panel["physical"]["US_REFINING"] = [flow]
    valid = {}
    for key, item in securities.items():
        try:
            valid[key] = closing_quote(quotes.get(key, []), item, now, "research")
        except (ValueError, TypeError, KeyError):
            continue
    selection = select(securities, panel, now, "research", doc["books"]["full"]["positions"])
    controls = select(
        securities, panel, now, "research", doc["books"]["company_only"]["positions"], ablate=True
    )
    check = dict(
        at=stamp(now),
        quotes=len(valid),
        ranked=len(selection["ranked"]),
        market_digest=digest(valid),
        evidence_digest=digest(panel),
        issues=issues,
        full=selection["status"],
        company_only=controls["status"],
        statements=sum(k.startswith("statement/") for k in selection["evidence"]),
        phases={k: v["phase"] for k, v in selection["industries"].items()},
        physical=flow["period"] if flow else None,
        blockers=selection["blockers"],
    )
    doc["flow"] = flow
    doc["inspections"].append(check)
    # A probe can never by itself submit a simulated order. Retain the latest
    # actual pre-cutoff observation only for tonight's matching XNYS session.
    d, _, closed = session("XNYS", now, 2, 0)
    cutoff, _ = decision_clock(str(d))
    if closed <= now <= cutoff and str(d) >= config["start"]:
        doc["stage"] = dict(date=str(d), at=stamp(now), panel=panel, proof=check["evidence_digest"])
    seal(doc)
    verify(doc)


def close(doc, now, supplement):
    config, securities = verify(doc)
    d, _, _ = session("XNYS", now, 2, 0)
    cutoff, monthly = decision_clock(str(d))
    if str(d) < config["start"] or not cutoff <= now < cutoff + timedelta(hours=2):
        return False
    if doc["closes"] and str(d) <= doc["closes"][-1]["date"]:
        return False
    stage = doc["stage"]
    if stage and stage["date"] == str(d):
        if (
            instant(stage["at"]) > cutoff
            or digest(stage["panel"]) != stage["proof"]
            or not any(
                c["at"] == stage["at"] and c["evidence_digest"] == stage["proof"]
                for c in doc["inspections"]
            )
        ):
            raise ValueError("Invalid pre-close observation")
        panel = stage["panel"]
        receipt = stage["proof"]
    else:
        # A late run cannot assign today's download to an earlier decision.
        panel = dict(quotes={}, physical={}, statements={}, capital={})
        receipt = None
    for name, book in doc["books"].items():
        if book["history"]:
            previous = decision_clock(book["history"][-1]["date"])[0]
            if (book["positions"] or book["pending"]) and session("XNYS", previous, 2, 1)[0] != d:
                raise ValueError("Reconcile missing held session before proceeding")
            auctions(book, securities, supplement["openings"], previous, cutoff, "research")
        nav = mark(book, securities, panel, cutoff, "research")
        if monthly:
            rebalance(book, securities, panel, cutoff, "research", nav, name == "company_only")
    doc["closes"].append(dict(date=str(d), monthly=monthly, confirmed=stamp(now), receipt=receipt))
    doc["stage"] = None
    seal(doc)
    verify(doc)
    return True


def report(doc):
    config, securities = verify(doc)
    latest = doc["inspections"][-1]
    book = doc["books"]["full"]
    # No return for idle time while data are missing. Only a verified paper
    # fill starts the comparable NAV window, from its preceding funded close.
    history = []
    if book["trades"]:
        first = book["trades"][0]["decision"][:10]
        history = [
            dict(date=p["date"], nav=p["nav"]) for p in book["history"] if p["date"] >= first
        ]
    last = book["decisions"][-1] if book["decisions"] else None
    return dict(
        schema=SCHEMA,
        id=SLOT,
        mode="paper",
        campaign=CAMPAIGN,
        ledger_sha256=doc["sha256"],
        admitted_at=doc["admitted_at"],
        first_review=config["start"],
        currency="USD",
        initial_capital=INITIAL,
        eligible=len(securities),
        last_check=latest,
        checks=len(doc["inspections"]),
        funded_closes=len(doc["closes"]),
        last_control=doc["closes"][-1]["date"] if doc["closes"] else None,
        last_decision=last["status"] if last else None,
        positions=len(book["positions"]),
        pending=len(book["pending"]),
        fills=len(book["trades"]),
        history=history,
        trades=[
            {k: t[k] for k in ("at", "id", "units", "price_usd", "cost_usd", "decision")}
            for t in book["trades"]
        ],
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("advance", "check", "report"))
    args = parser.parse_args()
    doc = json.loads(STATE.read_text())
    config, securities = verify(doc)
    if args.action == "advance":
        if os.environ.get("MIDAS_YAHOO_RIGHTS_CONFIRMED") != "true":
            raise ValueError("Market source not authorized")
        if contract(config["universe"]) != config["contract_sha256"]:
            raise ValueError("Model or calendar changed")
        extra = json.loads((HERE / "reviewed.json").read_text())
        now = clock()
        changed = close(doc, now, extra)
        if now.hour < 22:
            quotes, flow, issues = collect(securities, doc["flow"])
            observe(doc, clock(), quotes, flow, issues, extra)
            close(doc, clock(), extra)
            changed = True
        if changed:
            tmp = STATE.with_suffix(".tmp")
            tmp.write_text(json.dumps(doc, indent=2, sort_keys=True, allow_nan=False) + "\n")
            tmp.replace(STATE)
    print(json.dumps(report(doc), indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
