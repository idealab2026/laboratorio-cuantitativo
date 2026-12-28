"""Install the reviewed DUOL report, retaining only a redirect at its preview URL."""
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

EDITION = ROOT / "research/duol/2026-12-28"
VERSION = "DUOL · 2026-12-28 · 9.4.7"
PREVIEW = ROOT / "research/duol/2026-12-20/index.html"
REDIRECT = '''<!doctype html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Duolingo · MIDAS</title>
<link rel="canonical" href="../../reports/DUOL/index.html">
<script>
const page = new URL("../../reports/DUOL/index.html", location.href);
page.hash = location.hash === "#cash-94" ? "#sub-9-4" : location.hash;
location.replace(page);
</script>
<noscript><meta http-equiv="refresh" content="0;url=../../reports/DUOL/index.html"></noscript>
</head><body><a href="../../reports/DUOL/index.html">Abrir la tesis de Duolingo en MIDAS</a></body></html>
'''


def verify_model(motor, row):
    close, price, term = motor["referencia"]
    years = (date.fromisoformat(row["targetDate"]) - date.fromisoformat(close)).days / 365.25

    def same(a, b):
        return math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-8)

    require(close == row["referenceDate"] == "2026-12-24" and price == row["referencePrice"] == 169
            and row["targetDate"] == "2031-12-31" and same(term, years), "DUOL · horizonte")
    cases = {"Bear":"bear", "Base":"base", "Bull":"bull", "Extra":"extraordinary"}
    require(set(motor["escenarios"]) == set(motor["presupuesto"]) == set(cases), "DUOL · escenarios")
    for case, key in cases.items():
        path = motor["presupuesto"][case]["rows"]
        choice = motor["escenarios"][case]
        require([p["y"] for p in path] == list(range(2027, 2032)) and
                choice["eligible"] is (case != "Extra"), "DUOL · trayectoria y elegibilidad")
        for p in path:
            require(same(p["avg"] * p["arpu"], p["sub"]) and same(p["sub"] + p["other"], p["s"])
                    and same(p["gp"] - p["rd"] - p["sm"] - p["ga"], p["op"])
                    and same(p["m"] * p["s"], p["op"]), "DUOL · actividad y resultado " + case)
        end = path[-1]
        ev = end["op"] * choice["multiple"]
        target = (ev + end["free"]) / end["sh"]
        annual = (target / price)**(1 / years) - 1
        require(same(ev, choice["ev"]) and same(target, choice["exit"]) and same(annual, choice["annual"])
                and same(target, row[key+"Target"]) and same(annual*100, row[key+"Cagr"]),
                "DUOL · valor por acción " + case)
    require(same(row["priceFor15"], row["baseTarget"] / 1.15**years), "DUOL · umbral")


