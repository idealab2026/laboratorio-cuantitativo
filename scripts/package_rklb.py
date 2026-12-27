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



PREVIOUS = ROOT / "research/rklb/2026-12-26"
CURRENT = ROOT / "research/rklb/2026-12-27"
RELEASE = ("index.html", "modelo.html", "calculos.json", "modelo.json", "resultados.json", "replicar.py")
REVIEW_WEB = "6446edb2eea60d38191f2f1f924a10ce76a77ff6550dcabe093773341f41a9be"
REVIEW_PDF = "e8d56aece36eb405e929b729764a6db58f7c4f53ec479faf17dfa86856bfe63c"


def reviewed_revision():
    from g05_editorial import check_evidence
    receipt = read(CURRENT/"validacion.json")
    snapshot = read(CURRENT/"entrega.json")
    sheet = snapshot["downloads"]["sheets"]
    row, report = snapshot["record"], snapshot["report"]
    check(receipt["files"] == {k:sha(CURRENT/k) for k in (*RELEASE,"entrega.json")}, "versión del paquete")
    check(receipt["prior"] == sha(PREVIOUS/"entrega.json"), "historial")
    check(report["ticker"] == row["ticker"] == "RKLB" and report["version"] == receipt["version"]
          == "RKLB · 2026-12-27 · 1.17" and report["framework_version"] == VERSION, "identidad")
    check(receipt["web"] == report["html_sha256"] == REVIEW_WEB and receipt["pdf"] == REVIEW_PDF,
          "dictamen del propietario")
    check(sheet["gid"] == 1172031 and sheet["mime"] == "application/vnd.google-apps.spreadsheet"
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
    from thesis_sector import edition

    edition(ROOT, "RKLB", CURRENT/"validacion.json", CURRENT, (CURRENT/"index.html").read_text(), row)
    check(sha(CURRENT/"modelo.json") == "8018d09df286212bc3067b7bd69506e27b3eb35e1ede3d5665ca3f227622c120"
          and sha(CURRENT/"replicar.py") == "99aaa3d90c73dfdcef17c20a88c18f4403d254aa1da79c0e7771be0eaf7decb0"
          and sha(CURRENT/"resultados.json") == "f380be6f21c6c38066c6aa306af66861af0d28d4cd73ff6939afcd41596548fb",
          "motor, verificador y resultados ratificados")
    check(sha(CURRENT/"modelo.json") in (CURRENT/"replicar.py").read_text(), "huella del motor reproducible")
    with tempfile.TemporaryDirectory() as tmp:
        for name in ("replicar.py", "modelo.json", "resultados.json"):
            shutil.copyfile(CURRENT/name, Path(tmp)/name)
        subprocess.run([sys.executable, "-I", "-B", "replicar.py"], cwd=tmp, check=True,
                       stdout=subprocess.DEVNULL, timeout=180)
    results = read(CURRENT/"resultados.json")
    growth = ledger["growth"]
    validate(growth, "RKLB")
    check(ledger["version"] == results["revision"] == "1.17" and
          ledger["close"] == growth["cutoff"] == row["referenceDate"] == "2026-12-24"
          and growth["researchDate"] == row["studyDate"] == "2026-12-27"
          and ledger["horizon"] == row["targetDate"] == "2031-12-31"
          and row["referencePrice"] == results["referencia"] == 56.44
          and len(growth["series"]) == 15 and growth["status"] == "conditional", "cortes y actividad")

    def same(a, b):
        return math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-8)

    term = 1833/365.25
    check(same(results["plazo"], term), "plazo desde el cierre")
    plans = {p["nombre"]:p for p in results["casos"]}
    tests = ledger["tests"]
    check(len(plans) == len(results["casos"]) == len(tests["checks"]) == 49
          and set(plans) == {t[0] for t in tests["checks"]}, "ensayos de la hoja")
    check(tests["init"] == tests["fin"] and tests["restored"] and len(tests["results"]) == 11,
          "restauración de la hoja")
    probes = [t["vals"] for t in tests["results"]]
    check(same(probes[0][0][0], 19.670774781016476) and same(probes[1][0][0], 51.75507580578439)
          and all(same(t[0][0], row["baseTarget"]) for t in probes[2:5])
          and all(t[0][0] == "Suspendida" for t in probes[5:8])
          and all(same(t[0][0], v) for t,v in zip(probes[8:], [58.0012600481,58.9255117750,58.6536780688])),
          "sensibilidades de la hoja")
    suspended = set()
    for title, expected, actual, match in tests["checks"]:
        case = plans[title]
        model = case["modelo"]
        check(match and len(case["ruta"]) == 5 and len(case["caja"]) == 60 and
              [c["m"] for c in case["cruce"]] == [5,10,15,20], "trayectorias " + title)
        check(same(sum(model[k] for k in ("s","l","n","r")), model["total"]) and
              same(model["caja"]-model["deuda"]-model["reserva"], model["puente"]) and
              same(model["ev_teorico"]/model["total"], case["control"]["m"]), "puente " + title)
        layers = [case["precio"],case["control"],*case["cruce"]]
        if not model["viable"]:
            suspended.add(title)
            check(model["minimo"] < 0 and expected is None and actual == "Suspendida"
                  and all(t[k] is None for t in layers for k in ("ev","precio","cagr","cinco","entrada")),
                  "suspensión sin precio " + title)
            continue
        check(model["minimo"] >= 0 and same(expected, actual) and same(actual, case["precio"]["precio"]),
              "hoja y motor " + title)
        for t in layers:
            price = t["precio"]
            check(same(t["m"]*model["total"], t["ev"]) and
                  same(price*model["titulos"], t["ev"]+model["puente"]) and
                  same(t["cagr"], (price/56.44)**(1/term)-1) and same(t["cinco"], (price/56.44)**.2-1)
                  and same(t["entrada"], price/1.15**term), "valor por acción " + title)
    check(len(suspended) == 7 and {"Central sin ampliación","Central sin refinanciación","Retraso"} <= suspended,
          "tensión de tesorería")
    labels = [("Pesimista","bear",5),("Central","base",10),("Optimista","bull",15),("Extraordinario","extraordinary",20)]
    for i, (title, tag, multiple) in enumerate(labels, 2):
        case = plans[title]
        t, cells = case["precio"], tests["old"][i]
        values = [multiple, case["modelo"]["total"], t["ev"], t["precio"], t["cagr"],
                  t["cinco"], t["entrada"], case["control"]["precio"]]
        check(t["m"] == multiple and cells[0] == title and len(cells) == 9
              and all(same(a,b) for a,b in zip(values,cells[1:]))
              and same(t["precio"],row[tag+"Target"]) and same(100*t["cagr"],row[tag+"Cagr"]),tag)
    check(same(row["priceFor15"], row["baseTarget"]/1.15**term)
          and same(plans["Central"]["control"]["precio"],29.358959737854846)
          and same(ledger["bridge"]["precio"],row["baseTarget"]), "contraste por partes y entrada")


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
        payload["published_as_of"]=max(payload.get("published_as_of",""),"2026-12-27")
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
    data=replace_one(data,anchor,''' if(standalone && ticker==="RKLB")return '<a href="./reports/RKLB/index.html#report-documents" target="_blank" rel="noopener noreferrer">Ver 392 documentos de RKLB ↗</a>';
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
for(const v of ["RKLB/index.html#sub-9-10-1","RKLB/modelo.html","58,79","29,15","128,93","0,82","12,67","10,48","17,89","1.17","56,44","RKLB/index.html#report-documents","392 documentos","29,36"])assert(tab.includes(v),v);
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
assert.equal(csvRow[csvHeaders.indexOf("bear_2031_cagr")],r.bearCagr);
"""],cwd=target,check=True)
    print("RKLB · 389 destinos, 188 páginas, 49 planes y 196 cruces, ficha, web y CSV conciliados.")


if __name__=="__main__":
    verify()  # Historical regression for the archived edition.
    install(Path(sys.argv[1]).resolve(), *reviewed_revision())

