"""One dated cohort and non-tradable diagnostics. Receipts stay outside the web site."""

from __future__ import annotations

import json
import sys
from bisect import bisect_right
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from statistics import mean
from zoneinfo import ZoneInfo

from .inputs import MARKETS, digest, freeze, number, positive, session, stamp
from .international import FX, TICKERS, checksum, difference, metrics
from .paper import COST_BPS, contract


def parse_market(raw, symbol, currency, end):
    doc = json.loads(raw)["chart"]
    if doc.get("error"):
        raise ValueError("Chart provider error")
    (r,) = doc["result"]
    meta = r["meta"]
    if (
        meta["symbol"] not in (("JPY=X", "USDJPY=X") if symbol == "JPY=X" else (symbol,))
        or meta["currency"] != currency
    ):
        raise ValueError("Instrument mismatch")
    zone = ZoneInfo(meta["exchangeTimezoneName"])
    q = r["indicators"]["quote"][0]
    adj = r["indicators"]["adjclose"][0]["adjclose"]
    rows = {}
    for i, t in enumerate(r["timestamp"]):
        d = datetime.fromtimestamp(t, zone).date()
        if d > end or q["close"][i] is None:
            continue
        if d in rows:
            raise ValueError("Multiple bars on one date")
        c = positive(q["close"][i], "close")
        rows[d] = {"close": c, "volume": q["volume"][i], "open": q["open"][i], "adj": adj[i]}
    return dict(sorted(rows.items()))


def forex(rates, currency, d, *, prior=True):
    if currency == "USD":
        return 1
    # Daily FX series only, never acceptable as a timestamped paper execution.
    rows = rates[currency]
    eligible = d - timedelta(days=int(prior))
    dates = list(rows)
    i = bisect_right(dates, eligible) - 1
    if i < 0 or (d - dates[i]).days > 5:
        raise ValueError("Missing daily exchange rate")
    value = positive(rows[dates[i]]["close"], "fx")
    return 1 / value if currency == "JPY" else value


def factors(rows, d, currency, rates):
    available = [k for k in rows if k <= d][-252:]
    if len(available) != 252 or available[-1] != d:
        raise ValueError("Incomplete price window")
    p = rows[d]["close"]
    return dict(
        close=p,
        high252=max(rows[k]["close"] for k in available),
        ref126=rows[available[-127]]["close"],
        adv60_usd=mean(
            rows[k]["close"] * number(rows[k]["volume"], "volume", 0) * forex(rates, currency, k)
            for k in available[-60:]
        ),
    )


def month_end(y, m):
    until = datetime(y + (m == 12), m % 12 + 1, 1, tzinfo=UTC)
    return session("XNYS", until, 2, 0)[0]


def adjusted_open(rows, rates, currency, d):
    r = rows[d]
    positive(r["volume"], "opening session volume")
    return (
        positive(r["open"], "open")
        * positive(r["adj"], "adjusted")
        / r["close"]
        * forex(rates, currency, d)
    )


def accounting(folder, t):
    a = json.loads((folder / (t + ".accounts")).read_text())
    if a["ticker"] != t:
        raise ValueError("Mismatched issuer")
    annual = []
    for year, row in sorted(a["panels"]["income_stmt"].items()):
        cf = a["panels"]["cashflow"].get(year, {})
        ocf = cf.get("Operating Cash Flow")
        if ocf is None:
            ocf = cf.get("Cash Flowsfromusedin Operating Activities Direct")
        fields = [
            row.get("Operating Revenue"),
            row.get("Net Income"),
            ocf,
            cf.get("Capital Expenditure"),
        ]
        if None not in fields and fields[0] > 0 and fields[3] <= 0:
            annual.append(
                dict(
                    end=year[:10],
                    earnings_margin=fields[1] / fields[0],
                    fcf_margin=(ocf + fields[3]) / fields[0],
                )
            )
    return annual


