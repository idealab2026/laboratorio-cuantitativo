"""Install only the reviewed X-Energy edition and reconcile the public price table."""
import json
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

EDITION = ROOT / "research/xe/2026-12-31"
VERSION = "XE · 2026-12-31 · 9.4.7"


def verify_model(motor, row):
    """The signed plan and historical observations form the independent inputs."""
    from thesis_contract import schema_digest
    require(schema_digest(motor["sector"]["plan"]) == "ecfccdee4aefb2d1f092b7c87faa94d9d04cae4d639b1d44fd80c291c1e0a813"
            and schema_digest(motor["series"]) == "35d68acab19728223f09d98277d8f01db6ddaa27023a1dc6624052f7fc270a54"
            and schema_digest(motor["history"]) == "cee198533660a266bb4501ac72967eba92cce7af75d42b335411b5372122fe85",
            "XE · plan, mercado y cuentas")
    require(row["market"] == "Nasdaq" and row["referencePrice"] == 10.34 and
            row["referenceDate"] == "2026-12-31" and row["targetDate"] == "2031-12-31" and
            row["bearTarget"] is row["bearCagr"] is None and
            "extraordinaryTarget" not in row and "extraordinaryCagr" not in row and
            "SIN PRONÓSTICO" in row["classification"], "XE · escenarios condicionados")
    thesis_sector.calculate(motor, "XE", row)


