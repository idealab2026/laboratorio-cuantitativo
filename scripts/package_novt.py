"""Install only the reviewed Novanta edition and reconcile the public price table."""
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

EDITION = ROOT / "research/novt/2026-12-29"
VERSION = "NOVT · 2026-12-29 · 9.4.7"


def verify_model(motor, row):
    close, price = row["referenceDate"], row["referencePrice"]
    years = (date.fromisoformat(row["targetDate"]) - date.fromisoformat(close)).days / 365.25

    def same(a, b):
        return math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-8)

    def verify(data, expected, label):
        for name, value in expected.items():
            require(same(data[name], value), f"NOVT · {label} · {name}")

    require(close == "2026-12-28" and price == 145.71 and row["targetDate"] == "2031-12-31"
            and same(motor["years"], years), "NOVT · cierre y horizonte")
    cases = {"Bajista": "bear", "Central": "base", "Alcista": "bull", "Extraordinario": "extraordinary"}
    require([c["case"] for c in motor["cases"]] == list(cases) and len(motor["ops"]) == 4, "NOVT · escenarios")
    groups = motor["sector"]["plan"]["valuation"]["groups"]
    for i, case in enumerate(motor["cases"]):
        key = cases[case["case"]]
        industrial, legacy, sutures, margins, vwap, capex = motor["ops"][i]
        rows = case["rows"]
        require([r["year"] for r in rows] == list(range(2027, 2032)) and vwap > 0, "NOVT · trayectoria " + key)
        # Mandatory settlement collar, unvested shares and in-the-money options, all in millions.
        shares = 37.821859 + 12.65*min(.4662, max(.3729, 50/vwap)) + .361 + .263 + .121*max(0, 1-150.83/vwap)
        # 2026 guidance includes a partial year of Riverpoint. Compare with a full year from 2027.
        auto, medical, river = 550, 1137.5-550-67.9, 146.315
        previous = auto+medical+river
        cash26 = 149.218 + (200-155.881) - 9 - 20.639 - 5
        draw = max(0, 250 + 100 - cash26)
        cash, debt = cash26+draw-250, 818+draw
        verify(case, dict(cash26=cash26, draw=draw, peak=debt, final=shares, short=0), key)
        unused = 437.5-draw
        capital = 2305.117+246.46
        lowest = cash
        for j, p in enumerate(rows):
            auto *= 1+industrial[j]
            medical *= 1+legacy[j]
            river *= 1+sutures[j]
            sales = auto+medical+river
            adj = sales*margins[j]
            ebitda = adj-sales*(.032+.01)
            dep = sales*.02
            amort = [104.735, 109.14, 103.594, 97.229, 90][j]
            ebita = ebitda-dep
            ebit = ebita-amort
            interest = debt*.055
            taxes = max(0, (ebita-interest)*.24)
            reported_tax = max(0, (ebit-interest)*.24)
            work = .22*(sales-previous)+52.053*[.40, .35, .25, 0, 0][j]
            investment = sales*capex
            ocf = ebitda-interest-taxes-work
            fcf = ocf-investment
            fcff = ebita*.76+dep-investment-work
            normalized = ebitda-interest-reported_tax-dep-work
            start_debt, opening = debt, cash
            if j == 3:
                refi = max(0, debt+100-cash-fcf/2)
                require(refi <= 900 and same(case["refi"], refi), "NOVT · renovación de 2030 " + key)
            need = max(0, 100-cash-fcf)
            unused -= need
            repay = min(debt, max(0, cash+fcf-100))
            debt += need-repay
            cash += fcf+need-repay
            lowest = min(lowest, cash)
            require(unused >= 0 and lowest >= 100-1e-8, "NOVT · reserva de caja " + key)
            verify(p, dict(auto=auto, legacy=medical, river=river, med=medical+river, sales=sales,
                           growth=sales/(previous if j else 1137.5)-1, organic=sales/previous-1,
                           adj=adj, sbc=sales*.032, cost=sales*.01, ebitda=ebitda, dep=dep, am=amort,
                           ebita=ebita, ebit=ebit, margin=ebit/sales, ii=interest, tax=taxes,
                           ni=ebit-interest-reported_tax, cap=investment, wc=work, ocf=ocf, fcf=fcf, fcff=fcff,
                           idc=normalized, open=start_debt, cash0=opening, repay=repay, debt=debt, cash=cash,
                           nd=debt-cash, shares=shares, roe=ebita*.76/capital), f"{key} {2027+j}")
            require(same(p["cover"], ebitda/interest) if interest else p["cover"] is None, "NOVT · cobertura")
            capital += investment-dep+work
            previous = sales
        bridge = cash-debt
        split = {"auto": auto, "med": medical+river}
        margin = {"auto": (ebit+.05*split["med"])/sales, "med": (ebit-.05*auto)/sales}
        verify(case["margin"], margin, key)
        premium = {k: margin[k]/groups[k]["cases"]["central"]["margin"]-1 for k in split}
        verify(case["prem"], premium, key)
        values = {}
        for label in ("low", "central", "high"):
            multiples = {k: groups[k]["cases"][label]["multiple"]*(1+premium[k]) for k in split}
            ev = sum(multiples[k]*split[k] for k in split)
            variant = case["variants"][label]
            verify(variant["m"], multiples, key)
            verify(variant, dict(ev=ev, px=(ev+bridge)/shares), key)
            values[label] = ev
        ev = values[("low", "central", "high", "high")[i]]
        px = (ev+bridge)/shares
        cagr = (px/price)**(1/years)-1
        verify(case, dict(ev=ev, mu=ev/sales, px=px, cagr=cagr, entry=px/1.15**years,
                          bridge=bridge, mincash=lowest), key)
        verify(row, {key+"Target": px, key+"Cagr": 100*cagr}, key)
        # Independent check at the same end-2031 date, separate from the selected multiple.
        initial = (.03, .06, .085, .11)[i]
        explicit = 0
        require(len(case["fp"]) == 5, "NOVT · horizonte del descuento")
        for t, projection in enumerate(case["fp"], 1):
            growth = .025+(initial-.025)*(6-t)/5
            ebita *= 1+growth
            nopat = ebita*.76
            reinvest = nopat*growth/.15
            flow = nopat-reinvest
            discounted = flow/1.10**t
            explicit += discounted
            expected = (2031+t, growth, ebita, nopat, .15, reinvest, flow, discounted)
            require(len(projection) == len(expected) and all(map(same, projection, expected)), "NOVT · flujos " + key)
        terminal = ebita*1.025*.76*(1-.025/.15)/(.10-.025)
        pv = terminal/1.10**5
        verify(case["end"], dict(tv=terminal, pv=pv, explicit=explicit, ev=explicit+pv), key)
        require(same(case["dcf"], (explicit+pv+bridge)/shares), "NOVT · contraste por flujos " + key)
    require(same(row["priceFor15"], row["baseTarget"]/1.15**years), "NOVT · umbral")


