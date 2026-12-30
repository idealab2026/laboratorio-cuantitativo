"""Install only the reviewed Zegona edition and reconcile the public price table."""
from datetime import date
import csv
from thesis_continuation import paired
from thesis_method import validate_results
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys

from g05_editorial import ROOT, check_evidence, fingerprint, read, sha
from thesis_contract import require
import thesis_archive
import thesis_growth
import thesis_sector

EDITION = ROOT / "research/zeg/2026-12-30"
VERSION = "ZEG.L · 2026-12-30 · 9.4.7"


def verify_model(motor, row):
    """Rebuild the five paths independently of the web and of the linked sheet."""
    def years(end, start=row["referenceDate"]):
        return (date.fromisoformat(end) - date.fromisoformat(start)).days / 365.25

    def close(a, b):
        return math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-8)

    def verify(data, label, **values):
        for name, value in values.items():
            require(close(data[name], value), f"ZEG.L · {label} · {name}")

    record = motor["record"]
    gbp, fx = 21.80, .83415
    spot, end = gbp / fx, "2032-03-31"
    horizon = years(end)
    require(row["currency"] == "EUR" and row["referenceDate"] == row["studyDate"] == "2026-12-29"
            and row["targetDate"] == end and row["lastReview"] == "2026-12-30", "ZEG.L · fechas")
    verify(row, "cierre", referencePrice=spot, recordedPrice=spot, currentClose=spot)
    verify(record, "referencia", referenceGBX=2180, gbpPerEur=fx, referencePrice=spot)
    params = motor["parameters"]
    verify(params, "conversión", fx=fx, priceGB=gbp, entry=spot, years=horizon, vwap=18.692253871554735)
    with (EDITION/"ZEG.L.csv").open(newline="", encoding="utf-8") as file:
        csv_record, = csv.DictReader(file)
    require(csv_record == {k: "" if v is None else str(v) for k, v in record.items()}, "ZEG.L · CSV de origen")
    plan = motor["sector"]["plan"]
    group = plan["valuation"]["groups"]["telecos"]
    cases = motor["cases"]
    require([c["name"] for c in cases] == ["Bajista", "Central", "Alcista", "Plan implícito", "Extraordinario"]
            and len(motor["ops"]) == 5, "ZEG.L · trayectorias")
    for index, case in enumerate(cases):
        label, a, b, rates, margins, investment, cost, tax = motor["ops"][index]
        require(label == case["name"] and [r["year"] for r in case["rows"]] == list(range(2027, 2033)),
                "ZEG.L · calendario " + label)
        # FY27 starts with a reported half-year. Only the remaining six months affect opening cash.
        service = (3123.688 - 1565.038) * (1 + a)
        half = service + (503.856 - 224.928 - 38.022 - 12.937) * (1 + b)
        base = 1841.006 + half
        previous = 3627.544
        vwap = params["vwap"]
        repurchased = (225.104802 - 222.284365) * vwap / fx
        buy = 400 - 140.213 - 68.582
        shares = 222.284365 - (buy - repurchased) / spot
        cash, debt, minimum = 470.387, 3733, 470.387
        flows, payouts = [], 0
        for j, r in enumerate(case["rows"]):
            sales = previous * (1 + rates[j-1]) if j else base
            period = sales if j else half
            ebitda = period * margins[j]
            leverage_basis = ebitda if j else ebitda + 666
            net = ebitda - period * .025
            da = period * .15
            ebit = net - da
            wc, capex = (sales - previous) * .04, period * investment[j]
            maturity = [0, 0, 0, 0, 1350, 2383][j]
            fees = .015 * maturity
            interest = 170 if j else 85
            paid_tax = max(0, ebit - interest) * [0, .05, .10, .15, .20, tax][j]
            fcfe = net - capex - wc - interest - paid_tax - fees - 12.397 * (1 if j else .5)
            available = cash + fcfe - (0 if j else buy)
            payee = shares
            distribution = 0
            if j:
                surplus = cash - max(250, debt - 2.25 * prior_ebitda)
                desired = 200 if j == 1 else max(200 * 1.01**(j-1), surplus)
                distribution = max(0, min(desired, available - max(250, debt - 2.75 * leverage_basis),
                                          cash - 250 - fees))
                if distribution:
                    flows.append([f"{2026+j}-07-31", distribution / payee])
            if j == 1:
                returned = 1225.616806 + 120.758636 + (68.582 + buy + distribution) * fx
                test = shares * vwap + returned
                first = (.15 * max(0, test - 2514.763995)
                         if test >= 2514.763995 * 1.05**years("2028-03-31", "2024-10-15") else 0)
                shares += first / vwap
                hurdle = max(shares * vwap, 2514.763995 - returned)
                verify(case, label, first=first, base5=hurdle, ret4=returned)
            elif j > 1:
                payouts += distribution
            opening, cash = cash, available - distribution
            minimum = min(minimum, opening - distribution - fees, cash)
            verify(r, f"{label} FY{2027+j}", sales=sales, sr=(1582.905 + service) * sales / base,
                   raw=leverage_basis, net=net, da=da, ebit=ebit, margin=ebit/period, capex=capex, wc=wc,
                   fcff=ebit*(1-tax)+da-capex-wc, fcfe=fcfe, tax=paid_tax, interest=interest,
                   renewed=maturity, fees=fees, debt=debt, opening=opening, cash=cash, nd=debt-cash,
                   shares=shares, payee=payee, paid=distribution, dps=distribution/payee)
            prior_ebitda = leverage_basis
            growth = sales/previous - 1
            previous = sales
        require(minimum >= 250-1e-8 and len(flows) == len(case["divs"]), "ZEG.L · liquidez " + label)
        for actual, expected in zip(case["divs"], flows):
            require(actual[0] == expected[0] and close(actual[1], expected[1]), "ZEG.L · reparto " + label)
        terms = group["cases"][["low", "central", "high", "central", "high"][index]]
        model = paired(plan, group, terms["growth"], growth, terms["years"], cost, .01)
        ev = ebit * model["multiple"]
        spectrum = sum(12.397 / 1.05**i for i in range(1, 7))
        bridge = cash - debt - spectrum
        strike = (hurdle / fx - payouts) / shares

        def settle(value):
            proposed = min(value / shares, (value / shares + .15 * strike) / 1.15)
            return proposed if (proposed * shares + payouts) * fx >= hurdle * 1.05**4 else value / shares

        price = settle(ev + bridge)
        stream = model["issuerPath"] + [.01]
        require(len(stream) == len(case["stream"]), "ZEG.L · flujos de continuidad " + label)
        dcf = 0
        for i, g in enumerate(stream, 1):
            before, sales = sales, sales * (1 + g)
            free = sales * (ebit / previous * (1-tax) - investment[-1] + .15) - .04 * (sales-before)
            value = (free / (cost-.01) / (1+cost)**(i-1) if i == len(stream) else free / (1+cost)**i)
            verify(case["stream"][i-1], label, sales=sales, flow=free, pv=value)
            dcf += value
        cagr = (price / spot)**(1 / horizon) - 1
        entry = price / 1.15**horizon
        with_cash = sum(v / 1.15**years(d) for d, v in flows) + entry
        irr = case["irr"]
        require(close(sum(v / (1+irr)**years(d) for d, v in flows + [[end, price]]), spot), "ZEG.L · TIR")
        verify(case, label, px=price, gbp=price*fx, basic=shares, strike=strike, minimum=minimum,
               specPV=spectrum, bridge=bridge, mu=model["multiple"], sector=model["sector"],
               premium=model["premium"], ev=ev, equity=ev+bridge, shares=(ev+bridge)/price,
               cagr=cagr, entry=entry, entryCash=with_cash, dcfEV=dcf, dcf=settle(dcf+bridge))
        if index < 4:
            key = ["bear", "base", "bull", "plan"][index]
            values = {key+"Target":price, key+"Cagr":100*cagr}
            verify(record, label, **values, **{key+"IRR":100*irr})
            if index < 3:
                verify(row, label, **values)
        if index == 1:
            verify(row, label, priceFor15=entry)
            verify(record, label, priceFor15=entry, priceFor15Distributions=with_cash)
    require(row["extraordinaryStatus"] == "not_applicable" and not any(
            key in row or record[key] is not None for key in ("extraordinaryTarget", "extraordinaryCagr")),
            "ZEG.L · la prueba extrema no es un objetivo")



