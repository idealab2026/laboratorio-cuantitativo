"""Finite contract and fuel deliveries. Rebuild the signed ledger from the plan.

Cash is financed every quarter up to the exit. Subsequent deficits are
discounted once. No renewal beyond the last delivery and no terminal sale.
"""

from datetime import date
from math import prod
from hashlib import sha256
from statistics import median
from thesis_contract import schema_digest
from thesis_growth import trajectory, same, validate as validate_growth
from thesis_continuation import same_tree
from thesis_finite import check


def evaluate(plan):
    check(
        plan["asOf"] == "2026-12-31" and plan["horizon"] == 2031,
        "calendario del presupuesto de proyectos",
    )
    I = plan["inputs"]
    capex = plan["maturity"]["capital"]
    group = next(iter(plan["valuation"]["groups"].values()))
    c = plan["continuation"]
    N0 = I["firstA"] + I["units"] + I["grants"]
    P = I["spot"]

    def equity(eq, shares, first, dow=True, opt=True):
        if eq <= 0 or shares <= 0:
            return None
        for strike, q, eligible in [
            (I["kw"], I["warrant"], dow and first <= 2031),
            (I["kstock"], I["stock"], opt),
        ]:
            if eligible and eq / shares > strike:
                shares += q
                eq += strike * q
        return eq / shares

    def cagr(p, spot=P):
        return (p / spot) ** 0.2 - 1 if p and p > 0 and spot > 0 else None

    def make(i=1, **z):
        name, years, fee, sv, fu, sm, fm, r, issue, post, expansion = I["cases"][i]
        r += z.get("dr", 0)
        issue = z.get("issue", issue)
        dur = z.get("dur", c["duration"])
        s = I["scale"][i]
        esc = z.get("esc", I["esc"])
        years = sorted(t + z.get("lag", 0) for t in z.get("years", years))
        life = z.get("life", c["life"])
        first = min(years, default=3000)
        final = max(years, default=2031) + life
        credit = max(
            0, z.get("ceiling", capex["support"]) - capex["paid"] - capex["estimate"]
        )
        az = years[1] + 5 if len(years) > 1 else 9999
        reserve = z.get("reserve", I["reserve"])
        q0 = I["cash"] + I["quarter"] - z.get("loss", 0)
        q = q0
        sh = N0 + z.get("extra", 0)
        base = z.get("unit", 1)
        capfactor = z.get("cap", 1)
        margin = z.get("dm", 0)
        cf = []
        proj = []
        pre = []
        stock = 0
        okfuel = True
        minstock = 0
        wc = I["wc"] * 25
        avail = z.get("access", True)
        raised = 0
        firstgap = None
        unfunded = q
        pv = 0
        fund_ok = True
        pvparts = [0] * 5
        scale = z.get("reimb", 1)
        dcfCum = 0
        worst = 0
        lowest = q
        peak = 0
        profit = 0
        for y in range(2027, final + 1):
            j = y - 2027
            h = max(0, y - 2031)
            inf = (1 + esc) ** h
            if z.get("ramp") and h:
                inf = prod(
                    1 + esc * max(0, 1 - (a - 1) / z["ramp"]) for a in range(1, h + 1)
                )
            n = years.count(y)
            prior = sum(0 < t - y <= dur for t in years) if dur else n
            live = sum(0 <= y - t < life for t in years)
            reload = sum(3 <= y - t < life for t in years)
            special = int(0 < first - y <= dur) if dur else int(y == first)
            feeY = (
                (special * I["feeFirst"] + (prior - special) * fee)
                / max(1, dur)
                * base
                * inf
            )
            servY = (
                (prior * sv * 0.15 / max(1, dur) + live * sv * 0.85 / 60) * base * inf
            )
            fuelY = (n * 0.10 + reload * 0.9 / 57) * fu * base * inf
            servY *= z.get("serviceFactor", 1)
            fuelY *= z.get("fuelFactor", 1)
            capacity = (
                (capex["capacity"][0] if y >= capex["firstPlant"] else 0)
                + (
                    capex["capacity"][1]
                    if y >= capex["secondPlant"] and i >= 1 and z.get("tx", True)
                    else 0
                )
                + (
                    capex["capacity"][2]
                    if expansion and y >= capex["thirdPlant"] and z.get("tx", True)
                    else 0
                )
            )
            need = capex["firstLoad"] * n + reload * capex["refuel"]
            stock = min(z.get("storage", capex["inventory"]), stock + capacity - need)
            minstock = min(minstock, stock)
            okfuel = okfuel and stock >= 0
            peak = max(peak, need)
            if not h:
                gov = I["public"][j] * s * scale
                direct = I["cost"][j] * s
                fixed = I["overhead"][j] * (0.9 if i == 0 else 1 + 0.08 * max(0, i - 1))
                gross = I["capex"][j] * (0.7 if i == 0 else 1 + 0.15 * max(0, i - 1))
                refund = I["refund"][j] * s * scale
                da = [5, 14, 24, 32, 40][j]
                other = I["other"][j]
                extra = 0
                requested = min(gov, direct * capex["portion"])
                investment = (
                    min(refund, gross * capfactor * capex["portion"]) if j <= 1 else 0
                )
                frac = (
                    min(1.0, credit / max(1e-10, requested + investment))
                    if y <= capex["expires"]
                    else 0
                )
                if z.get("march"):
                    frac = min(frac, 0.25 if not j else 0)
                gov = requested * frac
                refund = investment * frac
                credit -= gov + refund
                if "consensus" in z and j == 0:
                    extra = z["consensus"] - gov - other - feeY - servY - fuelY
                    direct += extra * (1 - z.get("flowthrough", 0))
            else:
                gov = refund = direct = other = extra = 0
                fixed = post * inf
                da = 0
                gross = (
                    (160 if i > 0 and 2032 <= y <= 2034 else 0)
                    + (200 if expansion and 2033 <= y <= 2036 else 0)
                ) * inf
            gross *= capfactor
            sales = gov + other + servY + fuelY + feeY + extra
            costs = (
                direct + (servY + other) * (1 - sm - margin) + fuelY * (1 - fm - margin)
            )
            if y >= az:
                costs += z.get("amazon", 0) * (sales - gov)
            overhead = fixed * z.get("fixed", 1)
            op = sales - costs - overhead
            tax = max(op, 0) * I["tax"]
            nopat = op - tax
            balance = I["wc"] * (sales - gov) if y < final else 0
            delta = balance - wc
            wc = balance
            # Services include sustaining plant and depreciation; maintenance equals depreciation in the long run.
            if h:
                da = 0.04 * sales
            cap = gross + (da if h else 0)
            flow = nopat + da - cap + refund - delta
            row = dict(
                y=y,
                start=n,
                pre=prior,
                live=live,
                reload=reload,
                capacity=capacity,
                need=need,
                inventory=stock,
                gov=gov,
                other=other,
                fee=feeY,
                services=servY,
                fuel=fuelY,
                sales=sales,
                costs=costs,
                fixed=overhead,
                op=op,
                tax=tax,
                nopat=nopat,
                da=da,
                gross=cap,
                refund=refund,
                wc=balance,
                delta=delta,
                fcf=flow,
            )
            if h:
                d = 1 / (1 + r) ** h
                disc = flow * d
                pv += disc
                dcfCum += flow
                worst = min(worst, dcfCum)
                profit += max(flow, 0) * d
                for idx, part in enumerate(
                    [
                        feeY,
                        servY * (sm + margin),
                        fuelY * (fm + margin),
                        -overhead - (z.get("amazon", 0) * sales if y >= az else 0),
                        -tax - gross - delta,
                    ]
                ):
                    pvparts[idx] += part * d
                row.update(d=d, discounted=disc, cum=dcfCum)
                proj.append(row)
            else:
                funding = 0
                start = q
                ss = sh
                for quarter in range(1, 5):
                    q += flow / 4
                    unfunded += flow / 4
                    lowest = min(lowest, unfunded)
                    gap = max(0, reserve - q)
                    if gap > 1e-8 and not firstgap:
                        firstgap = str(y) + "T" + str(quarter)
                    new = gap / (1 - I["commission"]) if avail and issue > 0 else 0
                    q += new * (1 - I["commission"])
                    sh += new / issue if new else 0
                    funding += new
                    if q < reserve - 1e-6 or sh + I["stock"] + I["warrant"] > 1868:
                        fund_ok = False
                    cf.append(
                        dict(
                            period=str(y) + "T" + str(quarter),
                            cash=q,
                            unfunded=unfunded,
                            new=new,
                            shares=sh,
                            flow=flow / 4,
                        )
                    )
                raised += funding
                row.update(
                    begin=start,
                    raised=funding,
                    cash=q,
                    shares=sh,
                    eps=(op - tax) / ((ss + sh) * 0.5),
                    unfunded=unfunded,
                )
                pre.append(row)
        check(same(sum(pvparts), pv), "descomposición del flujo")
        # Mark financial deficit separately. No forced zero or dilution twice.
        postNeed = max(0, reserve - (q + worst))
        actual_ok = (
            fund_ok
            and okfuel
            and (not postNeed or z.get("postaccess", avail))
            and bool(years)
            and z.get("evidence", True)
        )
        net = pv + q - z.get("tra", 0)
        mark = equity(net, sh, first) if actual_ok else None
        factor = z.get(
            "mul", group["cases"][["low", "central", "high", "high"][i]]["multiple"]
        )
        com = pre[-1]["sales"] - pre[-1]["gov"]
        comp = (
            equity(com * factor + q, sh, first)
            if actual_ok and factor and factor > 0 and com > 0
            else None
        )
        spot = z.get("spot", P)
        req = spot * 1.15**5
        return dict(
            name=name,
            years=years,
            r=r,
            issue=issue,
            pre=pre,
            cf=cf,
            post=proj,
            postNeed=postNeed,
            postWorst=worst,
            peak=peak,
            lowStock=minstock,
            okfuel=okfuel,
            ok=actual_ok,
            reason="Sin financiación o capacidad"
            if not actual_ok
            else "Flujos y caja insuficientes"
            if not mark
            else "Condicionado",
            support=sum(v["gov"] + v["refund"] for v in pre),
            pv=pv,
            pvparts=pvparts,
            positive=profit,
            net=net,
            shares=sh,
            cash=q,
            raised=raised,
            gap=firstgap,
            min=lowest,
            px=mark,
            cagr=cagr(mark, spot),
            entry=mark / 1.15**5 if mark else None,
            comp=comp,
            com=com,
            mul=factor,
            compCagr=cagr(comp, spot),
            needEV=req * sh
            - q
            + max(0, req - I["kw"]) * I["warrant"] * (first <= 2031)
            + max(0, req - I["kstock"]) * I["stock"],
            req=req,
        )

    def brief(m):
        return {k: v for k, v in m.items() if k not in ("pre", "post", "cf")}

    M = [make(i) for i in range(4)]
    A, B, C, X = M
    E = make(3, years=list(range(2031, 2053)))
    tests = [
        ("Centro", {}),
        ("Sin prórroga", dict(march=True)),
        ("Techo de 1.100", dict(ceiling=1100)),
        ("Techo de 2.150", dict(ceiling=2150)),
        ("Cero cobros futuros", dict(ceiling=0)),
        ("Sin capital", dict(access=False)),
        ("Sin capital desde 2032", dict(postaccess=False)),
        ("Solo TX-1", dict(tx=False)),
        ("Solo Dow", dict(years=[2033])),
        ("Sin inventario", dict(storage=0)),
        ("Sin Dow ni reemplazo", dict(years=[])),
        ("Panel con coste igual", dict(consensus=862.77)),
        ("Panel con margen del 15 %", dict(consensus=862.77, flowthrough=0.15)),
        ("Amazon, cinco puntos", dict(amazon=0.05)),
        ("TRA extraordinario 300", dict(tra=300)),
        ("Reserva de 400", dict(reserve=400)),
        ("Inversión adicional 100", dict(loss=100)),
        ("Compromisos de 312,2 aparte", dict(loss=312.2)),
        ("Sin tramo largo", dict(loss=247.113)),
        ("Licencia de 40 años", dict(life=40)),
        ("Sin múltiplo", dict(mul=None)),
        ("Múltiplo histórico", dict(mul=3.56)),
        ("Múltiplo actual", dict(mul=4.465)),
        ("Emisión a un dólar", dict(issue=1)),
        ("Cambio de precio sin capital", dict(issue=0)),
        ("15 M de derechos", dict(extra=15)),
        ("Mismo tipo favorable", dict(dr=-0.02)),
    ]
    for n, k, l, h in [
        ("Calendario", "lag", -2, 2),
        ("Cobro previo", "dur", 4, 8),
        ("Coste de capital", "dr", -0.02, 0.02),
        ("Precios", "unit", 0.85, 1.15),
        ("Estructura", "fixed", 0.8, 1.2),
        ("Margen", "dm", -0.05, 0.05),
        ("Inversión", "cap", 0.8, 1.2),
        ("Emisión", "issue", 4, 12),
        ("Indexación", "esc", -0.02, 0.02),
        ("Precio de referencia", "spot", 8, 12),
        ("Comparación", "mul", 0.8, 2),
    ]:
        for x in (l, h):
            tests.append((n + " " + str(x), {k: x}))
    stress = [dict(label=k, params=a, **brief(make(**a))) for k, a in tests]
    path = [
        ("Solo Dow", dict(years=[2033])),
        ("Añadir Cascade", dict(years=[2033, 2035, 2036, 2037])),
        ("Añadir tres bloques", {}),
        ("Con Vistra", dict(years=B["years"] + [2041, 2042, 2043])),
        ("Con Hartlepool", dict(years=B["years"] + list(range(2041, 2047)))),
    ]
    direction = [dict(label=k, **brief(make(**v))) for k, v in path]
    matrix = [
        [make(dr=dr, esc=esc)["px"] for esc in (-0.02, -0.01, 0, 0.01, 0.02)]
        for dr in [-0.04, -0.02, 0, 0.02, 0.04]
    ]

    def solve(target, k="unit"):
        lo = 1.0
        hi = 20.0
        for _ in range(60):
            mid = (lo + hi) / 2
            if (make(**{k: mid})["px"] or 0) < target:
                lo = mid
            else:
                hi = mid
        check(same(make(**{k: hi})["px"], target), "umbral inverso")
        return hi

    cutoff = plan["asOf"]
    end = "2031-12-31"
    span = (date.fromisoformat(end) - date.fromisoformat(cutoff)).days / 365.25

    def rate(value):
        return (value / P) ** (1 / span) - 1 if value else None

    def comparison(m):
        cost = sum(q["new"] * 1.15 ** ((19 - j) / 4) for j, q in enumerate(m["cf"]))

        def residual(v):
            return equity(m["net"] - v, N0, min(m["years"])) if m["px"] else None

        frozen = (
            equity(
                m["pv"] + m["cash"] / (1 + m["r"]) ** len(m["post"]),
                m["shares"],
                min(m["years"]),
            )
            if m["px"]
            else None
        )
        return dict(
            cagrDates=rate(m["px"]),
            entryDates=m["px"] / 1.15**span if m["px"] else None,
            controlDates=rate(m["comp"]),
            nominal=residual(m["raised"]),
            required=cost,
            prior=residual(cost),
            frozen=frozen,
            netRaise=m["raised"] * (1 - I["commission"]),
            surplus=m["net"] - m["raised"],
            eligible=False,
        )

    capital = [comparison(m) for m in M]

    # An independently valued industrial reference. Only this comparator has a stable tail.
    def reference(n, shock=0, roi=None):
        b = group["cases"]["central"]
        g = c["sectorTerminal"]
        cost = b["cost"]
        roi = roi or b["roi"]
        base = 1
        total = 0
        rows = []
        for j in range(1, n + 1):
            r = g + (c["rampRate"] - g) * (1 - (j - 1) / n) + shock
            base *= 1 + r
            nopat = base * b["margin"] * (1 - I["tax"])
            investment = nopat * r / roi
            free = nopat - investment
            total += free / (1 + cost) ** j
            rows.append(
                dict(
                    year=2031 + j,
                    sales=base,
                    growth=r,
                    nopat=nopat,
                    netInvestment=investment,
                    fcf=free,
                )
            )
        tail = (
            base
            * (1 + g)
            * b["margin"]
            * (1 - I["tax"])
            * (1 - g / roi)
            / (cost - g)
            / (1 + cost) ** n
        )
        multiple = total + tail
        return dict(
            rows=rows, tail=tail, multiple=multiple, usd=make(mul=multiple)["comp"]
        )

    def trial(q):
        return dict(
            price=q["px"],
            returnDates=rate(q["px"]),
            entry=q["px"] / 1.15**span if q["px"] else None,
            enterprise=q["pv"],
            raised=q["raised"],
            shares=q["shares"],
            first=q["gap"],
            need=q["postNeed"],
            inventory=q["lowStock"],
        )

    ramps = []
    for n in [c[k] for k in ("direct", "short", "duration", "long")]:
        q = make(dur=n)
        ramps.append(
            dict(
                duration=n,
                issuer=trial(q),
                sector=reference(n),
                path=[
                    {
                        k: r[k]
                        for k in (
                            "y",
                            "pre",
                            "start",
                            "live",
                            "reload",
                            "gov",
                            "sales",
                            "op",
                            "nopat",
                            "da",
                            "gross",
                            "refund",
                            "delta",
                            "fcf",
                        )
                    }
                    for r in q["pre"] + q["post"]
                ],
            )
        )
    check(
        same(ramps[0]["sector"]["multiple"], B["mul"])
        and same(ramps[2]["issuer"]["price"], B["px"]),
        "ancla de madurez",
    )

    # Independent and matched changes. No relative premium enters the selected DCF.
    def paired(ds, di):
        n = c["duration"]
        bench = reference(n, ds)
        issue = make(esc=di, ramp=n)
        neutral = make(mul=bench["multiple"])["comp"]
        return dict(
            sectorShock=ds,
            companyShock=di,
            control=neutral,
            relative=di - ds,
            price=issue["px"],
            cagr=rate(issue["px"]),
            companyEV=issue["pv"],
            multiple=bench["multiple"],
        )

    step = c["step"]
    pairs = {
        label: paired(ds, di)
        for label, ds, di in [
            ("neutral", 0, 0),
            ("marketDown", -step, 0),
            ("marketUp", step, 0),
            ("issuerDown", 0, -step),
            ("issuerUp", 0, step),
            ("bothDown", -step, -step),
            ("bothUp", step, step),
        ]
    }
    for sign in ("Down", "Up"):
        check(
            same(pairs["market" + sign]["price"], B["px"])
            and same(pairs["issuer" + sign]["price"], pairs["both" + sign]["price"])
            and pairs["both" + sign]["relative"] == 0
            and not same(pairs["both" + sign]["price"], B["px"]),
            "cancelación de prima",
        )
    paths = {}
    breaches = []
    for name, b in plan["businesses"].items():
        rows = []
        for r in b["outlook"]:
            y = r["year"]
            row = dict(year=y, low=r["low"], high=r["high"], share=None)
            if y < 2027:
                sales = (
                    (
                        109.098
                        if y == 2025
                        else 164.364 + plan["maturity"]["estimates"]["quarter"]
                    )
                    if name == "Desarrollo"
                    else 0
                )
                row.update(
                    sales=sales,
                    basis="Cuentas" if y == 2025 else "9M y panel del cuarto trimestre",
                )
            else:
                levels = []
                for idx, q in enumerate(M):
                    u = q["pre"][y - 2027]
                    val = u["sales"] - u["fuel"] if name == "Desarrollo" else u["fuel"]
                    if not r["low"] <= val <= r["high"]:
                        breaches.append(
                            dict(
                                name=q["name"],
                                driver=name,
                                year=y,
                                level=val,
                                limit=r["high"],
                                excess=val - r["high"],
                            )
                        )
                        check(
                            idx == 3 and q["px"] is None,
                            "incumplimiento del mercado accesible",
                        )
                    levels.append(val)
                row.update(
                    sales=levels[1], scenarios=levels, basis="Modelo por entregas"
                )
            rows.append(row)
        paths[name] = dict(rows=rows)
    # Counterfactual transfers only sales, never a target or EPS from another perimeter.
    external = plan["maturity"]["estimates"]["consensus"]
    externalCases = [
        make(consensus=external["sales"], flowthrough=k) for k in (0, 0.15)
    ]
    extra = external["sales"] - paths["Desarrollo"]["rows"][2]["high"]
    check(
        extra > 0
        and ext_finite(externalCases)
        and all(
            q["support"] <= capex["support"] - capex["paid"] - capex["estimate"] + 1e-8
            for q in M + externalCases
        ),
        "contraste exterior y subvención",
    )
    comparisonCases = {
        key: dict(sector=q["mul"], premium=0, multiple=q["mul"], price=q["comp"])
        for key, q in zip(("low", "central", "high"), M)
    }
    relative = dict(
        cases=comparisonCases,
        noPremium=B["comp"],
        unchangedSector=make(mul=group["currentMedian"])["comp"],
        historical=make(mul=group["historyMedian"])["comp"],
    )
    selected = plan["methodReview"]["selected"]
    signature = schema_digest(plan)
    methodResult = dict(
        plan=signature,
        rule=schema_digest(plan["methodReview"]),
        selected=selected,
        status="conditional",
        forecast=None,
        methods={
            k: dict(price=x, cagr=rate(x))
            for k, x in [("dcf", B["px"]), ("market", B["comp"])]
        },
        externalPrice=externalCases[0]["px"],
        external=[
            dict(result=trial(q), first=q["pre"][0], excess=extra, eligible=False)
            for q in externalCases
        ],
        gapSales=external["sales"] - B["pre"][0]["sales"],
        gapEPS=external["eps"] - B["pre"][0]["eps"],
        reconciliation="El contraste capitaliza la venta comercial de 2031. El descuento sustituye ese valor por cánones, servicios y combustible netos de costes, estructura, impuestos e inversión. Ambos suman la misma caja y aplican los mismos derechos.",
        counter=[trial(make(dm=d)) for d in (-0.05, 0.05)],
        bridge=[
            dict(
                case=q["name"],
                industrial=q["com"] * q["mul"],
                components=q["pvparts"],
                deltaEV=q["pv"] - q["com"] * q["mul"],
                enterprise=q["pv"],
                cash=q["cash"],
                shares=q["shares"],
                price=q["px"],
                control=q["comp"],
            )
            for q in M
        ],
    )

    def sample(rows):
        return median(
            median(x["multiple"] for x in rows if x["issuer"] == issuer)
            for issuer in sorted({x["issuer"] for x in rows})
        )

    near = [
        a
        for a in plan["maturity"]["analogues"]
        if a["issuer"] not in plan["maturity"]["screen"]["exclude"]
        and a["date"] < cutoff
        and a["capexSales"] <= 0.15
        and all(
            lo <= a[k] <= hi
            for k, (lo, hi) in plan["maturity"]["screen"]["ranges"].items()
            if k != "capexSales"
        )
    ]
    history = group["history"]
    spread = dict(
        near=sample(near),
        minimum=min(x["multiple"] for x in history),
        maximum=max(x["multiple"] for x in history),
        individual={
            k: sample([a for a in history if a["issuer"] == k])
            for k in sorted({x["issuer"] for x in history})
        },
    )
    continuity = dict(
        version=c["version"],
        terminal=None,
        tests=pairs,
        capital=dict(
            version=plan["maturity"]["version"],
            scenarios=capital,
            ramps=ramps,
            split=spread,
            investment=[reference(6, roi=x) for x in (0.10, 0.14)],
            breaches=breaches,
            access=[
                trial(make(access=False)),
                trial(make(postaccess=False)),
                trial(make(tx=False)),
            ],
        ),
    )
    sector = dict(
        plan=plan,
        plan_sha256=signature,
        paths=paths,
        continuity=continuity,
        relative=relative,
        methodResult=methodResult,
        capitalTerms=dict(start=cutoff, end=end, price=P, years=span),
        revision=dict(
            previous=None,
            first=True,
            scope="Primera cuantificación pública. La ficha de septiembre no tenía salida ni modelo recuperable.",
            changes="Se incorpora la vida finita y se mantienen las hipótesis corregidas por el techo de ayuda.",
            recheck="Verificar la renovación federal, el calendario y la primera venta repetible.",
        ),
    )
    decision = c["calibration"]
    series = []
    shocks = []
    for k in ("Desarrollo", "Combustible", "Ingresos"):
        levels = (
            [u["sales"] for u in paths[k]["rows"]]
            if k in paths
            else [
                a["sales"] + b["sales"]
                for a, b in zip(
                    paths["Desarrollo"]["rows"], paths["Combustible"]["rows"]
                )
            ]
        )
        series.append(
            dict(
                driver=k,
                unit="M USD",
                available=cutoff,
                source="OPV, T3, Y y presupuesto propio",
                mechanism=c["basis"],
                counter=c["contrary"],
                duration=c["timing"],
                trigger=c["trigger"],
                review=c["limits"],
                rows=trajectory(levels, 2025),
            )
        )

        def effect(d):
            if k == "Ingresos":
                return make(unit=1 + d)["px"] - B["px"]
            # Isolated contractual prices at unchanged volumes, dates and fixed overhead.
            return (
                make(
                    **(
                        {"fuelFactor": 1 + d}
                        if k == "Combustible"
                        else {"serviceFactor": 1 + d}
                    )
                )["px"]
                - B["px"]
            )

        shocks.append(
            dict(
                driver=k,
                lower=dict(shock=-0.05, effect=effect(-0.05)),
                upper=dict(shock=0.05, effect=effect(0.05)),
            )
        )
    growth = dict(
        version="9.4.7",
        ticker=plan["ticker"],
        status="conditional",
        cutoff=cutoff,
        baseYear=2026,
        horizon=2031,
        series=series,
        decision=decision,
        decision_sha256=sha256(decision.encode()).hexdigest(),
        forecast=None,
        tests=dict(
            constant_delta=dict(
                unavailable="Una adición lineal indefinida viola el límite de licencias. Contrastar la entrega de un bloque al año hasta 2052 por separado."
            ),
            constant_rate=dict(effect=make(esc=step)["px"] - B["px"]),
            duration=dict(effect=make(dur=4)["px"] - B["px"]),
            margin=dict(effect=make(dm=0.05)["px"] - B["px"]),
            pairs=shocks,
        ),
    )
    return dict(
        sector=sector,
        growth=growth,
        models=M,
        sequenced=E,
        stress=stress,
        direction=direction,
        grid=matrix,
        flat=solve(P),
        required=solve(B["req"]),
        sameRate=brief(make(2, dr=0.02)),
    )


