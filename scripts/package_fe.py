"""Install only the reviewed FirstEnergy edition and reconcile the public price table."""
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

EDITION = ROOT / "research/fe/2026-12-31"
VERSION = "FE · 2026-12-31 · 9.4.7"


def match(actual, expected, context):
    for key, value in expected.items():
        found = actual.get(key)
        require(type(found) in (int, float) and math.isclose(found, value, rel_tol=1e-10, abs_tol=1e-7),
                f"FE · {context} · {key}: {found} != {value}")


def verify_model(motor, row):
    """Reconstruct FE's annual funding, share count and exit values from the reviewed inputs."""
    from statistics import median

    sector = motor["sector"]
    plan = sector["plan"]
    group = plan["valuation"]["groups"]["Red"]
    rule, proof = plan["methodReview"], sector["methodResult"]
    record = motor["record"]
    require(rule["selected"] == proof["selected"] == "per" and motor["growth"]["forecast"] is None
            and "suspendida" in row["valuationStatus"].lower(), "FE · método y previsión")
    require(row["extraordinaryStatus"] == "not_applicable" and not any(
            key in row or record[key] is not None for key in ("extraordinaryTarget", "extraordinaryCagr")),
            "FE · el caso de estrés no es un objetivo")
    require(row["referenceDate"] == row["studyDate"] == "2026-12-31" and row["referencePrice"] == 44.92
            and row["targetDate"] == "2031-12-31" and row["currency"] == "USD"
            and row["market"] == "NYSE" and row["ticker"] == "FE", "FE · corte y mercado")
    for field in ("referenceDate", "studyDate", "referencePrice", "targetDate", "currency", "ticker", "market"):
        require(record[field] == row[field], "FE · " + field)
    years = (date.fromisoformat(row["targetDate"]) - date.fromisoformat(row["referenceDate"])).days / 365.25
    observed = {(o["source"], o["metric"]): o["value"] for o in rule["observations"] if o["period"] == "2027"}
    require(observed == {("Y","sales"):17180, ("Y","eps"):2.95, ("SA","sales"):16900, ("PLAN","eps"):2.9376}, "FE · control externo")
    segments = ("Distribución", "Integrado", "Transporte", "Otros")
    require(tuple(plan["businesses"]) == segments and len(group["history"]) == 16, "FE · perímetro")
    peers = ("CMS","WEC","AEP","ED")
    hist = [[v["per"] for v in group["history"] if v["issuer"] == peer] for peer in peers]
    require(all(len(s) == 4 for s in hist), "FE · muestra de comparables")
    base = group["cases"]["central"]
    per = median(map(median, hist)) * base["multiple"] / group["historyMedian"]
    price = row["referencePrice"]
    initial = 579.010043 + 6.334459
    opening = 30052 + 6100 * .94 - 4565 + 269 + 25 - 1136
    calibrated = ((2.72 * 579 + 239) / .82 + 1326 - 300) / 16234
    match(motor["inputs"], dict(price=price, years=years, startDebt=opening, initialMargin=calibrated,
                                 guide=2.72, forward=0, per=per), "apertura")

    def cagr(value):
        return (value/price)**(1/years)-1

    def operating_path(model, i, external=False):
        name = ("Adverso", "Central", "Favorable", "Extraordinario")[i]
        require(model["eligible"] and model["case"] == name and len(model["rows"]) == 5, "FE · " + name)
        load = ((.25,.5,1.1,1.8,2.4), (.6,1.4,2.4,3.5,4.54),
                (.9,1.8,2.9,4.1,4.54), (.9,2,3.4,5.1,6.5))
        recovery = (.8,.95,1,1.05)[i]
        margin = (.23,.25,.26,.27)[i]
        rate = (.0721,.0621,.0571,.0571)[i]
        unit = price * (.85,1,1.1,1.15)[i]
        book = 12975 + 300 + .52*579 - 269
        debt, minority, shares, prior = opening, 1524, initial, 16234
        dividends = []
        for j, r in enumerate(model["rows"]):
            t = j+1
            base_total = (33500,37800,41500,45500,49200)[j]
            distribution = (13700,15300,16400,17700,18900)[j]
            transmission = (6800,7800,8600,9700,10800)[j]
            growth = 1.02**t
            realized = recovery + .02*(load[i][j]-load[1][j])
            fet = (transmission-6000)/.555
            businesses = [7835*growth + (distribution-12200)*.15*recovery,
                          6363*growth + (base_total-distribution-transmission-11600)*.15*recovery,
                          2008*growth + fet*.15*realized, 28*growth]
            if external and not j:
                businesses[0] += 17180-sum(businesses)
            sales = sum(businesses)
            work = .03*(sales-prior)
            prior = sales
            budget = (7200,8100,8000,8800,8800)[j] + (250,0,0,300*j)[i]
            investment = .94*budget
            da = sales*(.105+.005*j)
            issue = (700 if j<4 else 600) + (200 if i==3 else 0)
            spot = (42,50,58,68)[i] if j==2 else (45,55,64,78)[i]
            converted = (1350 if j==2 else 1150 if j==4 else 0)*max(0,.0209275-1/spot)
            add = issue/unit + converted
            average = shares + add/2
            shares += add
            old = min(debt, opening*(1-.10*t))
            interest = old*.047 + (debt-old)*rate
            mi = 239 + fet*.445*.53*.095*realized
            mar = calibrated + (margin-calibrated)*(base_total-29800)/19400
            ebit = sales*mar
            if external and not j:
                ebit = (2.95*average+mi)/.82 + interest - 300
                mar = ebit/sales
            pretax = ebit-interest+300
            net = pretax*.82-mi
            div = 1.86*1.05**j*(.25 if i==0 else 1)
            dividends.append(div)
            cashdiv = div*average
            ocf = net+mi+da-work
            fcff = ebit*.82+da-work-investment
            borrowing = investment+cashdiv+.42*mi-ocf-.99*issue
            maturities = (2903,2753,3364,3306,3000)
            need = maturities[j]+borrowing
            debt += borrowing
            book += net+.99*issue-cashdiv
            minority += .58*mi
            cover = (ebit+da)/interest
            require(cover>=2.5 and debt>0 and net>0 and 0<shares<=700, "FE · límites de financiación")
            guide = 2.72*(1.07,1.07*1.08,1.07*1.08*1.09,1.085**4,1.085**4*1.07)[j]
            match(r, dict(year=2026+t, gw=load[i][j], normal=base_total, load=realized, sales=sales,
                          rate=rate, mar=mar, ebit=ebit, da=da, gross=sales*(1-5936/16234), interest=interest,
                          other=300, tax=.18*pretax, net=net, avg=average, eps=net/average, cashdiv=cashdiv,
                          div=div, ocf=ocf, inv=investment, fcf=ocf-investment, wc=work, fcff=fcff, issue=issue,
                          add=add, shares=shares, borrowing=borrowing, debt=debt, liquid=4448, grossneed=need,
                          lev=debt/(debt+book+minority), equity=book, ffo=(net+mi+da)/debt, guide=guide, mi=mi,
                          minority=minority, cv=converted, cover=cover, budget=budget, repair=0,
                          **dict(zip(segments,businesses))), name + " " + str(2026+t))
        multiple = per+(-2,0,2,4)[i]
        value = net*multiple/shares
        entry = value/1.15**years
        bridge = 48-debt-minority
        def payouts(rate):
            return sum(d/(1+rate)**t for t,d in enumerate(dividends,1))
        require(dividends == model["divs"], "FE · dividendos")
        irr = model["irr"]
        match({"price":value/(1+irr)**years+payouts(irr)}, {"price":price}, "TIR")
        match(model, dict(px=value, per=multiple, terminalEPS=net/shares, shares=shares, debt=debt, bridge=bridge,
                          cagr=cagr(value), five=(value/price)**.2-1, entry=entry, entryDiv=entry+payouts(.15),
                          dilution=shares/initial-1, eq=value*shares, ev=value*shares-bridge), name)
        if i < 3 and not external:
            tag = ("bear","base","bull")[i]
            expected = {tag+"Target": value, tag+"Cagr":100*cagr(value)}
            if i == 1:
                expected["priceFor15"] = entry
            for doc in (record, row):
                match(doc, expected, "ficha " + tag)

    def verify_exit(model, route, transition, cost):
        rows = route["rows"]
        span = 3 + transition
        require(len(rows) == span+6, "FE · continuidad temporal")
        for actual, annual in zip(rows[:5], model["rows"]):
            match(actual, dict(annual, funds=annual["fcff"]), "años del plan")
        a, b = model["rows"][-2:]
        levels = {k:b[k] for k in segments}
        rates = {k:b[k]/a[k]-1 for k in segments}
        comparable = 0
        for k in segments:
            multiple = paired(plan, group, base["growth"], rates[k], base["years"], base["cost"], .02,
                              anchor=group["historyMedian"])["multiple"]
            comparable += levels[k]*multiple/b["sales"]
        ev = 0
        for j, r in enumerate(rows[5:],1):
            previous = sum(levels.values())
            fade = max(0,j-3)/(transition+1)
            for k in levels:
                levels[k] *= 1 + rates[k]*(1-fade) + .02*fade
            sales = sum(levels.values())
            work = .03*(sales-previous)
            ebit = b["mar"]*sales
            investment = .18*sales + max(0,1-j/3)*(b["inv"]-.18*b["sales"])
            da = .125*sales
            flow = .82*ebit + da - investment - work
            match(r, dict(year=2031+j, sales=sales, ebit=ebit, growth=sales/previous-1, inv=investment, wc=work,
                          da=da, nopat=.82*ebit, funds=flow, **levels), "flujos " + str(2031+j))
            present = flow/(1+cost)**j if j <= span else flow/(cost-.02)/(1+cost)**span
            ev += present
        match(route, dict(bridge=model["bridge"], shares=model["shares"], sales=b["sales"], ebit=b["ebit"],
                          transition=transition, r=cost, weight=present/ev), "descuento")
        for method, enterprise in (("flujos",ev),("mercado",comparable*b["ebit"])):
            result = route["methods"][method]
            value = (enterprise+model["bridge"])/model["shares"]
            match(result, dict(ev=enterprise, mult=enterprise/b["ebit"]), method)
            if value > 0:
                match(result, dict(price=value, cagr=cagr(value)), method)
            else:
                require(result["price"] is None and result["cagr"] is None, "FE · patrimonio no positivo")

    models, dcf = motor["models"], motor["scenariosDCF"]
    require(len(models) == len(dcf) == 4, "FE · cuatro trayectorias")
    for i, model in enumerate(models):
        operating_path(model, i)
        verify_exit(model, dcf[i], 5, .066511)
    panel = motor["extras"]["panel"]
    operating_path(panel, 1, external=True)
    for k in ("sinCapital","sinDeuda","recorteMitad","sinApoyo","sinPlan","sinMargen","retirada"):
        case = motor["extras"][k]
        require(not case["eligible"] and case["px"] is None, "FE · suspensión " + k)
    scenarios = proof["scenarios"]
    for key, n, cost in (("ref",5,.066511),("short",2,.066511),("long",8,.066511),
                         ("external",5,.066511),("discountDown",5,.064011),("discountUp",5,.069011)):
        verify_exit(panel if key == "external" else models[1], scenarios[key], n, cost)
    match(proof, {"externalPrice": scenarios["external"]["methods"]["flujos"]["price"]}, "control externo")
    central = models[1]
    for key, source in (("per","per"), ("market","mercado"), ("dcf","flujos")):
        result = dcf[1]["methods"].get(source, central)
        value = central["px"] if key == "per" else result["price"]
        match(proof["methods"][key], dict(price=value, cagr=cagr(value), shares=central["shares"],
                                          multiple=result["ev"]/central["rows"][-1]["ebit"],
                                          entry15=value/1.15**years), key)


