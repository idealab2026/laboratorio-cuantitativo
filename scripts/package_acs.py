"""Install only the reviewed ACS edition and reconcile the public price table."""
from datetime import date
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

EDITION = ROOT / "research/acs/2026-12-28"
VERSION = "ACS.MC · 2026-12-28 · 9.4.7"


def verify_model(motor, row):
    """Rebuild ACS equity, available cash and the four exit paths from the public inputs."""
    params, ops = motor["parameters"], motor["ops"]
    start, end = (date.fromisoformat(row[k]) for k in ("referenceDate", "targetDate"))
    years = (end - start).days / 365.25
    close = row["referencePrice"]
    groups = motor["sector"]["plan"]["valuation"]["groups"]
    require(start == date(2026, 12, 28) and end == date(2031, 12, 31) and row["currency"] == "EUR"
            and params["close"] == close == 88.35 and len(motor["cases"]) == len(ops["scenarios"]) == 4,
            "ACS.MC · referencia, unidades o escenarios")

    def check(actual, expected, field):
        require(math.isclose(actual, expected, rel_tol=1e-10, abs_tol=1e-8), "ACS.MC · " + field)

    def verify(part, **expected):
        for name, value in expected.items():
            check(part[name], value, name)

    check(motor["years"], years, "horizonte")
    names = ("Adverso", "Central", "Favorable", "Extraordinario")
    for i, key in enumerate(("bear", "base", "bull", "extraordinary")):
        case, scenario = motor["cases"][i], ops["scenarios"][i]
        require(case["name"] == names[i] and case["viable"] is True and len(case["rows"]) == 6
                and len(case["quarters"]) == 20, "ACS.MC · calendario")
        debt, cash, dividends, balances = 908, 11918 * .25, [], []
        for j, annual in enumerate(case["rows"]):
            progress = min(1, j / 4)
            period = progress if j < 5 else 1 + scenario["velocity"] / 4
            sales = [a + period * (b * v - a)
                     for a, b, v in zip(ops["start"], ops["end"], scenario["volume"])]
            margins = [a + progress * (b - a + d)
                       for a, b, d in zip(ops["pre"], ops["post"], scenario["margin"])]
            contribution = [s * m * c for s, m, c in zip(sales, margins, ops["conv"])]
            contribution.append((119 * 1.05**j + 29 - 17 * (1-progress)) * 4/3
                                * (1 + (scenario["infra"]-1) * progress))
            net_income = sum(contribution) - 284 * 1.02**j - (debt - 908) * .04 * .72
            nocf = net_income * (1 + 279/1061) + sum(sales) * ((949-525-390)/54357 - scenario["friction"])
            shares = 277.097885 * (1 - .0318 * (1-progress)) + .575 * max(0, j-3)
            verify(annual, year=2026+j, sales=sum(sales), bn=net_income, nocf=nocf, shares=shares)
            if not j:
                continue
            investment = 850 if i == 0 else 1450
            partners = net_income * 186/1061
            payout = max(0, min(params["payout"][j-1] * (.25 if i == 0 else 1),
                                cash + nocf - investment - partners))
            dividends.append(payout / shares)
            due = params["maturities"][j-1] / 4
            for q in range(4):
                pay = payout * (.25, 0, .75, 0)[q]
                net = (nocf * (.23, .23, .23, .31)[q] - investment * (.32, .27, .25, .16)[q]
                       - partners * (.30, .25, .20, .25)[q] - pay)
                cash += net
                debt -= net
                balances.append(cash)
                verify(case["quarters"][4*(j-1)+q], y=2026+j, q=q+1, due=due, refi=due,
                       cash=cash, debt=debt, div=pay, flow=net)
            verify(annual, cash=cash, debt=debt, div=payout, dps=dividends[-1], invest=investment)
        require(min(balances) >= 0 and min(nocf, net_income, shares) > 0, "ACS.MC · continuidad")
        multiples = [groups[k]["cases"][scenario["regime"]]["multiple"]
                     for k in ("digital", "mixto", "mixto", "mixto")]
        equity = sum(x*m for x, m in zip(contribution, multiples)) * net_income / sum(contribution)
        def price(value):
            exercised = 7 if value > 90.15 * shares else 0
            return (value + exercised * 90.15) / (shares + exercised)
        target = price(equity)
        annualized = (target / close)**(1 / years) - 1
        def discounted(rate):
            return target / (1 + rate)**years + sum(
                payment / (1 + rate)**(years-5+t) for t, payment in enumerate(dividends, 1))
        cost, ron, growth = (scenario[f] for f in ("wacc", "ron", "g"))
        require(cost > growth and ron > 0, "ACS.MC · descuento")
        ni, present = net_income, 0
        for t in range(1, 6):
            g = .08 + (growth - .08) * t/5
            ni *= 1 + g
            present += ni * (1-g/ron) / (1+cost)**t
        present += ni * (1+growth) * (1-growth/ron) / (cost-growth) / (1+cost)**5
        verify(case, bn=net_income, eq=equity, mu=equity/net_income, px=target, dcf=price(present),
               mincash=min(balances), cagr=annualized, c5=(target/close)**.2-1, dc=sum(dividends),
               entry=target/1.15**years, inc=discounted(.15))
        check(discounted(case["total"]), close, "retorno con efectivo")
        check(row[key+"Target"], target, key)
        check(row[key+"Cagr"], annualized*100, key)
        if key == "base":
            check(row["priceFor15"], target/1.15**years, "entrada sin distribuciones")
    annex = motor["history"]
    require(len(annex["market"]) == 13 and len(annex["sessions"]) == 13
            and len(annex["regression36"]) == 25 and len(annex["alpha"]) == 61,
            "ACS.MC · historia de mercado")
    for r, day in zip(annex["market"], annex["sessions"]):
        verify(r, cap=r["price"]*r["issued"], ev=r["cap"]+r["debt"], ps=r["cap"]/r["sales"])
        require(day["t"] == r["label"] and r["available"] < day["date"] <= r["date"],
                "ACS.MC · fecha de disponibilidad y cotización")
        if day["shares"] is not None:
            verify(day, netps=day["price"]*day["shares"]/r["sales"],
                   netps_market_date=r["price"]*day["shares"]/r["sales"])
        else:
            require(day["netps"] is None and day["netps_market_date"] is None,
                    "ACS.MC · títulos en circulación sin dato")
    for a, b, c in zip(annex["pre"], annex["change"], annex["underlying"]):
        if a is None:
            require(b is None and c is None, "ACS.MC · hueco de caja")
        else:
            check(c, a-b, "caja subyacente")


