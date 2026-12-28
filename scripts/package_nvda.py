"""Install only the reviewed NVIDIA edition and reconcile the public price table."""
from datetime import date
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import sys

from g05_editorial import ROOT, check_evidence, read, sha
from thesis_contract import require
import thesis_archive
import thesis_growth
import thesis_sector

EDITION = ROOT / "research/nvda/2026-12-28"
VERSION = "NVDA · 2026-12-28 · 9.4.7"


def verify_model(motor, row):
    close, price = row["referenceDate"], row["referencePrice"]
    years = (date.fromisoformat(row["targetDate"]) - date.fromisoformat(close)).days / 365.25
    stub = (date(2027, 1, 31) - date.fromisoformat(close)).days / 365.25

    def same(a, b):
        return math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-8)

    require(close == "2026-12-24" and price == 141.83 and row["targetDate"] == "2032-01-25",
            "NVDA · referencia y horizonte")
    cases = {"Bajista": "bear", "Central": "base", "Alcista": "bull", "Extraordinario": "extraordinary"}
    require([c["name"] for c in motor["scenarios"]] == list(cases), "NVDA · escenarios")
    sector = motor["sector"]["plan"]["valuation"]["groups"]["chips"]["cases"]
    for i, case in enumerate(motor["scenarios"]):
        name, rows = case["name"], case["rows"]
        key = cases[name]
        inputs = motor["assumptions"][name]
        multiple = sector[("low", "central", "high", "high")[i]]["multiple"] * (.90 if i == 0 else 1)
        require(same(case["multiple"], multiple) and [p["year"] for p in rows] == list(range(2027, 2033)),
                "NVDA · múltiplo y periodo " + key)
        cash, debt, shares, remaining = 53512, 32500, 24063 + 80, 227300
        distributions = discounted = 0
        for j, p in enumerate(rows):
            sales = p["H"] + p["A"] + p["E"]
            gross = sales * inputs[7][j] if j else 219976 + inputs[0] * inputs[7][0]
            ebit = gross - inputs[8][j] - (0 if j else 25185)
            tax = inputs[9] if j else .17
            require(same(sales, p["sales"]) and same(ebit, p["ebit"]) and same(ebit * (1-tax), p["nopat"]),
                    "NVDA · margen operativo " + key)
            # Only the last quarter of FY27 is added to the Q3 balance.
            flow = (ebit - (0 if j else 194791)) * (1-tax) + p["da"] - p["capex"] - p["change"]
            maturity = (0, 0, 4750, 3500, 1500, 5250)[j]
            interest = debt * .042 * (1-tax) * (1 if j else .25)
            reserve = .05 * sales
            strategic = (17000, 26900, 2000, 2000, 0, 0)[j]
            require(same(flow, p["flow"]) and same(p["strategic"], strategic) and same(p["reserve"], reserve)
                    and same(p["openCash"], cash) and same(p["opening"], shares), "NVDA · financiación " + key)
            funds = cash + flow - interest - strategic - maturity - shares * (1 if j else .25)
            buy = min(remaining, max(0, funds-reserve)/1.01) if j < 2 else 0
            remaining -= buy
            shares -= buy / inputs[13]
            special = max(0, funds - buy*1.01 - reserve)
            cash = funds - buy*1.01 - special
            debt -= maturity
            distributions += (1 if j else 0) + special / shares
            require(funds >= 0 and same(buy, p["buy"]) and same(cash, p["cash"]) and same(debt, p["debt"])
                    and same(shares, p["shares"]) and same(special, p["special"]), "NVDA · balance " + key)
            if j:
                discounted += (flow - strategic - reserve + rows[j-1]["reserve"]) / 1.105**j
        stake = (44219 + 65528 + 4669) * inputs[14]
        bridge = cash - reserve + stake - debt
        ev = multiple * ebit
        target = (ev + bridge) / shares
        annual = (target / price)**(1 / years) - 1
        require(same(ev, case["ev"]) and same(bridge, case["bridge"]) and same(target, case["price"])
                and same(annual, case["cagr"]) and same(target, row[key+"Target"])
                and same(annual*100, row[key+"Cagr"]) and same(target/1.15**years, case["entry"])
                and same((target/price)**.2 - 1, case["cagr5"]) and same(distributions, case["dist"])
                and same(((target+distributions)/price)**(1/years)-1, case["total"]), "NVDA · objetivo " + key)
        normalized = ebit * (1-tax) * (1 - .03/.25)
        terminal = normalized * 1.03 / (.105-.03)
        base = rows[0]
        equity = discounted + terminal/1.105**5 + base["cash"] - base["reserve"] - base["debt"] + stake
        today = (equity/base["shares"] + base["div"]) / 1.105**stub
        require(same(ev/normalized, case["fmultiple"]) and same(terminal, case["tv"])
                and same(discounted, case["pvflow"]) and same(today, case["dcf"])
                and same((terminal+bridge)/shares, case["dcfexit"]), "NVDA · descuento de flujos " + key)
    require(same(row["priceFor15"], row["baseTarget"] / 1.15**years), "NVDA · umbral")


