"""One observed FX close per session for both serialized TimesFM jobs."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import daily_run
import run


class SharedFXTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.enterContext(patch.object(run, "ROOT", self.root))
        self.week = self.root / "timesfm_state/ledger.json"
        self.daily = self.root / "timesfm_daily_state/ledger.json"
        self.today, self.prev = "2026-12-21", "2026-12-18"
        self.w_cfg, self.d_cfg = HERE / "config.json", HERE / "config-daily.json"
        universe = run.read(self.w_cfg)["universe_file"]
        (self.root / universe).parent.mkdir(parents=True)
        (self.root / universe).write_bytes((HERE.parent / universe).read_bytes())
        for path, init, cfg in [(self.week, run.initialize, self.w_cfg),
                                (self.daily, daily_run.initialize, self.d_cfg)]:
            state = init(run.read(cfg), self.prev, [], {})
            book = state["books"]["benchmark_spy"]
            book.update(pending=[], cash=90000., positions={"SPY": {"shares": 20.}})
            run.atomic_write(path, state)
        self.enterContext(patch.object(run, "calendar", return_value=(self.today, self.prev, "2026-12-22", False)))
        self.enterContext(patch.object(run, "get_forecasts", return_value=([], {})))
        self.enterContext(patch("market_data.consume.canonical", return_value=({"SPY": {"close": 550.}}, {})))
        self.download = self.enterContext(patch.object(run, "_download", return_value={"EURUSD=X": {}}))
        self.rows = self.enterContext(patch.object(run, "_last_row", side_effect=[{"Close": 1.15}, {"Close": 1.1}]))

    def close(self, path):
        if path == self.daily:
            daily_run.run(self.d_cfg, path)
        else:
            run.run(self.w_cfg, path, "daily")
        return run.read(path)

    def verify_pair(self, first, second):
        a = self.close(first)
        self.download.side_effect = AssertionError("A second download could change the close")
        b = self.close(second)
        self.assertEqual(self.download.call_count, 1)
        self.assertEqual(a["fx_closes"], b["fx_closes"])
        self.assertEqual(b["fx_closes"][self.today]["origin"], first.parent.name)
        for path, state in ((first, a), (second, b)):
            self.assertEqual(self.close(path), state)
            self.assertEqual(state["books"]["benchmark_spy"]["nav"], 100000.)
            self.assertEqual(state["books"]["benchmark_spy"]["trades"], [])

    def test_weekly_first(self):
        self.verify_pair(self.week, self.daily)

    def test_daily_first(self):
        self.verify_pair(self.daily, self.week)

    def test_missing_own_row_does_not_create_receipt(self):
        before = self.week.read_bytes()
        self.rows.side_effect = [{"Close": 1.15}, ValueError("Missing exact dated OHLC")]
        with self.assertRaisesRegex(ValueError, "Missing exact"):
            self.close(self.week)
        self.assertEqual(self.week.read_bytes(), before)

    def test_reject_modified_receipt_without_marking_second_book(self):
        state = self.close(self.week)
        receipt = state["fx_closes"][self.today]
        before = self.daily.read_bytes()
        for key, value in (("close_usd_per_eur", 1.15), ("pair", "USDJPY=X"),
                           ("session", self.prev), ("origin", self.daily.parent.name),
                           ("previous", self.today), ("close_usd_per_eur", -1.0)):
            bad = {**receipt, key: value}
            if value != 1.15:
                bad["sha256"] = run.digest({k: v for k, v in bad.items() if k != "sha256"})
            state["fx_closes"][self.today] = bad
            run.atomic_write(self.week, state)
            with self.assertRaises(ValueError):
                self.close(self.daily)
            self.assertEqual(self.daily.read_bytes(), before)
        self.assertEqual(self.download.call_count, 1)

    def test_isolated_copy_does_not_consume_official_fx(self):
        self.close(self.week)
        self.rows.side_effect = [{"Close": 1.15}, {"Close": 1.21}]
        copy = self.root / "isolated" / "timesfm_daily_state" / "ledger.json"
        receipt = run._session_fx(run.read(self.d_cfg), copy, self.today, self.prev)
        self.assertEqual(receipt["close_usd_per_eur"], 1.21)
        self.assertEqual(receipt["origin"], "standalone")
        self.assertEqual(self.download.call_count, 2)
