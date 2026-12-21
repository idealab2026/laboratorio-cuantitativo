"""Install the approved Meta edition after the historical catalogue checks."""
from pathlib import Path
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import date

from audit_thesis_standard import load_thesis_framework
from thesis_contract import Tree, digest, positions, verify_equations

ROOT = Path(__file__).resolve().parents[1]
EDITION = ROOT / "research/meta/2026-12-20"
RECEIPT = "c45e9de1335f03c57a60002f556b179876e17c001818098c0335d3f703adfdd7"
PUBLIC = ("index.html", "modelo.py", "mercado.py", "credito.json", "observado.json")


def check(ok, label):
    if not ok:
        raise ValueError("META · " + label)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    return digest(path.read_bytes())


def compare(a, b, where="modelo"):
    if isinstance(a, dict):
        check(a.keys() == b.keys(), where)
        for k in a:
            compare(a[k], b[k], where + "." + k)
    elif isinstance(a, list):
        check(len(a) == len(b), where)
        for i, v in enumerate(a):
            compare(v, b[i], f"{where}[{i}]")
    elif isinstance(a, float):
        check(math.isclose(a, b, rel_tol=1e-12, abs_tol=1e-9), where)
    else:
        check(a == b, where)


def verify():
    receipt = EDITION / "revision.json"
    check(sha(receipt) == RECEIPT, "recibo de publicación")
    seal = read(receipt)
    check(seal["files"] == {n: sha(EDITION / n) for n in (*PUBLIC, "entrega.json")}, "huellas")
    check([g["gate"] for g in seal["reviews"]] == ["G01", "G02", "G03", "G04", "G05"] and
          all(g["status"] in ("PASS", "PASS_WITH_RESERVATIONS") and re.fullmatch("[a-f0-9]{64}",g["sha256"])
              for g in seal["reviews"]), "dictámenes")
    snapshot = read(EDITION / "entrega.json")
    record, report, links = (snapshot[k] for k in ("record", "report", "downloads"))
    check(record["ticker"] == report["ticker"] == "META" and "publication_gate" not in report
          and seal["version"] == report["version"] == "META · 2026-12-20 · 9.4.6", "edición")
    check(record["referencePrice"] == 659.14 and record["referenceDate"] == "2026-12-14"
          and record["targetDate"] == "2031-12-31" and record["lastReview"] == "2026-12-20", "fechas")
    check(set(links) == {"pdf", "sheets"} and links["pdf"]["sha256"] == seal["pdf"]
          and links["sheets"]["gid"] == 946459, "documentos privados")
    web = EDITION / "index.html"
    check(sha(web) == seal["web"] == report["html_sha256"], "lector")
    check(seal["extraction"]["web"] == seal["web"] and seal["extraction"]["pdf"] == seal["pdf"]
          and seal["extraction"]["pages"] == 121 and seal["extraction"]["positions"] == 389
          and re.fullmatch("[a-f0-9]{64}", seal["extraction"]["sha256"]), "cotejo del informe")
    destinations = {"https://drive.google.com/file/d/" + links["pdf"]["id"] + "/view",
                    "https://docs.google.com/spreadsheets/d/" + links["sheets"]["id"] + "/edit#gid=946459"}
    sheet = next(u for u in destinations if u.startswith("https://docs."))
    destinations.update(sheet + "&amp;range=" + cell for cell in ("G7", "G9"))
    for n in (*PUBLIC, "entrega.json", "revision.json"):
        text = (EDITION / n).read_text(encoding="utf-8")
        check(not re.search(r"file://|/Users/|/private/tmp|\.xlsx|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|access_token|data:application/",text,re.I),n)
        google = set(re.findall(r'https://(?:docs|drive)\.google\.com/[^\s"<>]+',text))
        check(google == (destinations if n == "index.html" else set()), "enlaces autorizados")
    change = seal["format_revision"]
    check(change["same_page_charts"] == len(seal["editorial"]["figure_pages"]) == 48
          and change["independent_readback"] == seal["editorial"]["format_review"]
          and re.fullmatch("[a-f0-9]{64}", change["independent_readback"]), "adenda de formato")
    tree = Tree(web.read_text()).root
    verify_equations(tree)
    frame = load_thesis_framework()
    check(frame["version"] == report["framework_version"] == seal["framework"], "marco")
    keys = [n.attrs["data-mc-key"] for n in tree.all() if n.attrs.get("data-mc-key")]
    check(keys == [k for k, _ in positions(frame)] and len(set(keys)) == 389, "catálogo")
    ids = {n.id for n in tree.all() if n.id}
    check(all(a.attrs["href"][1:] in ids for a in tree.all("a") if a.attrs.get("href","").startswith("#")), "anclas")
    figures = list(tree.all("figure"))
    check(len(figures) == 48 and len(list(tree.all("table"))) == 154
          and all("@IdeaLabES" in fig.text for fig in figures), "tablas y figuras")
    attachments = [a.attrs["href"] for a in tree.all("a") if "download" in a.attrs]
    check(sorted(attachments) == sorted("./" + name for name in PUBLIC[1:]), "descargas")
    # Execute the pinned offline model and its financial consistency tests.
    with tempfile.TemporaryDirectory() as tmp:
        for name in PUBLIC[1:]:
            shutil.copyfile(EDITION / name, Path(tmp) / name)
        model = json.loads(subprocess.check_output([sys.executable, "-B", "mercado.py"], cwd=tmp))
    years = (date.fromisoformat(record["targetDate"]) - date.fromisoformat(record["referenceDate"])).days / 365.25
    check(model["sample"]==["2025Q2","2025Q3","2025Q4","2026Q1","2026Q2","2026Q3"], "histórico comparable")
    check([x["m"] for x in model["out"]]==[15,19,22,24], "múltiplos sobre EBIT")
    compare(model["out"][1]["dcf"],994.2348313850505)
    check(model["tests"]["Sin crédito"]["p"] is None and model["tests"]["Sin venta"]["p"] is None, "financiación")
    check(all(x["coverage"]>=19999.999 for x in model["out"]), "cobertura mensual")
    for result, key in zip(model["out"], ("bear", "base", "bull", "extraordinary")):
        price = record[key+"Target"]
        compare(price, (result["m"]*result["ebit"]+result["netCash"])/result["shares"], key)
        compare(price, result["p"], key)
        compare(record[key+"Cagr"], 100*((price/record["referencePrice"])**(1/years)-1), key)
    compare(record["priceFor15"], record["baseTarget"]/1.15**years)
    from g05_editorial import check_evidence
    check_evidence("META",web.read_text(),seal,record,links["pdf"],ROOT)
    tables = {t.attrs.get("data-mc-key"): t for t in tree.all("table")}
    def cells(key):
        table = tables["table:" + key]
        return [[td.text for td in tr.all("td")] for group in table.all("tbody") for tr in group.all("tr")]
    def number(txt):
        return float(txt.replace(".", "").replace(",", ".").replace("−","-").strip("×% "))
    rows = cells("official_exit")
    check(len(rows)==4, "escenarios de 9.5")
    for row, scenario in zip(rows,model["out"]):
        check(row[0]==scenario["name"] and row[-1]=="Condicionada", "caso y financiación")
        values = [scenario["ev"]/scenario["norm"], scenario["p"], 100*scenario["cagr"],
                  100*scenario["five"],scenario["entry"]]
        for i, value in enumerate(values,1):
            check(abs(number(row[i])-value) <= (.00000051 if i==1 else .00501), "9.5 · "+row[0])
    central = model["out"][1]
    cash, shares = central["netCash"], central["shares"]
    dcfev = central["dcf"] * shares - cash
    bridge = {row[0]:row[2:4] for row in cells("price_reconciliation")}
    for label, expected in {
        "FCF normalizado": [central["norm"]]*2,
        "EV / FCF normalizado": [dcfev/central["norm"],central["ev"]/central["norm"]],
        "Valor de empresa": [dcfev,central["ev"]],
        "Caja neta excedente": [cash]*2,
        "Capital ordinario": [dcfev+cash,central["ev"]+cash],
        "Acciones diluidas": [shares]*2,
        "Precio de salida": [central["dcf"],central["p"]],
        "Diferencia de precio": [0,(central["ev"]-dcfev)/shares],
        "Residual de conciliación": [0,0]
    }.items():
        check(all(abs(number(x)-y)<=.00501 for x,y in zip(bridge[label],expected)), "conciliación · "+label)
    for row, item in zip(cells("dcf_check"),model["out"]):
        compare(round(number(row[1]),2),round(item["ev"],2),row[0])
        compare(round(number(row[2]),2),round(item["dcf"]*item["shares"]-item["netCash"],2),row[0])
    report["publication_gate"] = "approved"
    return snapshot, seal["web"]