def install(dist):
    require(dist.is_dir() and dist != ROOT and (dist/"data").is_dir(), "XE · destino")
    doc = read(EDITION/"entrega.json")
    receipt = EDITION/"validacion.json"
    seal = read(receipt)
    report = dict(doc["report"], publication_gate="approved")
    row, links = doc["record"], doc["downloads"]
    require(report["ticker"] == row["ticker"] == "XE" and report["version"] == seal["version"] == VERSION
            and report["html_sha256"] == seal["web"]
            and sha(receipt) == read(ROOT/"docs/G05_EDITIONS.json")["XE"]["sha256"], "XE · edición")
    require(seal["files"] == {f:sha(EDITION/f) for f in ("index.html","calculos.json","entrega.json")},
            "XE · expediente modificado")
    require(links["sheets"]["mime"] == "application/vnd.google-apps.spreadsheet"
            and links["sheets"]["gid"] == 226671723 and links["pdf"]["bytes"] == 6987238
            and links["pdf"]["id"] == "18kpLXTeWBWkyrPiwrOovnb7iIb20WShJ"
            and links["sheets"]["id"] == "1Zf4DT7qtiuHM2AQXIsHa1zPlmSDSzShIfxya9luggeE", "XE · destinos")
    web = (EDITION/"index.html").read_text()
    check_evidence("XE", web, seal, row, links["pdf"], dist)
    thesis_archive.verify("XE", web, seal)
    motor = read(EDITION/"calculos.json")
    require(fingerprint(motor["growth"]) == seal["growth_sha256"], "XE · registro de crecimiento")
    verify_model(motor, row)
    folder = dist / "reports/XE"
    folder.mkdir(parents=True, exist_ok=False)
    for name in (*seal["files"], "validacion.json"):
        content = (EDITION/name).read_text()
        content = content.replace("https://docs.google.com/spreadsheets/d/"+links["sheets"]["id"]+"/edit","")
        content = content.replace("https://drive.google.com/file/d/"+links["pdf"]["id"]+"/view","")
        require(not re.search(r"(?:drive|docs)\.google\.com|file:/{2}|/Users/|/private/tmp/|\.xlsx|"
                              r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|access_token|data:application/", content, re.I),
                "XE · referencia privada en " + name)
        if name in ("index.html", "calculos.json", "validacion.json"):
            shutil.copyfile(EDITION/name, folder/name)
            require(sha(folder/name) == sha(EDITION/name), "XE · copia " + name)
    thesis_growth.check_growth(receipt, "XE", dist, seal, row)
    thesis_sector.edition(ROOT, "XE", receipt, folder, web, row)
    require(not any(r["ticker"] == "XE" for r in read(dist/"data/provisional-thesis-reports.json")["reports"]),
            "XE · edición provisional duplicada")
    for name, key in (("public-theses","records"), ("thesis-reports","reports")):
        path = dist/"data"/(name+".json")
        payload = read(path)
        matches = [r for r in payload[key] if r["ticker"] == "XE"]
        others = [r for r in payload[key] if r["ticker"] != "XE"]
        if key == "records":
            require(len(matches) == 1 and fingerprint(matches[0]) == seal["previous_record"]
                    == "f93c0830fc3bc0a565fc02fa80039b297e79864eb97951ed679ec0f255fe9ca0",
                    "XE · se ha modificado la ficha histórica del 23 de septiembre")
            payload[key] = [row if r["ticker"] == "XE" else r for r in payload[key]]
        else:
            require(not matches, "XE · informe duplicado")
            payload[key].append(report)
        payload["published_as_of"] = max(payload["published_as_of"], report["document_date"])
        path.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",",":"))+"\n")
        require(others == [r for r in read(path)[key] if r["ticker"] != "XE"], "XE · otros emisores")
    module = dist/"src/thesis-report.mjs"
    src = module.read_text()
    legacy = [line for line in src.splitlines() if line.startswith(' "XE":')]
    require(len(legacy) == 1 and '133-TJXOmvy70x1TwgOVv4ItwbUpXoo42' in legacy[0]
            and '"bytes":5804' in legacy[0], "XE · destino histórico ambiguo")
    module.write_text(src.replace(legacy[0], ' "XE":'+json.dumps(links,separators=(",",":"))+','))
    for parent, dependency in (("src/site.mjs",module), ("index.html",dist/"src/site.mjs")):
        path = dist/parent
        text, count = re.subn(re.escape(dependency.name)+r"\?v=[0-9a-f]{12}",
                              dependency.name+"?v="+sha(dependency)[:12], path.read_text())
        require(count == 1, "XE · versiones del lector")
        path.write_text(text)
    subprocess.run(["node","--input-type=module","-e", r"""
import assert from "node:assert/strict";
import fs from "node:fs";
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv} from "./src/public-theses.mjs";
import {verifyFullReports,verifyProvisionalReports,renderThesisDownloads,THESIS_DOWNLOADS,partitionThesisResearch} from "./src/thesis-report.mjs";
const read=name=>JSON.parse(fs.readFileSync("data/"+name+".json","utf8"));
const cat=read("public-theses");
verifyPublicTheses(cat);
const map=new Map(cat.records.map(r=>[r.ticker,r])), r=map.get("XE");
const full=verifyFullReports(read("thesis-reports"),new Set(map.keys()),map.get("HIMS")?.reviewedHimsEdition);
assert.equal(full.get("XE").version,"XE · 2026-12-31 · 9.4.7");
assert.equal(partitionThesisResearch(full.get("XE")).length,13);
assert(!verifyProvisionalReports(read("provisional-thesis-reports"),cat.records,full).has("XE"));
const tab=publicThesisTableRows([{issuer:r}],map,new Map(),null,new Map(),new Map(),{standaloneArchives:true});
const links=renderThesisDownloads("XE");
for(const ref of Object.values(THESIS_DOWNLOADS.XE)) assert(tab.includes(ref.id)&&links.includes(ref.id));
for(const value of ["./reports/XE/index.html", "#sub-9-10-1","#sub-10-4","#report-documents",
                    "10,34","0,80","0,40","N/D","-40,02","-14,46","Sin capacidad","31/12/2026"])
 assert(tab.includes(value),value);
assert(!tab.includes("provisional")&&!tab.includes("133-TJXOmvy70x1TwgOVv4ItwbUpXoo42"));
const [header,line]=publicThesisCsv([{issuer:r}],map,new Map());
for(const [field,key] of Object.entries({
 precio_referencia_estudio:"referencePrice",bear_2031_cagr:"bearCagr",central_2031_cagr:"baseCagr",
 bull_2031_cagr:"bullCagr",precio_15pct:"priceFor15",
 objetivo_central_2031:"baseTarget"
}))assert.equal(line[header.indexOf(field)],r[key]??"N/D",field);
assert.equal(header.length,29);
assert(tab.includes("range=A25:H28")&&tab.includes("PREVISIÓN SUSPENDIDA"));
assert(tab.includes("Solo aritmético")&&tab.includes("Simulación condicionada"));
for(const k of ["objetivo_exito_extraordinario","cagr_exito_extraordinario"])assert.equal(line[header.indexOf(k)],"N/D");
assert(line[header.indexOf("motivo_exito_extraordinario")].includes("32 equivalentes"));
const [mixed,xe,other]=publicThesisCsv([{issuer:r},{issuer:map.get("NVDA")}],map,new Map());
assert.equal(xe[mixed.indexOf("fecha_objetivo")],"2031-12-31");
assert.equal(other[mixed.indexOf("fecha_objetivo")],map.get("NVDA").targetDate);
assert.equal(xe[mixed.indexOf("central_cagr")],r.baseCagr);
assert.equal(other[mixed.indexOf("objetivo_central")],map.get("NVDA").baseTarget);
"""], cwd=dist, check=True)
    print("XE · 9.4.7 · cuatro trayectorias, ficha, CSV, lector, archivo y descargas privadas verificados.")


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve())
