#!/usr/bin/env python3
"""MIDAS Debate Alpha: no-cost, deterministic multi-agent *research baseline*.

NOT a LangGraph/LLM implementation of TauricResearch TradingAgents.
Consumes only the institution's already captured and verified XNYS snapshots.
Signals after close, paper settlements from the shared opening observer.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import math
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from market_data.revisions import load_effective

SCHEMA = "idealab_debate_alpha_paper_v1"
CAPITAL = 100000.0
FEE = 0.001
SLIPPAGE = 0.0005
MAX_POSITIONS = 5
MAX_WEIGHT = 0.18
LOOKBACK = 6  # six dated closes = five observed close-to-close intervals
VERSION = "deterministic-debate-v1"
LEDGER = "multi_agent_state/ledger.json"
STATE_PATH = ROOT / LEDGER
OPEN_WINDOW = timedelta(minutes=30)
SNAPSHOT_DIR = ROOT / "market_data" / "snapshots"
CONFIG = {"version": VERSION, "capital_usd": CAPITAL, "fee_per_side": FEE,
          "slippage_per_side": SLIPPAGE, "max_positions": MAX_POSITIONS,
          "max_weight": MAX_WEIGHT, "lookback_closes": LOOKBACK,
          "rebalance_weekday": 4, "universe": "sp500_frozen_2026-09-29",
          "exec": "signal_after_close_next_session_open", "llm": False}
CONFIG_SHA = hashlib.sha256(json.dumps(CONFIG, sort_keys=True).encode()).hexdigest()


def sha(doc):
    clean = {k: v for k, v in doc.items() if k != "state_sha256"}
    payload = json.dumps(clean, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(payload.encode()).hexdigest()


def blank():
    doc = {"schema": SCHEMA, "version": VERSION, "config_sha256": CONFIG_SHA,
           "status": "not_started", "last_session": None, "cash": CAPITAL,
           "holdings": {}, "pending": None, "history": [], "decisions": [],
           "events": [], "source_chain": [], "state_sha256": None}
    doc["state_sha256"] = sha(doc)
    return doc


def validate(doc):
    if not isinstance(doc, dict) or set(doc) - {"cash_rights"} != set(blank()):
        raise ValueError("Unexpected debate ledger schema")
    if (doc["schema"] != SCHEMA or doc["version"] != VERSION or
            doc["config_sha256"] != CONFIG_SHA or doc["state_sha256"] != sha(doc)):
        raise ValueError("Wrong version or changed paper history")
    if not isinstance(doc["cash"], (int, float)) or not math.isfinite(doc["cash"]) or doc["cash"] < -1e-6:
        raise ValueError("Bad paper cash")
    if "cash_rights" in doc:
        from market_data import cash_rights
        if not isinstance(doc["cash_rights"], dict) or not doc["cash_rights"] or not doc["last_session"]:
            raise ValueError("Malformed Debate Alpha cash entitlement")
        cash_rights.value(doc, doc["last_session"])
    if not isinstance(doc["holdings"], dict) or len(doc["holdings"]) > MAX_POSITIONS:
        raise ValueError("Bad holdings")
    if not all(isinstance(v, (int, float)) and math.isfinite(v) and v > 0 for v in doc["holdings"].values()):
        raise ValueError("Invalid shares")
    if not all(isinstance(doc[k], list) for k in ("history", "decisions", "events", "source_chain")):
        raise ValueError("Malformed paper event lists")
    if doc["status"] == "not_started":
        if doc != blank():
            raise ValueError("Noncanonical unstarted ledger")
        return
    if doc["status"] != "prospective_paper" or not doc["history"] or not doc["last_session"]:
        raise ValueError("Unverifiable paper state")
    if doc["history"][-1]["session"] != doc["last_session"]:
        raise ValueError("NAV and session disagree")
    if len(doc["history"]) != len(doc["source_chain"]):
        raise ValueError("Missing daily source provenance")
    days = [r["session"] for r in doc["history"]]
    if days != sorted(set(days)):
        raise ValueError("Nonmonotonic sessions")
    if any(not math.isfinite(float(x["nav"])) or x["nav"] < 0 for x in doc["history"]):
        raise ValueError("Invalid NAV")
    if doc["pending"] is not None:
        q = doc["pending"]
        if (set(q) not in ({"decided_at", "targets"}, {"decided_at", "targets", "issued_at_utc", "target_session"}) or q["decided_at"] != doc["last_session"]
                or len(q["targets"]) > MAX_POSITIONS or len(set(q["targets"])) != len(q["targets"])):
            raise ValueError("Invalid frozen pending target")


def _finite(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def _returns(closes):
    return [b / a - 1 for a, b in zip(closes, closes[1:])]


def _stdev(xs):
    avg = sum(xs) / len(xs)
    return math.sqrt(sum((x-avg)**2 for x in xs) / len(xs))


def committee(frames):
    """Three verifiable agents + bull/bear debate. Fundamental/sentiment ABSTAIN.

    frames: ordered (session, verified market-source result), latest last.
    No future vendor reads, no model inference, no imputed fundamental/news facts.
    """
    if len(frames) < LOOKBACK:
        return {"targets": [], "reason": "WARMUP", "debate": []}
    recent = frames[-LOOKBACK:]
    dates = [x[0] for x in recent]
    if dates != sorted(set(dates)):
        raise ValueError("Source dates nonmonotonic")
    if "SPY" not in recent[0][1]["bars"] or any("SPY" not in x[1]["bars"] for x in recent):
        raise ValueError("Missing SPY reference price")
    spy = [x[1]["bars"]["SPY"]["close"] for x in recent]
    market_return = spy[-1] / spy[0] - 1
    candidates = []
    common = set.intersection(*(set(x[1]["bars"]) for x in recent)) - {"SPY"}
    for ticker in sorted(common):
        rows = [x[1]["bars"][ticker] for x in recent]
        closes = [x["close"] for x in rows]
        if not all(_finite(c) and c > 0 for c in closes):
            continue
        if closes[-1] < 5 or rows[-1]["volume"] < 100000:
            continue
        mom = closes[-1] / closes[0] - 1
        rel = mom - market_return
        vol = _stdev(_returns(closes))
        # Simulated experts operating on verifiable, dated inputs only.
        technical = mom > .01
        relative = rel > .005
        risk = vol <= .045
        bull = int(technical) + int(relative)
        bearish = (not risk) or mom < 0 or market_return <= 0
        approved = bull == 2 and risk and not bearish
        score = 0.5 * mom + 0.4 * rel - 0.5 * vol
        if approved:
            candidates.append((score, ticker, {"ticker": ticker, "technical": technical,
                 "relative_strength": relative, "risk": risk, "bull_votes": bull,
                 "bear_objection": bearish, "fundamental": "ABSTAIN_NO_PIT_DATA",
                 "sentiment": "ABSTAIN_NO_PIT_NEWS",
                 "momentum_5": round(mom, 8), "relative_5": round(rel, 8),
                 "daily_volatility_5": round(vol, 8), "score": round(score, 8)}))
    candidates.sort(key=lambda x: (-x[0], x[1]))
    chosen = candidates[:MAX_POSITIONS]
    return {"targets": [row[1] for row in chosen],
            "reason": "DEBATE_APPROVED" if chosen else "RISK_OR_SIGNAL_REJECTED",
            "benchmark_return_5": round(market_return, 8),
            "debate": [row[2] for row in chosen]}


def _price(bar, key):
    value = bar.get(key)
    if not _finite(value) or value <= 0:
        raise ValueError("Missing executable OHLC " + key)
    return float(value)


def _opening(state, session):
    return next((row for row in reversed(state["events"])
                 if row["session"] == session and row["event"] == "OPEN_OBSERVED"), None)


def freeze_open(state, source, market, now):
    """Freeze only a decision issued before this opening, with known prior prices."""
    validate(state)
    pending = state["pending"]
    previous = market["previous"]
    if (not pending or pending.get("target_session") != market["session"]
            or state["last_session"] != previous or source["base"]["session"] != previous):
        return None
    if not state["decisions"] or any(state["decisions"][-1].get(key) != pending[pending_key]
            for key, pending_key in (("session", "decided_at"), ("targets", "targets"),
                                     ("issued_at_utc", "issued_at_utc"), ("target_session", "target_session"))):
        raise ValueError("Debate Alpha pending signal does not match the recorded decision")
    issued = datetime.fromisoformat(pending["issued_at_utc"])
    available = datetime.fromisoformat(source["last_captured_at_utc"].replace("Z", "+00:00"))
    schedule = _schedule(previous, market["session"])
    prior_close = schedule.loc[previous, "market_close"].to_pydatetime()
    if not prior_close <= issued <= now < market["open"] or available > now:
        return None
    from market_data.revisions import unavailable_symbols
    original = set(state["holdings"]) | set(pending["targets"])
    excluded = original & unavailable_symbols(market["session"])
    required = original - excluded
    if not required or not required <= source["bars"].keys():
        return None
    return {"state_sha256": state["state_sha256"], "required_tickers": sorted(required),
            **({"suspended_symbols": sorted(excluded)} if excluded else {}),
            "previous_closes": {t: _price(source["bars"][t], "close") for t in sorted(required)},
            "source_view_sha256": source["view_sha256"]}


def settle_open(prior, frozen, lane, lock, now, market, quotes):
    """Apply the original portfolio rule atomically to contemporaneous prices."""
    from scripts.operational_clock import _quote_valid, verify_lock

    verify_lock(lock, market, now)
    validate(prior)
    validate(frozen)
    session = market["session"]
    receipt = _opening(prior, session)
    if receipt:
        if receipt["lock_sha256"] != lock["lock_sha256"]:
            raise ValueError("Conflicting Debate Alpha opening")
        return prior, "already_settled"
    if not market["open"] <= now <= market["open"] + OPEN_WINDOW:
        return prior, "opening_window_missed"
    if prior != frozen or prior["state_sha256"] != lane["state_sha256"]:
        return prior, "source_changed"
    pending = prior["pending"]
    if not pending or pending.get("target_session") != session:
        return prior, "no_frozen_signal"
    from market_data.revisions import unavailable_symbols
    original = set(prior["holdings"]) | set(pending["targets"])
    excluded = original & unavailable_symbols(session)
    if excluded != set(lane.get("suspended_symbols", [])):
        raise ValueError("Inconsistent Debate Alpha suspension evidence")
    required = original - excluded
    if required != set(lane["required_tickers"]) or required != set(lane["previous_closes"]):
        raise ValueError("Inconsistent frozen Debate Alpha targets")
    if any(t not in quotes or not _quote_valid(quotes[t], now, market) for t in required):
        return prior, "awaiting_fresh_quotes"
    if any(not .70 <= quotes[t]["price"] / lane["previous_closes"][t] <= 1.30 for t in required):
        return prior, "corporate_action_review_required"
    state = copy.deepcopy(prior)
    stamp = now.isoformat()

    def trade(ticker, shares, side):
        quote = quotes[ticker]
        price = quote["price"] * (1 + side * SLIPPAGE)
        fee = shares * price * FEE
        state["cash"] -= side * shares * price + fee
        state["events"].append({
            "session": session, "signal_session": pending["decided_at"],
            "event": "BUY" if side > 0 else "SELL", "ticker": ticker, "shares": shares,
            "price": price, "fee": fee, "quote_at_utc": quote["quote_at_utc"],
            "observed_at_utc": quote["observed_at_utc"], "recorded_at_utc": stamp,
            "lock_sha256": lock["lock_sha256"], "execution": "forward_observed_paper",
        })

    for ticker, shares in sorted(state["holdings"].items()):
        if ticker not in excluded:
            trade(ticker, shares, -1)
    state["holdings"] = {t:q for t,q in state["holdings"].items() if t in excluded}
    per_name = state["cash"] * MAX_WEIGHT
    for ticker in pending["targets"]:
        if ticker in excluded:
            continue
        fill = quotes[ticker]["price"] * (1 + SLIPPAGE)
        shares = math.floor(per_name / (fill * (1 + FEE)) * 1e6) / 1e6
        if shares <= 0 or shares * fill * (1 + FEE) > state["cash"] + 1e-7:
            raise ValueError("Infeasible bounded paper purchase")
        trade(ticker, shares, 1)
        state["holdings"][ticker] = shares
    state["events"].append({
        "session": session, "event": "OPEN_OBSERVED", "recorded_at_utc": stamp,
        "lock_sha256": lock["lock_sha256"], "source_commit": lock["source_commit"],
        "source_view_sha256": lane["source_view_sha256"],
        "prior_close_holdings": prior["holdings"], "prior_cash": prior["cash"],
        **({"suspended_symbols": sorted(excluded)} if excluded else {}),
    })
    state["pending"] = None
    state["state_sha256"] = sha(state)
    validate(state)
    return state, "settled_native_paper"


def step(prior, session, current, history_frames=(), *, now, target_session=None,
         recovery=False):
    """Mark a verified close. Earlier gaps never generate orders or signals."""
    validate(prior)
    if prior["last_session"] is not None and session <= prior["last_session"]:
        raise ValueError("Duplicate or retroactive paper session")
    if current["base"]["session"] != session or not current["effective_sha256"]:
        raise ValueError("Wrong verified market session")
    bars = current["bars"]
    if target_session and (len(bars) < 454 or "SPY" not in bars):
        raise ValueError("Insufficient verified common-source coverage")
    state = copy.deepcopy(prior)
    opening = _opening(state, session)
    if state["pending"]:
        if state["pending"]["targets"] or state["holdings"]:
            state["events"].append({"session": session, "event": "OPEN_CANCELLED",
                                    "signal_session": state["pending"]["decided_at"],
                                    "reason": "no_observed_open_execution"})
        state["pending"] = None
    from market_data import cash_rights
    converted = cash_rights.recognize(state, session, state["last_session"], positions="holdings")
    prior_positions = ({t:q for t,q in opening["prior_close_holdings"].items() if t not in converted}
                       if opening else state["holdings"])
    required = set(state["holdings"]) | set(prior_positions)
    if not required.issubset(bars):
        raise ValueError("Missing required exact-session marks")
    if opening and any(bars[symbol]["split"] for symbol in required):
        raise ValueError("Observed opening requires corporate action reconciliation")
    for symbol, quantity in sorted(prior_positions.items()):
        factor = float(bars[symbol]["split"])
        shares = quantity * factor if factor else quantity
        if factor:
            state["holdings"][symbol] = shares
        dividend = float(bars[symbol]["dividend"])
        if dividend:
            amount = shares * dividend
            state["cash"] += amount
            state["events"].append({"session": session, "event": "DIVIDEND",
                                    "ticker": symbol, "cash": amount})
    nav = state["cash"] + cash_rights.value(state, session) + sum(shares * _price(bars[sym], "close")
                              for sym, shares in state["holdings"].items())
    if not math.isfinite(nav) or nav < 0:
        raise ValueError("Invalid paper capital accounting")
    if target_session:
        result = committee(history_frames)
        issued = now.isoformat()
        if result["targets"] or state["holdings"]:
            state["pending"] = {"decided_at": session, "targets": result["targets"],
                                "issued_at_utc": issued, "target_session": target_session}
        # Seal every view used by future decisions. Existing decisions remain
        # untouched; a matching result alone cannot reconstruct their inputs.
        views = [{"session": day, "effective_sha256": source["effective_sha256"],
                  "view_sha256": source["view_sha256"],
                  "available_at_utc": source["last_captured_at_utc"]}
                 for day, source in history_frames[-LOOKBACK:]]
        for (day, source), view in zip(history_frames[-LOOKBACK:], views):
            available = datetime.fromisoformat(view["available_at_utc"].replace("Z", "+00:00"))
            if source["base"]["session"] != day or available.tzinfo is None or now.tzinfo is None or available > now:
                raise ValueError("Decision source was not available at issue time")
        if views and (views[-1]["session"] != session or
                      views[-1]["effective_sha256"] != current["effective_sha256"] or
                      views[-1]["view_sha256"] != current["view_sha256"]):
            raise ValueError("Decision lookback differs from current source")
        state["decisions"].append({
            "session": session, "issued_at_utc": issued, "target_session": target_session,
            "model": VERSION, "llm": False, "source_sha256": current["effective_sha256"],
            "source_views": views, **result,
        })
    mark = {"session": session, "nav": round(nav, 8),
            "cash": round(state["cash"], 8), "positions": len(state["holdings"]),
            "recorded_at_utc": now.isoformat()}
    if recovery:
        mark.update(recovered_close_only=True)
    state["history"].append(mark)
    state["source_chain"].append({"session": session, "sha256": current["effective_sha256"]})
    state["last_session"] = session
    state["status"] = "prospective_paper"
    state["state_sha256"] = sha(state)
    validate(state)
    return state


def _schedule(start, end):
    import pandas_market_calendars as calendars

    return calendars.get_calendar("XNYS").schedule(start_date=start, end_date=end)


def advance(prior, eligible, now, root=SNAPSHOT_DIR):
    """Bring forward close marks in calendar order, then decide only while timely."""
    session, previous, next_session, week_end = eligible
    validate(prior)
    last = prior["last_session"]
    if last == session:
        return prior
    if last and last >= session:
        raise ValueError("Debate Alpha ledger is ahead of the eligible close")
    schedule = _schedule(last or session, next_session)
    if now >= schedule.loc[next_session, "market_open"].to_pydatetime():
        raise ValueError("Decision window already closed")
    days = [stamp.date().isoformat() for stamp in schedule.index]
    if last and (days[0] != last or days[-3] != previous):
        raise ValueError("Unexpected gap in Debate Alpha trading calendar")

    def snapshot(day):
        source = load_effective(root, day)
        if datetime.fromisoformat(source["last_captured_at_utc"].replace("Z", "+00:00")) > now:
            raise ValueError("Debate Alpha source unavailable at decision time")
        return source

    state = prior
    for day in days[1:-2]:
        state = step(state, day, snapshot(day), now=now, recovery=True)
    frames = []
    current = snapshot(session)
    if week_end:
        lookback = _schedule((datetime.fromisoformat(session) - timedelta(days=30)).date(), session)
        days = [stamp.date().isoformat() for stamp in lookback.index[-LOOKBACK:]]
        frames = [(day, snapshot(day) if day != session else current) for day in days]
    return step(state, session, current, frames, now=now,
                target_session=next_session if week_end else None)


def verify_published():
    """Confirm observed fills and their receipts survived publication."""
    import subprocess

    local = json.loads(STATE_PATH.read_text(encoding="utf-8"))
    remote = json.loads(subprocess.check_output(
        ["git", "show", "origin/main:" + LEDGER], cwd=ROOT, text=True))
    validate(local)
    validate(remote)
    evidence = [row for row in local["events"] if "lock_sha256" in row]
    published = [row for row in remote["events"] if "lock_sha256" in row]
    if published[:len(evidence)] != evidence:
        raise ValueError("Published Debate Alpha opening evidence differs")


def observed_openings(state, session=None):
    """Minimal journal projection. Never expose pending choices or infer a fill."""
    groups = {}
    receipts = {}
    for event in state["events"]:
        day, kind = event["session"], event["event"]
        if session is not None and day != session:
            continue
        if kind == "OPEN_OBSERVED":
            if day in receipts:
                raise ValueError("Duplicate opening receipt")
            receipts[day] = event
        elif kind in ("BUY", "SELL"):
            groups.setdefault(day, []).append(event)
    openings = []
    for day, fills in groups.items():
        receipt = receipts.get(day)
        if not receipt or len(fills) > 2 * MAX_POSITIONS:
            raise ValueError("Missing or invalid opening receipt")
        seen, actions = set(), []
        for e in fills:
            key = e["event"], e["ticker"]
            if (key in seen or e["execution"] != "forward_observed_paper"
                    or e["lock_sha256"] != receipt["lock_sha256"]
                    or e["recorded_at_utc"] != receipt["recorded_at_utc"]):
                raise ValueError("Conflicting opening evidence")
            seen.add(key)
            actions.append({"side": e["event"].lower(), "quantity": e["shares"],
                            **{k: e[k] for k in ("ticker", "price", "fee", "quote_at_utc", "observed_at_utc")}})
        openings.append({"date": day, "actions": actions,
                         **{k: receipt[k] for k in ("lock_sha256", "source_commit", "recorded_at_utc")}})
    return openings


def public_report(state):
    """Minimal paper-only projection. This is not a trading or ranking gate."""
    validate(state)
    if state["status"] == "not_started":
        return {"schema": "idealab_debate_public_v1", "status": "unavailable"}
    import re
    history = []
    for mark, source in zip(state["history"], state["source_chain"]):
        day = mark.get("session")
        if (not isinstance(source, dict) or not isinstance(day, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", day)
                or source.get("session") != day
                or not re.fullmatch(r"[a-f0-9]{64}", source.get("sha256", ""))
                or not _finite(mark.get("cash")) or mark["cash"] < 0
                or not _finite(mark.get("nav")) or mark["nav"] <= 0
                or type(mark.get("positions")) is not int or not 0 <= mark["positions"] <= MAX_POSITIONS):
            raise ValueError("Invalid public paper mark or source lineage")
        history.append({"date": day, "nav": mark["nav"], "cash": mark["cash"],
                        "positions": mark["positions"],
                        "recovered_close_only": mark.get("recovered_close_only") is True})
    last = history[-1]
    fills = [e for e in state["events"] if e.get("event") in ("BUY", "SELL")]
    if any(e.get("execution") != "forward_observed_paper" or not e.get("lock_sha256") for e in fills):
        raise ValueError("Paper fill lacks observed execution evidence")
    # After an observed opening, today's holdings differ legitimately from the
    # previous close. Preserve the last close NAV and do not invent a new mark.
    post_close_fills = [e for e in fills if e.get("session", "") > last["date"]]
    openings = [e for e in state["events"] if e.get("event") == "OPEN_OBSERVED" and e.get("session", "") > last["date"]]
    if post_close_fills:
        if (len(openings) != 1 or any(e.get("session") != openings[0].get("session") or
            e.get("lock_sha256") != openings[0].get("lock_sha256") for e in post_close_fills)):
            raise ValueError("Later fills lack a matching opening receipt")
        opening = openings[0]
        if (not _finite(opening.get("prior_cash")) or abs(opening["prior_cash"]-last["cash"]) > 0.000001
                or not isinstance(opening.get("prior_close_holdings"), dict)
                or len(opening["prior_close_holdings"]) != last["positions"]):
            raise ValueError("Opening receipt disagrees with last close")
        expected_cash = opening["prior_cash"]
        expected_holdings = dict(opening["prior_close_holdings"])
        for fill in post_close_fills:
            ticker, quantity, price, fee = (fill.get(k) for k in ("ticker", "shares", "price", "fee"))
            if (not isinstance(ticker, str) or not all(_finite(v) for v in (quantity, price, fee))
                    or quantity <= 0 or price <= 0 or fee < 0):
                raise ValueError("Invalid observed opening fill")
            direction = 1 if fill["event"] == "BUY" else -1
            expected_cash -= direction * quantity * price + fee
            expected_holdings[ticker] = expected_holdings.get(ticker, 0) + direction * quantity
            if abs(expected_holdings[ticker]) < 0.0000001:
                del expected_holdings[ticker]
        if (abs(expected_cash-state["cash"]) > 0.000001 or set(expected_holdings) != set(state["holdings"])
                or any(abs(v-state["holdings"][k]) > 0.000001 for k,v in expected_holdings.items())):
            raise ValueError("Observed opening does not reconcile to current ledger")
    elif (abs(last["cash"] - state["cash"]) > 0.000001
            or last["positions"] != len(state["holdings"])):
        raise ValueError("Last paper mark disagrees with ledger")
    return {"schema": "idealab_debate_public_v1", "status": "paper",
            "ledger_sha256": state["state_sha256"], "initial_capital": CAPITAL,
            "last_session": state["last_session"], "history": history,
            "positions": last["positions"], "fills": len(fills),
            "openings": observed_openings(state),
            "post_close_opening": bool(post_close_fills),
            "pending_targets": len(state["pending"]["targets"]) if state["pending"] else 0}


def _unchanged_spy_after_additions(source, session, recorded):
    """Prove the SPY row was already present at the recorded revision.

    load_effective validates the complete append-only chain and only permits
    filling missing symbols. Never use a later recovery of SPY itself, or a
    matching price alone, as evidence for an earlier benchmark observation.
    """
    base = source.get("base", {})
    chain = source.get("revision_hashes")
    original = base.get("bars", {}).get("SPY")
    return (base.get("session") == session
            and isinstance(chain, list) and bool(chain)
            and chain[-1] == source.get("effective_sha256")
            and bool(recorded) and (recorded == base.get("sha256") or recorded in chain[:-1])
            and isinstance(original, dict) and original.get("date") == session
            and original == source.get("bars", {}).get("SPY"))


def benchmark_report(state, root=SNAPSHOT_DIR, loader=load_effective):
    """Same-session SPY reference, not a trade or a certified comparison.

    Buy-and-hold normalization starts at the first close; distributions after
    that close are held as cash. No dealing costs, reinvestment or fills are
    assumed. A missing mark, changed SPY bar or unrelated source suppresses
    the entire reference. Only this read-only projection accepts later additions.
    """
    validate(state)
    if state["status"] != "prospective_paper":
        return None
    marks = []
    cash = 0.0
    shares = None
    for mark, identity in zip(state["history"], state["source_chain"]):
        session = mark["session"]
        source = loader(root, session)
        recorded = identity.get("sha256")
        if (identity.get("session") != session or not recorded or
                (source.get("effective_sha256") != recorded and
                 not _unchanged_spy_after_additions(source, session, recorded))):
            raise ValueError("Benchmark source differs from paper ledger")
        bar = source.get("bars", {}).get("SPY")
        if not isinstance(bar, dict):
            raise ValueError("Missing SPY benchmark mark")
        close, dividend, split = bar.get("close"), bar.get("dividend"), bar.get("split")
        if (not _finite(close) or close <= 0 or not _finite(dividend) or dividend < 0
                or not _finite(split) or split != 0):
            raise ValueError("SPY benchmark needs reviewed prices and corporate actions")
        if shares is None:
            shares = CAPITAL / close
        else:
            cash += shares * dividend
        marks.append({"date": session, "nav": round(shares * close + cash, 8)})
    return {"symbol": "SPY", "method": "first_close_hold_dividends_cash_no_costs",
            "first_session": marks[0]["date"], "last_session": marks[-1]["date"],
            "initial_capital": CAPITAL, "history": marks}


def forward_competition_report(state, root=SNAPSHOT_DIR, loader=load_effective, now=None):
    """Provisional paper participation from a real forward decision and close.

    Holding cash is a valid decision; it does not imply a fill. Past paper marks
    are not reclassified as prospective competition performance. A first buy
    still needs a witnessed opening receipt and no prediction is certified.
    """
    validate(state)
    if state["status"] != "prospective_paper" or not state["decisions"]:
        return None
    decision = state["decisions"][0]
    day, target = decision.get("session"), decision.get("target_session")
    prior = next((h for h in state["history"] if h["session"] == day),None)
    provenance = next((s for s in state["source_chain"] if s["session"] == day),None)
    if (not prior or not provenance or prior.get("positions") != 0 or
            abs(prior.get("cash",0)-CAPITAL)>0.000001 or abs(prior.get("nav",0)-CAPITAL)>0.000001 or
            decision.get("targets") != [] or decision.get("source_sha256") != provenance.get("sha256") or
            any(e.get("event") in ("BUY","SELL") and e.get("session", "")<=day for e in state["events"])):
        return None
    issued=datetime.fromisoformat(decision["issued_at_utc"].replace("Z", "+00:00"))
    now=now or datetime.now(timezone.utc)
    if issued.tzinfo is None or now.tzinfo is None or issued>now:
        return None
    schedule=_schedule(day,target)
    sessions=[i.date().isoformat() for i in schedule.index]
    if sessions != [day,target]:
        return None
    if not schedule.loc[day,"market_close"].to_pydatetime() <= issued < schedule.loc[target,"market_open"].to_pydatetime():
        return None
    source=loader(root,day)
    available=datetime.fromisoformat(source["last_captured_at_utc"].replace("Z", "+00:00"))
    if (source["effective_sha256"] != decision["source_sha256"] or available.tzinfo is None or available>issued):
        return None
    result={"status":"awaiting_first_close","target_session":target,
            "decision_issued_at_utc":issued.isoformat(),"first_session":None,
            "history":[],"return_pct":None,"day_return_pct":None,"initial_capital":CAPITAL,
            "comparison_eligible":False,"scientific_validation":False}
    # Only a genuinely recorded post-decision close may start a competition
    # curve. The close-only recovery of a missed session cannot start it.
    for mark in state["history"]:
        if mark["session"] < target or mark.get("recovered_close_only") is True or not mark.get("recorded_at_utc"):
            continue
        session=mark["session"]
        schedule=_schedule(session,(datetime.fromisoformat(session)+timedelta(days=10)).date())
        days=[i.date().isoformat() for i in schedule.index]
        if len(days)<2 or days[0]!=session:
            continue
        stamp=datetime.fromisoformat(mark["recorded_at_utc"].replace("Z", "+00:00"))
        if stamp.tzinfo is None or stamp>now or not schedule.loc[session,"market_close"].to_pydatetime() <= stamp < schedule.loc[days[1],"market_open"].to_pydatetime():
            continue
        if mark.get("positions")!=0 or abs(mark.get("cash",0)-CAPITAL)>0.000001 or abs(mark.get("nav",0)-CAPITAL)>0.000001:
            # This path starts only with the known cash decision. A future
            # observed-buy admission requires its own independent proof.
            return result
        relevant=[h for h in state["history"] if h["session"]>=session]
        for later in relevant:
            recorded=later.get("recorded_at_utc")
            if not recorded:
                return result
            recorded=datetime.fromisoformat(recorded.replace("Z", "+00:00"))
            later_day=later["session"]
            later_schedule=_schedule(later_day,later_day)
            if (recorded.tzinfo is None or recorded>now or later_schedule.empty or
                    later_schedule.loc[later_day,"market_close"].to_pydatetime()>recorded):
                return result
        events=[e for e in state["events"] if e.get("event") in ("BUY","SELL") and e.get("session", "")>=session]
        for fill in events:
            if not any(e.get("event")=="OPEN_OBSERVED" and e.get("session")==fill.get("session") and
                       e.get("lock_sha256")==fill.get("lock_sha256") for e in state["events"]):
                return result
        history=[{"date":h["session"],"nav":h["nav"],"recovered_close_only":h.get("recovered_close_only") is True} for h in relevant]
        last=history[-1]["nav"];previous=history[-2]["nav"] if len(history)>1 else CAPITAL
        result.update(status="paper_active",first_session=session,history=history,
                      return_pct=100*(last/CAPITAL-1),day_return_pct=100*(last/previous-1))
        break
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--check", action="store_true")
    group.add_argument("--daily", action="store_true")
    group.add_argument("--public-report", action="store_true")
    args = parser.parse_args()
    if args.public_report:
        try:
            doc = json.loads(STATE_PATH.read_text(encoding="utf-8"))
            report = public_report(doc)
            if report["status"] == "paper":
                try:
                    report["benchmark"] = benchmark_report(doc)
                except (OSError, ValueError, KeyError, TypeError, AttributeError, ImportError):
                    report["benchmark"] = None
                try:
                    report["forward_competition"] = forward_competition_report(doc) if report["benchmark"] else None
                except (OSError, ValueError, KeyError, TypeError, AttributeError, ImportError):
                    report["forward_competition"] = None
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            report = {"schema": "idealab_debate_public_v1", "status": "unavailable"}
        print(json.dumps(report, sort_keys=True, allow_nan=False))
        return
    if args.check:
        validate(blank())
        if STATE_PATH.exists():
            validate(json.loads(STATE_PATH.read_text(encoding="utf-8")))
        print(json.dumps({"status": "PASS", "model": VERSION, "llm": False,
                          "external_inference_cost": 0}))
        return
    # An eligible, completed XNYS session is decided by existing MIDAS calendar.
    from timesfm_strategy.run import calendar
    now = datetime.now(timezone.utc)
    try:
        eligible = calendar(now)
    except ValueError as exc:
        if str(exc) != "Next session already open: refuse hindsight":
            raise
        print(json.dumps({"status": "waiting_for_next_eligible_close"}))
        return
    if not eligible:
        raise ValueError("No newly closed XNYS session")
    session = eligible[0]
    prior = (json.loads(STATE_PATH.read_text(encoding="utf-8"))
             if STATE_PATH.exists() else blank())
    state = advance(prior, eligible, now)
    if state != prior:
        if calendar() != eligible:
            raise ValueError("Debate Alpha publication window expired")
        from scripts.operational_clock import _write
        _write(STATE_PATH, state)
    print(json.dumps({"status": "prospective_paper", "session": session,
                      "nav": state["history"][-1]["nav"],
                      "positions": len(state["holdings"]),
                      "pending_targets": len(state["pending"]["targets"]) if state["pending"] else None,
                      "llm": False}))


if __name__ == "__main__":
    main()
