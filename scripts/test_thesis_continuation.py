"""Regression tests use the published economic inputs and require actual repricing."""
import json
from copy import deepcopy
import unittest

from thesis_continuation import evaluate_continuation
from thesis_sector import _capital_calculation as calculate, document, _capital_inputs as inputs, edition, ROOT

CASE = ROOT / "research/pltr/2026-12-30-capital"


class Continuity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw = json.loads((CASE/"calculos.json").read_text())
        cls.data = {k:raw[k] for k in ("growth","sector")}
        cls.record = json.loads((CASE/"entrega.json").read_text())["record"]
        cls.web = (CASE/"index.html").read_text()

    def test_paired_paths_and_economic_response(self):
        sector = calculate(self.data, "PLTR", self.record)
        self.assertTrue(document(sector, self.web))
        tests = sector["continuity"]["tests"]
        for side in ("market", "issuer", "both"):
            self.assertLess(tests[side+"Down"]["price"],tests["central"]["price"])
            self.assertGreater(tests[side+"Up"]["price"],tests["central"]["price"])
        for side in ("marketDown", "marketUp"):
            self.assertNotAlmostEqual(tests[side]["price"],tests[side]["fixedPrice"])
        self.assertTrue(edition(ROOT,"PLTR",CASE/"validacion.json",CASE,self.web,self.record))

    def test_incomplete_or_biased_plan(self):
        for mutation in (
            lambda p: p.pop("maturity"),
            lambda p: p["maturity"]["estimates"].pop("contributors"),
            lambda p: p["maturity"]["external"].pop("Gobierno"),
            lambda p: p["maturity"]["management"]["quarters"][0].update(error=0),
            lambda p: p["maturity"]["management"]["annual"][0].update(real=0),
            lambda p: p["maturity"]["analogues"]["rows"].pop(),
            lambda p: p["maturity"]["analogues"]["rows"][0].update(include=True),
            lambda p: p["maturity"]["capital"].update(working=0.01),
            lambda p: p["maturity"].update(transition=0),
            lambda p: p.pop("continuation"),
            lambda p: p["continuation"].pop("timing"),
            lambda p: p["continuation"].update(step=0),
            lambda p: p["continuation"].update(short=5),
            lambda p: p["continuation"].update(long=5),
            lambda p: p["continuation"].update(terminal=.04),
            lambda p: p["continuation"]["matched"].pop("Gobierno"),
            lambda p: p["continuation"]["matched"]["Comercial"].update(sector="Another unrelated industry"),
            lambda p: p["continuation"]["backtest"]["rows"].pop(),
            lambda p: p["continuation"]["backtest"]["rows"][0].update(real=1),
            lambda p: p["continuation"]["backtest"]["sales"].pop("PLTR"),
            lambda p: p["valuation"]["groups"]["Software"]["cases"]["central"].update(years=3),
        ):
            plan = deepcopy(self.data["sector"]["plan"])
            mutation(plan)
            with self.subTest(line=mutation.__code__.co_firstlineno), self.assertRaises((ValueError,KeyError)):
                inputs(plan,"PLTR",plan["asOf"],plan["horizon"])

    def test_asymmetric_issuer_or_edited_sensitivity(self):
        for mutation in (
            lambda s:s["relative"]["businesses"]["Gobierno"]["cases"]["central"]["growth"].pop(),
            lambda s:s["continuity"]["tests"].pop("issuerUp"),
            lambda s:s["continuity"]["tests"]["marketUp"].update(price=s["exit"]["base"]["price"]),
            lambda s:s["continuity"]["tests"]["marketDown"].pop("fixedPrice"),
            lambda s:s["continuity"]["segments"]["Comercial"]["probes"]["marketDown"].update(passThrough=1),
            lambda s:s["continuity"]["capital"]["timeline"][1].update(investment=12775.05),
            lambda s:s["continuity"]["capital"]["tests"].pop("cheap"),
            lambda s:s["continuity"]["capital"]["timeline"].pop(),
            lambda s:s["capitalTerms"].update(lastFlow=50),
            lambda s:s["capitalTerms"]["rights"].pop(),
            lambda s:s.pop("continuity"),
        ):
            data = deepcopy(self.data)
            mutation(data["sector"])
            with self.subTest(line=mutation.__code__.co_firstlineno), self.assertRaises(ValueError):
                calculate(data,"PLTR",self.record)

    def test_stale_path_cannot_be_published(self):
        for token in ('data-capital="dcf"', 'data-capital="Gobierno"', 'data-capital="price"',
                      'data-capital="guide1"', 'data-capital="consensus"', 'data-capital="median"',
                      'data-capital="return"', 'data-capital="slower"', 'data-capital="coverage"',
                      'data-capital="weight"', 'Ventas y sector', '746,22 M', '2042+', '23,549278×', '3,90 %'):
            self.assertIn(token, self.web)
            with self.subTest(field=token), self.assertRaises(ValueError):
                document(self.data["sector"], self.web.replace(token,"desactualizado"))

    def test_reject_inconsistent_premium_after_rebasing(self):
        sector = deepcopy(self.data["sector"])
        group = sector["plan"]["valuation"]["groups"]["Software"]
        old = group["currentMedian"]
        group["currentMedian"] = 16.15612915973169
        for label, case in group["cases"].items():
            k = group["currentMedian"]/old
            case["multiple"] *= k
            for business in sector["relative"]["businesses"].values():
                row = business["cases"][label]
                row["premium"] /= k
                row["multiple"] = case["multiple"]*(1+row["premium"])
        with self.assertRaisesRegex(ValueError, "prima incoherente"):
            evaluate_continuation(sector)

    def test_omissions_in_reader(self):
        for token in ('data-benchmark="duration"', 'data-field="marketDown"', 'data-field="issuerUp"'):
            with self.subTest(field=token), self.assertRaises(ValueError):
                document(self.data["sector"], self.web.replace(token,"",1))
