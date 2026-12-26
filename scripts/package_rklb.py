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



PREVIOUS = ROOT / "research/rklb/2026-12-21"
CURRENT = ROOT / "research/rklb/2026-12-26"
RELEASE = ("index.html", "modelo.html", "calculos.json", "modelo.json", "resultados.json", "replicar.py")
REVIEW_WEB = "a904a24af57540fe157ef94028bcb92355143ebbb58d9eb2b112a7fb6da3b6a1"
REVIEW_PDF = "6ef8b610439e1d56c8bc6aaaf6deea318d24ff2beff9072aa7aed5d10982ae9e"


def reviewed_revision():
    from g05_editorial import check_evidence
    receipt = read(CURRENT/"validacion.json")
    snapshot = read(CURRENT/"entrega.json")
    sheet = snapshot["downloads"]["sheets"]
    row, report = snapshot["record"], snapshot["report"]
    check(receipt["files"] == {k:sha(CURRENT/k) for k in (*RELEASE,"entrega.json")}, "versión del paquete")
    check(receipt["prior"] == sha(PREVIOUS/"entrega.json"), "historial")
    check(report["ticker"] == row["ticker"] == "RKLB" and report["version"] == receipt["version"]
          == "RKLB · 2026-12-26 · 1.13" and report["framework_version"] == VERSION, "identidad")
    check(receipt["web"] == report["html_sha256"] == REVIEW_WEB and receipt["pdf"] == REVIEW_PDF,
          "dictamen del propietario")
    check(sheet["gid"] == 1132031 and sheet["mime"] == "application/vnd.google-apps.spreadsheet"
          and set(receipt["access"]) == {"sheets", "pdf"}
          and all(item["status"]=="401" and not item["shared"] and item["institutional"]
                  and item["acl"] == [["user", "owner"]] for item in receipt["access"].values()), "entregas privadas")
    article = (CURRENT/"index.html").read_text()
    check_evidence("RKLB",article,receipt,row,snapshot["downloads"]["pdf"],ROOT)
    check(".review-cover .r-about{font:17px/1.5 Georgia;color:#fff}" in article,
          "contraste del resumen de portada aprobado")
    for name in (*RELEASE,"entrega.json","validacion.json"):
        content = (CURRENT/name).read_text()
        for item in snapshot["downloads"].values():
            content = content.replace("https://docs.google.com/spreadsheets/d/"+item["id"]+"/edit","")
            content = content.replace("https://drive.google.com/file/d/"+item["id"]+"/view","")
        check(not re.search(r'drive\.google\.com|docs\.google\.com|/Users/|/private/tmp|file://|\.xlsx|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}', content, re.I), "privacidad "+name)
    from thesis_archive import verify as verify_archive
    verify_archive("RKLB", article, receipt)
    ledger = read(CURRENT/"calculos.json")
    records = ledger["positions"]
    check(len(records)==389 and [v["key"] for v in records]==[k for k,_ in positions(load_thesis_framework())],
          "posiciones")
    nodes = [n for n in Tree(article).root.all() if n.attrs.get("data-mc-key")]
    for item,n in zip(records,nodes):
        check(item["key"] == n.attrs["data-mc-key"] and item["html"] == "#"+n.id and
              item["evidence"] and 2 <= item["page"] <= receipt["editorial"]["pages"] and
              item["values"] == extract_numeric_tokens(item["text"]), item["key"])
    verify_calculations(ledger, row)
    return dict(report,publication_gate="approved"),row,snapshot["downloads"]


