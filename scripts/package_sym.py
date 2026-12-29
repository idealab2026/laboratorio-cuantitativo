"""Install only the reviewed Symbotic edition and reconcile the public price table."""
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

EDITION = ROOT / "research/sym/2026-12-29"
VERSION = "SYM · 2026-12-29 · 9.4.7"


def verify_model(motor, row):
    """Check all ordinary sales-to-equity bridges and the separate expansion test."""
    def same(a, b):
        return math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-8)

    price = row["referencePrice"]
    start, end = (date.fromisoformat(row[k]) for k in ("referenceDate", "targetDate"))
    years = (end - start).days / 365.2425
    require(price == 33.23 and start == date(2026, 12, 28) and end == date(2031, 9, 27)
            and motor["record"] == row and same(motor["years"], years), "SYM · corte y referencia")
    require(len(motor["stress"]) == 126 and len(motor["fuentes"]) == 91
            and len(motor["tablas"]) == 154, "SYM · fuentes, tensiones y tablas")
    for case in ("Bear", "Base", "Bull"):
        x = motor["cases"][case]
        require(x["funded"] and x["minimum"] >= 500 and x["gap"] == x["external"] == 0,
                "SYM · financiación condicional " + case)
        core = x["annual"][-1]["sales"] - x["annual"][-1]["exol_sales"]
        target = (core * x["ratio"] + x["bridge"]) / x["shares"]
        require(same(core, x["core"]) and target < 41.9719 and same(target, x["target"])
                and same(target, row[case.lower()+"Target"])
                and same(100*((target/price)**(1/years)-1), row[case.lower()+"Cagr"]),
                "SYM · precio y retorno " + case)
        for rate in (.10, .15, .20):
            entry = target / (1 + rate)**years
            require(same(entry, x["returns"]["entries"][str(rate)]), "SYM · entrada " + case)
            if case == "Base" and rate == .15:
                require(same(row["priceFor15"], entry), "SYM · referencia de entrada")
    require(row["extraordinaryStatus"] == "not_modelled" and "extraordinaryTarget" not in row
            and "extraordinaryCagr" not in row and motor["extraordinary"]["official"] is None
            and motor["cases"]["Base"]["fcff_core"] < 0 and motor["cases"]["Base"]["price_dcf"] is None
            and any(s["minimum"] < 500 and s["target"] is None for s in motor["stress"]),
            "SYM · expansión sin precio, DCF y suspensión de valoración")
    base = motor["cases"]["Base"]
    # Reprice the same business under each benchmark. Exercise changes both cash and shares.
    controls = motor["controles"][0]["values"]
    scenarios = motor["tablas"]["cash_exit_sensitivity"]
    require(len(scenarios) == 12 and len(controls) == 15, "SYM · cobertura de 9.4.7")
    for r, case in zip((80,81,87,88,82,83,84,89,90,91,92,93), scenarios):
        multiple = controls[r-79][1]
        equity = base["core"] * multiple + base["bridge"]
        units = base["shares"]
        if equity / units > 41.9719:
            equity += 11.43436 * 41.9719
            units += 11.43436
        exit_price = equity / units
        required = exit_price / (1.15 ** years)
        require(same(multiple, case[1]) and same(exit_price, case[2]) and same(required, case[4])
                and same(exit_price, controls[r-79][2]) and same(required, controls[r-79][4])
                and same((exit_price / price)**(1 / years) - 1, controls[r-79][3]),
                "SYM · contraste de múltiplo y derechos " + case[0])
    for mid, low, high in ((0,5,6), (1,7,8), (9,10,11)):
        require(same(scenarios[mid][1]*.8, scenarios[low][1])
                and same(scenarios[mid][1]*1.2, scenarios[high][1]), "SYM · bandas de sensibilidad")
    subprocess.run([sys.executable, "-IB", str(EDITION / "reproducir.py")], check=True)


