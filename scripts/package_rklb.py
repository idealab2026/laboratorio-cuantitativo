"""Verify the independently reviewed RKLB delivery before installing it on Pages."""
import csv
import math
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from audit_thesis_standard import Audit, load_thesis_framework, extract_numeric_tokens
from thesis_contract import Tree, verify_equations, positions, digest

ROOT = Path(__file__).resolve().parents[1]
EDITION = ROOT / "research/rklb-20261215"
WEB = "50de23390cd6a1619eafdf4fd51d8eb0646628b28b98f3616d257693ad7d7837"
PDF = "c0bbc60887b0caaa8b3221007ff2bb04e1b5b4895be2d967db8524dd140c22fd"
MODEL = "42204f22f57f4df4d6e57e192d1b02eb2631e753f5c192269c5b75575b56d83d"
VERSION = "2026-12-15.1"


def check(ok, label):
    if not ok:
        raise ValueError("RKLB · " + label)


def sha(path):
    return digest(path.read_bytes())


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))+"\n", encoding="utf-8")


def reproduce(engine, name, value):
    actual=engine/name
    if sha(actual)==value:
        return
    # Python 3.12 changed summation of floats. Check every field against the signed CSV.
    expected=EDITION/"resultados"/name
    check(name.endswith(".csv") and sha(expected)==value,"referencia de "+name)
    def rows(path):
        with path.open(encoding="utf-8-sig",newline="") as handle:
            return list(csv.reader(handle))
    a,b=rows(actual),rows(expected)
    check(len(a)==len(b),"filas de "+name)
    for i,(r,s) in enumerate(zip(a,b)):
        check(len(r)==len(s),"columnas de "+name)
        for j,(x,y) in enumerate(zip(r,s)):
            if x!=y:
                check(math.isfinite(float(x)) and math.isclose(float(x),float(y),rel_tol=1e-12,abs_tol=1e-10),
                      f"{name}, fila {i+1}, columna {j+1}")


