"""Install the independently reviewed reading copy after the historical catalogue checks."""
from pathlib import Path
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE_ORIGIN = ROOT / "research/pltr/2026-12-21-947"
ARCHIVE_REVIEW = ROOT / "research/pltr/2026-12-21-947-archivo"
PRIOR = ROOT / "research/pltr/2026-12-30-capital"
EDITION = ROOT / "research/pltr/2026-12-30-metodo"
ARTICLES = ("index.html", "calculos.html", "calculos.json")
FILES = (*ARTICLES, "entrega.json")
VERSION = "PLTR · 2026-12-30 · 9.4.7 · Contraste y método"


def check(ok, label):
    if not ok:
        raise ValueError("PLTR · " + label)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n", encoding="utf-8")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_operating_case(data, record):
    """Tie both markets, growth, operating earnings and 9.5 to one dated experiment."""
    from thesis_growth import same
    base = data["motor"]["casos"]["Base"]
    growth, sector = data["growth"], data["sector"]
    check(growth["forecast"] is None and data["motor"]["forecast"] is None and
          set(sector["paths"]) == {"Comercial", "Gobierno"}, "negocios y alcance")
    levels = {x["driver"]: {r["year"]: r["level"] for r in x["rows"]} for x in growth["series"]}
    check(set(levels) == {"sales", "cust", "unit", "margin", "ebit", "eps", "commercial", "government"},
          "series de actividad")
    prev = base["start"]
    for row in base["path"]:
        year = row["year"]
        check(same(row["cust"] - prev["cust"], 179) and
              (same(row["sales"], {2027: 13261., 2028: 19472.}[year]) if year<=2028 else
               same(row["unit"] - prev["unit"], 7288.260/1090 - 3896.163/911)) and
              same(row["sales"], row["cust"]*row["unit"]) and
              same(row["ebit"], row["sales"]*row["margin"]) and
              same(levels["eps"][year], row["ebit"]*.77/base["shares"]), "actividad por título")
        for key in ("cust", "unit", "sales", "margin", "ebit"):
            check(same(levels[key][year], row[key]), "motor " + key)
        prev = row
    check([x["years"] for x in growth["peg"]] == [3, 5], "plazos PEG")
    for x in growth["peg"]:
        start = levels["eps"][2026]
        rate = (levels["eps"][2026+x["years"]]/start)**(1/x["years"])-1
        check(same(rate, x["growth"]) and same(x["peg26"], record["referencePrice"]/start/(100*rate)),
              "PEG operativo")
    exit_case = dict(sector["exit"]["base"], **sector["methodResult"]["methods"]["dcf"])
    check(all(same(exit_case[k], value) for k, value in (
        ("multiple", base["mebit"]), ("basis", prev["ebit"]), ("bridge", base["net"]),
        ("shares", base["shares"]), ("price", record["baseTarget"]))), "puente al central")
    check(all(same(row["mebit"], base["mebit"]) for row in data["motor"]["casos"].values()),
          "múltiplo fijo de los escenarios operativos")


