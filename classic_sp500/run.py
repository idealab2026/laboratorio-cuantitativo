"""S&P 500 classic indicator campaign. Prospective next-open paper; no broker.

The daily and weekly books share the same 503 frozen constituent symbols.
Legacy eight-stock histories remain separate and unchanged.
"""
from __future__ import annotations

import argparse
import copy
import importlib.util
import json
import math
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "paper_demo"))
from market_data.consume import canonical as canonical_ohlc
from strategies import signal
from classic_sp500 import ichimoku
from classic_sp500.corporate_actions import (apply_merger, portfolio_nav, required_claim_quotes,
    valuation_metadata, inactive_mark, settle_reviewed_claims)

spec = importlib.util.spec_from_file_location("timesfm_market_lib", ROOT / "timesfm_strategy/run.py")
market = importlib.util.module_from_spec(spec)
spec.loader.exec_module(market)

ENGINE = "classic_sp500_next_open_v2"
BENCHMARK = "benchmark_spy"
CAMPAIGN = "classic_sp500_us_2026"

# Public issuer-confirmed *same security* ticker transition, not a portfolio
# substitution. SEC 2026-10-06 8-K: https://www.sec.gov/Archives/edgar/data/
# 2041610/000110465926113913/tm2626659d7_8k.htm
# Skydance Class B moved Nasdaq->NYSE, ticker PSKY->SKYD effective Oct 6.
# Only the market-data identity changes; books preserve their frozen IDs,
# cost basis, positions, stop/target and prior equity unchanged.
VERIFIED_TICKER_RENAMES = {"PSKY": ("SKYD", "2026-10-06")}


def verified_price_symbol(ticker, session):
    change = VERIFIED_TICKER_RENAMES.get(ticker)
    return change[0] if change and session >= change[1] else None



def verify_config(config):
    if (config.get("name") != "MIDAS_classic_SP500_forward_2026"
            or config.get("currency") != "USD"
            or config.get("initial_capital") != 100000
            or config.get("universe_file") != "weekly_ml/universe_sp500_2026-09-29.csv"):
        raise ValueError("Invalid common-universe forward classic campaign")
    universe = market.load_universe(config["universe_file"])
    if len(universe) != 503:
        raise ValueError("Expected frozen 503 constituents")
    p = config["execution"]
    if not (.85 <= p["minimum_eligible_coverage"] <= 1
            and 0 < p["max_positions"] <= 15
            and 0 < p["capital_fraction"] <= 1
            and 0 < p["max_weight"] <= 1):
        raise ValueError("Risk settings invalid")
    return universe


def new_book(capital):
    return {"cash": capital, "nav": capital, "positions": {}, "pending": {},
            "trades": [], "events": [], "equity": [], "signal_counts": []}


def validate_state(state, config):
    expected = set(config["strategies"]) | {BENCHMARK}
    if (state.get("engine") != ENGINE or state.get("config_hash") != market.digest(config)
            or state.get("currency") != "USD" or set(state.get("books", {})) != expected
            or not state.get("first_session") or not state.get("last_session")):
        raise ValueError("Foreign classic S&P 500 portfolio ledger")
    for name, book in state["books"].items():
        if ichimoku.before_first_close(name, book, state["last_session"], config["initial_capital"]):
            continue
        if not book["equity"]:
            raise ValueError("Book lacks observed latest NAV")
        latest = book["equity"][-1]["date"]
        paused = book.get("paused_missing_quotes")
        if paused:
            if (latest >= state["last_session"]
                    or paused.get("last_valued_session") != latest
                    or not paused.get("since")
                    or not paused.get("missing_tickers")):
                raise ValueError("Invalid unpriced book quarantine")
        elif latest != state["last_session"]:
            raise ValueError("Book lacks observed latest NAV")


def rank_signals(config, panel, session):
    """One causal decision on each eligible constituent with a dated bar."""
    universe = verify_config(config)
    coverage = {t: "no_current_bar" for t in universe}
    eligible = {}
    for ticker in universe:
        frame = panel.get(ticker)
        if frame is None or len(frame) < 80:
            coverage[ticker] = "short_or_absent_history"
            continue
        try:
            # The dated close alone does not make the instrument tradeable:
            # a missing/zero Open or invalid OHLC must not freeze new BUYs.
            # Keep such symbols in the frozen 503 denominator and record
            # them explicitly as unavailable, without substituting prices.
            market._last_row(frame, session, ticker)
        except (ValueError, TypeError, KeyError):
            coverage[ticker] = "missing_current_close"
            continue
        try:
            _dated_bar(frame, session, ticker)
        except (ValueError, TypeError, KeyError, OverflowError):
            coverage[ticker] = "invalid_current_ohlc"
            continue
        eligible[ticker] = [
            {"date": str(idx.date()), "open": float(row["Open"]),
             "high": float(row["High"]), "low": float(row["Low"]),
             "close": float(row["Close"]), "volume": float(row["Volume"])}
            for idx, row in frame.tail(300).iterrows()]
        coverage[ticker] = "evaluated"
    needed = math.ceil(len(universe) * config["execution"]["minimum_eligible_coverage"])
    if len(eligible) < needed:
        raise ValueError(f"S&P500 insufficient dated data {len(eligible)}/{len(universe)}")
    orders = {}
    for name, strategy in config["strategies"].items():
        if name in ichimoku.BOOKS:
            continue  # strict XNYS window and the verified current bar in close_decisions
        mode = strategy["kind"]
        ranked = []
        for count, (ticker, rows) in enumerate(eligible.items(), start=1):
            status = signal(mode, rows, strategy.get("params") or {})
            if os.environ.get("GITHUB_ACTIONS") == "true" and (count % 100 == 0 or count == len(eligible)):
                print(f"{session} {name}: {count}/{len(eligible)} evaluadas (última: {ticker})", flush=True)
            if status == "hold":
                continue
            # Deterministic ex-ante priority among same-session buy signals.
            # For long strategies, 21-session momentum is a tie-breaker, not
            # an additional retroactively optimised prediction.
            momentum = rows[-1]["close"] / rows[-22]["close"] - 1
            ranked.append((ticker, status, float(momentum)))
        orders[name] = sorted(ranked, key=lambda x: (-x[2], x[0]))
    # Record only rule hits. A symbol in the evaluated set without a hit had
    # no rule trigger. These are raw decisions, before portfolio constraints.
    hits = {name: {ticker: side for ticker, side, _ in rows}
            for name, rows in orders.items()}
    return orders, {"eligible": len(eligible), "total": len(universe),
                    "rule_trace": {"evaluated": sorted(eligible), "hits": hits},
                    "missing": {t: reason for t, reason in coverage.items() if reason != "evaluated"},
                    "ticker_coverage_pct": round(len(eligible) / len(universe) * 100, 3)}


