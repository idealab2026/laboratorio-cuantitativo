"""Install only the reviewed DTE Energy edition and reconcile the public price table."""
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

EDITION = ROOT / "research/dte/2026-12-31"
VERSION = "DTE · 2026-12-31 · 9.4.7"


def match(actual, expected, context):
    for key, value in expected.items():
        found = actual.get(key)
        require(type(found) in (int, float) and math.isclose(found, value, rel_tol=1e-10, abs_tol=1e-7),
                f"DTE · {context} · {key}: {found} != {value}")


def verify_model(motor, row):
    """Reconstruct DTE's annual funding, share count and exit values from the reviewed inputs."""
    from statistics import median

    sector = motor["sector"]
    plan = sector["plan"]
    group = plan["valuation"]["groups"]["Red"]
    rule, proof = plan["methodReview"], sector["methodResult"]
    record = motor["record"]
    require(rule["selected"] == proof["selected"] == "per" and motor["growth"]["forecast"] is None
            and "suspendida" in row["valuationStatus"].lower(), "DTE · método y previsión")
    require(row["extraordinaryStatus"] == "not_applicable" and not any(
            key in row or record[key] is not None for key in ("extraordinaryTarget", "extraordinaryCagr")),
            "DTE · el caso de estrés no es un objetivo")
    require(row["referenceDate"] == row["studyDate"] == "2026-12-31" and row["referencePrice"] == 134.20
            and row["targetDate"] == "2031-12-31" and row["currency"] == "USD"
            and row["market"] == "NYSE" and row["ticker"] == "DTE", "DTE · corte y mercado")
    for field in ("referenceDate", "studyDate", "referencePrice", "targetDate", "currency", "ticker", "market"):
        require(record[field] == row[field], "DTE · " + field)
    years = (date.fromisoformat(row["targetDate"]) - date.fromisoformat(row["referenceDate"])).days / 365.25
    observed = {(o["source"], o["metric"]): o["value"] for o in rule["observations"] if o["period"] == "2027"}
    require(observed == {("Y","sales"):16350, ("Y","eps"):7.91, ("IR","eps"):7.66}, "DTE · control externo")
    segments = ("Electricidad", "Gas", "Vantage", "Trading")
    require(tuple(plan["businesses"]) == segments and len(group["history"]) == 16, "DTE · perímetro")
    peers = ("CMS","WEC","AEP","ED")
    hist = [[v["per"] for v in group["history"] if v["issuer"] == peer] for peer in peers]
    require(all(len(s) == 4 for s in hist), "DTE · muestra de comparables")
    base = group["cases"]["central"]
    per = median(map(median, hist)) * base["multiple"] / group["historyMedian"]
    price = row["referencePrice"]
    forward = 2.5 * 144.41 + 1.2 * 141.96
    initial = 208.163081
    opening = 28529 + (6800-4112) + initial*1.165 - (3900-2447)
    avg27 = initial + (3.7 + (1000-forward)/price)/2
    revenue27 = 7330*1.03 + 474*.60*10/12 + .1*8.76*.85*85 + 2080*1.02 + 6250
    calibrated = (7.66*avg27/.90 + opening*.0425 - 225)/revenue27
    match(motor["inputs"], dict(price=price, years=years, startDebt=opening, initialMargin=calibrated,
                                 guide=7.66, forward=forward, per=per), "apertura")

    def cagr(value):
        return (value/price)**(1/years)-1

    def operating_path(model, i, external=False):
        name = ("Adverso","Central","Favorable","Extraordinario")[i]
        require(model["eligible"] and model["case"] == name and len(model["rows"]) == 5, "DTE · " + name)
        load = ((0,.1,.9,1.7,2.1),(.1,1.7,2.4,2.4,2.4),(.25,2.1,2.4,2.4,2.4),(.25,2.1,2.75,3.55,4.4))[i]
        tariff = (72,85,95,100)[i]
        granted = 474 * (.35,.60,.85,1)[i]
        sale_year = 2028 if i == 0 else 2027
        start = calibrated + (-.01,0,.005,.01)[i]
        end = (.20,.23,.245,.26)[i]
        rate = (.072,.062,.057,.057)[i]
        unit = price*(.85,1,1.10,1.15)[i]
        book = 12666 + 1600 - 1162 - initial*1.165
        debt, shares, prior = opening, initial, 16100
        dividends = []
        for j, r in enumerate(model["rows"]):
            year = 2027+j
            normal = 7330*1.03**(j+1) + granted*(1 if j else 10/12) + max(0,j-1)*300
            electric = normal + load[j]*8.76*.85*tariff
            gas = 2080*1.02**(j+1)
            other = 250 + (450 if year < sale_year else 0)
            trading = 16350-electric-gas-other if external and not j else 6000
            sales = electric + gas + other + trading
            work = .03*(sales-prior)
            prior = sales
            investment = (7400,8400,9200,9600,9600)[j] + (300,0,0,(0,500,1300,1600,2000)[j])[i]
            da = sales*(.125+.0025*j)
            issue = (1200,1000,1000,1600)[i]
            add = issue/unit if j else 3.7+(issue-forward)/unit
            average = shares + add/2
            shares += add
            old = min(opening*(1-.1*j), debt)
            interest = old*.0425 + (debt-old)*rate
            margin = start + (end-start)*j/4
            if external and not j:
                margin = (7.91*average/.90 + interest-225)/sales
            ebit = sales*margin
            net = .90*(ebit-interest+225)
            dividend = 4.98*1.05**j
            dividends.append(dividend)
            payout = dividend*average
            cfo = net + da - work
            fcff = ebit*.9 + da - investment - work
            sale = (2700,2750,2800,2800)[i] if year == sale_year else 0
            borrowing = investment + payout - cfo - issue - sale
            debt += borrowing
            book += net + issue - payout
            capital = debt - 2462 + book
            before = (debt-2462)/capital
            repair = debt-2462-.695*capital if before > .70 else 0
            debt -= repair
            book += repair
            shares += repair/unit
            borrowing -= repair
            require(0 < shares <= 400 and (debt-2462)/capital <= .70 and net > 0, "DTE · financiación")
            match(r, dict(year=year, gw=load[j], normal=normal, load=electric-normal, Electricidad=electric,
                          Gas=gas, Vantage=other, Trading=trading, sales=sales, mar=margin, ebit=ebit, da=da,
                          gross=sales*(.46+.0125*j), interest=interest, rate=rate, other=225, tax=net/9, net=net,
                          avg=average, eps=net/average, div=dividend, cashdiv=payout, ocf=cfo, inv=investment,
                          fcf=cfo-investment, wc=work, fcff=fcff, sale=sale, issue=issue+repair, add=add+repair/unit,
                          repair=repair, before=before, shares=shares, borrowing=borrowing, debt=debt, liquid=2500,
                          grossneed=borrowing+(3453,1987,1962,2504,0)[j], equity=book, lev=(debt-2462)/capital,
                          ffo=(net+da)/(debt-1231), guide=7.66*1.10**min(j,2)*1.09**max(0,j-2)), f"{name} {year}")
        multiple = per + (-2,0,2,4)[i]
        value = net*multiple/shares
        entry = value/1.15**years
        bridge = 33-debt-5
        def payouts(rate):
            return sum(d/(1+rate)**t for t,d in enumerate(dividends,1))
        require(dividends == model["divs"], "DTE · dividendos")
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
        require(len(rows) == span+6, "DTE · continuidad temporal")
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
            investment = .19*sales + max(0,1-j/3)*(b["inv"]-.19*b["sales"])
            da = .135*sales
            flow = .90*ebit + da - investment - work
            match(r, dict(year=2031+j, sales=sales, ebit=ebit, growth=sales/previous-1, inv=investment, wc=work,
                          da=da, nopat=.90*ebit, funds=flow, **levels), "flujos " + str(2031+j))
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
                require(result["price"] is None and result["cagr"] is None, "DTE · patrimonio no positivo")

    models, dcf = motor["models"], motor["scenariosDCF"]
    require(len(models) == len(dcf) == 4, "DTE · cuatro trayectorias")
    for i, model in enumerate(models):
        operating_path(model, i)
        verify_exit(model, dcf[i], 5, .07344)
    panel = motor["extras"]["panel"]
    operating_path(panel, 1, external=True)
    for k in ("sinCapital","sinDeuda","sinVenta","sinApoyo","sinPlan","sinMargen","retirada"):
        case = motor["extras"][k]
        require(not case["eligible"] and case["px"] is None, "DTE · suspensión " + k)
    scenarios = proof["scenarios"]
    for key, n, cost in (("ref",5,.07344),("short",2,.07344),("long",8,.07344),
                         ("external",5,.07344),("discountDown",5,.07094),("discountUp",5,.07594)):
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
    require(dist.is_dir() and dist != ROOT and (dist/"data").is_dir(), "DTE · destino")
    doc = read(EDITION/"entrega.json")
    receipt = EDITION/"validacion.json"
    seal = read(receipt)
    report = dict(doc["report"], publication_gate="approved")
    row, links = doc["record"], doc["downloads"]
    require(report["ticker"] == row["ticker"] == "DTE" and report["version"] == seal["version"] == VERSION
            and report["html_sha256"] == seal["web"]
            and sha(receipt) == read(ROOT/"docs/G05_EDITIONS.json")["DTE"]["sha256"], "DTE · edición")
    require(seal["files"] == {f:sha(EDITION/f) for f in ("index.html","calculos.json","entrega.json")},
            "DTE · expediente modificado")
    require(links["sheets"]["mime"] == "application/vnd.google-apps.spreadsheet"
            and links["sheets"]["gid"] == 226671723 and links["pdf"]["bytes"] == 7059688
            and links["pdf"]["id"] == "14O2i--B195o-VWqkFlOz15tbt8laoTFP"
            and links["sheets"]["id"] == "1rjxtNWKmmj8QE5EUpD66zHYn0rXtiti1uXUjknp_12c", "DTE · destinos")
    web = (EDITION/"index.html").read_text()
    check_evidence("DTE", web, seal, row, links["pdf"], dist)
    thesis_archive.verify("DTE", web, seal)
    motor = read(EDITION/"calculos.json")
    require(fingerprint(motor["growth"]) == seal["growth_sha256"], "DTE · registro de crecimiento")
    verify_model(motor, row)
    folder = dist / "reports/DTE"
    folder.mkdir(parents=True, exist_ok=False)
    for name in (*seal["files"], "validacion.json"):
        content = (EDITION/name).read_text()
        content = content.replace("https://docs.google.com/spreadsheets/d/"+links["sheets"]["id"]+"/edit","")
        content = content.replace("https://drive.google.com/file/d/"+links["pdf"]["id"]+"/view","")
        require(not re.search(r"(?:drive|docs)\.google\.com|file:/{2}|/Users/|/private/tmp/|\.xlsx|"
                              r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|access_token|data:application/", content, re.I),
                "DTE · referencia privada en " + name)
        if name in ("index.html", "calculos.json", "validacion.json"):
            shutil.copyfile(EDITION/name, folder/name)
            require(sha(folder/name) == sha(EDITION/name), "DTE · copia " + name)
    thesis_growth.check_growth(receipt, "DTE", dist, seal, row)
    thesis_sector.edition(ROOT, "DTE", receipt, folder, web, row)
    require(not any(r["ticker"] == "DTE" for r in read(dist/"data/provisional-thesis-reports.json")["reports"]),
            "DTE · edición provisional duplicada")
    for name, key in (("public-theses","records"), ("thesis-reports","reports")):
        path = dist/"data"/(name+".json")
        payload = read(path)
        matches = [r for r in payload[key] if r["ticker"] == "DTE"]
        others = [r for r in payload[key] if r["ticker"] != "DTE"]
        if key == "records":
            require(len(matches) == 1 and fingerprint(matches[0]) == seal["previous_record"]
                    == "c3a24700ef8f0ddff616582a560091d5118d882b0b4110d96cf7566a18c21947",
                    "DTE · se ha modificado la ficha histórica del 23 de septiembre")
            payload[key] = [row if r["ticker"] == "DTE" else r for r in payload[key]]
        else:
            require(not matches, "DTE · informe duplicado")
            payload[key].append(report)
        payload["published_as_of"] = max(payload["published_as_of"], report["document_date"])
        path.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",",":"))+"\n")
        require(others == [r for r in read(path)[key] if r["ticker"] != "DTE"], "DTE · otros emisores")
    module = dist/"src/thesis-report.mjs"
    src = module.read_text()
    legacy = [line for line in src.splitlines() if line.startswith(' "DTE":')]
    require(len(legacy) == 1 and '1CMPaOMHoLXAEA7wiKnRvlWzdxEAOJ9rD' in legacy[0]
            and '"bytes":13700' in legacy[0], "DTE · destino histórico ambiguo")
    module.write_text(src.replace(legacy[0], ' "DTE":'+json.dumps(links,separators=(",",":"))+','))
    for parent, dependency in (("src/site.mjs",module), ("index.html",dist/"src/site.mjs")):
        path = dist/parent
        text, count = re.subn(re.escape(dependency.name)+r"\?v=[0-9a-f]{12}",
                              dependency.name+"?v="+sha(dependency)[:12], path.read_text())
        require(count == 1, "DTE · versiones del lector")
        path.write_text(text)
    subprocess.run(["node","--input-type=module","-e", r"""
import assert from "node:assert/strict";
import fs from "node:fs";
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv} from "./src/public-theses.mjs";
import {verifyFullReports,verifyProvisionalReports,renderThesisDownloads,THESIS_DOWNLOADS,partitionThesisResearch} from "./src/thesis-report.mjs";
const read=name=>JSON.parse(fs.readFileSync("data/"+name+".json","utf8"));
const cat=read("public-theses");
verifyPublicTheses(cat);
const map=new Map(cat.records.map(r=>[r.ticker,r])), r=map.get("DTE");
const full=verifyFullReports(read("thesis-reports"),new Set(map.keys()),map.get("HIMS")?.reviewedHimsEdition);
assert.equal(full.get("DTE").version,"DTE · 2026-12-31 · 9.4.7");
assert.equal(partitionThesisResearch(full.get("DTE")).length,13);
assert(!verifyProvisionalReports(read("provisional-thesis-reports"),cat.records,full).has("DTE"));
const tab=publicThesisTableRows([{issuer:r}],map,new Map(),null,new Map(),new Map(),{standaloneArchives:true});
const links=renderThesisDownloads("DTE");
for(const ref of Object.values(THESIS_DOWNLOADS.DTE)) assert(tab.includes(ref.id)&&links.includes(ref.id));
for(const value of ["./reports/DTE/index.html", "#sub-9-10-1","#sub-10-4","#report-documents",
                    "134,20","158,97","79,04","-13,98","3,45","10,73","Solo estrés","31/12/2026"])
 assert(tab.includes(value),value);
assert(!tab.includes("provisional")&&!tab.includes("1CMPaOMHoLXAEA7wiKnRvlWzdxEAOJ9rD"));
const [header,line]=publicThesisCsv([{issuer:r}],map,new Map());
for(const [field,key] of Object.entries({
 precio_referencia_estudio:"referencePrice",bear_2031_cagr:"bearCagr",central_2031_cagr:"baseCagr",
 bull_2031_cagr:"bullCagr",precio_15pct:"priceFor15",
 objetivo_central_2031:"baseTarget"
}))assert.equal(line[header.indexOf(field)],r[key],field);
assert.equal(header.length,29);
assert(tab.includes("range=A4:Q7")&&tab.includes("PREVISIÓN SUSPENDIDA"));
assert(!tab.includes("286,05")&&!tab.includes("16,34 %"));
for(const k of ["objetivo_exito_extraordinario","cagr_exito_extraordinario"])assert.equal(line[header.indexOf(k)],"N/D");
assert(line[header.indexOf("motivo_exito_extraordinario")].includes("prueba de estrés"));
const [mixed,dte,other]=publicThesisCsv([{issuer:r},{issuer:map.get("NVDA")}],map,new Map());
assert.equal(dte[mixed.indexOf("fecha_objetivo")],"2031-12-31");
assert.equal(other[mixed.indexOf("fecha_objetivo")],map.get("NVDA").targetDate);
assert.equal(dte[mixed.indexOf("central_cagr")],r.baseCagr);
assert.equal(other[mixed.indexOf("objetivo_central")],map.get("NVDA").baseTarget);
"""], cwd=dist, check=True)
    print("DTE · 9.4.7 · cuatro trayectorias, ficha, CSV, lector, archivo y descargas privadas verificados.")


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve())
