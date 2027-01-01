"""Reconcile each material market with the annual plan and the exit sensitivity.

Run the input check before pricing, the calculation check after modelling, and
the document check during G05 inspection and again on the final Pages files.
"""
import argparse
import thesis_method
import thesis_finite
from datetime import date
import hashlib
import json
import re
from pathlib import Path
from statistics import median

from thesis_archive import index_rows
from thesis_continuation import check_maturity, CAPITAL_VERSION, validate_plan, evaluate_continuation, same_tree, VERSION as CONTINUITY
from thesis_contract import Tree, compact, schema_digest
from thesis_growth import number, same, validate as validate_growth

VERSION = "G02.02/2026-12-26.2"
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


# Only byte-identical editions installed before the continuity gate.
PRIOR_CONTINUITY = {
    "MSFT": [
        "research/msft/2026-12-15/revision.json",
        "57a851a35ab408dd8433f564704ec54d2482f4d106f4d3f602e66f7c84f3207b"
    ],
    "META": [
        "research/meta/2026-12-20/revision.json",
        "c45e9de1335f03c57a60002f556b179876e17c001818098c0335d3f703adfdd7"
    ],
    "PLTR": [
        "research/pltr/2026-12-29-continuidad/validacion.json",
        "375689bf9664f72de2787824e30d78ba930a5505cb06eca09bb76d647d0dbcf2"
    ],
    "RKLB": [
        "research/rklb/2026-12-27/validacion.json",
        "067dca4bcab5585801fc2d9f2f1e25dbc24ce91c6d3aa50249cb8f1529dd0732"
    ],
    "AMZN": [
        "research/amzn/2026-12-21-r8/revision.json",
        "815f9c0e2619135b16060ee21f027b08b03e1f2b6253b32b6c9ee32075ba69ce"
    ],
    "DUOL": [
        "research/duol/2026-12-28/validacion.json",
        "61cdc4f431fd29f7470e83561336b9678099ce313d2dde719acd04850fb191c5"
    ],
    "NFLX": [
        "research/nflx/2026-12-28/validacion.json",
        "9220b8e85f904c94228cb54641c37fc97ca3c38cc91c587326e46ca2b67c0b82"
    ],
    "NVDA": [
        "research/nvda/2026-12-28/validacion.json",
        "576a53d9451025c98fe0a97b28edeeee2c8fcc3a49b7835a4679f87bb2cec73e"
    ],
    "NET": [
        "research/net/2026-12-28/validacion.json",
        "b0267362287a4795081d57d01b9668beed1ebea39234ffc607d3f47f57a3967f"
    ],
    "CAT": [
        "research/cat/2026-12-28/validacion.json",
        "cfa271d4a4c2919a1bb17205113919940ca5aa84b743f5f73df036648400a9ae"
    ],
    "ACS.MC": [
        "research/acs/2026-12-28/validacion.json",
        "44a6f1301816116084bc532d09889a6235157794ae899072f8b3216f2c8233a1"
    ],
    "NOVT": [
        "research/novt/2026-12-29/validacion.json",
        "e4890e7ac9bb6b8fbfbcbeb39a6443b8d70b8c2fafa63a0c17a9ce4ecd221e5e"
    ],
    "SYM": [
        "research/sym/2026-12-29/validacion.json",
        "9e05d585123d1805287f7d952c102e4bb9ac87732dca7d97b19dd60944d3c934"
    ],
    "6324": [
        "research/6324/2026-12-29/validacion.json",
        "5461fabc46332349e02147cb8e05cdfc78a367a4c5627e762674e98644e07dce"
    ],
    "ASTS": [
        "research/asts/2026-12-29/validacion.json",
        "fe46fa081760b4909f86e31dac200fe265236dc0f01bd88d198ff5eac274b9ef"
    ],
    "6268": [
        "research/6268/2026-12-29/validacion.json",
        "9cec20c5eeb70925a7d0f032bbc70ea90c051cf6cb937293c35cb00bdbdc6bb3"
    ]
}


PRIOR_METHOD = {'PLTR': ('research/pltr/2026-12-30-capital/validacion.json', '6420c313a85342cdf7d4eb16d90617f67cfd23eb3d46b94af02caf30471bceb1')}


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