def install(dist):
    require(dist.is_dir() and dist != ROOT and (dist/"data").is_dir(), "FE · destino")
    doc = read(EDITION/"entrega.json")
    receipt = EDITION/"validacion.json"
    seal = read(receipt)
    report = dict(doc["report"], publication_gate="approved")
    row, links = doc["record"], doc["downloads"]
    require(report["ticker"] == row["ticker"] == "FE" and report["version"] == seal["version"] == VERSION
            and report["html_sha256"] == seal["web"]
            and sha(receipt) == read(ROOT/"docs/G05_EDITIONS.json")["FE"]["sha256"], "FE · edición")
    require(seal["files"] == {f:sha(EDITION/f) for f in ("index.html","calculos.json","entrega.json")},
            "FE · expediente modificado")
    require(links["sheets"]["mime"] == "application/vnd.google-apps.spreadsheet"
            and links["sheets"]["gid"] == 226671723 and links["pdf"]["bytes"] == 7146538
            and links["pdf"]["id"] == "1FyJvqh6YUuGq0C_-sfOsVcu-SBZyzEUD"
            and links["sheets"]["id"] == "1tvAOkb3bxEGP08zOXdDzTGlDahfC8LcorjXB_PVRKrI", "FE · destinos")
    web = (EDITION/"index.html").read_text()
    check_evidence("FE", web, seal, row, links["pdf"], dist)
    thesis_archive.verify("FE", web, seal)
    motor = read(EDITION/"calculos.json")
    require(fingerprint(motor["growth"]) == seal["growth_sha256"], "FE · registro de crecimiento")
    verify_model(motor, row)
    folder = dist / "reports/FE"
    folder.mkdir(parents=True, exist_ok=False)
    # ZON is PJM's public load forecast. Keep rejecting any other workbook reference.
    pjm_table = "https://www.pjm.com/-/media/DotCom/planning/res-adeq/load-forecast/2026-load-report-tables.xlsx"
    require(motor["sector"]["plan"]["sources"]["ZON"]["url"] == pjm_table, "FE · referencia de PJM")
    for name in (*seal["files"], "validacion.json"):
        content = (EDITION/name).read_text().replace(pjm_table, "")
        content = content.replace("https://docs.google.com/spreadsheets/d/"+links["sheets"]["id"]+"/edit","")
        content = content.replace("https://drive.google.com/file/d/"+links["pdf"]["id"]+"/view","")
        require(not re.search(r"(?:drive|docs)\.google\.com|file:/{2}|/Users/|/private/tmp/|\.xlsx|"
                              r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|access_token|data:application/", content, re.I),
                "FE · referencia privada en " + name)
        if name in ("index.html", "calculos.json", "validacion.json"):
            shutil.copyfile(EDITION/name, folder/name)
            require(sha(folder/name) == sha(EDITION/name), "FE · copia " + name)
    thesis_growth.check_growth(receipt, "FE", dist, seal, row)
    thesis_sector.edition(ROOT, "FE", receipt, folder, web, row)
    require(not any(r["ticker"] == "FE" for r in read(dist/"data/provisional-thesis-reports.json")["reports"]),
            "FE · edición provisional duplicada")
    for name, key in (("public-theses","records"), ("thesis-reports","reports")):
        path = dist/"data"/(name+".json")
        payload = read(path)
        matches = [r for r in payload[key] if r["ticker"] == "FE"]
        others = [r for r in payload[key] if r["ticker"] != "FE"]
        if key == "records":
            require(len(matches) == 1 and fingerprint(matches[0]) == seal["previous_record"]
                    == "a498ab3182fbf49e17ba07590b5b35072cb993b0d52d3d693ddf1f0f71778d1b",
                    "FE · se ha modificado la ficha histórica del 23 de septiembre")
            payload[key] = [row if r["ticker"] == "FE" else r for r in payload[key]]
        else:
            require(not matches, "FE · informe duplicado")
            payload[key].append(report)
        payload["published_as_of"] = max(payload["published_as_of"], report["document_date"])
        path.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",",":"))+"\n")
        require(others == [r for r in read(path)[key] if r["ticker"] != "FE"], "FE · otros emisores")
    module = dist/"src/thesis-report.mjs"
    src = module.read_text()
    legacy = [line for line in src.splitlines() if line.startswith(' "FE":')]
    require(len(legacy) == 1 and '1o2F86Ya-Z9Xjn315RsEoxg7OSEzkF3hx' in legacy[0]
            and '"bytes":8907' in legacy[0], "FE · destino histórico ambiguo")
    module.write_text(src.replace(legacy[0], ' "FE":'+json.dumps(links,separators=(",",":"))+','))
    for parent, dependency in (("src/site.mjs",module), ("index.html",dist/"src/site.mjs")):
        path = dist/parent
        text, count = re.subn(re.escape(dependency.name)+r"\?v=[0-9a-f]{12}",
                              dependency.name+"?v="+sha(dependency)[:12], path.read_text())
        require(count == 1, "FE · versiones del lector")
        path.write_text(text)
    subprocess.run(["node","--input-type=module","-e", r"""
import assert from "node:assert/strict";
import fs from "node:fs";
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv} from "./src/public-theses.mjs";
import {verifyFullReports,verifyProvisionalReports,renderThesisDownloads,THESIS_DOWNLOADS,partitionThesisResearch} from "./src/thesis-report.mjs";
const read=name=>JSON.parse(fs.readFileSync("data/"+name+".json","utf8"));
const cat=read("public-theses");
verifyPublicTheses(cat);
const map=new Map(cat.records.map(r=>[r.ticker,r])), r=map.get("FE");
const full=verifyFullReports(read("thesis-reports"),new Set(map.keys()),map.get("HIMS")?.reviewedHimsEdition);
assert.equal(full.get("FE").version,"FE · 2026-12-31 · 9.4.7");
assert.equal(partitionThesisResearch(full.get("FE")).length,13);
assert(!verifyProvisionalReports(read("provisional-thesis-reports"),cat.records,full).has("FE"));
const tab=publicThesisTableRows([{issuer:r}],map,new Map(),null,new Map(),new Map(),{standaloneArchives:true});
const links=renderThesisDownloads("FE");
for(const ref of Object.values(THESIS_DOWNLOADS.FE)) assert(tab.includes(ref.id)&&links.includes(ref.id));
for(const value of ["./reports/FE/index.html", "#sub-9-10-1","#sub-10-4","#report-documents",
                    "44,92","61,38","30,52","-2,92","6,45","12,12","Solo estrés","31/12/2026"])
 assert(tab.includes(value),value);
assert(!tab.includes("provisional")&&!tab.includes("1o2F86Ya-Z9Xjn315RsEoxg7OSEzkF3hx"));
const [header,line]=publicThesisCsv([{issuer:r}],map,new Map());
for(const [field,key] of Object.entries({
 precio_referencia_estudio:"referencePrice",bear_2031_cagr:"bearCagr",central_2031_cagr:"baseCagr",
 bull_2031_cagr:"bullCagr",precio_15pct:"priceFor15",
 objetivo_central_2031:"baseTarget"
}))assert.equal(line[header.indexOf(field)],r[key],field);
assert.equal(header.length,29);
assert(tab.includes("range=A4:Q7")&&tab.includes("PREVISIÓN SUSPENDIDA"));
assert(!tab.includes("RECONSTRUIR")&&!tab.includes("PENDIENTE_CALCULO"));
for(const k of ["objetivo_exito_extraordinario","cagr_exito_extraordinario"])assert.equal(line[header.indexOf(k)],"N/D");
assert(line[header.indexOf("motivo_exito_extraordinario")].includes("prueba de estrés"));
const [mixed,fe,other]=publicThesisCsv([{issuer:r},{issuer:map.get("NVDA")}],map,new Map());
assert.equal(fe[mixed.indexOf("fecha_objetivo")],"2031-12-31");
assert.equal(other[mixed.indexOf("fecha_objetivo")],map.get("NVDA").targetDate);
assert.equal(fe[mixed.indexOf("central_cagr")],r.baseCagr);
assert.equal(other[mixed.indexOf("objetivo_central")],map.get("NVDA").baseTarget);
"""], cwd=dist, check=True)
    print("FE · 9.4.7 · cuatro trayectorias, ficha, CSV, lector, archivo y descargas privadas verificados.")


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve())
