"""Install the sealed Amazon review and reproduce the conditional scenarios."""
import csv
import json
import math
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import zipfile
from pathlib import Path

from audit_thesis_standard import Audit
from g05_editorial import ROOT, sha, read, check_evidence
from thesis_contract import require

EDITION = ROOT / "research/amzn/2026-12-21-r8"
REPLICA = EDITION / "replica"
RECEIPT = "815f9c0e2619135b16060ee21f027b08b03e1f2b6253b32b6c9ee32075ba69ce"
PUBLIC = ("index.html", "registro.json", "escenarios.csv", "calculos.json")


def near(a, b):
    return math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-9)


def same_values(a, b):
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(same_values(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(same_values(x, y) for x, y in zip(a, b))
    return a == b or (type(a) in (int, float) and type(b) in (int, float) and near(a, b))


def verify():
    receipt = EDITION / "revision.json"
    require(sha(receipt) == RECEIPT, "AMZN · revisión independiente")
    seal = read(receipt)
    files = {unicodedata.normalize("NFC", p.relative_to(EDITION).as_posix()): sha(p)
             for p in EDITION.rglob("*") if p.is_file() and p != receipt}
    require(files == seal["files"], "AMZN · cambió la entrega")
    doc = read(EDITION / "entrega.json")
    r, report = doc["record"], doc["report"]
    require(report["html_sha256"] == sha(EDITION/"index.html") == seal["web"] and
            seal["version"] == report["version"] and report["ticker"] == r["ticker"] == "AMZN" and
            set(doc["downloads"]) == {"sheets", "pdf"}, "AMZN · edición")
    check_evidence("AMZN", (EDITION/"index.html").read_text(), seal, r, doc["downloads"]["pdf"], ROOT)
    audit = Audit(ROOT)
    audit.registry("AMZN", read(EDITION/"registro.json"))
    require(not audit.errors, f"AMZN · registro numérico {audit.errors[:2]}")
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)/"replica"
        shutil.copytree(REPLICA, work)
        for script in ("motor.py", "contrastes.py", "ensayos.py", "contraste7.py", "crecimiento.py", "errores947.py"):
            subprocess.run([sys.executable, "-B", script], cwd=work/"Modelo", check=True,
                           stdout=subprocess.DEVNULL)
        cases = read(work/"Modelo/escenarios.json")
        trials = read(work/"Modelo/casos.json")
        reference = read(REPLICA/"Modelo/contraste7.json")
        replica = read(work/"Modelo/contraste7.json")
        require(same_values(reference, replica), "AMZN · historia, pares, sensibilidad y prueba inversa")
        margin = replica["margen"]
        base = cases[0]
        require(near(base["margin4"], .18) and near(base["ebit4"], .18 * base["sales4"]) and
                near(base["ea4"], .36 * base["aws4"]) and near(base["fastlife"], 5.5) and
                near(margin["pruebas"]["sinMejoras5"]["price"],
                     read(ROOT / "research/amzn/2026-12-21-r7/entrega.json")["record"]["baseTarget"]) and
                margin["pruebas"]["menos"]["price"] < base["price"] < margin["pruebas"]["mas"]["price"],
                "AMZN · margen operativo, sensibilidad y enlace con la edición previa")
        from thesis_growth import validate
        growth = read(EDITION / "calculos.json")["growth"]
        validate(growth, "AMZN")
        for filename in ("calculos.json", "errores947.json"):
            require(same_values(read(REPLICA/"Modelo"/filename), read(work/"Modelo"/filename)),
                    "AMZN · reproducción de " + filename)
        require(sha(EDITION/"calculos.json") == sha(REPLICA/"Modelo/calculos.json") and
                growth["status"] == "conditional" and growth["forecast"] is None and
                near(growth["base"]["price"], r["baseTarget"]) and
                near(growth["base"]["multiple"], 15), "AMZN · registro de crecimiento")
        levels = {x["driver"]: x["rows"] for x in growth["series"]}
        require(set(levels) == {"aws", "ads", "rest"}, "AMZN · actividad")
        for i in range(5):
            item = growth["operating"][i+2]
            base = cases[0]
            earnings = base[f"ebit{i}"] - base[f"intr{i}"] - base[f"ntax{i}"]
            require(all(near(levels[k][i+2]["level"], base[k+str(i)]) for k in levels) and
                    near(item["operatingEPS"], earnings / base[f"dil{i}"]) and
                    near(item["ocf"], base[f"ocf{i}"]), "AMZN · senda por título")
        require(len(cases) == 5 and len(trials) == 100, "AMZN · escenarios o pruebas")
    require((EDITION/"escenarios.csv").read_text() == (REPLICA/"Modelo/escenarios.csv").read_text(), "AMZN · CSV")
    with (EDITION/"escenarios.csv").open(encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    require(len(rows) == 5, "AMZN · escenarios del CSV")
    fields = ("spot", "sales4", "ebit4", "ocf4", "mo", "flow", "mn", "m", "bridge", "dil4", "price",
              "annual", "five", "entry", "dcf", "peer")
    expected = read(REPLICA/"Modelo/escenarios.json")
    for a, b in zip(cases, expected, strict=True):
        require(a.keys() == b.keys() and all(a[k] == b[k] or
                isinstance(a[k], (int,float)) and isinstance(b[k], (int,float)) and near(a[k],b[k])
                for k in a), "AMZN · réplica del motor")
    order = ("bear", "base", "bull", "extraordinary", None)
    for i, label in enumerate(order):
        a = cases[(1, 0, 2, 3, 4)[i]]
        row = rows[i]
        require(a["ocfmult"] == 15 and a["ocf4"] > 0 and near(a["ev"], 15 * a["ocf4"]) and
                near(a["price"], (a["ev"] + a["bridge"]) / a["dil4"]) and
                near(float(row["EV_OCF"]), 15) and near(float(row["adjustedOCF2031USD_bn"]), a["ocf4"]),
                "AMZN · múltiplo, caja operativa y precio por título")
        require(a["status"] == 1 and row["referenceDate"] == r["referenceDate"] and
                row["targetDate"] == r["targetDate"], "AMZN · horizonte y continuidad")
        require(all(near(float(raw), a[k]*(100 if k in ("annual","five") else 1))
                    for raw,k in zip(list(row.values())[4:-1], fields, strict=True)), "AMZN · CSV y cálculo")
        if label:
            require(near(r[label+"Target"], a["price"]) and near(r[label+"Cagr"], 100*a["annual"]),
                    "AMZN · ficha y escenarios")
    require(near(r["referencePrice"], cases[0]["spot"]) and near(r["priceFor15"], cases[0]["entry"]),
            "AMZN · referencia y entrada")
    report["publication_gate"] = "approved"
    return doc, seal


def install(target):
    doc, seal = verify()
    require(target.is_dir() and target != ROOT and (target/"data").is_dir(), "AMZN · destino")
    folder = target/"reports/AMZN"
    folder.mkdir(parents=True, exist_ok=True)
    for name in PUBLIC:
        shutil.copyfile(EDITION/name, folder/name)
        require(sha(folder/name) == seal["files"][name], "AMZN · archivo " + name)
    # The reviewed text is tracked individually so that every file is inspected by audit_public.
    with zipfile.ZipFile(folder/"modelo.zip", "w") as archive:
        for name in seal["model_members"]:
            info = zipfile.ZipInfo(name, (2026, 12, 21, 12, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, (REPLICA/name).read_bytes())
    with zipfile.ZipFile(folder/"modelo.zip") as archive:
        require({"replica/"+n for n in archive.namelist()} ==
                {n for n in seal["files"] if n.startswith("replica/")} and
                all(archive.read(n) == (REPLICA/n).read_bytes() for n in archive.namelist()),
                "AMZN · contenido del modelo")
    require(set(p.name for p in folder.iterdir()) == {*PUBLIC,"modelo.zip"}, "AMZN · archivos publicados")
    for filename, key, slot in [("public-theses","records","record"),("thesis-reports","reports","report")]:
        p = target/"data"/(filename+".json")
        payload = read(p)
        positions = [i for i,v in enumerate(payload[key]) if v["ticker"] == "AMZN"]
        others = [v for v in payload[key] if v["ticker"] != "AMZN"]
        if slot == "record":
            require(len(positions) == 1 and payload[key][positions[0]]["baseTarget"] is None,
                    "AMZN · ficha de origen")
            payload[key][positions[0]] = doc[slot]
        else:
            require(not positions, "AMZN · ya se publicó un informe")
            payload[key].append(doc[slot])
        payload["published_as_of"] = max(payload["published_as_of"], doc["report"]["document_date"])
        p.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",",":"))+"\n")
        require(others == [v for v in read(p)[key] if v["ticker"] != "AMZN"], "AMZN · otros emisores")
    module = target/"src/thesis-report.mjs"
    src, n = re.subn(r'^ "AMZN":\{"pdf":.*?\},$', ' "AMZN":'+json.dumps(doc["downloads"],separators=(",",":"))+',',
                     module.read_text(), flags=re.M)
    require(n == 1, "AMZN · destino histórico ambiguo")
    module.write_text(src)
    for parent,dependency in [("src/site.mjs",module),("index.html",target/"src/site.mjs")]:
        page = target/parent
        src, n = re.subn(re.escape(dependency.name)+r"\?v=[a-f0-9]{12}", dependency.name+"?v="+sha(dependency)[:12],
                         page.read_text())
        require(n == 1, "AMZN · versiones de módulos")
        page.write_text(src)
    subprocess.run(["node","--input-type=module","-e", r"""
import assert from "node:assert/strict";
import fs from "node:fs";
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv,verifyOfficialThesisDocuments} from "./src/public-theses.mjs";
import {verifyFullReports,renderThesisDownloads,verifyProvisionalReports,THESIS_DOWNLOADS} from "./src/thesis-report.mjs";
const read=name=>JSON.parse(fs.readFileSync("data/"+name+".json","utf8"));
const cat=read("public-theses");
verifyPublicTheses(cat);
const map=new Map(cat.records.map(r=>[r.ticker,r])), r=map.get("AMZN"), tickers=new Set(map.keys());
const full=verifyFullReports(read("thesis-reports"),tickers,map.get("HIMS")?.reviewedHimsEdition);
assert.equal(full.get("AMZN").version,"AMZN · 2026-12-21 · R8");
assert(!verifyProvisionalReports(read("provisional-thesis-reports"),cat.records,full).has("AMZN"));
const docs=verifyOfficialThesisDocuments(cat.official_documents,tickers,cat.official_document_types);
const tab=publicThesisTableRows([{issuer:r}],map,new Map(),null,new Map(),docs,{standaloneArchives:true});
const links=renderThesisDownloads("AMZN");
for(const ref of Object.values(THESIS_DOWNLOADS.AMZN))assert(tab.includes(ref.id)&&links.includes(ref.id));
for(const v of ["AMZN/index.html#sub-9-10-1","AMZN/index.html#report-documents","AMZN/index.html#sub-10-4","15× flujo operativo ajustado","578,42","264,38","16,82","16,95","286,18","785,11"])assert(tab.includes(v),v);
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
"""], cwd=target,check=True)
    print("AMZN · modelo, sensibilidad, escenarios, ficha, CSV y dos enlaces privados verificados.")


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve())