def verify_calculations(ledger, row):
    from thesis_growth import validate
    tests = ledger["tests"]
    check(tests["restored"] and tests["init"] == tests["fin"] and len(tests["results"]) == 27,
          "restauración del libro")
    results = read(CURRENT/"resultados.json")
    calculations = json.loads(results["calculos.json"])
    plans = calculations["cases"]
    check(len(plans) == len(tests["checks"]) == 135 and len(results) == 14, "motor")
    # These three source tables are documentary inputs, separate from the eleven generated outputs.
    sources = {
        "ventas_mercado.csv": "0c31f5b443b4e3de7699df10c206195fad5e765b31e9d828dc9a2421f780aba5",
        "indice_12_1.csv": "91e5e6e9e7c20d62db0ad1934e60baae61399be6998155c90075012b276f8876",
        "direction_verdict.csv": "03de4a9879670a37516e69fef027f701d5a3cdbc76f0e8eff1888cf079ffcf7e"
    }
    for name, signature in sources.items():
        check(digest(results.pop(name)) == signature, name)
    check(sha(CURRENT/"modelo.json") == "6e7058e93441d66c2b5b7ce5866da017566a649b7363d93e83b320f2e8f1b4b7",
          "entradas revisadas")
    check(sha(CURRENT/"replicar.py") == "e541209773bfa9c17f1cdaf394fa82df56a71ca2510424246073eb48ed76628f", "programa de reproducción")
    check(sha(CURRENT/"modelo.json") in (CURRENT/"replicar.py").read_text(),"huella del motor reproducible")
    with tempfile.TemporaryDirectory() as tmp:
        for name in ("replicar.py","modelo.json"):
            shutil.copyfile(CURRENT/name,Path(tmp)/name)
        subprocess.run([sys.executable,"-B","replicar.py"], cwd=tmp,check=True)
        for key,data in results.items():
            path=Path(tmp)/"RKLB-1.13"/"resultados"/key
            actual=path.read_text()
            if actual==data:
                continue
            # Python 3.12 changed summation. Preserve all fields, including nulls and suspensions.
            def compare(a,b):
                if a==b:
                    return
                if isinstance(a,list) and isinstance(b,list):
                    check(len(a)==len(b),"filas de "+key)
                    for l,r in zip(a,b):
                        compare(l,r)
                elif isinstance(a,dict) and isinstance(b,dict):
                    check(set(a)==set(b),"campos de "+key)
                    for fld in a:
                        compare(a[fld],b[fld])
                else:
                    check(math.isclose(float(a),float(b),rel_tol=1e-10,abs_tol=1e-8),"reproducción de "+key)
            parse = json.loads if key.endswith(".json") else lambda s:list(csv.reader(s.splitlines()))
            compare(parse(actual),parse(data))
    growth = ledger["growth"]
    validate(growth, "RKLB")
    original = calculations["growth"]
    validate(original, "RKLB")
    check(growth["cutoff"] == row["referenceDate"] and
          growth["researchDate"] == original["cutoff"] == row["studyDate"] and
          growth["decision_sha256"] == original["decision_sha256"], "cortes de la investigación")
    restored = dict(growth)
    restored["cutoff"] = restored.pop("researchDate")
    del restored["dateNote"]
    restored["series"] = [dict(series) for series in growth["series"]]
    for series in restored["series"]:
        if "prepared" in series:
            series["available"] = series.pop("prepared")
    check(restored == original and len(growth["series"]) == 14, "trayectorias sin cambios")
    check(row["referenceDate"]=="2026-12-24" and row["referencePrice"]==56.44
          and row["targetDate"]=="2031-12-31" and row["bearTarget"] is row["bearCagr"] is None,"referencia")
    check(set(plans) == {test["case"] for test in tests["checks"]}, "ensayos de la hoja")
    for test in tests["checks"]:
        case = plans[test["case"]]
        values = test["observed"]
        check(test["match"] and case["valido"] == values[4], "hoja y motor")
        if not case["viable"]:
            check(case["precio"] is case["cagr"] is case["grupo"] is case["entrada"] is None
                  and values[:3] == ["—"] * 3, "suspensión sin precio")
            continue
        check(all(math.isclose(case[key], value, abs_tol=1e-8)
                  for key,value in zip(("precio","cagr","entrada"),values)), "precio calculado en hoja")
        check(math.isclose(case["precio"]*case["titulos"],case["ev"]+case["puente"])
              and math.isclose(case["grupo"]*case["total"],case["ev"]), "valor por acción")
    for title,tag in [("Referencia","base"),("Neutron rápido","bull"),("Expansión conjunta","extraordinary")]:
        case = plans[title]
        check(math.isclose(case["precio"],row[tag+"Target"]) and
              math.isclose(100*case["cagr"],row[tag+"Cagr"]),tag)
    check(sum(not c["viable"] for c in plans.values())==29 and
          all(not plans[t]["viable"] for t in ("Presión conjunta","Sin ampliación","Más capacidad")),
          "suspensiones")
    check(math.isclose(row["baseTarget"],tests["fin"][12])
          and math.isclose(row["priceFor15"],row["baseTarget"]/1.15**(1833/365.25)), "hoja y ficha")


