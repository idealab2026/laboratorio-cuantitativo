"""Independent arithmetic and evidence checks for the Adobe review."""
import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("adbe_review_math", ROOT / "scripts/adbe_review_math.py")
maths = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(maths)


class AdobeReviewMathTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = maths.calculate()

    def test_enterprise_value_manual_case(self):
        self.assertEqual(maths.enterprise_value(10, 100, 30, 5, 5), 1020)

    def test_idc_manual_case_and_interest_bridge(self):
        # (1000-20)*75% +50-30-10 =745; pure FCFF is15 higher.
        self.assertEqual(maths.fcf_idc(1000, 20, .25, 50, 30, 10), 745)
        self.assertEqual(maths.fcf_idc(1000, 0, .25, 50, 30, 10), 760)

    def test_terminal_and_return_manual_cases(self):
        self.assertEqual(maths.terminal_price(100, 10, 20, 10), 98)
        self.assertAlmostEqual(maths.annual_return(200, 100, 1), 1)
        with self.assertRaises(ValueError):
            maths.terminal_price(100, 10, 20, 0)

    def test_dcf_flat_perpetuity_has_known_value(self):
        # 100 indefinitely discounted at10% must equal1000, independent of
        # where the five-year explicit period ends.
        case = maths.dcf_value([100] * 5, .10, 0)
        self.assertAlmostEqual(case["pv_ev"], 1000, places=9)
        with self.assertRaises(ValueError):
            maths.dcf_value([100], .03, .03)

    def test_fy25_source_arithmetic(self):
        year = self.result["historical_rows"][-1]
        calc = year["calculated"]
        self.assertEqual(year["observed"]["ebit_gaap"], 8706)
        self.assertEqual(calc["net_interest"], -1)
        self.assertAlmostEqual(calc["ev"], 131828.69, places=6)
        self.assertAlmostEqual(calc["fcf_idc"], 7373.46, places=6)
        self.assertAlmostEqual(calc["fcff_control"], 7372.68, places=6)
        self.assertEqual(calc["cash_fcf"], 9852)

    def test_history_ratios_and_sample_statistics(self):
        expected = [57.8686939551, 28.9431093345, 46.1622303925, 33.1756237721, 17.8788099481]
        for row, value in zip(self.result["historical_rows"], expected):
            self.assertAlmostEqual(row["calculated"]["ev_fcf_idc"], value, places=8)
        stats = self.result["historical_statistics"]
        self.assertAlmostEqual(stats["mean"], 36.8056934805, places=8)
        self.assertAlmostEqual(stats["sample_sd"], 15.5275507387, places=8)

    def test_archived_target_rounding_and_catalog_consistency(self):
        prices = [round(row["terminal_price"], 2) for row in self.result["legacy_scenarios"]]
        self.assertEqual(prices, [386.86, 534.36, 866.02])
        catalog = json.loads((ROOT / "data/public-theses.json").read_text())
        adobe = next(row for row in catalog["records"] if row["ticker"] == "ADBE")
        self.assertEqual(prices, [adobe["bearTarget"], adobe["baseTarget"], adobe["bullTarget"]])
        self.assertEqual(adobe["referencePrice"], 241.05)
        self.assertEqual(adobe["referenceDate"], "2026-10-08")
        self.assertEqual(round(self.result["legacy_scenarios"][1]["entry_prices"]["15"], 2), 265.67)

    def test_independent_forecast_reconstruction_and_distinct_flows(self):
        row = self.result["annual_model"][-1]
        self.assertAlmostEqual(row["revenue"], 37121.917299138, places=6)
        self.assertAlmostEqual(row["fcff"], 11489.2334040832, places=6)
        self.assertAlmostEqual(row["fcf_idc_illustration"], 11411.2334040832, places=6)
        self.assertAlmostEqual(row["fcff"] - row["fcf_idc_illustration"], 78, places=6)
        self.assertEqual(self.result["annual_model"][0]["idc_interest_status"], "constant_interest_illustration")

    def test_dcf_reproduction_and_corrected_terminal(self):
        dcf = self.result["dcf"]
        self.assertEqual(round(dcf["baseline"]["present_value_per_share"], 2), 426.91)
        self.assertEqual(round(dcf["extra_reinvestment"]["present_value_per_share"], 2), 403.40)
        self.assertEqual(round(dcf["extra_reinvestment_explicit_period_only"]["present_value_per_share"], 2), 420.93)
        self.assertAlmostEqual(dcf["extra_reinvestment"]["pv_ev"], 157728.688200727, places=6)
        self.assertEqual(round(dcf["baseline"]["terminal_price_using_archived_debt_shares"], 2), 516.52)
        self.assertAlmostEqual(dcf["baseline"]["terminal_fraction_of_ev"], .76815106957, places=9)

    def test_stagnation_really_can_destroy_capital(self):
        first, second = self.result["operating_downside_stresses"]
        # (26601*30%-100)*78% +26601*(2.8%-0.9%-0.2%) =6598.851.
        self.assertAlmostEqual(first["fcf_idc"], 6598.851, places=6)
        self.assertEqual(round(first["terminal_price"], 2), 183.76)
        self.assertEqual(round(second["terminal_price"], 2), 159.97)
        self.assertEqual(round(first["cagr_five_calendar_years"] * 100, 2), -3.08)
        self.assertEqual(round(second["cagr_five_calendar_years"] * 100, 2), -5.73)
        self.assertEqual(self.result["new_stress_horizon"]["end"], "2031-12-07")

    def test_observations_and_hypotheses_are_separated(self):
        inputs = self.result["inputs"]
        for key in ("price", "shares_spot", "debt", "cash", "guidance_revenue_low"):
            self.assertEqual(inputs[key]["kind"], "observed")
            self.assertIn(inputs[key]["source"], self.result["sources"])
        for key in ("tax_rate", "wacc", "terminal_growth", "stress_multiple", "net_interest_fy31"):
            self.assertEqual(inputs[key]["kind"], "analyst_hypothesis")
            self.assertTrue(inputs[key]["rationale"])
        self.assertIn("mixed-date", self.result["latest_proxy"]["warning"])
        for year in self.result["historical_rows"]:
            self.assertEqual(year["price_source"], "PRICE_HISTORY")
            self.assertIn(year["price_source"], self.result["sources"])

    def test_stress_axes_are_monotonic_not_probabilities(self):
        cells = self.result["fcf_multiple_sensitivity"]["cells"]
        for i in range(0, len(cells), 3):
            prices = [row["terminal_price"] for row in cells[i:i + 3]]
            self.assertEqual(prices, sorted(prices))
        self.assertIn("no scenario probabilities", self.result["fcf_multiple_sensitivity"]["nature"])

    def test_guidance_comparison_and_balance_components(self):
        rows = self.result["guidance_track_record"]
        self.assertEqual([row["guidance_midpoint"] for row in rows], [19200, 21400, 23425])
        self.assertEqual([round(row["actual_vs_midpoint"] * 100, 2) for row in rows], [1.09, .49, 1.47])
        facts = self.result["facts_and_calculations"]
        self.assertEqual(facts["financial_debt_q3"]["value"], 6363)
        self.assertEqual(facts["deferred_revenue_q3"]["value"], 7204)


if __name__ == "__main__":
    unittest.main()