def verify():
    receipt = read(EDITION / "entrega.json")
    names = {p.relative_to(EDITION).as_posix() for p in EDITION.rglob("*") if p.is_file()} - {"entrega.json"}
    check(receipt["files"] == {name: sha(EDITION/name) for name in sorted(names)}, "cambió una pieza revisada")
    for name in names:
        check(Path(name).suffix in {".json", ".html", ".py", ".md", ".csv"}, "formato no permitido")
        if name != "destinos.json":
            check(not re.search(r'drive\.google\.com|docs\.google\.com|/Users/|gmail\.com|file://|github_pat_|ghp_[A-Za-z0-9]{20,}',
                                (EDITION/name).read_text(), re.I), "enlace de trabajo o identificador privado")
    check(sha(EDITION/"index.html") == WEB and sha(EDITION/"manifest.json") == MODEL, "edición o motor")
    model = read(EDITION/"manifest.json")
    check(model["web"] == WEB and model["pdf"] == PDF, "huellas")
    links = read(EDITION/"destinos.json")
    check(set(links) == {"pdf","sheets"} and links["pdf"]["sha256"] == PDF and
          links["pdf"]["bytes"] == 3462459 and links["sheets"]["gid"] == 226671723 and
          links["sheets"]["mime"] == "application/vnd.google-apps.spreadsheet", "destinos")
    check(len({v["id"] for v in links.values()}) == 2 and
          all(re.fullmatch(r"[\w-]{25,80}", v["id"]) for v in links.values()), "tipo de enlace")
    for name, value in model["control"].items():
        check(sha(EDITION / name) == value, name)
    check(model["inputs"] == {p.name:sha(p) for p in (EDITION/"modelo").iterdir()}, "entradas")
    # Execute only the signed data-free code from the reviewed model. No network or private files.
    with tempfile.TemporaryDirectory() as t:
        engine = Path(t)/"modelo"
        shutil.copytree(EDITION/"modelo",engine)
        subprocess.run([sys.executable,"-B", "replicar.py"], cwd=engine, check=True, stdout=subprocess.DEVNULL)
        for name,value in model["reproduced"].items():
            reproduce(engine, name, value)
    frame = load_thesis_framework()
    check(frame["version"] == VERSION, "cambio de marco")
    report = read(EDITION / "informe.json")
    review = read(EDITION / "dictamen.json")
    check(report["ticker"] == "RKLB" and report["publication_gate"] == "approved"
          and report["reviewedRklbEdition"] == VERSION and report["html_sha256"] == WEB, "publicación")
    check(receipt["authorized"] is True and review["gates"][-1]["scope"].find(WEB) >= 0
          and PDF in review["gates"][-1]["scope"] and MODEL in review["gates"][-1]["scope"], "alcance del dictamen")
    check([g["reviewed_at"] for g in review["gates"]] == sorted(g["reviewed_at"] for g in review["gates"]), "orden")
    audit = Audit(ROOT)
    meta = report["research_standard"]
    for field,name in [("audit","dictamen.json"),("numeric_registry","registro.json"),("numeric_coverage","numeros.json")]:
        check(meta[field] == "research/rklb-20261215/"+name,field)
    source = report["source_text"]
    records = audit.registry("RKLB",read(EDITION/"registro.json"))
    audit.framework_content("RKLB",report)
    audit.coverage("RKLB",source,read(EDITION/"numeros.json"),records)
    audit.quality("RKLB",source,review,sha(EDITION/"registro.json"),sha(EDITION/"numeros.json"),records)
    check(not audit.errors, str(audit.errors[:3]))
    inventory = review["framework_coverage"]["rendered"]
    check(inventory["web"]["sha256"] == WEB and inventory["pdf"]["sha256"] == PDF
          and inventory["pdf"]["pages"] == 222, "inventario")
    content = Tree((EDITION/"index.html").read_text()).root
    verify_equations(content)
    nodes = [n for n in content.all() if n.attrs.get("data-mc-key")]
    check(len(nodes) == len(list(positions(frame))) == 389, "cobertura")
    for n,r in zip(nodes,inventory["web"]["elements"]):
        check(n.attrs["data-mc-key"] == r["key"] and "#"+n.id == r["locator"] and
              n.text == r["text"] and extract_numeric_tokens(n.text) == [v["raw"] for v in r["values"]],r["key"])
    check(all("@IdeaLabES" in x.text for x in content.all("figure")), "autoría")
    ids = {x.id for x in content.all() if x.id}
    check(all(x.attrs.get("href","")[1:] in ids for x in content.all("a") if x.attrs.get("href","").startswith("#")), "anclas")
    check("sub-9-10-1" in ids and len(list(content.all("figure"))) == 48
          and len(list(content.all("table"))) == 154, "estructura")
    row = read(EDITION/"registro-ficha.json")
    check(all(row[k]==v for k,v in read(EDITION/"ficha.json").items()), "datos de seguimiento")
    check(links["sheets"]["id"] and digest(links["sheets"]["id"]) ==
          review["framework_coverage"]["direction_review"]["native"]["destination"], "destino de la hoja")
    check(abs(row["baseTarget"]-review["framework_coverage"]["direction_review"]["parity"]["model"])<1e-8, "valor por acción")
    return report,row,links


