"""Synthetic issuers, plus the 1.13 regression. No investment assumptions."""
from copy import deepcopy
from pathlib import Path
import json
import tempfile
import unittest

from thesis_growth import trajectory
from thesis_sector import (VERSION, ROOT, stamp, _sector_inputs as inputs, _sector_calculation as calculate, document, edition,
                           previous_review, registry)


def valuation_fixture(sector):
    def observation(year, company, value):
        return dict(issuer=company, metric="EV/Sales", period="FY", multiple=value,
                    date=f"{year}-06-01", source="A")

    group = dict(universe="Equipment makers", exclusions="Internal factories", type="direct",
                 adoption="Early", technology="Automation", analogues="Consolidated suppliers",
                 selection="Sales basis", bias="Survivors", limits="Two firms", counter="In-house supply",
                 trigger="New tender", review="Quarterly", historyMedian=1.5, currentMedian=2,
                 history=[observation(2024,"ONE",1), observation(2024,"TWO",2)],
                 current=[observation(2025,"ONE",1.5), observation(2025,"TWO",2.5)], cases={})
    sector["plan"]["businesses"]["X"]["benchmark"] = "tools"
    sector["plan"]["valuation"] = dict(metric="EV/Sales", definition="Net external revenue",
                                       period="FY", horizon=2027, groups={"tools":group})
    item = dict(basis=150, cases={})
    rel = dict(metric="EV/Sales", period="FY", horizon=2027, businesses={"X":item},
               contrary="Cheap imports", refutation="Auction losses", decision="Conditional on orders",
               doubleCount="Constant prices", review="New contract",
               noPremium=23, unchangedSector=36.5, cases={})
    for i, (label, m, p) in enumerate([("low",1,-.1),("central",1.6,.25),("high",2.5,.4)]):
        group["cases"][label] = dict(growth=.05*i, margin=.1*i, investment=.03, cost=.1,
                                      years=3, mechanism="Input cost", reason=["Cuts","Steady","Surge"][i],
                                      anchor="current",adjustment=m/2-1,multiple=m,refs=["B"])
        item["cases"][label]=dict(premium=p, multiple=m*(1+p), reason="Capacity",
                                  advantage="Delivery", risk="Loss", falsifier="Delay", refs=["A"])
        rel["cases"][label]=dict(sector=m,premium=p,multiple=m*(1+p),price=15*m*(1+p)-1)
    sector["relative"]=rel


def valuation_html(outer):
    data = fixture()["sector"]
    def cell(k, f, v):
        return f'<span data-benchmark="{k}" data-field="{f}">{v}</span>'
    if outer:
        v = data["plan"]["valuation"]
        b = v["groups"]["tools"]
        return ('<section id="sub-3-8">'+
                ''.join(cell("tools", f, v[f]) for f in ("metric","period","horizon"))+
                ''.join(cell("tools", f, b[f]) for f in ("historyMedian","currentMedian"))+
                ''.join(cell("tools", k, r["multiple"]) for k,r in b["cases"].items())+'</section>')
    rel = data["relative"]
    return ('<h4 data-mc-part="9.4.6">Selection</h4>'+
            ''.join(cell(k,f,round(value*(100 if f=="premium" else 1),4))
                    for k,row in rel["cases"].items() for f,value in row.items())+
            ''.join(cell("control",f,rel[f]) for f in ("noPremium","unchangedSector")))


