"""Synthetic issuers, plus the 1.13 regression. No investment assumptions."""
from copy import deepcopy
from pathlib import Path
import json
import tempfile
import unittest

from thesis_growth import trajectory
from thesis_sector import (VERSION, ROOT, stamp, inputs, calculate, document, edition,
                           previous_review, registry)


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
            +'<section id="sub-9-1"><p data-sector="X">External sales <span data-sector-sales="X">150</span> USD</p></section>'
            +'<section id="sub-9-4"><p data-sector="X">Valuation at 2x</p></section>')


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
            self.assertIn(fingerprint,edition(*args))
            sec=deepcopy(data["sector"])
            sec["revision"].update(previous="research/candidate/receipt.json",receipt=stamp(receipt.read_bytes()))
            del sec["plan"]["sources"]["A"]
            with self.assertRaisesRegex(ValueError,"evidencia modificada"):
                previous_review(Path(root),"TEST",sec,Path(root)/"next")
            review["G04"]="obsolete"
            receipt.write_text(json.dumps(seal))
            with self.assertRaisesRegex(ValueError,"dictamen"):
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