def verify_method(motor, row):
    """Trace the six tests to the dated budget and to both settlements."""
    sector = motor["sector"]
    plan = sector["plan"]
    rule = plan["methodReview"]
    d = sector["methodResult"]
    terms = sector["capitalTerms"]
    chosen = validate_results(sector, row)
    require(rule["selected"] == "market" and rule["coverage"] == "limited"
            and rule["status"] == "conditional" and "SUSPENDIDA" in row["valuationStatus"]
            and row["valuationStatus"] == motor["record"]["valuationStatus"],
            "ZEG.L · previsión y método")
    require([(r["metric"], r["value"], r["count"]) for r in rule["observations"]]
            == [("sales", 3750, 1), ("eps", 1.53, 1), ("target", 2254, 13), ("valuation", 2500, 1)],
            "ZEG.L · panel, pantalla y contraste individual")
    cost = .0952
    years = (date(2032, 3, 31) - date(2026, 12, 29)).days / 365.25
    case = motor["cases"][1]
    group = plan["valuation"]["groups"]["telecos"]
    market_growth = group["cases"]["central"]["growth"]
    rights = terms["rights"][0]
    basic = terms["basic"]

    def same(a, b, label):
        require(math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-8), "ZEG.L · método · " + label)

    def settle(equity, strike):
        return min(equity / basic, (equity / basic + .15 * strike) / 1.15)

    def variant(name, n, discount, shift=0.):
        s = case["rows"][0]["sales"]
        cash, ebitda, divs = 470.387, 0, 0
        ext = name == "external"
        test = d["scenarios"].get(name)
        for i in range(6):
            before = s if i else 3627.544
            if i:
                s = rule["observations"][0]["value"] if ext and i == 1 else before * (1.014 + shift)
            basis = s if i else s - 1841.006
            op = basis * .185
            capital = basis * (.01 if i else .03) + .04 * (s - before)
            interest = 170 if i else 85
            fee = [0, 0, 0, 0, 1350*.015, 2383*.015][i]
            available = (cash + op - capital - interest - max(0, op-interest)*.05*i - fee
                         - 12.397*(1 if i else .5) - (0 if i else 191.205))
            target = 200 if i == 1 else max(200 * 1.01**(i-1), cash-max(250, 3733-2.25*ebitda))
            ebitda = basis * .36 + (0 if i else 666)
            paid = (max(0, min(target, cash-250-fee, available-max(250, 3733-2.75*ebitda)))
                    if i else 0)
            cash = available - paid
            if i >= 2:
                divs += paid
            if test:
                line = test["rows"][i]
                for k, v in dict(year=2027+i, sales=s, growth=s/before-1, ebit=op, funds=op*.75-capital,
                                 cash=cash, debt=3733, payout=paid).items():
                    same(line[k], v, f"{name} · {k} FY{2027+i}")
        bridge = cash - 3733 - sum(12.397 / 1.05**j for j in range(1, 7))
        strike = (case["base5"] / .83415 - divs) / basic
        path = paired(plan, group, market_growth, .014+shift, n, cost, .01)
        enterprise = op * path["multiple"]
        if test:
            same(test["r"], discount, name)
            same(test["bridge"], bridge, name)
            same(test["settled"]["strike"], strike, name)
            same(test["settled"]["shares"], basic, name)
            require(len(test["rows"]) == 6+n+4, "ZEG.L · horizonte " + name)
        fcff = []
        for j, rate in enumerate(path["issuerPath"] + [.01], 1):
            previous, s = s, s*(1+rate)
            funds = s*(.185*.75-.01)-.04*(s-previous)
            fcff.append(funds)
            if test:
                line = test["rows"][5+j]
                for k, v in dict(year=2032+j, sales=s, growth=rate, ebit=s*.185, funds=funds).items():
                    same(line[k], v, f"{name} · {k} FY{2032+j}")
        pv = fcff[-1] / (discount-.01)
        for flow in reversed(fcff[:-1]):
            pv = (pv+flow)/(1+discount)
        for k, ev, method in [("flujos", pv, "dcf"), ("mercado", enterprise, "market")]:
            new = settle(ev+bridge, strike)
            if test:
                entry = test["methods"][k]
                price = settle(ev+bridge, rights["strike"])
                for key, value in dict(ev=ev, price=price, mult=ev/op, cagr=(price/terms["price"])**(1/years)-1).items():
                    same(entry[key], value, f"{name} · {method} · {key}")
                same(test["settled"][method], new, f"{name} · canje {method}")
            else:
                same(d["stress"][name]["price" if method == "market" else method], new, name)
    for name in ("ref", "external", "short", "long", "discountDown", "discountUp"):
        variant(name, {"short": 1, "long": 5}.get(name, 3),
                {"discountDown": .0852, "discountUp": .1052}.get(name, cost))
    variant("lower", 3, cost, -.01)
    variant("upper", 3, cost, .01)
    same(chosen["price"], case["px"], "salida elegida")
    same(d["methods"]["dcf"]["price"], case["dcf"], "contraste")





