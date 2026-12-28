"""Install only the reviewed Caterpillar edition and reconcile the public price table."""
from datetime import date
from statistics import median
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

EDITION = ROOT / "research/cat/2026-12-28"
VERSION = "CAT · 2026-12-28 · 9.4.7"


def verify_model(motor, row):
    """Rebuild the CAT equity bridge without using the scenario's own terminal price."""
    def same(a, b):
        return math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-8)

    price = row["referencePrice"]
    start, end = (date.fromisoformat(row[k]) for k in ("referenceDate", "targetDate"))
    years = (end - start).days / 365.25
    require(price == 588.78 and start == date(2026, 12, 24) and end == date(2031, 12, 31)
            and same(years, motor["referenceYears"]), "CAT · fecha de referencia y salida")
    history = motor["industrialHistory"]
    require([p["year"] for p in history] == list(range(2021, 2026)), "CAT · cierres fiscales")
    multiples = []
    for h in history:
        cash = ((h["ebit_industrial"] - h["interest_gross_industrial"]) * .77
                + h["da_industrial"] - h["maintenance_capex_idc_shortcut"] - h["delta_wc"])
        ev = (h["closing_price"] * h["yearend_basic_shares_approx_millions"]
              - h["fp_equity_including_nci"] + h["debt_gross_industrial"] - h["cash_industrial"]
              - h["loan_asset_assumption"] + h["consolidated_external_nci"])
        require(cash > 0 and same(cash, h["fcf_idc_tax23_gross_interest"])
                and same(ev/cash, h["multiple_idc"]), "CAT · múltiplo industrial")
        multiples.append(ev/cash)
    anchor = median(multiples)
    require(same(anchor, motor["anchor"]), "CAT · mediana de cierres")
    keys = ("bear", "base", "bull", "extraordinary")
    labels = ["Bajista", "Central", "Alcista", "Extraordinario"]
    assumptions = motor["inputs"]["casos"]
    groups = motor["sector"]["plan"]["valuation"]["groups"]
    require([r["name"] for r in motor["scenarios"]] == [a[0] for a in assumptions] == labels,
            "CAT · casos, incluido el estrés extraordinario")
    for key, case, spec in zip(keys, motor["scenarios"], assumptions):
        name, regime, capex, fin_margin, div_growth, forecast = spec
        require(case["kind"] == regime and [x["year"] for x in case["path"]] == list(range(2027, 2032))
                and len(forecast) == 5, "CAT · años y régimen " + name)
        relative = [groups[k]["cases"][regime]["multiple"] / groups[k]["cases"]["central"]["multiple"]
                    for k in ("motor", "equipo", "equipo", "motor")]
        prior = motor["inputs"]["inicio"]
        eps = (9429 + (sum(prior) * .185 - 11594 - 130) * .77) / 460.9
        shares, dividend, equity = 460.9, 6.52, 5431
        cash = 7102 - 1405 - 1.63 * 457.594174
        payments, flows = [], []
        for p, assumptions_year in zip(case["path"], forecast):
            *sales, margin = assumptions_year
            industry = sum(sales[:4])
            op = sum(sales) * margin
            net = (op - 500) * .77
            wc = max(0, industry - sum(prior[:4])) * .16
            book = max(equity, 5431 * sales[4] / 3950)
            idc = net - sales[4] * fin_margin - wc
            flow = net + industry * (.022 - capex) - wc - (book - equity)
            require(sales == p["x"] and min(sales) > 0 and same(sum(sales), p["sales"]) and
                    same(op, p["op"]) and same(net, p["net"]) and same(idc, p["idc"])
                    and same(flow, p["flow"]) and same(book, p["book"]), "CAT · operación " + name)
            residual = flow - shares * dividend
            buy = max(0, min(residual, cash + residual - 5000))
            cash += residual - buy
            shares = shares * 1.001 - buy / (20 * eps)
            require(cash >= 0 and shares > 0 and idc > 0 and same(buy, p["buy"]) and
                    same(cash, p["cash"]) and same(shares, p["shares"]), "CAT · capital " + name)
            eps, prior, equity = net / shares, sales, book
            multiple = anchor * sum(v * f for v, f in zip(sales[:4], relative)) / industry
            bridge = cash - 10949 + 500 + book
            target = (idc * multiple + bridge) / shares
            require(same(multiple, p["mult"]) and same(bridge, p["bridge"])
                    and same(target, p["price"]), "CAT · valor industrial y financiera " + name)
            payments.append(dividend)
            flows.append(flow)
            dividend *= 1 + div_growth
        annual = (target / price)**(1 / years) - 1
        require(same(target, case["price"]) and same(annual, case["cagr"]) and
                same(target, row[key+"Target"]) and same(100 * annual, row[key+"Cagr"])
                and same(target / 1.15**years, case["entry"]), "CAT · precio y CAGR " + name)

        def present(stream, terminal, rate):
            return sum(value / (1 + rate)**(years - 4 + j) for j, value in enumerate(stream)) + terminal / (1 + rate)**years

        terminal = net * 1.03 * (1 - .03 / .20) / (.10 - .03)
        require(same(price, present(payments, target, case["irr"])) and
                same(case["dcf"], terminal / shares) and same(case["pv"], present(flows, terminal, .10) / 460.9),
                "CAT · dividendos y contraste por descuento " + name)
    require(same(row["priceFor15"], row["baseTarget"] / 1.15**years) and
            same(motor["sector"]["relative"]["noPremium"], motor["scenarios"][1]["parity"]),
            "CAT · entrada y paridad sectorial")
    require(len(motor["serieIndustrial"]) == 20 and len(motor["sensibilidad"]) == 12
            and len(motor["mercado"]["movil36"]) == 25 and len(motor["fuentes"]) == 107,
            "CAT · fuentes, histórico y contraste")



