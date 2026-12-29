"""Install only the reviewed Harmonic Drive Systems edition and reconcile the public price table."""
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

EDITION = ROOT / "research/6324/2026-12-29"
VERSION = "6324 · 2026-12-29 · 9.4.7"


def verify_model(motor, row):
    close, price = row["referenceDate"], row["referencePrice"]
    years = (date.fromisoformat(row["targetDate"]) - date.fromisoformat(close)).days / 365.25

    def same(a, b):
        return math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-8)

    require(close == "2026-12-29" and price == 7100 and row["targetDate"] == "2031-12-31"
            and row["currency"] == "JPY" and row["currentCloseDate"] == close
            and row["currentClose"] == price and same(motor["years"], years), "6324 · precio y fechas")
    require(len(motor["cases"]) == 4, "6324 · escenarios")
    for case, key in zip(motor["cases"], ("bear", "base", "bull", "extraordinary")):
        result = case["rows"][4]
        shares = case["rows"][5]["shares"]
        px = result["bn"] * case["mu"] / shares
        require(result["fy"] == 2031 and case["viable"] and case["mincash"] >= 5000
                and same(px, row[key+"Target"]) and same(px, case["px"])
                and same(100*((px/price)**(1/years)-1), row[key+"Cagr"]),
                "6324 · valoración y derechos " + key)
    require(same(row["priceFor15"], row["baseTarget"]/1.15**years)
            and motor["cases"][3]["issue"] == 6000, "6324 · umbral o emisión")
    # Repeat the complete published calculation, including both liquidity failures.
    subprocess.run([sys.executable, "-IB", str(EDITION / "reproducir.py")], check=True)