def install(dist):
    require(dist.is_dir() and dist != ROOT and (dist/"data").is_dir(), "DUOL · destino")
    doc = read(EDITION/"entrega.json")
    receipt = EDITION/"validacion.json"
    seal = read(receipt)
    report = dict(doc["report"], publication_gate="approved")
    row, links = doc["record"], doc["downloads"]
    require(report["ticker"] == row["ticker"] == "DUOL" and report["version"] == seal["version"] == VERSION
            and report["html_sha256"] == seal["web"] and seal["previous_web"] == sha(PREVIEW)
            and sha(receipt) == read(ROOT/"docs/G05_EDITIONS.json")["DUOL"]["sha256"], "DUOL · edición")
    require(seal["files"] == {f:sha(EDITION/f) for f in ("index.html","calculos.json","entrega.json")},
            "DUOL · expediente modificado")
    require(links["sheets"]["mime"] == "application/vnd.google-apps.spreadsheet"
            and links["sheets"]["gid"] == 946101 and links["pdf"]["bytes"] == 8993091, "DUOL · destinos")
    web = (EDITION/"index.html").read_text()
    check_evidence("DUOL", web, seal, row, links["pdf"], dist)
    thesis_archive.verify("DUOL", web, seal)
    verify_model(read(EDITION/"calculos.json")["motor"], row)
    folder = dist / "reports/DUOL"
    folder.mkdir(parents=True, exist_ok=False)
    for name in (*seal["files"], "validacion.json"):
        content = (EDITION/name).read_text()
        content = content.replace("https://docs.google.com/spreadsheets/d/"+links["sheets"]["id"]+"/edit","")
        content = content.replace("https://drive.google.com/file/d/"+links["pdf"]["id"]+"/view","")
        require(not re.search(r"(?:drive|docs)\.google\.com|file:/{2}|/Users/|/private/tmp/|\.xlsx|"
                              r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|access_token|data:application/", content, re.I),
                "DUOL · referencia privada en " + name)
        if name in ("index.html", "calculos.json", "validacion.json"):
            shutil.copyfile(EDITION/name, folder/name)
            require(sha(folder/name) == sha(EDITION/name), "DUOL · copia " + name)
    thesis_growth.check_growth(receipt, "DUOL", dist, seal, row)
    thesis_sector.edition(ROOT, "DUOL", receipt, folder, web, row)
    legacy = dist / "revision/DUOL"
    legacy.mkdir(parents=True, exist_ok=False)
    (legacy/"index.html").write_text(REDIRECT, encoding="utf-8")
    require(not any(r["ticker"] == "DUOL" for r in read(dist/"data/provisional-thesis-reports.json")["reports"]),
            "DUOL · edición provisional duplicada")
    for name, key in (("public-theses","records"), ("thesis-reports","reports")):
        path = dist/"data"/(name+".json")
        payload = read(path)
        matches = [r for r in payload[key] if r["ticker"] == "DUOL"]
        others = [r for r in payload[key] if r["ticker"] != "DUOL"]
        if key == "records":
            require(len(matches) == 1 and matches[0]["referencePrice"] is None
                    and matches[0]["thesisStatus"] == "INVESTIGACIÓN ABIERTA · G01 PENDIENTE",
                    "DUOL · ficha de partida")
            payload[key] = [row if r["ticker"] == "DUOL" else r for r in payload[key]]
        else:
            require(not matches, "DUOL · informe duplicado")
            payload[key].append(report)
        payload["published_as_of"] = max(payload["published_as_of"], report["document_date"])
        path.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",",":"))+"\n")
        require(others == [r for r in read(path)[key] if r["ticker"] != "DUOL"], "DUOL · otros emisores")
    module = dist/"src/thesis-report.mjs"
    src = module.read_text()
    marker = "export const THESIS_DOWNLOADS = Object.freeze({"
    require(src.count(marker) == 1 and '\n "DUOL":' not in src, "DUOL · descargas duplicadas")
    module.write_text(src.replace(marker, marker+'\n "DUOL":'+json.dumps(links,separators=(",",":"))+','))
    for parent, dependency in (("src/site.mjs",module), ("index.html",dist/"src/site.mjs")):
        path = dist/parent
        text, count = re.subn(re.escape(dependency.name)+r"\?v=[0-9a-f]{12}",
                              dependency.name+"?v="+sha(dependency)[:12], path.read_text())
        require(count == 1, "DUOL · versiones del lector")
        path.write_text(text)
    subprocess.run(["node","--input-type=module","-e", r"""
import assert from "node:assert/strict";
import fs from "node:fs";
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv} from "./src/public-theses.mjs";
import {verifyFullReports,verifyProvisionalReports,renderThesisDownloads,THESIS_DOWNLOADS,partitionThesisResearch} from "./src/thesis-report.mjs";
const read=name=>JSON.parse(fs.readFileSync("data/"+name+".json","utf8"));
const cat=read("public-theses");
verifyPublicTheses(cat);
const map=new Map(cat.records.map(r=>[r.ticker,r])), r=map.get("DUOL");
const full=verifyFullReports(read("thesis-reports"),new Set(map.keys()),map.get("HIMS")?.reviewedHimsEdition);
assert.equal(full.get("DUOL").version,"DUOL · 2026-12-28 · 9.4.7");
assert.equal(partitionThesisResearch(full.get("DUOL")).length,13);
assert(!verifyProvisionalReports(read("provisional-thesis-reports"),cat.records,full).has("DUOL"));
const tab=publicThesisTableRows([{issuer:r}],map,new Map(),null,new Map(),new Map(),{standaloneArchives:true});
const links=renderThesisDownloads("DUOL");
for(const ref of Object.values(THESIS_DOWNLOADS.DUOL)) assert(tab.includes(ref.id)&&links.includes(ref.id));
for(const value of ["./reports/DUOL/index.html", "#sub-9-10-1","#sub-10-4","#report-documents",
                    "169,00","207,43","102,86","585,17","15,68","4,17","17,04","28,08","Solo estrés"])
 assert(tab.includes(value),value);
assert(!tab.includes("provisional")&&!tab.includes("revision/DUOL"));
const [header,line]=publicThesisCsv([{issuer:r}],map,new Map());
for(const [field,key] of Object.entries({
 precio_referencia_estudio:"referencePrice",bear_2031_cagr:"bearCagr",central_2031_cagr:"baseCagr",
 bull_2031_cagr:"bullCagr",cagr_exito_extraordinario:"extraordinaryCagr",precio_15pct:"priceFor15",
 objetivo_central_2031:"baseTarget",objetivo_exito_extraordinario:"extraordinaryTarget"
}))assert.equal(line[header.indexOf(field)],r[key],field);
"""], cwd=dist, check=True)
    print("DUOL · 9.4.7 · cuatro trayectorias, ficha, CSV, lector, archivo y descargas privadas verificados.")


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve())
