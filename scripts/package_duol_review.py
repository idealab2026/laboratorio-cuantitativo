"""Install the owner-authorized DUOL reading copy, separate from approved reports."""
import json
import re
import subprocess
import sys
from pathlib import Path

from audit_thesis_standard import validate_epigraph_progress
from g05_editorial import ROOT, check_web, read, sha
from g05_reader import render_checks
from thesis_contract import Tree, compact, require

SOURCE = ROOT / "research/duol/2026-12-20/index.html"
WEB_SHA = "0a0f67cb7145dd1d53b915da6daab9310487a2c5cb8e36a0c21754f98d48c3c5"
DATE = "2026-12-20"
SYMBOL = "DUOL"
STATUS = "PROVISIONAL · 9.4.6 · G01 PENDIENTE"


def save(path, doc):
    path.write_text(json.dumps(doc, ensure_ascii=False, allow_nan=False, separators=(",", ":"))+"\n",
                    encoding="utf-8")


def progress(tree):
    """Derive the provisional catalogue from the same narrative as the web reader."""
    sources = {}
    sections = []
    annual = "https://www.sec.gov/Archives/edgar/data/1562088/000162828026012494/duol-20251231.htm"
    number = None
    for node in tree.all("h3", "h4", "span"):
        key = node.attrs.get("data-mc-key", "")
        if key.startswith(("part:", "main:")):
            require(number is None, "DUOL · párrafo ausente")
            number = key.split(":")[1]
        if not node.has("source-links"):
            continue
        para = node.parent
        require(number and para.tag == "p" and para.inner.endswith(node.raw), "DUOL · texto sin título")
        body = compact(para.text.removesuffix(node.text))
        refs = []
        # The catalogue accepts SEC identifiers. The full reader carries the
        # exact non-filing sources (quotes, interviews and archive) inline.
        links = [(a.attrs["href"], a.text.replace(" ↗", "")) for a in node.all("a")
                 if a.attrs["href"].startswith("https://www.sec.gov/Archives/")]
        if not links:
            links = [(annual, "Duolingo · identificación del emisor en el 10-K de 2025")]
        for url, title in links:
            if url not in sources:
                sources[url] = {"id": "SEC-"+str(len(sources)+1), "url": url, "title": title,
                                "locator": "Véanse el documento del emisor y las fuentes específicas junto a cada apartado del lector de DUOL."}
            ref = sources[url]["id"]
            if ref not in refs:
                refs.append(ref)
        sections.append(dict(id=number, status="developed", body=body, refs=refs, tables=[]))
        number = None
    require(len(sections) == 187 and not number, "DUOL · epígrafes sin registrar")
    return dict(ticker=SYMBOL, format="epigraph_progress_v1", publication_gate="pending",
                gate_status="0/5", document_date=DATE, epigraphs=sections,
                evidence_sources=list(sources.values()))


def public_tables(tree):
    # Only export values visible in this article. No files from the private workbook.
    tables = {}
    for table in tree.all("table"):
        key = table.attrs.get("data-mc-key", "")
        if key.startswith("table:"):
            tables[key[6:]] = [[c.text for c in row.all("th", "td")] for row in table.all("tr")]
    formulas = [e.text for e in tree.all("annotation") if e.attrs.get("encoding") == "application/x-tex"]
    require(len(tables) == 154 and len(formulas) == 31, "DUOL · tablas y ecuaciones")
    require([r[2] for r in tables["official_exit"][1:]] == ["73,63","190,82","323,61","498,30"],
            "DUOL · escenarios provisionales")
    return dict(ticker=SYMBOL, version="9.4.6", fecha=DATE, estado="Provisional · sin ratificar",
                tablas=tables, formulas_latex=formulas)