def install(dist):
    require(dist.is_dir() and dist != ROOT and (dist/"data").is_dir(), "NOVT · destino")
    doc = read(EDITION/"entrega.json")
    receipt = EDITION/"validacion.json"
    seal = read(receipt)
    report = dict(doc["report"], publication_gate="approved")
    row, links = doc["record"], doc["downloads"]
    require(report["ticker"] == row["ticker"] == "NOVT" and report["version"] == seal["version"] == VERSION
            and report["html_sha256"] == seal["web"]
            and sha(receipt) == read(ROOT/"docs/G05_EDITIONS.json")["NOVT"]["sha256"], "NOVT · edición")
    require(seal["files"] == {f:sha(EDITION/f) for f in ("index.html","calculos.json","entrega.json")},
            "NOVT · expediente modificado")
    require(links["sheets"]["mime"] == "application/vnd.google-apps.spreadsheet"
            and links["sheets"]["gid"] == 226671723 and links["pdf"]["bytes"] == 7681455, "NOVT · destinos")
    web = (EDITION/"index.html").read_text()
    check_evidence("NOVT", web, seal, row, links["pdf"], dist)
    thesis_archive.verify("NOVT", web, seal)
    motor = read(EDITION/"calculos.json")
    require(fingerprint(motor["growth"]) == seal["growth_sha256"], "NOVT · registro de crecimiento")
    verify_model(motor, row)
    folder = dist / "reports/NOVT"
    folder.mkdir(parents=True, exist_ok=False)
    for name in (*seal["files"], "validacion.json"):
        content = (EDITION/name).read_text()
        content = content.replace("https://docs.google.com/spreadsheets/d/"+links["sheets"]["id"]+"/edit","")
        content = content.replace("https://drive.google.com/file/d/"+links["pdf"]["id"]+"/view","")
        require(not re.search(r"(?:drive|docs)\.google\.com|file:/{2}|/Users/|/private/tmp/|\.xlsx|"
                              r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|access_token|data:application/", content, re.I),
                "NOVT · referencia privada en " + name)
        if name in ("index.html", "calculos.json", "validacion.json"):
            shutil.copyfile(EDITION/name, folder/name)
            require(sha(folder/name) == sha(EDITION/name), "NOVT · copia " + name)
    thesis_growth.check_growth(receipt, "NOVT", dist, seal, row)
    thesis_sector.edition(ROOT, "NOVT", receipt, folder, web, row)
    require(not any(r["ticker"] == "NOVT" for r in read(dist/"data/provisional-thesis-reports.json")["reports"]),
            "NOVT · edición provisional duplicada")
    for name, key in (("public-theses","records"), ("thesis-reports","reports")):
        path = dist/"data"/(name+".json")
        payload = read(path)
        matches = [r for r in payload[key] if r["ticker"] == "NOVT"]
        others = [r for r in payload[key] if r["ticker"] != "NOVT"]
        if key == "records":
            require(len(matches) == 1 and fingerprint(matches[0]) == seal["previous_record"]
                    == "ea4155c660671a235333445592711f36c89cb15539b1d9b300bc0464a40d6fa5",
                    "NOVT · se ha modificado la ficha histórica del 23 de septiembre")
            payload[key] = [row if r["ticker"] == "NOVT" else r for r in payload[key]]
        else:
            require(not matches, "NOVT · informe duplicado")
            payload[key].append(report)
        payload["published_as_of"] = max(payload["published_as_of"], report["document_date"])
        path.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",",":"))+"\n")
        require(others == [r for r in read(path)[key] if r["ticker"] != "NOVT"], "NOVT · otros emisores")
    module = dist/"src/thesis-report.mjs"
    src = module.read_text()
    legacy = [line for line in src.splitlines() if line.startswith(' "NOVT":')]
    require(len(legacy) == 1 and '12RsrviA3twnTGiLPL7UjRKc88XMjzIjW' in legacy[0]
            and '"bytes":20608' in legacy[0], "NOVT · destino histórico ambiguo")
    module.write_text(src.replace(legacy[0], ' "NOVT":'+json.dumps(links,separators=(",",":"))+','))
    for parent, dependency in (("src/site.mjs",module), ("index.html",dist/"src/site.mjs")):
        path = dist/parent
        text, count = re.subn(re.escape(dependency.name)+r"\?v=[0-9a-f]{12}",
                              dependency.name+"?v="+sha(dependency)[:12], path.read_text())
        require(count == 1, "NOVT · versiones del lector")
        path.write_text(text)
    subprocess.run(["node","--input-type=module","-e", r"""
import assert from "node:assert/strict";
import fs from "node:fs";
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv} from "./src/public-theses.mjs";
import {verifyFullReports,verifyProvisionalReports,renderThesisDownloads,THESIS_DOWNLOADS,partitionThesisResearch} from "./src/thesis-report.mjs";
const read=name=>JSON.parse(fs.readFileSync("data/"+name+".json","utf8"));
const cat=read("public-theses");
verifyPublicTheses(cat);
const map=new Map(cat.records.map(r=>[r.ticker,r])), r=map.get("NOVT");
const full=verifyFullReports(read("thesis-reports"),new Set(map.keys()),map.get("HIMS")?.reviewedHimsEdition);
assert.equal(full.get("NOVT").version,"NOVT · 2026-12-29 · 9.4.7");
assert.equal(partitionThesisResearch(full.get("NOVT")).length,13);
assert(!verifyProvisionalReports(read("provisional-thesis-reports"),cat.records,full).has("NOVT"));
const tab=publicThesisTableRows([{issuer:r}],map,new Map(),null,new Map(),new Map(),{standaloneArchives:true});
const links=renderThesisDownloads("NOVT");
for(const ref of Object.values(THESIS_DOWNLOADS.NOVT)) assert(tab.includes(ref.id)&&links.includes(ref.id));
for(const value of ["./reports/NOVT/index.html", "#sub-9-10-1","#sub-10-4","#report-documents",
                    "145,71","208,02","103,32","542,09","-15,81","7,37","20,92","30,00","Solo estrés","28/12/2026"])
 assert(tab.includes(value),value);
assert(!tab.includes("provisional")&&!tab.includes("12RsrviA3twnTGiLPL7UjRKc88XMjzIjW"));
const [header,line]=publicThesisCsv([{issuer:r}],map,new Map());
for(const [field,key] of Object.entries({
 precio_referencia_estudio:"referencePrice",bear_2031_cagr:"bearCagr",central_2031_cagr:"baseCagr",
 bull_2031_cagr:"bullCagr",cagr_exito_extraordinario:"extraordinaryCagr",precio_15pct:"priceFor15",
 objetivo_central_2031:"baseTarget",objetivo_exito_extraordinario:"extraordinaryTarget"
}))assert.equal(line[header.indexOf(field)],r[key],field);
assert(line[header.indexOf("motivo_exito_extraordinario")].includes("prueba de estrés"));
const [mixed,novt,other]=publicThesisCsv([{issuer:r},{issuer:map.get("NVDA")}],map,new Map());
assert.equal(novt[mixed.indexOf("fecha_objetivo")],"2031-12-31");
assert.equal(other[mixed.indexOf("fecha_objetivo")],map.get("NVDA").targetDate);
assert.equal(novt[mixed.indexOf("central_cagr")],r.baseCagr);
assert.equal(other[mixed.indexOf("objetivo_central")],map.get("NVDA").baseTarget);
"""], cwd=dist, check=True)
    print("NOVT · 9.4.7 · cuatro trayectorias, ficha, CSV, lector, archivo y descargas privadas verificados.")


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve())
