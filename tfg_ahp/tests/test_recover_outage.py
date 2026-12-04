import copy
import json
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

import pandas_market_calendars as mcal

from tfg_ahp.paper import digest
from tfg_ahp.recover_outage import reconcile

ROOT = Path(__file__).resolve().parents[2]
UTC = timezone.utc


class AHPOutageTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads((ROOT / "tfg_ahp/config.json").read_text())
        self.state = {"currency": "USD", "config_hash": digest(self.config),
                      "nav": 1000, "trades": [], "forward_book": {
                          "engine": "tfg_ahp_forward_observed_v1", "status": "open",
                          "last_mark_session": "2026-11-30", "nav_before": 1000,
                          "cash": 100, "positions": {
                              "AAA": {"quantity": 5, "entry_date": "2026-11-30", "dividends": 0},
                              "BBB": {"quantity": 4, "entry_date": "2026-11-30", "dividends": 0}},
                          "equity_marks": [], "operations": [], "stop_due": False,
                          "stop_observed_date": None}}
        self.now = datetime(2026, 12, 4, 15, 0, tzinfo=UTC)
        self.calendar = mcal.get_calendar("XNYS").schedule(start_date="2026-11-30", end_date="2026-12-14")
        self.captures = {"2026-12-01": "2026-12-02T17:32:08+00:00",
                         "2026-12-02": "2026-12-03T14:27:08+00:00",
                         "2026-12-03": "2026-12-04T06:46:01+00:00"}
        self.reviews = {"reviews": [{"ticker": "AAA", "kind": "cash_dividend", "currency": "USD",
                                     "amount": .5, "vendor_ex_session": "2026-12-01",
                                     "verified_on": "2026-12-04", "announced_on": "2026-11-01",
                                     "source_url": "https://example.com/issuer"}]}

    def load(self, root, day):
        return {"last_captured_at_utc": self.captures[day],
                "base": {"captured_at_utc": self.captures[day]}}

    def bars(self, day, positions, root):
        rows = {ticker: {"close": 96 if day == "2026-12-01" else 99,
                         "dividend": .5 if ticker == "AAA" and day == "2026-12-01" else 0,
                         "split": 0} for ticker in positions}
        return rows, {"missing": [], "independent_symbols": [], "effective_sha256": "a" * 64}

    def run_recovery(self, state=None, reviews=None):
        with patch("tfg_ahp.recover_outage.load_effective", side_effect=self.load), \
             patch("tfg_ahp.recover_outage.canonical", side_effect=self.bars):
            return reconcile(state or self.state, self.config, Path("/unused"),
                             self.reviews if reviews is None else reviews, self.now,
                             calendar=self.calendar)

    def test_late_marks_preserve_positions_and_record_only_a_new_future_exit(self):
        before = copy.deepcopy(self.state)
        result, report = self.run_recovery()
        self.assertEqual(self.state, before)
        self.assertEqual(result["trades"], before["trades"])
        self.assertEqual(result["nav"], before["nav"])
        book = result["forward_book"]
        self.assertEqual(book["last_mark_session"], "2026-12-03")
        self.assertEqual(set(book["positions"]), {"AAA", "BBB"})
        self.assertEqual(book["cash"], 102.5)
        self.assertFalse(book["stop_due"])
        self.assertIsNone(book["stop_observed_date"])
        self.assertEqual(report["fills"], 0)
        self.assertEqual(report["earliest_session"], "2026-12-07")
        self.assertEqual(report["historical_findings"][0]["session"], "2026-12-01")
        self.assertEqual(book["equity_marks"][0]["source_available_at_utc"], self.captures["2026-12-01"])
        self.assertEqual(book["equity_marks"][0]["recovered_at_utc"], self.now.isoformat())
        self.assertEqual(book["operations"][0]["type"], "dividend")
        self.assertEqual(book["operations"][0]["recorded_at_utc"], self.now.isoformat())
        again, note = self.run_recovery(state=result)
        self.assertEqual(again, result)
        self.assertEqual(note["status"], "recovery_exit_already_pending")

    def test_missing_or_unreviewed_data_fails_atomically(self):
        before = copy.deepcopy(self.state)
        with self.assertRaisesRegex(ValueError, "issuer review"):
            self.run_recovery(reviews={"reviews": []})
        self.assertEqual(self.state, before)
        self.captures["2026-12-02"] = "2026-12-05T00:00:00+00:00"
        with self.assertRaisesRegex(ValueError, "not available"):
            self.run_recovery()
        self.assertEqual(self.state, before)
        self.captures["2026-12-02"] = "2026-12-02T20:00:00+00:00"
        with self.assertRaisesRegex(ValueError, "not available"):
            self.run_recovery()
        self.assertEqual(self.state, before)

    def test_existing_real_stop_is_never_rewritten(self):
        self.state["forward_book"]["stop_due"] = True
        with self.assertRaisesRegex(ValueError, "existing stop"):
            self.run_recovery()

    def test_later_observed_operations_cannot_be_retroactively_repriced(self):
        self.state["forward_book"]["operations"].append({
            "date": "2026-12-01", "ticker": "AAA", "side": "sell", "quantity": 1})
        before = copy.deepcopy(self.state)
        with self.assertRaisesRegex(ValueError, "Later operations"):
            self.run_recovery()
        self.assertEqual(self.state, before)

    def test_invalid_cash_or_quantity_cannot_be_reconciled(self):
        self.state["forward_book"]["positions"]["AAA"]["quantity"] = -1
        with self.assertRaisesRegex(ValueError, "held quantity"):
            self.run_recovery()
        self.state["forward_book"]["positions"]["AAA"]["quantity"] = 5
        self.state["forward_book"]["cash"] = float("nan")
        with self.assertRaisesRegex(ValueError, "cash"):
            self.run_recovery()

    def test_missing_held_bar_or_unreviewed_split_fails_atomically(self):
        before = copy.deepcopy(self.state)
        def missing(day, positions, root):
            bars, identity = self.bars(day, positions, root)
            bars.pop("BBB")
            identity["missing"] = ["BBB"]
            return bars, identity
        with patch("tfg_ahp.recover_outage.load_effective", side_effect=self.load), \
             patch("tfg_ahp.recover_outage.canonical", side_effect=missing):
            with self.assertRaisesRegex(ValueError, "Missing exact held marks"):
                reconcile(self.state, self.config, Path("/unused"), self.reviews,
                          self.now, calendar=self.calendar)
        self.assertEqual(self.state, before)
        def split(day, positions, root):
            bars, identity = self.bars(day, positions, root)
            bars["BBB"]["split"] = 2
            return bars, identity
        with patch("tfg_ahp.recover_outage.load_effective", side_effect=self.load), \
             patch("tfg_ahp.recover_outage.canonical", side_effect=split):
            with self.assertRaisesRegex(ValueError, "Split requires"):
                reconcile(self.state, self.config, Path("/unused"), self.reviews,
                          self.now, calendar=self.calendar)
        self.assertEqual(self.state, before)

    def test_single_close_before_next_open_uses_normal_marker(self):
        self.state["forward_book"]["last_mark_session"] = "2026-12-02"
        self.now = datetime(2026, 12, 4, 12, 0, tzinfo=UTC)
        _, note = self.run_recovery()
        self.assertEqual(note["status"], "no_outage_gap")

    def test_single_close_after_its_next_open_is_an_outage(self):
        self.state["forward_book"]["last_mark_session"] = "2026-12-02"
        recovered, note = self.run_recovery()
        self.assertEqual(note["status"], "outage_marks_reconciled")
        self.assertEqual(note["recovered_sessions"], ["2026-12-03"])
        self.assertEqual(note["historical_findings"], [])
        self.assertNotIn("recovery_exit_pending", recovered["forward_book"])


if __name__ == "__main__":
    unittest.main()
