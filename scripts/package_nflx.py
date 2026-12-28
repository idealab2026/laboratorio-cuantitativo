"""Install only the reviewed Netflix edition and reconcile the public price table."""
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

EDITION = ROOT / "research/nflx/2026-12-28"
VERSION = "NFLX · 2026-12-28 · 9.4.7"


def verify_model(motor, row):
    close, price = row["referenceDate"], motor["reference"]
    years = (date.fromisoformat(row["targetDate"]) - date.fromisoformat(close)).days / 365.25

    def same(a, b):
        return math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-8)

    require(close == "2026-12-28" and price == row["referencePrice"] == 64.47
            and row["targetDate"] == "2031-12-31" and same(motor["years"], years)
            and all(row[k] == v for k, v in motor["record"].items()), "NFLX · ficha y horizonte")
    cases = {"Bajista": "bear", "Central": "base", "Alcista": "bull", "Extraordinario": "extraordinary"}
    require([c["s"] for c in motor["scenarios"]] == list(cases), "NFLX · escenarios")
    tax, cost, growth = motor["tax"], motor["cost"], motor["perpetuity"]
    require((tax, cost, growth) == (0.20, 0.095, 0.03), "NFLX · hipótesis de descuento")
    for case in motor["scenarios"]:
        key, rows = cases[case["s"]], case["rows"]
        end = rows[-1]
        require(end == case["end"] and [p["y"] for p in rows] == list(range(2026, 2032))
                and [p["y"] for p in case["tails"]] == list(range(2032, 2037)), "NFLX · años")
        # From Q3 2026 to year end, use only the residual free cash flow.
        cash, debt = 8222.953, 15336.803
        shares = 4106.325903 + (4195.127 - 4134.463)
        present = 0
        for i, p in enumerate(rows):
            require(same(p["core"] + p["ads"], p["sales"]) and same(p["sales"] * p["margin"], p["ebit"]),
                    "NFLX · negocio " + key)
            if i:
                fcff = p["ebit"] * (1 - tax) - p["content"] - p["capnet"] - p["wc"]
                flow = fcff - p["interest"] * (1 - tax)
                present += fcff / (1 + cost)**i
                require(same(fcff, p["fcff"]), "NFLX · flujo operativo " + key)
            else:
                flow = 12000 - 9502.756
            require(same(flow, p["flow"]) and same(p["open"], shares)
                    and same(p["ret"], p["rep"] / p["pricebb"]) and same(p["excise"], p["rep"] * .01),
                    "NFLX · recompras " + key)
            shares -= p["ret"]
            cash += flow - p["pmt"] - p["rep"] - p["excise"]
            debt -= p["pmt"]
            require(same(shares, p["shares"]) and same(cash, p["cash"]) and same(debt, p["debt"])
                    and same(cash - debt, p["netcash"]), "NFLX · balance " + key)
        ev = end["ebit"] * case["m"]
        target = (ev + cash - debt) / shares
        annual = (target / price)**(1 / years) - 1
        require(same(ev, case["ev"]) and same(target, case["mkt"]) and same(annual, case["annual"])
                and same(target, row[key+"Target"]) and same(annual*100, row[key+"Cagr"])
                and same(target / 1.15**years, case["entry"]), "NFLX · valor por acción " + key)
        tail = 0
        for i, p in enumerate(case["tails"], 1):
            discounted = (p["nopat"] - p["reinv"]) / (1 + cost)**i
            require(same(discounted, p["disc"]) and same(p["flow"], p["nopat"] - p["reinv"]),
                    "NFLX · flujos posteriores a 2031 " + key)
            tail += discounted
        terminal = case["tails"][-1]["flow"] * (1 + growth) / (cost - growth) / (1 + cost)**5
        ve = tail + terminal
        present += ve / (1 + cost)**5
        today = (present + rows[0]["netcash"]) / rows[0]["shares"] / (1 + cost)**(years - 5)
        require(same(terminal, case["terminal"]) and same(ve, case["ve"]) and same(present, case["ic"])
                and same((ve + cash - debt) / shares, case["dcf"]) and same(today, case["today"])
                and same(terminal / ve, case["tvweight"]), "NFLX · descuento de flujos " + key)
    require(same(row["priceFor15"], row["baseTarget"] / 1.15**years), "NFLX · umbral")