def fixture():
    first = dict(driver="External", market="Equipment", mode="value", marketUnit="USD",
                 phase="Early adoption", change="Lower production cost", competition="Local incumbents",
                 exclusions="Internal supply", capture="Three new customers", capacity="Two shifts",
                 basis="Annual purchases at current prices", counter="Buyers may build internally",
                 trigger="Cancellation of an order", review="At each interim report",
                 exit="Repurchase advantage tested at exit", down="Customer losses", up="New orders",
                 history=[dict(period="2024", observation="180 USD", refs=["A"])], refs=["B"])
    plan = dict(version=VERSION, ticker="TEST", asOf="2026-03-01", baseYear=2025, horizon=2027, businesses={"X":first},
                sources={i:dict(available="2025-11-02", locator="Table "+i, finding="Annual survey "+i)
                         for i in ("A", "B")})
    data = dict(growth=dict(version="9.4.7", ticker="TEST", status="supported", cutoff=plan["asOf"],
                            horizon=2027, baseYear=2025),
                sector=dict(plan=plan, revision=dict(scope="Sales programme", changes="Opening study",
                            recheck="Volume and price checked", first=True), consolidated="External",
                            otherDrivers={}, paths={"X":dict(margin="absorption", investment="new plant",
                            cash="advances", mix="unchanged", rows=[])}))
    g = data["growth"]
    g["series"] = [dict(driver="External", unit="USD", source="A", available=plan["asOf"],
                        mechanism="Volume", counter="Loss of orders", duration="Two years",
                        trigger="Shutdown", review="Next quarter", rows=trajectory([80,100,110,150], 2024))]
    g["tests"] = {k:dict(effect=5) for k in ("constant_delta","constant_rate","duration","margin")}
    g["tests"]["pairs"] = [dict(driver="External", lower=dict(shock=-1,effect=-2),
                                upper=dict(shock=1,effect=2))]
    for year, sales, market in [(2025,100,200),(2026,110,220),(2027,150,250)]:
        data["sector"]["paths"]["X"]["rows"].append(dict(
            year=year, sales=sales, total=market+50, accessible=market,
            share=sales/market, flat=market/2, captureDelta=sales-market/2))
    def case(x,m=2):
        return dict(basis=x, multiple=m, bridge=-10, shares=10, price=(x*m-10)/10, reason="Demand test")
    data["sector"]["exit"] = dict(metric="EV/Sales", unit="USD", selection="Peer median",
                                  persistence="Contract duration", doubleCount="Constant unit price",
                                  lower=case(120), base=case(150), upper=case(180), repriced=case(150,3))
    first.update(singleSourceLimit="Only one compatible forecast",
                 outlook=[{k:r[k] for k in ("year","total","accessible")}
                          for r in data["sector"]["paths"]["X"]["rows"]])
    valuation_fixture(data["sector"])
    bind(data)
    return data


def bind(data):
    s, g = data["sector"], data["growth"]
    s["plan_sha256"] = inputs(s["plan"], "TEST", g["cutoff"], g["horizon"])
    g["decision"] = "Dated sector assumptions " + s["plan_sha256"]
    g["decision_sha256"] = stamp(g["decision"].encode())


RECORD = dict(ticker="TEST", referenceDate="2026-03-01", targetDate="2027-12-31", baseTarget=29)


def html():
    def table(key, *rows):
        body = "".join('<tr data-sector="X"><td>'+"</td><td>".join(row.split("|"))+
                       "</td></tr>" for row in rows)
        return '<table data-mc-key="table:'+key+'">'+body+'</table>'
    return (table("document_index", *[k+'|Survey|Industry|2025|p2|Reviewed|<a href="https://example.org/'+k+'">source</a>' for k in "AB"])
            +table("industry_history","2024|Equipment|180 USD|5%|Low|Real|A",
                   "2027|Equipment|300|7%|Low|Proyección|B")
            +table("market_sizing","Equipment|2027|300|250|150|USD|Net|B")
            +table("market_share","TEST|Equipment|2027|0,6|0,1|fracción|B")
            +valuation_html(True)
            +'<section id="sub-9-1"><p data-sector="X">External sales <span data-sector-sales="X">150</span> USD</p></section>'
            +'<section id="sub-9-4"><p data-sector="X">Valuation at 2x</p>'+valuation_html(False)+'</section>')


def run(data):
    return calculate(data, "TEST", RECORD)