def verify():
    receipt = read(EDITION / "validacion.json")
    check(receipt["version"] == VERSION and receipt["framework"] == "2026-12-15.1", "versión")
    check(receipt["files"] == {name: sha(EDITION / name) for name in FILES}, "contenido cambiado")
    check([g["gate"] for g in receipt["reviews"]] == ["G01","G02","G03","G04","G05"], "secuencia de revisión")
    for gate in receipt["reviews"]:
        check(gate["status"] in ("PASS", "PASS_WITH_RESERVATIONS") and
              re.fullmatch(r"[a-f0-9]{64}", gate["sha256"]), "dictamen")
    article = (EDITION / "index.html").read_text(encoding="utf-8")
    page = (EDITION / "calculos.html").read_text(encoding="utf-8")
    snapshot = read(EDITION / "entrega.json")
    dossier = read(EDITION / "calculos.json")
    check(receipt["web"] == sha(EDITION / "index.html") and
          receipt["pdf"] == snapshot["downloads"]["pdf"]["sha256"], "extracción de documentos")
    check(sha(EDITION / "calculos.json") in page, "huella del registro")
    for name in FILES:
        text = (EDITION / name).read_text(encoding="utf-8")
        check(not re.search(r"file:/{2}|/Users/|/private/tmp|\.xlsx|drive.google.com/drive/folders|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|access_token", text, re.I), "privacidad")
    keys = re.findall(r'data-mc-key="([^"]+)"', article)
    entries = dossier["posiciones"]
    check(len(set(keys)) == 389 and keys == [item["key"] for item in entries], "inventario")
    for item in entries:
        check('id="'+item["html"][1:]+'"' in article and item["records"] and
              all(key in dossier["registro"] for key in item["records"]), "referencias")
    selected = snapshot["record"]
    check(selected["ticker"] == snapshot["report"]["ticker"] == "PLTR" and
          snapshot["report"]["version"] == VERSION and 'id="e9.10.1"' in article, "identidad")
    check(selected["referencePrice"] == 208.53 and selected["referenceDate"] == "2026-12-29" and
          selected["targetDate"] == "2031-12-31", "corte")
    check(selected["recordedPrice"] == selected["currentClose"] == selected["referencePrice"] and
          selected["currentCloseDate"] == selected["priceDate"] == selected["referenceDate"] and
          selected["priceReviewedDate"] == selected["lastReview"], "cotización y ficha de seguimiento")
    check(dossier["motor"]["forecast"] is None and "suspendida" in selected["valuationStatus"]
          and dossier["growth"]["status"] == "conditional" and "Ensayo condicionado" in article, "previsión suspendida")
    years = dossier["motor"]["días"] / 365.25
    for name, prefix in [("Bear","bear"), ("Base","base"), ("Bull","bull"), ("Extraordinario","extraordinary")]:
        result = dossier["motor"]["casos"][name]
        price = selected[prefix+"Target"]
        rate = 100*((price/selected["referencePrice"])**(1/years)-1)
        check(result["price"] == price and math.isclose(rate, selected[prefix+"Cagr"], abs_tol=1e-8), name)
        control = dossier["modelo"]["casos"][name]
        check(result["control"]["price"] == control["price"] and
              math.isclose(result["market"]["ev"], result["mebit"] * result["path"][-1]["ebit"]),
              name+" · separación de mercado y flujos")
        check(math.isclose(price * result["shares"], result["market"]["ev"] + result["net"]), name+" · puente")
    check(math.isclose(selected["priceFor15"],selected["baseTarget"]/1.15**years),"entrada")
    links = snapshot["downloads"]
    check(set(links) == {"pdf","sheets"} and links["sheets"]["gid"] == 946100, "entregas")
    check("https://drive.google.com/file/d/"+links["pdf"]["id"]+"/view" in article and
          "https://docs.google.com/spreadsheets/d/"+links["sheets"]["id"]+"/edit#gid=946100" in article, "destinos")
    from thesis_archive import verify as check_archive
    from thesis_sector import edition
    previous = read(PRIOR / "validacion.json")
    check(receipt["prior"]["receipt"] == sha(PRIOR / "validacion.json") and
          receipt["reviews"][0] == previous["reviews"][0] and
          all(a["sha256"] != b["sha256"] for a, b in zip(receipt["reviews"][1:], previous["reviews"][1:])),
          "reapertura independiente desde G02")
    check(edition(ROOT, "PLTR", EDITION/"validacion.json", EDITION, article, selected)
          .startswith("conciliada"), "dictamen sectorial")
    check(selected["lastReview"] == snapshot["report"]["document_date"] == "2026-12-30"
          and receipt["review_date"] == selected["lastReview"], "fecha de revisión")
    check_operating_case(dossier, selected)
    check_archive("PLTR",article,receipt)
    return snapshot


