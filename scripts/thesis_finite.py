"""Audit loss-making commercial projects with overlapping fixed-life cohorts.

The ordinary continuation test requires a growing concern and comparable earnings.
This contract requires a finite inventory of deliveries, expiry, a signed loss,
and suspension. It does not grandfather a company, a release or a receipt.
"""

from datetime import date
from statistics import median
import re
from urllib.parse import urlsplit

from thesis_continuation import CAPITAL_VERSION, VERSION, same_tree
from thesis_contract import schema_digest
from thesis_growth import number, same, validate as validate_growth
from thesis_method import narrative

PROTOCOL = "cohort-runoff/1"


def check(ok, reason):
    if not ok:
        raise ValueError(f"{PROTOCOL} · {reason}")


def validate(plan):
    """Call after the common market, benchmark and external method checks."""
    c, m, rule = (plan[k] for k in ("continuation", "maturity", "methodReview"))
    s, v, inputs = plan["sources"], plan["valuation"], plan["inputs"]
    year = date.fromisoformat(plan["asOf"]).year
    check(
        plan["finiteProtocol"] == PROTOCOL
        and c["version"] == VERSION
        and m["version"] == CAPITAL_VERSION
        and c["rule"] == "finite"
        and c["method"] == "cohorts"
        and c["terminal"] is None
        and c["base"] == "sales"
        and rule["selected"] == "dcf"
        and rule["status"] == "conditional"
        and rule["coverage"] == "limited"
        and rule["unit"] == "USD"
        and plan["horizon"] == year + 5
        and plan["asOf"].endswith("-12-31")
        and plan["baseYear"] == year - 1,
        "perímetro",
    )
    check(
        all(
            urlsplit(r["url"]).scheme == "https"
            and urlsplit(r["url"]).hostname
            and r["title"].strip()
            for r in s.values()
        ),
        "fuentes",
    )

    def refs(keys):
        check(len(set(keys)) == len(keys) >= 2 and set(keys) <= s.keys(), "referencias")

    def prose(obj, names):
        check(
            all(narrative(obj.get(k)) for k in names.split()), "justificación " + names
        )

    refs(c["refs"])
    prose(c, "calibration comparison finance residual timing limits")
    reopen = plan["reopening"]
    check(
        re.fullmatch("[0-9a-f]{64}", reopen["priorPlan"])
        and narrative(reopen["prior"])
        and reopen["source"] in s,
        "antecedente",
    )
    check(
        c["direct"] == 0 < c["short"] < c["duration"] < c["long"] < c["life"]
        and c["reloadDelay"] == 3
        and c["life"] == 60
        and c["duration"] == 6
        and c["rampRate"] > c["sectorTerminal"] > 0
        and 0 < c["step"] < 0.1,
        "transición",
    )
    check(
        set(c["matched"])
        == set(m["activity"])
        == set(plan["businesses"])
        == {"Desarrollo", "Combustible"},
        "cobertura",
    )
    for name, b in m["activity"].items():
        refs(b["refs"])
        prose(b, "scope access")
        src, end, unit, low, high = b["adjacent"]
        check(
            src in b["refs"]
            and end >= year
            and unit
            and 0 <= low < high
            and b["observed"][0] in s
            and all(number(x) and x >= 0 for x in b["observed"][1:])
            and c["matched"][name]["positive"] != c["matched"][name]["negative"]
            and plan["businesses"][name]["mode"] == "bounds",
            name,
        )
    e, management, cap = m["estimates"], m["management"], m["capital"]
    refs(e["refs"])
    refs(management["refs"])
    refs(cap["refs"])
    prose(e, "limit")
    prose(management, "bias variance reason")
    prose(cap, "charges treatment economics")
    check(
        len(cap["history"]) >= 2
        and all(number(x) and x < 0 for x in cap["history"])
        and management["annual"] == management["quarters"] == []
        and len(management["history"]) >= 3
        and all(len(r) == 4 and all(r) for r in management["history"])
        and len({r[0] for r in management["decisions"]})
        == len(management["decisions"])
        == 7
        and all(
            len(r) == 3 and r[1] and r[2].startswith("9.1.")
            for r in management["decisions"]
        ),
        "pérdidas, ausencia de guía e hitos contrastados",
    )
    obs = rule["observations"]
    check(
        e["year"] == year + 1
        and e["consensus"]["eps"] < 0 < e["consensus"]["sales"]
        and e["quarter"] > 0
        and e["lastReport"] in [r["available"] for r in s.values()]
        and all(s[r["source"]]["available"] >= e["lastReport"] for r in obs)
        and any(x["kind"] == "independent" and x["action"] == "control" for x in obs)
        and any(x["kind"] == "proxy" and x["value"] == e["proxy"] for x in obs),
        "estimaciones",
    )
    for metric, unit in [("eps", "USD"), ("sales", "M USD")]:
        for y in (year, year + 1):
            values = [
                x["value"]
                for x in obs
                if x["period"] == str(y)
                and x["metric"] == metric
                and x["kind"] == "consensus"
                and x["unit"] == unit
                and x["action"] == "test"
            ]
            check(
                values and (y == year or e["consensus"][metric] in values),
                "panel por ejercicio",
            )
    check(
        v["metric"] == "EV/Ventas" and v["period"] == "LTM" and len(v["groups"]) == 1,
        "contraste comercial",
    )
    g = next(iter(v["groups"].values()))
    screen = m["screen"]
    refs(screen["unscaled"])
    prose(screen, "near")
    check(
        set(screen["ranges"]) == {"growth", "margin", "de", "capexSales"}
        and all(narrative(x) for x in screen["exclude"].values()),
        "filtros",
    )
    sample = {}
    seen = set()
    for a in m["analogues"]:
        k = a["issuer"], a["date"]
        check(
            k not in seen
            and k[1] <= s[a["source"]]["available"]
            and a["ref"] in s
            and a["metric"] == v["metric"]
            and a["period"] == v["period"]
            and a["multiple"] > 0,
            "datos de análogos",
        )
        seen.add(k)
        accepted = k[0] not in screen["exclude"] and all(
            lo <= a[f] <= hi for f, (lo, hi) in screen["ranges"].items()
        )
        check(a["include"] is accepted, "aceptación no reproducible")
        if accepted:
            sample[k] = a
    check(
        len(seen) > len(sample)
        and len(g["current"]) >= 2
        and len(g["history"]) >= 4
        and sample
        == {(a["issuer"], a["date"]): a for a in g["history"] + g["current"]},
        "muestra",
    )
    for a in g["cases"].values():
        r = a["growth"]
        check(
            a["cost"] > r == c["sectorTerminal"]
            and a["roi"] > r
            and same(a["investment"], r / a["roi"])
            and same(
                a["multiple"],
                a["margin"]
                * (1 - inputs["tax"])
                * (1 - r / a["roi"])
                * (1 + r)
                / (a["cost"] - r),
            ),
            "capital y múltiplo industrial",
        )
    check(
        cap["paid"] + cap["estimate"] <= cap["support"]
        and cap["portion"] == 0.5
        and cap["expires"] < plan["horizon"]
        and 0 < cap["rf"] < cap["rf"] + cap["spread"] < 1
        and all(
            x > 0
            for x in cap["capacity"]
            + [cap["inventory"], cap["firstLoad"], cap["refuel"]]
        )
        and cap["firstPlant"] < cap["secondPlant"] < cap["thirdPlant"],
        "apoyo y capacidad",
    )
    check(
        all(
            len(inputs[k]) == 5 and all(number(x) and x >= 0 for x in inputs[k])
            for k in ("cost", "public", "capex", "refund", "other", "overhead")
        )
        and len(inputs["cases"]) == len(inputs["scale"]) == 4
        and 0 < inputs["reserve"] < inputs["cash"] + inputs["quarter"]
        and 0 < inputs["commission"] < 1
        and inputs["spot"] > 0
        and 0 < inputs["tax"] < 1
        and 0 < inputs["wc"] < 1
        and same(inputs["cases"][1][7], cap["rf"] + cap["spread"]),
        "presupuesto",
    )
    for case in inputs["cases"]:
        name, years, fee, service, fuel, sm, fm, rate, issue, fixed, factory = case
        check(
            name
            and years
            and all(type(y) is int and y >= plan["horizon"] for y in years)
            and min(fee, service, fuel, issue, fixed) > 0
            and 0 < sm < 1
            and 0 < fm < 1
            and 0 < rate < 1
            and factory in (0, 1),
            "cohortes y márgenes",
        )

    check(
        inputs["firstA"] > 0
        and all(
            number(inputs[k]) and inputs[k] >= 0
            for k in ("units", "grants", "stock", "warrant", "feeFirst")
        )
        and 0 < inputs["kw"] < inputs["kstock"]
        and all(number(x) and x > 0 for x in inputs["scale"])
        and -1 < inputs["esc"] < 1,
        "títulos y escalas",
    )
    check(
        all(number(cap[k]) and cap[k] >= 0 for k in ("paid", "estimate", "support"))
        and year <= cap["expires"]
        and len(cap["capacity"]) == 3
        and year < cap["firstPlant"] < cap["thirdPlant"] <= year + c["life"]
        and all(
            type(cap[k]) is int
            for k in ("expires", "firstPlant", "secondPlant", "thirdPlant")
        )
        and all(type(n) is int for n in cap["capacity"]),
        "fechas y cantidades físicas",
    )
    check(
        len({x[0] for x in inputs["cases"]}) == 4
        and all(max(x[1]) <= year + c["life"] for x in inputs["cases"]),
        "casos o fechas fuera de ciclo",
    )
    quarters = [r["available"] for r in s.values() if "10-Q" in r["title"]]
    check(quarters and e["lastReport"] == max(quarters), "último informe trimestral")
    for name, pair in c["matched"].items():
        refs(pair["refs"])
        prose(pair, "positive negative reason exposure")
        check(
            pair["test"].strip()
            and pair["sector"] == g["universe"]
            and len(m["activity"][name]["observed"]) == 3,
            "contraste por actividad",
        )
    # The reopening adds documentary tests only. Reconstruct the frozen economic plan.
    legacy = {k: v for k, v in plan.items() if k not in ("finiteProtocol", "reopening")}
    legacy["continuation"] = {
        k: v
        for k, v in c.items()
        if k
        not in (
            "life",
            "reloadDelay",
            "direct",
            "step",
            "rampRate",
            "sectorTerminal",
            "calibration",
            "comparison",
            "finance",
        )
    }
    legacy["maturity"] = {
        "version": m["version"],
        "analogues": m["analogues"],
        "estimates": {"consensus": e["consensus"]},
        "management": {k: management[k] for k in ("annual", "quarters", "reason")},
    }
    check(schema_digest(legacy) == reopen["priorPlan"], "huella económica de origen")
    return schema_digest(plan)
