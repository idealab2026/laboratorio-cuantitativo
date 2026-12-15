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
EDITION = ROOT / "research/pltr/2026-12-15"
ARTICLES = ("index.html", "calculos.html", "calculos.json")
FILES = (*ARTICLES, "entrega.json")
VERSION = "PLTR · 2026-12-15.2"


def check(ok, label):
    if not ok:
        raise ValueError("PLTR · " + label)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, allow_nan=False, indent=2) + "\n", encoding="utf-8")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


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
    check(selected["referencePrice"] == 175.89 and selected["referenceDate"] == "2026-12-14" and
          selected["targetDate"] == "2031-12-31", "corte")
    years = dossier["modelo"]["días"] / 365.25
    for name, prefix in [("Bear","bear"), ("Base","base"), ("Bull","bull"), ("Extraordinario","extraordinary")]:
        result = dossier["modelo"]["casos"][name]
        price = selected[prefix+"Target"]
        rate = 100*((price/selected["referencePrice"])**(1/years)-1)
        check(result["price"] == price and math.isclose(rate, selected[prefix+"Cagr"], abs_tol=1e-8), name)
        check(math.isclose(price * result["shares"], result["sel"]["ev"] + result["net"]), name+" · puente")
    check(math.isclose(selected["priceFor15"],selected["baseTarget"]/1.15**years),"entrada")
    links = snapshot["downloads"]
    check(set(links) == {"pdf","sheets"} and links["sheets"]["gid"] == 226671723, "entregas")
    check("https://drive.google.com/file/d/"+links["pdf"]["id"]+"/view" in article and
          "https://docs.google.com/spreadsheets/d/"+links["sheets"]["id"]+"/edit#gid=226671723" in article, "destinos")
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
        payload[key][matches[0]] = snapshot[slot]
        payload["published_as_of"] = max(payload["published_as_of"], "2026-12-15")
        write(path,payload)
        check(before == [rec for rec in read(path)[key] if rec["ticker"] != "PLTR"], "otros emisores")
    # Keep the older frozen review on its historical inputs. Replace just this issuer in the live download map.
    module = target / "src/thesis-report.mjs"
    src = module.read_text(encoding="utf-8")
    revised, count = re.subn(r'^ "PLTR":\{"xlsx":.*?\},$', ' "PLTR":'+json.dumps(snapshot["downloads"],separators=(",",":"))+',',src,flags=re.M)
    check(count == 1, "destino histórico ambiguo")
    module.write_text(revised, encoding="utf-8")
    for parent, child in [("src/site.mjs",module),("index.html",target/"src/site.mjs")]:
        file = target / parent
        updated, count = re.subn(re.escape(child.name)+r"\?v=[a-f0-9]{12}",child.name+"?v="+sha(child)[:12],file.read_text())
        check(count == 1, "índice de dependencias")
        file.write_text(updated,encoding="utf-8")
    subprocess.run(["node","--input-type=module","-e", r"""
import fs from 'node:fs';
import {verifyPublicTheses,publicThesisTableRows} from './src/public-theses.mjs';
import {verifyFullReports,renderThesisDownloads} from './src/thesis-report.mjs';
const catalog=JSON.parse(fs.readFileSync('data/public-theses.json')), reports=JSON.parse(fs.readFileSync('data/thesis-reports.json'));
verifyPublicTheses(catalog);
const records=new Map(catalog.records.map(r=>[r.ticker,r]));
const full=verifyFullReports(reports,new Set(records.keys()),records.get('HIMS')?.reviewedHimsEdition);
const html=publicThesisTableRows([{issuer:records.get('PLTR')}],records,new Map(),null,new Map(),new Map(),{standaloneArchives:true});
const links=renderThesisDownloads('PLTR');
if(full.get('PLTR').version!=='PLTR · 2026-12-15.2' || !links.includes('spreadsheets/d/') || links.includes('Excel') ||
   !['PLTR/index.html#e9.10.1','101,47','50,13','321,78','12,72','10,33','28,50','2,06'].every(v=>html.includes(v))) throw Error('PLTR · promoción no conciliada');
"""],cwd=target,check=True)
    print("PLTR · 389 posiciones · cuatro escenarios · lectura y ficha conciliadas")


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve(),verify())
