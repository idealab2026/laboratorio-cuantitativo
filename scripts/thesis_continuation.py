"""Paired post-exit tests. The evaluator is also embedded in the reproducible report."""
from math import isclose, isfinite, prod
from statistics import median

VERSION = "G02.02/2026-12-29.1"


def insist(ok, message):
    if not ok:
        raise ValueError(f"{VERSION} · {message}")


def numeric(value):
    return type(value) in (float, int) and isfinite(value)


def describe(record, fields):
    for key in fields.split():
        value = record.get(key)
        insist(isinstance(value, str) and len(value.strip()) >= 12 and len(set(value.split())) >= 3, key)


def validate_plan(plan):
    c = plan.get("continuation")
    insist(isinstance(c, dict) and c.get("version") == VERSION, "falta plan de continuidad")
    describe(c, "basis evidence timing residual shock up down contrary trigger limits pricing")
    insist(len({c[k].strip() for k in ("up", "down", "contrary")}) == 3, "contrastes repetidos")
    insist(c.get("base") == "sales" and c.get("method") == "incremental"
           and c.get("rule") in ("rate", "delta", "fade"), "regla no reproducible")
    insist(all(type(c[k]) is int for k in ("short","duration","long"))
           and 0 < c["short"] < c["duration"] < c["long"], "duración sin ambas alternativas")
    insist(all(numeric(c[k]) for k in ("lowerTerminal","terminal","upperTerminal","step"))
           and -1 < c["lowerTerminal"] < c["terminal"] < c["upperTerminal"] and c["step"] > 0,
           "continuidad sin dos signos")
    insist(set(c["matched"]) == set(plan["businesses"]), "negocios sin comparación")
    for record in [c, *c["matched"].values()]:
        refs = record.get("refs")
        insist(isinstance(refs,list) and len(set(refs)) >= 2 and set(refs) <= plan["sources"].keys(),
               "fuentes de la continuidad")
    for name, row in c["matched"].items():
        describe(row, "positive negative test exposure reason sector")
        linked = plan["valuation"]["groups"][plan["businesses"][name]["benchmark"]]
        insist(row.get("sector") == linked["universe"], name + " · universo no emparejado")
        insist(row["positive"] != row["negative"], name + " · signos sin refutación")
    for group in plan["valuation"]["groups"].values():
        ref = group["reference"]
        insist(len(ref) == 5 and all(numeric(v) for v in ref) and ref[4] == c["duration"],
               "referencia no homologable")
        for label, r in group["cases"].items():
            years = dict(low=c["short"], central=c["duration"], high=c["long"])
            insist(r["years"] == years[label] and r["cost"] > c["upperTerminal"]
                   and r["roi"] > 0, "duración o coste incompatible")
            insist(isclose(r["investment"], r["growth"]/r["roi"], abs_tol=1e-8), "reinversión")
    if "backtest" in c:
        history = c["backtest"]
        companies = {plan["ticker"]} | {r["issuer"] for group in plan["valuation"]["groups"].values()
                                    for r in group["current"]}
        insist(companies == set(history["sales"]), "muestra distinta del emisor y sus pares")
        first = history.get("firstYear", 2021)
        length = plan["baseYear"]-first
        insist(type(first) is int and length >= 3, "años de contraste")
        expected = set()
        for company, series in history["sales"].items():
            insist(len(series) == length and all(numeric(x) and x > 0 for x in series),
                   "serie anual incompleta o inválida")
            for j in range(1,length-1):
                for years in range(1,min(c["short"],length-j-1)+1):
                    expected.add((company,first+j,years))
        seen = set()
        for row in history["rows"]:
            key = row["name"], row["start"], row["years"]
            insist(key not in seen and row["years"] > 0 and
                   row["start"]+row["years"] < plan["baseYear"], "ventana histórica")
            seen.add(key)
            sales = history["sales"][row["name"]]
            j = row["start"] - history.get("firstYear", 2021)
            n = row["years"]
            insist(0 < j < len(sales)-n, "origen histórico")
            level = sales[j]
            g = level/sales[j-1]-1
            actual = sales[j+n]
            predicted = [level*(1+g)**n, level+n*(level-sales[j-1]),
                         level*prod(1+g+(c["terminal"]-g)*i/(c["duration"]+1) for i in range(1,n+1))]
            insist(same_tree([actual,predicted,[abs(x/actual-1) for x in predicted]],
                             [row["real"],row["estimate"],row["error"]]), "reproducción del contraste")
        insist(seen and seen == expected, "muestra vacía o parcial")
    else:
        describe(c, "missingHistory substitute")
    return c


def same_tree(a, b):
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(same_tree(a[k],b[k]) for k in a)
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(same_tree(x,y) for x,y in zip(a,b))
    if numeric(a):
        return numeric(b) and isclose(a,b,abs_tol=1e-9,rel_tol=1e-9)
    return type(a) is type(b) and a == b


