"""Install only the reviewed AST SpaceMobile edition and reconcile the public price table."""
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

EDITION = ROOT / "research/asts/2026-12-29"
VERSION = "ASTS · 2026-12-29 · 9.4.7"


def verify_model(motor, row):
    """Rebuild the four published paths and the separate deployment comparison."""
    from statistics import median

    def close(x, y):
        return x == y if x is None or y is None else math.isclose(x, y, rel_tol=1e-10, abs_tol=1e-7)

    def verify(data, **values):
        for key, value in values.items():
            require(close(data[key], value), f"ASTS · conciliación de {key}")

    require(motor["reference"] == row and row["referencePrice"] == 26.50
            and row["referenceDate"] == "2026-12-28" and row["targetDate"] == "2031-12-31",
            "ASTS · fecha, precio y horizonte")
    years = (date.fromisoformat(row["targetDate"]) - date.fromisoformat(row["referenceDate"])).days / 365.25
    verify(motor, years=years)
    paths = motor["cases"] + [motor["planCase"]]
    require([m["case"] for m in paths] == ["Adverso", "Central", "Favorable", "Extraordinario", "Plan"]
            and len(motor["ops"]) == 5, "ASTS · escenarios y plan")
    historical = {}
    for symbol in ("VSAT", "KTOS", "LHX"):
        obs = [q for q in motor["peers"] if q["t"] == symbol and q["date"][:4] != "2026"]
        require(len(obs) == 3, "ASTS · comparables por cierre")
        for q in obs:
            verify(q, m=(q["px"] * q["sh"] + q["debt"] + q["other"] - q["cash"]) / q["rev"])
        historical[symbol] = median(q["m"] for q in obs)
    network = historical["VSAT"]
    projects = median([historical["LHX"], historical["KTOS"]])
    bonds = motor["bonds"]
    require(close(sum(n for n, *_ in bonds), 3703.514), "ASTS · convertibles")
    reserve = sum(e for _, _, e, _ in bonds)
    coupon = sum(n * rate for n, rate, _, _ in bonds)

    def claims(value, outstanding):
        equity, shares = value, outstanding
        for face, _, units, _ in sorted(bonds, key=lambda x: x[0] / x[2]):
            if equity * units > face * shares:
                equity += face
                shares += units
        return (equity / shares if equity > 0 else None), shares, equity

    for i, (case, spec) in enumerate(zip(paths, motor["ops"])):
        require(len(case["qtr"]) == 20 and len(case["rows"]) == 5, "ASTS · horizonte de liquidez")
        fleet, sales = 12, 175
        cash = 2798.911 + (sales - 88.575) * .4 - 135 - 30 - 450 - 400 - 3
        debt = 4160.969
        shares = 390.109649 + 12 + 12.999503
        raised, minimum, first = 0, cash, None
        verify(case, initial=shares, q4=cash - 2798.911)
        for j, annual in enumerate(case["rows"]):
            before = cash
            count = spec["bb"][j]
            average = (fleet + count) / 2
            available = min(1, max(0, (average - 12) / 33)) if count >= 25 else 0
            if (i, j) == (4, 0):
                available = 1
            users = spec["eligible"][j] * spec["attach"][j] * available
            mobile = users * 12 * spec["rate"]
            equipment, public = spec["equip"][j], spec["gov"][j]
            japan = [225, 450, 225, 0, 0][j]
            prior, sales = sales, mobile + equipment + public + japan
            gross = mobile * spec["gm"] + .10 * equipment + .45 * public + .20 * japan
            ebitda = gross - [590, 655, 715, 775, 835][j] - 110 - 60 - .015 * sales
            depreciation = average * 27 / 7 + 90
            ebit = ebitda - depreciation
            operating = ebit - .21 * max(0, ebit)
            interest = coupon + [29, 28, 2, 0, 0][j]
            working = .12 * (sales - prior)
            cfo = ebitda - interest - .21 * max(0, ebit - interest) - working
            deployments = 27 * (count - fleet)
            capex = deployments - min(.75 * deployments, [495, 440, 165, 0, 0][j])
            capex += [50, 65, 215, 105, 125][j] + [460, 250, 175, 135, 90][j]
            other = [550, 760, 620, 0, 0][j]
            opening_funding = raised
            for k, weight in enumerate((.4, .2, .2, .2)):
                amort = [8.788, 10, 10, 8.667, 0][j] / 4
                secured = (j, k) == (1, 3)
                payment = amort + (420 if secured else 0)
                release = 428.4 if secured else 0
                debt -= payment
                spend = weight * (capex + other)
                interim = cash - spend - payment + release
                issue = max(0, 300 - interim - min(0, cfo / 4)) / .96
                if issue > 1e-6 and first is None:
                    first = f"{2027+j} T{k+1}"
                shares += issue / spec["issue"]
                raised += issue
                start = cash
                cash = interim + .96 * issue + cfo / 4
                minimum = min(minimum, cash, interim + .96 * issue)
                verify(case["qtr"][4*j+k], yr=2027+j, q=k+1, start=start, spend=spend, repay=payment,
                       release=release, due=interim, funds=cfo/4, issue=issue, fee=.04*issue,
                       cash=cash, shares=shares, debt=debt)
            verify(annual, year=2027+j, bb=count, users=users, red=mobile, proyectos=sales-mobile,
                   sales=sales, gross=gross, ebitda=ebitda, dep=depreciation, ebit=ebit, margin=ebit/sales,
                   begin=before, ii=interest, wc=working, ocf=cfo, cap=capex, fcf=cfo-capex, other=other,
                   fcff=operating+depreciation-working-capex, cash=cash, debt=debt, shares=shares,
                   raisegross=raised-opening_funding)
            fleet = count
        ev = network * mobile * [.675, 1, 1.5, 1.5, 1][i]
        ev += projects * (sales-mobile) * [.45, .75, 1.25, 1.25, .75][i]
        net = cash - 300 - debt
        price, diluted, equity = claims(ev + net, shares)
        require(minimum > 299.99999 and first == case["first"] and price is not None, "ASTS · financiación")
        require((800 - shares - reserve < 0) == (i == 0), "ASTS · voto adicional en el adverso")
        # Discount the years after exit to 31 December 2031, with explicit reinvestment.
        discounted = 0
        for t, rate in enumerate((.10, .08125, .0625, .04375, .025), 1):
            investment = operating * rate / .15
            operating *= 1 + rate
            flow = operating - investment
            discounted += flow / 1.12**t
            verify(case["tr"][t-1], rate=rate, inv=investment, flow=flow, pv=flow/1.12**t)
        terminal = operating * 1.025 * (1 - .025 / .15)
        discounted += terminal / (.12 - .025) / 1.12**5
        cagr = (price / 26.50)**(1 / years) - 1
        verify(case, ev=ev, mu=ev/sales, net=net, raised=raised, short=0, mincash=minimum,
               pre=shares, final=diluted, equity=equity, bridge=equity-ev, auth=800-shares-reserve,
               px=price, cagr=cagr, five=(price/26.50)**.2-1, entry=price/1.15**years,
               terminal=terminal, de=discounted, dcf=claims(discounted + net, shares)[0])
        if i < 4:
            label = ("bear", "base", "bull", "extraordinary")[i]
            verify(row, **{label + "Target":price, label + "Cagr":100*cagr})
    verify(row, priceFor15=row["baseTarget"] / 1.15**years)
    for result, rate in zip(motor["reverse"], (0, .10, .15), strict=True):
        target = 26.50 * (1 + rate)**years
        verify(result, target=target, price=target, sales=30*result["users"]+780,
               adoption=result["users"]/1500)



