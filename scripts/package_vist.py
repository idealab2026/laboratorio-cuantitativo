"""Install only the reviewed Vista Energy edition and reconcile the public price table."""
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
import thesis_method
import thesis_continuation as tc

EDITION = ROOT / "research/vist/2026-12-30"
VERSION = "VIST · 2026-12-30 · 9.4.7"


def verify_model(motor, row):
    """Rebuild the four economic exits and the unfunded stress in USD per ADS."""
    def check(a, b, label):
        require(isinstance(a, (int, float)) and math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-7),
                "VIST · " + label)

    def verify(actual, **expected):
        for k, v in expected.items():
            check(actual[k], v, k)

    require(row["ticker"] == "VIST" and row["currency"] == row["currentCloseCurrency"] == "USD"
            and row["currentClose"] == row["referencePrice"] == row["recordedPrice"] == 52.54
            and row["studyDate"] == row["referenceDate"] == row["currentCloseDate"] == "2026-12-29"
            and row["targetDate"] == "2031-12-31", "VIST · referencia")
    horizon = (date.fromisoformat(row["targetDate"]) - date.fromisoformat(row["referenceDate"])).days / 365.25
    extra = motor["supplement"]
    require(len(motor["sources"]) == len(set(x["url"] for x in motor["sources"].values())) == 117
            and len(motor["cases"]) == 4 and len(motor["rolling"]) == 16
            and len(extra["alpha"]["serie"]) == 90 and len(extra["alpha"]["ventanas"]) == 54
            and set(extra["peerCash"]) == {"EOG", "FANG", "MTDR"}, "VIST · documentos y series")
    verify(extra, tax=.35, interest=.07, workingCapital=.06, farm=77.702)
    verify(extra["equity"], basic=109.577404, dilution=116.641605-110.931263, reserve=350, otherClaims=83.097)
    sector = motor["sector"]
    plan = sector["plan"]
    thesis_method.validate_results(sector, row)
    require(motor["planCase"]["name"] == "Plan comercial" and motor["crisis"]["name"] == "Crisis sin financiación"
            and all(plan["sources"][k] == motor["sources"][k] for k in ("ADC", "C", "CY")),
            "VIST · fuentes y contrastes diferenciados")
    methods = sector["methodResult"]["methods"]
    verify(methods["dcf"], price=motor["cases"][1]["dcf"])
    verify(methods["market"], price=row["baseTarget"], entry15=row["priceFor15"])
    timing = extra["timing"]
    verify(timing, days=91, run=36, delay=7)
    before, during = motor["cases"][0]["quarters"][8:10]
    require(len(timing["balance"]) == 2 and timing["balance"][1] < 350 < timing["balance"][0],
            "VIST · riesgo de liquidez dentro del trimestre")
    for d, actual in zip((36,29), timing["balance"]):
        check(actual, before[2]+during[4]*d/91-during[6], "cobro de mayo de 2029")
    group = plan["valuation"]["groups"]["EP"]
    start_debt = 3642.255 + 400 - 219
    out = sum(a[2] for a in motor["repurchases"]) / 20e6
    barrels = 175 * .092
    q_sales = barrels * (.87 * (97 - 3.4) + .13 * 5.8 * 2.8)
    q_ebit = q_sales * .845 - barrels * (11.6 + 18.5)
    flow = (q_ebit - 69) * .65 + barrels * 18.5 - (1800 - 1317.7) - .06*(q_sales - 1234.1) - out - 77.702/9
    start_cash = 785.044 + 400*.99473 - 219 + flow
    verify(motor["closing"], cash=start_cash, debt=start_debt, sales=q_sales, flow=flow, ebit=q_ebit)
    shares = 109.577404 + 116.641605 - 110.931263
    keys = ("bear", "base", "bull", "extraordinary", "crisis")
    for ix, (case, key) in enumerate(zip(motor["cases"] + [motor["crisis"]], keys)):
        # The first raw input vector is the severe funding stress. Bear preserves the base volumes.
        volume, brent, budget, spread, costs, gas, mix, dep, levy, _ = motor["ops"][(1,1,2,3,0)[ix]]
        if ix == 0:
            brent = [price - 5 for price in brent]
        rate = (.15,.13,.11,.11,.15)[ix]
        require(len(case["rows"]) == len(volume) == len(brent) == len(budget) == 5
                and len(case["quarters"]) == 20, "VIST · horizonte y pagos")
        cash, debt, floor, prior = start_cash, start_debt, start_cash, 3082.8 + q_sales
        for j, r in enumerate(case["rows"]):
            units = volume[j] * .365
            oil = units * mix * (brent[j] - spread)
            sales = oil + units * (1-mix) * 5.8 * gas
            ebitda = sales * (1-levy) - units * costs
            da = units * dep
            ebit = ebitda - da
            wc = (sales - prior) * .06
            fcff = ebit * .65 + da - budget[j] - wc
            interest = debt * .07
            transfer = 77.702*4/9 if j < 2 else 0
            earn = 99.849 if not j else .365 * 25.987 * max(0, min(15, brent[j-1]-65))
            lach = (0,0,150,150,0)[j]
            due = (328,431,285,262,368)[j]
            q_flow = (fcff - interest * .65 - transfer) / 4
            for q in range(4):
                principal, contingent = (due if not q else 0), (earn+lach if q==1 else 0)
                cash += q_flow - principal - contingent
                debt -= principal
                floor = min(floor, cash)
                quarter = case["quarters"][4*j+q]
                require(len(quarter) == 7, "VIST · calendario")
                for a,b in zip(quarter, (2027+j,q+1,cash,debt,q_flow,principal,contingent)):
                    check(a,b,"tesorería trimestral")
            verify(r, year=2027+j, q=volume[j], brent=brent[j], cap=budget[j], oil=oil, sales=sales,
                   ebitda=ebitda, da=da, ebit=ebit, w=wc, fcff=fcff, interest=interest, earn=earn,
                   lach=lach, due=due, cash=cash, debt=debt, eps=(ebit-interest)*.65/shares)
            growth, prior = sales/prior-1, sales
        bridge = cash - 350 - debt - 83.097
        verify(case, mincash=floor, short=max(0,350-floor), bridge=bridge, final=shares, cost=rate)
        if key == "crisis":
            require(floor < 350 and all(case[k] is None for k in ("px","entry","dcf","cagr","mu")),
                    "VIST · suspender ante la falta de financiación")
            continue
        require(floor >= 350 and ebit > 0, "VIST · solvencia de la trayectoria")
        g = group["cases"][("low","central","high","high")[ix]]
        capital = dict(plan["maturity"]["capital"], netFixed=(budget[-1]-da)/ebit,
                       working=.06*sales/ebit, afterTax=.65)
        paired = tc.paired(plan, group, g["growth"], growth, g["years"], rate, -.02, "rate", 4,
                           group["historyMedian"], capital)
        ref = tc.normalized_cash(tc.curve([.01]*3, -.02, 4), .09, -.02, capital)
        multiple = paired["multiple"] * paired["reference"] / ref
        ev = multiple * ebit
        px = (ev + bridge) / shares
        annual = (px / row["referencePrice"])**(1/horizon)-1
        entry = px / 1.15**horizon
        # The DCF uses the post-2031 flows, including the first steady-state year exactly once.
        path = paired["issuerPath"] + [-.02]
        require(len(path) == len(case["tail"]), "VIST · duración de la continuidad")
        level, explicit = sales, 0
        for t, (item, change) in enumerate(zip(case["tail"], path), 1):
            old, level = level, level * (1+change)
            invest = level * (budget[-1]-da)/sales + .06 * (level-old)
            f = level * ebit/sales * .65 - invest
            verify(item, year=2031+t, sales=level, growth=change, inv=invest, flow=f)
            if t < len(path):
                explicit += f / (1+rate)**t
        firm = explicit + f / (rate+.02) / (1+rate)**(len(path)-1)
        verify(case, ev=ev, mu=multiple, px=px, cagr=annual, entry=entry, firm=firm,
               explicit=(explicit+bridge)/shares, dcf=(firm+bridge)/shares)
        verify(row, **{key+"Target":px, key+"Cagr":annual*100})
        if key == "base":
            verify(row, priceFor15=entry)
    require(motor["planCase"]["px"] != row["baseTarget"], "VIST · el plan comercial es un contraste")



