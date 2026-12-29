"""Install only the reviewed Nabtesco edition and reconcile the public price table."""
from datetime import date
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

EDITION = ROOT / "research/6268/2026-12-29"
VERSION = "6268 · 2026-12-29 · 9.4.7"


def verify_model(motor, row):
    """Rebuild the four industrial trajectories and the quarterly funding test in JPY."""
    def check(a, b, label):
        require(math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-8), "6268 · " + label)

    def verify(actual, **expected):
        for k, v in expected.items():
            check(actual[k], v, k)

    require(all(row[k] == v for k, v in motor["record"].items())
            and row["ticker"] == "6268" and row["currency"] == "JPY"
            and row["referencePrice"] == row["currentClose"] == 4487
            and row["studyDate"] == row["referenceDate"] == row["currentCloseDate"] == "2026-12-29"
            and row["targetDate"] == "2031-12-31", "6268 · referencia")
    years = (date.fromisoformat(row["targetDate"]) - date.fromisoformat(row["referenceDate"])).days / 365.25
    require(len(motor["sources"]) == len(set(s["url"] for s in motor["sources"].values())) == 108
            and len(motor["market"]) == 21 and len(motor["sens"]) == 7
            and len(motor["cases"]) == 4, "6268 · fuentes, escenarios e histórico")
    params = motor["params"]
    lines = ("CMP", "TRS", "ACB", "MFR")
    groups = motor["sector"]["plan"]["valuation"]["groups"]
    units = (118064699 - 2711630 - 1445500) / 1e6
    reserve, debt, leases, minority, stakes = 344000 / 12, 43323, 13418, 12049, 33971
    verify(params, days=1828, tax=.306, reserve=reserve, interest=.025, sourceCash=85115,
           divisor=units, leases=leases, nci=minority, associates=stakes)
    # Fourth quarter, after bank interest, working capital and lease principal.
    q4 = (32600 - 23352 - 250) * .694 + (16500 - 12784) - (13000 - 5658) - 1000 - 1000
    start = 85115 - 6422.2163 - 41 * units + q4
    for case, key, ix, scenario in zip(motor["cases"], ("bear","base","bull","extraordinary"),
                                       (0,2,3,4), ("low","central","high","high")):
        require(len(case["rows"]) == 5 and len(case["schedule"]) == 20,
                "6268 · horizonte y pagos " + key)
        sales = [95300, 112700, 117100, 18900]
        cash, lowest = start, math.inf
        equity = 274292 - 6422.2163 - 41 * units + 24100 - 16956
        dividends, flows = [], []
        for j, p in enumerate(case["rows"]):
            before = sum(sales)
            rates = params["matrices"][j][ix]
            sales = ([100000, 119000, 120613, 20000] if key == "base" and j == 0 else
                     [x * (1 + y / 100) for x, y in zip(sales, rates)])
            total = sum(sales)
            parts = [x * (m - 9800/344000) for x, m in zip(sales, params["margins"][ix])]
            require(len(p["allocated"]) == len(parts) == 4 and min(parts) > 0, "6268 · EBIT por línea")
            for k, x, a, b in zip(lines, sales, parts, p["allocated"]):
                check(p[k], x, k)
                check(b, a, "EBIT " + k)
            ebit = sum(parts)
            nopat = ebit * .694
            da, investment, rent, wc = total * .048, total * params["cap"][ix], total * .0115, (total-before)*.22
            fcff = nopat + da - investment - rent - wc
            flows.append(fcff)
            payment = debt if j == 0 else 0
            interest = (leases + payment/2) * .025 * .694
            net = (nopat - interest) * .95
            dividend = equity * .035
            equity += net - dividend
            dividends.append(dividend / units)
            cf = (fcff - interest - (nopat - interest)*.05) / 4
            for q in range(4):
                paid = dividend/2 if q % 2 else 0
                cash += cf - paid - payment/4
                lowest = min(lowest, cash-reserve)
                verify(case["schedule"][4*j+q], year=2027+j, q=q+1, flow=cf, principal=payment/4,
                       dividend=paid, cash=cash, headroom=cash-reserve)
            verify(p, year=2027+j, sales=total, ebit=ebit, opm=ebit/total, nop=nopat, da=da, cap=investment,
                   rou=rent, wc=wc, fcff=fcff, interest=interest, debtpaid=payment, profit=net,
                   dps=dividends[-1], shares=units, equity=equity, cash=cash)
        require(fcff > 0 and lowest >= 0 and len(case["values"]) == len(case["ms"]) == 4,
                "6268 · operación y liquidez " + key)
        ev = 0
        for n, k in enumerate(lines):
            m = groups[k]["cases"][scenario]["multiple"]
            check(case["ms"][n], m, "múltiplo " + k)
            check(case["values"][n], parts[n]*m, "valor " + k)
            ev += parts[n]*m
        bridge = cash - reserve - leases - minority + stakes
        price = (ev + bridge)/units
        cagr = (price/4487)**(1/years)-1
        tv = nopat * 1.02 * (1-.02/.10) / (.08-.02)
        pv = sum(f/1.08**j for j, f in enumerate(flows,1)) + tv/1.08**5
        dcf0 = (pv + start - reserve - debt - leases - minority + stakes) / units

        def discounted(rate):
            return price/(1+rate)**years + sum(d/(1+rate)**(years-4+i) for i, d in enumerate(dividends))

        verify(case, opening=start, quarterFCF=q4, minimum=lowest, ev=ev, bridge=bridge, shares=units,
               mu=ev/ebit, mfcf=ev/fcff, equity=price*units, px=price, tv=tv, dcf=(tv+bridge)/units,
               dcf0=dcf0, cagr=cagr, cagr5=(price/4487)**.2-1, entry=price/1.15**years,
               divs=sum(dividends), entrydiv=discounted(.15))
        check(discounted(case["irr"]), 4487, "TIR bruta " + key)
        verify(row, **{key+"Target":price, key+"Cagr":100*cagr})
        if key == "base":
            check(row["priceFor15"], price/1.15**years, "entrada")
            for reference in motor["sens"]:
                check(reference["px"], (fcff*reference["m"]+bridge)/units, reference["name"])
    require(motor["controls"]["Caja restringida al 25 %"]["price"] is None
            and len(motor["controls"]["pairs"]) == 8,
            "6268 · prueba de financiación y sensibilidad comercial")


