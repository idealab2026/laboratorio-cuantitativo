"""Install only the reviewed CMS Energy edition and reconcile the public price table."""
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
from thesis_continuation import paired
import thesis_archive
import thesis_growth
import thesis_sector

EDITION = ROOT / "research/cms/2026-12-31"
VERSION = "CMS · 2026-12-31 · 9.4.7"


def verify_model(motor, row):
    """Rebuild operations, financing and claims before installing the CMS report."""
    price = row["referencePrice"]
    close, target = row["referenceDate"], row["targetDate"]
    require(close == "2026-12-31" and price == 69.40 and target == "2031-12-31"
            and row["studyDate"] == close and row["currency"] == "USD"
            and row["valuationStatus"] == "SEGUIMIENTO · PREVISIÓN SUSPENDIDA",
            "CMS · fechas y referencia")
    years = (date.fromisoformat(target) - date.fromisoformat(close)).days / 365.25

    def check(record, **fields):
        for key, value in fields.items():
            require(math.isclose(record[key], value, rel_tol=1e-10, abs_tol=1e-8), "CMS · " + key)

    plan = motor["sector"]["plan"]
    group = plan["valuation"]["groups"]["Redes"]
    result = motor["sector"]["methodResult"]
    tests = motor["tests"]
    require(result["selected"] == "ddm", "CMS · elección de método")
    require([m["case"] for m in motor["models"]] == ["Bajista", "Central", "Alcista", "Extraordinario"],
            "CMS · escenarios")
    for key in ("sinCredito", "sinAcceso", "limite", "sinGuia"):
        require(tests[key]["suspended"] == ("Revisar plan" if key == "sinGuia" else "Sin fondos")
                and "px" not in tests[key], "CMS · insuficiencia de financiación o guía")

    # Three businesses, separate refinancing and net new borrowing. Money and shares in millions.
    def project(i, model, control="ref", fade=4, adjustment=0):
        load = [.01, .025, .03, .045][i]
        tariff = [.015, .025, .03, .035][i]
        order = [150, 265, 350, 443][i]
        gas_rate = [.02, .04, .05, .055][i]
        north = [270, 340, 410, 470][i]
        electric = 5780 * (1 + load) + order * .75
        credit = [.065, .055, .05, .05][i]
        offer = [55, 70, 80, 85][i]
        margin = [.265, .30, .315, .325][i]
        base_eps = [4.08, 4.125, 4.17, 4.17][i]
        start_margin = ((base_eps * 320 + 10) / .8 + 730) / 9293.25
        if control == "external":
            electric = 9360 - 2830 - north
            start_margin = ((4.15 * (316 + 275 / 70) + 10) / .8 + 730) / 9360
        debt, shares, prior = 19800, 316, 8930
        refi = [888 - 189.397, 1878, 1256, 812, 1693]
        require(len(model["rows"]) == len(model["dividends"]) == 5, "CMS · horizonte")
        for j, r in enumerate(model["rows"]):
            e = electric * ((1 + load) * (1 + tariff))**min(j, 3)
            if j == 4:
                e *= (1 + load - .005) * (1 + tariff)
            g, ns = 2830 * (1 + gas_rate)**j, north * 1.02**j
            sales = e + g + ns
            initial = start_margin * sales + [-100, 0, 50, 100][i]
            ebit = (initial * (4 - j) + sales * margin * j) / 4
            da = sales * (.16 + .0025 * j)
            working = .04 * (sales - prior)
            gross = [5400, 5700, 5000, 3900, 4300][j] + [0, 0, 200, 600][i]
            interest = 1000 + (debt - 19800) * credit + .02 * sum(refi[1:j+1])
            conv = {1: 800 * (1/73.61 - 1/80), 4: 1000 * (1/90.61 - 1/95)}.get(j, 0)
            opening, shares = shares, shares + 550 / offer + conv
            avg = (opening + shares) / 2
            if control == "plan":
                ebit = (4.125 * 1.07**j * avg + 10) / .8 + interest - 270
            net = (ebit + 270 - interest) * .8 - 10
            eps = net / avg
            div = eps * (.59 - .01 * j)
            cap = gross - da + working
            fcf = net + 10 - cap
            borrowing = div * avg - fcf + 10 - 550
            debt += borrowing
            check(r, year=2027+j, Electricidad=e, Gas=g, NorthStar=ns, sales=sales, growth=sales/prior-1,
                  mar=ebit/sales, ebit=ebit, da=da, gross=gross, wc=working, invest=cap, int=interest,
                  net=net, eps=eps, fcff=ebit*.8-cap, fcf=fcf, div=div, divtotal=div*avg, borrow=borrowing,
                  refi=refi[j], raiseDebt=borrowing+refi[j], debt=debt, issue=550, conv=conv, shares=shares)
            require(math.isclose(div, model["dividends"][j]), "CMS · dividendo")
            prior = sales
        last = model["rows"][-1]
        keys = ("Electricidad", "Gas", "NorthStar")
        levels = {k:last[k] for k in keys}
        rates = {k:last[k]/model["rows"][-2][k]-1 for k in keys}
        bench = group["cases"][["low", "central", "high", "high"][i]]
        multiples = {k:paired(plan, group, bench["growth"], rate, bench["years"], bench["cost"],
                              .02, anchor=group["historyMedian"])["multiple"] for k, rate in rates.items()}
        multiple = sum(levels[k] * multiples[k] for k in keys) / sales
        bridge = -debt - 224 - 192
        market = (multiple * ebit + bridge) / shares
        ke = [.095, .085, .075, .075][i]
        wacc = [.075, .065, .055, .055][i] + adjustment
        eps_growth = (eps / model["rows"][0]["eps"])**.25 - 1
        excess = gross - da - .06 * sales
        terminal, n = .02, 4 + fade
        pv, ddm, loans = 0, 0, debt
        require(len(model["dcfpath"]) == n+1 and min(ke, wacc) > terminal, "CMS · transición")
        for t, r in enumerate(model["dcfpath"], 1):
            w = min(1, (n + 1 - t)/(fade + 1))
            eps *= 1 + terminal + (eps_growth - terminal) * w
            dividend = eps * (.55*w + (1-terminal/.098)*(1-w))
            levels = {k:v*(1+terminal+(rates[k]-terminal)*w) for k,v in levels.items()}
            sales = sum(levels.values())
            investment = .06*sales + excess*(1-t/(n+1)) + .04*(sales-prior)
            profit = sales * last["mar"]
            flow = profit * .8 - investment
            d = dividend/(1+ke)**t if t<=n else dividend/(ke-terminal)/(1+ke)**n
            f = flow/(1+wacc)**t if t<=n else flow/(wacc-terminal)/(1+wacc)**n
            ddm += d
            pv += f
            check(r, year=2031+t, sales=sales, ebit=profit, invest=investment, eps=eps, div=dividend,
                  funds=flow, dd=d, pv=f, **levels)
            if control == "ref":
                available = (profit + 270 - loans * credit)*.8 - 10
                loans += investment + dividend * shares - available
                coverage = available/(dividend * shares)
                require(coverage >= 1, "CMS · dividendo sin cobertura")
                check(model["proof"][t-1], cover=coverage, available=available/shares, debt=loans)
            prior = sales
        dcf = (pv + bridge) / shares

        def value_now(rate):
            return (ddm + sum(div * (1+rate)**(4-j) for j, div in enumerate(model["dividends"]))) / (1+rate)**years

        require(math.isclose(value_now(model["irr"]), price), "CMS · TIR con dividendos")
        check(model, bridge=bridge, shares=shares, debt=debt, market=market, multiple=multiple, dcfev=pv,
              dcf=dcf, px=ddm, ev=ddm*shares-bridge, eq=ddm*shares, evMult=(ddm*shares-bridge)/ebit,
              ddNow=value_now(ke), ddweight=d/ddm, weight=f/pv, entryTotal=value_now(.15), entry=ddm/1.15**years,
              cagr=(ddm/price)**(1/years)-1, five=(ddm/price)**.2-1, cost=wacc, ke=ke, terminal=terminal)
        if i == 1 and control != "plan":
            z = result["scenarios"][control]
            check(z, bridge=bridge, shares=shares, r=wacc, sales=last["sales"], ebit=ebit, weight=f/pv)
            require(z["rows"] == [{k:v for k,v in r.items() if k not in ("dd", "pv")}
                                  for r in model["rows"] + model["dcfpath"]], "CMS · escenario divergente")
            for method, output in (("flujos", dcf), ("mercado", market), ("dividendos", ddm)):
                check(z["methods"][method], price=output, mult=(output*shares-bridge)/ebit,
                      cagr=(output/price)**(1/years)-1)
        return ddm

    for i, key in enumerate(("bear", "base", "bull", "extraordinary")):
        px = project(i, motor["models"][i])
        for record in (motor["record"], row):
            check(record, **{key+"Target":px, key+"Cagr":100*((px/price)**(1/years)-1)})
            if i == 1:
                check(record, priceFor15=px/1.15**years)
    for label, fade, delta in (("short",2,0), ("long",7,0), ("discountDown",4,-.01),
                               ("discountUp",4,.01), ("external",4,0), ("plan",4,0)):
        project(1, tests[label], label, fade, delta)