def install(dist):
    require(dist.is_dir() and dist != ROOT and (dist/"data").is_dir(), "6324 · destino")
    doc = read(EDITION/"entrega.json")
    receipt = EDITION/"validacion.json"
    seal = read(receipt)
    report = dict(doc["report"], publication_gate="approved")
    row, links = doc["record"], doc["downloads"]
    require(report["ticker"] == row["ticker"] == "6324" and report["version"] == seal["version"] == VERSION
            and report["html_sha256"] == seal["web"]
            and sha(receipt) == read(ROOT/"docs/G05_EDITIONS.json")["6324"]["sha256"], "6324 · edición")
    require(seal["files"] == {f:sha(EDITION/f) for f in ("index.html","calculos.json","entrega.json","reproducir.py")},
            "6324 · expediente modificado")
    require(links["sheets"]["mime"] == "application/vnd.google-apps.spreadsheet"
            and links["sheets"]["gid"] == 226671723 and links["pdf"]["bytes"] == 6766142, "6324 · destinos")
    web = (EDITION/"index.html").read_text()
    check_evidence("6324", web, seal, row, links["pdf"], dist)
    thesis_archive.verify("6324", web, seal)
    motor = read(EDITION/"calculos.json")
    require(fingerprint(motor["growth"]) == seal["growth_sha256"], "6324 · registro de crecimiento")
    verify_model(motor, row)
    folder = dist / "reports/6324"
    folder.mkdir(parents=True, exist_ok=False)
    for name in (*seal["files"], "validacion.json"):
        content = (EDITION/name).read_text()
        content = content.replace("https://docs.google.com/spreadsheets/d/"+links["sheets"]["id"]+"/edit","")
        content = content.replace("https://drive.google.com/file/d/"+links["pdf"]["id"]+"/view","")
        if name == "index.html":
            # Official TONA fixing in the BOJ reference list. No workbook is packaged.
            source = 'href="https://www.boj.or.jp/statistics/market/short/mutan/d_release/md/2026/md20261228.xlsx"'
            require(content.count(source) == 6, "6324 · fuente pública de tipos japoneses")
            content = content.replace(source, "")
        require(not re.search(r"(?:drive|docs)\.google\.com|file:/{2}|/Users/|/private/tmp/|\.xlsx|"
                              r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|access_token|data:application/", content, re.I),
                "6324 · referencia privada en " + name)
        if name in ("index.html", "calculos.json", "validacion.json", "reproducir.py"):
            shutil.copyfile(EDITION/name, folder/name)
            require(sha(folder/name) == sha(EDITION/name), "6324 · copia " + name)
    require(all(('href="./'+f+'" download') in web for f in ("calculos.json","reproducir.py")),
            "6324 · cálculo descargable")
    thesis_growth.check_growth(receipt, "6324", dist, seal, row)
    thesis_sector.edition(ROOT, "6324", receipt, folder, web, row)
    require(not any(r["ticker"] == "6324" for r in read(dist/"data/provisional-thesis-reports.json")["reports"]),
            "6324 · edición provisional duplicada")
    for name, key in (("public-theses","records"), ("thesis-reports","reports")):
        path = dist/"data"/(name+".json")
        payload = read(path)
        matches = [r for r in payload[key] if r["ticker"] == "6324"]
        others = [r for r in payload[key] if r["ticker"] != "6324"]
        if key == "records":
            require(len(matches) == 1 and fingerprint(matches[0]) == seal["previous_record"]
                    == "552cd32e2f5ac28f65406ea7d7c2444985183bdc7c74154b39367367765a1e8b",
                    "6324 · se ha modificado la ficha histórica del 23 de septiembre")
            payload[key] = [row if r["ticker"] == "6324" else r for r in payload[key]]
        else:
            require(not matches, "6324 · informe duplicado")
            payload[key].append(report)
        payload["published_as_of"] = max(payload["published_as_of"], report["document_date"])
        path.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",",":"))+"\n")
        require(others == [r for r in read(path)[key] if r["ticker"] != "6324"], "6324 · otros emisores")
    module = dist/"src/thesis-report.mjs"
    src = module.read_text()
    legacy = [line for line in src.splitlines() if line.startswith(' "6324":')]
    require(len(legacy) == 1 and '1WSl_hD2X3MzgcEB5JLSP-46YbfbCWVwq' in legacy[0]
            and '"bytes":24217' in legacy[0], "6324 · destino histórico ambiguo")
    module.write_text(src.replace(legacy[0], ' "6324":'+json.dumps(links,separators=(",",":"))+','))
    for parent, dependency in (("src/site.mjs",module), ("index.html",dist/"src/site.mjs")):
        path = dist/parent
        text, count = re.subn(re.escape(dependency.name)+r"\?v=[0-9a-f]{12}",
                              dependency.name+"?v="+sha(dependency)[:12], path.read_text())
        require(count == 1, "6324 · versiones del lector")
        path.write_text(text)
    subprocess.run(["node","--input-type=module","-e", r"""
import assert from "node:assert/strict";
import fs from "node:fs";
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv} from "./src/public-theses.mjs";
import {verifyFullReports,verifyProvisionalReports,renderThesisDownloads,THESIS_DOWNLOADS,partitionThesisResearch} from "./src/thesis-report.mjs";
const read=name=>JSON.parse(fs.readFileSync("data/"+name+".json","utf8"));
const cat=read("public-theses");
verifyPublicTheses(cat);
const map=new Map(cat.records.map(r=>[r.ticker,r])), r=map.get("6324");
const full=verifyFullReports(read("thesis-reports"),new Set(map.keys()),map.get("HIMS")?.reviewedHimsEdition);
assert.equal(full.get("6324").version,"6324 · 2026-12-29 · 9.4.7");
assert.equal(partitionThesisResearch(full.get("6324")).length,13);
assert(!verifyProvisionalReports(read("provisional-thesis-reports"),cat.records,full).has("6324"));
const tab=publicThesisTableRows([{issuer:r}],map,new Map(),null,new Map(),new Map(),{standaloneArchives:true});
const links=renderThesisDownloads("6324");
for(const ref of Object.values(THESIS_DOWNLOADS["6324"])) assert(tab.includes(ref.id)&&links.includes(ref.id));
for(const value of ["./reports/6324/index.html", "#sub-9-10-1","#sub-10-4","#report-documents",
                    "7100,00","3277,49","1628,40","14.244,24","-34,99","-14,31","-0,93","14,93","Solo estrés","29/12/2026"])
 assert(tab.includes(value),value);
assert(!tab.includes("provisional")&&!tab.includes("1WSl_hD2X3MzgcEB5JLSP-46YbfbCWVwq"));
const [header,line]=publicThesisCsv([{issuer:r}],map,new Map());
for(const [field,key] of Object.entries({
 precio_referencia_estudio:"referencePrice",bear_2031_cagr:"bearCagr",central_2031_cagr:"baseCagr",
 bull_2031_cagr:"bullCagr",cagr_exito_extraordinario:"extraordinaryCagr",precio_15pct:"priceFor15",
 objetivo_central_2031:"baseTarget",objetivo_exito_extraordinario:"extraordinaryTarget"
}))assert.equal(line[header.indexOf(field)],r[key],field);
assert(line[header.indexOf("motivo_exito_extraordinario")].includes("prueba de estrés"));
const [mixed,harmonic,other]=publicThesisCsv([{issuer:r},{issuer:map.get("NVDA")}],map,new Map());
assert.equal(harmonic[mixed.indexOf("fecha_objetivo")],"2031-12-31");
assert.equal(other[mixed.indexOf("fecha_objetivo")],map.get("NVDA").targetDate);
assert.equal(harmonic[mixed.indexOf("central_cagr")],r.baseCagr);
assert.equal(other[mixed.indexOf("objetivo_central")],map.get("NVDA").baseTarget);
"""], cwd=dist, check=True)
    print("6324 · 9.4.7 · cuatro trayectorias, ficha, CSV, lector, archivo y descargas privadas verificados.")


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve())