def install(dist):
    require(dist.is_dir() and dist != ROOT and (dist/"data").is_dir(), "CAT · destino")
    doc = read(EDITION/"entrega.json")
    receipt = EDITION/"validacion.json"
    seal = read(receipt)
    report = dict(doc["report"], publication_gate="approved")
    row, links = doc["record"], doc["downloads"]
    require(report["ticker"] == row["ticker"] == "CAT" and report["version"] == seal["version"] == VERSION
            and report["html_sha256"] == seal["web"]
            and sha(receipt) == read(ROOT/"docs/G05_EDITIONS.json")["CAT"]["sha256"], "CAT · edición")
    require(seal["files"] == {f:sha(EDITION/f) for f in ("index.html","calculos.json","entrega.json")},
            "CAT · expediente modificado")
    require(links["sheets"]["mime"] == "application/vnd.google-apps.spreadsheet"
            and links["sheets"]["gid"] == 226671723 and links["pdf"]["bytes"] == 7133518, "CAT · destinos")
    web = (EDITION/"index.html").read_text()
    check_evidence("CAT", web, seal, row, links["pdf"], dist)
    thesis_archive.verify("CAT", web, seal)
    verify_model(read(EDITION/"calculos.json"), row)
    folder = dist / "reports/CAT"
    folder.mkdir(parents=True, exist_ok=False)
    for name in (*seal["files"], "validacion.json"):
        content = (EDITION/name).read_text()
        content = content.replace("https://docs.google.com/spreadsheets/d/"+links["sheets"]["id"]+"/edit","")
        content = content.replace("https://drive.google.com/file/d/"+links["pdf"]["id"]+"/view","")
        require(not re.search(r"(?:drive|docs)\.google\.com|file:/{2}|/Users/|/private/tmp/|\.xlsx|"
                              r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|access_token|data:application/", content, re.I),
                "CAT · referencia privada en " + name)
        if name in ("index.html", "calculos.json", "validacion.json"):
            shutil.copyfile(EDITION/name, folder/name)
            require(sha(folder/name) == sha(EDITION/name), "CAT · copia " + name)
    thesis_growth.check_growth(receipt, "CAT", dist, seal, row)
    thesis_sector.edition(ROOT, "CAT", receipt, folder, web, row)
    require(not any(r["ticker"] == "CAT" for r in read(dist/"data/provisional-thesis-reports.json")["reports"]),
            "CAT · edición provisional duplicada")
    for name, key in (("public-theses","records"), ("thesis-reports","reports")):
        path = dist/"data"/(name+".json")
        payload = read(path)
        matches = [r for r in payload[key] if r["ticker"] == "CAT"]
        others = [r for r in payload[key] if r["ticker"] != "CAT"]
        # CAT already has both an October article and a December amendment to its row.
        previous = {
            "records": "5c3fd289e9a6cd69920d950fcec1d6b9ee01c6b15504a3db3899e67f9d5a31e8",
            "reports": "89c7bdab53ab444672e2d511cf42fb8b823ed5fb28d71b1bb2201b9a5917a2b0",
        }
        require(len(matches) == 1 and fingerprint(matches[0]) == previous[key], "CAT · edición de partida")
        replacement = row if key == "records" else report
        payload[key] = [replacement if r["ticker"] == "CAT" else r for r in payload[key]]
        payload["published_as_of"] = max(payload["published_as_of"], report["document_date"])
        path.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",",":"))+"\n")
        require(others == [r for r in read(path)[key] if r["ticker"] != "CAT"], "CAT · otros emisores")
    module = dist/"src/thesis-report.mjs"
    src = module.read_text()
    legacy = [line for line in src.splitlines() if line.startswith(' "CAT":')]
    require(len(legacy) == 1 and '1M6tQx-boviwcOa62KUdpR5E0mbOmR82N' in legacy[0]
            and '1KRU5QE-uHYfyw6zWnQNCTv-4VelneNG7' in legacy[0], "CAT · destino histórico ambiguo")
    module.write_text(src.replace(legacy[0], ' "CAT":'+json.dumps(links,separators=(",",":"))+','))
    for parent, dependency in (("src/site.mjs",module), ("index.html",dist/"src/site.mjs")):
        path = dist/parent
        text, count = re.subn(re.escape(dependency.name)+r"\?v=[0-9a-f]{12}",
                              dependency.name+"?v="+sha(dependency)[:12], path.read_text())
        require(count == 1, "CAT · versiones del lector")
        path.write_text(text)
    subprocess.run(["node","--input-type=module","-e", r"""
import assert from "node:assert/strict";
import fs from "node:fs";
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv,publicThesisDetail} from "./src/public-theses.mjs";
import {verifyFullReports,verifyProvisionalReports,renderThesisDownloads,THESIS_DOWNLOADS,partitionThesisResearch} from "./src/thesis-report.mjs";
const read=name=>JSON.parse(fs.readFileSync("data/"+name+".json","utf8"));
const cat=read("public-theses");
verifyPublicTheses(cat);
const map=new Map(cat.records.map(r=>[r.ticker,r])), r=map.get("CAT");
const full=verifyFullReports(read("thesis-reports"),new Set(map.keys()),map.get("HIMS")?.reviewedHimsEdition);
assert.equal(full.get("CAT").version,"CAT · 2026-12-28 · 9.4.7");
assert.equal(partitionThesisResearch(full.get("CAT")).length,13);
assert(!verifyProvisionalReports(read("provisional-thesis-reports"),cat.records,full).has("CAT"));
const tab=publicThesisTableRows([{issuer:r}],map,new Map(),null,new Map(),new Map(),{standaloneArchives:true});
const links=renderThesisDownloads("CAT");
for(const ref of Object.values(THESIS_DOWNLOADS.CAT)) assert(tab.includes(ref.id)&&links.includes(ref.id));
for(const value of ["./reports/CAT/index.html", "#sub-9-10-1","#sub-10-4","#report-documents",
                    "588,78","866,14","429,51","7,99","15,64","17,95","22,86","Solo estrés","04/02/2027"])
 assert(tab.includes(value),value);
assert(!tab.includes("provisional")&&!tab.includes("1M6tQx-boviwcOa62KUdpR5E0mbOmR82N"));
const [header,line]=publicThesisCsv([{issuer:r}],map,new Map());
for(const [field,key] of Object.entries({
 precio_referencia_estudio:"referencePrice",bear_2031_cagr:"bearCagr",central_2031_cagr:"baseCagr",
 bull_2031_cagr:"bullCagr",cagr_exito_extraordinario:"extraordinaryCagr",precio_15pct:"priceFor15",
 objetivo_central_2031:"baseTarget",objetivo_exito_extraordinario:"extraordinaryTarget"
}))assert.equal(line[header.indexOf(field)],r[key],field);
assert(publicThesisDetail(r,null).includes("CAGR central 2031"));
const [mixed,catRow,other]=publicThesisCsv([{issuer:r},{issuer:map.get("NVDA")}],map,new Map());
assert.equal(catRow[mixed.indexOf("fecha_objetivo")],"2031-12-31");
assert.equal(other[mixed.indexOf("fecha_objetivo")],map.get("NVDA").targetDate);
assert.equal(catRow[mixed.indexOf("central_cagr")],r.baseCagr);
assert.equal(other[mixed.indexOf("objetivo_central")],map.get("NVDA").baseTarget);
assert(!tab.includes("1KRU5QE-uHYfyw6zWnQNCTv-4VelneNG7")&&!tab.includes("679,07"));
"""], cwd=dist, check=True)
    print("CAT · 9.4.7 · cuatro trayectorias, ficha, CSV, lector, archivo y descargas privadas verificados.")


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve())