def summary(folder):
    end = date(2026, 12, 29)
    rates = {
        c: parse_market(
            (folder / (t + ".json")).read_bytes(), t, "JPY" if c == "JPY" else "USD", end
        )
        for c, t in FX.items()
    }
    files = {
        p.name: checksum(p)
        for p in sorted(folder.iterdir())
        if p.suffix in (".accounts", ".shares", ".json", ".xlsx", ".zip", ".html")
    }
    received = [
        datetime.fromisoformat(json.loads((folder / (f + ".receipt")).read_text())["received"])
        for f in files
        if f.endswith(".json")
    ]
    members, accounts, prices = [], {}, {}
    for mic, tickers in TICKERS.items():
        ccy = MARKETS[mic][1]
        for t in tickers:
            rows = prices[t] = parse_market((folder / (t + ".json")).read_bytes(), t, ccy, end)
            values = factors(rows, end, ccy, rates)
            info = json.loads((folder / (t + ".shares")).read_text())
            receipt = datetime.fromisoformat(info["available"])
            received.append(receipt)
            if info["ticker"] != t:
                raise ValueError("Shares mismatch")
            on, shares = max(
                (d, n)
                for d, n in info["shares"]
                if d <= str(end)
                or (info.get("kind") == "current_fast_info" and d == str(receipt.date()))
            )
            if (end - date.fromisoformat(on)).days > 35:
                raise ValueError("Stale share count")
            cap = positive(shares, "shares") * values["close"] * forex(rates, ccy, end, prior=False)
            members.append(
                dict(
                    id=mic + "." + t,
                    issuer=mic + "." + t,
                    ticker=t,
                    mic=mic,
                    currency=ccy,
                    industry="US_REFINING" if mic == "XNYS" else "PACIFIC_REFINING",
                    lot=100 if mic == "XTKS" else 1,
                    cap_usd=round(cap, 2),
                    adv60_usd=round(values["adv60_usd"], 2),
                    share_date=on,
                )
            )
            accounts[t] = accounting(folder, t)
    available = stamp(max(received) + timedelta(seconds=1))
    doc = dict(
        subject="universe",
        period="2026-12-30",
        revision=0,
        published_at=available,
        available_at=available,
        source="https://github.com/idealab2026/laboratorio-cuantitativo/tree/main/buy_the_dip_global_cycle_v1",
        sha256=digest({k: v for k, v in files.items() if k.endswith((".shares", ".json"))}),
        license="internal_research",
        data={"members": members, "prices_as_of": str(end)},
    )
    eligible, excluded = freeze(doc, max(received) + timedelta(seconds=2), "research")

    cuts = [month_end(y, m) for y in range(2022, 2027) for m in range(1, 13) if (y, m) < (2026, 12)]
    obs = []
    missing = []
    for d, nxt in zip(cuts, cuts[1:]):
        at = datetime(d.year, d.month, d.day, 22, tzinfo=UTC)
        then = datetime(nxt.year, nxt.month, nxt.day, 22, tzinfo=UTC)
        panel = {}
        for item in members:
            t, mic, ccy = item["ticker"], item["mic"], item["currency"]
            last = session(mic, at, 2, 0)[0]
            buy = session(mic, at, 1, 1)[0]
            sell = session(mic, then, 1, 1)[0]
            try:
                v = factors(prices[t], last, ccy, rates)
                discount = 1 - v["close"] / v["high252"]
                turn = v["close"] > v["ref126"]
                net = adjusted_open(prices[t], rates, ccy, sell) / adjusted_open(
                    prices[t], rates, ccy, buy
                )
                friction = (
                    COST_BPS["commission"]
                    + COST_BPS["slippage"]
                    + (COST_BPS["fx_non_usd"] if ccy != "USD" else 0)
                ) / 1e4
                net = net * (1 - friction) / (1 + friction) - 1
            except (ValueError, KeyError) as err:
                missing.append([str(d), t, str(err)])
                continue
            panel[t] = dict(
                discount=discount,
                price_turn=turn,
                screen=discount >= 0.1 and turn,
                buy=str(buy),
                sell=str(sell),
                net=net,
            )
        if len(panel) != len(members):
            continue
        picks = [r["net"] for r in panel.values() if r["screen"]]
        obs.append(
            dict(
                asof=str(d),
                selected=len(picks),
                screen=mean(picks) if picks else 0,
                basket=mean(r["net"] for r in panel.values()),
                detail=panel,
            )
        )
    vt = parse_market((folder / "VT.json").read_bytes(), "VT", "USD", end)
    # First US open through the last US exit. No extended lookback for IL-038/039.
    begin = date.fromisoformat(obs[0]["detail"]["PBF"]["buy"])
    finish = date.fromisoformat(obs[-1]["detail"]["PBF"]["sell"])
    years = len(obs) / 12
    vt_return = adjusted_open(vt, rates, "USD", finish) / adjusted_open(vt, rates, "USD", begin)
    result = dict(
        months=len(obs),
        dropped=missing,
        observations=obs,
        matches=sum(r["selected"] for r in obs),
        zero_months=sum(not r["selected"] for r in obs),
        paired=difference([r["screen"] - r["basket"] for r in obs], 6),
        vt_gross_cagr_pct=100 * (vt_return ** (1 / years) - 1)
        if len(obs) == len(cuts) - 1
        else None,
        screen=metrics([r["screen"] for r in obs]),
        basket=metrics([r["basket"] for r in obs]),
    )
    return dict(
        market=result,
        accounts=accounts,
        receipts=files,
        universe=doc,
        contract_sha256=contract(doc),
        excluded=excluded,
        eligible=len(eligible),
    )


if __name__ == "__main__":
    print(json.dumps(summary(Path(sys.argv[1])), allow_nan=False, indent=2))
