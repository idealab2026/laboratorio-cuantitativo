"""Install only the reviewed American Electric Power edition and reconcile the public price table."""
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
from thesis_continuation import paired
import thesis_archive
import thesis_growth
import thesis_sector

EDITION = ROOT / "research/aep/2026-12-31"
VERSION = "AEP · 2026-12-31 · 9.4.7"


def match(actual, expected, context):
    for key, value in expected.items():
        found = actual.get(key)
        require(type(found) in (int, float) and math.isclose(found, value, rel_tol=1e-10, abs_tol=1e-7),
                f"AEP · {context} · {key}: {found} != {value}")


def verify_model(motor, row):
    """Rebuild the four AEP paths, including financing, method tests and the per-share bridge."""
    sector = motor["sector"]
    plan = sector["plan"]
    group = plan["valuation"]["groups"]["Electricas"]
    rule, proof = plan["methodReview"], sector["methodResult"]
    require(rule["selected"] == proof["selected"] == "per"
            and "suspendida" in row["valuationStatus"].lower(), "AEP · elección del método")
    require(row["referenceDate"] == row["studyDate"] == "2026-12-31"
            and row["targetDate"] == "2031-12-31" and row["referencePrice"] == 123.77, "AEP · corte")
    years = (date.fromisoformat(row["targetDate"]) - date.fromisoformat(row["referenceDate"])).days / 365.25
    observed = {o["metric"]: o["value"] for o in rule["observations"] if o["action"] == "test"}
    require(observed == {"sales": 25070, "eps": 6.91}, "AEP · control externo de 2027")
    segments = ("Integradas", "Redes", "Generación", "Otros")
    require(tuple(plan["businesses"]) == segments and len(group["current"]) == 2, "AEP · perímetro")
    per0 = sum(v["pe"] for v in group["current"]) / 2 * group["cases"]["central"]["multiple"] / group["historyMedian"]
    price = row["referencePrice"]
    initial_debt = 54416 + 15600 - 9107 - 2394 - (6944 - 5131) + .97 * 544.52633 - 658
    initial_shares = 544.52633 + 21
    capex = [20400, 23900, 21000, 18100, 17000]
    cash = [8500, 9500, 11000, 12300, 13600]
    payouts = [2300, 2400, 2600, 2700, 2800]
    forwards = [1800, 1455, 0, 0, 0]
    issues = [2700, 2600, 1300, 1300, 1300]
    require(sum(capex) + sum(payouts) - sum(cash) == 58300
            and 1445 + sum(issues) + sum(forwards) == 13900, "AEP · financiación del programa")

    def revenue(j, utility, grid, growth):
        return [13363 * (1 + utility * ([52, 63, 73, 78, 83][j] / 44 - 1)),
                6474 * (1 + grid * ([50, 58, 65, 73, 79][j] / 43 - 1)), 3267 * (1 + growth)**(j + 1), 508]

    # Reconstruct the guidance-implied margins once, before applying operating shocks.
    margins, reference, income = [], [], []
    debt, shares = initial_debt, initial_shares
    for j in range(5):
        new = forwards[j] * 27 / 3255 + issues[j] / price
        need = capex[j] + payouts[j] - cash[j] - issues[j] - forwards[j] - (1445 if not j else 0)
        interest = initial_debt * .044 + (debt + need / 2 - initial_debt) * .0595
        sales = sum(revenue(j, .62, .70, .03))
        other, minority = 520 + 30*j, 130 + 10*j
        if j < 2:
            net = (shares + new / 2) * [6.9, 7.55][j]
            margins.append(((net + minority) / .84 + interest - other) / sales)
        else:
            margins.append(margins[1] + (.32 - margins[1]) * (j - 1) / 3)
        reference.append(sales)
        income.append((sales * margins[j] - interest + other) * .84 - minority)
        shares += new
        debt += need

    def operating_path(model, assumptions, external=False):
        utility, grid, growth, dm, rate, scale, premium, issue = assumptions
        debt, shares = initial_debt, initial_shares
        equity = 32775 + 2103 + (6.55 - 5.24 - .97) * 544.52633
        prev, dividends = 23612, []
        require(len(model["rows"]) == 5, "AEP · número de ejercicios")
        for j, r in enumerate(model["rows"]):
            volumes = revenue(j, utility, grid, growth)
            if external:
                volumes = [v * observed["sales"] / reference[0] for v in volumes]
            sales, work = sum(volumes), capex[j] * scale
            avg0 = shares
            shares += forwards[j] * 27 / 3255 + issues[j] / (price * issue)
            avg = (avg0 + shares) / 2
            ebit = sales * (margins[j] + dm * (.6 + .4 * (j + 1) / 5))
            other, minority = 520 + 30*j, 130 + 10*j
            reserve = 0 if j else 1445
            wc = .04 * (sales - prev)
            offset = cash[j] + .17 * (sales - reference[j]) - wc + .04 * (
                reference[j] - (reference[j-1] if j else 23612)) - income[j]
            uses = work + payouts[j] - issues[j] - forwards[j] - reserve
            interest0 = initial_debt * .044 + (debt - initial_debt) * rate
            # Solve for debt directly. A half-year of interest applies to net new borrowing.
            if external and not j:
                net = observed["eps"] * avg
                gap = uses - offset - net
                ebit = (net + minority) / .84 + interest0 + gap * rate / 2 - other
            else:
                gap = (uses - offset - (ebit + other - interest0) * .84 + minority) / (1 - .42 * rate)
            interest = interest0 + gap * rate / 2
            net = (ebit + other - interest) * .84 - minority
            ocf = offset + net
            debt += gap
            equity += net - payouts[j] + forwards[j] + issues[j]
            investment = work - .17 * sales + wc
            dividends.append(payouts[j] / avg)
            match(r, dict(year=2027+j, sales=sales, cap=work, ebit=ebit, mar=ebit/sales, da=.17*sales,
                  ebitda=ebit+.17*sales, tax=.16*(ebit+other-interest), interest=interest, other=other,
                  mi=minority, net=net, avg=avg, shares=shares, eps=net/avg, endEPS=net/shares, ocf=ocf,
                  wc=wc, inv=investment, fcf=ocf-work, fcfe=ocf-work+gap, fcff=ebit*.84-investment,
                  nopat=ebit*.84, div=payouts[j], dps=dividends[j], gap=gap, debt=debt, eq=equity,
                  stock=issues[j], fw=forwards[j], reserve=reserve, coverage=ebit/interest,
                  **dict(zip(segments, volumes))), f"estado {2027+j}")
            require(ebit > interest and shares < 898, "AEP · continuidad")
            prev = sales
        require(debt <= initial_debt+44400+7443 and net > 0, "AEP · crédito y resultado")
        end, last = model["rows"][-1], model["rows"][-2]
        bridge = 418 - 1268 - debt
        market = sum(end[k] * paired(plan, group, .04, end[k]/last[k]-1, 2, .066, .02,
                     anchor=group["historyMedian"])["multiple"] for k in segments) / sales
        per = per0 + premium
        target = net * per / shares
        ev = target * shares - bridge
        match(model, dict(px=target, per=per, multiple=ev/ebit, mktmult=market, market=(market*ebit+bridge)/shares,
              ev=ev, eq=net*per, bridge=bridge, debt=debt, shares=shares, cagr=(target/price)**(1/years)-1,
              five=(target/price)**.2-1, entry=target/1.15**years), "salida")
        require(model["dividends"] == [r["dps"] for r in model["rows"]] and model["irr"] > -1,
                "AEP · fechas de pago")
        total = sum(v / (1 + model["irr"])**j for j, v in enumerate(dividends, 1)) + target / (1 + model["irr"])**5
        match(row, dict(referencePrice=total), "TIR")
        pv, weight = discounted(model, model["dcfpath"], .066, 5, True)
        match(model, dict(dcf=(pv+bridge)/shares, dcfev=pv, dcfmult=pv/ebit, weight=weight), "flujos")

    def discounted(model, rows, cost, span, check_pv):
        last, end = model["rows"][-2:]
        levels = {k:end[k] for k in segments}
        previous = end["sales"]
        excess = end["cap"] - end["da"] - .075*previous
        total = 0
        require(len(rows) == span+3 and cost > .02, "AEP · transición")
        for n, r in enumerate(rows,1):
            t = max(0, n-2) / (span+1)
            for k in segments:
                levels[k] *= (1-t) * end[k]/last[k] + t * 1.02
            sales = sum(levels.values())
            ebit = sales * end["mar"]
            extra = max(0, 1-n/5) * excess
            wc = .04 * (sales-previous)
            investment = .075 * sales + extra + wc
            funds = ebit * .84 - investment
            pv = funds / (1+cost)**n if n < len(rows) else funds / ((cost-.02)*(1+cost)**(n-1))
            total += pv
            match(r, dict(year=2031+n, sales=sales, ebit=ebit, nopat=ebit*.84, growth=sales/previous-1,
                  expansion=investment-wc, wc=wc, funds=funds, extra=extra, investment=investment,
                  **levels, **({"pv":pv} if check_pv else {})), f"descuento {2031+n}")
            previous = sales
        return total, pv/total

    assumptions = [(.52,.59,0,-.025,.0675,.94,-3,.82), (.62,.70,.03,0,.0595,1,0,1),
                   (.71,.81,.052,.015,.0545,1,1,1.08), (.82,.90,.08,.025,.0515,1.05,2,1.12)]
    require(len(motor["models"]) == 4, "AEP · cuatro casos")
    for j, prefix in enumerate(("bear","base","bull","extraordinary")):
        m = motor["models"][j]
        operating_path(m, assumptions[j])
        for record in (row, motor["record"]):
            match(record, {prefix+"Target":m["px"], prefix+"Cagr":100*m["cagr"],
                  "priceFor15":motor["models"][1]["entry"]}, "ficha")
    external = motor["tests"]["externo"]
    operating_path(external, assumptions[1], True)
    for label, cost, span in (("ref",.066,5), ("external",.066,5), ("long",.066,8),
                              ("short",.066,2), ("discountDown",.056,5), ("discountUp",.076,5)):
        sample = proof["scenarios"][label]
        model = external if label == "external" else motor["models"][1]
        require(sample["rows"][:5] == model["rows"], "AEP · presupuesto de contraste")
        pv, weight = discounted(model, sample["rows"][5:], cost, span, False)
        ebit = model["rows"][-1]["ebit"]
        match(sample, dict(transition=span, r=cost, shares=model["shares"], bridge=model["bridge"],
              sales=model["rows"][-1]["sales"], ebit=ebit, weight=weight), label)
        for key, ev in (("flujos", pv), ("per", model["ev"]), ("mercado", model["mktmult"]*ebit)):
            value = (ev + model["bridge"]) / model["shares"]
            match(sample["methods"][key], dict(price=value, mult=ev/ebit, ev=ev,
                  cagr=(value/price)**(1/years)-1), f"{label} · {key}")
    for name in ("crisis","cierre","sinRefi","sinPlan","plano","sinVolumen","sinMultiplo","sobrecoste","sinFlujo"):
        test = motor["tests"][name]
        require(test.get("suspended") and "px" not in test, "AEP · suspensión en " + name)
    thesis_sector.calculate(motor, "AEP", row)


