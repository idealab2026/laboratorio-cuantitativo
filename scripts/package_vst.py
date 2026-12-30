"""Install only the reviewed Vistra edition and reconcile the public price table."""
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

EDITION = ROOT / "research/vst/2026-12-29"
VERSION = "VST · 2026-12-29 · 9.4.7"


def verify_model(motor, row):
    """Rebuild the four published paths before exposing a valuation or a download."""
    price = row["referencePrice"]
    close, target = row["referenceDate"], row["targetDate"]
    require(close == "2026-12-29" and price == 146.81 and target == "2031-12-31"
            and row["studyDate"] == close and row["currency"] == "USD", "VST · fechas y referencia")
    years = (date.fromisoformat(target) - date.fromisoformat(close)).days / 365.25

    def verify(data, expected, label):
        for name, value in expected.items():
            require(math.isclose(data[name], value, rel_tol=1e-10, abs_tol=1e-8), f"VST · {label} · {name}")

    plan = motor["sector"]["plan"]
    group = plan["valuation"]["groups"]["IPP"]
    names = ["Bajista", "Central", "Alcista", "Extraordinario"]
    require([m["case"] for m in motor["models"]] == names, "VST · escenarios")
    for i, m in enumerate(motor["models"]):
        name = names[i]
        key = ("bear", "base", "bull", "extraordinary")[i]
        shares, debt, sales = 339.394683 + 2.439243, 22415 + 1693 + 1000 + 9, 133 * 107 + 7600
        pref = 476.066 * .08875
        initial = [7700, 8100, 8500, 8500][i]
        end_margin = [.17, .25, .29, .32][i]
        wholesale = ([8600, 8200, 7750, 7350, 7200], [9000, 9550, 10050, 10500, 10900],
                     [9400, 10300, 11250, 12200, 13100], [9400, 11000, 12750, 14600, 16500])[i]
        require(len(m["rows"]) == len(m["dividends"]) == 5, "VST · años de proyección")
        for j, r in enumerate(m["rows"]):
            volume = [131, 134, 136, 136][i] + [-2, 1, 2, 3][i] * j
            tariff = [106, 109, 111, 111][i] * (1 + [0, .015, .025, .035][i])**j
            previous, sales = sales, volume * tariff + wholesale[j]
            if j == 0:
                start_margin = (initial - 2130 - 155 - 75) / sales
            lag = [0, .18, .44, .74, 1][j]
            margin = start_margin * (1 - lag) + end_margin * lag
            ebit = sales * margin
            da = .09 * sales if j else 2130
            sbc = .0065 * sales if j else 155
            interest = debt * .057 if j else 1353
            net = (ebit - interest) * .76 - pref
            wc = (sales - previous) * .04
            expansion = [1500, 1200, 1200, 1200, .03 * sales][j]
            maintenance = da if j else 1750
            gross = maintenance + expansion
            invest = gross - da + wc
            tax = [117, 350, 630, 900, max(0, ebit - interest) * .24][j]
            if j == 0:
                before = [4300, 4700, 5100, 5100][i]
                common = before - 225 - expansion - 87 - sbc - pref - 300 - (wc - (23606 - previous) * .04)
            else:
                common = ebit + da - interest - tax - gross - wc - pref - 300
                before = common + expansion + pref + 300 + sbc + 75 + wc
            buy = max(0, min([1200, 1200, 1000, 1000, 1000][j], common))
            dividend, opening = 300 / shares, shares
            shares -= buy / price
            debt += buy - common
            require(shares > 0 and math.isclose(dividend, m["dividends"][j]), "VST · derechos ordinarios")
            verify(r, dict(year=2027+j, v=volume, u=tariff, retail=volume*tariff, wh=wholesale[j],
                           sales=sales, growth=sales/previous-1, mar=margin, da=da, sbc=sbc, ebit=ebit,
                           ebitda=ebit+da+75+sbc, nopat=ebit*.76, net=net, int=interest, tax=tax,
                           eps=net/((opening+shares)/2), dep=maintenance, expansion=expansion, gross=gross,
                           wc=wc, invest=invest, fcff=ebit*.76-invest, fcfbg=before, fcfbps=before/shares,
                           fcfe=common+300, common=common, buy=buy, shares=shares, debt=debt, div=dividend,
                           refi=[2100, 1250, 2150, 500, 4147][j], room=5400-2131-500), name)
        a, b = m["rows"][-2:]
        bench = group["cases"][["low", "central", "high", "high"][i]]
        cost, terminal = bench["cost"], .02
        paths = {col: paired(plan, group, bench["growth"], b[col]/a[col]-1, bench["years"], cost,
                            terminal, anchor=group["historyMedian"]) for col in ("retail", "wh")}
        multiple = sum(b[k] / sales * path["multiple"] for k, path in paths.items())
        bridge = -debt - (476.066 + 157)
        ev = multiple * ebit
        px = (ev + bridge) / shares
        cagr = (px / price)**(1 / years) - 1
        entry = px / 1.15**years
        verify(m, dict(i=i, multiple=multiple, bridge=bridge, ev=ev, eq=ev+bridge, shares=shares,
                       px=px, cagr=cagr, debt=debt, entry=entry, five=(px/price)**.2-1, cost=cost,
                       terminal=terminal, priceBuy=price), name)
        current = sum(d / (1 + m["irr"])**(years-4+j) for j, d in enumerate(m["dividends"]))
        require(math.isclose(current + px / (1 + m["irr"])**years, price), "VST · TIR con dividendos")
        summary = {key+"Cagr": 100*cagr, key+"Target": px}
        if i == 1:
            summary["priceFor15"] = entry
        for data in (row, motor["record"]):
            verify(data, summary, name)
        levels = {k: b[k] for k in paths}
        n = bench["years"] + plan["maturity"]["transition"]
        require(cost > terminal and len(m["dcfpath"]) == n+1, "VST · vencimiento")
        pv = 0
        for j, r in enumerate(m["dcfpath"], 1):
            last = sum(levels.values())
            for k, path in paths.items():
                levels[k] *= 1 + (path["issuerPath"] + [terminal])[j-1]
            total = sum(levels.values())
            nopat = total * end_margin * .76
            invest = .03 * total + .04 * (total - last)
            flow = nopat - invest
            value = flow/(1+cost)**j if j <= n else flow/(cost-terminal)/(1+cost)**n
            pv += value
            verify(r, dict(year=2031+j, sales=total, rate=total/last-1, nopat=nopat,
                           investment=invest, flow=flow, pv=value), name)
        verify(m, dict(dcfev=pv, weight=value/pv), name)
        if pv + bridge > 0:
            verify(m, dict(dcf=(pv+bridge)/shares), name)
        else:
            require(i == 0 and m["dcf"] is None and m["dcfWarning"], "VST · residual no positivo")



    # Rebuild the external assumptions and the maturity and discount controls.
    base = motor["models"][1]
    result = motor["sector"]["methodResult"]
    rule = plan["methodReview"]
    require(rule["selected"] == result["selected"] == "market" and
            "suspendida" in row["valuationStatus"].lower(), "VST · objeto de la valoración")
    observed = {x["metric"]: x["value"] for x in rule["observations"] if x["action"] == "test"}
    require(observed == {"ebitda":8241,"fcfbg":4782}, "VST · contraste independiente")
    central = group["cases"]["central"]
    end = base["rows"][-1]
    last = base["rows"][-2]
    for label, span, delta in (("ref",5,0), ("external",5,0), ("short",2,0), ("long",8,0),
                               ("discountDown",5,-.01), ("discountUp",5,.01)):
        sample = result["scenarios"][label]
        before = observed["fcfbg"] if label == "external" else 4700
        e0 = observed["ebitda"] if label == "external" else 8100
        debt, shares = 25117, 341.833926
        for j, r in enumerate(base["rows"]):
            extra = (e0-8100) / 23606 * r["sales"] * (1-[0,.18,.44,.74,1][j])
            ebit = r["ebit"] + extra
            interest = 1353 if not j else debt*.057
            tax = r["tax"] if j<4 else max(0, ebit-interest)*.24
            common = (r["common"]+before-4700 if not j else
                      ebit+r["da"]-interest-tax-r["gross"]-r["wc"]-pref-300)
            buy = min(max(0, common), 1200 if j<2 else 1000)
            debt += buy-common
            shares -= buy/price
            verify(sample["rows"][j], dict(year=2027+j, sales=r["sales"], ebit=ebit, ebitda=r["ebitda"]+extra,
                   tax=tax, int=interest, common=common, buy=buy, debt=debt, shares=shares,
                   funds=ebit*.76-r["invest"]), label)
        bridge = -debt-633.066
        rate = central["cost"]+delta
        verify(sample,dict(transition=span, r=rate, bridge=bridge, shares=shares),label)
        curves = {k:paired(plan,group,central["growth"],end[k]/last[k]-1,central["years"],
                           central["cost"],.02,extra=span,anchor=group["historyMedian"]) for k in ("retail","wh")}
        levels = {k:end[k] for k in curves}
        relative = sum(end[k]/end["sales"]*curve["multiple"] for k,curve in curves.items())
        n = central["years"]+span
        pv = 0
        require(len(sample["rows"])==6+n, "VST · periodo del control")
        for j in range(1,n+2):
            prior = sum(levels.values())
            for k,curve in curves.items():
                levels[k] *= 1+(curve["issuerPath"]+[.02])[j-1]
            sales = sum(levels.values())
            flow = sales*(.25*.76-.03) - .04*(sales-prior)
            verify(sample["rows"][4+j], dict(year=2031+j, sales=sales, ebit=.25*sales, funds=flow,
                                             growth=sales/prior-1, **levels), label)
            pv += flow/(1+rate)**j if j<=n else flow/(rate-.02)/(1+rate)**n
        for key, value in [("flujos",pv),("mercado",relative*end["ebit"])]:
            px = (value+bridge)/shares
            verify(sample["methods"][key], dict(price=px,ev=value,mult=value/end["ebit"],
                                                cagr=(px/price)**(1/years)-1),label)



