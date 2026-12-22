"""TimesFM daily consumes only genuine RAW marks; FX is still independent."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import daily_run
import run as core

from market_data.snapshot import make_snapshot, write_immutable


DAY = "2026-10-27"
PREV = "2026-10-26"
UNIVERSE = ["AAPL"] + [f"ZZ{i:03d}" for i in range(502)]


class SharedDailyMarkTests(unittest.TestCase):
    def setUp(self):
        self.state = {"books": {
            "timesfm": {"pending": [{"ticker": "AAPL"}], "positions": {}},
            "benchmark_spy": {"pending": [{"ticker": "SPY"}], "positions": {}},
        }}
        self.config = {"fx_ticker": "EURUSD=X"}

    def _prices(self, names, start, end, allow_missing=False):
        if names == ["EURUSD=X"]:
            return {"EURUSD=X": "EURUSD=X"}
        if names == ["AAPL", "SPY"]:
            return {"SPY": "SPY"}
        raise AssertionError("Unexpected provider request: " + repr(names))

    def _dated_row(self, frame, day, ticker):
        if ticker == "EURUSD=X":
            return {"Close": 1.1 if day == PREV else 1.2}
        if ticker == "SPY" and day == DAY:
            return {"Open": 400., "Close": 410.,
                    "Dividends": 0., "Stock Splits": 0.}
        raise ValueError("No exact provider bar")

    def test_missing_yahoo_stock_recovers_only_from_real_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            bars = {
                "AAPL": {"date": DAY, "open": 100., "high": 104.,
                         "low": 99., "close": 103., "volume": 500.,
                         "dividend": 0., "split": 0.},
                "SPY": {"date": DAY, "open": 400., "high": 412.,
                        "low": 398., "close": 410., "volume": 1000.,
                        "dividend": 0., "split": 0.},
            }
            record = make_snapshot(DAY, UNIVERSE, bars,
                                   captured_at_utc="2026-10-27T22:40:00+00:00")
            write_immutable(root / "market_data" / "snapshots", record)
            with (patch.object(core, "ROOT", root),
                  patch.object(core, "_download", side_effect=self._prices),
                  patch.object(core, "_last_row", side_effect=self._dated_row)):
                result, fx_entry, fx_mark = core._daily_bars(
                    self.config, self.state, DAY, PREV)
            self.assertEqual(result["AAPL"]["open"], 100.)
            self.assertEqual(result["SPY"]["close"], 410.)
            self.assertEqual(fx_entry, 1.1)
            self.assertEqual(fx_mark, 1.2)
            self.assertNotIn("ZZ000", result)

    def test_without_snapshot_missing_holding_still_fails_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            with (patch.object(core, "ROOT", Path(tmp)),
                  patch.object(core, "_download", side_effect=self._prices),
                  patch.object(core, "_last_row", side_effect=self._dated_row)):
                with self.assertRaisesRegex(ValueError, "Missing verified common"):
                    core._daily_bars(self.config, self.state, DAY, PREV)


class SharedFXTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.enterContext(patch.object(core, "ROOT", self.root))
        self.week = self.root / "timesfm_state/ledger.json"
        self.daily = self.root / "timesfm_daily_state/ledger.json"
        self.today, self.prev = "2026-12-21", "2026-12-18"
        self.w_cfg, self.d_cfg = HERE / "config.json", HERE / "config-daily.json"
        universe = core.read(self.w_cfg)["universe_file"]
        (self.root / universe).parent.mkdir(parents=True)
        (self.root / universe).write_bytes((HERE.parent / universe).read_bytes())
        for path, init, cfg in [(self.week, core.initialize, self.w_cfg),
                                (self.daily, daily_run.initialize, self.d_cfg)]:
            state = init(core.read(cfg), self.prev, [], {})
            book = state["books"]["benchmark_spy"]
            book.update(pending=[], cash=90000., positions={"SPY": {"shares": 20.}})
            core.atomic_write(path, state)
        self.enterContext(patch.object(core, "calendar", return_value=(self.today, self.prev, "2026-12-22", False)))
        self.enterContext(patch.object(core, "get_forecasts", return_value=([], {})))
        self.enterContext(patch("market_data.consume.canonical", return_value=({"SPY": {"close": 550.}}, {})))
        self.download = self.enterContext(patch.object(core, "_download", return_value={"EURUSD=X": {}}))
        self.rows = self.enterContext(patch.object(core, "_last_row", side_effect=[{"Close": 1.15}, {"Close": 1.1}]))

    def close(self, path):
        if path == self.daily:
            daily_run.run(self.d_cfg, path)
        else:
            core.run(self.w_cfg, path, "daily")
        return core.read(path)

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
                bad["sha256"] = core.digest({k: v for k, v in bad.items() if k != "sha256"})
            state["fx_closes"][self.today] = bad
            core.atomic_write(self.week, state)
            with self.assertRaises(ValueError):
                self.close(self.daily)
            self.assertEqual(self.daily.read_bytes(), before)
        self.assertEqual(self.download.call_count, 1)

    def test_isolated_copy_does_not_consume_official_fx(self):
        self.close(self.week)
        self.rows.side_effect = [{"Close": 1.15}, {"Close": 1.21}]
        copy = self.root / "isolated" / "timesfm_daily_state" / "ledger.json"
        receipt = core._session_fx(core.read(self.d_cfg), copy, self.today, self.prev)
        self.assertEqual(receipt["close_usd_per_eur"], 1.21)
        self.assertEqual(receipt["origin"], "standalone")
        self.assertEqual(self.download.call_count, 2)


if __name__ == "__main__":
    unittest.main()
