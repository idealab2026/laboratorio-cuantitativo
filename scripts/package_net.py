"""Install only the reviewed Cloudflare edition and reconcile the public price table."""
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

EDITION = ROOT / "research/net/2026-12-28"
VERSION = "NET · 2026-12-28 · 9.4.7"


def verify_model(motor, row):
    close, price = row["referenceDate"], row["referencePrice"]
    years = (date.fromisoformat(row["targetDate"]) - date.fromisoformat(close)).days / 365.25

    def same(a, b):
        return math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-8)

    require(close == "2026-12-24" and price == 396.92 and row["targetDate"] == "2031-12-31"
            and same(motor["years"], years), "NET · cierre y horizonte")
    cases = {"Bajista": "bear", "Central": "base", "Alcista": "bull", "Extraordinario": "extraordinary"}
    require([c["name"] for c in motor["cases"]] == list(cases) and len(motor["ops"]) == 4, "NET · escenarios")
    groups = motor["sector"]["plan"]["valuation"]["groups"]
    for i, case in enumerate(motor["cases"]):
        key = cases[case["name"]]
        label = ("low", "central", "high", "high")[i]
        nrr, adds, adjusted, sbc, capex, acceptance, first, cost, dilution = motor["ops"][i]
        rows, quarters = case["rows"], case["qtr"]
        require([p["year"] for p in rows] == list(range(2027,2032)) and len(quarters) == 21
                and case["key"] == label and case["status"] == "condicionado", "NET · trayectoria " + key)
        core, shares, debt, cpu = 2993.5, 358.24*1.005, 4500, 0
        # The September balance already includes the first nine months. Pay half of the equipment in 2026.
        cash = 5128.693 + (492.5-306.292) - (core-2118.329)*.10 - 1150
        require(same(case["opening"], cash) and same(quarters[0]["cash"], cash), "NET · apertura " + key)
        for j,p in enumerate(rows):
            old, prior_cpu = core, cpu
            core *= (nrr[j]+adds[j])/100
            cpu = 7900/7*(first if j == 0 else acceptance)
            sales = core + cpu
            margin = (adjusted[j]-sbc[j])/100 - .01
            depreciation = 2300/7 * (first if j == 0 else 1)
            ebit = core*margin + cpu*(1-cost) - depreciation
            wc = -.04*(core-old) + (cpu-prior_cpu)*45/365
            investment = core*capex[j]/100 + (0 if j else 1150)
            fcff = ebit - max(0, ebit)*.23 + core*.09 + depreciation - investment - wc
            require(same(core,p["red"]) and same(cpu,p["cpu"]) and same(sales,p["sales"])
                    and same(margin,p["coreM"]) and same(ebit,p["op"]) and same(fcff,p["fcff"])
                    and same(cash,p["open"]), "NET · actividad y flujo " + key)
            maturity = (0,0,0,2000,2500)[j]
            stock = core*sbc[j]/100
            require(same(p["capex"],investment) and same(p["wc"],wc) and same(p["sbc"],stock)
                    and same(p["fcf"],fcff+stock) and same(p["principal"],maturity),
                    "NET · inversión y flujo de caja " + key)
            period = quarters[4*j+1:4*j+5]
            # Test the balance immediately after each maturity, before the quarter's operating inflows.
            for k, q in enumerate(period):
                due = maturity if (p["year"],k) in ((2030,1),(2031,2)) else 0
                payment = (460,460,230,0)[k] if j == 0 else 0
                cash -= due
                require(same(q["prior"],cash) and same(q["debt"],due) and same(q["capCPU"],payment)
                        and q["q"] == f"{k+1}T{27+j}", "NET · vencimiento trimestral " + key)
                cash += (fcff+stock+(1150 if j == 0 else 0))/4-payment
                if j == 0:
                    last_weight = .8625/1.45 if i == 1 else min(1,acceptance/(4*first))
                    weight = (0,0,1-last_weight,last_weight)[k]
                    cash += cpu*(1-cost-45/365)*(weight-.25)
                require(same(q["cash"],cash), "NET · saldo trimestral " + key)
            debt -= maturity
            shares *= 1 + dilution
            require(same(sum(q["debt"] for q in period),maturity) and same(period[-1]["cash"],cash)
                    and same(p["cash"],cash) and same(p["debt"],debt) and same(p["shares"],shares),
                    "NET · caja, deuda y dilución " + key)
        floor = min(min(q.get("prior",q["cash"]),q["cash"]) for q in quarters)
        require(floor > 0 and same(floor,case["mincash"]) and same(case["bridge"],cash-debt),
                "NET · continuidad financiera " + key)

        def contract(rate):
            # The last partial year completes the contracted volume. No renewal is assumed.
            profit = 7900/7*(1-cost)
            flow = profit - max(0,profit-2300/7)*.23
            return sum(flow*a/(1+rate)**t for t,a in enumerate((acceptance, acceptance, acceptance-first),1)) + cpu*45/365/(1+rate)**3

        def equity(value, target, total):
            extra = sum(n*max(0,target-limit)/target for n,limit in ((8.0752,469.73),(5.03075,854.12)))
            return same(total,shares+extra) and same(target,(value+cash-debt)/total)

        sector = groups["red"]["cases"][label]
        multiple = sector["multiple"]*margin/sector["margin"]
        residual = contract(groups["cpu"]["cases"][label]["cost"])
        ev = multiple*core+residual
        px = case["px"]
        annual = (px/price)**(1/years)-1
        require(same(multiple,case["mc"]) and same(residual,case["vcpu"]) and same(ev,case["ev"])
                and same(ev/sales,case["mu"]) and equity(ev,px,case["final"]) and same(px,row[key+"Target"])
                and same(annual,case["cagr"]) and same(annual*100,row[key+"Cagr"])
                and same((px/price)**.2-1,case["c5"]) and same(px/1.15**years,case["entry"]),
                "NET · precio y rentabilidad " + key)
        rate, growth, ronic = case["w"], case["g"], case["ro"]
        discounted = 0
        for t in range(1,8):
            g = p["redg"]+(growth-p["redg"])*t/7
            core *= 1+g
            nopat = core*margin*.77
            discounted += nopat*(1-g/ronic)/(1+rate)**t
        terminal = nopat*(1+growth)*(1-growth/ronic)/(rate-growth)
        dcf = discounted + terminal/(1+rate)**7 + contract(rate)
        require(same(terminal,case["tv"]) and same(dcf,case["dcfev"])
                and equity(dcf,case["dcf"],case["sdcf"]), "NET · contraste por flujos " + key)
    require(same(row["priceFor15"], row["baseTarget"]/1.15**years), "NET · umbral")


