"""Install only the reviewed MP Materials edition and reconcile the public price table."""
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
from thesis_continuation import paired

EDITION = ROOT / "research/mp/2026-12-30"
VERSION = "MP · 2026-12-30 · 9.4.7"


def verify_model(motor, row):
    """Reconstruct operation, financing, claim priority and valuation from the MP register."""
    def check(a, b, label):
        require(isinstance(a, (int, float)) and math.isclose(a, b, rel_tol=1e-10, abs_tol=1e-8),
                "MP · diferencia en " + label)

    def verify(actual, **expected):
        for k, v in expected.items():
            check(actual[k], v, k)

    require(row["ticker"] == "MP" and row["currency"] == "USD"
            and row["studyDate"] == row["currentCloseDate"] == row["referenceDate"] == "2026-12-29"
            and row["targetDate"] == "2031-12-31" and row["referencePrice"] == row["currentClose"] == 42.77
            and motor["forecast"] is None and len(motor["tests"]) == 62
            and motor["tests"]["Sin capital externo"]["px"] is None, "MP · estudio condicionado")
    years = (date.fromisoformat(row["targetDate"]) - date.fromisoformat(row["referenceDate"])).days / 365.25
    sector = motor["sector"]
    thesis_method.validate_results(sector, row)
    plan = sector["plan"]
    contrast = sector["methodResult"]
    central = motor["scenarios"][1]
    ref = contrast["scenarios"]["ref"]
    external = contrast["scenarios"]["external"]
    first = central["rows"][0]
    panel = next(x for x in plan["methodReview"]["observations"]
                 if x["metric"] == "sales" and x["period"] == "2027" and x["action"] == "test")
    sales_gap = panel["value"] - first["sales"] - first["ppa"]
    net_per_kg = first["a"] - .35 * first["s"]
    tonnes = 1000 * sales_gap / net_per_kg
    added_profit = tonnes * (net_per_kg - 99) / 1000
    require(first["ebit"] + added_profit < 0 and 0 < first["d"] + tonnes < 1000, "MP · límites FY27")
    for j, year in enumerate(central["rows"]):
        impact = int(j == 0)
        wc = sales_gap * .14 * (1 if j == 0 else -1 if j == 1 else 0)
        verify(ref["rows"][j], year=year["y"], sales=year["sales"], ebit=year["ebit"],
               funds=year["fcff"], cash=year["cash"], shares=year["shares"])
        verify(external["rows"][j], year=year["y"], sales=year["sales"] + impact * sales_gap,
               ebit=year["ebit"] + impact * added_profit, funds=year["fcff"] + impact * added_profit - wc,
               cash=year["cash"] + added_profit - impact * sales_gap * .14, shares=year["shares"],
               independence=year["d"] + impact * tonnes, equity=year["equity"], ppa=year["ppa"])
    require(ref["rows"][5:] == external["rows"][5:], "MP · efecto temporal del panel")
    check(external["bridge"], ref["bridge"] + added_profit, "caja del panel")
    for key, term in (("lower", "short"), ("upper", "long")):
        check(contrast["stress"][key]["price"], sector["continuity"]["tests"][term]["settled"]["price"],
              "duración con liquidación de derechos")
    groups = plan["valuation"]["groups"]
    terminal = plan["maturity"]["steady"]
    preference = 435.58 * 1.0175 ** 21
    strike, warrants, preferred_shares = 30.03, 11.201659, 13.320013

    def settle(enterprise, cash, debt, units):
        # Solve the claim waterfall at its two breakpoints before applying dilution.
        total = enterprise + cash - debt
        price = (total - preference) / units
        if price > strike:
            price = (total - preference + strike * warrants) / (units + warrants)
        if price * preferred_shares > preference:
            price = (total + strike * warrants) / (units + warrants + preferred_shares)
        require(price > 0, "MP · sin remanente para la acción ordinaria")
        return price, (total - preference) / price

    q4 = motor["cash_start"]
    verify(q4, ocf=10, capex=136.25, equipment=1.5)
    keys = ("bear", "base", "bull", "extraordinary")
    for key, regime, inputs, case in zip(keys, ("low", "central", "high", "high"),
                                         motor["assumptions"], motor["scenarios"], strict=True):
        require(case["mult"] == regime and len(case["rows"]) == 5 and case["rows"][-1] == case["z"],
                "MP · trayectoria " + key)
        cash = 1337.911 + q4["ocf"] - q4["capex"] - q4["equipment"]
        units, equity, equipment = 178.267976 + 1.668607 + .484238 + .001497, 0, 28.84
        prior = 301.345 - 10.776 + 56.225 + 112
        for i, obs in enumerate(case["rows"]):
            year = 2027 + i
            nd, spot, ind, ten, cost, asp, other, capex, da, startup = (
                inputs[k][i] for k in ("nd", "spot", "ind", "ten", "cost", "asp", "other",
                                       "capex", "da", "startup"))
            internal = .35 * (ind + ten) + (70 if i == 0 else 0)
            require(nd > internal and 0 <= ind <= 3000 and 0 <= ten <= 7000 and inputs["issue"] > 0,
                    "MP · materia prima, capacidad o emisión")
            precursor = 15.6 if i == 0 else 0
            materials = (nd - internal) * spot / 1000 + other
            floor = 140 * 1.02 ** (year - 2025) * ten / 7000
            excess = max(0, inputs["synd"] - 30) / 2 if ten == 7000 else 0
            ppa = nd * (max(0, 110 - spot) - (.30 * max(0, spot - 110) if ten == 7000 else 0)) / 1000
            magnets = ind * asp / 1000 + ten * (.35 * spot + 48) / 1000 + floor + excess + precursor
            sales = materials + magnets
            ebitda = (nd * (spot - cost) / 1000 + ppa + .45 * other + .20 * precursor
                      + ind * (asp - .35 * spot - (99, 85, 73, 68, 65)[i]) / 1000
                      + floor + excess - (51 + 3*i) - (46 + i) - startup)
            ebit = ebitda - da
            wc, prior = .14 * (sales - prior), sales
            advances = (40.2, 44.2, -45, -55, -60)[i]
            nopat = ebit - .24 * max(0, ebit)
            fcff = nopat + da - capex - wc + advances
            interest = 8.07 + equipment * .06 + 862.793 * .03 * (1 if year < 2030 else 1/6 if year == 2030 else 0)
            payment = min(5.8, equipment)
            equipment -= payment
            price = inputs["conversion"]
            converts = cover = paid = 0
            if year == 2030:
                if price > 21.74:
                    converts = 39.683215
                    cover = 34.4 * (min(price, 31.06) - 21.74) / price
                else:
                    paid = 862.793
            net = ebit - interest - .24 * max(0, ebit - interest)
            cfo = net + da - wc + advances
            before = cash + cfo - capex - payment - paid
            need = max(0, 500 - before)
            new = need / inputs["issue"]
            cash = before + need
            units += converts - cover + new
            equity += need
            debt = equipment + 150 + (862.793 if year < 2030 else 0)
            verify(obs, y=year, u=nd, s=spot, d=ind, x=ten, c=cost, a=asp, h=other, cap=capex, da=da,
                   start=startup, internal=internal, outside=nd-internal, mineral=materials, magnet=magnets,
                   floor=floor, excess=excess, ppa=ppa, sales=sales, ebitda=ebitda, ebit=ebit, wc=wc,
                   advances=advances, nopat=nopat, fcff=fcff, interest=interest, payment=payment,
                   converts=converts, cover=cover, paid=paid, net=net, cfo=cfo, fcf=cfo-capex, pre=before,
                   need=need, new=new, cash=cash, shares=units, debt=debt, equity=equity, eps=net/units)

        ev, paths = 0, []
        for seg, field, amount, part in zip(("min", "mag"), ("mineral", "magnet"), (materials, magnets),
                                            case["parts"], strict=True):
            group = groups[seg]
            params = group["cases"][regime]
            cost = params["cost"]
            growth = amount / case["rows"][-2][field] - 1
            computed = paired(plan, group, params["growth"], growth, params["years"], cost, terminal, "fade")
            basis = ebit * amount / sales
            verify(part, basis=basis, rate=growth, multiple=computed["multiple"], premium=computed["premium"])
            require(part["k"] == seg, "MP · segmento")
            for path in ("issuerPath", "sectorPath"):
                for got, expected in zip(part[path], computed[path], strict=True):
                    check(got, expected, path)
            paths.append(computed["issuerPath"] + [terminal])
            ev += basis * computed["multiple"]
        px, diluted = settle(ev, cash, debt, units)
        rate = (px / row["referencePrice"]) ** (1 / years) - 1
        entry = px / 1.15 ** years
        dc, prior = 0, sales
        for j, (g1, g2, flow) in enumerate(zip(*paths, case["flows"], strict=True), 1):
            materials *= 1 + g1
            magnets *= 1 + g2
            total = materials + magnets
            wc = (total - prior) * .14
            scale = total / sales
            free = (ebit * .76 + da - capex) * scale - wc - (20 if j == 1 else 0)
            pv = (free / (cost - terminal) / (1 + cost) ** (j-1) if j == len(paths[0])
                  else free / (1 + cost) ** j)
            verify(flow, year=2031+j, sales=total, net=ebit*.76*scale, gross=capex*scale,
                   dep=da*scale, wc=wc, flow=free, pv=pv)
            dc += pv
            prior = total
        verify(case, px=px, shares=diluted, bridge=cash-debt-preference, entry=entry, cagr=rate,
               ev=ev, mu=ev/ebit, dc=dc, dcf=settle(dc, cash, debt, units)[0])
        verify(row, **{key+"Target":px, key+"Cagr":100*rate})
        if key == "base":
            verify(row, priceFor15=entry)
            target = row["referencePrice"] * 1.15 ** years
            enterprise = (units * target + max(preference, preferred_shares * target)
                          + warrants * max(0, target-strike) + debt - cash)
            verify(motor["inverse"], target=target, enterprise=enterprise)



