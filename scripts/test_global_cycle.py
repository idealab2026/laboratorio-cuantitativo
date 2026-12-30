"""Offline tests of the distinct, unadmitted IL-R003 research account."""

import json
import tempfile
import unittest
from copy import deepcopy
from datetime import timedelta
from pathlib import Path

from buy_the_dip_global_cycle_v1.__main__ import read, write
from buy_the_dip_global_cycle_v1.evidence import review
from buy_the_dip_global_cycle_v1.example import example, industry
from buy_the_dip_global_cycle_v1.inputs import (
    MARKETS,
    Unavailable,
    decision_clock,
    freeze,
    session,
    stamp,
    vintage,
)
from buy_the_dip_global_cycle_v1.model import classify, physical, select
from buy_the_dip_global_cycle_v1.paper import (
    contract,
    native_comparisons,
    replay,
    trade,
    verify_extension,
)
from buy_the_dip_global_cycle_v1.steo import extract, quarter_rows

ROOT = Path(__file__).resolve().parents[1]


START = "2026-10-30"
CUT = decision_clock(START)[0]
US = "TEST_XNYS"
UK = "TEST_XLON"
JP = "TEST_XTKS"
US_OPEN = "2026-11-02T14:30:00Z"


class ResearchCase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.template = example()

    def setUp(self):
        self.bundle = deepcopy(self.template)
        self.panel = self.bundle["panel"]
        self.manifest = self.bundle["universe"]
        self.members = self.manifest["data"]["members"]
        self.universe = freeze(self.manifest, CUT, "synthetic")[0]
        self.firm = self.panel["statements"][US][0]["data"]

    def rank(self, held=(), ablate=False):
        return select(self.universe, self.panel, CUT, "synthetic", held, ablate=ablate)

    def test_calendar_holiday_dst_and_early_close(self):
        self.assertEqual(stamp(session("XNYS", CUT, 1, 1)[1]), US_OPEN)
        self.assertEqual(stamp(session("XASX", CUT, 1, 1)[1]), "2026-11-01T23:00:00Z")
        self.assertEqual(stamp(session("XTKS", CUT, 1, 1)[1]), "2026-11-02T00:00:00Z")
        half, monthly = decision_clock("2026-11-27")
        self.assertEqual(stamp(session("XNYS", half, 2, 0)[2]), "2026-11-27T18:00:00Z")
        self.assertFalse(monthly)
        with self.assertRaises(ValueError):
            decision_clock("2026-11-26")

    def test_all_supported_calendars_have_later_opens(self):
        for mic in MARKETS:
            self.assertGreater(session(mic, CUT, 1, 1)[1], CUT)

    def test_manifest_and_model_are_pinned(self):
        self.members[0]["lot"] = 50
        with self.assertRaisesRegex(ValueError, "Changed model"):
            replay(self.bundle)
        self.bundle["contract_sha256"] = contract(self.manifest)
        self.bundle["strategy"] = "capital_cycle_inflection_2026"
        with self.assertRaisesRegex(ValueError, "Wrong campaign"):
            replay(self.bundle)

    def test_identity_listing_mic_currency_and_lot(self):
        for field, bad in (
            ("id", US),
            ("issuer", self.members[0]["issuer"]),
            ("mic", "TEST"),
            ("currency", "USD"),
            ("lot", True),
        ):
            with self.subTest(field=field), self.assertRaises(ValueError):
                doc = deepcopy(self.manifest)
                doc["data"]["members"][1][field] = bad
                freeze(doc, CUT, "synthetic")

    def test_liquidity_size_and_geographical_coverage(self):
        self.members[0]["cap_usd"] = 249_999_999
        self.members[1]["adv60_usd"] = 1_999_999
        _, missing = freeze(self.manifest, CUT, "synthetic")
        self.assertEqual(missing, {US: "size", UK: "liquidity"})
        self.members[:] = [self.members[3]]
        with self.assertRaisesRegex(ValueError, "global coverage"):
            freeze(self.manifest, CUT, "synthetic")

    def test_manifest_without_rights_or_available_too_late(self):
        with self.assertRaises(Unavailable):
            freeze(self.manifest, CUT, "research")
        self.manifest["available_at"] = "2026-11-01T00:00:00Z"
        with self.assertRaises(Unavailable):
            freeze(self.manifest, CUT, "synthetic")

    def test_later_revision_does_not_change_earlier_decision(self):
        first = self.rank()
        later = self.panel["physical"]["TEST_A"][1]
        later["data"]["quarters"][-1]["demand"] = 10
        self.assertEqual(first, self.rank())
        later["published_at"] = "2026-10-28T00:00:00Z"
        self.assertEqual(first, self.rank())
        later["available_at"] = stamp(CUT)
        self.assertNotEqual(first, self.rank())
        self.assertEqual(self.rank()["evidence"]["physical/TEST_A"]["revision"], 1)

    def test_newest_unusable_revision_never_falls_back(self):
        obs = self.panel["physical"]["TEST_A"]
        extra = deepcopy(obs[0])
        obs.append(extra)
        self.assertIn("ambiguous_revision", self.rank()["industries"]["TEST_A"]["reason"])
        extra.update(revision=1, sha256="invalid")
        self.assertEqual(self.rank()["industries"]["TEST_A"]["reason"], "source_hash_missing")
        extra.update(available_at="2026-10-12T12:00:00Z")
        with self.assertRaisesRegex(Unavailable, "chronology"):
            vintage(obs, CUT, "synthetic", 100, subject="TEST_A")

    def test_missing_one_held_input_prevents_implicit_sale(self):
        self.panel["capital"].pop("TEST_A")
        result = self.rank([US])
        self.assertIn("held_evidence_incomplete", result["blockers"])
        self.assertIsNone(result["targets"])
        self.assertEqual(result["industries"]["TEST_A"]["phase"], "insufficient")

    def test_missing_held_information_leaves_shares_unchanged(self):
        self.panel["physical"]["TEST_A"][1]["data"]["quarters"] = []
        r = replay(self.bundle)["books"]["full"]
        self.assertEqual(r["decisions"][-1]["status"], "abstain")
        self.assertFalse(r["pending"])
        self.assertEqual(r["history"][1]["positions"], r["positions"])
        self.assertEqual(len(r["trades"]), 3)

    def test_incomplete_coverage_suppresses_performance_comparisons(self):
        self.panel["capital"].clear()
        r = replay(self.bundle)
        self.assertIsNone(r["ablation_pp"])
        self.assertFalse(r["references"])
        for b in r["books"].values():
            self.assertFalse(b["trades"])
            self.assertTrue(all(d["status"] == "abstain" for d in b["decisions"]))

    def test_may_not_settle_at_decision_close(self):
        self.bundle["dates"] = [START]
        r = replay(self.bundle)
        b = r["books"]["full"]
        self.assertFalse(b["positions"])
        self.assertFalse(b["trades"])
        self.assertEqual(b["pending"][US]["due"], US_OPEN)
        self.assertIsNone(r["ablation_pp"])

    def test_no_buy_using_future_open_fx(self):
        self.bundle["dates"] = self.bundle["dates"][:2]
        self.bundle["openings"][US_OPEN][US]["data"]["fx_at"] = "2026-11-02T14:30:01Z"
        r = replay(self.bundle)
        self.assertNotIn(US, r["books"]["full"]["positions"])
        self.assertEqual(r["books"]["full"]["events"][-1]["reason"], "stale_or_future_open_fx")

    def test_phases_and_ambiguous_evidence(self):
        for phase in ("recovery", "bottom", "contraction", "expansion_peak", "uncertain"):
            with self.subTest(phase=phase):
                self.assertEqual(classify(*industry(phase))["phase"], phase)
        for group in ("TEST_A", "TEST_B"):
            self.panel["physical"][group][0]["data"] = industry("uncertain")[0]
        self.assertEqual(self.rank()["status"], "abstain")
        self.assertEqual(self.rank(ablate=True)["status"], "targets")

    def test_cash_is_different_from_abstention(self):
        self.panel["physical"]["TEST_A"][0]["data"] = industry("contraction")[0]
        self.assertEqual(self.rank([US])["targets"], {})
        self.assertEqual(self.rank()["status"], "cash")
        self.panel["physical"].clear()
        self.assertIsNone(self.rank()["targets"])

    def test_physical_periods_positive_denominators_and_units(self):
        for key, bad in (
            ("end", "2025-08-31"),
            ("stocks", 0),
            ("price", float("inf")),
            ("capacity", None),
            ("utilization", 2),
            ("unit", "unrelated"),
        ):
            flow, _ = industry("bottom")
            flow["quarters"][0][key] = bad
            with self.subTest(key=key), self.assertRaises(ValueError):
                physical(flow)
        self.panel["physical"]["TEST_A"][0]["period"] = "2026-10-01"
        self.assertEqual(self.rank()["industries"]["TEST_A"]["reason"], "physical_period_mismatch")

    def test_capital_return_and_supply_veto(self):
        cap = self.panel["capital"]["TEST_A"][0]["data"]
        cap.update(capex_ttm=115, committed_12m=10)
        state = self.rank()
        self.assertEqual(state["industries"]["TEST_A"]["phase"], "expansion_peak")
        self.assertFalse(state["targets"])

    def test_annual_medians_neutralize_one_windfall(self):
        before = self.rank()["ranked"][US]["normalized_yield"]
        self.firm["annual"][-1]["ocf"] *= 100
        self.assertEqual(self.rank()["ranked"][US]["normalized_yield"], before)
        self.firm["annual"][-1]["end"] = "2027-01-01"
        self.assertIn(US, self.rank()["missing"])

    def test_normalized_value_and_non_negotiable_solvency(self):
        row = self.rank()["ranked"][US]
        self.assertAlmostEqual(row["fcf_yield"], 0.14)
        self.assertAlmostEqual(row["earnings_yield"], 0.12)
        self.assertAlmostEqual(row["normalized_yield"], 0.13)
        self.firm["due_12m"] = self.firm["debt"]
        for ablate in (True, False):
            res = self.rank([US], ablate)
            self.assertIn("funding", res["ranked"][US]["reasons"])
            self.assertNotIn(US, res["targets"])

    def test_quality_traps_and_expensive_stock(self):
        for name, value, reason in (
            ("unit_cost", 130, "cost"),
            ("exposure", 0.59, "exposure"),
            ("debt", 1e11, "debt"),
            ("interest_ttm", 1e9, "interest"),
            ("shares_yoy", 90e6, "dilution"),
            ("ocf_ttm", -1, "cash_flow"),
            ("sales_ttm", 1e8, "valuation"),
        ):
            with self.subTest(field=name):
                old = self.firm[name]
                self.firm[name] = value
                self.assertIn(reason, self.rank()["ranked"][US]["reasons"])
                self.firm[name] = old

    def test_asset_identity_price_basis_and_future_fx(self):
        q = self.panel["quotes"][US][0]
        q["subject"] = UK
        self.assertEqual(self.rank()["missing"][US], "subject_mismatch")
        q["subject"] = US
        q["data"]["fx_at"] = stamp(CUT + timedelta(days=2))
        self.assertIn("fx", self.rank()["missing"][US])
        q["data"]["fx_at"] = q["published_at"]
        q["data"]["share_basis"] = "other"
        self.assertIn("split_basis", self.rank()["missing"][US])

    def test_bottom_has_smaller_size_and_ablation_keeps_full_slot(self):
        self.panel["physical"]["TEST_A"][0]["data"] = industry("bottom")[0]
        self.assertEqual(self.rank()["targets"][US], 0.05)
        self.assertEqual(self.rank(ablate=True)["targets"][US], 0.095)

    def test_ties_and_per_industry_and_total_caps(self):
        for j in range(5):
            group = f"GROUP{j}"
            for field in ("physical", "capital"):
                doc = deepcopy(self.panel[field]["TEST_A"][0])
                doc["subject"] = group
                self.panel[field][group] = [doc]
            for i in range(4):
                key = f"SYM{j}_{i}"
                self.universe[key] = dict(self.universe[US], industry=group, id=key)
                for field in ("statements", "quotes"):
                    doc = deepcopy(self.panel[field][US][0])
                    doc["subject"] = key
                    if field == "statements":
                        doc["data"]["industry"] = group
                    self.panel[field][key] = [doc]
        targets = self.rank()["targets"]
        self.assertEqual(len(targets), 10)
        self.assertLessEqual(sum(targets.values()), 0.9500001)
        self.assertNotIn("SYM0_3", targets)
        self.universe = dict(reversed(list(self.universe.items())))
        self.assertEqual(targets, self.rank()["targets"])

    def test_calendar_replay_idempotent_rotation_and_reconciliation(self):
        before = deepcopy(self.bundle)
        r = replay(self.bundle)
        self.assertEqual(self.bundle, before)
        self.assertEqual(replay(self.bundle), r)
        self.assertFalse(r["production"])
        a, b = r["books"]["full"], r["books"]["company_only"]
        self.assertEqual(len(a["history"]), 22)
        self.assertEqual(len(a["decisions"]), 2)
        self.assertEqual(len(a["trades"]), 9)
        self.assertEqual(len(a["positions"]), 3)
        self.assertEqual(len(b["positions"]), 6)
        self.assertIn("ablation_pp", r)
        self.assertTrue(all(x["decision"] < x["at"] for x in a["trades"]))
        self.assertEqual([x["id"] for x in a["trades"][:3]], [JP, UK, US])
        self.assertEqual(a["trades"][0]["units"], 900)
        self.assertEqual(a["trades"][1]["bps"], 75)
        self.assertEqual(a["trades"][2]["bps"], 15)
        self.assertAlmostEqual(
            a["cash"],
            100000 - sum(x["units"] * x["price_usd"] + x["cost_usd"] for x in a["trades"]),
        )
        for mark in a["history"]:
            self.assertAlmostEqual(mark["nav"], mark["cash"] + sum(mark["values"].values()))
            self.assertGreaterEqual(mark["cash"], 0)
        self.assertEqual(r["references"]["VT"]["status"], "descriptive_only")
        self.assertEqual(r["references"]["IL-038"]["status"], "insufficient_dates")

    def test_missing_and_late_auction_expire_without_hindsight(self):
        self.bundle["dates"] = self.bundle["dates"][:3]
        q = self.bundle["openings"][US_OPEN][US]
        q["available_at"] = "2026-11-02T14:35:01Z"
        for _ in range(2):
            a = replay(self.bundle)["books"]["full"]
            self.assertNotIn(US, a["positions"])
            self.assertNotIn(US, a["pending"])
            self.assertTrue(any(x["event"] == "expired" and x["id"] == US for x in a["events"]))
            self.bundle["openings"][US_OPEN].pop(US, None)

    def test_missing_held_action_or_close_halts_marking(self):
        self.bundle["dates"] = self.bundle["dates"][:3]
        auction = self.bundle["openings"]["2026-11-03T14:30:00Z"]
        saved = auction.pop(US)
        with self.assertRaisesRegex(ValueError, "held corporate"):
            replay(self.bundle)
        auction[US] = saved
        self.panel["quotes"][US].pop(2)
        with self.assertRaisesRegex(ValueError, "stale_or_wrong_period"):
            replay(self.bundle)

    def test_fx_dividend_split_and_odd_lot(self):
        self.bundle["dates"] = self.bundle["dates"][:3]
        original = replay(self.bundle)["books"]["full"]
        data = self.bundle["openings"]["2026-11-03T08:00:00Z"][UK]["data"]
        data.update(split=2, net_dividend=0.10, price=4, fx=1.30)
        self.panel["quotes"][UK][2]["data"].update(close=4, fx=1.30)
        new = replay(self.bundle)["books"]["full"]
        self.assertEqual(new["positions"][UK], 1900)
        self.assertAlmostEqual(new["cash"] - original["cash"], 1900 * 0.10 * 1.30)
        self.assertAlmostEqual(new["history"][-1]["values"][UK], 1900 * 4 * 1.30)
        data["split"] = 1 / 3
        with self.assertRaisesRegex(ValueError, "cash in lieu"):
            replay(self.bundle)

    def test_cash_limited_to_complete_lots_and_available_sales(self):
        book = {"cash": 4000, "positions": {}, "trades": [], "industries": {}}
        item = self.universe[JP]
        trade(book, JP, item, 900, 10, CUT, {"decision": START})
        self.assertEqual(book["positions"][JP], 300)
        self.assertGreaterEqual(book["cash"], 0)
        trade(book, JP, item, 200, 10, CUT, {"decision": START})
        self.assertEqual(len(book["trades"]), 1)

    def test_no_retroactive_changes_or_duplicate_dates(self):
        short = deepcopy(self.bundle)
        short["dates"] = short["dates"][:2]
        prefix = replay(short)
        longer = replay(self.bundle, prefix)
        with self.assertRaisesRegex(ValueError, "truncation"):
            verify_extension(longer, prefix)
        self.bundle["openings"][US_OPEN][US]["data"]["price"] = 11
        with self.assertRaisesRegex(ValueError, "History changed"):
            replay(self.bundle, prefix)
        prefix["books"]["full"]["cash"] = 500000
        with self.assertRaisesRegex(ValueError, "Corrupt"):
            verify_extension(prefix, longer)
        self.bundle["dates"].insert(1, START)
        with self.assertRaisesRegex(ValueError, "Missing or repeated"):
            replay(self.bundle)

    def test_future_references_cannot_influence_signals_or_fill_gaps(self):
        r = replay(self.bundle)
        self.bundle["references"]["VT"].pop(START)
        new = replay(self.bundle)
        self.assertEqual(new["books"], r["books"])
        self.assertEqual(new["references"]["VT"]["status"], "insufficient_dates")
        for control in native_comparisons(
            [{"date": "2098-01-02"}, {"date": "2098-01-03"}]
        ).values():
            self.assertEqual(control["status"], "insufficient_dates")

    def test_isolated_writes_and_no_duplicate_json_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "journal.json"
            write({"test": True}, out)
            self.assertEqual(read(out), {"test": True})
            with self.assertRaises(FileExistsError):
                write({}, out)
            out.write_text('{"same":0,"same":1}')
            with self.assertRaisesRegex(ValueError, "Repeated JSON"):
                read(out)
        with self.assertRaisesRegex(ValueError, "outside"):
            write({}, ROOT / "data" / "forbidden.json")

    def test_staged_episode_cues_and_frozen_ledger_boundaries(self):
        docs = review()
        self.assertEqual(len(docs["listening_cues"]), 14)
        self.assertEqual(docs["automatic_rules_imported"], 0)
        self.assertFalse(docs["verified_audio"])
        registry = json.loads((ROOT / "data" / "strategy-candidates.json").read_text())
        candidate = next(x for x in registry["candidates"] if x["id"] == "IL-R003")
        for k in ("return_pct", "first_signal_at", "last_session", "positions", "day_return_pct"):
            self.assertIsNone(candidate[k])

    def test_industry_aggregation_rejects_non_consecutive_months(self):
        keys = [y * 100 + m for y in (2025, 2026) for m in range(1, 13)][:18]
        months = {m: {"demand": i + 1} for i, m in enumerate(keys)}
        rows = quarter_rows(months)
        self.assertEqual(rows[0]["demand"], 2)
        self.assertEqual(rows[-1]["end"], "2026-06-30")
        months[202607] = months.pop(202510)
        with self.assertRaises(ValueError):
            quarter_rows(months)

    def test_unreviewed_workbook_rejected_before_parsing(self):
        with self.assertRaisesRegex(ValueError, "Unreviewed EIA"):
            extract(Path(__file__), "2026-12-30T12:15:00Z")


if __name__ == "__main__":
    unittest.main()