def install(dist):
    require(dist.is_dir() and dist != ROOT and (dist/"data").is_dir(), "VIST · destino")
    doc = read(EDITION/"entrega.json")
    receipt = EDITION/"validacion.json"
    seal = read(receipt)
    report = dict(doc["report"], publication_gate="approved")
    row, links = doc["record"], doc["downloads"]
    require(report["ticker"] == row["ticker"] == "VIST" and report["version"] == seal["version"] == VERSION
            and report["html_sha256"] == seal["web"]
            and sha(receipt) == read(ROOT/"docs/G05_EDITIONS.json")["VIST"]["sha256"], "VIST · edición")
    require(seal["files"] == {f:sha(EDITION/f) for f in ("index.html","calculos.json","entrega.json")},
            "VIST · expediente modificado")
    require(links["sheets"]["mime"] == "application/vnd.google-apps.spreadsheet"
            and links["sheets"]["gid"] == 226671723 and links["pdf"]["bytes"] == 7199918, "VIST · destinos")
    web = (EDITION/"index.html").read_text()
    check_evidence("VIST", web, seal, row, links["pdf"], dist)
    thesis_archive.verify("VIST", web, seal)
    motor = read(EDITION/"calculos.json")
    require(fingerprint(motor["growth"]) == seal["growth_sha256"], "VIST · registro de crecimiento")
    verify_model(motor, row)
    folder = dist / "reports/VIST"
    folder.mkdir(parents=True, exist_ok=False)
    # V233 is the issuer's public operating history, independent of the private valuation sheet.
    source = ("https://vista-energy.cdn.prismic.io/vista-energy/"
              "DKZ4qcwc_QBKduWn_20261028Vista-Historicalfinancialandoperationaldata.xlsx")
    require(motor["sources"]["V233"]["url"] == source, "VIST · hoja histórica del emisor")
    for name in (*seal["files"], "validacion.json"):
        content = (EDITION/name).read_text().replace(source, "")
        content = content.replace("https://docs.google.com/spreadsheets/d/"+links["sheets"]["id"]+"/edit","")
        content = content.replace("https://drive.google.com/file/d/"+links["pdf"]["id"]+"/view","")
        require(not re.search(r"(?:drive|docs)\.google\.com|file:/{2}|/Users/|/private/tmp/|\.xlsx|"
                              r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|access_token|data:application/", content, re.I),
                "VIST · referencia privada en " + name)
        if name in ("index.html", "calculos.json", "validacion.json"):
            shutil.copyfile(EDITION/name, folder/name)
            require(sha(folder/name) == sha(EDITION/name), "VIST · copia " + name)
    thesis_growth.check_growth(receipt, "VIST", dist, seal, row)
    thesis_sector.edition(ROOT, "VIST", receipt, folder, web, row)
    require(not any(r["ticker"] == "VIST" for r in read(dist/"data/provisional-thesis-reports.json")["reports"]),
            "VIST · edición provisional duplicada")
    for name, key in (("public-theses","records"), ("thesis-reports","reports")):
        path = dist/"data"/(name+".json")
        payload = read(path)
        matches = [r for r in payload[key] if r["ticker"] == "VIST"]
        others = [r for r in payload[key] if r["ticker"] != "VIST"]
        if key == "records":
            require(len(matches) == 1 and fingerprint(matches[0]) == seal["previous_record"]
                    == "c7b4299ec2ecbbb259b0077b60e1e7bfca61f75e1895c76bdbe5c7fe501beaf2",
                    "VIST · se ha modificado la ficha histórica del 23 de septiembre")
            payload[key] = [row if r["ticker"] == "VIST" else r for r in payload[key]]
        else:
            require(not matches, "VIST · informe duplicado")
            payload[key].append(report)
        payload["published_as_of"] = max(payload["published_as_of"], report["document_date"])
        path.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",",":"))+"\n")
        require(others == [r for r in read(path)[key] if r["ticker"] != "VIST"], "VIST · otros emisores")
    module = dist/"src/thesis-report.mjs"
    src = module.read_text()
    legacy = [line for line in src.splitlines() if line.startswith(' "VIST":')]
    require(len(legacy) == 1 and '1l_ChPiSdsBbbicgpqU9Jeyz92VcdpE4O' in legacy[0]
            and '"bytes":10597' in legacy[0], "VIST · destino histórico ambiguo")
    module.write_text(src.replace(legacy[0], ' "VIST":'+json.dumps(links,separators=(",",":"))+','))
    for parent, dependency in (("src/site.mjs",module), ("index.html",dist/"src/site.mjs")):
        path = dist/parent
        text, count = re.subn(re.escape(dependency.name)+r"\?v=[0-9a-f]{12}",
                              dependency.name+"?v="+sha(dependency)[:12], path.read_text())
        require(count == 1, "VIST · versiones del lector")
        path.write_text(text)
    subprocess.run(["node","--input-type=module","-e", r"""
import assert from "node:assert/strict";
import fs from "node:fs";
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv,publicThesisDetail} from "./src/public-theses.mjs";
import {verifyFullReports,verifyProvisionalReports,renderThesisDownloads,THESIS_DOWNLOADS,partitionThesisResearch} from "./src/thesis-report.mjs";
const read=name=>JSON.parse(fs.readFileSync("data/"+name+".json","utf8"));
const cat=read("public-theses");
verifyPublicTheses(cat);
const map=new Map(cat.records.map(r=>[r.ticker,r])), r=map.get("VIST");
const full=verifyFullReports(read("thesis-reports"),new Set(map.keys()),map.get("HIMS")?.reviewedHimsEdition);
assert.equal(full.get("VIST").version,"VIST · 2026-12-30 · 9.4.7");
assert.equal(partitionThesisResearch(full.get("VIST")).length,13);
assert(!verifyProvisionalReports(read("provisional-thesis-reports"),cat.records,full).has("VIST"));
const tab=publicThesisTableRows([{issuer:r}],map,new Map(),null,new Map(),new Map(),{standaloneArchives:true});
const links=renderThesisDownloads("VIST");
for(const ref of Object.values(THESIS_DOWNLOADS["VIST"])) assert(tab.includes(ref.id)&&links.includes(ref.id));
for(const value of ["./reports/VIST/index.html", "#sub-9-10-1","#sub-10-4","#report-documents",
                    "52,54 USD","98,91 USD","49,14 USD","340,98 USD","+3,80","+13,47","+32,17","+45,31","Solo estrés","29/12/2026"])
 assert(tab.includes(value),value);
assert(!tab.includes("provisional")&&!tab.includes("1l_ChPiSdsBbbicgpqU9Jeyz92VcdpE4O"));
const [header,line]=publicThesisCsv([{issuer:r}],map,new Map());
for(const [field,key] of Object.entries({
 precio_referencia_estudio:"referencePrice",bear_2031_cagr:"bearCagr",central_2031_cagr:"baseCagr",
 bull_2031_cagr:"bullCagr",cagr_exito_extraordinario:"extraordinaryCagr",precio_15pct:"priceFor15",
 objetivo_central_2031:"baseTarget",objetivo_exito_extraordinario:"extraordinaryTarget"
}))assert.equal(line[header.indexOf(field)],r[key],field);
assert(line[header.indexOf("motivo_exito_extraordinario")].includes("prueba de estrés"));
const detail=publicThesisDetail(r,null);
assert(detail.includes("CAGR central 2031") && detail.includes("./reports/VIST/index.html#report-documents"));
assert(!detail.includes("todavía no está incorporado") && !tab.includes("Sin enlaces"));
assert(tab.includes("5 años exactos") && tab.includes("+13,49 %") && tab.includes("range=A4:M8"));
const [mixed,vista,other]=publicThesisCsv([{issuer:r},{issuer:map.get("NVDA")}],map,new Map());
assert.equal(vista[mixed.indexOf("fecha_objetivo")],"2031-12-31");
assert.equal(other[mixed.indexOf("fecha_objetivo")],map.get("NVDA").targetDate);
assert.equal(vista[mixed.indexOf("central_cagr")],r.baseCagr);
assert.equal(other[mixed.indexOf("objetivo_central")],map.get("NVDA").baseTarget);
"""], cwd=dist, check=True)
    print("VIST · 9.4.7 · cuatro trayectorias, ficha, CSV, lector, archivo y descargas privadas verificados.")


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve())