def install(dist):
    require(dist.is_dir() and dist != ROOT and (dist/"data").is_dir(), "NET · destino")
    doc = read(EDITION/"entrega.json")
    receipt = EDITION/"validacion.json"
    seal = read(receipt)
    report = dict(doc["report"], publication_gate="approved")
    row, links = doc["record"], doc["downloads"]
    require(report["ticker"] == row["ticker"] == "NET" and report["version"] == seal["version"] == VERSION
            and report["html_sha256"] == seal["web"]
            and sha(receipt) == read(ROOT/"docs/G05_EDITIONS.json")["NET"]["sha256"], "NET · edición")
    require(seal["files"] == {f:sha(EDITION/f) for f in ("index.html","calculos.json","entrega.json")},
            "NET · expediente modificado")
    require(links["sheets"]["mime"] == "application/vnd.google-apps.spreadsheet"
            and links["sheets"]["gid"] == 226671723 and links["pdf"]["bytes"] == 6775969, "NET · destinos")
    web = (EDITION/"index.html").read_text()
    check_evidence("NET", web, seal, row, links["pdf"], dist)
    thesis_archive.verify("NET", web, seal)
    motor = read(EDITION/"calculos.json")
    require(fingerprint(motor["growth"]) == seal["growth_sha256"], "NET · registro de crecimiento")
    verify_model(motor, row)
    folder = dist / "reports/NET"
    folder.mkdir(parents=True, exist_ok=False)
    for name in (*seal["files"], "validacion.json"):
        content = (EDITION/name).read_text()
        content = content.replace("https://docs.google.com/spreadsheets/d/"+links["sheets"]["id"]+"/edit","")
        content = content.replace("https://drive.google.com/file/d/"+links["pdf"]["id"]+"/view","")
        require(not re.search(r"(?:drive|docs)\.google\.com|file:/{2}|/Users/|/private/tmp/|\.xlsx|"
                              r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|access_token|data:application/", content, re.I),
                "NET · referencia privada en " + name)
        if name in ("index.html", "calculos.json", "validacion.json"):
            shutil.copyfile(EDITION/name, folder/name)
            require(sha(folder/name) == sha(EDITION/name), "NET · copia " + name)
    thesis_growth.check_growth(receipt, "NET", dist, seal, row)
    thesis_sector.edition(ROOT, "NET", receipt, folder, web, row)
    require(not any(r["ticker"] == "NET" for r in read(dist/"data/provisional-thesis-reports.json")["reports"]),
            "NET · edición provisional duplicada")
    for name, key in (("public-theses","records"), ("thesis-reports","reports")):
        path = dist/"data"/(name+".json")
        payload = read(path)
        matches = [r for r in payload[key] if r["ticker"] == "NET"]
        others = [r for r in payload[key] if r["ticker"] != "NET"]
        if key == "records":
            require(len(matches) == 1 and fingerprint(matches[0]) == seal["previous_record"]
                    == "00c0ac6af0fce1c412abc4dc0e0953e5f8ec3af9501134f2f13dba654923f66f",
                    "NET · se ha modificado la ficha histórica del 7 de octubre")
            payload[key] = [row if r["ticker"] == "NET" else r for r in payload[key]]
        else:
            require(not matches, "NET · informe duplicado")
            payload[key].append(report)
        payload["published_as_of"] = max(payload["published_as_of"], report["document_date"])
        path.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",",":"))+"\n")
        require(others == [r for r in read(path)[key] if r["ticker"] != "NET"], "NET · otros emisores")
    module = dist/"src/thesis-report.mjs"
    src = module.read_text()
    legacy = [line for line in src.splitlines() if line.startswith(' "NET":')]
    require(len(legacy) == 1 and '1R_OD4F5FWRoEmVx8xlmbSHQz1tsv9iDK' in legacy[0]
            and '"bytes":25845' in legacy[0], "NET · destino histórico ambiguo")
    module.write_text(src.replace(legacy[0], ' "NET":'+json.dumps(links,separators=(",",":"))+','))
    for parent, dependency in (("src/site.mjs",module), ("index.html",dist/"src/site.mjs")):
        path = dist/parent
        text, count = re.subn(re.escape(dependency.name)+r"\?v=[0-9a-f]{12}",
                              dependency.name+"?v="+sha(dependency)[:12], path.read_text())
        require(count == 1, "NET · versiones del lector")
        path.write_text(text)
    subprocess.run(["node","--input-type=module","-e", r"""
import assert from "node:assert/strict";
import fs from "node:fs";
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv} from "./src/public-theses.mjs";
import {verifyFullReports,verifyProvisionalReports,renderThesisDownloads,THESIS_DOWNLOADS,partitionThesisResearch} from "./src/thesis-report.mjs";
const read=name=>JSON.parse(fs.readFileSync("data/"+name+".json","utf8"));
const cat=read("public-theses");
verifyPublicTheses(cat);
const map=new Map(cat.records.map(r=>[r.ticker,r])), r=map.get("NET");
const full=verifyFullReports(read("thesis-reports"),new Set(map.keys()),map.get("HIMS")?.reviewedHimsEdition);
assert.equal(full.get("NET").version,"NET · 2026-12-28 · 9.4.7");
assert.equal(partitionThesisResearch(full.get("NET")).length,13);
assert(!verifyProvisionalReports(read("provisional-thesis-reports"),cat.records,full).has("NET"));
const tab=publicThesisTableRows([{issuer:r}],map,new Map(),null,new Map(),new Map(),{standaloneArchives:true});
const links=renderThesisDownloads("NET");
for(const ref of Object.values(THESIS_DOWNLOADS.NET)) assert(tab.includes(ref.id)&&links.includes(ref.id));
for(const value of ["./reports/NET/index.html", "#sub-9-10-1","#sub-10-4","#report-documents",
                    "396,92","355,27","176,18","987,93","-27,31","-2,18","10,19","19,93","Solo estrés","24/12/2026"])
 assert(tab.includes(value),value);
assert(!tab.includes("provisional")&&!tab.includes("1R_OD4F5FWRoEmVx8xlmbSHQz1tsv9iDK"));
const [header,line]=publicThesisCsv([{issuer:r}],map,new Map());
for(const [field,key] of Object.entries({
 precio_referencia_estudio:"referencePrice",bear_2031_cagr:"bearCagr",central_2031_cagr:"baseCagr",
 bull_2031_cagr:"bullCagr",cagr_exito_extraordinario:"extraordinaryCagr",precio_15pct:"priceFor15",
 objetivo_central_2031:"baseTarget",objetivo_exito_extraordinario:"extraordinaryTarget"
}))assert.equal(line[header.indexOf(field)],r[key],field);
assert(line[header.indexOf("motivo_exito_extraordinario")].includes("prueba de estrés"));
const [mixed,net,other]=publicThesisCsv([{issuer:r},{issuer:map.get("NVDA")}],map,new Map());
assert.equal(net[mixed.indexOf("fecha_objetivo")],"2031-12-31");
assert.equal(other[mixed.indexOf("fecha_objetivo")],map.get("NVDA").targetDate);
assert.equal(net[mixed.indexOf("central_cagr")],r.baseCagr);
assert.equal(other[mixed.indexOf("objetivo_central")],map.get("NVDA").baseTarget);
"""], cwd=dist, check=True)
    print("NET · 9.4.7 · cuatro trayectorias, ficha, CSV, lector, archivo y descargas privadas verificados.")


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve())