def continuation_path(g, n, terminal, rule):
    if rule == "rate":
        return [g]*n
    if rule == "delta":
        return [g/(1+i*g) for i in range(1,n+1)]
    insist(rule == "fade", "curva sin soporte")
    return [g+(terminal-g)*i/(n+1) for i in range(1,n+1)]


def flow_value(path, cost, roi, terminal, unit, stable_roi):
    insist(cost > terminal and stable_roi > terminal and roi > 0 and unit > 0, "residual inviable")
    value, weight = 0., 1.
    for rate in path:
        insist(numeric(rate) and rate > -1, "tasa inválida")
        weight *= (1+rate)/(1+cost)
        value += weight*(1-rate/roi)
    return unit*(value+weight*(1+terminal)*(1-terminal/stable_roi)/(cost-terminal))


def evaluate_continuation(sector):
    p, rel, base = sector["plan"], sector["relative"], sector["exit"]["base"]
    c = validate_plan(p)
    groups = p["valuation"]["groups"]
    out = {}
    for key, item in rel["businesses"].items():
        group = groups[p["businesses"][key]["benchmark"]]
        ref = group["reference"]
        unit = item.get("cashPerUnit")
        stable = item.get("stableReturn")
        insist(numeric(unit) and numeric(stable) and unit > 0 and stable > c["upperTerminal"],
               "convertir el denominador nativo a flujo disponible")
        ref_value = flow_value(continuation_path(ref[0],ref[4],c["terminal"],c["rule"]),
                               ref[3],ref[2],c["terminal"],unit,stable)
        rows = sector["paths"][key]["rows"]
        insist(rows[-2]["sales"] > 0, "base sin continuidad, documentar una referencia válida")
        own = rows[-1]["sales"]/rows[-2]["sales"]-1
        scenarios = {}
        for label, r in group["cases"].items():
            market = r["growth"]
            lift = group[r["anchor"]+"Median"]/ref_value
            def trial(rate=market, issuer=own, n=r["years"], terminal=c["terminal"], rule=c["rule"]):
                def side(g):
                    path = continuation_path(g,n,terminal,rule)
                    return path, flow_value(path,r["cost"],r["roi"],terminal,unit,stable)
                rates, benchmark = side(rate)
                series, own_value = side(issuer)
                level = lift*benchmark
                incremental = own_value-benchmark
                insist(level > 0 and level+incremental > 0, "múltiplo inviable")
                return dict(sectorPath=rates, issuerPath=series, sector=level, excess=incremental,
                            multiple=level+incremental, premium=incremental/level)
            initial = trial()
            result = item["cases"][label]
            insist(same_tree(initial["sector"],r["multiple"]) and
                   same_tree(initial["issuerPath"],result["growth"]) and
                   same_tree(initial["multiple"],result["multiple"]) and
                   same_tree(initial["premium"],result["premium"]), "asimetría o prima incoherente " + key)
            scenarios[label] = initial
            if label != "central":
                continue
            probes = {"central":initial, "short":trial(n=c["short"]), "long":trial(n=c["long"]),
                      "lower":trial(terminal=c["lowerTerminal"]), "upper":trial(terminal=c["upperTerminal"])}
            for rule in ("rate","delta","fade"):
                probes[rule] = trial(rule=rule)
            for sign, side in ((-1,"Down"),(1,"Up")):
                shock = sign*c["step"]
                moved = trial(rate=market+shock)
                other = trial(issuer=own+shock)
                moved["fixed"] = moved["sector"]*(1+initial["premium"])
                for test in (moved,other):
                    insist(not isclose(test["multiple"],initial["multiple"],rel_tol=1e-6),
                           "cancelación de mercado o de emisor")
                insist(not isclose(moved["sector"],initial["sector"],rel_tol=1e-6),
                       "perturbación sectorial inerte")
                moved["passThrough"] = ((moved["multiple"]-initial["multiple"])/
                                        (moved["sector"]-initial["sector"]))
                probes["market"+side] = moved
                probes["issuer"+side] = other
                probes["both"+side] = trial(rate=market+shock,issuer=own+shock)
        out[key] = dict(cases=scenarios, probes=probes)
    totals = {}
    for name in probes:
        def aggregate(column):
            return sum(rel["businesses"][key]["basis"]*value["probes"][name][column]
                       for key, value in out.items())/base["basis"]
        def price(m):
            return (base["basis"]*m+base["bridge"])/base["shares"]
        multiple = aggregate("multiple")
        totals[name] = dict(multiple=multiple, price=price(multiple), sector=aggregate("sector"))
        if name.startswith("market"):
            totals[name]["fixedPrice"] = price(aggregate("fixed"))
        if name.startswith(("issuer","market")):
            insist(not isclose(price(multiple), base["price"], rel_tol=1e-6), "cancelación consolidada")
    insist(same_tree(totals["central"]["price"],base["price"]), "puente de continuidad")
    return dict(version=c["version"],segments=out,tests=totals)
