"""Install only the reviewed Moog Inc. edition and reconcile the public price table."""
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

EDITION = ROOT / "research/mog-a/2026-12-31"
VERSION = "MOG.A · 2026-12-31 · 9.4.7"


def match(actual, expected, context):
    for key, value in expected.items():
        found = actual.get(key)
        require(type(found) in (int, float) and math.isclose(found, value, rel_tol=1e-10, abs_tol=1e-7),
                f"MOG.A · {context} · {key}: {found} != {value}")


def verify_model(motor, row):
    """Check all four cases, the guidance and external cases and the exit methodology."""
    sector = motor["sector"]
    plan = sector["plan"]
    rule, proof = plan["methodReview"], sector["methodResult"]
    record, inputs = motor["record"], motor["inputs"]
    spec = inputs["initial"]
    require(rule["selected"] == proof["selected"] == "dcf" and motor["growth"]["forecast"] is None
            and "suspendida" in row["valuationStatus"].lower(), "MOG.A · método y previsión")
    require(row["extraordinaryStatus"] == "not_applicable" and not any(
            key in row or record[key] is not None for key in ("extraordinaryTarget", "extraordinaryCagr")),
            "MOG.A · la prueba de estrés no es un objetivo")
    require(row["referenceDate"] == row["studyDate"] == "2026-12-31" and row["referencePrice"] == 331.14
            and row["targetDate"] == "2031-09-27" and row["currency"] == "USD"
            and row["market"] == "NYSE" and row["ticker"] == "MOG.A", "MOG.A · corte y mercado")
    for field in ("referenceDate", "studyDate", "referencePrice", "targetDate", "currency", "ticker", "market"):
        require(record[field] == row[field], "MOG.A · " + field)
    years = (date.fromisoformat(row["targetDate"]) - date.fromisoformat(row["referenceDate"])).days / 365.25
    observed = {(o["source"], o["metric"]): o["value"] for o in rule["observations"] if o["period"] == "2027"}
    require(observed == {("SA","sales"):4960, ("SA","eps"):13.33, ("SA","fcf"):239.7, ("E31","eps"):13.30},
            "MOG.A · control externo")
    labels = ("Espacio", "Militar", "Civil", "Industrial")
    require(tuple(plan["businesses"]) == labels and len(motor["models"]) == len(motor["scenariosDCF"]) == 4,
            "MOG.A · negocios y escenarios")
    price = row["referencePrice"]
    gross = 37.399 + 832 + 192.177
    initial = 28.687715 + 4.623728 - 1.004976 - .826170 + .376914
    cost = .90 * (.0521 + .045) + .10 * .059 * .76
    match(inputs, dict(price=price, years=years, startDebt=gross), "apertura")
    match(spec, dict(initial=initial, pension=51.512+33.065+1.386, div=1.2), "derechos")
    require(spec["guide"] == [1525,1000,1270,1155], "MOG.A · guía por división")

    def cagr(value):
        return (value/price)**(1/years)-1

    def operating_path(model, i, variant=""):
        name = ("Adverso","Central","Favorable","Extraordinario")[i]
        require(model["eligible"] and model["case"] == name and len(model["rows"]) == 5, "MOG.A · " + name)
        debt, cash, shares, used = gross, 75.609, initial, 0
        units = spec["base"]
        first = (765-139)/4950 + spec["m0"][i]
        for j, r in enumerate(model["rows"]):
            prev = sum(units)
            if j:
                rates = [x[j-1]+spec["move"][i][j-1] for x in spec["path"]]
                units = [v*(1+rate) for v, rate in zip(units, rates)]
            else:
                units = [x*y for x,y in zip(spec["guide"], spec["fy27"][i])]
            if variant == "panel" and j < 2:
                units = [v/sum(units)*(4960,5350)[j] for v in units]
            sales = sum(units)
            shares *= 1 + spec["alpha"][i]
            margin = first + (spec["margin"][i]-first)*j/4
            interest = debt*.059 if j else 67
            ebit = sales*margin
            if variant == "panel" and j < 2:
                ebit = shares*(13.33,15.06)[j]/.76+interest
            net = (ebit-interest)*.76
            da = sales*(0,.030,.031,.032,.032)[j] if j else 139
            leased = sales*.005 if j else 30
            capex = sales*((0,.048,.045,.043,.041)[j]+spec["extraCap"][i]) if j else 360
            working = (sales-prev)*spec["wc"][i] if j else (max(sales-prev,0)*.15 if not i else 0)
            cfo = net + da - working
            if variant and not j:
                cfo = capex + {"plan":250,"panel":239.70}[variant]
            fcf = cfo - capex
            fcff = fcf + .76*interest - leased
            principal = (37.399+4.688,7.25,10.937,9.375,299.750)[j]+(25.528,25,25,21,17)[j]
            settlement = 125 if j == 1 else 0
            cash += fcf - shares*1.20 - principal - settlement
            draw = max(0,75.609-cash)
            used += draw
            cash += draw
            debt += draw+leased-principal
            lev, cover = (debt-cash)/(ebit+da), (ebit+da)/interest
            require(r["ok"] and used <= 1040 and net > 0 and lev <= 4 and cover >= 3, "MOG.A · financiación")
            match(r, dict(year=2027+j, **dict(zip(labels,units)), sales=sales, growth=sales/prev-1,
                          mar=ebit/sales, ebit=ebit, da=da, interest=interest, tax=(ebit-interest)*.24,
                          ni=net, eps=net/shares, nopat=ebit*.76, inv=capex+leased, wc=working,
                          other=cfo-net-da+working, cfo=cfo, fcf=fcf, fcff=fcff, share=shares,
                          div=1.2, payout=shares*1.2, principal=principal, credit=draw, used=used,
                          lease=leased, cashcap=capex, cash=cash, debt=debt, net=debt-cash, rpa=settlement,
                          lev=lev, cov=cover), f"{name} {2027+j}")
        bridge = cash-debt-spec["pension"]
        match(model, dict(bridge=bridge, shares=shares, wcrate=spec["wc"][i], taxrate=.24), name)
        return units, rates, ebit, bridge, shares

    def discounted(units, rates, margin, investment, working, fade=5, discount=cost, detail=None):
        # Three years at the observed exit growth rate, followed by convergence to 2.5%.
        flows = []
        for j in range(3+fade+1):
            prev = sum(units)
            blend = max(0,(j-2)/(fade+1))
            units = [v*(1+rate*(1-blend)+.025*blend) for v,rate in zip(units,rates)]
            sales = sum(units)
            flow = sales*(margin*.76-investment) - working*(sales-prev)
            flows.append(flow)
            if detail is not None:
                match(detail[5+j], dict(year=2032+j, sales=sales, ebit=sales*margin, funds=flow,
                                        **dict(zip(labels,units))), "continuidad")
        finite = sum(x/(1+discount)**j for j,x in enumerate(flows[:-1],1))
        tail = flows[-1]/(discount-.025)/(1+discount)**(3+fade)
        return finite+tail, finite

    def verify_exit(model, i, path, scenario, fade=5, discount=cost, baseline=True):
        units, rates, ebit, bridge, shares = path
        require(len(scenario["rows"]) == 9+fade, "MOG.A · horizonte de flujos")
        ev, finite = discounted(units, rates, spec["margin"][i], .014+spec["extraCap"][i],
                                spec["wc"][i], fade, discount, scenario["rows"])
        px = (ev+bridge)/shares
        match(scenario, dict(r=discount, transition=fade, bridge=bridge, shares=shares,
                             weight=1-finite/ev, sales=sum(units), ebit=ebit), "descuento")
        match(scenario["methods"]["flujos"], dict(ev=ev, price=px, mult=ev/ebit, cagr=cagr(px)), "flujos")
        if baseline:
            dividends = [.90,1.20,1.20,1.20,1.20]
            require(len(model["divs"]) == 5 and all(math.isclose(a,b) for a,b in zip(model["divs"],dividends)),
                    "MOG.A · calendario del dividendo")
            def present(rate):
                return px/(1+rate)**years + sum(d/(1+rate)**(years-4+j) for j,d in enumerate(dividends))
            match({"pv":present(model["irr"])}, {"pv":price}, "TIR")
            match(model, dict(ev=ev, eq=ev+bridge, px=px, weight=1-finite/ev, cagr=cagr(px),
                              entry=px/1.15**years, entryDiv=present(.15), mult=ev/ebit), model["case"])
        return ev, px

    paths = []
    for i, model in enumerate(motor["models"]):
        paths.append(operating_path(model, i))
        _, px = verify_exit(model, i, paths[-1], motor["scenariosDCF"][i])
        if i < 3:
            label = ("bear","base","bull")[i]
            expected = {label+"Target":px, label+"Cagr":100*cagr(px)}
            if i == 1:
                expected["priceFor15"] = px/1.15**years
            for values in (record, row):
                match(values, expected, label)
    external = motor["extras"]["panel"]
    panel = operating_path(external, 1, "panel")
    planned = motor["extras"]["plan"]
    plan_path = operating_path(planned, 1, "plan")
    ev, _ = discounted(*plan_path[:2], .14, .014, .23)
    match(planned, {"px":(ev+plan_path[3])/plan_path[4]}, "guía de caja")
    for key, n, rate in (("ref",5,cost), ("short",2,cost), ("long",8,cost),
                         ("external",5,cost), ("discountDown",5,cost-.01), ("discountUp",5,cost+.01)):
        is_panel = key == "external"
        _, px = verify_exit(external if is_panel else motor["models"][1], 1, panel if is_panel else paths[1],
                            proof["scenarios"][key], n, rate, key in ("ref","external"))
        if is_panel:
            match(proof, {"externalPrice":px}, "contraste externo")
    units, rates, ebit, bridge, shares = paths[1]
    group = plan["valuation"]["groups"]["Equipos"]
    def normalized(growth):
        return discounted([1/.14], [growth], .14, .014, .23)
    initial_multiple, _ = normalized(.055)
    benchmark, finite = normalized(.05)
    sector_multiple = group["historyMedian"]*benchmark/initial_multiple
    premium = sum(v*normalized(rate)[1] for v,rate in zip(units,rates))/(sum(units)*finite)
    reference = motor["models"][1]["ev"]
    for key, value in (("dcf",reference), ("market",sector_multiple*premium*ebit),
                       ("additive",reference+(sector_multiple-benchmark)*ebit)):
        px = (value+bridge)/shares
        match(proof["methods"][key], dict(price=px, multiple=value/ebit, cagr=cagr(px),
                                          entry15=px/1.15**years, shares=shares), key)
    require(len(motor["trailing"]) == 22, "MOG.A · serie")
    for obs in motor["trailing"]:
        match(obs, dict(ev=obs["mc"]+obs["net"], price=obs["mc"]/obs["shares"]), "serie")


