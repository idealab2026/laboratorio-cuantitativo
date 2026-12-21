"""Symmetric burden of proof, from observed levels through the forecast horizon."""
import datetime
import hashlib
import json
import math


def require(ok, message):
    if not ok:
        raise ValueError("9.4.7 · " + message)


def number(n):
    return type(n) in (float, int) and math.isfinite(n)


def same(a, b):
    return a is None if b is None else number(a) and math.isclose(a, b, abs_tol=1e-8)


def trajectory(values, first):
    out = []
    rate = prev = None
    for i, value in enumerate(values):
        require(number(value), "nivel ausente")
        delta = value - prev if i else None
        new = value / prev - 1 if i and prev > 0 else None
        change = new - rate if new is not None and rate is not None else None
        out.append(dict(year=first+i, level=value, delta=delta, rate=new, change=change))
        prev, rate = value, new
    return out


def validate(g, ticker):
    require(g.get("version") == "9.4.7" and g.get("ticker") == ticker, "identidad")
    require(g.get("status") in ("supported", "conditional"), "grado de soporte")
    cutoff = datetime.date.fromisoformat(g["cutoff"])
    require(g["decision"].strip() and hashlib.sha256(g["decision"].encode()).hexdigest()
            == g["decision_sha256"], "decisión operativa")
    a, b = g["baseYear"], g["horizon"]
    require(type(a) is int and type(b) is int and a < b and g["series"], "horizonte")
    names = set()
    for s in g["series"]:
        name = s["driver"]
        require(name not in names, "serie duplicada")
        names.add(name)
        for k in ("driver", "unit", "source", "mechanism", "counter", "duration", "trigger", "review"):
            require(isinstance(s.get(k), str) and s[k].strip() not in ("", "-", "N/D", "TBD"), name+" · "+k)
        require(datetime.date.fromisoformat(s["available"]) <= cutoff, "evidencia posterior")
        rows = s["rows"]
        require(len(rows) >= b-a+2 and rows[0]["year"] <= a-1 and rows[-1]["year"] >= b, "periodos")
        expected = trajectory([r["level"] for r in rows], rows[0]["year"])
        for x, y in zip(expected, rows):
            require(all(k in y and same(y[k], v) for k,v in x.items()), name+" · "+str(x["year"]))
    t = g["tests"]
    for k in ("constant_delta", "constant_rate", "duration", "margin"):
        require(number(t[k].get("effect")) or len(t[k].get("unavailable","").strip()) >= 12, k)
    require(t["pairs"] and names <= {p["driver"] for p in t["pairs"]}, "ensayos incompletos")
    for p in t["pairs"]:
        l, u = p["lower"], p["upper"]
        require(l["shock"] < 0 and same(l["shock"], -u["shock"]) and
                all(number(side["effect"]) for side in (l, u)), "perturbaciones asimétricas")


def check_growth(receipt, ticker, dist, seal, record):
    if hashlib.sha256(receipt.read_bytes()).hexdigest() in ARCHIVE.get(ticker, ()):
        return
    payload = (dist / "reports" / ticker / "calculos.json").read_bytes()
    require(hashlib.sha256(payload).hexdigest() == seal["files"].get("calculos.json"), "registro publicado")
    data = json.loads(payload)
    g = data["growth"]
    validate(g, ticker)
    require(g["cutoff"] == record["referenceDate"] and
            g["horizon"] == int(record["targetDate"][:4]), "ficha y registro")
    if ticker == "PLTR" and seal["version"] == "PLTR · 2026-12-21 · 9.4.7":
        base = data["motor"]["casos"]["Base"]
        require(same(base["price"], record["baseTarget"]), "precio instalado")
        levels = {s["driver"]: {r["year"]:r["level"] for r in s["rows"]} for s in g["series"]}
        require(g["forecast"] is None and data["motor"]["forecast"] is None and
                g["status"] == "conditional" and base["path"][-1]["growth"] > .25,
                "ensayo condicionado y previsión")
        require(set(levels) == {"cust","unit","sales","margin","ebit","eps"}, "cobertura PLTR")
        prior = base["start"]
        for x in base["path"]:
            require(same(x["cust"] - prior["cust"], 179) and
                    same(x["unit"] - prior["unit"], 7288.260/1090 - 3896.163/911) and
                    same(x["sales"], x["cust"] * x["unit"]) and
                    same(x["ebit"], x["sales"] * x["margin"]) and
                    same(levels["eps"][x["year"]], x["ebit"]*.77 / base["shares"]), "actividad por título")
            prior = x
            for key in ("cust","unit","sales","margin","ebit"):
                require(same(levels[key][x["year"]], x[key]), "motor "+key)
        require([v["years"] for v in g["peg"]] == [3,5], "plazos PEG")
        for v in g["peg"]:
            year = g["baseYear"] + v["years"]
            origin = levels["eps"][g["baseYear"]]
            rate = (levels["eps"][year] / origin)**(1 / v["years"]) - 1
            require(same(v["growth"], rate) and same(v["peg26"], record["referencePrice"]/origin/(100*rate)),
                    "PEG operativo")
        for x in base["sel"]["path"]:
            require(same(levels["sales"][x["year"]], x["sales"]), "transición")


# Only unchanged, already signed editions. No opt-out based on version or date.
ARCHIVE = {
    "MSFT": ("57a851a35ab408dd8433f564704ec54d2482f4d106f4d3f602e66f7c84f3207b",),
    "META": ("c45e9de1335f03c57a60002f556b179876e17c001818098c0335d3f703adfdd7",),
    "PLTR": ("7cc34a9ea34cf207fc73d70281dec0d6348abf53ab6072bbf0b2cd570eb27d20",),
    "RKLB": ("36d58648cdeaf59b1b6a91bde821d8d3181404931b9c670755b605069316733e",),
    "AMZN": ("1eb5bee9527c8fa1ad7a73b4c4119927dde6d3545c480f8a6a9c3630e2ba53a4",),
}