def web_edition(reviewed, catalogue):
    """Replace only the screen archive and add a shortcut in the reader header."""
    tree = Tree(reviewed).root
    old, = [e for e in tree.all("details") if e.id == "report-documents"]
    table, = [e for e in tree.all("table") if e.attrs.get("data-mc-key") == "table:document_index"]
    rows = []
    for tr in table.all("tr"):
        cells = [td.text for td in tr.all("td")]
        if not cells or cells[0] in ("IDC", "X", "V6", "A15", "CL110", "A35"):
            continue
        href, = [a.attrs["href"] for a in tr.all("a")]
        rows.append(dict(id=cells[0], title=cells[1], form=cells[2], date=cells[3], href=href))
    check(len(rows) == 106 and len(set(row["href"] for row in rows)) == 100, "índice de fuentes")
    files = catalogue["official_documents"]["records"]["META"]
    archive = subprocess.check_output(["node", "--input-type=module", "-e", """
import {metaWebArchive} from "./scripts/meta_sources.mjs";
import {readFileSync} from "node:fs";
process.stdout.write(metaWebArchive(...JSON.parse(readFileSync(0,"utf8"))));
"""], input=json.dumps([rows,files]).encode(), cwd=ROOT).decode()
    links = {a.attrs["href"] for li in Tree(archive).root.all("li") for a in li.all("a")}
    check(all(a.attrs["href"] in links for a in old.all("a")), "fuentes de portada")
    header = reviewed[:old.start]
    link = '<a href="#sub-10-4">Modelo y datos</a>'
    check(header.count(link) == 1, "acceso desde portada")
    shortcut = '<a href="#report-documents">Documentación oficial</a>'
    return header.replace(link,link+" "+shortcut) + archive + reviewed[old.end:]