def install(target,report,row,links):
    check(target.is_dir() and target.resolve()!=ROOT and (target/"data").is_dir(),"destino")
    folder=target/"reports/RKLB"
    folder.mkdir(exist_ok=True,parents=True)
    for name in (*RELEASE,"validacion.json"):
        shutil.copyfile(CURRENT/name,folder/name)
        check(sha(folder/name)==sha(CURRENT/name),name)
    check({n.name for n in folder.iterdir()}==set(RELEASE)|{"validacion.json"},"archivo no autorizado")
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
        payload["published_as_of"]=max(payload.get("published_as_of",""),"2026-12-26")
        write(path,payload)
        check(unchanged == [t for t in read(path)[key] if t["ticker"]!="RKLB"],"otros emisores")
    module=target/"src/thesis-report.mjs"
    src=module.read_text()
    # Bind this delivery only in the staged site. Leave the historical source catalogue intact.
    previous = read(EDITION/"destinos.json")
    def replace_one(data,old,new):
        check(data.count(old)==1, "anclaje de la revisión "+old[:30])
        return data.replace(old,new)
    src=replace_one(src, WEB, REVIEW_WEB)
    length=len(report["source_text"].encode("utf-16-le"))//2
    src=replace_one(src,"r.source_text.length!==351631","r.source_text.length!=="+str(length))
    catalog=target/"src/public-theses.mjs"
    data=catalog.read_text()
    data=replace_one(data,'v.ticker==="RKLB" && v.record?.referenceDate==="2026-12-14"',
                     'v.ticker==="RKLB" && v.record?.referenceDate==="2026-12-24"')
    compact=lambda x:json.dumps(x,separators=(",",":"))
    data=replace_one(data,compact(previous["sheets"]),compact(links["sheets"]))
    data=replace_one(data,previous["pdf"]["id"],links["pdf"]["id"])
    data=replace_one(data,'valuationCell(v.bear,percent)',
                     '(isRklbEdition(v)&&v.bear==null?"Suspendida":valuationCell(v.bear,percent))')
    data=replace_one(data,'v.bear??"N/D"', 'v.bear??(isRklbEdition(v)?"Suspendida":"N/D")')
    anchor=' const groups=thesisDocumentGroups(ticker,files);\n const tabs='
    data=replace_one(data,anchor,''' if(standalone && ticker==="RKLB")return '<a href="./reports/RKLB/index.html#report-documents" target="_blank" rel="noopener noreferrer">Ver 336 documentos de RKLB ↗</a>';
'''+anchor)
    catalog.write_text(data)
    for file in (module,target/"src/site.mjs"):
        text=src if file==module else file.read_text()
        text,n=re.subn(r"public-theses\.mjs\?v=[0-9a-f]{12}","public-theses.mjs?v="+sha(catalog)[:12],text)
        if file==module:
            src=text
        else:
            file.write_text(text)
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
for(const v of ["RKLB/index.html#sub-9-10-1","RKLB/modelo.html","27,64","13,71","33,35","13,26","12,03","9,95","1.13","56,44","RKLB/index.html#report-documents","336 documentos","Suspendida"])assert(tab.includes(v),v);
const [csvHeaders,csvRow]=publicThesisCsv([{issuer:r}],map,new Map());
for(const [column,field] of [
  ["precio_referencia_estudio","referencePrice"],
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
assert.equal(csvRow[csvHeaders.indexOf("bear_2031_cagr")],"Suspendida");
"""],cwd=target,check=True)
    print("RKLB · 389 destinos, 173 páginas, 135 escenarios, ficha, web y CSV conciliados.")


if __name__=="__main__":
    verify()  # Historical regression for the archived edition.
    install(Path(sys.argv[1]).resolve(), *reviewed_revision())