def _weekly_window(config, day):
    if ichimoku.WEEKLY_BOOK in config.get("strategies", {}) and day >= ichimoku.FIRST_CLOSE:
        return ichimoku.weekly_window(day)
    return ()


def _daily_start(config, day):
    return (datetime.fromisoformat(day) - timedelta(
        days=config["execution"]["history_calendar_days"])).date().isoformat()


def close_decisions(config, frames, day, today):
    weeks = _weekly_window(config, day)
    # Share a single download. Extra weekly history must not alter the warm-up
    # or indicator values of any pre-existing strategy.
    daily = frames
    if weeks:
        start = _daily_start(config, day)
        daily = {t: frame.loc[frame.index >= start] for t, frame in frames.items()
                 if frame is not None}
    decisions, coverage = rank_signals(config, daily, day)
    if ichimoku.BOOK in config["strategies"] and day >= ichimoku.FIRST_CLOSE:
        universe = verify_config(config)
        needed = math.ceil(len(universe) * config["execution"]["minimum_eligible_coverage"])
        rows, trace = ichimoku.scan(universe, frames, day, today, needed)
        decisions[ichimoku.BOOK] = rows
        coverage[ichimoku.BOOK] = trace
    if weeks:
        universe = verify_config(config)
        needed = math.ceil(len(universe) * config["execution"]["minimum_eligible_coverage"])
        rows, trace = ichimoku.scan(universe, frames, day, today, needed, weekly=True)
        decisions[ichimoku.WEEKLY_BOOK] = rows
        coverage[ichimoku.WEEKLY_BOOK] = trace
    return decisions, coverage


def frozen_orders(config, name, signal_rows, positions, date):
    if name == BENCHMARK:
        return {"SPY": {"side": "buy", "signal_date": date}} if "SPY" not in positions else {}
    if name == "buy_hold_equal_weight":
        return {ticker: {"side": "buy", "signal_date": date}
                for ticker, action, _ in signal_rows if action == "buy" and ticker not in positions}
    pending = {ticker: {"side": "sell", "signal_date": date}
               for ticker, action, _ in signal_rows if action == "sell" and ticker in positions}
    slots = max(0, config["execution"]["max_positions"] - len(positions) + len(pending))
    entries = [ticker for ticker, action, _ in signal_rows
               if action == "buy" and ticker not in positions][:slots]
    for ticker in entries:
        pending[ticker] = {"side": "buy", "signal_date": date}
    return pending


# The cash-admission gate applies only to NEW decisions at or after this
# close. Older decisions and their execution policy remain immutable.
CASH_PREFLIGHT_SESSION = "2026-12-08"


def entry_budget(config, name, nav, count):
    p = config["execution"]
    if name == "buy_hold_equal_weight":
        return nav * p["capital_fraction"] / 503
    return min(nav * p["capital_fraction"] / count,
               nav * (p["capital_fraction"] if name == BENCHMARK else p["max_weight"]))


def funded_orders(config, name, signal_rows, book, day, *, close_bars=None):
    """Distinguish raw rule hits from new full-budget paper orders.

    Reserve the actual spendable cash once across the original candidate set.
    Pending sells can provide estimated, NOT spendable, cash; purchases
    depending on these proceeds/slots are conditional. Never use receivables
    or a subsequent market price. Preserve the existing full-budget sizing
    policy (including its original denominator); recheck at observed open.
    """
    pending = frozen_orders(config, name, signal_rows, book["positions"], day)
    if day < CASH_PREFLIGHT_SESSION:
        return pending
    buys = sorted(t for t, order in pending.items() if order["side"] == "buy")
    if not buys:
        return pending
    p = config["execution"]
    cash, nav = float(book["cash"]), float(book["nav"])
    if not all(math.isfinite(x) and x >= 0 for x in (cash, nav)):
        raise ValueError("Invalid cash or NAV at signal admission")
    count = len(buys)
    budget = entry_budget(config, name, nav, count)
    estimates = {}
    for ticker, order in pending.items():
        if order["side"] != "sell":
            continue
        row = (close_bars or {}).get(ticker, {})
        px = row.get("close")
        qty = book["positions"][ticker].get("shares")
        if (type(px) in (int, float) and math.isfinite(px) and px > 0
                and type(qty) in (int, float) and math.isfinite(qty) and qty > 0):
            estimates[ticker] = qty * px * (1 - p["slippage"]) * (1 - p["commission"])
    # Cash is reserved cumulatively in the existing alphabetical execution
    # order. A skipped symbol never increases another symbol's allocation.
    remaining_cash = cash
    remaining_sale_estimate = sum(estimates.values())
    free_slots = (503 if name == "buy_hold_equal_weight" else
                  1 if name == BENCHMARK else max(0, p["max_positions"] - len(book["positions"])))
    funded = 0
    for ticker in buys:
        slot_depends_on_sale = funded >= free_slots
        total = remaining_cash + remaining_sale_estimate
        reason = None
        if budget < p["minimum_notional"]:
            reason = "below_minimum_notional_preflight"
        elif budget > total + 1e-7:
            reason = "insufficient_cash_preflight"
        elif slot_depends_on_sale and funded >= free_slots + len(estimates):
            reason = "no_verified_sale_to_free_slot_preflight"
        if reason:
            del pending[ticker]
            event = {"date": day, "ticker": ticker, "type": "signal_discarded",
                     "side": "buy", "reason": reason, "required_cash": budget,
                     "available_cash": remaining_cash,
                     "estimated_sale_proceeds": remaining_sale_estimate,
                     "allocation_count": count}
            book["events"].append(event)
            continue
        from_cash = min(remaining_cash, budget)
        conditional = slot_depends_on_sale or from_cash + 1e-7 < budget
        pending[ticker]["cash_preflight"] = {
            "mode": "conditional_on_sales" if conditional else "cash_reserved",
            "allocation_count": count, "estimated_budget": budget,
        }
        remaining_cash = max(0.0, remaining_cash - from_cash)
        remaining_sale_estimate = max(0.0, remaining_sale_estimate - (budget - from_cash))
        funded += 1
    return pending


