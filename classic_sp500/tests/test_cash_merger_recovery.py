import copy
import json
import subprocess
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from classic_sp500.cash_merger_recovery import AES_STUB, BOOK, reconcile, convert, verify_published


class CashMergerRecoveryTests(unittest.TestCase):
    def setUp(self):
        def position(shares, cost):
            return {"shares": shares, "cost": cost, "entry_price": cost / shares,
                    "entry_date": "2026-10-15", "dividends": 0., "stop": None, "target": None}
        self.book = {"cash": 10., "nav": 640., "positions": {
            "AES": position(10., 140.), "TECH": position(2., 140.), "OTHER": position(3., 90.)},
            "pending": {"LATE": {"side": "buy"}}, "trades": [{"existing": True}], "events": [],
            "equity": [{"date": "2026-12-01", "nav": 640.}],
            "paused_missing_quotes": {"since": "2026-12-02", "last_valued_session": "2026-12-01",
                                      "missing_tickers": ["AES"]}}
        self.state = {"last_session": "2026-12-03", "books": {BOOK: self.book}}
        self.config = {"strategies": {BOOK: {"kind": "equal_weight_hold"}}}
        self.now = datetime(2026, 12, 4, 3, tzinfo=timezone.utc)
        self.bars = {"OTHER": {"close": 30., "dividend": 0., "split": 0.}}
        self.loader = lambda day: (copy.deepcopy(self.bars), {"snapshot_sha256": "a" * 64})
        self.sessions = lambda start, end: ["2026-12-02", "2026-12-03"]

    def run_reconciliation(self, loader=None):
        return reconcile(self.state, self.config, self.sessions, loader or self.loader,
                         now=self.now, reviews={})

    def test_entitlements_preserve_history_and_are_not_spendable(self):
        original = copy.deepcopy(self.state)
        result, report = self.run_reconciliation()
        book = result["books"][BOOK]
        self.assertEqual(self.state, original)
        self.assertEqual(report["first_trading_session"], "2026-12-04")
        self.assertEqual(book["trades"], self.book["trades"])
        self.assertEqual(book["equity"][0], self.book["equity"][0])
        self.assertEqual(set(book["positions"]), {"OTHER"})
        self.assertEqual(book["cash"], 10.)
        self.assertEqual(book["receivables"]["AES_CASH_2026-12-02"]["fixed_cash"], "150.00")
        self.assertEqual(book["receivables"]["TECH_CASH_2026-12-02"]["fixed_cash"], "146.00")
        self.assertEqual(book["receivables"][AES_STUB]["fixed_cash"], "0.64")
        self.assertAlmostEqual(book["nav"], 396.64)
        self.assertTrue(all(row["provisional_corporate_valuation"] for row in book["equity"][1:]))
        self.assertEqual(book["pending"], {})
        self.assertNotIn("paused_missing_quotes", book)

    def test_unreviewed_dividend_blocks_entire_reconciliation_without_mutating_input(self):
        before = copy.deepcopy(self.state)
        def loader(day):
            rows, identity = self.loader(day)
            if day == "2026-12-03":
                rows["OTHER"]["dividend"] = 1.
            return rows, identity
        result, report = self.run_reconciliation(loader)
        self.assertIsNone(result)
        self.assertEqual(report["status"], "blocked")
        self.assertEqual(self.state, before)

    def test_cannot_create_a_late_or_partial_conversion(self):
        missing = copy.deepcopy(self.book)
        del missing["positions"]["TECH"]
        with self.assertRaises(ValueError):
            convert(BOOK, missing, "2026-12-02", recorded_at=self.now.isoformat())
        with self.assertRaises(ValueError):
            convert(BOOK, self.book, "2026-12-03", recorded_at=self.now.isoformat())

    def test_protected_position_is_rejected(self):
        bad = copy.deepcopy(self.book)
        bad["positions"]["AES"]["stop"] = 10.
        with self.assertRaises(ValueError):
            convert(BOOK, bad, "2026-12-02", recorded_at=self.now.isoformat())

    def test_publication_verification_catches_lost_reconciliation(self):
        recovered, _ = self.run_reconciliation()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "classic_sp500_state/ledger.json"
            path.parent.mkdir()
            path.write_text(json.dumps(recovered))
            published = subprocess.CompletedProcess([], 0, stdout=json.dumps(recovered))
            with patch("classic_sp500.cash_merger_recovery.subprocess.run", return_value=published):
                self.assertEqual(verify_published(tmp)["status"], "published_and_verified")
            changed = copy.deepcopy(recovered)
            del changed["books"][BOOK]["receivables"][AES_STUB]
            published.stdout = json.dumps(changed)
            with patch("classic_sp500.cash_merger_recovery.subprocess.run", return_value=published):
                with self.assertRaisesRegex(ValueError, "did not survive"):
                    verify_published(tmp)