def validate_capital_evidence(plan):
    m = check_maturity(plan)
    track = m['management']
    for row in track['annual']:
        check(row['fecha'] < row['resultado'] <= plan['asOf'] and
              row['real'] > 0 and row['ref'] > 0 and
              same_tree(row['error'],row['real']-row['ref']) and
              same_tree(row['porcentaje'],100*row['error']/row['ref']),
              'historial de previsiones sin conciliar')
    check(len(set((x['fy'],x['fecha']) for x in track['annual']))==len(track['annual'])
          and all(number(v) and v>0 for v in track['open']['steps']), 'historial duplicado o abierto')
    for row in m['analogues']['rows']:
        check(number(row['capexSales']) and row['capexSales']>=0, 'inversión del comparable')
    check(all(plan['sources'][row['ref']]['available']<=plan['asOf']
              for row in [*m['external'].values(),m['estimates'],track]), 'evidencia posterior al corte')
    return m


def visible_capital(sector, tables, sections):
    series=sector['continuity']['capital']
    plan=sector['plan']
    m=validate_capital_evidence(plan)
    h=plan['horizon']
    def extract(key):
        return [[cell.text.strip() for cell in row.all('td')] for row in tables['table:'+key].all('tr')
                if list(row.all('td'))]
    def shown(value):
        return f'{value:.2f}'.replace('.',',')
    def require_cell(section,key,value):
        hits=[q for q in sections[section].all('span','td') if q.attrs.get('data-capital')==key]
        check(len(hits)==1 and hits[0].text==(str(value) if key=='coverage' else shown(value)),'dato visible de capital · '+key)
        node=hits[0]
        while node and node!=sections[section]:
            check(not set(node.attrs).intersection(('hidden','style','aria-hidden')), 'dato oculto')
            node=node.parent
    inputs=extract('valuation_inputs')
    paths=extract('terminal_path')
    for line in series['timeline'][1:]:
        y=str(line['year'])
        checks=[r for r in inputs if r[:2]==['Central',y] and r[2]=='Ventas y sector']
        check(len(checks)==1 and checks[0][3]==shown(100*line['rate'])+' / '+shown(100*line['market'])
              and checks[0][6]==shown(line['investment'])+' M', '9.1.9 · hipótesis de '+y)
        if line['year']<series['timeline'][-1]['year']:
            rows=[r for r in paths if r[:2]==['Central',y]]
            check(len(rows)==1 and rows[0][2]==shown(100*line['rate'])+' %'
                  and all(col.replace('.','')==shown(line[field]) for col,field in
                  zip(rows[0][3:7],['sales','nopat','investment','flow'])), 'trayectoria de caja · '+y)
    for row in inputs:
        if row[0]=='Central' and row[1] not in (str(h),str(plan['baseYear']+1)+'–'+str(h%100)):
            check(row[1] in {str(x['year']) for x in series['timeline'][1:]}
                  and row[2]=='Ventas y sector', '9.1.9 · etiqueta central ambigua')
    stable=str(series['timeline'][-1]['year'])+'+'
    registry=extract('input_registry')
    check(any(r[1]=='Crecimiento estable' and r[4:6]==[stable,'Central']
              and same_tree(float(r[2].replace(',','.')),m['steady']) for r in registry),
          'primera perpetuidad del central en el registro')
    def central(table):
        rows=[r for r in extract(table) if r[0]=='Central']
        check(len(rows)==1,'identificar escenario central · '+table)
        return rows[0]
    def scalar(raw):
        return float(raw.replace('.','').replace(',','.').replace('×','').replace('%','').strip())
    def amount(raw,value):
        return abs(scalar(raw)-value)<=.0050001
    base=sector['exit']['base']
    chosen=sector.get('methodResult')
    if chosen:
        base=dict(base,**chosen['methods'][plan['methodReview']['selected']])
    bridge=central('multiple_valuation')
    check(all(amount(bridge[i],expected) for i,expected in
              [(1,base['basis']),(2,base['multiple']),(3,base['basis']*base['multiple']),
               (7,base['shares']),(8,base['price'])]), 'base, múltiplo y precio visibles')
    comparison=central('scenario_comparison')
    last=series['timeline'][0]
    check(amount(comparison[3],100*last['investment']/last['nopat'])
          and amount(comparison[5],base['multiple']), 'comparación de escenarios e inversión neta')
    check(amount(central('cash_choice')[-1],series['dcf']['price']), 'DCF del escenario central')
    for key in ('abrupt','faster','slower','lower','upper'):
        require_cell('sub-9-4',key,sector['continuity']['tests'][key]['settled']['price'])
    for name,row in m['external'].items():
        require_cell('sub-3-8',name,100*row['rate'])
    for idx,row in enumerate(m['management']['quarters']):
        require_cell('sub-6-6','guide'+str(idx),100*row['error'])
    for key in ('consensus','independent'):
        require_cell('sub-9-1',key,m['estimates'][key]['sales'])
    require_cell('sub-9-4','median',m['analogues']['summary'][2])
    require_cell('sub-9-5','price',base['price'])
    require_cell('sub-9-6','dcf',series['dcf']['price'])
    require_cell('sub-9-10','weight',100*series['weight'])
    require_cell('sub-12-4','coverage',max(x['end'] for x in m['external'].values()))
    require_cell('sub-13-2','return',100*(base['cagr'] if chosen else sector['continuity']['tests']['central']['settled']['cagr']))