def install(dist):
    require(dist.is_dir() and dist != ROOT and (dist/"data").is_dir(), "ACS.MC · destino")
    doc = read(EDITION/"entrega.json")
    receipt = EDITION/"validacion.json"
    seal = read(receipt)
    report = dict(doc["report"], publication_gate="approved")
    row, links = doc["record"], doc["downloads"]
    require(report["ticker"] == row["ticker"] == "ACS.MC" and report["version"] == seal["version"] == VERSION
            and report["html_sha256"] == seal["web"]
            and sha(receipt) == read(ROOT/"docs/G05_EDITIONS.json")["ACS.MC"]["sha256"], "ACS.MC · edición")
    require(seal["files"] == {f:sha(EDITION/f) for f in ("index.html","calculos.json","entrega.json")},
            "ACS.MC · expediente modificado")
    require(links["sheets"]["mime"] == "application/vnd.google-apps.spreadsheet"
            and links["sheets"]["gid"] == 226671723 and links["pdf"]["bytes"] == 6060254, "ACS.MC · destinos")
    web = (EDITION/"index.html").read_text()
    check_evidence("ACS.MC", web, seal, row, links["pdf"], dist)
    thesis_archive.verify("ACS.MC", web, seal)
    motor = read(EDITION/"calculos.json")
    require(fingerprint(motor["growth"]) == seal["growth_sha256"], "ACS.MC · registro de crecimiento")
    verify_model(motor, row)
    folder = dist / "reports/ACS.MC"
    folder.mkdir(parents=True, exist_ok=False)
    for name in (*seal["files"], "validacion.json"):
        content = (EDITION/name).read_text()
        content = content.replace("https://docs.google.com/spreadsheets/d/"+links["sheets"]["id"]+"/edit","")
        content = content.replace("https://drive.google.com/file/d/"+links["pdf"]["id"]+"/view","")
        require(not re.search(r"(?:drive|docs)\.google\.com|file:/{2}|/Users/|/private/tmp/|\.xlsx|"
                              r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|access_token|data:application/", content, re.I),
                "ACS.MC · referencia privada en " + name)
        if name in ("index.html", "calculos.json", "validacion.json"):
            shutil.copyfile(EDITION/name, folder/name)
            require(sha(folder/name) == sha(EDITION/name), "ACS.MC · copia " + name)
    thesis_growth.check_growth(receipt, "ACS.MC", dist, seal, row)
    thesis_sector.edition(ROOT, "ACS.MC", receipt, folder, web, row)
    require(not any(r["ticker"] == "ACS.MC" for r in read(dist/"data/provisional-thesis-reports.json")["reports"]),
            "ACS.MC · edición provisional duplicada")
    for name, key in (("public-theses","records"), ("thesis-reports","reports")):
        path = dist/"data"/(name+".json")
        payload = read(path)
        matches = [r for r in payload[key] if r["ticker"] == "ACS.MC"]
        others = [r for r in payload[key] if r["ticker"] != "ACS.MC"]
        if key == "records":
            require(len(matches) == 1 and fingerprint(matches[0]) == seal["previous_record"]
                    == "5f9d703b2700aa332270f69beda99baec8ed164240347664f6bbb9c999484b02",
                    "ACS.MC · se ha modificado la ficha histórica del 19 de octubre")
            payload[key] = [row if r["ticker"] == "ACS.MC" else r for r in payload[key]]
        else:
            require(not matches, "ACS.MC · informe duplicado")
            payload[key].append(report)
        payload["published_as_of"] = max(payload["published_as_of"], report["document_date"])
        path.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",",":"))+"\n")
        require(others == [r for r in read(path)[key] if r["ticker"] != "ACS.MC"], "ACS.MC · otros emisores")
    module = dist/"src/thesis-report.mjs"
    src = module.read_text()
    legacy = [line for line in src.splitlines() if line.startswith(' "ACS.MC":')]
    require(len(legacy) == 1 and '1Z40R0SJxRDoTH3zyA7g9ONuy7Y34oR8t' in legacy[0]
            and '"bytes":12374' in legacy[0], "ACS.MC · destino histórico ambiguo")
    module.write_text(src.replace(legacy[0], ' "ACS.MC":'+json.dumps(links,separators=(",",":"))+','))
    for parent, dependency in (("src/site.mjs",module), ("index.html",dist/"src/site.mjs")):
        path = dist/parent
        text, count = re.subn(re.escape(dependency.name)+r"\?v=[0-9a-f]{12}",
                              dependency.name+"?v="+sha(dependency)[:12], path.read_text())
        require(count == 1, "ACS.MC · versiones del lector")
        path.write_text(text)
    subprocess.run(["node","--input-type=module","-e", r"""
import assert from "node:assert/strict";
import fs from "node:fs";
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv} from "./src/public-theses.mjs";
import {verifyFullReports,verifyProvisionalReports,renderThesisDownloads,THESIS_DOWNLOADS,partitionThesisResearch} from "./src/thesis-report.mjs";
const read=name=>JSON.parse(fs.readFileSync("data/"+name+".json","utf8"));
const cat=read("public-theses");
verifyPublicTheses(cat);
const map=new Map(cat.records.map(r=>[r.ticker,r])), r=map.get("ACS.MC");
const full=verifyFullReports(read("thesis-reports"),new Set(map.keys()),map.get("HIMS")?.reviewedHimsEdition);
assert.equal(full.get("ACS.MC").version,"ACS.MC · 2026-12-28 · 9.4.7");
assert.equal(partitionThesisResearch(full.get("ACS.MC")).length,13);
assert(!verifyProvisionalReports(read("provisional-thesis-reports"),cat.records,full).has("ACS.MC"));
const tab=publicThesisTableRows([{issuer:r}],map,new Map(),null,new Map(),new Map(),{standaloneArchives:true});
const links=renderThesisDownloads("ACS.MC");
for(const ref of Object.values(THESIS_DOWNLOADS["ACS.MC"])) assert(tab.includes(ref.id)&&links.includes(ref.id));
for(const value of ["./reports/ACS.MC/index.html", "#sub-9-10-1","#sub-10-4","#report-documents",
                    "88,35","115,21","57,22","241,85","-14,65","5,44","13,92","22,27","Solo estrés","28/12/2026"])
 assert(tab.includes(value),value);
assert(!tab.includes("provisional")&&!tab.includes("1Z40R0SJxRDoTH3zyA7g9ONuy7Y34oR8t"));
const [header,line]=publicThesisCsv([{issuer:r}],map,new Map());
for(const [field,key] of Object.entries({
 precio_referencia_estudio:"referencePrice",bear_2031_cagr:"bearCagr",central_2031_cagr:"baseCagr",
 bull_2031_cagr:"bullCagr",cagr_exito_extraordinario:"extraordinaryCagr",precio_15pct:"priceFor15",
 objetivo_central_2031:"baseTarget",objetivo_exito_extraordinario:"extraordinaryTarget"
}))assert.equal(line[header.indexOf(field)],r[key],field);
assert(line[header.indexOf("motivo_exito_extraordinario")].includes("prueba de estrés"));
const [mixed,acs,other]=publicThesisCsv([{issuer:r},{issuer:map.get("NVDA")}],map,new Map());
assert.equal(acs[mixed.indexOf("fecha_objetivo")],"2031-12-31");
assert.equal(other[mixed.indexOf("fecha_objetivo")],map.get("NVDA").targetDate);
assert.equal(acs[mixed.indexOf("central_cagr")],r.baseCagr);
assert.equal(other[mixed.indexOf("objetivo_central")],map.get("NVDA").baseTarget);
"""], cwd=dist, check=True)
    print("ACS.MC · 9.4.7 · cuatro trayectorias, ficha, CSV, lector, archivo y descargas privadas verificados.")


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve())