def _freeze_book(config, name, book, day, decisions, *, close_bars=None, recorded_at=None):
    if name == ichimoku.WEEKLY_BOOK:
        # Mark daily and monitor open risk, but never refresh a weekly
        # signal or roll an expired order forward on an intermediate close.
        if name not in decisions or not _weekly_window(config, day):
            book["pending"] = {}
            return
        book["last_signal_session"] = day
    book["pending"] = funded_orders(config, name, decisions.get(name, []), book, day,
                                    close_bars=close_bars)
    count = {"date": day, "buys": sum(o["side"] == "buy" for o in book["pending"].values())}
    if recorded_at is not None:
        count["recorded_at_utc"] = recorded_at
    book["signal_counts"].append(count)


def initialize(config, date, orders, diagnostic):
    verify_config(config)
    books = {}
    for name in [*config["strategies"], BENCHMARK]:
        book = new_book(float(config["initial_capital"]))
        _freeze_book(config, name, book, date, orders)
        book["equity"] = [{"date": date, "nav": book["nav"]}]
        books[name] = book
    return {"schema_version": 1, "strategy_id": CAMPAIGN, "engine": ENGINE,
            "config_hash": market.digest(config), "currency": "USD",
            "initial_capital": config["initial_capital"],
            "first_session": date, "last_session": date,
            "coverage": [{"date": date, **diagnostic}],
            "books": books}


def _close_position(book, ticker, value, day, config, reason):
    pos = book["positions"].pop(ticker)
    price = market._positive(value, "sale") * (1 - config["execution"]["slippage"])
    shares = pos["shares"]
    fee = shares * price * config["execution"]["commission"]
    proceeds = shares * price - fee
    book["cash"] += proceeds
    book["trades"].append({"ticker": ticker, "entry_date": pos["entry_date"],
                           "exit_date": day, "entry_cost": pos["cost"], "proceeds": proceeds,
                           "dividends": pos["dividends"], "net_pnl": proceeds + pos["dividends"] - pos["cost"],
                           "reason": reason})
    book["events"].append({"date": day, "ticker": ticker, "type": "sell", "reason": reason})


# Forward-only conversion: the EXACT legacy sizing and fee routine can now be
# invoked by the shared pre-open clock instead of waiting for nightly OHLC.
# Existing pre-cutover historical books still follow their original path.
FORWARD_CUTOVER_SESSION = "2026-11-10"