def install(dist):
    require(dist.is_dir() and dist != ROOT and (dist/"data").is_dir(), "ASTS · destino")
    doc = read(EDITION/"entrega.json")
    receipt = EDITION/"validacion.json"
    seal = read(receipt)
    report = dict(doc["report"], publication_gate="approved")
    row, links = doc["record"], doc["downloads"]
    require(report["ticker"] == row["ticker"] == "ASTS" and report["version"] == seal["version"] == VERSION
            and report["html_sha256"] == seal["web"]
            and sha(receipt) == read(ROOT/"docs/G05_EDITIONS.json")["ASTS"]["sha256"], "ASTS · edición")
    require(seal["files"] == {f:sha(EDITION/f) for f in ("index.html","calculos.json","entrega.json")},
            "ASTS · expediente modificado")
    require(links["sheets"]["mime"] == "application/vnd.google-apps.spreadsheet"
            and links["sheets"]["gid"] == 226671723 and links["pdf"]["bytes"] == 7399744, "ASTS · destinos")
    web = (EDITION/"index.html").read_text()
    check_evidence("ASTS", web, seal, row, links["pdf"], dist)
    thesis_archive.verify("ASTS", web, seal)
    motor = read(EDITION/"calculos.json")
    require(fingerprint(motor["growth"]) == seal["growth_sha256"], "ASTS · registro de crecimiento")
    verify_model(motor, row)
    folder = dist / "reports/ASTS"
    folder.mkdir(parents=True, exist_ok=False)
    for name in (*seal["files"], "validacion.json"):
        content = (EDITION/name).read_text()
        content = content.replace("https://docs.google.com/spreadsheets/d/"+links["sheets"]["id"]+"/edit","")
        content = content.replace("https://drive.google.com/file/d/"+links["pdf"]["id"]+"/view","")
        require(not re.search(r"(?:drive|docs)\.google\.com|file:/{2}|/Users/|/private/tmp/|\.xlsx|"
                              r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|access_token|data:application/", content, re.I),
                "ASTS · referencia privada en " + name)
        if name in ("index.html", "calculos.json", "validacion.json"):
            shutil.copyfile(EDITION/name, folder/name)
            require(sha(folder/name) == sha(EDITION/name), "ASTS · copia " + name)
    thesis_growth.check_growth(receipt, "ASTS", dist, seal, row)
    thesis_sector.edition(ROOT, "ASTS", receipt, folder, web, row)
    require(not any(r["ticker"] == "ASTS" for r in read(dist/"data/provisional-thesis-reports.json")["reports"]),
            "ASTS · edición provisional duplicada")
    for name, key in (("public-theses","records"), ("thesis-reports","reports")):
        path = dist/"data"/(name+".json")
        payload = read(path)
        matches = [r for r in payload[key] if r["ticker"] == "ASTS"]
        others = [r for r in payload[key] if r["ticker"] != "ASTS"]
        if key == "records":
            require(len(matches) == 1 and fingerprint(matches[0]) == seal["previous_record"]
                    == "d4da5d47dff88ff2d7b1c63908ab278a8966569082963d1677ce640fe9337e63",
                    "ASTS · se ha modificado la ficha histórica del 25 de julio")
            payload[key] = [row if r["ticker"] == "ASTS" else r for r in payload[key]]
        else:
            require(not matches, "ASTS · informe duplicado")
            payload[key].append(report)
        payload["published_as_of"] = max(payload["published_as_of"], report["document_date"])
        path.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",",":"))+"\n")
        require(others == [r for r in read(path)[key] if r["ticker"] != "ASTS"], "ASTS · otros emisores")
    module = dist/"src/thesis-report.mjs"
    src = module.read_text()
    legacy = [line for line in src.splitlines() if line.startswith(' "ASTS":')]
    require(len(legacy) == 1 and '1AATEydXOs26PmMMNOUcjpV808n5yFyQc' in legacy[0]
            and '"bytes":12191' in legacy[0], "ASTS · destino histórico ambiguo")
    module.write_text(src.replace(legacy[0], ' "ASTS":'+json.dumps(links,separators=(",",":"))+','))
    for parent, dependency in (("src/site.mjs",module), ("index.html",dist/"src/site.mjs")):
        path = dist/parent
        text, count = re.subn(re.escape(dependency.name)+r"\?v=[0-9a-f]{12}",
                              dependency.name+"?v="+sha(dependency)[:12], path.read_text())
        require(count == 1, "ASTS · versiones del lector")
        path.write_text(text)
    subprocess.run(["node","--input-type=module","-e", r"""
import assert from "node:assert/strict";
import fs from "node:fs";
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv} from "./src/public-theses.mjs";
import {verifyFullReports,verifyProvisionalReports,renderThesisDownloads,THESIS_DOWNLOADS,partitionThesisResearch} from "./src/thesis-report.mjs";
const read=name=>JSON.parse(fs.readFileSync("data/"+name+".json","utf8"));
const cat=read("public-theses");
verifyPublicTheses(cat);
const map=new Map(cat.records.map(r=>[r.ticker,r])), r=map.get("ASTS");
const full=verifyFullReports(read("thesis-reports"),new Set(map.keys()),map.get("HIMS")?.reviewedHimsEdition);
assert.equal(full.get("ASTS").version,"ASTS · 2026-12-29 · 9.4.7");
assert.equal(partitionThesisResearch(full.get("ASTS")).length,13);
assert(!verifyProvisionalReports(read("provisional-thesis-reports"),cat.records,full).has("ASTS"));
const tab=publicThesisTableRows([{issuer:r}],map,new Map(),null,new Map(),new Map(),{standaloneArchives:true});
const links=renderThesisDownloads("ASTS");
for(const ref of Object.values(THESIS_DOWNLOADS.ASTS)) assert(tab.includes(ref.id)&&links.includes(ref.id));
for(const value of ["./reports/ASTS/index.html", "#sub-9-10-1","#sub-10-4","#report-documents",
                    "26,50","10,36","5,14","127,13","-59,17","-17,10","15,77","36,77","Solo estrés","28/12/2026"])
 assert(tab.includes(value),value);
assert(!tab.includes("provisional")&&!tab.includes("1AATEydXOs26PmMMNOUcjpV808n5yFyQc"));
const [header,line]=publicThesisCsv([{issuer:r}],map,new Map());
for(const [field,key] of Object.entries({
 precio_referencia_estudio:"referencePrice",bear_2031_cagr:"bearCagr",central_2031_cagr:"baseCagr",
 bull_2031_cagr:"bullCagr",cagr_exito_extraordinario:"extraordinaryCagr",precio_15pct:"priceFor15",
 objetivo_central_2031:"baseTarget",objetivo_exito_extraordinario:"extraordinaryTarget"
}))assert.equal(line[header.indexOf(field)],r[key],field);
assert(line[header.indexOf("motivo_exito_extraordinario")].includes("prueba de estrés"));
const [mixed,asts,other]=publicThesisCsv([{issuer:r},{issuer:map.get("NVDA")}],map,new Map());
assert.equal(asts[mixed.indexOf("fecha_objetivo")],"2031-12-31");
assert.equal(other[mixed.indexOf("fecha_objetivo")],map.get("NVDA").targetDate);
assert.equal(asts[mixed.indexOf("central_cagr")],r.baseCagr);
assert.equal(other[mixed.indexOf("objetivo_central")],map.get("NVDA").baseTarget);
"""], cwd=dist, check=True)
    print("ASTS · 9.4.7 · cuatro escenarios, plan parcial, ficha, CSV, lector, archivo y descargas privadas verificados.")


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve())