class Market(unittest.TestCase):
    def test_value_and_zero_base_units(self):
        data = fixture()
        self.assertTrue(document(run(data),html()))
        b = data["sector"]["plan"]["businesses"]["X"]
        b.update(mode="volume", marketUnit="items", priceUnit="USD/item")
        g = data["growth"]["series"][0]
        g["rows"] = trajectory([0,0,110,150],2024)
        for i,r in enumerate(data["sector"]["paths"]["X"]["rows"]):
            units = [0,55,75][i]
            r.update(units=units,price=2,sales=units*2,share=units/r["accessible"],
                     flat=0,captureDelta=units*2)
        bind(data)
        run(data)
        r["units"] = 70
        with self.assertRaises(ValueError):
            run(data)

    def test_precommercial_zero_requires_explanation_and_does_not_replace_forecast(self):
        d = fixture()
        b = d["sector"]["plan"]["businesses"]["X"]
        b.update(mode="bounds", gap="No contractual market", boundMethod="Production capacity",
                 outlook=[dict(low=0,high=v,year=y) for y,v in [(2025,0),(2026,130),(2027,200)]])
        with self.assertRaisesRegex(ValueError, "zeroReason"):
            bind(d)
        b["outlook"][0]["zeroReason"] = "Precommercial test flight"
        bind(d)
        b["outlook"][-1].update(high=0,zeroReason="No study")
        with self.assertRaisesRegex(ValueError, "límites"):
            bind(d)

    def test_bounds_without_fabricated_share(self):
        d = fixture()
        b = d["sector"]["plan"]["businesses"]["X"]
        b.update(mode="bounds", gap="No open market by orbit",boundMethod="Orders and capacity")
        trace = d["sector"]["paths"]["X"]
        trace["rows"] = [dict(low=90,high=200,year=r["year"],sales=r["sales"],
                              calculation="Orders up to available slots") for r in trace["rows"]]
        b["outlook"]=[dict(low=90,high=200,year=y) for y in range(2025,2028)]
        bind(d)
        with self.assertRaises(ValueError):
            run(d)
        d["growth"]["status"] = "conditional"
        text = html().replace(">300</td><td>7%",">90–200</td><td>7%")
        text = text.replace("Proyección","Intervalo").replace(">250<",">N/D<").replace(">0,6<",">N/D<")
        document(run(d), text)
        trace["rows"][-1]["share"] = .1
        with self.assertRaises(ValueError):
            run(d)

    def test_sector_forecast_is_frozen_and_uses_matching_denominators(self):
        for change in (
                lambda b:b["current"][0].update(issuer="Test"),
                lambda b:b["current"][0].update(period="NTM"),
                lambda b:b["current"][0].update(date="2027-01-01"),
                lambda b:b["current"][0].update(metric="P/Sales"),
                lambda b:b["current"][0].update(source="missing"),
                lambda b:b["history"].clear(),
                lambda b:b.update(currentMedian=5),
                lambda b:b["current"].append(dict(b["current"][0])),
                lambda b:b["cases"].pop("low"),
                lambda b:b["cases"]["central"].update(adjustment=0),
                lambda b:b["cases"]["central"].update(cost=0),
                lambda b:b["cases"]["low"].update(reason="Steady"),
                lambda b:b["cases"]["high"].update(multiple=1,adjustment=-.5)):
            d=fixture()
            change(d["sector"]["plan"]["valuation"]["groups"]["tools"])
            with self.subTest(change=change), self.assertRaises(ValueError):
                bind(d)
        d=fixture()
        d["sector"]["plan"]["valuation"]["groups"]["tools"]["counter"]="Changed"
        with self.assertRaisesRegex(ValueError,"decisión"):
            run(d)

    def test_premium_bridge_controls_and_proxy(self):
        for change in (
                lambda r:r.update(horizon=2029),
                lambda r:r.update(period="LTM"),
                lambda r:r.update(noPremium=29),
                lambda r:r.update(unchangedSector=29),
                lambda r:r.update(refutation=""),
                lambda r:r["businesses"]["X"].update(basis=151),
                lambda r:r["businesses"]["X"]["cases"]["central"].update(premium=.5),
                lambda r:r["cases"]["central"].update(multiple=2.1),
                lambda r:r["cases"]["low"].update(price=10),
                lambda r:r["cases"]["high"].update(sector=1)):
            d=fixture()
            change(d["sector"]["relative"])
            with self.subTest(change=change), self.assertRaises(ValueError):
                run(d)
        d=fixture()
        d["sector"]["plan"]["valuation"]["groups"]["tools"].update(
            type="proxy",gap="Unlisted market",transfer="Same component")
        bind(d)
        with self.assertRaisesRegex(ValueError,"reserva"):
            run(d)
        d["growth"]["status"]="conditional"
        run(d)

    def test_relative_disclosure_and_location(self):
        for a,b in [('data-field="high"', 'data-field="missing"'),
                    ('data-field="central">1.6', 'data-field="central">1.5'),
                    ('data-field="premium">25', 'data-field="premium">0'),
                    ('data-field="sector"', 'hidden data-field="sector"'),
                    ('data-field="price">29', 'data-field="price">30'),
                    ('data-field="noPremium"', 'data-field="ignored"'),
                    ('data-mc-part="9.4.6"', 'data-mc-part="9.4.5"')]:
            article=html().replace(a,b)
            self.assertNotEqual(html(),article)
            with self.subTest(change=a), self.assertRaises(ValueError):
                document(run(fixture()),article)

    def test_multiple_industries_with_constant_mix_and_equity_metric(self):
        d = fixture()
        s = d["sector"]
        plan, rel = s["plan"], s["relative"]
        groups=plan["valuation"]["groups"]
        groups["other"]=deepcopy(groups["tools"])
        plan["businesses"]["Y"]=dict(plan["businesses"]["X"], benchmark="other", driver="Devices")
        s["paths"]["Y"]=deepcopy(s["paths"]["X"])
        g=d["growth"]
        series=g["series"][0]
        for name,factor in [("Spare",.25),("Devices",.75)]:
            g["series"].append(dict(series, driver=name,
                                    rows=trajectory([v*factor for v in [80,100,110,150]],2024)))
            g["tests"]["pairs"].append(dict(g["tests"]["pairs"][0],driver=name))
        plan["businesses"]["X"]["driver"]="Spare"
        rel["businesses"]["Y"]=deepcopy(rel["businesses"]["X"])
        for k,factor in [("X",.25),("Y",.75)]:
            rel["businesses"][k]["basis"]*=factor
            for row in s["paths"][k]["rows"]:
                for key in ("share","flat","sales","captureDelta"):
                    row[key]*=factor
        # A discount on the small segment and a premium on the large one.
        for k,p in [("X",-.5),("Y",.5)]:
            rel["businesses"][k]["cases"]["central"].update(premium=p,multiple=1.6*(1+p))
        bind(d)
        run(d)
        rel["cases"]["central"]["premium"]=0  # equal-weight average is incorrect
        with self.assertRaisesRegex(ValueError,"conciliación"):
            run(d)

        d=fixture()
        s=d["sector"]
        v=s["plan"]["valuation"]
        for obj in [v,s["exit"],s["relative"]]:
            obj.update(metric="P/B",period="spot")
        b=v["groups"]["tools"]
        for row in b["history"]+b["current"]:
            row.update(metric="P/B",period="spot")
        s["exit"]["conversion"]="Book equity adjusted for preferred claims"
        bind(d)
        with self.assertRaisesRegex(ValueError,"conversion"):
            run(d)
        s["relative"]["businesses"]["X"]["conversion"]="Equity bridge"
        run(d)

    def test_cannot_bypass(self):
        for name,change in [
            ("No study",lambda s:s.pop("plan")),
            ("Stale decision",lambda s:s["plan"]["businesses"]["X"].update(phase="Maturity")),
            ("Postdated",lambda s:s["plan"]["sources"]["A"].update(available="2027-01-01")),
            ("Unreferenced",lambda s:s["plan"]["businesses"]["X"].update(refs=["Z"])),
            ("Business omitted",lambda s:s.update(paths={})),
            ("Missing year",lambda s:s["paths"]["X"]["rows"].pop(1)),
            ("Stale sales",lambda s:s["paths"]["X"]["rows"][1].update(sales=130)),
            ("Market changed",lambda s:s["paths"]["X"]["rows"][2].update(accessible=140)),
            ("Share over one",lambda s:s["paths"]["X"]["rows"][2].update(share=1.5)),
            ("Projection omitted",lambda s:s["plan"]["businesses"]["X"]["outlook"].pop()),
            ("Flat",lambda s:s["paths"]["X"]["rows"][1].update(flat=120)),
            ("Capture",lambda s:s["paths"]["X"]["rows"][1].update(captureDelta=20)),
            ("Repricing",lambda s:s["exit"]["repriced"].update(basis=155,price=45.5)),
            ("Double change",lambda s:s["exit"]["lower"].update(multiple=3,price=35)),
            ("Suspension",lambda s:s["exit"]["upper"].update(suspended="No funds")),
            ("Wrong price",lambda s:s["exit"]["base"].update(price=27))]:
            data = fixture()
            change(data["sector"])
            with self.subTest(case=name), self.assertRaises(ValueError):
                run(data)

    def test_omitted_segment_and_mismatched_unit(self):
        d = fixture()
        g = d["growth"]
        g["series"].append(dict(g["series"][0],driver="Other"))
        g["tests"]["pairs"].append(dict(g["tests"]["pairs"][0],driver="Other"))
        with self.assertRaisesRegex(ValueError, "clasificar"):
            run(d)
        d["sector"]["consolidated"] = "Other"
        g["series"][1]["rows"] = trajectory([80,100,110,151],2024)
        with self.assertRaisesRegex(ValueError, "suma externa"):
            run(d)
        g["series"][1]["unit"]="EUR"
        with self.assertRaisesRegex(ValueError, "unidad"):
            run(d)

    def test_visible_tables_and_refs(self):
        for before,after in [("2027","2020"),("Proyección","Observado"),(">150</span>",">151</span>"),(">300<",">305<"),
                             (">250<",">225<"),(">0,6<",">0,9<"),(">B</td>",">C</td>"),
                             ('id="sub-9-1"><p data-sector="X"','id="sub-9-1"><p data-sector="Y"')]:
            with self.subTest(change=before), self.assertRaises(ValueError):
                document(run(fixture()),html().replace(before,after))

    def test_receipt_and_sector_evidence(self):
        with tempfile.TemporaryDirectory() as root:
            folder=Path(root)/"research"/"candidate"
            folder.mkdir(parents=True)
            data=fixture()
            ledger=folder/"calculos.json"
            ledger.write_text(json.dumps(data))
            fingerprint=document(run(data),html())
            review=dict(status="PASS",sector=fingerprint,challenge="Price fall",
                        evidence="Tender data",limits="Few orders")
            gates=[]
            for gate in ("G02","G03","G04","G05"):
                review[gate]=stamp(gate.encode())
                gates.append(dict(gate=gate,sha256=review[gate]))
            receipt=folder/"receipt.json"
            seal=dict(web=stamp(html().encode()),editorial=dict(ticker="TEST",sector=fingerprint),
                      reviews=gates,files={"calculos.json":stamp(ledger.read_bytes())},sector_review=review)
            args=Path(root),"TEST",receipt,folder,html(),RECORD
            receipt.write_text(json.dumps(seal))
            with self.assertRaisesRegex(ValueError,"plan de continuidad"):
                edition(*args)
            sec=deepcopy(data["sector"])
            sec["revision"].update(previous="research/candidate/receipt.json",receipt=stamp(receipt.read_bytes()))
            del sec["plan"]["sources"]["A"]
            with self.assertRaisesRegex(ValueError,"evidencia modificada"):
                previous_review(Path(root),"TEST",sec,Path(root)/"next")
            review["G04"]="obsolete"
            receipt.write_text(json.dumps(seal))
            with self.assertRaisesRegex(ValueError,"plan de continuidad"):
                edition(*args)
            ledger.write_text("{}")
            with self.assertRaisesRegex(ValueError,"cálculos"):
                edition(*args)

    def test_retained_receipts_do_not_qualify_as_new_evidence(self):
        self.assertTrue(registry(ROOT))
        old = ROOT/"research/rklb/2026-12-26"
        d = json.loads((old/"calculos.json").read_text())
        record = json.loads((old/"entrega.json").read_text())["record"]
        with self.assertRaisesRegex(ValueError, "plan sectorial"):
            calculate(d,"RKLB",record)