def execute_frozen_open(config, name, book, day, today, *, provenance=None,
                        allow_missing_orders=False, sizing_nav_override=None):
    """Prospective per-symbol paper settlement, without synthesizing absent quotes.

    Nightly/backtest calls remain strict. Forward calls may skip a symbol with
    no fresh observation while retaining the *full frozen order count* for
    sizing. Missing previously held marks permit only the prior audited NAV
    as a budget reference, never a fictitious current quote or official NAV.
    """
    p = config["execution"]
    required = set(book["positions"]) | set(book["pending"])
    if provenance is not None and not required <= set(today) and not allow_missing_orders:
        raise ValueError("Missing contemporary opening observations")
    if sizing_nav_override is not None:
        if (provenance is None or not allow_missing_orders or
                type(sizing_nav_override) not in (int, float) or
                not math.isfinite(sizing_nav_override) or sizing_nav_override <= 0 or
                not math.isclose(float(book["nav"]), sizing_nav_override,
                                 rel_tol=1e-12, abs_tol=1e-7) or
                not math.isclose(float(book["equity"][-1]["nav"]), sizing_nav_override,
                                 rel_tol=1e-12, abs_tol=1e-7)):
            raise ValueError("Unverified previous-session NAV for isolated buy budget")
    sells = sorted(t for t, order in book["pending"].items() if order["side"] == "sell")
    for ticker in sells:
        if ticker not in book["positions"]:
            raise ValueError("Orphan sell signal")
        if ticker not in today:
            if not allow_missing_orders:
                raise ValueError("Missing contemporary sell quote")
            book["events"].append({"date": day, "ticker": ticker,
                                   "type": "unfilled_missing_open_quote", "side": "sell",
                                   "reason": "unavailable_observed_quote"})
            continue
        shares = book["positions"][ticker]["shares"]
        _close_position(book, ticker, today[ticker]["open"], day, config, "signal_next_open")
        if provenance is not None:
            price = today[ticker]["open"] * (1 - p["slippage"])
            fee = shares * price * p["commission"]
            book["events"][-1].update({"execution": "forward_observed_paper",
                                      "shares": shares, "price": price,
                                      "fee": fee, **provenance[ticker]})
            book["trades"][-1].update({"execution": "forward_observed_paper", **provenance[ticker]})
    buy_list = sorted(t for t, order in book["pending"].items() if order["side"] == "buy")
    nav_at_open = (sizing_nav_override if sizing_nav_override is not None else
                   portfolio_nav(book, today, "open"))
    if buy_list:
        allocation_count = len(buy_list)
        metadata = [book["pending"][t].get("cash_preflight") for t in buy_list]
        funded = any(m is not None for m in metadata)
        if funded:
            counts = {m["allocation_count"] for m in metadata
                      if isinstance(m, dict) and type(m.get("allocation_count")) is int
                      and m.get("mode") in ("cash_reserved", "conditional_on_sales")}
            if (len(counts) != 1 or any(not isinstance(m, dict) or
                    m.get("allocation_count") not in counts or
                    m.get("mode") not in ("cash_reserved", "conditional_on_sales") for m in metadata)):
                raise ValueError("Inconsistent frozen cash admission metadata")
            allocation_count = counts.pop()
            if not len(buy_list) <= allocation_count <= 503:
                raise ValueError("Invalid original allocation count")
        budget = entry_budget(config, name, nav_at_open, allocation_count)
        for ticker in buy_list:
            if ticker in book["positions"]:
                continue
            if (funded and name not in ("buy_hold_equal_weight", BENCHMARK)
                    and len(book["positions"]) >= p["max_positions"]):
                book["events"].append({
                    "date": day, "ticker": ticker, "type": "unfilled", "side": "buy",
                    "reason": "position_limit_after_unfilled_sale"})
                continue
            if ticker not in today:
                # No same-session OHLC => no evidence of an executable fill.
                # Keep the remaining buy budgets unchanged; never redistribute
                # unavailable constituents' cash or use a later day's price.
                book["events"].append({
                    "date": day, "ticker": ticker,
                    "type": ("unfilled_missing_open_quote" if provenance is not None
                             else "unfilled_missing_dated_bar"),
                    "side": "buy",
                    "reason": ("unavailable_observed_quote" if provenance is not None
                               else "required same-session OHLC unavailable"),
                })
                continue
            price = market._positive(today[ticker]["open"], "buy open") * (1 + p["slippage"])
            scale = 10 ** p["fractional_precision"]
            shares = math.floor(budget / (price * (1 + p["commission"])) * scale) / scale
            cost = shares * price * (1 + p["commission"])
            if cost < p["minimum_notional"] or cost > book["cash"] + 1e-7:
                reasons = []
                if cost < p["minimum_notional"]:
                    reasons.append("below_minimum_notional")
                if cost > book["cash"] + 1e-7:
                    reasons.append("insufficient_cash")
                # Diagnostic only: retain the frozen budget and original
                # rejection condition. This event is never an executed fill.
                book["events"].append({
                    "date": day, "ticker": ticker, "type": "unfilled",
                    "side": "buy", "reason": reasons[0], "reasons": reasons,
                    "required_cash": cost, "available_cash": book["cash"],
                    "minimum_notional": p["minimum_notional"],
                    "target_budget": budget,
                    "sizing_reference": ("previous_verified_close_nav"
                                         if sizing_nav_override is not None
                                         else "observed_open_nav" if provenance is not None
                                         else "dated_open_nav"),
                })
                continue
            spec = config["strategies"].get(name, {})
            book["positions"][ticker] = {
                "shares": shares, "entry_date": day, "entry_price": price,
                "cost": cost, "dividends": 0.0,
                "stop": price * (1 - spec["stop_loss"]) if spec.get("stop_loss") else None,
                "target": price * (1 + spec["take_profit"]) if spec.get("take_profit") else None}
            book["cash"] -= cost
            event = {"date": day, "ticker": ticker, "type": "buy", "shares": shares}
            if provenance is not None:
                event.update({"execution": "forward_observed_paper", "price": price,
                              "fee": cost - shares * price, **provenance[ticker]})
                if sizing_nav_override is not None:
                    event["sizing_reference"] = "previous_verified_close_nav"
            book["events"].append(event)
    book["pending"] = {}


