"""Industry diagnostics and company-level signals. All cutoffs are inclusive."""

from __future__ import annotations

from calendar import monthrange
from collections import Counter, defaultdict
from itertools import pairwise
from statistics import median

from .inputs import (
    Unavailable,
    closing_quote,
    day,
    digest,
    number,
    positive,
    stamp,
    vintage,
)


def physical(data):
    """Four comparable quarters ordered [previous YoY base, latest YoY base, previous, latest]."""
    rows = data["quarters"]
    if len(rows) != 4 or len({row["unit"] for row in rows}) != 1 or not rows[0]["unit"]:
        raise Unavailable("physical_window_or_units")
    dates = [day(row["end"]) for row in rows]
    months = [d.year * 12 + d.month for d in dates]
    if [months[-1] - m for m in months] != [15, 12, 3, 0] or any(
        d.day != monthrange(d.year, d.month)[1] for d in dates
    ):
        raise Unavailable("invalid_quarter_windows")
    for row in rows:
        for key in ("demand", "supply", "stocks", "capacity", "price"):
            positive(row[key], key)
        number(row["utilization"], "utilization", 0, 1.1)
        number(row["spread"], "spread")

    def changes(base, now):
        growth = {k: now[k] / base[k] - 1 for k in ("demand", "supply", "capacity", "price")}
        growth["balance"] = growth["demand"] - growth["supply"]
        growth["inventory_days"] = (now["stocks"] / now["demand"]) / (
            base["stocks"] / base["demand"]
        ) - 1
        growth["utilization_pp"] = 100 * (now["utilization"] - base["utilization"])
        growth["spread_change"] = now["spread"] - base["spread"]
        return growth

    return {"prior": changes(rows[0], rows[2]), "latest": changes(rows[1], rows[3])}


def classify(flow, investment):
    """Require independent capacity, cost and investment evidence before calling a turn."""
    trend = physical(flow)
    q, prev = trend["latest"], trend["prior"]
    now = flow["quarters"][-1]
    if investment["unit"] != now["unit"]:
        raise Unavailable("sector_unit_mismatch")
    capex = (
        positive(investment["capex_ttm"], "capex_ttm")
        / positive(investment["capex_prior"], "capex_prior")
        - 1
    )
    additions = number(investment["committed_12m"], "committed_12m", 0)
    closures = number(investment["closures_12m"], "closures_12m", 0)
    pipeline = (additions - closures) / now["capacity"]
    price_cost = now["price"] / positive(investment["marginal_cost"], "marginal_cost")
    curve = positive(investment["forward_12m"], "forward_12m") / now["price"] - 1
    normal = positive(investment["normal_spread"], "normal_spread")
    relative = now["spread"] / normal
    discipline = capex <= 0.02 and pipeline <= 0.015 and q["capacity"] <= 0.02
    votes = {
        "demand": q["demand"] > 0,
        "balance": q["balance"] > 0,
        "destocking": q["inventory_days"] < 0,
        "utilization": q["utilization_pp"] > 0,
        "price": q["price"] > 0,
        "spread": q["spread_change"] > 0,
        "curve": curve <= 0,
    }
    count = sum(votes.values())
    improving = q["balance"] > prev["balance"] or q["inventory_days"] < prev["inventory_days"]
    if (relative >= 1.5 and price_cost >= 1.2) or (capex > 0.10 and pipeline > 0.025):
        phase = "expansion_peak"
    elif count <= 2 and q["balance"] <= 0 and not votes["destocking"]:
        phase = "contraction"
    elif (
        discipline
        and count >= 5
        and votes["balance"]
        and votes["destocking"]
        and votes["demand"]
        and price_cost >= 1
        and relative > 0
    ):
        phase = "recovery"
    elif (
        discipline
        and improving
        and count >= 3
        and relative <= 1
        and (votes["destocking"] or votes["balance"])
        and price_cost >= 0.9
    ):
        phase = "bottom"
    else:
        phase = "uncertain"
    return dict(
        phase=phase,
        votes=votes,
        discipline=discipline,
        capex=capex,
        pipeline=pipeline,
        price_cost=price_cost,
        curve=curve,
        relative_spread=relative,
        **trend,
    )


