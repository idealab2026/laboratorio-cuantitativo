"""IL-057: causality, signal admission, and the same paper clock as the classics."""
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]
from classic_sp500 import ichimoku as ichi, run
from build_opening_plan import plan_track
from build_operations_audit import analysis_coverage, analysis_trace
from classic_forward_settlement import CONFIG, LEDGER, settle_classic
from operational_clock import clock_plan


def bar(close=100.0):
    return {"open": float(close), "high": close+1., "low": close-1., "close": float(close)}


def frame(rows, dates):
    return pd.DataFrame(rows, index=pd.to_datetime(dates)).rename(columns=str.title)


class IchimokuTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg = run.market.read(ROOT / CONFIG)
        cls.universe = run.verify_config(cls.cfg)
        cls.day = ichi.FIRST_CLOSE
        cls.dates = ichi.sessions(cls.day)
        cls.next_day = "2026-12-31"
        cls.rows = [bar()] * 78
        cls.rows[-25] = bar(90)
        cls.panel = frame(cls.rows, cls.dates[:-1])

    def test_exact_displacement_and_both_windows(self):
        rows = [bar(i) for i in range(1, 80)]
        # 9 and 26 end at bar 79; the displayed cloud ends at bar 53.
        self.assertEqual(ichi.lines(rows, 79), (75., 66.5, 44.75, 27.5))
        self.assertEqual(ichi.lines(rows, 78), (74., 65.5, 43.75, 26.5))
        self.assertEqual(ichi.signal(rows[:78]), "hold")
        self.assertEqual(ichi.signal(rows), "hold")  # no new crossover
        self.assertEqual(ichi.signal([bar()] * 79), "hold")
        self.assertEqual(ichi.signal(rows[::-1]), "sell")

    def test_breakout_chikou_filter_and_tenkan_cross(self):
        breakout = self.rows + [bar(110)]
        self.assertEqual(ichi.signal(breakout), "buy")
        self.assertEqual(ichi.signal(breakout + [bar(111)]), "hold")
        self.assertEqual(ichi.signal(breakout + [bar(89)]), "sell")
        blocked = breakout.copy()
        blocked[-27] = bar(110)
        self.assertEqual(ichi.signal(blocked), "hold")
        cross = [bar()] * 53 + [bar(120), bar(96)] + [bar(108)] * 23 + [bar(121)]
        self.assertEqual(ichi.signal(cross), "buy")
        self.assertEqual(ichi.signal(cross[:-1] + [bar(108)]), "hold")

    def test_calendar_rejects_gaps_and_bad_bars_ignores_future(self):
        self.assertEqual(len(self.dates), 79)
        self.assertNotIn("2026-12-25", self.dates)
        poison = frame([bar(15), bar(9999)], [self.day, self.next_day])
        bad = self.panel.copy()
        bad.iloc[12, 1] = float("nan")
        panel = {"A": pd.concat([self.panel, poison]), "B": self.panel.iloc[1:],
                 "C": bad, "D": self.panel, "E": self.panel.iloc[::-1]}
        bars = {t: bar(110) for t in "ABCE"}
        hits, trace = ichi.scan(list(panel), panel, self.day, bars, 1)
        self.assertEqual(trace["evaluated"], ["A"])
        self.assertEqual(trace["missing"], {"B": "incomplete_xnys_window", "C": "invalid_ohlc",
                                             "D": "missing_common_bar", "E": "incomplete_xnys_window"})
        self.assertEqual(hits[0][:2], ("A", "buy"))
        self.assertAlmostEqual(hits[0][2], .10)
        low, thin = ichi.scan(list(panel), panel, self.day, bars, 2)
        self.assertFalse(thin["entries_allowed"])
        self.assertEqual(low, [])
        bars["A"] = bar(80)
        self.assertEqual(ichi.scan(list(panel), panel, self.day, bars, 2)[0][0][:2], ("A", "sell"))

    def test_verified_rename_changes_data_key_but_not_held_symbol(self):
        bars = {"BK": dict(bar(110), verified_price_source_symbol="BNY")}
        hits, trace = ichi.scan(["BK"], {"BNY": self.panel}, self.day, bars, 1)
        self.assertEqual(hits[0][:2], ("BK", "buy"))
        self.assertEqual(trace["evaluated"], ["BK"])
        self.assertEqual(ichi.scan(["BK"], {"BK": self.panel}, self.day, bars, 1)[0], [])

    def test_waiting_book_has_no_past_or_spendable_order(self):
        book = run.new_book(100000.)
        self.assertTrue(ichi.before_first_close(ichi.BOOK, book, "2026-12-29", 100000))
        self.assertFalse(ichi.before_first_close(ichi.BOOK, book, self.day, 100000))
        self.assertFalse(ichi.before_first_close("macd_12_26_9", book, "2026-12-29", 100000))
        self.assertEqual(plan_track("IL-057", book, self.day, "2026-12-29")["status"], "unavailable")
        book["pending"]["AAPL"] = {"side": "buy", "signal_date": "2026-12-29"}
        self.assertFalse(ichi.before_first_close(ichi.BOOK, book, "2026-12-29", 100000))

    def test_full_universe_close_then_observed_open_only(self):
        panel = dict.fromkeys(self.universe, self.panel)
        today = {t: bar(110) for t in self.universe}
        today["MSFT"] = bar(120)
        with patch.object(run, "rank_signals", return_value=({}, {"total": 503})):
            decisions, coverage = run.close_decisions(self.cfg, panel, self.day, today)
        trace = coverage[ichi.BOOK]
        self.assertEqual((trace["eligible"], trace["total"], trace["minimum"]), (503, 503, 453))
        self.assertEqual(decisions[ichi.BOOK][0][:2], ("MSFT", "buy"))
        self.assertEqual([x[0] for x in decisions[ichi.BOOK][1:]], sorted(set(self.universe)-{"MSFT"}))
        state = run.initialize(self.cfg, "2026-12-29", {}, {})
        state["books"][ichi.BOOK] = run.new_book(100000.)
        for b in state["books"].values():
            b["pending"] = {}
        closed, _ = run.settle(self.cfg, state, self.day, "2026-12-29", today)
        frozen = run.freeze(self.cfg, closed, self.day, decisions, coverage, close_bars=today)
        book = frozen["books"][ichi.BOOK]
        self.assertEqual(book["equity"], [{"date": self.day, "nav": 100000.}])
        self.assertEqual(len(book["pending"]), 8)
        self.assertIn("MSFT", book["pending"])
        self.assertFalse(book["positions"])
        self.assertFalse(book["trades"])
        self.assertEqual(analysis_coverage(book, LEDGER, frozen, ichi.BOOK, self.day)["eligible"], 503)
        self.assertEqual(len(analysis_trace(book, LEDGER, frozen, ichi.BOOK)["rows"]), 503)
        # A missed opening cannot be replayed from the next daily high or low.
        missed, _ = run.settle(self.cfg, frozen, self.next_day, self.day, today)
        self.assertEqual(missed["books"][ichi.BOOK]["positions"], {})
        self.assertEqual(missed["books"][ichi.BOOK]["events"][-1]["type"], "missed_forward_open")
        opening = datetime(2026, 12, 31, 14, 30, tzinfo=timezone.utc)
        now = opening + timedelta(minutes=2)
        market = {"session": self.next_day, "previous": self.day, "open": opening,
                  "close": opening + timedelta(hours=6, minutes=30)}
        plan = plan_track("IL-057", book, self.next_day, self.day)
        lock = clock_plan(opening-timedelta(minutes=20), market, {"IL-057": plan}, "c"*40)
        quotes = {t: {"price": 100., "quote_at_utc": (opening+timedelta(minutes=1)).isoformat(),
                      "observed_at_utc": now.isoformat()} for t in book["pending"]}

        def tick(current, prices):
            return settle_classic(lock, now, market, prices, only_slots={"IL-057"},
                                  reader=lambda path: self.cfg if path == CONFIG else current,
                                  frozen=lambda *_: frozen)

        self.assertEqual(tick(frozen, {})[0], {})
        updated, result = tick(frozen, quotes)
        self.assertEqual(result["IL-057"]["fills"], 8)
        bought = updated[LEDGER]["books"][ichi.BOOK]
        self.assertEqual(len(bought["positions"]), 8)
        self.assertGreaterEqual(bought["cash"], 5000-1e-5)
        self.assertAlmostEqual(bought["positions"]["MSFT"]["entry_price"], 100.05)
        self.assertAlmostEqual(bought["positions"]["MSFT"]["stop"], 100.05*.92)
        self.assertAlmostEqual(bought["positions"]["MSFT"]["target"], 100.05*1.15)
        self.assertEqual(tick(updated[LEDGER], quotes)[0], {})
        for name, old in frozen["books"].items():
            if name != ichi.BOOK:
                self.assertEqual(old, updated[LEDGER]["books"][name])