def install(dist):
    require(dist.is_dir() and dist != ROOT, "DUOL · destino")
    require(sha(SOURCE) == WEB_SHA, "DUOL · versión de lectura")
    article = SOURCE.read_text(encoding="utf-8")
    require(not re.search(r"(?:drive|docs)\.google\.com|file:/{2}|[/]Users/|[/]private/tmp/|\.xlsx|"
                          r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|access_token|data:application/", article, re.I),
            "DUOL · referencia privada")
    tree = Tree(article).root
    check = check_web(SYMBOL, article, dist)
    require(check["web"] == WEB_SHA and check["positions"] == 389 and check["chapters"] == 13,
            "DUOL · marco")
    require([e.attrs["href"] for e in tree.all("a") if "download" in e.attrs] == ["./datos.json"],
            "DUOL · descarga ajena al análisis")
    catalogue = dist / "data/public-theses.json"
    provisional = dist / "data/provisional-thesis-reports.json"
    official = dist / "data/thesis-reports.json"
    before = sha(official)
    cat, pending = read(catalogue), read(provisional)
    require(not any(item["ticker"] == SYMBOL for item in pending["reports"]+read(official)["reports"]),
            "DUOL · ya hay una edición instalada")
    row, = [r for r in cat["records"] if r["ticker"] == SYMBOL]
    require(row["thesisStatus"] == "INVESTIGACIÓN ABIERTA · G01 PENDIENTE" and
            row["referencePrice"] is None and row["recordedPrice"] is None, "DUOL · ficha de partida")
    row.update(thesisStatus=STATUS, classification="TESIS EN REVISIÓN",
               summary="Edición provisional del 20 de diciembre de 2026. Las cinco revisiones independientes están pendientes.",
               briefComment="Edición 9.4.6 disponible para lectura. Escenarios sin ratificar.")
    item = progress(tree)
    validate_epigraph_progress(item, row)
    pending["reports"].append(item)
    pending["published_as_of"] = max(pending.get("published_as_of", ""), DATE)
    cat["published_as_of"] = max(cat["published_as_of"], DATE)
    folder = dist / "revision/DUOL"
    folder.mkdir(parents=True, exist_ok=False)
    (folder/"index.html").write_bytes(SOURCE.read_bytes())
    save(folder/"datos.json", public_tables(tree))
    save(catalogue, cat)
    save(provisional, pending)
    require(sha(official) == before and sha(folder/"index.html") == WEB_SHA, "DUOL · instalación")
    subprocess.run(["node","--input-type=module","-e",r"""
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv} from "./src/public-theses.mjs";
import {verifyFullReports,verifyProvisionalReports,THESIS_DOWNLOADS} from "./src/thesis-report.mjs";
const read=name=>JSON.parse(readFileSync("data/"+name+".json","utf8"));
const cat=read("public-theses");
verifyPublicTheses(cat);
const map=new Map(cat.records.map(r=>[r.ticker,r])), r=map.get("DUOL");
const full=verifyFullReports(read("thesis-reports"),new Set(map.keys()),map.get("HIMS")?.reviewedHimsEdition);
const item=verifyProvisionalReports(read("provisional-thesis-reports"),cat.records,full).get("DUOL");
assert(!full.has("DUOL") && !THESIS_DOWNLOADS.DUOL);
assert.equal(item.gate_status,"0/5");
assert.equal(item.publication_gate,"pending");
assert.equal(item.epigraphs.length,187);
const html=publicThesisTableRows([{issuer:r}],map,new Map(),null);
assert(html.includes("./revision/DUOL/index.html") && html.includes("Leer tesis provisional"));
const [csvHeaders,csvRow]=publicThesisCsv([{issuer:r}],map,new Map());
for(const key of ["precio_referencia_estudio", "bear_2031_cagr", "central_2031_cagr", "bull_2031_cagr", "cagr_exito_extraordinario", "precio_15pct", "objetivo_central_2031", "objetivo_exito_extraordinario"])
  assert.equal(csvRow[csvHeaders.indexOf(key)],"N/D",key);
"""], cwd=dist, check=True)
    render_checks(dist, SYMBOL, provisional=True)
    print("DUOL · lectura provisional 9.4.6 · 0/5 · 389 posiciones · sin valoración oficial", WEB_SHA)


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve())
