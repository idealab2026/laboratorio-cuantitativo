"""Regression tests for the finite delivery method and its failed counterfactuals."""

from copy import deepcopy
import unittest

from package_xe import EDITION, verify_model
from thesis_sector import ROOT, calculate, inputs, inspect_market, read
from thesis_runoff import evaluate


class FiniteDeliveryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = read(EDITION / "calculos.json")
        cls.plan = cls.data["sector"]["plan"]
        cls.row = read(EDITION / "entrega.json")["record"]
        cls.web = (EDITION / "index.html").read_text()

    def test_expiry_and_capital(self):
        verify_model(self.data, self.row)
        result = evaluate(self.plan)
        adverse, base, upside, early = result["models"]
        self.assertIsNone(adverse["px"])
        self.assertIsNone(early["px"])
        self.assertEqual(early["lowStock"], -32)
        self.assertEqual(base["post"][-1]["y"], 2100)
        self.assertEqual(base["post"][-1]["wc"], 0)
        self.assertAlmostEqual(base["support"], 497)
        self.assertAlmostEqual(
            sum(r["discounted"] for r in base["post"]), base["net"] - base["cash"]
        )
        self.assertLess(base["net"], base["raised"])
        self.assertGreater(upside["net"], upside["raised"])
        c = result["sector"]["continuity"]
        self.assertIsNone(c["terminal"])
        self.assertIsNone(c["capital"]["scenarios"][1]["nominal"])
        self.assertTrue(all(t["price"] is None for t in c["capital"]["access"]))
        self.assertEqual([x["duration"] for x in c["capital"]["ramps"]], [0, 4, 6, 8])
        self.assertEqual([x["year"] for x in c["capital"]["breaches"]], [2027, 2028])
        self.assertEqual(c["tests"]["bothDown"]["relative"], 0)
        self.assertNotEqual(c["tests"]["bothDown"]["price"], base["px"])

    def test_refuse_plan_substitution(self):
        mutations = [
            (("continuation", "terminal"), 0.025),
            (("maturity", "estimates", "consensus", "eps"), 0.77),
            (("methodReview", "status"), "forecast"),
            (("inputs", "firstA"), 0),
            (("maturity", "capital", "paid"), -1),
            (("maturity", "analogues", 5, "include"), True),
            (("inputs", "cases", 0, 1, 0), 2300),
            (("maturity", "management", "decisions"), []),
            (("reopening", "priorPlan"), "0" * 64),
            (("finiteProtocol",), "ordinary"),
        ]
        for path, val in mutations:
            with self.subTest(path=path):
                p = deepcopy(self.plan)
                item = p
                for field in path[:-1]:
                    item = item[field]
                item[path[-1]] = val
                with self.assertRaises(ValueError):
                    inputs(p, "XE", "2026-12-31", 2031)

    def test_reconstruct_data_instead_of_trusting_receipt(self):
        for path in (
            ("rule",),
            ("history", 1, "sales"),
            ("series", 0, "price"),
            ("series", 0, "mult"),
            ("record", "currentClose"),
            ("models", 1, "post", 3, "fcf"),
            ("sector", "continuity", "capital", "ramps", 1, "sector", "multiple"),
            ("sector", "methodResult", "externalPrice"),
            ("record", "baseCagr"),
        ):
            with self.subTest(path=path):
                d = deepcopy(self.data)
                item = d
                for field in path[:-1]:
                    item = item[field]
                item[path[-1]] = 123
                with self.assertRaises(ValueError):
                    calculate(d, "XE", d["record"])

    def test_chapter_displays(self):
        proof = inspect_market(ROOT, "XE", EDITION, self.web, self.row)
        self.assertEqual(len(proof), 64)
        for tag in (
            'data-method="choice"',
            'data-cohort="bothDown"',
            'data-cohort="excess-0"',
            'data-method="selected"',
        ):
            with self.subTest(tag=tag), self.assertRaises(ValueError):
                inspect_market(
                    ROOT,
                    "XE",
                    EDITION,
                    self.web.replace(tag, tag + " hidden"),
                    self.row,
                )


if __name__ == "__main__":
    unittest.main()