def install(dist):
    require(dist.is_dir() and dist != ROOT and (dist/"data").is_dir(), "CMS · destino")
    doc = read(EDITION/"entrega.json")
    receipt = EDITION/"validacion.json"
    seal = read(receipt)
    report = dict(doc["report"], publication_gate="approved")
    row, links = doc["record"], doc["downloads"]
    require(report["ticker"] == row["ticker"] == "CMS" and report["version"] == seal["version"] == VERSION
            and report["html_sha256"] == seal["web"]
            and sha(receipt) == read(ROOT/"docs/G05_EDITIONS.json")["CMS"]["sha256"], "CMS · edición")
    require(seal["files"] == {f:sha(EDITION/f) for f in ("index.html","calculos.json","entrega.json")},
            "CMS · expediente modificado")
    require(links["sheets"]["mime"] == "application/vnd.google-apps.spreadsheet"
            and links["sheets"]["gid"] == 226671723 and links["pdf"]["bytes"] == 6864843, "CMS · destinos")
    web = (EDITION/"index.html").read_text()
    require(links["pdf"]["id"] == "1TE4-2L5thlKwF8UyeUKOq5-sE0XT2Pff" and
            seal["private_delivery"] == "owner_only_drive" and
            "https://drive.google.com/file/d/" + links["pdf"]["id"] + "/view" in web,
            "CMS · PDF institucional privado")
    require(links["sheets"]["id"] == "1goURBau1h2newWkVLAH2w9rDvh0I7sDhMoSkewDEYro" and
            "range=A3:Z8" in web, "CMS · valoración privada")
    check_evidence("CMS", web, seal, row, links["pdf"], dist)
    thesis_archive.verify("CMS", web, seal)
    motor = read(EDITION/"calculos.json")
    require(fingerprint(motor["growth"]) == seal["growth_sha256"], "CMS · registro de crecimiento")
    verify_model(motor, row)
    folder = dist / "reports/CMS"
    folder.mkdir(parents=True, exist_ok=False)
    for name in (*seal["files"], "validacion.json"):
        content = (EDITION/name).read_text()
        content = content.replace("https://docs.google.com/spreadsheets/d/"+links["sheets"]["id"]+"/edit","")
        content = content.replace("https://drive.google.com/file/d/"+links["pdf"]["id"]+"/view","")
        require(not re.search(r"(?:drive|docs)\.google\.com|file:/{2}|/Users/|/private/tmp/|\.xlsx|"
                              r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|access_token|data:application/", content, re.I),
                "CMS · referencia privada en " + name)
        if name in ("index.html", "calculos.json", "validacion.json"):
            shutil.copyfile(EDITION/name, folder/name)
            require(sha(folder/name) == sha(EDITION/name), "CMS · copia " + name)
    thesis_growth.check_growth(receipt, "CMS", dist, seal, row)
    thesis_sector.edition(ROOT, "CMS", receipt, folder, web, row)
    require(not any(r["ticker"] == "CMS" for r in read(dist/"data/provisional-thesis-reports.json")["reports"]),
            "CMS · edición provisional duplicada")
    for name, key in (("public-theses","records"), ("thesis-reports","reports")):
        path = dist/"data"/(name+".json")
        payload = read(path)
        matches = [r for r in payload[key] if r["ticker"] == "CMS"]
        others = [r for r in payload[key] if r["ticker"] != "CMS"]
        if key == "records":
            require(len(matches) == 1 and fingerprint(matches[0]) == seal["previous_record"]
                    == "22ba13ed1c0276ea5cddd2959cf559c6ee2e3b4b1bb5d31c6822bc88e0e6b31b",
                    "CMS · se ha modificado la ficha histórica del 23 de septiembre")
            payload[key] = [row if r["ticker"] == "CMS" else r for r in payload[key]]
        else:
            require(not matches, "CMS · informe duplicado")
            payload[key].append(report)
        payload["published_as_of"] = max(payload["published_as_of"], report["document_date"])
        path.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",",":"))+"\n")
        require(others == [r for r in read(path)[key] if r["ticker"] != "CMS"], "CMS · otros emisores")
    module = dist/"src/thesis-report.mjs"
    src = module.read_text()
    legacy = [line for line in src.splitlines() if line.startswith(' "CMS":')]
    require(len(legacy) == 1 and '1mMLZvpyfGv9lebcAiR2ivZbQu1if0stB' in legacy[0]
            and '"bytes":12774' in legacy[0], "CMS · destino histórico ambiguo")
    module.write_text(src.replace(legacy[0], ' "CMS":'+json.dumps(links,separators=(",",":"))+','))
    for parent, dependency in (("src/site.mjs",module), ("index.html",dist/"src/site.mjs")):
        path = dist/parent
        text, count = re.subn(re.escape(dependency.name)+r"\?v=[0-9a-f]{12}",
                              dependency.name+"?v="+sha(dependency)[:12], path.read_text())
        require(count == 1, "CMS · versiones del lector")
        path.write_text(text)
    subprocess.run(["node","--input-type=module","-e", r"""
import assert from "node:assert/strict";
import fs from "node:fs";
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv} from "./src/public-theses.mjs";
import {verifyFullReports,verifyProvisionalReports,renderThesisDownloads,THESIS_DOWNLOADS,partitionThesisResearch} from "./src/thesis-report.mjs";
const read=name=>JSON.parse(fs.readFileSync("data/"+name+".json","utf8"));
const cat=read("public-theses");
verifyPublicTheses(cat);
const map=new Map(cat.records.map(r=>[r.ticker,r])), r=map.get("CMS");
const full=verifyFullReports(read("thesis-reports"),new Set(map.keys()),map.get("HIMS")?.reviewedHimsEdition);
assert.equal(full.get("CMS").version,"CMS · 2026-12-31 · 9.4.7");
assert.equal(partitionThesisResearch(full.get("CMS")).length,13);
assert(!verifyProvisionalReports(read("provisional-thesis-reports"),cat.records,full).has("CMS"));
const tab=publicThesisTableRows([{issuer:r}],map,new Map(),null,new Map(),new Map(),{standaloneArchives:true});
const links=renderThesisDownloads("CMS");
for(const ref of Object.values(THESIS_DOWNLOADS.CMS)) assert(tab.includes(ref.id)&&links.includes(ref.id));
for(const value of ["./reports/CMS/index.html", "#sub-9-10-1","#sub-10-4","#report-documents",
                    "69,40","51,22","25,47","117,47","-28,23","-5,89","4,94","11,10","Solo estrés","31/12/2026","PREVISIÓN SUSPENDIDA","range=A3:Z8"])
 assert(tab.includes(value),value);
assert(!tab.includes("provisional")&&!tab.includes("1mMLZvpyfGv9lebcAiR2ivZbQu1if0stB"));
const [header,line]=publicThesisCsv([{issuer:r}],map,new Map());
for(const [field,key] of Object.entries({
 precio_referencia_estudio:"referencePrice",bear_2031_cagr:"bearCagr",central_2031_cagr:"baseCagr",
 bull_2031_cagr:"bullCagr",cagr_exito_extraordinario:"extraordinaryCagr",precio_15pct:"priceFor15",
 objetivo_central_2031:"baseTarget",objetivo_exito_extraordinario:"extraordinaryTarget"
}))assert.equal(line[header.indexOf(field)],r[key],field);
assert.equal(line[header.indexOf("estado")],r.valuationStatus);
assert.equal(line[header.indexOf("fecha_estudio")],r.studyDate);
assert(line[header.indexOf("motivo_exito_extraordinario")].includes("prueba de estrés"));
const [mixed,cms,other]=publicThesisCsv([{issuer:r},{issuer:map.get("NVDA")}],map,new Map());
assert.equal(cms[mixed.indexOf("fecha_objetivo")],"2031-12-31");
assert.equal(other[mixed.indexOf("fecha_objetivo")],map.get("NVDA").targetDate);
assert.equal(cms[mixed.indexOf("central_cagr")],r.baseCagr);
assert.equal(other[mixed.indexOf("objetivo_central")],map.get("NVDA").baseTarget);
"""], cwd=dist, check=True)
    print("CMS · 9.4.7 · cuatro trayectorias, ficha, CSV, lector, archivo y descargas privadas verificados.")


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve())