def _settle_book(config, name, book, day, today):
    """Existing next-open, fees and conservative stop/target policy, in place."""
    p = config["execution"]
    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    reviews = market.read(ROOT / "market_data/corporate_action_reviews.json") if (
        book.get("receivables") or book.get("outage_control")) else {}
    settle_reviewed_claims(book, day, reviews, recorded_at=stamp)
    if day < book.get("outage_control", {}).get("first_trading_session", ""):
        inactive_mark(book, day, today, recorded_at=stamp, reviews=reviews)
        return
    for ticker, pos in list(book["positions"].items()):
        bar = today[ticker]
        split = float(bar.get("split", 0))
        if split:
            pos["shares"] *= market._positive(split, "split")
            if pos["stop"] is not None:
                pos["stop"] /= split
            if pos["target"] is not None:
                pos["target"] /= split
            book["events"].append({"date": day, "ticker": ticker, "type": "split", "ratio": split})
        dividend = float(bar.get("dividend", 0))
        if dividend:
            amount = pos["shares"] * dividend
            book["cash"] += amount
            pos["dividends"] += amount
    if day >= FORWARD_CUTOVER_SESSION:
        # No reconstructed 09:30 trade once the real-time clock owns entries.
        # The portfolio still receives its official nightly mark and dividends.
        if book["pending"]:
            book["events"].append({
                "date": day, "type": "missed_forward_open",
                "reason": "no_verified_opening_execution",
                "tickers": sorted(book["pending"]),
            })
            book["pending"] = {}
    else:
        execute_frozen_open(config, name, book, day, today)
    # For forward sessions a day-long OHLC high/low is NOT an observed order.
    # Stops/targets must be triggered by contemporary clock quotes, never hindsight.
    if day < FORWARD_CUTOVER_SESSION:
        # Conservative candle execution: if stop and target both occur, stop wins.
        for ticker, pos in list(book["positions"].items()):
            bar = today[ticker]
            if pos["stop"] is not None and bar["low"] <= pos["stop"]:
                price = min(bar["open"], pos["stop"])
                _close_position(book, ticker, price, day, config, "stop")
            elif pos["target"] is not None and bar["high"] >= pos["target"]:
                price = max(bar["open"], pos["target"])
                _close_position(book, ticker, price, day, config, "target")
    from market_data import cash_rights
    book["nav"] = portfolio_nav(book, today) + cash_rights.value(book, day)
    if not math.isfinite(book["nav"]) or book["nav"] < 0:
        raise ValueError("Invalid classic USD NAV")
    book["equity"].append({"date": day, "nav": book["nav"], **valuation_metadata(book)})