def company(statement, market, item, cutoff):
    f, q = statement["data"], market["data"]
    if f["currency"] != item["currency"] or f["industry"] != item["industry"]:
        raise Unavailable("unmatched_financials")
    if not f["share_basis"] or q["share_basis"] != f["share_basis"]:
        raise Unavailable("split_basis_mismatch")
    years = f["annual"]
    if len(years) != 5:
        raise Unavailable("need_five_fiscal_years")
    ends = [day(y["end"]) for y in years]
    if any(not 350 <= (b - a).days <= 380 for a, b in pairwise(ends)):
        raise Unavailable("non_consecutive_years")
    if ends[-1] > day(statement["period"]) or (cutoff.date() - ends[-1]).days > 550:
        raise Unavailable("fiscal_coverage")
    margins, profits = [], []
    for year in years:
        rev = positive(year["sales"], "sales")
        margins.append((number(year["ocf"], "ocf") - number(year["capex"], "capex", 0)) / rev)
        profits.append(number(year["earnings"], "earnings") / rev)
    price = q["close"]
    high = positive(q["high252"], "high252")
    if high < price:
        raise Unavailable("inconsistent_price_peak")
    cap = price * positive(f["shares"], "shares")
    sales = positive(f["sales_ttm"], "sales_ttm")
    net_debt = number(f["debt"], "debt", 0) - number(f["cash"], "cash", 0)
    ocf = number(f["ocf_ttm"], "ocf_ttm")
    interest = number(f["interest_ttm"], "interest_ttm", 0)
    ebit = number(f["ebit_ttm"], "ebit_ttm")
    due = number(f["due_12m"], "due_12m", 0)
    if due > f["debt"]:
        raise Unavailable("inconsistent_maturities")
    leverage = net_debt / ocf if ocf > 0 else None
    share_change = f["shares"] / positive(f["shares_yoy"], "shares_yoy") - 1
    cost = positive(f["unit_cost"], "unit_cost") / positive(
        f["industry_unit_cost"], "industry_unit_cost"
    )
    exposure = number(f["exposure"], "exposure", 0, 1)
    fcf_yield = median(margins) * sales / cap
    earnings_yield = median(profits) * sales / cap
    cash_years = sum(m > 0 for m in margins)
    drawdown = 1 - price / high
    momentum = price / positive(q["ref126"], "ref126") - 1
    catalysts = {
        "operating": ebit / sales > number(f["ebit_margin_yoy"], "ebit_margin_yoy"),
        "buyback": share_change <= -0.01,
        "price_turn": momentum > 0,
        "deleveraging": net_debt < number(f["net_debt_yoy"], "net_debt_yoy"),
    }
    checks = {
        "funding": f["cash"] + number(f["undrawn_committed"], "undrawn_committed", 0) >= due,
        "cash_flow": ocf > 0 and cash_years >= 3,
        "debt": leverage is not None and leverage <= 3,
        "interest": ebit > 0 and ebit >= 2 * interest,
        "cost": cost <= 1.10,
        "exposure": exposure >= 0.60,
        "dilution": share_change <= 0.05,
        "liquidity": positive(q["adv60_usd"], "adv60_usd") >= 2e6,
        "normalized_profit": min(fcf_yield, earnings_yield) > 0,
    }
    return dict(
        fcf_yield=fcf_yield,
        earnings_yield=earnings_yield,
        normalized_yield=(fcf_yield + earnings_yield) / 2,
        leverage=leverage,
        cost=cost,
        exposure=exposure,
        cash_years=cash_years,
        share_change=share_change,
        drawdown=drawdown,
        momentum=momentum,
        catalysts=catalysts,
        checks=checks,
        industry=item["industry"],
    )


def ramp(x, low, high):
    return min(100, max(0, 100 * (x - low) / (high - low)))


def score(row, peer_yield, industry, ablate, held):
    """Absolute gates cannot be offset by high cross-sectional ranks."""
    y = row["normalized_yield"]
    value = 0.6 * ramp(y, 0.02, 0.14) + 0.4 * ramp(y - peer_yield, -0.03, 0.05)
    quality = (
        row["cash_years"] * 20
        + ramp(1 - row["cost"], -0.1, 0.2)
        + ramp(-(row["leverage"] if row["leverage"] is not None else 4), -3, 1)
    ) / 3
    votes = sum(row["catalysts"].values())
    blocks = dict(
        value=value,
        quality=quality,
        allocation=ramp(-row["share_change"], -0.05, 0.03),
        dislocation=ramp(row["drawdown"], 0.05, 0.40),
        catalyst=votes * 25,
    )
    base = sum(
        blocks[k] * w
        for k, w in zip(
            ("value", "quality", "allocation", "dislocation", "catalyst"),
            (0.30, 0.20, 0.15, 0.20, 0.15),
        )
    )
    phase = industry["phase"]
    cycle = {"bottom": 65, "recovery": 100, "uncertain": 0, "expansion_peak": 0, "contraction": 0}[
        phase
    ]
    total = base if ablate else 0.8 * base + 0.2 * cycle
    reasons = [k for k, ok in row["checks"].items() if not ok]
    if not ablate and phase not in ("recovery", "bottom"):
        reasons.append("cycle:" + phase)
    if held:
        if y < 0.04 or total < 45:
            reasons.append("rerating_or_weakening")
    else:
        if y < 0.07 or y < peer_yield:
            reasons.append("valuation")
        if row["drawdown"] < 0.10:
            reasons.append("dislocation")
        if votes < 2 or not (row["catalysts"]["operating"] or row["catalysts"]["price_turn"]):
            reasons.append("catalyst")
        if total < 65:
            reasons.append("score")
    return dict(
        **row,
        peer_median=peer_yield,
        blocks=blocks,
        base_score=base,
        cycle_score=cycle,
        score=total,
        held=held,
        reasons=reasons,
    )


