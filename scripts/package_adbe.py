"""Install the approved Adobe edition after the historical catalogue checks."""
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
EDITION = ROOT / "research/adbe/2026-12-15"
RECEIPT = "08004a1dd36cc5c20c1bc3e4ba6a4f59c50160fb5cca1a5d43ef942ebe198083"
PUBLIC = ("index.html", "modelo.py", "datos.json", "pruebas.py", "calculos.json", "validacion.json")


def check(ok, label):
    if not ok:
        raise ValueError("ADBE · " + label)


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
    receipt = EDITION / "validacion.json"
    check(sha(receipt) == RECEIPT, "recibo de publicación")
    seal = read(receipt)
    check(seal["files"] == {n: sha(EDITION / n) for n in (*PUBLIC[:-1], "entrega.json")}, "huellas")
    check([g["gate"] for g in seal["reviews"]] == ["G01", "G02", "G03", "G04", "G05"] and
          all(g["status"] == "PASS_WITH_RESERVATIONS" and re.fullmatch("[a-f0-9]{64}",g["sha256"])
              for g in seal["reviews"]), "dictámenes")
    snapshot = read(EDITION / "entrega.json")
    record, report, links = (snapshot[k] for k in ("record", "report", "downloads"))
    check(record["ticker"] == report["ticker"] == "ADBE" and report["publication_gate"] == "approved"
          and seal["version"] == report["version"] == "ADBE · 2026-12-15 · v2.1", "edición")
    check(record["referencePrice"] == 204.93 and record["referenceDate"] == "2026-12-14"
          and record["targetDate"] == "2031-11-28" and record["lastReview"] == "2026-12-15", "fechas")
    check(set(links) == {"pdf", "sheets"} and links["pdf"]["sha256"] == seal["pdf"]
          and links["sheets"]["gid"] == 226671723, "documentos privados")
    web = EDITION / "index.html"
    check(sha(web) == seal["web"], "lector")
    destinations = {"https://drive.google.com/file/d/" + links["pdf"]["id"] + "/view",
                    "https://docs.google.com/spreadsheets/d/" + links["sheets"]["id"] + "/edit#gid=226671723"}
    for n in (*PUBLIC, "entrega.json"):
        text = (EDITION / n).read_text(encoding="utf-8")
        check(not re.search(r"file://|/Users/|/private/tmp|\.xlsx|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|access_token|data:application/",text,re.I),n)
        google = set(re.findall(r'https://(?:docs|drive)\.google\.com/[^\s"<>]+',text))
        check(google == (destinations if n == "index.html" else set()), "enlaces autorizados")
    tree = Tree(web.read_text()).root
    verify_equations(tree)
    frame = load_thesis_framework()
    check(frame["version"] == report["framework_version"] == seal["framework"], "marco")
    keys = [n.attrs["data-mc-key"] for n in tree.all() if n.attrs.get("data-mc-key")]
    check(keys == [k for k, _ in positions(frame)] and len(set(keys)) == 389, "catálogo")
    ids = {n.id for n in tree.all() if n.id}
    check(all(a.attrs["href"][1:] in ids for a in tree.all("a") if a.attrs.get("href","").startswith("#")), "anclas")
    check(all("@IdeaLabES" in fig.text for fig in tree.all("figure")), "figuras")
    # Execute only the sealed, offline calculation in a fresh directory.
    expected = read(EDITION / "calculos.json")
    with tempfile.TemporaryDirectory() as tmp:
        for name in ("datos.json","modelo.py","pruebas.py"):
            shutil.copyfile(EDITION/name, Path(tmp)/name)
        for name in ("modelo.py", "pruebas.py"):
            subprocess.run([sys.executable,"-B",name],cwd=tmp,check=True,stdout=subprocess.DEVNULL)
        compare(expected,read(Path(tmp)/"calculos.json"))
        tests=read(Path(tmp)/"pruebas.json")
        check(len(tests)==179 and all(tests.values()), "escenarios de prueba")
    years = (date.fromisoformat(record["targetDate"]) - date.fromisoformat(record["referenceDate"])).days / 365.25
    for case, key in [("Bajista","bear"),("Central","base"),("Alcista","bull"),("Plan","base"),("Extraordinario","extraordinary")]:
        result = expected["cases"][case]
        last = result["annual"][-1]
        price = record[key+"Target"]
        compare(price, (result["ev"]+last["free"])/last["sh"],case)
        compare(price, result["p"],case)
        compare(record[key+"Cagr"], 100*((price/record["referencePrice"])**(1/years)-1),case)
    compare(record["priceFor15"], record["baseTarget"]/1.15**years)
    return snapshot, seal["web"]