def ext_finite(cases):
    return all(q["px"] and q["pre"][0]["sales"] > 0 for q in cases)


def reconcile(data, ticker, record):
    plan = data["sector"]["plan"]
    validate_growth(data["growth"], ticker)
    check(
        data["rule"] == schema_digest(plan)
        and record["currentClose"] == record["referencePrice"]
        and record["currentCloseDate"] == plan["asOf"] == data["series"][-1]["date"]
        and record["currentCloseCurrency"] == record["currency"],
        "referencia de cierre y plan",
    )
    check(
        all(
            same(h["svc"] + h["grant"], h["sales"])
            and same(h["sales"] - h["opex"], h["op"])
            and same(h["cfo"] - h["gross"] + h["refund"], h["fcf"])
            for h in data["history"]
        ),
        "cuentas y caja",
    )
    prior = None
    for row in data["series"]:
        check(
            (not prior or row["date"] > prior)
            and same(row["price"] / data["series"][0]["price"] - 1, row["xr"])
            and same(
                row["ev"],
                row["capital"] * row["price"] - row["cash"] if row["capital"] else None,
            )
            and same(row["mult"], row["ev"] / row["rev"] if row["ev"] else None),
            "historia de mercado",
        )
        prior = row["date"]
    expected = evaluate(plan)
    for k, v in expected.items():
        check(same_tree(v, data[k]), "registro alterado " + k)
    check(
        data["record"] == record
        and record["currency"] == plan["methodReview"]["unit"]
        and record["referenceDate"] == record["studyDate"] == plan["asOf"]
        and record["targetDate"] == expected["sector"]["capitalTerms"]["end"]
        and record["referencePrice"]
        == plan["inputs"]["spot"]
        == data["series"][-1]["price"]
        and record["ticker"] == ticker
        and record["extraordinaryStatus"] == "not_applicable"
        and "suspendida" in record["valuationStatus"].lower()
        and all(
            record.get(k) is None
            for k in ("forecast", "extraordinaryTarget", "extraordinaryCagr")
        ),
        "ficha y suspensión",
    )
    check(
        [x["net"] for x in data["history"] if x["tag"] in ("2025", "9M26")]
        == plan["maturity"]["capital"]["history"]
        and [data["history"][3]["doe"], data["history"][3]["comm"]]
        == plan["maturity"]["activity"]["Desarrollo"]["observed"][1:],
        "historia y pérdidas",
    )
    for idx, (prefix, m, t) in enumerate(
        zip(
            ("bear", "base", "bull", "extraordinary"),
            expected["models"],
            expected["sector"]["continuity"]["capital"]["scenarios"],
        )
    ):
        check(
            same(record.get(prefix + "Target"), m["px"])
            and same(
                record.get(prefix + "Cagr"), 100 * t["cagrDates"] if m["px"] else None
            ),
            "precio y retorno por fechas " + prefix,
        )
        if idx == 1:
            check(
                same(t["entryDates"], record["priceFor15"])
                and t["surplus"] < 0
                and t["nominal"] is None,
                "umbral y viabilidad",
            )
    return data["sector"]