def install(target, snapshot):
    check(target.resolve() != ROOT and target.is_dir(), "destino de montaje")
    report_dir = target / "reports" / "PLTR"
    report_dir.mkdir(exist_ok=True, parents=True)
    for name in (*ARTICLES, "validacion.json"):
        shutil.copyfile(EDITION/name, report_dir/name)
        check(sha(report_dir/name) == sha(EDITION/name), name)
    for filename, key, slot in [("public-theses","records","record"), ("thesis-reports","reports","report")]:
        path = target / "data" / (filename+".json")
        payload = read(path)
        matches = [i for i,rec in enumerate(payload[key]) if rec["ticker"] == "PLTR"]
        check(len(matches) == 1, "identidad en catálogo")
        before = [rec for rec in payload[key] if rec["ticker"] != "PLTR"]
        payload[key][matches[0]] = dict(snapshot[slot],publication_gate="approved") if slot == "report" else snapshot[slot]
        payload["published_as_of"] = max(payload["published_as_of"], "2026-12-30")
        write(path,payload)
        check(before == [rec for rec in read(path)[key] if rec["ticker"] != "PLTR"], "otros emisores")
    # Keep the older frozen review on its historical inputs. Replace just this issuer in the live download map.
    module = target / "src/thesis-report.mjs"
    src = module.read_text(encoding="utf-8")
    revised, count = re.subn(r'^ "PLTR":\{"xlsx":.*?\},$', ' "PLTR":'+json.dumps(snapshot["downloads"],separators=(",",":"))+',',src,flags=re.M)
    check(count == 1, "destino histórico ambiguo")
    module.write_text(revised, encoding="utf-8")
    route = target / "src/site.mjs"
    original = route.read_text(encoding="utf-8")
    previous = 'PLTR · 2026-12-15.2'
    check(original.count(previous) == 1, "ruta de lectura")
    route.write_text(original.replace(previous, VERSION), encoding="utf-8")
    catalog = target / "src/public-theses.mjs"
    data = catalog.read_text(encoding="utf-8")
    archived = read(EDITION.parent / "2026-12-15/entrega.json")["downloads"]
    before = json.dumps(archived["sheets"], separators=(",",":"))
    after = json.dumps(snapshot["downloads"]["sheets"], separators=(",",":"))
    for prior, current in [(before, after), (archived["pdf"]["id"], snapshot["downloads"]["pdf"]["id"])]:
        check(data.count(prior) == 1, "destino de ficha ambiguo")
        data = data.replace(prior, current)
    archived_cutoff = 'v.ticker==="PLTR" && v.record?.referenceDate==="2026-12-14"'
    check(data.count(archived_cutoff) == 1, "identificación de la edición en la tabla")
    data = data.replace(archived_cutoff, 'v.ticker==="PLTR" && v.record?.referenceDate===' +
                        json.dumps(snapshot["record"]["referenceDate"]))
    standalone = 'ticker==="MSFT"||ticker==="META"'
    check(data.count(standalone) == 1, "archivo documental ambiguo")
    data = data.replace(standalone, standalone+'||ticker==="PLTR"')
    marker = "(isAmazonEdition(v)?'<small class=\"thesis-quote-date\">"
    check(data.count(marker) == 1, "indicador del ensayo")
    data = data.replace(marker, "(isPltrEdition(v)?'<small class=\"thesis-quote-date\">Ensayo condicionado</small>':"+marker[1:])
    catalog.write_text(data, encoding="utf-8")
    for parent, child in [("src/site.mjs",module),("src/site.mjs",catalog),("index.html",route)]:
        file = target / parent
        updated, count = re.subn(re.escape(child.name)+r"\?v=[a-f0-9]{12}",child.name+"?v="+sha(child)[:12],file.read_text())
        check(count == 1, "índice de dependencias")
        file.write_text(updated,encoding="utf-8")
    subprocess.run(["node","--input-type=module","-e", r"""
import fs from 'node:fs';
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv,verifyOfficialThesisDocuments} from './src/public-theses.mjs';
import {verifyFullReports,renderThesisDownloads} from './src/thesis-report.mjs';
const catalog=JSON.parse(fs.readFileSync('data/public-theses.json')), reports=JSON.parse(fs.readFileSync('data/thesis-reports.json'));
verifyPublicTheses(catalog);
const records=new Map(catalog.records.map(r=>[r.ticker,r]));
const full=verifyFullReports(reports,new Set(records.keys()),records.get('HIMS')?.reviewedHimsEdition);
const docs=verifyOfficialThesisDocuments(catalog.official_documents,new Set(records.keys()),catalog.official_document_types);
const pltr=records.get('PLTR');
const html=publicThesisTableRows([{issuer:pltr}],records,new Map(),null,new Map(),docs,{standaloneArchives:true});
const [csvHeaders,csvRow]=publicThesisCsv([{issuer:pltr}],records,new Map());
for(const [column,field] of [
  ["ultimo_cierre_verificado","currentClose"],
  ["fecha_cierre_verificado","currentCloseDate"],
  ["precio_registrado","recordedPrice"],
  ["fecha_precio","priceDate"],
  ["precio_referencia_estudio","referencePrice"],
  ["bear_2031_cagr","bearCagr"],
  ["central_2031_cagr","baseCagr"],
  ["bull_2031_cagr","bullCagr"],
  ["cagr_exito_extraordinario","extraordinaryCagr"],
  ["precio_15pct","priceFor15"],
  ["objetivo_central_2031","baseTarget"],
  ["objetivo_exito_extraordinario","extraordinaryTarget"]
]){
  if (!csvHeaders.includes(column) || csvRow[csvHeaders.indexOf(column)]!==pltr[field]) throw Error("PLTR · CSV "+field);
}
if (!html.includes('PLTR/index.html#report-documents') || html.includes('thesis-document-list')) throw Error('PLTR · archivo incorrecto');
const links=renderThesisDownloads('PLTR');
const expected=JSON.parse(process.argv[1]);
if (!Object.values(expected).every(file=>html.includes(file.id) && links.includes(file.id)) ||
    !html.includes('#gid='+expected.sheets.gid)) throw Error('PLTR · vínculos de descarga antiguos');
if(full.get('PLTR').version!=='PLTR · 2026-12-30 · 9.4.7 · Contraste y método' || !links.includes('spreadsheets/d/') || links.includes('Excel') ||
   !['Ensayo condicionado','PLTR/index.html#e9.10.1','208,53','297,25','692,34','27,10','-16,48','7,34','16,24','147,69'].every(v=>html.includes(v))) throw Error('PLTR · promoción no conciliada');
""",json.dumps(snapshot["downloads"])],cwd=target,check=True)
    print("PLTR · 389 posiciones · cuatro escenarios · lectura y ficha conciliadas")


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve(),verify())