def install(target, snapshot, web_hash):
    check(target.is_dir() and target != ROOT and (target/"data").is_dir(),"destino")
    folder=target/"reports/ADBE"
    folder.mkdir(exist_ok=True,parents=True)
    for name in PUBLIC:
        shutil.copyfile(EDITION/name,folder/name)
        check(sha(EDITION/name) == sha(folder/name),name)
    check(set(p.name for p in folder.iterdir()) == set(PUBLIC),"archivos públicos")
    for filename, key, slot in [("public-theses","records","record"),("thesis-reports","reports","report")]:
        path = target/"data"/(filename+".json")
        payload=read(path)
        matches=[i for i,v in enumerate(payload[key]) if v["ticker"]=="ADBE"]
        check(len(matches)==1 and payload[key][matches[0]].get("valuationPresentation" if key=="records" else "valuation_presentation")=="historical_under_review","versión de origen")
        others = [v for v in payload[key] if v["ticker"]!="ADBE"]
        payload[key][matches[0]]=snapshot[slot]
        if slot=="report":
            payload[key][matches[0]]["html_sha256"]=web_hash
        payload["published_as_of"]=max(payload["published_as_of"],"2026-12-15")
        path.write_text(json.dumps(payload,ensure_ascii=False,allow_nan=False,separators=(",",":"))+"\n")
        check(others == [v for v in read(path)[key] if v["ticker"]!="ADBE"],"otros emisores")
    # Preserve the frozen source map. Only replace Adobe in the distributable module.
    module=target/"src/thesis-report.mjs"
    src,n=re.subn(r'^ "ADBE":\{"xlsx":.*?\},$', ' "ADBE":'+json.dumps(snapshot["downloads"],separators=(",",":"))+',',module.read_text(),flags=re.M)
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
const map=new Map(cat.records.map(r=>[r.ticker,r])), r=map.get("ADBE"), tickers=new Set(map.keys());
const full=verifyFullReports(read("thesis-reports"),tickers,map.get("HIMS")?.reviewedHimsEdition);
assert.equal(full.get("ADBE").version,"ADBE · 2026-12-15 · v2.1");
assert(!verifyProvisionalReports(read("provisional-thesis-reports"),cat.records,full).has("ADBE"));
const docs=verifyOfficialThesisDocuments(cat.official_documents,tickers,cat.official_document_types);
const tab=publicThesisTableRows([{issuer:r}],map,new Map(),null,new Map(),docs,{standaloneArchives:true});
const links=renderThesisDownloads("ADBE");
for(const ref of Object.values(THESIS_DOWNLOADS.ADBE))assert(tab.includes(ref.id)&&links.includes(ref.id));
assert(!links.includes("Excel")&&!tab.includes("En revisión"));
for(const v of ["ADBE/index.html#e9.10.1","ADBE/index.html#e10.4","402,36","201,29","14,58","14,45","664,02","26,77","20,61","-1,55","Esperar","Sin fecha confirmada"])assert(tab.includes(v),v);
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
    print("ADBE · modelo reproducido, 389 posiciones, 179 comprobaciones, ficha, CSV y dos enlaces privados.")


if __name__=="__main__":
    install(Path(sys.argv[1]).resolve(), *verify())