def inputs(plan, ticker, cutoff, horizon):
    if "finiteProtocol" in plan:
        _sector_inputs(plan, ticker, cutoff, horizon)
        thesis_method.validate(plan)
        return thesis_finite.validate(plan)
    digest = _capital_inputs(plan, ticker, cutoff, horizon)
    thesis_method.validate(plan)
    return digest


def _capital_inputs(plan, ticker, cutoff, horizon):
    digest = _sector_inputs(plan, ticker, cutoff, horizon)
    validate_plan(plan)
    validate_capital_evidence(plan)
    return digest


def _sector_inputs(plan, ticker, cutoff, horizon):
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
    benchmarks(plan)
    return schema_digest(plan)


SCENARIOS = ("low", "central", "high")


def benchmarks(plan):
    """G02. Freeze a sector-only estimate. No issuer premium or share price."""
    v = plan.get("valuation")
    check(isinstance(v, dict), "falta estimación sectorial de salida")
    words(v, "metric period definition", "base sectorial")
    check(not {"price", "target", "premium", "baseTarget"}.intersection(v) and
          plan["horizon"] > date.fromisoformat(plan["asOf"]).year, "horizonte o precio previo")
    words(plan, "ticker", "emisor")
    check(v["period"] in ("FY", "LTM", "NTM", "spot") and
          v["horizon"] == plan["horizon"], "periodo de valoración")
    groups = v["groups"]
    check(isinstance(groups, dict) and set(groups) ==
          {b.get("benchmark") for b in plan["businesses"].values()}, "cobertura del múltiplo sectorial")
    for name, group in groups.items():
        check(isinstance(name, str) and name.strip(), "sector sin identificar")
        words(group, "universe exclusions adoption technology analogues selection "
              "bias limits counter trigger review", name)
        check(group["type"] in ("direct", "proxy"), name + " · tipo de contraste")
        if group["type"] == "proxy":
            words(group, "gap transfer", name)
        dates = {}
        for kind in ("history", "current"):
            rows = group[kind]
            check(isinstance(rows, list) and rows, name + " · observaciones " + kind)
            issuers = {}
            dates[kind] = []
            for row in rows:
                words(row, "issuer source", name)
                company = row["issuer"].strip().casefold()
                src = plan["sources"].get(row["source"])
                day = date.fromisoformat(row["date"])
                check(src and day <= date.fromisoformat(src["available"]) and
                      company != plan["ticker"].strip().casefold(), name + " · fecha, fuente o emisor")
                check(row["metric"] == v["metric"] and row["period"] == v["period"] and
                      number(row["multiple"]) and row["multiple"] > 0, name + " · base no comparable")
                series = issuers.setdefault(company, {})
                check(day not in series and (kind == "history" or not series), name + " · dato repetido")
                series[day] = row["multiple"]
                dates[kind].append(day)
            if len(issuers) < 2:
                check(group["type"] == "proxy", name + " · muestra singular sin acotar")
            value = median(median(r.values()) for r in issuers.values())
            check(same(group[kind + "Median"], value), name + " · mediana " + kind)
        check(max(dates["history"]) < min(dates["current"]), name + " · historia y corte mezclados")
        cases = group["cases"]
        check(set(cases) == set(SCENARIOS), name + " · escenarios sectoriales")
        for label, row in cases.items():
            check(not {"price", "target", "premium", "baseTarget"}.intersection(row),
                  name + " · la prima propia se evalúa en G03")
            words(row, "reason mechanism", name + " · " + label)
            evidence(row["refs"], plan["sources"], name + " · hipótesis")
            check(all(number(row[k]) for k in ("growth", "margin", "investment", "cost", "years",
                                              "adjustment", "multiple"))
                  and row["growth"] > -1 and row["cost"] > 0 and row["years"] >= 0
                  and row["multiple"] > 0, name + " · supuestos de salida")
            check(row["anchor"] in ("history", "current") and
                  same(row["multiple"], group[row["anchor"]+"Median"] * (1+row["adjustment"])),
                  name + " · ajuste del múltiplo sectorial")
        lo, mid, hi = (cases[k]["multiple"] for k in SCENARIOS)
        check(lo <= mid <= hi and lo < hi and len({cases[k]["reason"].strip() for k in cases}) == 3,
              name + " · intervalo o argumentos sin contraste")
    return groups