def install(target, snapshot, web_hash):
    check(target.is_dir() and target != ROOT and (target/"data").is_dir(),"destino")
    folder=target/"reports/META"
    folder.mkdir(exist_ok=True,parents=True)
    for name in PUBLIC:
        shutil.copyfile(EDITION/name,folder/name)
        check(sha(EDITION/name) == sha(folder/name),name)
    check(set(p.name for p in folder.iterdir()) == set(PUBLIC),"archivos públicos")
    page = folder/"index.html"
    check(sha(page) == web_hash, "edición original")
    page.write_text(web_edition(page.read_text(),read(target/"data/public-theses.json")),encoding="utf-8")
    web_hash = sha(page)
    for filename, key, slot in [("public-theses","records","record"),("thesis-reports","reports","report")]:
        path = target/"data"/(filename+".json")
        payload=read(path)
        matches=[i for i,v in enumerate(payload[key]) if v["ticker"]=="META"]
        check(len(matches) == 1, "registro único")
        old = payload[key][matches[0]]
        if slot == "record":
            check(old["referenceDate"] == "2026-10-07" and old["baseTarget"] == 585.72, "ficha de origen")
        else:
            check(old["version"] == "V6 económica canónica · 5/5", "versión de origen")
        others = [v for v in payload[key] if v["ticker"]!="META"]
        payload[key][matches[0]]=snapshot[slot]
        if slot=="report":
            payload[key][matches[0]]["html_sha256"]=web_hash
        payload["published_as_of"]=max(payload["published_as_of"],"2026-12-20")
        path.write_text(json.dumps(payload,ensure_ascii=False,allow_nan=False,separators=(",",":"))+"\n")
        check(others == [v for v in read(path)[key] if v["ticker"]!="META"],"otros emisores")
    # Preserve the frozen source map. Only replace Meta in the distributable module.
    module=target/"src/thesis-report.mjs"
    src,n=re.subn(r'^ "META":\{"xlsx":.*?\},$', ' "META":'+json.dumps(snapshot["downloads"],separators=(",",":"))+',',module.read_text(),flags=re.M)
    check(n==1,"destino histórico ambiguo")
    module.write_text(src)
    for parent,dependency in [("src/site.mjs",module),("index.html",target/"src/site.mjs")]:
        page=target/parent
        src,n=re.subn(re.escape(dependency.name)+r"\?v=[a-f0-9]{12}",dependency.name+"?v="+sha(dependency)[:12],page.read_text())
        check(n==1,"versión de dependencias")
        page.write_text(src)
    subprocess.run(["node","--input-type=module","-e",r"""
import assert from "node:assert/strict";
import fs from "node:fs";
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv,verifyOfficialThesisDocuments} from "./src/public-theses.mjs";
import {verifyFullReports,renderThesisDownloads,verifyProvisionalReports,THESIS_DOWNLOADS} from "./src/thesis-report.mjs";
const read=name=>JSON.parse(fs.readFileSync("data/"+name+".json","utf8"));
const cat=read("public-theses");
verifyPublicTheses(cat);
const map=new Map(cat.records.map(r=>[r.ticker,r])), r=map.get("META"), tickers=new Set(map.keys());
const full=verifyFullReports(read("thesis-reports"),tickers,map.get("HIMS")?.reviewedHimsEdition);
assert.equal(full.get("META").version,"META · 2026-12-20 · 9.4.6");
assert(!verifyProvisionalReports(read("provisional-thesis-reports"),cat.records,full).has("META"));
const docs=verifyOfficialThesisDocuments(cat.official_documents,tickers,cat.official_document_types);
const tab=publicThesisTableRows([{issuer:r}],map,new Map(),null,new Map(),docs,{standaloneArchives:true});
assert(tab.includes("META/index.html#report-documents") && !tab.includes("thesis-document-list"));
const links=renderThesisDownloads("META");
for(const ref of Object.values(THESIS_DOWNLOADS.META))assert(tab.includes(ref.id)&&links.includes(ref.id));
assert(!links.includes("Excel")&&!tab.includes("En revisión"));
for(const v of ["META/index.html#e9.10.1","META/index.html#e10.4","357,61","670,66","15,40","659,14","25,04","30,71","Sin fecha confirmada"])assert(tab.includes(v),v);
const [csvHeaders,csvRow]=publicThesisCsv([{issuer:r}],map,new Map());
for(const [column,field] of [
  ["precio_referencia_estudio","referencePrice"],
  ["bear_2031_cagr","bearCagr"],
  ["central_2031_cagr","baseCagr"],
  ["bull_2031_cagr","bullCagr"],
  ["cagr_exito_extraordinario","extraordinaryCagr"],
  ["precio_15pct","priceFor15"],
  ["objetivo_central_2031","baseTarget"],
  ["objetivo_exito_extraordinario","extraordinaryTarget"]
]){
  assert(csvHeaders.includes(column),column);
  assert.equal(csvRow[csvHeaders.indexOf(column)],r[field],field);
}
"""],cwd=target,check=True)
    print("META · modelo reproducido, 389 posiciones, cuatro escenarios, ficha, CSV y dos enlaces privados.")


if __name__=="__main__":
    install(Path(sys.argv[1]).resolve(), *verify())