def install(dist):
    require(dist.is_dir() and dist != ROOT and (dist/"data").is_dir(), "NVDA · destino")
    doc = read(EDITION/"entrega.json")
    receipt = EDITION/"validacion.json"
    seal = read(receipt)
    report = dict(doc["report"], publication_gate="approved")
    row, links = doc["record"], doc["downloads"]
    require(report["ticker"] == row["ticker"] == "NVDA" and report["version"] == seal["version"] == VERSION
            and report["html_sha256"] == seal["web"]
            and sha(receipt) == read(ROOT/"docs/G05_EDITIONS.json")["NVDA"]["sha256"], "NVDA · edición")
    require(seal["files"] == {f:sha(EDITION/f) for f in ("index.html","calculos.json","entrega.json")},
            "NVDA · expediente modificado")
    require(links["sheets"]["mime"] == "application/vnd.google-apps.spreadsheet"
            and links["sheets"]["gid"] == 947001 and links["pdf"]["bytes"] == 7596046, "NVDA · destinos")
    web = (EDITION/"index.html").read_text()
    check_evidence("NVDA", web, seal, row, links["pdf"], dist)
    thesis_archive.verify("NVDA", web, seal)
    verify_model(read(EDITION/"calculos.json"), row)
    folder = dist / "reports/NVDA"
    folder.mkdir(parents=True, exist_ok=False)
    for name in (*seal["files"], "validacion.json"):
        content = (EDITION/name).read_text()
        content = content.replace("https://docs.google.com/spreadsheets/d/"+links["sheets"]["id"]+"/edit","")
        content = content.replace("https://drive.google.com/file/d/"+links["pdf"]["id"]+"/view","")
        require(not re.search(r"(?:drive|docs)\.google\.com|file:/{2}|/Users/|/private/tmp/|\.xlsx|"
                              r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|access_token|data:application/", content, re.I),
                "NVDA · referencia privada en " + name)
        if name in ("index.html", "calculos.json", "validacion.json"):
            shutil.copyfile(EDITION/name, folder/name)
            require(sha(folder/name) == sha(EDITION/name), "NVDA · copia " + name)
    thesis_growth.check_growth(receipt, "NVDA", dist, seal, row)
    thesis_sector.edition(ROOT, "NVDA", receipt, folder, web, row)
    require(not any(r["ticker"] == "NVDA" for r in read(dist/"data/provisional-thesis-reports.json")["reports"]),
            "NVDA · edición provisional duplicada")
    for name, key in (("public-theses","records"), ("thesis-reports","reports")):
        path = dist/"data"/(name+".json")
        payload = read(path)
        matches = [r for r in payload[key] if r["ticker"] == "NVDA"]
        others = [r for r in payload[key] if r["ticker"] != "NVDA"]
        if key == "records":
            require(len(matches) == 1 and matches[0]["referencePrice"] is None
                    and matches[0]["thesisStatus"] == "PROPUESTA · GATE DOCUMENTAL EN CURSO · 0/5"
                    and matches[0]["valuationStatus"] == "PENDIENTE_CALCULO_2031",
                    "NVDA · ficha de partida")
            payload[key] = [row if r["ticker"] == "NVDA" else r for r in payload[key]]
        else:
            require(not matches, "NVDA · informe duplicado")
            payload[key].append(report)
        payload["published_as_of"] = max(payload["published_as_of"], report["document_date"])
        path.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",",":"))+"\n")
        require(others == [r for r in read(path)[key] if r["ticker"] != "NVDA"], "NVDA · otros emisores")
    module = dist/"src/thesis-report.mjs"
    src = module.read_text()
    legacy = [line for line in src.splitlines() if line.startswith(' "NVDA":')]
    require(len(legacy) == 1 and '14fLlPoalHOj33erBtVWn4vvj_EBP3knA' in legacy[0]
            and '"bytes":101604' in legacy[0], "NVDA · destino histórico ambiguo")
    module.write_text(src.replace(legacy[0], ' "NVDA":'+json.dumps(links,separators=(",",":"))+','))
    for parent, dependency in (("src/site.mjs",module), ("index.html",dist/"src/site.mjs")):
        path = dist/parent
        text, count = re.subn(re.escape(dependency.name)+r"\?v=[0-9a-f]{12}",
                              dependency.name+"?v="+sha(dependency)[:12], path.read_text())
        require(count == 1, "NVDA · versiones del lector")
        path.write_text(text)
    subprocess.run(["node","--input-type=module","-e", r"""
import assert from "node:assert/strict";
import fs from "node:fs";
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv,publicThesisDetail} from "./src/public-theses.mjs";
import {verifyFullReports,verifyProvisionalReports,renderThesisDownloads,THESIS_DOWNLOADS,partitionThesisResearch} from "./src/thesis-report.mjs";
const read=name=>JSON.parse(fs.readFileSync("data/"+name+".json","utf8"));
const cat=read("public-theses");
verifyPublicTheses(cat);
const map=new Map(cat.records.map(r=>[r.ticker,r])), r=map.get("NVDA");
const full=verifyFullReports(read("thesis-reports"),new Set(map.keys()),map.get("HIMS")?.reviewedHimsEdition);
assert.equal(full.get("NVDA").version,"NVDA · 2026-12-28 · 9.4.7");
assert.equal(partitionThesisResearch(full.get("NVDA")).length,13);
assert(!verifyProvisionalReports(read("provisional-thesis-reports"),cat.records,full).has("NVDA"));
const tab=publicThesisTableRows([{issuer:r}],map,new Map(),null,new Map(),new Map(),{standaloneArchives:true});
const links=renderThesisDownloads("NVDA");
for(const ref of Object.values(THESIS_DOWNLOADS.NVDA)) assert(tab.includes(ref.id)&&links.includes(ref.id));
for(const value of ["./reports/NVDA/index.html", "#sub-9-10-1","#sub-10-4","#report-documents",
                    "141,83","370,66","182,06","1319,19","20,79","17,58","45,64","55,02","Solo estrés","25/01/2032"])
 assert(tab.includes(value),value);
assert(!tab.includes("provisional")&&!tab.includes("14fLlPoalHOj33erBtVWn4vvj_EBP3knA"));
const [header,line]=publicThesisCsv([{issuer:r}],map,new Map());
for(const [field,key] of Object.entries({
 fecha_objetivo:"targetDate",precio_referencia_estudio:"referencePrice",bear_2032_cagr:"bearCagr",central_2032_cagr:"baseCagr",
 bull_2032_cagr:"bullCagr",cagr_exito_extraordinario:"extraordinaryCagr",precio_15pct:"priceFor15",
 objetivo_central_2032:"baseTarget",objetivo_exito_extraordinario:"extraordinaryTarget"
}))assert.equal(line[header.indexOf(field)],r[key],field);
assert(publicThesisDetail(r,null).includes("CAGR central 2032"));
const [mixed,nvda,other]=publicThesisCsv([{issuer:r},{issuer:map.get("NFLX")}],map,new Map());
assert.equal(nvda[mixed.indexOf("fecha_objetivo")],"2032-01-25");
assert.equal(other[mixed.indexOf("fecha_objetivo")],map.get("NFLX").targetDate);
assert.equal(nvda[mixed.indexOf("central_cagr")],r.baseCagr);
assert.equal(other[mixed.indexOf("objetivo_central")],map.get("NFLX").baseTarget);
"""], cwd=dist, check=True)
    print("NVDA · 9.4.7 · cuatro trayectorias, ficha, CSV, lector, archivo y descargas privadas verificados.")


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve())