def install(dist):
    require(dist.is_dir() and dist != ROOT and (dist/"data").is_dir(), "NFLX · destino")
    doc = read(EDITION/"entrega.json")
    receipt = EDITION/"validacion.json"
    seal = read(receipt)
    report = dict(doc["report"], publication_gate="approved")
    row, links = doc["record"], doc["downloads"]
    require(report["ticker"] == row["ticker"] == "NFLX" and report["version"] == seal["version"] == VERSION
            and report["html_sha256"] == seal["web"]
            and sha(receipt) == read(ROOT/"docs/G05_EDITIONS.json")["NFLX"]["sha256"], "NFLX · edición")
    require(seal["files"] == {f:sha(EDITION/f) for f in ("index.html","calculos.json","entrega.json")},
            "NFLX · expediente modificado")
    require(links["sheets"]["mime"] == "application/vnd.google-apps.spreadsheet"
            and links["sheets"]["gid"] == 947100 and links["pdf"]["bytes"] == 7202765, "NFLX · destinos")
    web = (EDITION/"index.html").read_text()
    check_evidence("NFLX", web, seal, row, links["pdf"], dist)
    thesis_archive.verify("NFLX", web, seal)
    verify_model(read(EDITION/"calculos.json"), row)
    folder = dist / "reports/NFLX"
    folder.mkdir(parents=True, exist_ok=False)
    for name in (*seal["files"], "validacion.json"):
        content = (EDITION/name).read_text()
        content = content.replace("https://docs.google.com/spreadsheets/d/"+links["sheets"]["id"]+"/edit","")
        content = content.replace("https://drive.google.com/file/d/"+links["pdf"]["id"]+"/view","")
        require(not re.search(r"(?:drive|docs)\.google\.com|file:/{2}|/Users/|/private/tmp/|\.xlsx|"
                              r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|access_token|data:application/", content, re.I),
                "NFLX · referencia privada en " + name)
        if name in ("index.html", "calculos.json", "validacion.json"):
            shutil.copyfile(EDITION/name, folder/name)
            require(sha(folder/name) == sha(EDITION/name), "NFLX · copia " + name)
    thesis_growth.check_growth(receipt, "NFLX", dist, seal, row)
    thesis_sector.edition(ROOT, "NFLX", receipt, folder, web, row)
    require(not any(r["ticker"] == "NFLX" for r in read(dist/"data/provisional-thesis-reports.json")["reports"]),
            "NFLX · edición provisional duplicada")
    for name, key in (("public-theses","records"), ("thesis-reports","reports")):
        path = dist/"data"/(name+".json")
        payload = read(path)
        matches = [r for r in payload[key] if r["ticker"] == "NFLX"]
        others = [r for r in payload[key] if r["ticker"] != "NFLX"]
        if key == "records":
            require(len(matches) == 1 and matches[0]["referencePrice"] is None
                    and matches[0]["thesisStatus"] == "RECUPERADA · REVISAR ANTES DE COMPRAR"
                    and matches[0]["valuationStatus"] == "PENDIENTE_CALCULO_2031",
                    "NFLX · ficha de partida")
            payload[key] = [row if r["ticker"] == "NFLX" else r for r in payload[key]]
        else:
            require(not matches, "NFLX · informe duplicado")
            payload[key].append(report)
        payload["published_as_of"] = max(payload["published_as_of"], report["document_date"])
        path.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",",":"))+"\n")
        require(others == [r for r in read(path)[key] if r["ticker"] != "NFLX"], "NFLX · otros emisores")
    module = dist/"src/thesis-report.mjs"
    src = module.read_text()
    legacy = [line for line in src.splitlines() if line.startswith(' "NFLX":')]
    require(len(legacy) == 1 and '1Hv8K8kqw5SbpTbNd9lXmM2uZO5cRdGmE' in legacy[0]
            and '"bytes":22215' in legacy[0], "NFLX · destino histórico ambiguo")
    module.write_text(src.replace(legacy[0], ' "NFLX":'+json.dumps(links,separators=(",",":"))+','))
    for parent, dependency in (("src/site.mjs",module), ("index.html",dist/"src/site.mjs")):
        path = dist/parent
        text, count = re.subn(re.escape(dependency.name)+r"\?v=[0-9a-f]{12}",
                              dependency.name+"?v="+sha(dependency)[:12], path.read_text())
        require(count == 1, "NFLX · versiones del lector")
        path.write_text(text)
    subprocess.run(["node","--input-type=module","-e", r"""
import assert from "node:assert/strict";
import fs from "node:fs";
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv} from "./src/public-theses.mjs";
import {verifyFullReports,verifyProvisionalReports,renderThesisDownloads,THESIS_DOWNLOADS,partitionThesisResearch} from "./src/thesis-report.mjs";
const read=name=>JSON.parse(fs.readFileSync("data/"+name+".json","utf8"));
const cat=read("public-theses");
verifyPublicTheses(cat);
const map=new Map(cat.records.map(r=>[r.ticker,r])), r=map.get("NFLX");
const full=verifyFullReports(read("thesis-reports"),new Set(map.keys()),map.get("HIMS")?.reviewedHimsEdition);
assert.equal(full.get("NFLX").version,"NFLX · 2026-12-28 · 9.4.7");
assert.equal(partitionThesisResearch(full.get("NFLX")).length,13);
assert(!verifyProvisionalReports(read("provisional-thesis-reports"),cat.records,full).has("NFLX"));
const tab=publicThesisTableRows([{issuer:r}],map,new Map(),null,new Map(),new Map(),{standaloneArchives:true});
const links=renderThesisDownloads("NFLX");
for(const ref of Object.values(THESIS_DOWNLOADS.NFLX)) assert(tab.includes(ref.id)&&links.includes(ref.id));
for(const value of ["./reports/NFLX/index.html", "#sub-9-10-1","#sub-10-4","#report-documents",
                    "64,47","138,40","68,74","274,47","16,48","0,75","29,02","33,55","Solo estrés"])
 assert(tab.includes(value),value);
assert(!tab.includes("provisional")&&!tab.includes("1Hv8K8kqw5SbpTbNd9lXmM2uZO5cRdGmE"));
const [header,line]=publicThesisCsv([{issuer:r}],map,new Map());
for(const [field,key] of Object.entries({
 precio_referencia_estudio:"referencePrice",bear_2031_cagr:"bearCagr",central_2031_cagr:"baseCagr",
 bull_2031_cagr:"bullCagr",cagr_exito_extraordinario:"extraordinaryCagr",precio_15pct:"priceFor15",
 objetivo_central_2031:"baseTarget",objetivo_exito_extraordinario:"extraordinaryTarget"
}))assert.equal(line[header.indexOf(field)],r[key],field);
"""], cwd=dist, check=True)
    print("NFLX · 9.4.7 · cuatro trayectorias, ficha, CSV, lector, archivo y descargas privadas verificados.")


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve())