def visible(sector, tables, sections):
    """Match facts to the rendered chapter and the correct row. A hidden copy is invalid."""
    plan = sector["plan"]

    def fmt(x, n=2):
        return "N/D" if x is None else f"{x:.{n}f}".replace(".", ",").replace("-", "−")

    def show(section, key, text):
        block = sections["sub-" + section]
        hits = [q for q in block.all("span") if q.attrs.get("data-cohort") == key]
        check(len(hits) == 1 and hits[0].text == text, "dato visible " + key)
        node = hits[0]
        while node:
            check(
                not set(node.attrs).intersection(
                    ("hidden", "style", "aria-hidden", "inert")
                )
                and not set(node.attrs.get("class", "").split()).intersection(
                    ("hidden", "sr-only", "visually-hidden")
                ),
                "prueba oculta",
            )
            node = node.parent

    def rows(k):
        return [
            [v.text for v in r.all("td")]
            for r in tables["table:" + k].all("tr")
            if list(r.all("td"))
        ]

    cap = sector["continuity"]["capital"]
    check(
        [r[:3] for r in rows("direction_verdict")]
        == plan["maturity"]["management"]["decisions"],
        "siete decisiones",
    )
    for j, u in enumerate(cap["ramps"]):
        show(
            "9-4",
            "ramp-" + str(j),
            str(u["duration"])
            + " años · "
            + fmt(u["issuer"]["price"], 4)
            + " USD · "
            + fmt(u["sector"]["multiple"], 4)
            + "×",
        )
    for key, u in sector["continuity"]["tests"].items():
        show("9-4", key, fmt(u["price"], 4) + " / " + fmt(u["control"], 4))
    for j, a in enumerate(cap["breaches"]):
        show(
            "9-10", "excess-" + str(j), str(a["year"]) + " · " + fmt(a["excess"]) + " M"
        )
    show(
        "9-1",
        "external-gap",
        fmt(sector["methodResult"]["external"][0]["excess"]) + " M",
    )
    result = rows("official_exit")
    check(len(result) == 4, "cuatro escenarios")
    for (name, *_), r, t, b in zip(
        plan["inputs"]["cases"],
        result,
        cap["scenarios"],
        sector["methodResult"]["bridge"],
    ):
        price = b["price"]
        ret = (price / plan["inputs"]["spot"]) ** 0.2 - 1 if price else None
        check(
            r[0] == name
            and r[2:6]
            == [
                fmt(price),
                fmt(100 * t["cagrDates"]) + " %" if price else "N/D",
                fmt(100 * ret) + " %" if ret else "N/D",
                fmt(t["entryDates"]),
            ],
            "salida, tasas y umbral " + name,
        )
    check(
        "sin pronóstico" in sections["sub-13-2"].text.lower()
        and all(
            v is None
            for v in (cap["scenarios"][1]["nominal"], cap["scenarios"][1]["prior"])
        ),
        "viabilidad",
    )
