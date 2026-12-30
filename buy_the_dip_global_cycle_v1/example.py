"""Build a self-contained fictional two-month test panel. No provider data."""

from __future__ import annotations

from datetime import timedelta

from .inputs import MARKETS, STRATEGY, VERSION, decision_clock, digest, session, stamp
from .paper import BENCHMARK, contract

FX = {"USD": 1.0, "GBP": 1.25, "CAD": 0.75, "JPY": 0.007, "AUD": 0.65, "EUR": 1.1}


def fixture(subject, data, period, when, rev=0):
    return dict(
        subject=subject,
        data=data,
        period=period,
        published_at=when,
        available_at=when,
        revision=rev,
        license="synthetic",
        source="fixture://IL-R003/example",
        sha256=digest(data),
    )


def industry(phase):
    def row(end, demand, supply, stocks, utilization, price, spread):
        return dict(
            end=end,
            unit="fixture_units",
            demand=demand,
            supply=supply,
            stocks=stocks,
            utilization=utilization,
            capacity=120,
            price=price,
            spread=spread,
        )

    quarters = [
        row("2025-06-30", 100, 100, 500, 0.80, 100, 12),
        row("2025-09-30", 100, 100, 500, 0.80, 100, 12),
        row("2026-06-30", 95, 102, 550, 0.72, 90, 7),
    ]
    quarters.append(
        row(
            "2026-09-30",
            *{
                "recovery": (105, 101, 465, 0.86, 105, 14),
                "contraction": (90, 102, 555, 0.70, 85, 5),
                "bottom": (99, 98, 483, 0.81, 97, 9),
                "expansion_peak": (103, 101, 480, 0.91, 125, 23),
                "uncertain": (101, 102, 520, 0.85, 103, 10),
            }[phase],
        )
    )
    capital = dict(
        unit="fixture_units",
        capex_ttm=90,
        capex_prior=100,
        committed_12m=2,
        closures_12m=2,
        marginal_cost=95,
        forward_12m=95,
        normal_spread=12,
    )
    return {"quarters": quarters}, capital


def company(item, price):
    sales = price * 100_000_000
    years = [
        dict(
            end=f"{y}-12-31",
            sales=sales,
            ocf=0.19 * sales,
            capex=0.05 * sales,
            earnings=0.12 * sales,
        )
        for y in range(2021, 2026)
    ]
    return dict(
        currency=item["currency"],
        industry=item["industry"],
        annual=years,
        share_basis="series1",
        shares=100_000_000,
        shares_yoy=103_000_000,
        sales_ttm=sales,
        ocf_ttm=0.17 * sales,
        ebit_ttm=0.18 * sales,
        ebit_margin_yoy=0.12,
        cash=0.1 * sales,
        debt=0.18 * sales,
        due_12m=0.06 * sales,
        undrawn_committed=0,
        interest_ttm=0.01 * sales,
        net_debt_yoy=0.12 * sales,
        exposure=0.85,
        unit_cost=85,
        industry_unit_cost=100,
    )


def example(end="2026-12-01"):
    first = "2026-10-30"
    t, _ = decision_clock(first)
    last, _ = decision_clock(end)
    if not t <= last <= decision_clock("2026-12-01")[0]:
        raise ValueError("Outside example window")
    dates = [first]
    while t < last:
        d = session("XNYS", t, 2, 1)[0].isoformat()
        dates.append(d)
        t, _ = decision_clock(d)
    members = []
    panel = {"physical": {}, "capital": {}, "statements": {}, "quotes": {}}
    openings = {}
    references = {BENCHMARK: {}}
    for group, phase, venues in (
        ("TEST_A", "recovery", ("XNYS", "XLON", "XTKS")),
        ("TEST_B", "contraction", ("XTSE", "XPAR", "XASX")),
    ):
        flow, capital = industry(phase)
        for family, data in (("physical", flow), ("capital", capital)):
            panel[family][group] = [fixture(group, data, "2026-09-30", "2026-10-22T13:00:00Z")]
        for market in venues:
            key = "TEST_" + market
            cur = MARKETS[market][1]
            price = 10 / FX[cur]
            item = dict(
                id=key,
                issuer="ISSUER_" + market,
                ticker=key,
                mic=market,
                currency=cur,
                lot=100 if market == "XTKS" else 1,
                industry=group,
                cap_usd=1e9,
                adv60_usd=3e6,
            )
            members.append(item)
            panel["statements"][key] = [
                fixture(key, company(item, price), "2026-09-30", "2026-10-25T13:00:00Z")
            ]
            quotes = panel["quotes"][key] = []
            previous = None
            for i, d in enumerate(dates):
                t, _ = decision_clock(d)
                local, _, closed = session(market, t, 2, 0)
                if not quotes or quotes[-1]["period"] != local.isoformat():
                    q = dict(
                        close=price,
                        fx=FX[cur],
                        fx_at=stamp(closed),
                        currency=cur,
                        high252=1.5 * price,
                        ref126=0.92 * price,
                        adv60_usd=3e6,
                        share_basis="series1",
                    )
                    quotes.append(
                        fixture(key, q, local.isoformat(), stamp(closed + timedelta(minutes=1)))
                    )
                if previous:
                    opening = session(market, previous, 1, 1)[1]
                    while opening <= t:
                        data = dict(
                            price=price,
                            currency=cur,
                            fx=FX[cur],
                            fx_at=stamp(opening),
                            open_at=stamp(opening),
                            split=1,
                            net_dividend=0,
                        )
                        openings.setdefault(stamp(opening), {})[key] = fixture(
                            key,
                            data,
                            session(market, opening, 1, 0)[0].isoformat(),
                            stamp(opening + timedelta(seconds=30)),
                        )
                        opening = session(market, opening, 1, 1)[1]
                previous = t
                references[BENCHMARK][d] = fixture(
                    BENCHMARK,
                    dict(level=100 + i * 0.01, kind="total_return", currency="USD"),
                    d,
                    stamp(t),
                )
    # A new release in November changes the two industries in opposite directions.
    for group, phase in (("TEST_A", "contraction"), ("TEST_B", "recovery")):
        flow, _ = industry(phase)
        panel["physical"][group].append(
            fixture(group, flow, "2026-09-30", "2026-11-25T12:00:00Z", 1)
        )
    u = fixture("universe", {"members": members}, "2026-10-23", "2026-10-26T14:00:00Z")
    return dict(
        strategy=STRATEGY,
        version=VERSION,
        mode="synthetic",
        contract_sha256=contract(u),
        dates=dates,
        universe=u,
        panel=panel,
        openings=openings,
        references=references,
    )
