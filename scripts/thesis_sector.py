"""Reconcile each material market with the annual plan and the exit sensitivity.

Run the input check before pricing, the calculation check after modelling, and
the document check during G05 inspection and again on the final Pages files.
"""
import argparse
from datetime import date
import hashlib
import json
import re
from pathlib import Path

from thesis_archive import index_rows
from thesis_contract import Tree, compact, schema_digest
from thesis_growth import number, same, validate as validate_growth

VERSION = "G02.02/2026-12-26.1"
ROOT = Path(__file__).resolve().parents[1]
# Immutable accepted receipts at rollout. A change to the seal, its registered
# ledger or the reviewed web is not covered. No issuer or date exemptions.
BASELINE = {
    "MSFT": ("research/msft/2026-12-15/revision.json",
             "57a851a35ab408dd8433f564704ec54d2482f4d106f4d3f602e66f7c84f3207b"),
    "META": ("research/meta/2026-12-20/revision.json",
             "c45e9de1335f03c57a60002f556b179876e17c001818098c0335d3f703adfdd7"),
    "PLTR": ("research/pltr/2026-12-21-947-archivo/validacion.json",
             "df128509938a09d4398619d7cd22e60504f1e6732583e7e8aabb3f5e26f4b67d"),
    "RKLB": ("research/rklb/2026-12-26/validacion.json",
             "88af34bb8e8c5418752fb6ca1e146ab7402046b29dbf73f48ee2eb7918f56224"),
    "AMZN": ("research/amzn/2026-12-21-r8/revision.json",
             "815f9c0e2619135b16060ee21f027b08b03e1f2b6253b32b6c9ee32075ba69ce"),
}


def check(ok, label):
    if not ok:
        raise ValueError(f"{VERSION} · {label}")


def words(obj, keys, label):
    for k in (keys.split() if isinstance(keys, str) else keys):
        v = obj.get(k)
        check(isinstance(v, str) and v.strip().casefold() not in
              ("", "-", "—", "n/d", "nd", "n/a", "tbd", "pendiente", "sin datos"),
              f"{label} · {k}")