def install(dist):
    require(dist.is_dir() and dist != ROOT and (dist/"data").is_dir(), "VST · destino")
    doc = read(EDITION/"entrega.json")
    receipt = EDITION/"validacion.json"
    seal = read(receipt)
    report = dict(doc["report"], publication_gate="approved")
    row, links = doc["record"], doc["downloads"]
    require(report["ticker"] == row["ticker"] == "VST" and report["version"] == seal["version"] == VERSION
            and report["html_sha256"] == seal["web"]
            and sha(receipt) == read(ROOT/"docs/G05_EDITIONS.json")["VST"]["sha256"], "VST · edición")
    require(seal["files"] == {f:sha(EDITION/f) for f in ("index.html","calculos.json","entrega.json")},
            "VST · expediente modificado")
    require(links["sheets"]["mime"] == "application/vnd.google-apps.spreadsheet"
            and links["sheets"]["gid"] == 226671723 and links["pdf"]["bytes"] == 6768168, "VST · destinos")
    web = (EDITION/"index.html").read_text()
    check_evidence("VST", web, seal, row, links["pdf"], dist)
    thesis_archive.verify("VST", web, seal)
    motor = read(EDITION/"calculos.json")
    require(fingerprint(motor["growth"]) == seal["growth_sha256"], "VST · registro de crecimiento")
    verify_model(motor, row)
    folder = dist / "reports/VST"
    folder.mkdir(parents=True, exist_ok=False)
    for name in (*seal["files"], "validacion.json"):
        content = (EDITION/name).read_text()
        content = content.replace("https://docs.google.com/spreadsheets/d/"+links["sheets"]["id"]+"/edit","")
        content = content.replace("https://drive.google.com/file/d/"+links["pdf"]["id"]+"/view","")
        require(not re.search(r"(?:drive|docs)\.google\.com|file:/{2}|/Users/|/private/tmp/|\.xlsx|"
                              r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|access_token|data:application/", content, re.I),
                "VST · referencia privada en " + name)
        if name in ("index.html", "calculos.json", "validacion.json"):
            shutil.copyfile(EDITION/name, folder/name)
            require(sha(folder/name) == sha(EDITION/name), "VST · copia " + name)
    thesis_growth.check_growth(receipt, "VST", dist, seal, row)
    thesis_sector.edition(ROOT, "VST", receipt, folder, web, row)
    require(not any(r["ticker"] == "VST" for r in read(dist/"data/provisional-thesis-reports.json")["reports"]),
            "VST · edición provisional duplicada")
    for name, key in (("public-theses","records"), ("thesis-reports","reports")):
        path = dist/"data"/(name+".json")
        payload = read(path)
        matches = [r for r in payload[key] if r["ticker"] == "VST"]
        others = [r for r in payload[key] if r["ticker"] != "VST"]
        if key == "records":
            require(len(matches) == 1 and fingerprint(matches[0]) == seal["previous_record"]
                    == "9bf7a0cf3616f1fc80d2de6a5e898d477b2c84fe293e9d6ad24b5129b7751221",
                    "VST · se ha modificado la ficha histórica del 23 de septiembre")
            payload[key] = [row if r["ticker"] == "VST" else r for r in payload[key]]
        else:
            require(not matches, "VST · informe duplicado")
            payload[key].append(report)
        payload["published_as_of"] = max(payload["published_as_of"], report["document_date"])
        path.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",",":"))+"\n")
        require(others == [r for r in read(path)[key] if r["ticker"] != "VST"], "VST · otros emisores")
    module = dist/"src/thesis-report.mjs"
    src = module.read_text()
    legacy = [line for line in src.splitlines() if line.startswith(' "VST":')]
    require(len(legacy) == 1 and '1eeDceRIc4embL44pqQ0x2vwe7kOALEoD' in legacy[0]
            and '"bytes":8631' in legacy[0], "VST · destino histórico ambiguo")
    module.write_text(src.replace(legacy[0], ' "VST":'+json.dumps(links,separators=(",",":"))+','))
    for parent, dependency in (("src/site.mjs",module), ("index.html",dist/"src/site.mjs")):
        path = dist/parent
        text, count = re.subn(re.escape(dependency.name)+r"\?v=[0-9a-f]{12}",
                              dependency.name+"?v="+sha(dependency)[:12], path.read_text())
        require(count == 1, "VST · versiones del lector")
        path.write_text(text)
    subprocess.run(["node","--input-type=module","-e", r"""
import assert from "node:assert/strict";
import fs from "node:fs";
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv} from "./src/public-theses.mjs";
import {verifyFullReports,verifyProvisionalReports,renderThesisDownloads,THESIS_DOWNLOADS,partitionThesisResearch} from "./src/thesis-report.mjs";
const read=name=>JSON.parse(fs.readFileSync("data/"+name+".json","utf8"));
const cat=read("public-theses");
verifyPublicTheses(cat);
const map=new Map(cat.records.map(r=>[r.ticker,r])), r=map.get("VST");
const full=verifyFullReports(read("thesis-reports"),new Set(map.keys()),map.get("HIMS")?.reviewedHimsEdition);
assert.equal(full.get("VST").version,"VST · 2026-12-29 · 9.4.7");
assert.equal(partitionThesisResearch(full.get("VST")).length,13);
assert(!verifyProvisionalReports(read("provisional-thesis-reports"),cat.records,full).has("VST"));
const tab=publicThesisTableRows([{issuer:r}],map,new Map(),null,new Map(),new Map(),{standaloneArchives:true});
const links=renderThesisDownloads("VST");
for(const ref of Object.values(THESIS_DOWNLOADS.VST)) assert(tab.includes(ref.id)&&links.includes(ref.id));
for(const value of ["./reports/VST/index.html", "#sub-9-10-1","#sub-10-4","#report-documents",
                    "146,81","278,55","138,39","883,93","-19,00","13,65","30,94","43,15","Solo estrés","29/12/2026"])
 assert(tab.includes(value),value);
assert(!tab.includes("provisional")&&!tab.includes("1eeDceRIc4embL44pqQ0x2vwe7kOALEoD"));
const [header,line]=publicThesisCsv([{issuer:r}],map,new Map());
for(const [field,key] of Object.entries({
 precio_referencia_estudio:"referencePrice",bear_2031_cagr:"bearCagr",central_2031_cagr:"baseCagr",
 bull_2031_cagr:"bullCagr",cagr_exito_extraordinario:"extraordinaryCagr",precio_15pct:"priceFor15",
 objetivo_central_2031:"baseTarget",objetivo_exito_extraordinario:"extraordinaryTarget"
}))assert.equal(line[header.indexOf(field)],r[key],field);
assert(line[header.indexOf("motivo_exito_extraordinario")].includes("prueba de estrés"));
const [mixed,vst,other]=publicThesisCsv([{issuer:r},{issuer:map.get("NVDA")}],map,new Map());
assert.equal(vst[mixed.indexOf("fecha_objetivo")],"2031-12-31");
assert.equal(other[mixed.indexOf("fecha_objetivo")],map.get("NVDA").targetDate);
assert.equal(vst[mixed.indexOf("central_cagr")],r.baseCagr);
assert.equal(other[mixed.indexOf("objetivo_central")],map.get("NVDA").baseTarget);
"""], cwd=dist, check=True)
    print("VST · 9.4.7 · cuatro trayectorias, ficha, CSV, lector, archivo y descargas privadas verificados.")


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve())