def install(dist):
    require(dist.is_dir() and dist != ROOT and (dist/"data").is_dir(), "MP · destino")
    doc = read(EDITION/"entrega.json")
    receipt = EDITION/"validacion.json"
    seal = read(receipt)
    report = dict(doc["report"], publication_gate="approved")
    row, links = doc["record"], doc["downloads"]
    require(report["ticker"] == row["ticker"] == "MP" and report["version"] == seal["version"] == VERSION
            and report["html_sha256"] == seal["web"]
            and sha(receipt) == read(ROOT/"docs/G05_EDITIONS.json")["MP"]["sha256"], "MP · edición")
    require(seal["files"] == {f:sha(EDITION/f) for f in ("index.html","calculos.json","entrega.json")},
            "MP · expediente modificado")
    require(links["sheets"]["mime"] == "application/vnd.google-apps.spreadsheet"
            and links["sheets"]["gid"] == 226671723 and links["pdf"]["bytes"] == 7331133, "MP · destinos")
    web = (EDITION/"index.html").read_text()
    check_evidence("MP", web, seal, row, links["pdf"], dist)
    thesis_archive.verify("MP", web, seal)
    motor = read(EDITION/"calculos.json")
    require(fingerprint(motor["growth"]) == seal["growth_sha256"], "MP · registro de crecimiento")
    verify_model(motor, row)
    folder = dist / "reports/MP"
    folder.mkdir(parents=True, exist_ok=False)
    for name in (*seal["files"], "validacion.json"):
        content = (EDITION/name).read_text()
        content = content.replace("https://docs.google.com/spreadsheets/d/"+links["sheets"]["id"]+"/edit","")
        content = content.replace("https://drive.google.com/file/d/"+links["pdf"]["id"]+"/view","")
        require(not re.search(r"(?:drive|docs)\.google\.com|file:/{2}|/Users/|/private/tmp/|\.xlsx|"
                              r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|access_token|data:application/", content, re.I),
                "MP · referencia privada en " + name)
        if name in ("index.html", "calculos.json", "validacion.json"):
            shutil.copyfile(EDITION/name, folder/name)
            require(sha(folder/name) == sha(EDITION/name), "MP · copia " + name)
    thesis_growth.check_growth(receipt, "MP", dist, seal, row)
    thesis_sector.edition(ROOT, "MP", receipt, folder, web, row)
    require(not any(r["ticker"] == "MP" for r in read(dist/"data/provisional-thesis-reports.json")["reports"]),
            "MP · edición provisional duplicada")
    for name, key in (("public-theses","records"), ("thesis-reports","reports")):
        path = dist/"data"/(name+".json")
        payload = read(path)
        matches = [r for r in payload[key] if r["ticker"] == "MP"]
        others = [r for r in payload[key] if r["ticker"] != "MP"]
        if key == "records":
            require(len(matches) == 1 and fingerprint(matches[0]) == seal["previous_record"]
                    == "95c0d6fe6977043d1cb18e413d1f68535118667e9f80525f6ed85424f0b5d4f1",
                    "MP · se ha modificado la ficha histórica del 8 de octubre")
            payload[key] = [row if r["ticker"] == "MP" else r for r in payload[key]]
        else:
            require(not matches, "MP · informe duplicado")
            payload[key].append(report)
        payload["published_as_of"] = max(payload["published_as_of"], report["document_date"])
        path.write_text(json.dumps(payload, ensure_ascii=False, allow_nan=False, separators=(",",":"))+"\n")
        require(others == [r for r in read(path)[key] if r["ticker"] != "MP"], "MP · otros emisores")
    module = dist/"src/thesis-report.mjs"
    src = module.read_text()
    legacy = [line for line in src.splitlines() if line.startswith(' "MP":')]
    require(len(legacy) == 1 and '1T3ppAB64iAbHcZnI7gXC8EH70ttJQ-JI' in legacy[0]
            and '"bytes":5726' in legacy[0], "MP · destino histórico ambiguo")
    module.write_text(src.replace(legacy[0], ' "MP":'+json.dumps(links,separators=(",",":"))+','))
    for parent, dependency in (("src/site.mjs",module), ("index.html",dist/"src/site.mjs")):
        path = dist/parent
        text, count = re.subn(re.escape(dependency.name)+r"\?v=[0-9a-f]{12}",
                              dependency.name+"?v="+sha(dependency)[:12], path.read_text())
        require(count == 1, "MP · versiones del lector")
        path.write_text(text)
    subprocess.run(["node","--input-type=module","-e", r"""
import assert from "node:assert/strict";
import fs from "node:fs";
import {verifyPublicTheses,publicThesisTableRows,publicThesisCsv,publicThesisDetail} from "./src/public-theses.mjs";
import {verifyFullReports,verifyProvisionalReports,renderThesisDownloads,THESIS_DOWNLOADS,partitionThesisResearch} from "./src/thesis-report.mjs";
const read=name=>JSON.parse(fs.readFileSync("data/"+name+".json","utf8"));
const cat=read("public-theses");
verifyPublicTheses(cat);
const map=new Map(cat.records.map(r=>[r.ticker,r])), r=map.get("MP");
const full=verifyFullReports(read("thesis-reports"),new Set(map.keys()),map.get("HIMS")?.reviewedHimsEdition);
assert.equal(full.get("MP").version,"MP · 2026-12-30 · 9.4.7");
assert.equal(partitionThesisResearch(full.get("MP")).length,13);
assert(!verifyProvisionalReports(read("provisional-thesis-reports"),cat.records,full).has("MP"));
const tab=publicThesisTableRows([{issuer:r}],map,new Map(),null,new Map(),new Map(),{standaloneArchives:true});
const links=renderThesisDownloads("MP");
for(const ref of Object.values(THESIS_DOWNLOADS["MP"])) assert(tab.includes(ref.id)&&links.includes(ref.id));
for(const value of ["./reports/MP/index.html", "#sub-9-10-1","#sub-10-4","#report-documents",
                    "42,77 USD","30,62 USD","15,21 USD","154,43 USD","-25,09","-6,46","13,50","29,24","Solo estrés","29/12/2026"])
 assert(tab.includes(value),value);
assert(!tab.includes("provisional")&&!tab.includes("1T3ppAB64iAbHcZnI7gXC8EH70ttJQ-JI"));
const [header,line]=publicThesisCsv([{issuer:r}],map,new Map());
for(const [field,key] of Object.entries({
 precio_referencia_estudio:"referencePrice",bear_2031_cagr:"bearCagr",central_2031_cagr:"baseCagr",
 bull_2031_cagr:"bullCagr",cagr_exito_extraordinario:"extraordinaryCagr",precio_15pct:"priceFor15",
 objetivo_central_2031:"baseTarget",objetivo_exito_extraordinario:"extraordinaryTarget"
}))assert.equal(line[header.indexOf(field)],r[key],field);
assert(line[header.indexOf("motivo_exito_extraordinario")].includes("prueba de estrés"));
assert(publicThesisDetail(r,null).includes("CAGR central 2031"));
assert(tab.includes("5 años exactos") && tab.includes("-6,47 %") && tab.includes("range=A4:L7"));
const [mixed,mpRecord,other]=publicThesisCsv([{issuer:r},{issuer:map.get("NVDA")}],map,new Map());
assert.equal(mpRecord[mixed.indexOf("fecha_objetivo")],"2031-12-31");
assert.equal(other[mixed.indexOf("fecha_objetivo")],map.get("NVDA").targetDate);
assert.equal(mpRecord[mixed.indexOf("central_cagr")],r.baseCagr);
assert.equal(other[mixed.indexOf("objetivo_central")],map.get("NVDA").baseTarget);
"""], cwd=dist, check=True)
    print("MP · 9.4.7 · cuatro trayectorias, ficha, CSV, lector, archivo y descargas privadas verificados.")


if __name__ == "__main__":
    install(Path(sys.argv[1]).resolve())