def relative_value(sector, growth):
    """G03–04. Keep the operating plan and financing fixed during repricing."""
    plan, exit_data = sector["plan"], sector["exit"]
    v = plan["valuation"]
    base = exit_data["base"]
    rel = sector.get("relative")
    check(isinstance(rel, dict) and rel["metric"] == v["metric"] == exit_data["metric"]
          and rel["period"] == v["period"] and rel["horizon"] == v["horizon"],
          "métrica u horizonte de la prima")
    check(set(rel["businesses"]) == set(plan["businesses"]) and
          set(rel["cases"]) == set(SCENARIOS), "cobertura de la prima")
    words(rel, "contrary refutation decision doubleCount review", "refutación sectorial")
    amounts = {key:0.0 for key in SCENARIOS}
    neutral = {key:0.0 for key in SCENARIOS}
    current = denominator = 0.0
    for k, item in rel["businesses"].items():
        group = v["groups"][plan["businesses"][k]["benchmark"]]
        check(group["type"] == "direct" or growth["status"] == "conditional",
              k + " · aproximación sectorial exige reserva")
        weight = item["basis"]
        check(number(weight) and weight >= 0 and set(item["cases"]) == set(SCENARIOS),
              k + " · base o escenarios relativos")
        if v["metric"] == "EV/Sales":
            check(same(weight, sector["paths"][k]["rows"][-1]["sales"]), k + " · ventas de la prima")
        else:
            words(item, "conversion", k)
        denominator += weight
        for label, row in item["cases"].items():
            words(row, "reason advantage risk falsifier", k + " · " + label)
            evidence(row["refs"], plan["sources"], k + " · prima")
            m = group["cases"][label]["multiple"]
            p = row["premium"]
            check(number(p) and p >= -1 and same(row["multiple"], m*(1+p)),
                  k + " · prima o descuento sin conciliar")
            amounts[label] += weight*row["multiple"]
            neutral[label] += weight*m
            if label == "central":
                current += weight*group["currentMedian"]*(1+p)
    check(same(denominator, base["basis"]), "suma de las bases de la prima")

    def price(value):
        return (value + base["bridge"])/base["shares"]

    for label, case in rel["cases"].items():
        check(neutral[label] > 0 and same(case["sector"], neutral[label]/denominator)
              and same(case["premium"], amounts[label]/neutral[label]-1)
              and same(case["multiple"], amounts[label]/denominator)
              and same(case["price"], price(amounts[label])), "conciliación de la prima " + label)
    check(same(base["multiple"], rel["cases"]["central"]["multiple"]) and
          same(base["price"], rel["cases"]["central"]["price"]), "múltiplo seleccionado en 9.4.6")
    check(same(rel["noPremium"], price(neutral["central"])) and
          same(rel["unchangedSector"], price(current)), "pruebas a negocio constante")