def install(dist):
    require(dist.is_dir() and dist != ROOT and (dist/"data").is_dir(), "6268 · destino")
    doc = read(EDITION/"entrega.json")
    receipt = EDITION/"validacion.json"
    seal = read(receipt)
    report = dict(doc["report"], publication_gate="approved")
    row, links = doc["record"], doc["downloads"]
    require(report["ticker"] == row["ticker"] == "6268" and report["version"] == seal["version"] == VERSION
            and report["html_sha256"] == seal["web"]
            and sha(receipt) == read(ROOT/"docs/G05_EDITIONS.json")["6268"]["sha256"], "6268 · edición")
    require(seal["files"] == {f:sha(EDITION/f) for f in ("index.html","calculos.json","entrega.json")},
            "6268 · expediente modificado")
    require(links["sheets"]["mime"] == "application/vnd.google-apps.spreadsheet"
            and links["sheets"]["gid"] == 226671723 and links["pdf"]["bytes"] == 6959970, "6268 · destinos")
    web = (EDITION/"index.html").read_text()
    check_evidence("6268", web, seal, row, links["pdf"], dist)
    thesis_archive.verify("6268", web, seal)
    motor = read(EDITION/"calculos.json")
    require(fingerprint(motor["growth"]) == seal["growth_sha256"], "6268 · registro de crecimiento")
    verify_model(motor, row)
    folder = dist / "reports/6268"
    folder.mkdir(parents=True, exist_ok=False)
    for name in (*seal["files"], "validacion.json"):
        content = (EDITION/name).read_text()
        content = content.replace("https://docs.google.com/spreadsheets/d/"+links["sheets"]["id"]+"/edit","")
        content = content.replace("https://drive.google.com/file/d/"+links["pdf"]["id"]+"/view","")
        require(not re.search(r"(?:drive|docs)\.google\.com|file:/{2}|/Users/|/private/tmp/|\.xlsx|"
                              r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|access_token|data:application/", content, re.I),
                "6268 · referencia privada en " + name)
        if name in ("index.html", "calculos.json", "validacion.json"):
            shutil.copyfile(EDITION/name, folder/name)
            require(sha(folder/name) == sha(EDITION/name), "6268 · copia " + name)
    thesis_growth.check_growth(receipt, "6268", dist, seal, row)
    thesis_sector.edition(ROOT, "6268", receipt, folder, web, row)
    require(not any(r["ticker"] == "6268" for r in read(dist/"data/provisional-thesis-reports.json")["reports"]),
            "6268 · edición provisional duplicada")
    for name, key in (("public-theses","records"), ("thesis-reports","reports")):
        path = dist/"data"/(name+".json")
        payload = read(path)
        matches = [r for r in payload[key] if r["ticker"] == "6268"]
        others = [r for r in payload[key] if r["ticker"] != "6268"]
        if key == "records":
            require(len(matches) == 1 and fingerprint(matches[0]) == seal["previous_record"]
                    == "448d319dc4d9d0c9a5ba7ad9080e9690b1f3efed6e0969d192818d354f005627",
                    "6268 · se ha modificado la ficha histórica del 23 de septiembre")
            payload[key] = [row if r["ticker"] == "6268" else r for r in payload[key]]
        else:
            require(not matches, "6268 · informe duplicado")
            payload[key].append(report)
        payload["published_as_of"] = max(payload["published_as_of"], report["document_date"])
        path.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",",":"))+"\n")
        require(others == [r for r in read(path)[key] if r["ticker"] != "6268"], "6268 · otros emisores")
    module = dist/"src/thesis-report.mjs"
    src = module.read_text()
    legacy = [line for line in src.splitlines() if line.startswith(' "6268":')]
    require(len(legacy) == 1 and '1OOigM_9SPJx34dgokwiJE_n1wuw-pPph' in legacy[0]
            and '"bytes":17997' in legacy[0], "6268 · destino histórico ambiguo")
    module.write_text(src.replace(legacy[0], ' "6268":'+json.dumps(links,separators=(",",":"))+','))
    for parent, dependency in (("src/site.mjs",module), ("index.html",dist/"src/site.mjs")):
        path = dist/parent
        text, count = re.subn(re.escape(dependency.name)+r"\?v=[0-9a-f]{12}",
                              dependency.name+"?v="+sha(dependency)[:12], path.read_text())
        require(count == 1, "6268 · versiones del lector")
        path.write_text(text)
    subprocess.run(["node","--input-type=module","-e", r"""
import assert from "node:assert/strict";
import fs from "node:fs";
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv,publicThesisDetail} from "./src/public-theses.mjs";
import {verifyFullReports,verifyProvisionalReports,renderThesisDownloads,THESIS_DOWNLOADS,partitionThesisResearch} from "./src/thesis-report.mjs";
const read=name=>JSON.parse(fs.readFileSync("data/"+name+".json","utf8"));
const cat=read("public-theses");
verifyPublicTheses(cat);
const map=new Map(cat.records.map(r=>[r.ticker,r])), r=map.get("6268");
const full=verifyFullReports(read("thesis-reports"),new Set(map.keys()),map.get("HIMS")?.reviewedHimsEdition);
assert.equal(full.get("6268").version,"6268 · 2026-12-29 · 9.4.7");
assert.equal(partitionThesisResearch(full.get("6268")).length,13);
assert(!verifyProvisionalReports(read("provisional-thesis-reports"),cat.records,full).has("6268"));
const tab=publicThesisTableRows([{issuer:r}],map,new Map(),null,new Map(),new Map(),{standaloneArchives:true});
const links=renderThesisDownloads("6268");
for(const ref of Object.values(THESIS_DOWNLOADS["6268"])) assert(tab.includes(ref.id)&&links.includes(ref.id));
for(const value of ["./reports/6268/index.html", "#sub-9-10-1","#sub-10-4","#report-documents",
                    "4487,00 JPY","6824,78 JPY","3390,85 JPY","14.422,48 JPY","-11,52","8,74","19,46","26,28","Solo estrés","29/12/2026"])
 assert(tab.includes(value),value);
assert(!tab.includes("provisional")&&!tab.includes("1OOigM_9SPJx34dgokwiJE_n1wuw-pPph"));
const [header,line]=publicThesisCsv([{issuer:r}],map,new Map());
for(const [field,key] of Object.entries({
 precio_referencia_estudio:"referencePrice",bear_2031_cagr:"bearCagr",central_2031_cagr:"baseCagr",
 bull_2031_cagr:"bullCagr",cagr_exito_extraordinario:"extraordinaryCagr",precio_15pct:"priceFor15",
 objetivo_central_2031:"baseTarget",objetivo_exito_extraordinario:"extraordinaryTarget"
}))assert.equal(line[header.indexOf(field)],r[key],field);
assert(line[header.indexOf("motivo_exito_extraordinario")].includes("prueba de estrés"));
assert(publicThesisDetail(r,null).includes("CAGR central 2031"));
assert(tab.includes("5 años exactos") && tab.includes("+8,75 %") && tab.includes("range=A5:O8"));
const [mixed,nabtesco,other]=publicThesisCsv([{issuer:r},{issuer:map.get("NVDA")}],map,new Map());
assert.equal(nabtesco[mixed.indexOf("fecha_objetivo")],"2031-12-31");
assert.equal(other[mixed.indexOf("fecha_objetivo")],map.get("NVDA").targetDate);
assert.equal(nabtesco[mixed.indexOf("central_cagr")],r.baseCagr);
assert.equal(other[mixed.indexOf("objetivo_central")],map.get("NVDA").baseTarget);
"""], cwd=dist, check=True)
    print("6268 · 9.4.7 · cuatro trayectorias, ficha, CSV, lector, archivo y descargas privadas verificados.")


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve())