def install(target,report,row,links):
    check(target.is_dir() and target.resolve() != ROOT and (target/"data").is_dir(),"destino")
    folder=target/"reports/RKLB"
    folder.mkdir(exist_ok=True,parents=True)
    for name in ("index.html","modelo.html","manifest.json","ficha.json","pruebas-nativas.json","fuentes.json","tablas.json","figuras.json","registro.json","numeros.json","dictamen.json","lectura.json","revisiones.md"):
        shutil.copyfile(EDITION/name,folder/name)
        check(sha(folder/name)==sha(EDITION/name),name)
    shutil.copytree(EDITION/"modelo",folder/"modelo",dirs_exist_ok=True)
    shutil.copytree(EDITION/"resultados",folder/"resultados",dirs_exist_ok=True)
    check(not any(p.suffix.lower() in {".pdf",".xls",".xlsx",".docx"} for p in folder.rglob("*")), "archivo privado")
    for name,key in [("public-theses","records"),("thesis-reports","reports"),("provisional-thesis-reports","reports")]:
        path=target/"data"/(name+".json")
        payload=read(path)
        unchanged=[t for t in payload[key] if t["ticker"]!="RKLB"]
        selected=[t for t in payload[key] if t["ticker"]=="RKLB"]
        if key=="records":
            check(len(selected)==1 and selected[0].get("baseTarget") is None,"precondición del registro")
            payload[key]=[row if t["ticker"]=="RKLB" else t for t in payload[key]]
        elif name=="thesis-reports":
            check(not selected,"doble edición")
            payload[key].append(report)
        else:
            check(len(selected)==1 and selected[0]["gate_status"]=="4/5","fase previa")
            payload[key]=unchanged
        payload["published_as_of"]=max(payload.get("published_as_of",""),"2026-12-15")
        write(path,payload)
        check(unchanged == [t for t in read(path)[key] if t["ticker"]!="RKLB"],"otros emisores")
    module=target/"src/thesis-report.mjs"
    src=module.read_text()
    key="export const THESIS_DOWNLOADS = Object.freeze({"
    check(src.count(key)==1 and '"RKLB":{"pdf"' not in src,"inventario de descargas")
    module.write_text(src.replace(key,key+'\n "RKLB":'+json.dumps(links,separators=(",",":"))+','))
    for parent,dependency in [("src/site.mjs",module),("index.html",target/"src/site.mjs")]:
        path=target/parent
        text,n=re.subn(re.escape(dependency.name)+r"\?v=[0-9a-f]{12}",dependency.name+"?v="+sha(dependency)[:12],path.read_text())
        check(n==1,"dependencias")
        path.write_text(text)
    subprocess.run(["node","--input-type=module","-e",r"""
import assert from "node:assert/strict";
import fs from "node:fs";
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv,verifyOfficialThesisDocuments} from "./src/public-theses.mjs";
import {verifyFullReports,renderThesisDownloads,verifyProvisionalReports,THESIS_DOWNLOADS} from "./src/thesis-report.mjs";
const read=name=>JSON.parse(fs.readFileSync("data/"+name+".json","utf8"));
const cat=read("public-theses");
verifyPublicTheses(cat);
const map=new Map(cat.records.map(r=>[r.ticker,r])), r=map.get("RKLB"),tickers=new Set(map.keys());
const full=verifyFullReports(read("thesis-reports"),tickers,map.get("HIMS")?.reviewedHimsEdition);
const pending=verifyProvisionalReports(read("provisional-thesis-reports"),cat.records,full);
assert.equal(full.get("RKLB").reviewedRklbEdition,"2026-12-15.1");
assert(!pending.has("RKLB"));
const docs=verifyOfficialThesisDocuments(cat.official_documents,tickers,cat.official_document_types);
const tab=publicThesisTableRows([{issuer:r}],map,new Map(),null,new Map(),docs,{standaloneArchives:true});
const links=renderThesisDownloads("RKLB");
for(const ref of Object.values(THESIS_DOWNLOADS.RKLB))assert(tab.includes(ref.id)&&links.includes(ref.id));
for(const v of ["RKLB/index.html#sub-9-10-1","RKLB/modelo.html","10,58","5,23","20,18","28,36","18,58"])assert(tab.includes(v),v);
const data=publicThesisCsv([{issuer:r}],map,new Map())[1];
for(const [i,field] of [[6,"referencePrice"],[7,"bullCagr"],[8,"bearCagr"],[9,"baseCagr"],[10,"priceFor15"],[11,"baseTarget"],[21,"extraordinaryCagr"],[22,"extraordinaryTarget"]])assert.equal(data[i],r[field],field);
"""],cwd=target,check=True)
    print("RKLB · 389 destinos, recibo de 222 páginas, 18 reproducciones, ficha, web y CSV conciliados.")


if __name__=="__main__":
    install(Path(sys.argv[1]).resolve(), *verify())