def visible_benchmarks(sector, sections):
    """Validate visible numbers, not data attributes containing alternative values."""
    outer, valuation = sections["sub-3-8"], sections["sub-9-4"]
    titles = list(valuation.all("h4"))
    start = [h for h in titles if h.attrs.get("data-mc-part") == "9.4.6"]
    check(len(start) == 1, "destino de 9.4.6")
    end = next((h.start for h in titles if h.start > start[0].start), valuation.end)

    def shown(scope, key, field, value):
        results = [n for n in scope.all("span", "td") if n.attrs.get("data-benchmark") == key
                   and n.attrs.get("data-field") == field]
        label = "múltiplo visible " + key + " · " + field
        check(len(results) == 1, label)
        cell = results[0]
        if scope is valuation:
            check(start[0].end <= cell.start < end, label)
        node = cell
        while node:
            check("hidden" not in node.attrs and node.attrs.get("aria-hidden") != "true" and
                  not re.search(r"display\s*:\s*none|visibility\s*:\s*hidden", node.attrs.get("style", ""), re.I),
                  label)
            node = node.parent
        if isinstance(value, str):
            check(cell.text == value, label)
        else:
            raw = cell.text.replace(",", ".").replace("−", "-")
            check(re.fullmatch(r"-?\d+(?:\.\d{1,8})?", raw) and abs(float(raw)-value) <= 0.00500001,
                  label)

    if "continuity" in sector:
        tests = sector["continuity"]["tests"]
        for key in (("marketDown", "marketUp", "issuerDown", "issuerUp", "bothDown", "bothUp", "neutral")
                    if "finiteProtocol" in sector["plan"] else
                    ("marketDown", "marketUp", "issuerDown", "issuerUp", "short", "long", "fade", "delta")):
            shown(valuation, "continuity", key, tests[key]["price"])
        for key in ("duration", "short", "long"):
            shown(outer, "duration", key, sector["plan"]["continuation"][key])
    v = sector["plan"]["valuation"]
    for key, group in v["groups"].items():
        for field in ("horizon", "metric", "period"):
            shown(outer, key, field, str(v[field]))
        for field in ("currentMedian", "historyMedian"):
            shown(outer, key, field, group[field])
        for case in SCENARIOS:
            shown(outer, key, case, group["cases"][case]["multiple"])
    for case, row in sector["relative"]["cases"].items():
        for field in ("sector", "premium", "multiple", "price"):
            shown(valuation, case, field, row[field]*(100 if field == "premium" else 1))
    for field in ("noPremium", "unchangedSector"):
        shown(valuation, "control", field, sector["relative"][field])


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
    plan = data["sector"]["plan"]
    if "finiteProtocol" in plan:
        from thesis_runoff import reconcile as reconcile_runoff
        inputs(plan, ticker, record["referenceDate"], int(record["targetDate"][:4]))
        return reconcile_runoff(data, ticker, record)
    sector = _capital_calculation(data, ticker, record)
    thesis_method.validate_results(sector, record)
    return sector


def _capital_calculation(data, ticker, record):
    sector = _sector_calculation(data, ticker, record)
    validate_plan(sector["plan"])
    validate_capital_evidence(sector["plan"])
    terms=sector.get("capitalTerms",{})
    check(terms.get("start")==record["referenceDate"] and terms.get("end")==record["targetDate"]
          and same_tree(terms.get("price"),record.get("referencePrice")), "fechas y base de retorno")
    check(same_tree(evaluate_continuation(sector),sector.get("continuity")),
          "recalcular persistencia, prima y transmisión de ambos signos")
    return sector