def remember(doc):
    return {
        k: doc[k]
        for k in (
            "period",
            "revision",
            "published_at",
            "available_at",
            "sha256",
            "source",
            "license",
        )
    } | {"receipt": digest(doc)}


def industry_at(panel, industry, cutoff, mode):
    evidence = {}
    try:
        flow = vintage(panel["physical"].get(industry, []), cutoff, mode, 100, subject=industry)
        evidence["physical/" + industry] = remember(flow)
        if not flow["data"]["quarters"] or flow["data"]["quarters"][-1]["end"] != flow["period"]:
            raise Unavailable("physical_period_mismatch")
        invest = vintage(panel["capital"].get(industry, []), cutoff, mode, 185, subject=industry)
        evidence["capital/" + industry] = remember(invest)
        if abs((day(invest["period"]) - day(flow["period"])).days) > 100:
            raise Unavailable("unaligned_industry_dates")
        return classify(flow["data"], invest["data"]), evidence
    except (ValueError, KeyError, TypeError) as exc:
        return {"phase": "insufficient", "reason": str(exc)}, evidence


def select(securities, panel, cutoff, mode, held=(), *, ablate=False):
    """Evaluate one information set, producing diagnostics and non-executable targets."""
    if not set(held) <= securities.keys():
        raise ValueError("Held instrument outside frozen universe")
    industries, factors, missing, evidence = {}, {}, {}, {}
    peers = defaultdict(list)
    for industry in sorted({s["industry"] for s in securities.values()}):
        industries[industry], receipts = industry_at(panel, industry, cutoff, mode)
        evidence.update(receipts)
    for key, item in sorted(securities.items()):
        group = item["industry"]
        try:
            q = closing_quote(panel["quotes"].get(key, []), item, cutoff, mode)
            f = vintage(panel["statements"].get(key, []), cutoff, mode, 200, subject=key)
            evidence["quote/" + key] = remember(q)
            evidence["statement/" + key] = remember(f)
            factors[key] = company(f, q, item, cutoff)
            peers[group].append(factors[key]["normalized_yield"])
        except (ValueError, KeyError, TypeError) as exc:
            missing[key] = str(exc)
    counts = Counter(item["industry"] for item in securities.values())
    ranked = {}
    for key, row in factors.items():
        group = row["industry"]
        if len(peers[group]) < max(3, 0.8 * counts[group]):
            missing[key] = "peer_coverage"
        elif industries[group]["phase"] == "insufficient":
            missing[key] = "missing_industry"
        else:
            ranked[key] = score(row, median(peers[group]), industries[group], ablate, key in held)
    uncertain = {
        k
        for k, r in ranked.items()
        if not ablate and industries[r["industry"]]["phase"] == "uncertain"
    }
    reasons = []
    if len(ranked) < 0.8 * len(securities):
        reasons.append("universe_coverage")
    if set(held) & (missing.keys() | uncertain):
        reasons.append("held_evidence_incomplete")
    if ranked and len(uncertain) == len(ranked):
        reasons.append("no_resolved_industry")
    targets = None
    if not reasons:
        targets = {}
        sector_count = Counter()
        for key in sorted(ranked, key=lambda k: (-ranked[k]["score"], k)):
            row = ranked[key]
            if row["reasons"]:
                continue
            group = row["industry"]
            if len(targets) >= 10 or sector_count[group] >= 3:
                row["reasons"].append("portfolio_limit")
                continue
            # Fixed slots avoid levering a concentrated portfolio in a weak cycle.
            targets[key] = 0.095 if ablate or industries[group]["phase"] == "recovery" else 0.05
            sector_count[group] += 1
    return dict(
        as_of=stamp(cutoff),
        variant="company_only" if ablate else "full",
        status="abstain" if reasons else "targets" if targets else "cash",
        blockers=reasons,
        targets=targets,
        ranked=ranked,
        missing=missing,
        industries=industries,
        evidence=evidence,
    )