def install(dist):
    require(dist.is_dir() and dist != ROOT and (dist/"data").is_dir(), "AEP · destino")
    doc = read(EDITION/"entrega.json")
    receipt = EDITION/"validacion.json"
    seal = read(receipt)
    report = dict(doc["report"], publication_gate="approved")
    row, links = doc["record"], doc["downloads"]
    require(report["ticker"] == row["ticker"] == "AEP" and report["version"] == seal["version"] == VERSION
            and report["html_sha256"] == seal["web"]
            and sha(receipt) == read(ROOT/"docs/G05_EDITIONS.json")["AEP"]["sha256"], "AEP · edición")
    require(seal["files"] == {f:sha(EDITION/f) for f in ("index.html","calculos.json","entrega.json")},
            "AEP · expediente modificado")
    require(links["sheets"]["mime"] == "application/vnd.google-apps.spreadsheet"
            and links["sheets"]["gid"] == 226671723 and links["pdf"]["bytes"] == 6658653
            and links["pdf"]["id"] == "1rxqBNeEptm8OM3fJOKE3yz4fl2Haal7k"
            and links["sheets"]["id"] == "1iNuz1UwMZatereyYZINVYhe6_dPiIaKpwd3lrXHDsqU", "AEP · destinos")
    web = (EDITION/"index.html").read_text()
    check_evidence("AEP", web, seal, row, links["pdf"], dist)
    thesis_archive.verify("AEP", web, seal)
    motor = read(EDITION/"calculos.json")
    require(fingerprint(motor["growth"]) == seal["growth_sha256"], "AEP · registro de crecimiento")
    verify_model(motor, row)
    folder = dist / "reports/AEP"
    folder.mkdir(parents=True, exist_ok=False)
    for name in (*seal["files"], "validacion.json"):
        content = (EDITION/name).read_text()
        content = content.replace("https://docs.google.com/spreadsheets/d/"+links["sheets"]["id"]+"/edit","")
        content = content.replace("https://drive.google.com/file/d/"+links["pdf"]["id"]+"/view","")
        require(not re.search(r"(?:drive|docs)\.google\.com|file:/{2}|/Users/|/private/tmp/|\.xlsx|"
                              r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|access_token|data:application/", content, re.I),
                "AEP · referencia privada en " + name)
        if name in ("index.html", "calculos.json", "validacion.json"):
            shutil.copyfile(EDITION/name, folder/name)
            require(sha(folder/name) == sha(EDITION/name), "AEP · copia " + name)
    thesis_growth.check_growth(receipt, "AEP", dist, seal, row)
    thesis_sector.edition(ROOT, "AEP", receipt, folder, web, row)
    require(not any(r["ticker"] == "AEP" for r in read(dist/"data/provisional-thesis-reports.json")["reports"]),
            "AEP · edición provisional duplicada")
    for name, key in (("public-theses","records"), ("thesis-reports","reports")):
        path = dist/"data"/(name+".json")
        payload = read(path)
        matches = [r for r in payload[key] if r["ticker"] == "AEP"]
        others = [r for r in payload[key] if r["ticker"] != "AEP"]
        if key == "records":
            require(len(matches) == 1 and fingerprint(matches[0]) == seal["previous_record"]
                    == "88e0b6c5d09cfbe312f5b17f00befe2fcfbcd4e8730f1228aee0e9a011451431",
                    "AEP · se ha modificado la ficha histórica del 23 de septiembre")
            payload[key] = [row if r["ticker"] == "AEP" else r for r in payload[key]]
        else:
            require(not matches, "AEP · informe duplicado")
            payload[key].append(report)
        payload["published_as_of"] = max(payload["published_as_of"], report["document_date"])
        path.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",",":"))+"\n")
        require(others == [r for r in read(path)[key] if r["ticker"] != "AEP"], "AEP · otros emisores")
    module = dist/"src/thesis-report.mjs"
    src = module.read_text()
    legacy = [line for line in src.splitlines() if line.startswith(' "AEP":')]
    require(len(legacy) == 1 and '1Z-ooQHZBwQ4dyA23OGcxV6l0LJY22LuR' in legacy[0]
            and '"bytes":8666' in legacy[0], "AEP · destino histórico ambiguo")
    module.write_text(src.replace(legacy[0], ' "AEP":'+json.dumps(links,separators=(",",":"))+','))
    for parent, dependency in (("src/site.mjs",module), ("index.html",dist/"src/site.mjs")):
        path = dist/parent
        text, count = re.subn(re.escape(dependency.name)+r"\?v=[0-9a-f]{12}",
                              dependency.name+"?v="+sha(dependency)[:12], path.read_text())
        require(count == 1, "AEP · versiones del lector")
        path.write_text(text)
    subprocess.run(["node","--input-type=module","-e", r"""
import assert from "node:assert/strict";
import fs from "node:fs";
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv} from "./src/public-theses.mjs";
import {verifyFullReports,verifyProvisionalReports,renderThesisDownloads,THESIS_DOWNLOADS,partitionThesisResearch} from "./src/thesis-report.mjs";
const read=name=>JSON.parse(fs.readFileSync("data/"+name+".json","utf8"));
const cat=read("public-theses");
verifyPublicTheses(cat);
const map=new Map(cat.records.map(r=>[r.ticker,r])), r=map.get("AEP");
const full=verifyFullReports(read("thesis-reports"),new Set(map.keys()),map.get("HIMS")?.reviewedHimsEdition);
assert.equal(full.get("AEP").version,"AEP · 2026-12-31 · 9.4.7");
assert.equal(partitionThesisResearch(full.get("AEP")).length,13);
assert(!verifyProvisionalReports(read("provisional-thesis-reports"),cat.records,full).has("AEP"));
const tab=publicThesisTableRows([{issuer:r}],map,new Map(),null,new Map(),new Map(),{standaloneArchives:true});
const links=renderThesisDownloads("AEP");
for(const ref of Object.values(THESIS_DOWNLOADS.AEP)) assert(tab.includes(ref.id)&&links.includes(ref.id));
for(const value of ["./reports/AEP/index.html", "#sub-9-10-1","#sub-10-4","#report-documents",
                    "123,77","162,09","80,59","260,55","-4,93","5,54","11,68","16,06","Solo estrés","31/12/2026"])
 assert(tab.includes(value),value);
assert(!tab.includes("provisional")&&!tab.includes("1Z-ooQHZBwQ4dyA23OGcxV6l0LJY22LuR"));
const [header,line]=publicThesisCsv([{issuer:r}],map,new Map());
for(const [field,key] of Object.entries({
 precio_referencia_estudio:"referencePrice",bear_2031_cagr:"bearCagr",central_2031_cagr:"baseCagr",
 bull_2031_cagr:"bullCagr",cagr_exito_extraordinario:"extraordinaryCagr",precio_15pct:"priceFor15",
 objetivo_central_2031:"baseTarget",objetivo_exito_extraordinario:"extraordinaryTarget"
}))assert.equal(line[header.indexOf(field)],r[key],field);
assert(line[header.indexOf("motivo_exito_extraordinario")].includes("prueba de estrés"));
const [mixed,aep,other]=publicThesisCsv([{issuer:r},{issuer:map.get("NVDA")}],map,new Map());
assert.equal(aep[mixed.indexOf("fecha_objetivo")],"2031-12-31");
assert.equal(other[mixed.indexOf("fecha_objetivo")],map.get("NVDA").targetDate);
assert.equal(aep[mixed.indexOf("central_cagr")],r.baseCagr);
assert.equal(other[mixed.indexOf("objetivo_central")],map.get("NVDA").baseTarget);
"""], cwd=dist, check=True)
    print("AEP · 9.4.7 · cuatro trayectorias, ficha, CSV, lector, archivo y descargas privadas verificados.")


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve())