def install(dist):
    require(dist.is_dir() and dist != ROOT and (dist/"data").is_dir(), "MOG.A · destino")
    doc = read(EDITION/"entrega.json")
    receipt = EDITION/"validacion.json"
    seal = read(receipt)
    report = dict(doc["report"], publication_gate="approved")
    row, links = doc["record"], doc["downloads"]
    require(report["ticker"] == row["ticker"] == "MOG.A" and report["version"] == seal["version"] == VERSION
            and report["html_sha256"] == seal["web"]
            and sha(receipt) == read(ROOT/"docs/G05_EDITIONS.json")["MOG.A"]["sha256"], "MOG.A · edición")
    require(seal["files"] == {f:sha(EDITION/f) for f in ("index.html","calculos.json","entrega.json")},
            "MOG.A · expediente modificado")
    require(links["sheets"]["mime"] == "application/vnd.google-apps.spreadsheet"
            and links["sheets"]["gid"] == 226671723 and links["pdf"]["bytes"] == 7236146
            and links["pdf"]["id"] == "1Axt3VdHzbTnbV9T-EtryRNJGnzFrhdRg"
            and links["sheets"]["id"] == "17u-4gcHA5ZyR6FQTa-qDhKsxK9Q15ZgJAGsdCxlRB8k", "MOG.A · destinos")
    web = (EDITION/"index.html").read_text()
    check_evidence("MOG.A", web, seal, row, links["pdf"], dist)
    thesis_archive.verify("MOG.A", web, seal)
    motor = read(EDITION/"calculos.json")
    require(fingerprint(motor["growth"]) == seal["growth_sha256"], "MOG.A · registro de crecimiento")
    verify_model(motor, row)
    folder = dist / "reports/MOG.A"
    folder.mkdir(parents=True, exist_ok=False)
    for name in (*seal["files"], "validacion.json"):
        content = (EDITION/name).read_text()
        content = content.replace("https://docs.google.com/spreadsheets/d/"+links["sheets"]["id"]+"/edit","")
        content = content.replace("https://drive.google.com/file/d/"+links["pdf"]["id"]+"/view","")
        require(not re.search(r"(?:drive|docs)\.google\.com|file:/{2}|/Users/|/private/tmp/|\.xlsx|"
                              r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|access_token|data:application/", content, re.I),
                "MOG.A · referencia privada en " + name)
        if name in ("index.html", "calculos.json", "validacion.json"):
            shutil.copyfile(EDITION/name, folder/name)
            require(sha(folder/name) == sha(EDITION/name), "MOG.A · copia " + name)
    thesis_growth.check_growth(receipt, "MOG.A", dist, seal, row)
    thesis_sector.edition(ROOT, "MOG.A", receipt, folder, web, row)
    require(not any(r["ticker"] == "MOG.A" for r in read(dist/"data/provisional-thesis-reports.json")["reports"]),
            "MOG.A · edición provisional duplicada")
    for name, key in (("public-theses","records"), ("thesis-reports","reports")):
        path = dist/"data"/(name+".json")
        payload = read(path)
        matches = [r for r in payload[key] if r["ticker"] == "MOG.A"]
        others = [r for r in payload[key] if r["ticker"] != "MOG.A"]
        if key == "records":
            require(len(matches) == 1 and fingerprint(matches[0]) == seal["previous_record"]
                    == "7c01a8e3e78a9741be91f32b72f7b9ab576a23324d7230f62ea8dffed54d8d50",
                    "MOG.A · se ha modificado la ficha histórica del 8 de octubre")
            payload[key] = [row if r["ticker"] == "MOG.A" else r for r in payload[key]]
        else:
            require(not matches, "MOG.A · informe duplicado")
            payload[key].append(report)
        payload["published_as_of"] = max(payload["published_as_of"], report["document_date"])
        path.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",",":"))+"\n")
        require(others == [r for r in read(path)[key] if r["ticker"] != "MOG.A"], "MOG.A · otros emisores")
    module = dist/"src/thesis-report.mjs"
    src = module.read_text()
    legacy = [line for line in src.splitlines() if line.startswith(' "MOG.A":')]
    require(len(legacy) == 1 and '19bFDzPjK7027gSFIuxLB-SEHTYeiPkqL' in legacy[0]
            and '"bytes":5409' in legacy[0], "MOG.A · destino histórico ambiguo")
    module.write_text(src.replace(legacy[0], ' "MOG.A":'+json.dumps(links,separators=(",",":"))+','))
    for parent, dependency in (("src/site.mjs",module), ("index.html",dist/"src/site.mjs")):
        path = dist/parent
        text, count = re.subn(re.escape(dependency.name)+r"\?v=[0-9a-f]{12}",
                              dependency.name+"?v="+sha(dependency)[:12], path.read_text())
        require(count == 1, "MOG.A · versiones del lector")
        path.write_text(text)
    subprocess.run(["node","--input-type=module","-e", r"""
import assert from "node:assert/strict";
import fs from "node:fs";
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv} from "./src/public-theses.mjs";
import {verifyFullReports,verifyProvisionalReports,renderThesisDownloads,THESIS_DOWNLOADS,partitionThesisResearch} from "./src/thesis-report.mjs";
const read=name=>JSON.parse(fs.readFileSync("data/"+name+".json","utf8"));
const cat=read("public-theses");
verifyPublicTheses(cat);
const map=new Map(cat.records.map(r=>[r.ticker,r])), r=map.get("MOG.A");
const full=verifyFullReports(read("thesis-reports"),new Set(map.keys()),map.get("HIMS")?.reviewedHimsEdition);
assert.equal(full.get("MOG.A").version,"MOG.A · 2026-12-31 · 9.4.7");
assert.equal(partitionThesisResearch(full.get("MOG.A")).length,13);
assert(!verifyProvisionalReports(read("provisional-thesis-reports"),cat.records,full).has("MOG.A"));
const tab=publicThesisTableRows([{issuer:r}],map,new Map(),null,new Map(),new Map(),{standaloneArchives:true});
const links=renderThesisDownloads("MOG.A");
for(const ref of Object.values(THESIS_DOWNLOADS["MOG.A"])) assert(tab.includes(ref.id)&&links.includes(ref.id));
for(const value of ["./reports/MOG.A/index.html", "#sub-9-10-1","#sub-10-4","#report-documents",
                    "331,14","312,32","161,04","-19,06","-1,23","6,16","Solo estrés","31/12/2026","27/09/2031"])
 assert(tab.includes(value),value);
assert(!tab.includes("provisional")&&!tab.includes("19bFDzPjK7027gSFIuxLB-SEHTYeiPkqL"));
const [header,line]=publicThesisCsv([{issuer:r}],map,new Map());
for(const [field,key] of Object.entries({
 precio_referencia_estudio:"referencePrice",bear_2031_cagr:"bearCagr",central_2031_cagr:"baseCagr",
 bull_2031_cagr:"bullCagr",precio_15pct:"priceFor15",
 objetivo_central_2031:"baseTarget"
}))assert.equal(line[header.indexOf(field)],r[key],field);
assert.equal(header.length,29);
assert(tab.includes("range=A4:R7")&&tab.includes("PREVISIÓN SUSPENDIDA"));
assert(!tab.includes("343,91")&&!tab.includes("PENDIENTE INVESTIGACIÓN"));
for(const k of ["objetivo_exito_extraordinario","cagr_exito_extraordinario"])assert.equal(line[header.indexOf(k)],"N/D");
assert(line[header.indexOf("motivo_exito_extraordinario")].includes("prueba de estrés"));
const [mixed,moog,other]=publicThesisCsv([{issuer:r},{issuer:map.get("NVDA")}],map,new Map());
assert.equal(moog[mixed.indexOf("fecha_objetivo")],"2031-09-27");
assert.equal(other[mixed.indexOf("fecha_objetivo")],map.get("NVDA").targetDate);
assert.equal(moog[mixed.indexOf("central_cagr")],r.baseCagr);
assert.equal(other[mixed.indexOf("objetivo_central")],map.get("NVDA").baseTarget);
"""], cwd=dist, check=True)
    print("MOG.A · 9.4.7 · cuatro trayectorias, ficha, CSV, lector, archivo y descargas privadas verificados.")


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve())