def settle(config, state, day, previous, today, *, allow_partial=False):
    """Pure paper transition. Isolate unpriced books, never invent a daily NAV.

    The strict default preserves backwards-compatibility for historical gap
    reconciliation. Current live schedules may quarantine a single affected
    book while the other eight books receive independently verified marks.
    """
    validate_state(state, config)
    if day <= state["last_session"]:
        return copy.deepcopy(state), False
    if previous != state["last_session"]:
        raise ValueError("Missing market session: never replay old opens")
    # Existing holdings or exit signals require a real dated bar. Missing
    # prices for new, unfilled BUY requests must not prevent other portfolios
    # from proceeding, but an existing exposure is never marked with stale data.
    result = copy.deepcopy(state)
    from market_data import mktx
    for name, book in result["books"].items():
        if not book.get("paused_missing_quotes"):
            from market_data import cash_rights
            for t in cash_rights.recognize(book, day, previous):
                order = book["pending"].pop(t, None)
                if order:
                    book["events"].append({"date":day,"type":"suspended_order","ticker":t,"order":order})
            mktx.recognize(name, book, day, datetime.now(timezone.utc))
        if not book.get("paused_missing_quotes") and "KMB" in today:
            apply_merger(book, day, today, recorded_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
    required = {ticker for book in result["books"].values()
                for ticker in set(book["positions"]) | required_claim_quotes(book) |
                {t for t, order in book["pending"].items() if order["side"] == "sell"}}
    if not allow_partial and not required <= set(today):
        raise ValueError("Missing dated bar for held position or pending sell: " +
                         ",".join(sorted(required - set(today))))
    p = config["execution"]
    for name, book in result["books"].items():
        if allow_partial:
            # A previously quarantined book cannot skip an observed session.
            # It stays at its LAST VERIFIED NAV until its dated session gap is
            # independently reconciled. Never silently resume at a later close.
            if book.get("paused_missing_quotes"):
                continue
            mandatory = set(book["positions"]) | required_claim_quotes(book) | {
                t for t, order in book["pending"].items() if order["side"] == "sell"
            }
            missing = sorted(mandatory - set(today))
            if missing:
                book["paused_missing_quotes"] = {
                    "since": day,
                    "last_valued_session": book["equity"][-1]["date"],
                    "missing_tickers": missing,
                    "reason": "required same-session bar unavailable",
                }
                book["events"].append({
                    "date": day, "type": "book_quarantined_missing_held_bar",
                    "missing_tickers": missing,
                })
                continue
        _settle_book(config, name, book, day, today)
    result["last_session"] = day
    return result, True


def freeze(config, state, day, decisions, coverage, *, close_bars=None):
    validate_state(state, config)
    if state["last_session"] != day:
        raise ValueError("Current market close not marked")
    new = copy.deepcopy(state)
    for name, book in new["books"].items():
        if book.get("paused_missing_quotes"):
            # No next-session orders from a session we could not value.
            continue
        _freeze_book(config, name, book, day, decisions, close_bars=close_bars)
    new["coverage"].append({"date": day, **coverage})
    return new


def recover_one_session_books(config, state, day, previous, today, decisions, coverage,
                              *, quote_identity, recorded_at):
    """Disclosed late calculation of ONE quarantined session, not a new cohort.

    All orders were already frozen at the immediately preceding close. Reuse
    the unchanged execution policy and exact common bars. Never bridge a
    multi-session signal gap or simulate a merger as an ordinary price bar.
    The caller must enforce the current calendar's before-next-open gate.
    """
    validate_state(state, config)
    if state["last_session"] != day:
        raise ValueError("Recovery requires the current common market session")
    if not quote_identity.get("snapshot_sha256") or not quote_identity.get("effective_sha256"):
        raise ValueError("Recovery lacks immutable common quote identity")
    if (coverage.get("total") != 503 or coverage.get("eligible", 0) <
            math.ceil(503 * config["execution"]["minimum_eligible_coverage"])):
        raise ValueError("Recovery lacks full-universe signal coverage")
    result = copy.deepcopy(state)
    recovered, blocked = [], {}
    for name, original in state["books"].items():
        pause = original.get("paused_missing_quotes")
        if not pause or config["strategies"].get(name, {}).get("kind") == "equal_weight_hold":
            continue
        if original["equity"][-1]["date"] != previous or pause.get("since") != day:
            blocked[name] = "multi_session_signal_gap_requires_review"
            continue
        if any(order.get("signal_date") != previous for order in original["pending"].values()):
            blocked[name] = "pending_order_not_frozen_at_previous_close"
            continue
        required = set(original["positions"]) | set(original["pending"])
        try:
            if not required <= set(today):
                raise ValueError("missing_exact_common_bar")
            for ticker in required:
                row = today[ticker]
                o, h, l, c = (float(row[k]) for k in ("open", "high", "low", "close"))
                if (not all(math.isfinite(x) and x > 0 for x in (o, h, l, c))
                        or l > min(o, c) or h < max(o, c)):
                    raise ValueError("invalid_exact_common_bar")
                if row.get("split", 0) or row.get("dividend", 0):
                    raise ValueError("corporate_action_requires_review")
            book = copy.deepcopy(original)
            del book["paused_missing_quotes"]
            old_trades = len(book["trades"])
            old_events = len(book["events"])
            _settle_book(config, name, book, day, today)
            disclosure = {"late_recorded_verified_date": True,
                          "recorded_at_utc": recorded_at,
                          "quote_identity": copy.deepcopy(quote_identity),
                          "reconciliation_kind": "previously_frozen_order_exact_bar_replay"}
            book["equity"][-1].update(disclosure)
            for row in book["trades"][old_trades:] + book["events"][old_events:]:
                row.update(disclosure)
            # This NEW decision is made before the next opening, using only
            # the completed session. No intermediate historic signal is made.
            _freeze_book(config, name, book, day, decisions, close_bars=today,
                         recorded_at=recorded_at)
            book["events"].append({"date": day,
                "type": "single_session_quarantine_reconciled",
                "frozen_signal_session": previous, "signal_coverage": copy.deepcopy(coverage),
                **disclosure})
            result["books"][name] = book
            recovered.append(name)
        except (ValueError, KeyError, TypeError, OverflowError) as exc:
            blocked[name] = str(exc)
    validate_state(result, config)
    return result, recovered, blocked


def recover_flat_gap(config, state, day, previous, decisions, coverage):
    """Resume an interrupted flat campaign without backdating nonexistent fills.

    Expire the 12th's unfilled orders; generate new decisions at the last
    observed close. Missing sessions are metadata, NEVER synthetic NAV rows.
    An invested portfolio must still fail closed: no prices may be inferred.
    """
    validate_state(state, config)
    if any(book["positions"] for book in state["books"].values()):
        raise ValueError("Missed market session with open positions: manual review required")
    import pandas_market_calendars as calendars
    sessions = calendars.get_calendar("XNYS").valid_days(
        start_date=state["last_session"], end_date=day)
    observed = [str(session.date()) for session in sessions]
    missed = observed[1:-1]
    if (len(observed) < 3 or observed[0] != state["last_session"]
            or observed[-1] != day or missed[-1] != previous):
        raise ValueError("Cannot verify exact missed XNYS market sessions")

    result = copy.deepcopy(state)
    expired = 0
    for book in result["books"].values():
        if book["positions"] or book["trades"]:
            raise ValueError("Flat-gap recovery cannot rewrite executed trading history")
        count = len(book["pending"])
        expired += count
        book["events"].append({
            "date": day, "type": "missed_session_unfilled",
            "missed_sessions": missed, "expired_pending_orders": count,
            "reason": "past opening fills never executed or inferred"
        })
        book["pending"] = {}
        # Portfolio was fully in cash: only a real observed day gets a NAV.
        if not math.isclose(book["nav"], book["cash"], rel_tol=0, abs_tol=1e-7):
            raise ValueError("Flat-gap recovery requires cash-only NAV")
        book["equity"].append({"date": day, "nav": book["cash"]})
    result["last_session"] = day
    result.setdefault("missed_sessions", []).extend(missed)
    result = freeze(config, result, day, decisions, coverage)
    return result, missed, expired


def market_sessions_after(last_session, day, previous, *, max_reconcile=3):
    """Verify every XNYS date before considering a delayed paper settlement."""
    import pandas_market_calendars as calendars
    sessions = calendars.get_calendar("XNYS").valid_days(
        start_date=last_session, end_date=day)
    observed = [str(session.date()) for session in sessions]
    if (len(observed) < 3 or observed[0] != last_session
            or observed[-1] != day or observed[-2] != previous):
        raise ValueError("Cannot verify exact missed XNYS market sessions")
    if len(observed) - 1 > max_reconcile:
        raise ValueError("Invested gap exceeds bounded reconciliation window")
    return observed


def required_live_quotes(state):
    """Only held exposures and pending sells require a valid mark to proceed."""
    return {ticker for book in state["books"].values()
            for ticker in set(book["positions"]) | required_claim_quotes(book) |
            {ticker for ticker, order in book["pending"].items()
             if order["side"] == "sell"}}


def reconcile_invested_gap(config, state, day, previous, symbols):
    """Delayed, deterministic paper settlement on EXACT historical XNYS bars.

    This is a disclosed late calculation from previously frozen strategy rules;
    it is not a claim that GitHub Actions executed successfully on those dates.
    Each session still requires real dated OHLC and sufficient universe
    coverage. A missing HELD symbol quarantines only its exposed paper book;
    unaffected books advance with fully observed marks. The complete transition
    is persisted atomically, never as a partially written JSON file.
    """
    validate_state(state, config)
    observed = market_sessions_after(state["last_session"], day, previous)
    result = copy.deepcopy(state)
    late = []
    for i, session in enumerate(observed[1:], start=1):
        prior = observed[i - 1]
        needed = {ticker for book in result["books"].values()
                  for ticker in set(book["positions"]) | set(book["pending"])}
        frames, today = fetch_live(config, session, prior, symbols, required=needed)
        # A missing held-price in ONE portfolio must not prevent eight
        # unrelated portfolios from observing their exact historic session.
        # The unpriced portfolio is quarantined, retaining its last real NAV;
        # a later observed price never skips/replaces its missing old session.
        decisions, coverage = close_decisions(config, frames, session, today)
        unfilled_buys = sorted({ticker for book in result["books"].values()
                               for ticker, order in book["pending"].items()
                               if order["side"] == "buy" and ticker not in today})
        coverage["unfilled_pending_buys_missing_bar"] = unfilled_buys
        coverage["verified_price_source_aliases"] = {
            t: b["verified_price_source_symbol"] for t, b in today.items()
            if "verified_price_source_symbol" in b}
        # An original signal dated prior must settle ONLY at this session's
        # verified open; new signals are frozen after its close, not before.
        settled, changed = settle(config, result, session, prior, today, allow_partial=True)
        paused = {name: book["paused_missing_quotes"]
                  for name, book in settled["books"].items()
                  if book.get("paused_missing_quotes")}
        coverage["paused_books_missing_held_quotes"] = {
            name: issue["missing_tickers"] for name, issue in paused.items()
        }
        if not changed:
            raise ValueError("Repeated reconciliation session")
        coverage["late_recorded_verified_date"] = True
        coverage["reconciliation_kind"] = "deterministic_frozen_signal_replay"
        if session < day and session >= FORWARD_CUTOVER_SESSION:
            # Expired intermediate decisions must not be manufactured now.
            # The actual nightly marks and already-observed fills survive.
            coverage["reconciliation_kind"] = "expired_session_mark_only"
            settled["coverage"].append({"date":session,**coverage})
            result = settled
        else:
            result = freeze(config, settled, session, decisions, coverage, close_bars=today)
        late.append(session)
    result.setdefault("late_recorded_sessions", []).extend(late)
    result["reconciliation_note"] = (
        "Late paper calculations from exact historical market bars and "
        "previously frozen strategy policies; original scheduled runs failed."
    )
    return result, late


def _dated_bar(frame, session, ticker):
    """Never substitute another session's OHLC or a previous close."""
    row = market._last_row(frame, session, ticker)
    return {"open": market._positive(row["Open"], "open"),
            "high": market._positive(row["High"], "high"),
            "low": market._positive(row["Low"], "low"),
            "close": market._positive(row["Close"], "close"),
            "split": float(row.get("Stock Splits", 0)),
            "dividend": float(row.get("Dividends", 0))}


def fetch_live(config, session, previous, symbols, required=()):
    from market_data.revisions import unavailable_symbols
    start = _daily_start(config, session)
    weeks = _weekly_window(config, session)
    if weeks:
        start = min(start, weeks[0][0])
    end = (datetime.fromisoformat(session) + timedelta(days=1)).date().isoformat()
    frames = market._download(symbols + [config["benchmark_ticker"]], start, end, allow_missing=True)
    frames = {ticker: frame for ticker, frame in frames.items()
              if ticker not in unavailable_symbols(session)}
    # Historical signal panels remain independent; all RAW daily marks share
    # exactly the same persisted source, without a consumer-side re-extraction.
    today, _common_diagnostic = canonical_ohlc(
        session, set(symbols) | set(required) | {config["benchmark_ticker"]},
        ROOT / "market_data/snapshots")
    if any(k in config.get("strategies", {}) for k in ichimoku.BOOKS) and session >= ichimoku.FIRST_CLOSE:
        # Keep the nine original historical panels intact. Only Ichimoku
        # consumes these separately keyed series from verified ticker changes.
        aliases = {bar["verified_price_source_symbol"] for ticker, bar in today.items()
                   if ticker in symbols and "verified_price_source_symbol" in bar}
        extra = sorted(aliases - set(symbols) - {config["benchmark_ticker"]})
        if extra:
            extra_frames = market._download(extra, start, end, allow_missing=True)
            frames.update({key: extra_frames[key] for key in extra if key in extra_frames})
    return frames, today


def write_prospective_state(state_path, state, expected_session):
    # Data retrieval and ranking can take minutes. Recheck the real clock at
    # the commit boundary, not just before starting the calculation.
    current = market.calendar()
    if current is None or current[0] != expected_session:
        raise ValueError("Prospective session changed before ledger write")
    market.atomic_write(state_path, state)


def run(config_path, state_path):
    config = market.read(config_path)
    symbols = verify_config(config)
    state_path = Path(state_path)
    state = market.read(state_path) if state_path.exists() else None
    cal = market.calendar()
    if cal is None:
        return {"status": "market_not_closed"}
    day, previous, _, _ = cal
    if state is not None:
        validate_state(state, config)
        from recovery import recover_passive_books
        from market_data.revisions import load_effective

        def sessions_after(start, end):
            import pandas_market_calendars as calendars
            days = calendars.get_calendar("XNYS").valid_days(start_date=start, end_date=end)
            return [str(value.date()) for value in days if str(value.date()) > start]

        def quotes(session):
            from market_data.close_marks import passive_marks
            return passive_marks(ROOT / "market_data/snapshots", session)

        previous_valuations = {name: book["equity"][-1]["date"] for name, book in state["books"].items()
                               if book["equity"]}
        state, recovered, blocked = recover_passive_books(
            config, state, sessions_after, quotes,
            recorded_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
            reviews=market.read(ROOT / "market_data/corporate_action_reviews.json"))
        passive_progressed = [name for name, book in state["books"].items()
                              if name in previous_valuations and book["equity"][-1]["date"] > previous_valuations[name]]
        validate_state(state, config)
        if day <= state["last_session"]:
            active_recovered, active_blocked = [], {}
            eligible = any(book.get("paused_missing_quotes", {}).get("since") == day
                           and book["equity"][-1]["date"] == previous
                           and config["strategies"].get(name, {}).get("kind") != "equal_weight_hold"
                           for name, book in state["books"].items())
            if day == state["last_session"] and eligible:
                frames, today = fetch_live(config, day, previous, symbols,
                                           required=required_live_quotes(state))
                decisions, coverage = close_decisions(config, frames, day, today)
                _bars, identity = quotes(day)
                state, active_recovered, active_blocked = recover_one_session_books(
                    config, state, day, previous, today, decisions, coverage,
                    quote_identity=identity,
                    recorded_at=datetime.now(timezone.utc).isoformat(timespec="seconds"))
            if passive_progressed or active_recovered:
                write_prospective_state(state_path, state, day)
            return {"status": "quarantined_session_reconciled" if active_recovered else
                              "passive_marks_recovered" if recovered else
                              "passive_prefix_recovered_still_paused" if passive_progressed else "already_recorded",
                    "session": day, "recovered_books": recovered,
                    "partially_recovered_books": [n for n in passive_progressed if n not in recovered],
                    "recovery_blocked": blocked,
                    "active_recovered_books": active_recovered,
                    "active_recovery_blocked": active_blocked}
    gap = state is not None and previous != state["last_session"]
    if gap and any(book["positions"] for book in state["books"].values()):
        # Never skip held exposures or treat future prices as historic prices.
        # Reconcile the exact missed XNYS sessions in memory; publish atomically
        # only after all their mandatory bars and signal coverage have passed.
        reconciled, late = reconcile_invested_gap(
            config, state, day, previous, symbols)
        write_prospective_state(state_path, reconciled, day)
        paused_books = sorted(name for name, book in reconciled["books"].items()
                              if book.get("paused_missing_quotes"))
        return {"status": ("dated_paper_sessions_reconciled_partial"
                           if paused_books else "dated_paper_sessions_reconciled"),
                "date": day, "late_recorded_sessions": late,
                "books": len(reconciled["books"]),
                "paused_books": paused_books,
                "eligible": reconciled["coverage"][-1]["eligible"],
                "universe": reconciled["coverage"][-1]["total"]}
    # No stale next-open order may be filled after its intended session.
    needed = {ticker for book in state["books"].values()
              for ticker in set(book["positions"]) | set(book["pending"])} if state and not gap else set()
    frames, today = fetch_live(config, day, previous, symbols, required=needed)
    decisions, coverage = close_decisions(config, frames, day, today)
    if gap:
        recovered, missed, expired = recover_flat_gap(
            config, state, day, previous, decisions, coverage)
        write_prospective_state(state_path, recovered, day)
        return {"status": "flat_gap_recovered_no_backfill", "date": day,
                "missed_sessions": missed, "expired_pending_orders": expired,
                "eligible": coverage["eligible"], "universe": coverage["total"]}
    if state is None:
        fresh = initialize(config, day, decisions, coverage)
        write_prospective_state(state_path, fresh, day)
        return {"status": "first_signal_frozen", "date": day, "eligible": coverage["eligible"],
                "universe": coverage["total"]}
    # Persist explicit execution quality, without silently reducing the frozen
    # 503-symbol denominator or inventing a price for missing BUY candidates.
    unfilled_buys = sorted({ticker for book in state["books"].values()
                            for ticker, order in book["pending"].items()
                            if order["side"] == "buy" and ticker not in today})
    coverage["unfilled_pending_buys_missing_bar"] = unfilled_buys
    coverage["verified_price_source_aliases"] = {
        t: b["verified_price_source_symbol"] for t, b in today.items()
        if "verified_price_source_symbol" in b}
    updated, changed = settle(config, state, day, previous, today, allow_partial=True)
    # A complete cross-checked close can mark the passive no-stop book in
    # this same cycle, without supplying fake intraday bars to trading engines.
    if changed and (ROOT / "market_data/snapshots/XNYS" / (day + ".closes")).is_dir():
        updated, _passive_recovered, _passive_blocked = recover_passive_books(
            config, updated, sessions_after, quotes,
            recorded_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
            reviews=market.read(ROOT / "market_data/corporate_action_reviews.json"))
    paused = {name: item["paused_missing_quotes"]
              for name, item in updated["books"].items()
              if item.get("paused_missing_quotes")}
    coverage["paused_books_missing_held_quotes"] = {
        name: info["missing_tickers"] for name, info in paused.items()}
    if changed:
        updated = freeze(config, updated, day, decisions, coverage, close_bars=today)
        write_prospective_state(state_path, updated, day)
    return {"status": "paper_recorded_partial" if paused else "paper_recorded",
            "date": day, "eligible": coverage["eligible"],
            "universe": coverage["total"], "models": len(config["strategies"]),
            "paused_books": sorted(paused),
            "unfilled_pending_buys_missing_bar": unfilled_buys}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--phase", choices=["check", "daily"], default="check")
    parser.add_argument("--config", default=str(ROOT / "classic_sp500/config.json"))
    parser.add_argument("--state", default=str(ROOT / "classic_sp500_state/ledger.json"))
    args = parser.parse_args()
    try:
        if args.phase == "check":
            config = market.read(args.config)
            symbols = verify_config(config)
            print(json.dumps({"status": "config_valid", "universe": len(symbols)}))
            return 0
        print(json.dumps(run(args.config, args.state), ensure_ascii=False))
        return 0
    except Exception as exc:
        print("CLASSIC SP500 ERROR: " + repr(exc))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
