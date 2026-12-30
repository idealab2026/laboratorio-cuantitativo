"""Forward IL-R003 tests, always against an in-memory copy, without network."""

import json
import unittest
from copy import deepcopy
from datetime import date

from buy_the_dip_global_cycle_v1.forward import (
    HERE,
    STATE,
    admit,
    close,
    configuration,
    observe,
    report,
    seal,
    verify,
)
from buy_the_dip_global_cycle_v1.inputs import instant
from buy_the_dip_global_cycle_v1.international import difference, metrics
from buy_the_dip_global_cycle_v1.sample import forex

EXTRA = {"statements": {}, "physical": {}, "capital": {}, "openings": {}}
ADMITTED = instant("2026-12-30T12:01:49Z")
AT = instant("2026-12-31T21:40:00Z")
AFTER = instant("2026-12-31T22:17:00Z")


class GlobalForward(unittest.TestCase):
    def setUp(self):
        self.doc = admit(ADMITTED)
        observe(self.doc, AT, {}, None, {}, EXTRA)

    def test_real_members_and_ledger(self):
        config, members = configuration()
        self.assertEqual(len(members), 8)
        self.assertSetEqual({item["mic"] for item in members.values()}, {"XASX", "XTKS", "XNYS"})
        self.assertEqual(set(config["excluded"]), {"XNYS.DINO", "XTKS.5020.T"})
        doc = json.loads(STATE.read_text())
        verify(doc)
        self.assertEqual(report(doc)["mode"], "paper")
        self.assertGreaterEqual(len(doc["inspections"]), 1)

    def test_abstention_is_not_return_or_trade(self):
        self.assertFalse(close(self.doc, AT, EXTRA))
        self.assertTrue(close(self.doc, AFTER, EXTRA))
        self.assertFalse(close(self.doc, AFTER, EXTRA))
        summary = report(self.doc)
        self.assertIsNone(summary.get("return_pct"))
        self.assertEqual(summary["history"], [])
        self.assertEqual(summary["last_decision"], "abstain")
        self.assertEqual(summary["funded_closes"], 1)
        for book in self.doc["books"].values():
            self.assertEqual(book["positions"], {})
            self.assertEqual(book["cash"], 100000)
            self.assertEqual(book["pending"], {})
            self.assertEqual(book["decisions"][0]["status"], "abstain")

    def test_missing_stage_and_missed_sessions_do_not_backfill(self):
        doc = admit(ADMITTED)
        observe(doc, ADMITTED, {}, None, {}, EXTRA)
        self.assertFalse(close(doc, instant("2027-01-01T00:01:00Z"), EXTRA))
        self.assertEqual(doc["closes"], [])
        self.assertTrue(close(doc, instant("2027-01-04T22:11:00Z"), EXTRA))
        self.assertIsNone(doc["closes"][0]["receipt"])
        self.assertEqual(doc["books"]["full"]["decisions"], [])

    def test_prepared_panel_cannot_be_substituted(self):
        self.doc["stage"]["panel"]["quotes"]["XYZ"] = []
        seal(self.doc)
        with self.assertRaisesRegex(ValueError, "pre-close"):
            close(self.doc, AFTER, EXTRA)

    def test_decisions_and_trades_are_separate(self):
        close(self.doc, AFTER, EXTRA)
        self.doc["books"]["full"]["decisions"][0]["orders"]["XYZ"] = {}
        with self.assertRaisesRegex(ValueError, "abstention"):
            verify(seal(self.doc))

    def test_no_fake_fill_no_synthetic_campaign(self):
        for key, value in [("mode", "synthetic"), ("id", "IL-038"), ("campaign", "1" * 64)]:
            final = deepcopy(self.doc)
            final[key] = value
            with self.assertRaisesRegex(ValueError, "Wrong competition"):
                verify(seal(final))
        self.doc["books"]["full"]["trades"].append({"id": "XYZ"})
        with self.assertRaisesRegex(ValueError, "prior order"):
            verify(seal(self.doc))

    def test_ledger_requires_original_receipt(self):
        self.doc["inspections"][0]["quotes"] = 8
        with self.assertRaisesRegex(ValueError, "Corrupt"):
            report(self.doc)

    def test_real_research_cash_and_synthetic_input_isolation(self):
        with self.assertRaisesRegex(ValueError, "admission"):
            admit(instant("2026-12-29T22:00:00Z"))
        with self.assertRaisesRegex(ValueError, "admission"):
            admit(AFTER)
        self.assertTrue((HERE / "reviewed.json").is_file())
        f = self.doc["books"]["full"]
        f["cash"] = 101000
        with self.assertRaisesRegex(ValueError, "exposure"):
            verify(seal(self.doc))

    def test_fx_conversion_no_future_observation(self):
        d = date(2026, 12, 30)
        rates = {"JPY": {date(2026, 12, 29): {"close": 150}, d: {"close": 160}}}
        self.assertEqual(forex(rates, "JPY", d), 1 / 150)
        with self.assertRaisesRegex(ValueError, "Missing"):
            forex(rates, "JPY", date(2027, 1, 7))

    def test_paired_statistics_and_drawdown(self):
        self.assertAlmostEqual(metrics([0.2, -0.25])["max_drawdown_pct"], -25)
        self.assertAlmostEqual(difference([0.003] * 36, 12)["annualized_pp"], 3.6)
        with self.assertRaisesRegex(ValueError, "Insufficient"):
            difference([0.005] * 12, 12)