def install(dist):
    require(dist.is_dir() and dist != ROOT and (dist/"data").is_dir(), "ZEG.L · destino")
    doc = read(EDITION/"entrega.json")
    receipt = EDITION/"validacion.json"
    seal = read(receipt)
    report = dict(doc["report"], publication_gate="approved")
    row, links = doc["record"], doc["downloads"]
    require(report["ticker"] == row["ticker"] == "ZEG.L" and report["version"] == seal["version"] == VERSION
            and report["html_sha256"] == seal["web"]
            and sha(receipt) == read(ROOT/"docs/G05_EDITIONS.json")["ZEG.L"]["sha256"], "ZEG.L · edición")
    require(seal["files"] == {f:sha(EDITION/f) for f in ("index.html","calculos.json","entrega.json","serie.json","ZEG.L.csv")},
            "ZEG.L · expediente modificado")
    require(links["sheets"]["mime"] == "application/vnd.google-apps.spreadsheet"
            and links["sheets"]["gid"] == 226671723 and links["pdf"]["bytes"] == 6369937, "ZEG.L · destinos")
    web = (EDITION/"index.html").read_text()
    require(links["pdf"]["id"] == "1Q5T681WX1mpcMKaakn34Go54NduoKGti" and
            seal["private_delivery"] == "owner_only_drive" and
            "https://drive.google.com/file/d/" + links["pdf"]["id"] + "/view" in web,
            "ZEG.L · PDF institucional privado")
    require(links["sheets"]["id"] == "1m5cqLaUNZfgsk-tKO69Sm8HKi6Kckr_ZAUeOMLMpDZE"
            and "range=A4:V7" in web and "EUR / ACCIÓN" in web and "USD / ACCIÓN" not in web,
            "ZEG.L · moneda y valoración")
    check_evidence("ZEG.L", web, seal, row, links["pdf"], dist)
    thesis_archive.verify("ZEG.L", web, seal)
    motor = read(EDITION/"calculos.json")
    require(fingerprint(motor["growth"]) == seal["growth_sha256"], "ZEG.L · registro de crecimiento")
    verify_model(motor, row)
    verify_method(motor, row)
    folder = dist / "reports/ZEG.L"
    folder.mkdir(parents=True, exist_ok=False)
    for name in (*seal["files"], "validacion.json"):
        content = (EDITION/name).read_text()
        content = content.replace("https://docs.google.com/spreadsheets/d/"+links["sheets"]["id"]+"/edit","")
        content = content.replace("https://drive.google.com/file/d/"+links["pdf"]["id"]+"/view","")
        require(not re.search(r"(?:drive|docs)\.google\.com|file:/{2}|/Users/|/private/tmp/|\.xlsx|"
                              r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|access_token|data:application/", content, re.I),
                "ZEG.L · referencia privada en " + name)
        if name in ("index.html", "calculos.json", "validacion.json", "serie.json", "ZEG.L.csv"):
            shutil.copyfile(EDITION/name, folder/name)
            require(sha(folder/name) == sha(EDITION/name), "ZEG.L · copia " + name)
    thesis_growth.check_growth(receipt, "ZEG.L", dist, seal, row)
    thesis_sector.edition(ROOT, "ZEG.L", receipt, folder, web, row)
    require(not any(r["ticker"] == "ZEG.L" for r in read(dist/"data/provisional-thesis-reports.json")["reports"]),
            "ZEG.L · edición provisional duplicada")
    for name, key in (("public-theses","records"), ("thesis-reports","reports")):
        path = dist/"data"/(name+".json")
        payload = read(path)
        matches = [r for r in payload[key] if r["ticker"] == "ZEG.L"]
        others = [r for r in payload[key] if r["ticker"] != "ZEG.L"]
        if key == "records":
            require(len(matches) == 1 and fingerprint(matches[0]) == seal["previous_record"]
                    == "2cec8c5bc6a1c350c24adcb8a977f5e66ba1b5fe02c779169f68aa6888cd7903",
                    "ZEG.L · se ha modificado la ficha histórica del 11 de agosto de 2025")
            payload[key] = [row if r["ticker"] == "ZEG.L" else r for r in payload[key]]
        else:
            require(not matches, "ZEG.L · informe duplicado")
            payload[key].append(report)
        payload["published_as_of"] = max(payload["published_as_of"], report["document_date"])
        path.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",",":"))+"\n")
        require(others == [r for r in read(path)[key] if r["ticker"] != "ZEG.L"], "ZEG.L · otros emisores")
    module = dist/"src/thesis-report.mjs"
    src = module.read_text()
    legacy = [line for line in src.splitlines() if line.startswith(' "ZEG.L":')]
    require(len(legacy) == 1 and '1XN4T3PuXXM0feEMIlhQfPZxTAQo85uEM' in legacy[0]
            and '"bytes":6322' in legacy[0], "ZEG.L · destino histórico ambiguo")
    module.write_text(src.replace(legacy[0], ' "ZEG.L":'+json.dumps(links,separators=(",",":"))+','))
    for parent, dependency in (("src/site.mjs",module), ("index.html",dist/"src/site.mjs")):
        path = dist/parent
        text, count = re.subn(re.escape(dependency.name)+r"\?v=[0-9a-f]{12}",
                              dependency.name+"?v="+sha(dependency)[:12], path.read_text())
        require(count == 1, "ZEG.L · versiones del lector")
        path.write_text(text)
    subprocess.run(["node","--input-type=module","-e", r"""
import assert from "node:assert/strict";
import fs from "node:fs";
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv} from "./src/public-theses.mjs";
import {verifyFullReports,verifyProvisionalReports,renderThesisDownloads,THESIS_DOWNLOADS,partitionThesisResearch} from "./src/thesis-report.mjs";
const read=name=>JSON.parse(fs.readFileSync("data/"+name+".json","utf8"));
const cat=read("public-theses");
verifyPublicTheses(cat);
const map=new Map(cat.records.map(r=>[r.ticker,r])), r=map.get("ZEG.L");
const full=verifyFullReports(read("thesis-reports"),new Set(map.keys()),map.get("HIMS")?.reviewedHimsEdition);
assert.equal(full.get("ZEG.L").version,"ZEG.L · 2026-12-30 · 9.4.7");
assert.equal(partitionThesisResearch(full.get("ZEG.L")).length,13);
assert(!verifyProvisionalReports(read("provisional-thesis-reports"),cat.records,full).has("ZEG.L"));
const tab=publicThesisTableRows([{issuer:r}],map,new Map(),null,new Map(),new Map(),{standaloneArchives:true});
const links=renderThesisDownloads("ZEG.L");
for(const ref of Object.values(THESIS_DOWNLOADS["ZEG.L"])) assert(tab.includes(ref.id)&&links.includes(ref.id));
for(const value of ["./reports/ZEG.L/index.html", "#sub-9-10-1","#sub-10-4","#report-documents",
                    "26,13 EUR","29,38 EUR","14,10 EUR","21,80 GBP","-7,94","2,26","10,30","Solo estrés","29/12/2026","31/03/2032"])
 assert(tab.includes(value),value);
assert(!tab.includes("provisional")&&!tab.includes("1XN4T3PuXXM0feEMIlhQfPZxTAQo85uEM"));
assert(tab.includes('data-private-file="pdf"')&&links.includes('data-private-file="pdf"'));
assert(tab.includes("range=A4:V7")&&tab.includes("PREVISIÓN SUSPENDIDA"));
const [header,line]=publicThesisCsv([{issuer:r}],map,new Map());
for(const [field,key] of Object.entries({
 precio_referencia_estudio:"referencePrice",bear_2032_cagr:"bearCagr",central_2032_cagr:"baseCagr",
 bull_2032_cagr:"bullCagr",precio_15pct:"priceFor15",
 objetivo_central_2032:"baseTarget"
}))assert.equal(line[header.indexOf(field)],r[key],field);
for(const k of ["objetivo_exito_extraordinario","cagr_exito_extraordinario"])assert.equal(line[header.indexOf(k)],"N/D");
assert.equal(line[header.indexOf("fecha_objetivo")],"2032-03-31");
assert(line[header.indexOf("motivo_exito_extraordinario")].includes("prueba de estrés"));
const [mixed,zeg,other]=publicThesisCsv([{issuer:r},{issuer:map.get("NOVT")}],map,new Map());
assert.equal(zeg[mixed.indexOf("fecha_objetivo")],"2032-03-31");
assert.equal(other[mixed.indexOf("fecha_objetivo")],map.get("NOVT").targetDate);
assert.equal(zeg[mixed.indexOf("central_cagr")],r.baseCagr);
assert.equal(other[mixed.indexOf("objetivo_central")],map.get("NOVT").baseTarget);
"""], cwd=dist, check=True)
    print("ZEG.L · 9.4.7 · cinco trayectorias, seis comparaciones de métodos, ficha, CSV, lector, archivo y custodia privada verificados.")


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve())