def install(dist):
    require(dist.is_dir() and dist != ROOT and (dist/"data").is_dir(), "SYM · destino")
    doc = read(EDITION/"entrega.json")
    receipt = EDITION/"validacion.json"
    seal = read(receipt)
    report = dict(doc["report"], publication_gate="approved")
    row, links = doc["record"], doc["downloads"]
    require(report["ticker"] == row["ticker"] == "SYM" and report["version"] == seal["version"] == VERSION
            and report["html_sha256"] == seal["web"]
            and sha(receipt) == read(ROOT/"docs/G05_EDITIONS.json")["SYM"]["sha256"], "SYM · edición")
    require(seal["files"] == {f:sha(EDITION/f) for f in ("index.html","calculos.json","entrega.json","reproducir.py")},
            "SYM · expediente modificado")
    require(links["sheets"]["mime"] == "application/vnd.google-apps.spreadsheet"
            and links["sheets"]["gid"] == 226671723 and links["pdf"]["bytes"] == 6743232, "SYM · destinos")
    web = (EDITION/"index.html").read_text()
    check_evidence("SYM", web, seal, row, links["pdf"], dist)
    thesis_archive.verify("SYM", web, seal)
    verify_model(read(EDITION/"calculos.json"), row)
    folder = dist / "reports/SYM"
    folder.mkdir(parents=True, exist_ok=False)
    for name in (*seal["files"], "validacion.json"):
        content = (EDITION/name).read_text()
        content = content.replace("https://docs.google.com/spreadsheets/d/"+links["sheets"]["id"]+"/edit","")
        content = content.replace("https://drive.google.com/file/d/"+links["pdf"]["id"]+"/view","")
        require(not re.search(r"(?:drive|docs)\.google\.com|file:/{2}|/Users/|/private/tmp/|\.xlsx|"
                              r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|access_token|data:application/", content, re.I),
                "SYM · referencia privada en " + name)
        if name in ("index.html", "calculos.json", "reproducir.py", "validacion.json"):
            shutil.copyfile(EDITION/name, folder/name)
            require(sha(folder/name) == sha(EDITION/name), "SYM · copia " + name)
    thesis_growth.check_growth(receipt, "SYM", dist, seal, row)
    thesis_sector.edition(ROOT, "SYM", receipt, folder, web, row)
    require(not any(r["ticker"] == "SYM" for r in read(dist/"data/provisional-thesis-reports.json")["reports"]),
            "SYM · edición provisional duplicada")
    for name, key in (("public-theses","records"), ("thesis-reports","reports")):
        path = dist/"data"/(name+".json")
        payload = read(path)
        matches = [r for r in payload[key] if r["ticker"] == "SYM"]
        others = [r for r in payload[key] if r["ticker"] != "SYM"]
        # Only the reviewed December 5 edition can be replaced by this migration.
        previous = {
            "records": "9b98e678a8c42579bb404c7f18d77953583dc8bcde1d5546f9a8ecf6af059db1",
            "reports": "b9a0d3628a3df1db7fceff3c78b4cee6e645a9d0e65ee0e6c3d61b2ae257d66c",
        }
        require(len(matches) == 1 and fingerprint(matches[0]) == previous[key], "SYM · edición de partida")
        replacement = row if key == "records" else report
        payload[key] = [replacement if r["ticker"] == "SYM" else r for r in payload[key]]
        payload["published_as_of"] = max(payload["published_as_of"], report["document_date"])
        path.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",",":"))+"\n")
        require(others == [r for r in read(path)[key] if r["ticker"] != "SYM"], "SYM · otros emisores")
    module = dist/"src/thesis-report.mjs"
    src = module.read_text()
    legacy = [line for line in src.splitlines() if line.startswith(' "SYM":')]
    require(len(legacy) == 1 and '1wEWCTETt3gN0S_5bt2aXIsKYz071ptHr' in legacy[0]
            and '1JzqmsKeT7PT32PJg6BbnSBoOqEYL4-SE' in legacy[0], "SYM · destino histórico ambiguo")
    module.write_text(src.replace(legacy[0], ' "SYM":'+json.dumps(links,separators=(",",":"))+','))
    for parent, dependency in (("src/site.mjs",module), ("index.html",dist/"src/site.mjs")):
        path = dist/parent
        text, count = re.subn(re.escape(dependency.name)+r"\?v=[0-9a-f]{12}",
                              dependency.name+"?v="+sha(dependency)[:12], path.read_text())
        require(count == 1, "SYM · versiones del lector")
        path.write_text(text)
    subprocess.run(["node","--input-type=module","-e", r"""
import assert from "node:assert/strict";
import fs from "node:fs";
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv,publicThesisDetail} from "./src/public-theses.mjs";
import {verifyFullReports,verifyProvisionalReports,renderThesisDownloads,THESIS_DOWNLOADS,partitionThesisResearch} from "./src/thesis-report.mjs";
const read=name=>JSON.parse(fs.readFileSync("data/"+name+".json","utf8"));
const catalogue=read("public-theses");
verifyPublicTheses(catalogue);
const map=new Map(catalogue.records.map(r=>[r.ticker,r])), r=map.get("SYM");
const full=verifyFullReports(read("thesis-reports"),new Set(map.keys()),map.get("HIMS")?.reviewedHimsEdition);
assert.equal(full.get("SYM").version,"SYM · 2026-12-29 · 9.4.7");
assert.equal(partitionThesisResearch(full.get("SYM")).length,13);
assert(!verifyProvisionalReports(read("provisional-thesis-reports"),catalogue.records,full).has("SYM"));
const tab=publicThesisTableRows([{issuer:r}],map,new Map(),null,new Map(),new Map(),{standaloneArchives:true});
const links=renderThesisDownloads("SYM");
for(const ref of Object.values(THESIS_DOWNLOADS.SYM)) assert(tab.includes(ref.id)&&links.includes(ref.id));
for(const value of ["./reports/SYM/index.html", "#sub-9-10-1","#sub-10-4","#report-documents",
                    "33,23","7,91","4,07","-26,09","-40,56","-18,79","Sin estimar","5/5"])
 assert(tab.includes(value),value);
assert.equal(r.nextEarningsStatus,"estimated");
assert.equal(r.nextEarningsDate,"2027-02-03");
assert(!tab.includes("provisional")&&!tab.includes("1wEWCTETt3gN0S_5bt2aXIsKYz071ptHr"));
const [header,line]=publicThesisCsv([{issuer:r}],map,new Map());
for(const [field,key] of Object.entries({
 precio_referencia_estudio:"referencePrice",bear_2031_cagr:"bearCagr",central_2031_cagr:"baseCagr",
 bull_2031_cagr:"bullCagr",precio_15pct:"priceFor15",
 objetivo_central_2031:"baseTarget"
}))assert.equal(line[header.indexOf(field)],r[key],field);
for(const k of ["cagr_exito_extraordinario","objetivo_exito_extraordinario"])
 assert.equal(line[header.indexOf(k)],"N/D");
assert.equal(line[header.indexOf("estado_exito_extraordinario")],"Sin estimar");
assert.equal(line[header.indexOf("motivo_exito_extraordinario")],r.extraordinaryNote);
assert(publicThesisDetail(r,null).includes("CAGR central 2031"));
const [mixed,symRow,other]=publicThesisCsv([{issuer:r},{issuer:map.get("NVDA")}],map,new Map());
assert.equal(symRow[mixed.indexOf("fecha_objetivo")],"2031-09-27");
assert.equal(other[mixed.indexOf("fecha_objetivo")],map.get("NVDA").targetDate);
assert.equal(symRow[mixed.indexOf("central_cagr")],r.baseCagr);
assert.equal(other[mixed.indexOf("objetivo_central")],map.get("NVDA").baseTarget);
assert(!tab.includes("1JzqmsKeT7PT32PJg6BbnSBoOqEYL4-SE")&&!tab.includes("10,29"));
"""], cwd=dist, check=True)
    print("SYM · 9.4.7 · tres escenarios y expansión sin objetivo, ficha, CSV, lector, archivo y descargas privadas verificados.")


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve())
