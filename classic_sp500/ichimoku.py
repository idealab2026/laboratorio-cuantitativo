"""IL-057. Daily long-only Ichimoku on the frozen classic universe.

Only the last 78 completed XNYS sessions and the published current bar enter
the decision. The chart displacement is a lag, never a future observation.
"""
from __future__ import annotations

import math
from datetime import date, timedelta
from functools import lru_cache

BOOK = "ichimoku_9_26_52"
FIRST_CLOSE = "2026-12-30"
FAST, BASE, SPAN, LAG = 9, 26, 52, 26
WINDOW = SPAN + LAG + 1  # includes the prior day's fully formed cloud


def before_first_close(name, book, last_session, capital):
    """The one admitted, funded, yet entirely unmarked book at deployment."""
    return (name == BOOK and last_session == "2026-12-29" and capital == 100000
            and book == {"cash": capital, "nav": capital, "positions": {}, "pending": {},
                         "equity": [], "trades": [], "events": [], "signal_counts": []})


def _mid(rows, end, size):
    window = rows[end - size:end]
    return (max(r["high"] for r in window) + min(r["low"] for r in window)) / 2


def lines(rows, end):
    """end is exclusive. A and B visible at t were calculated at t-26."""
    lag = end - LAG
    return (_mid(rows, end, FAST), _mid(rows, end, BASE),
            (_mid(rows, lag, FAST) + _mid(rows, lag, BASE)) / 2,
            _mid(rows, lag, SPAN))


def signal(rows):
    if len(rows) < WINDOW:
        return "hold"
    n = len(rows)
    fast, base, a, b = lines(rows, n)
    close = rows[-1]["close"]
    if close < base or fast < base or close < min(a, b):
        return "sell"
    # Chikou is today's close plotted at t-26. Require clearance of that high.
    if not (close > max(a, b, base) and fast > base and close > rows[-1-LAG]["high"]):
        return "hold"
    old_fast, old_base, old_a, old_b = lines(rows, n - 1)
    crossed = old_fast <= old_base or rows[-2]["close"] <= max(old_a, old_b)
    return "buy" if crossed else "hold"


@lru_cache(maxsize=8)
def sessions(day):
    import pandas_market_calendars as calendars
    start = date.fromisoformat(day) - timedelta(days=160)
    dates = calendars.get_calendar("XNYS").valid_days(start_date=start, end_date=day)
    result = tuple(d.date().isoformat() for d in dates[-WINDOW:])
    if len(result) != WINDOW or result[-1] != day:
        raise ValueError("Invalid Ichimoku decision calendar")
    return result


def _valid(bar):
    o, h, low, c = (bar[k] for k in ("open", "high", "low", "close"))
    return (all(type(v) in (float, int) and math.isfinite(v) and v > 0 for v in (o, h, low, c))
            and low <= min(o, c) <= max(o, c) <= h)


def scan(universe, panel, day, today, minimum):
    """Do not reduce the denominator, fill gaps or use future/stale prices."""
    dates = sessions(day)
    missing, ranked = {}, []
    for ticker in universe:
        current = today.get(ticker)
        if current is None:
            missing[ticker] = "missing_common_bar"
            continue
        # The shared snapshot authenticates same-security symbol changes.
        frame = panel.get(current.get("verified_price_source_symbol", ticker))
        if frame is None:
            missing[ticker] = "missing_history"
            continue
        try:
            # Select by exchange date, independent of provider end-date behaviour.
            history = frame.loc[(frame.index >= dates[0]) & (frame.index < day)]
            if tuple(history.index.strftime("%Y-%m-%d")) != dates[:-1]:
                missing[ticker] = "incomplete_xnys_window"
                continue
            rows = [dict(open=float(o), high=float(h), low=float(low), close=float(c))
                    for o, h, low, c in history[["Open", "High", "Low", "Close"]].itertuples(index=False, name=None)]
            rows.append(current)
            if not all(_valid(row) for row in rows):
                missing[ticker] = "invalid_ohlc"
                continue
        except (ValueError, KeyError, TypeError, OverflowError):
            missing[ticker] = "invalid_ohlc"
            continue
        action = signal(rows)
        if action != "hold":
            ranked.append((ticker, action, rows[-1]["close"] / rows[-22]["close"] - 1))
    count = len(universe) - len(missing)
    # A thin panel may not open new exposure. Valid exits remain actionable.
    ranked.sort(key=lambda hit: (-hit[2], hit[0]))
    trace = {"eligible": count, "total": len(universe), "missing": missing,
             "evaluated": sorted(set(universe) - missing.keys()),
             "window_start": dates[0], "minimum": minimum, "entries_allowed": count >= minimum,
             "hits": {t: side for t, side, _ in ranked}}
    if count < minimum:
        ranked = [hit for hit in ranked if hit[1] == "sell"]
    return ranked, trace