def _sector_calculation(data, ticker, record):
    g = data["growth"]
    validate_growth(g, ticker)
    sector = data.get("sector", {})
    last = g["horizon"]
    cutoff = g.get("researchDate", g["cutoff"])
    check(record["ticker"] == ticker and last == int(record["targetDate"][:4]) and g["cutoff"] == record["referenceDate"]
          and cutoff == (record.get("studyDate") or record["referenceDate"]), "fechas de la ficha")
    plan = sector.get("plan", {})
    proof = _sector_inputs(plan, ticker, cutoff, last)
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
    sensitivity(exit_data, exit_data["base"]["price"] if "methodReview" in plan else record["baseTarget"])
    relative_value(sector, g)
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
    visible_benchmarks(sector, sections)
    if "finiteProtocol" in plan:
        from thesis_runoff import visible as visible_runoff
        visible_runoff(sector,tables,sections)
    elif "maturity" in plan:
        visible_capital(sector,tables,sections)
    if "methodReview" in plan:
        thesis_method.visible(sector, sections)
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
    before = PRIOR_CONTINUITY.get(ticker)
    unchanged = before and (root/before[0]).resolve() == receipt.resolve() and digest == before[1]
    old_rule = PRIOR_METHOD.get(ticker)
    legacy_method = old_rule and receipt.resolve()==(root/old_rule[0]).resolve() and digest==old_rule[1]
    if legacy_method:
        sector = _capital_calculation(read(ledger),ticker,record)
        previous_review(root,ticker,sector,folder)
        identity = document(sector, article)
    elif unchanged:
        sector = _sector_calculation(read(ledger),ticker,record)
        previous_review(root,ticker,sector,folder)
        identity = document(sector, article)
    else:
        identity = inspect_market(root, ticker, folder, article, record)
    review = seal.get("sector_review", {})
    gates = {r["gate"]: r["sha256"] for r in seal["reviews"]}
    check(identity == seal["editorial"].get("sector") == review.get("sector")
          and review.get("status") == "PASS" and
          all(review.get(k) == gates[k] for k in ("G02", "G03", "G04", "G05")),
          "dictamen sectorial independiente incompleto o desactualizado")
    words(review, "challenge evidence limits", "refutación sectorial")
    if not unchanged:
        proof = review.get("continuity", {})
        trace = read(ledger)["sector"]
        check(proof.get("version") == CONTINUITY and proof.get("status") == "PASS" and
              proof.get("decision") == trace["plan_sha256"] and
              proof.get("tests") == schema_digest(trace["continuity"]) and
              all(proof.get(k) == gates[k] for k in ("G02", "G03", "G04", "G05")),
              "dictamen de continuidad incompleto")
        words(proof, "counter symmetry transmission sheet limits", "continuidad")
        maturity = review.get("maturity", {})
        check(maturity.get("version") == CAPITAL_VERSION and maturity.get("status") == "PASS"
              and maturity.get("decision") == trace["plan_sha256"]
              and maturity.get("tests") == schema_digest(trace["continuity"]["capital"])
              and all(maturity.get(k) == gates[k] for k in ("G02", "G03", "G04", "G05")),
              "dictamen de capital sin controles vigentes")
        words(maturity, "capital maturity external history sheet publication limits", "madurez")
        if not legacy_method:
            method = seal.get("method_review",{})
            check(method.get("version")==thesis_method.VERSION and method.get("status")=="PASS"
                  and method.get("plan")==trace["plan_sha256"]
                  and method.get("result")==schema_digest(trace["methodResult"])
                  and len({gates[k] for k in ("G02","G03","G04","G05")})==4
                  and all(method.get(k)==gates[k] for k in ("G02","G03","G04","G05")),
                  "revisión independiente del método ausente o desactualizada")
            words(method, "sources economics challenge sheet pdf delivery", "revisión de método")
    return "conciliada · " + identity + (" · histórica sin nueva aprobación de continuidad" if unchanged else "")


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
    action.add_argument("--benchmarks", type=Path, help="G02 · auditar estudio sectorial aislado, sin aprobar una tesis")
    action.add_argument("--plan", type=Path, help="G02 · plan previo sin precios")
    action.add_argument("--candidate", type=Path, help="G03–G04 · directorio de entrega")
    action.add_argument("--registry", action="store_true", help="G05 · ediciones institucionales")
    args = cli.parse_args()
    if args.benchmarks:
        study = read(args.benchmarks)
        for key, src in study["sources"].items():
            words(src, "locator finding", key)
            check(date.fromisoformat(src["available"]) <= date.fromisoformat(study["asOf"]), "fecha de fuente")
        check(type(study["horizon"]) is int and study["horizon"] > date.fromisoformat(study["asOf"]).year
              and study["version"] == VERSION and study["businesses"], "estudio y horizonte")
        benchmarks(study)
        print("Contraste sectorial aislado, sin dictamen de tesis", schema_digest(study))
    elif args.plan:
        p = read(args.plan)
        print(inputs(p, p["ticker"], p["asOf"], p["horizon"]))
    elif args.candidate:
        folder = args.candidate
        row = read(folder / "entrega.json")["record"]
        print(inspect_market(ROOT, row["ticker"], folder, (folder / "index.html").read_text(), row))
    else:
        print(json.dumps(registry(ROOT), ensure_ascii=False, indent=2))