def stamp(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def evidence(refs, sources, label):
    check(isinstance(refs, list) and refs and len(set(refs)) == len(refs)
          and set(refs) <= sources.keys(), label + " · referencias")


def inputs(plan, ticker, cutoff, horizon):
    """G02 has no target price, valuation or required market-share floor."""
    check(plan.get("version") == VERSION and plan.get("ticker") == ticker,
          "falta plan sectorial o identidad incorrecta")
    check(plan.get("horizon") == horizon and type(horizon) is int, "horizonte")
    day = date.fromisoformat(cutoff)
    check(type(plan.get("baseYear")) is int and plan["baseYear"] < horizon, "origen del mercado")
    check(plan["asOf"] == cutoff, "fecha de investigación")
    sources = plan["sources"]
    check(isinstance(sources, dict) and sources, "fuentes")
    for key, src in sources.items():
        words(src, "locator finding", key)
        check(key.strip() and date.fromisoformat(src["available"]) <= day, key + " · fecha de fuente")
    divisions = plan["businesses"]
    check(isinstance(divisions, dict) and divisions, "negocios")
    for k, b in divisions.items():
        check(k.strip() and b["mode"] in ("value", "volume", "bounds"), k + " · método")
        words(b, "driver market phase change competition exclusions capture capacity "
              "basis counter trigger review exit", k)
        evidence(b["refs"], sources, k)
        if len(b["refs"]) < 2:
            words(b, "singleSourceLimit", k)
        bounds = b["mode"] == "bounds"
        years = range(plan["baseYear"], horizon + 1)
        check([r["year"] for r in b["outlook"]] == list(years), k + " · previsión sectorial incompleta")
        for r in b["outlook"]:
            lo, hi = (r["low"], r["high"]) if bounds else (r["accessible"], r["total"])
            if bounds and number(lo) and number(hi) and lo == hi == 0 and r["year"] < horizon:
                words(r, "zeroReason", k + " · año sin oferta comercial")
                continue
            check(number(lo) and number(hi) and (0 <= lo < hi if bounds else 0 < lo <= hi),
                  k + " · límites o mercado de G02")
        h = b["history"]
        check(isinstance(h, list) and h, k + " · historia o limitación")
        for r in h:
            words(r, "period observation", k)
            evidence(r["refs"], sources, k)
        if b["mode"] == "bounds":
            words(b, "gap boundMethod", k)
        else:
            words(b, "marketUnit", k)
        if b["mode"] == "volume":
            words(b, "priceUnit", k)
        for field in ("down", "up"):
            words(b, field, k)
        check(b["down"].strip() != b["up"].strip(), k + " · tesis contrarias idénticas")
    check(len({b["driver"] for b in divisions.values()}) == len(divisions), "negocio duplicado")
    return schema_digest(plan)


def reconcile(k, b, rows, series, unit, first, last):
    """All monetary amounts use the consolidated net revenue unit."""
    check(series["unit"] == unit, k + " · unidad de ventas")
    values = {row["year"]: row["level"] for row in series["rows"]}
    years = list(range(first, last + 1))
    check([r["year"] for r in rows] == years and all(y in values for y in years),
          k + " · faltan períodos del presupuesto")
    mode = b["mode"]
    if mode == "value":
        check(b["marketUnit"] == unit, k + " · mercado y ventas incompatibles")
    for r, frozen in zip(rows, b["outlook"]):
        keys = ("low", "high") if mode == "bounds" else ("total", "accessible")
        check(all(same(r[k], frozen[k]) for k in keys), k + " · mercado distinto de G02")
        y = r["year"]
        sales = values[y]
        tag = f"{k} · {y}"
        check(number(sales) and sales >= 0 and same(r["sales"], sales), tag + " · ventas del modelo")
        if mode == "bounds":
            check(all(number(r[x]) for x in ("low", "high")) and 0 <= r["low"] <= sales <= r["high"]
                  and all(r.get(x) is None for x in ("share", "accessible", "flat", "captureDelta")),
                  tag + " · límites sin cuota inventada")
            words(r, "calculation", tag)
            continue
        total, market = r["total"], r["accessible"]
        check(number(total) and number(market) and 0 < market <= total, tag + " · mercado accesible")
        price, amount = 1, sales
        if mode == "volume":
            price, amount = r["price"], r["units"]
            check(number(price) and price > 0 and number(amount) and amount >= 0 and
                  same(amount * price, sales), tag + " · unidades por precio")
        check(amount <= market and same(r["share"], amount / market), tag + " · cuota imposible")
        flat = market * rows[0]["share"] * price
        check(same(r["flat"], flat) and same(r["captureDelta"], sales - flat),
              tag + " · ventas a cuota constante o diferencia")
    return values


def sensitivity(exit_data, target):
    """Isolate operations and repricing. A suspended case has no quoted price."""
    words(exit_data, "metric unit selection persistence doubleCount", "9.4")
    base = exit_data["base"]
    for field in ("base", "lower", "upper", "repriced"):
        case = exit_data[field]
        words(case, "reason", field)
        if "suspended" in case:
            words(case, "suspended", field)
            check(field in ("lower", "upper") and case.get("price") is None,
                  field + " · salida suspendida con precio")
            continue
        check(all(number(case[k]) for k in ("basis", "multiple", "bridge", "shares", "price"))
              and min(case["basis"], case["multiple"], case["shares"]) > 0
              and case["price"] >= 0 and same(case["price"] * case["shares"],
                                              case["basis"] * case["multiple"] + case["bridge"]),
              field + " · cálculo de salida")
        if field in ("lower", "upper"):
            check(same(case["multiple"], base["multiple"]), field + " · cambia el múltiplo")
            check(case["basis"] < base["basis"] if field == "lower" else case["basis"] > base["basis"],
                  field + " · sentido del contraste")
        if field == "repriced":
            check(not same(case["multiple"], base["multiple"]) and
                  all(same(case[k], base[k]) for k in ("basis", "shares", "bridge")),
                  "9.4 · variar solo el múltiplo")
    check(number(target) and abs(base["price"] - target) <= 0.0050001, "9.5 · precio de la ficha")


def calculate(data, ticker, record):
    g = data["growth"]
    validate_growth(g, ticker)
    sector = data.get("sector", {})
    last = g["horizon"]
    cutoff = g.get("researchDate", g["cutoff"])
    check(record["ticker"] == ticker and last == int(record["targetDate"][:4]) and g["cutoff"] == record["referenceDate"]
          and cutoff == (record.get("studyDate") or record["referenceDate"]), "fechas de la ficha")
    plan = sector.get("plan", {})
    proof = inputs(plan, ticker, cutoff, last)
    check(proof == sector.get("plan_sha256") and proof in g["decision"],
          "la decisión de crecimiento debe identificar el plan de G02")
    series = {s["driver"]: s for s in g["series"]}
    businesses = plan["businesses"]
    drivers = {b["driver"] for b in businesses.values()}
    total = sector["consolidated"]
    check(total in series and drivers <= series.keys() and
          (total not in drivers or len(drivers) == 1), "series de ventas y consolidación")
    rest = sector["otherDrivers"]
    check(set(rest) == series.keys() - drivers - {total}, "impulsores sin clasificar")
    words(rest, rest.keys(), "motivo de exclusión")
    check(set(sector["paths"]) == set(businesses), "cobertura por negocio")
    start = plan["baseYear"]
    check(start in (g["baseYear"]-1, g["baseYear"]), "base de mercado fuera de la serie")
    amounts = {r["year"]: r["level"] for r in series[total]["rows"]}
    unit = series[total]["unit"]
    paths = []
    for k, b in businesses.items():
        trace = sector["paths"][k]
        words(trace, "margin investment cash mix", k)
        if b["mode"] == "bounds":
            check(g["status"] == "conditional", k + " · límites requieren salida condicionada")
        paths.append(reconcile(k, b, trace["rows"], series[b["driver"]], unit, start, last))
    for y in range(start, last + 1):
        check(same(sum(path[y] for path in paths), amounts[y]), f"{y} · suma externa del grupo")
    exit_data = sector["exit"]
    if exit_data["metric"] == "EV/Sales":
        check(exit_data["unit"] == unit and same(exit_data["base"]["basis"], amounts[last]),
              "ventas del múltiplo y ventas del grupo")
    else:
        words(exit_data, "conversion", "conciliación de la base de salida")
    sensitivity(exit_data, record["baseTarget"])
    return sector


def displayed(row, value):
    """Allow localized decimals with up to 8 places. No ambiguous grouping."""
    raw = row.strip().replace(",", ".")
    return bool(re.fullmatch(r"\d+(?:\.\d{1,8})?", raw)) and same(float(raw), value)


def document(sector, article):
    tree = Tree(article).root
    plan = sector["plan"]
    available = {r["id"] for r in index_rows(tree)}
    check(plan["sources"].keys() <= available, "fuente ausente de 12.1")
    tables = {n.attrs.get("data-mc-key"): n for n in tree.all("table")}
    sections = {n.id: n for n in tree.all("section")}
    for k, b in plan["businesses"].items():
        def table_rows(table):
            return [[cell.text for cell in row.all("td")]
                    for row in tables["table:" + table].all("tr") if row.attrs.get("data-sector") == k]
        entries = table_rows("industry_history")
        for h in b["history"]:
            check(any(len(r) == 7 and r[0] == h["period"] and r[0] != str(plan["horizon"])
                      and r[2] == compact(h["observation"])
                      and set(h["refs"]) <= set(re.split(r"[\s,·]+", r[6]))
                      for r in entries), k + " · historia visible en 3.8")
        forecast = [r for r in entries if len(r) == 7 and r[0] == str(plan["horizon"])
                    and r[5].casefold() in ("proyección", "estimación", "intervalo")
                    and set(b["refs"]) <= set(re.split(r"[\s,·]+", r[6]))]
        check(len(forecast) == 1, k + " · previsión o límites al horizonte ausentes de 3.8")
        end = sector["paths"][k]["rows"][-1]
        value = forecast[0][2]
        if b["mode"] == "bounds":
            check(forecast[0][5].casefold() == "intervalo", k + " · límites sin identificar")
            low, sep, high = value.partition("–")
            check(sep and displayed(low, end["low"]) and displayed(high, end["high"]),
                  k + " · intervalo en 3.8")
        else:
            check(displayed(value, end["total"]), k + " · mercado de 3.8")
        size = [r for r in table_rows("market_sizing") if len(r) == 8 and r[1] == str(plan["horizon"])]
        shares = [r for r in table_rows("market_share") if len(r) == 7 and r[2] == str(plan["horizon"])]
        check(len(size) == len(shares) == 1, k + " · falta 3.7 o 3.15")
        if b["mode"] == "bounds":
            check(size[0][3] == shares[0][3] == "N/D", k + " · cuota sin denominador")
        else:
            check(displayed(size[0][2], end["total"]) and displayed(size[0][3], end["accessible"])
                  and size[0][5] == b["marketUnit"] and displayed(shares[0][3], end["share"])
                  and shares[0][5] == "fracción", k + " · mercado o cuota discrepante")
        tagged = [n for n in sections["sub-9-1"].all("td", "span")
                  if n.attrs.get("data-sector-sales") == k]
        check(len(tagged) == 1 and displayed(tagged[0].text, end["sales"]),
              k + " · ventas del horizonte en 9.1")
        for id_ in ("sub-9-1", "sub-9-4"):
            check(any(n.attrs.get("data-sector") == k and n.text
                      for n in sections[id_].all("tr", "p", "li")), k + " · enlace con " + id_)
    return schema_digest(sector)


def previous_review(root, ticker, sector, current):
    """Require the previous facts, or a specific explanation for their removal."""
    revision = sector["revision"]
    words(revision, "scope changes recheck", "revisión de 3.7, 3.8 y 3.15")
    prior = revision.get("previous")
    if not prior:
        check(ticker not in BASELINE and revision.get("first") is True,
              "falta la edición anterior")
        return
    old = (root / prior).resolve()
    check(old.is_relative_to((root / "research").resolve()) and old.parent != current.resolve(),
          "ruta de la edición anterior")
    receipt = read(old)
    check(receipt["editorial"]["ticker"] == ticker and
          stamp(old.read_bytes()) == revision["receipt"], "versión anterior")
    legacy = BASELINE.get(ticker) == (prior, revision["receipt"])
    if "calculos.json" not in receipt["files"]:
        check(legacy, "falta registro anterior")
        return
    ledger = old.parent / "calculos.json"
    check(stamp(ledger.read_bytes()) == receipt["files"]["calculos.json"], "registro anterior")
    previous = read(ledger).get("sector")
    if not previous:
        check(legacy, "falta análisis sectorial previo")
        return
    sources = sector["plan"]["sources"]
    for key, fact in previous["plan"]["sources"].items():
        if sources.get(key) != fact:
            words(revision.get("reconciled", {}).get(key, {}), "reason", "evidencia modificada " + key)


def inspect_market(root, ticker, folder, article, record):
    data = read(folder / "calculos.json")
    sector = calculate(data, ticker, record)
    previous_review(root, ticker, sector, folder)
    return document(sector, article)


def edition(root, ticker, receipt, folder, article, record):
    seal = read(receipt)
    digest = stamp(receipt.read_bytes())
    proof = BASELINE.get(ticker)
    original = proof and receipt.resolve() == (root / proof[0]).resolve() and digest == proof[1]
    check(stamp(article.encode()) == seal["web"], "HTML distinto del revisado")
    ledger = folder / "calculos.json"
    if ledger.exists() or not original or "calculos.json" in seal["files"]:
        check(ledger.is_file() and stamp(ledger.read_bytes()) == seal["files"].get("calculos.json"),
              "cálculos distintos de los revisados")
    if original:
        return "histórica · pendiente de revisión sectorial"
    identity = inspect_market(root, ticker, folder, article, record)
    review = seal.get("sector_review", {})
    gates = {r["gate"]: r["sha256"] for r in seal["reviews"]}
    check(identity == seal["editorial"].get("sector") == review.get("sector")
          and review.get("status") == "PASS" and
          all(review.get(k) == gates[k] for k in ("G02", "G03", "G04", "G05")),
          "dictamen sectorial independiente incompleto o desactualizado")
    words(review, "challenge evidence limits", "refutación sectorial")
    return "conciliada · " + identity


def registry(root):
    results = {}
    for ticker, locator in read(root / "docs/G05_EDITIONS.json").items():
        receipt = root / locator["path"]
        check(receipt.resolve().is_relative_to((root / "research").resolve())
              and stamp(receipt.read_bytes()) == locator["sha256"], "recibo de " + ticker)
        folder = receipt.parent
        results[ticker] = edition(root, ticker, receipt, folder,
                                  (folder / "index.html").read_text(encoding="utf-8"),
                                  read(folder / "entrega.json")["record"])
    return results


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    action = cli.add_mutually_exclusive_group(required=True)
    action.add_argument("--plan", type=Path, help="G02 · plan previo sin precios")
    action.add_argument("--candidate", type=Path, help="G03–G04 · directorio de entrega")
    action.add_argument("--registry", action="store_true", help="G05 · ediciones institucionales")
    args = cli.parse_args()
    if args.plan:
        p = read(args.plan)
        print(inputs(p, p["ticker"], p["asOf"], p["horizon"]))
    elif args.candidate:
        folder = args.candidate
        row = read(folder / "entrega.json")["record"]
        print(inspect_market(ROOT, row["ticker"], folder, (folder / "index.html").read_text(), row))
    else:
        print(json.dumps(registry(ROOT), ensure_ascii=False, indent=2))
