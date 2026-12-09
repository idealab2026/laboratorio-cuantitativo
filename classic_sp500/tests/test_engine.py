import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import run as classic


class SAndP500ClassicTests(unittest.TestCase):
    def setUp(self):
        self.config = classic.market.read(Path(__file__).resolve().parents[1] / "config.json")
        self.symbols = classic.verify_config(self.config)
        self.day = "2026-10-13"
        self.fake = {"buy_hold_equal_weight": [
            ("AAPL", "buy", .05), ("MSFT", "buy", .03)
        ]}
        self.diagnostic = {"eligible": 503, "total": 503, "missing": {}, "ticker_coverage_pct": 100}
        self.book = classic.initialize(self.config, self.day, self.fake, self.diagnostic)

    def common_source(self, day, observations):
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from market_data.snapshot import make_snapshot, write_immutable
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        record = make_snapshot(day, self.symbols, observations,
                               captured_at_utc=day + "T23:00:00+00:00")
        write_immutable(root / "market_data/snapshots", record)
        return patch.object(classic, "ROOT", root)

    def shared_row(self, day, close=102.):
        return {"date": day, "open": 101., "high": 103., "low": 99., "close": close,
                "volume": 500., "dividend": 0., "split": 0.}

    def test_cash_preflight_filters_unfunded_candidates_and_never_uses_receivables(self):
        book = classic.new_book(100000.0)
        book.update(cash=14999.0, receivables={"claim": {"cash": 100000}})
        before = copy.deepcopy(book)
        signals = [("AAPL", "buy", .3), ("MSFT", "buy", .2)]
        pending = classic.funded_orders(self.config, "ema_rsi_fixed", signals, book, "2026-12-08")
        self.assertEqual(pending, {})
        self.assertEqual([x["reason"] for x in book["events"]], ["insufficient_cash_preflight"] * 2)
        self.assertEqual(book["cash"], before["cash"])
        self.assertEqual(book["receivables"], before["receivables"])
        self.assertEqual(book["trades"], [])
        self.assertEqual(book["positions"], {})

    def test_cash_preflight_reserves_once_and_preserves_original_batch_denominator(self):
        book = classic.new_book(100000.0)
        book["cash"] = 20000.0
        # The old 8-candidate batch allocated 11,875 per entry. Removing seven
        # unfunded orders must not raise the surviving budget to 15,000.
        signals = [(chr(65+i), "buy", .9-i*.01) for i in range(8)]
        book["pending"] = classic.funded_orders(self.config, "ema_rsi_fixed", signals,
                                               book, "2026-12-08")
        self.assertEqual(list(book["pending"]), ["A"])
        self.assertEqual(book["pending"]["A"]["cash_preflight"],
                         {"mode": "cash_reserved", "allocation_count": 8, "estimated_budget": 11875.0})
        self.assertEqual(len(book["events"]), 7)
        # Use the actual opening NAV of this synthetic cash+holding book,
        # not the close estimate: original count still determines the cap.
        book["positions"] = {"HELD": {"shares": 800.0, "entry_date": "2026-12-07",
                                     "entry_price": 100.0, "cost": 80000.0,
                                     "stop": None, "target": None, "dividends": 0.0}}
        classic.execute_frozen_open(self.config, "ema_rsi_fixed", book, "2026-12-09",
                                    {"A": {"open": 100.0}, "HELD": {"open": 100.0}})
        self.assertAlmostEqual(book["positions"]["A"]["cost"], 11875.0, places=3)
        self.assertGreaterEqual(book["cash"], 0)

    def test_sale_funding_is_conditional_not_cash_until_observed(self):
        book = classic.new_book(100000.0)
        book["cash"] = 1000.0
        book["positions"] = {"EXIT": {"shares": 990.0, "entry_date": "2026-12-07",
                                     "entry_price": 100.0, "cost": 99000.0,
                                     "stop": None, "target": None, "dividends": 0.0}}
        signals = [("EXIT", "sell", .4), ("AAPL", "buy", .3)]
        pending = classic.funded_orders(self.config, "ema_rsi_fixed", signals, book,
                                        "2026-12-08", close_bars={"EXIT": {"close": 100.0}})
        self.assertEqual(pending["AAPL"]["cash_preflight"]["mode"], "conditional_on_sales")
        missing_sale = copy.deepcopy(book)
        missing_sale["pending"] = copy.deepcopy(pending)
        missing_sale["equity"] = [{"date": "2026-12-08", "nav": 100000.0}]
        classic.execute_frozen_open(self.config, "ema_rsi_fixed", missing_sale, "2026-12-09",
                                    {"AAPL": {"open": 100.0}}, provenance={"AAPL": {}},
                                    allow_missing_orders=True, sizing_nav_override=100000.0)
        self.assertEqual(missing_sale["cash"], 1000.0)
        self.assertNotIn("AAPL", missing_sale["positions"])
        book["pending"] = pending
        classic.execute_frozen_open(self.config, "ema_rsi_fixed", book, "2026-12-09",
                                    {"AAPL": {"open": 100.0}, "EXIT": {"open": 100.0}})
        self.assertIn("AAPL", book["positions"])
        self.assertNotIn("EXIT", book["positions"])
        self.assertGreaterEqual(book["cash"], 0)

    def test_unverified_sale_estimate_does_not_fund_a_new_buy_and_old_decisions_are_unchanged(self):
        book = classic.new_book(100000.0)
        book["cash"] = 0.0
        book["positions"] = {"EXIT": {"shares": 1000.0}}
        signals = [("EXIT", "sell", .2), ("AAPL", "buy", .1)]
        old = classic.funded_orders(self.config, "ema_rsi_fixed", signals, book, "2026-12-07")
        self.assertEqual(set(old), {"EXIT", "AAPL"})
        self.assertEqual(book["events"], [])
        new = classic.funded_orders(self.config, "ema_rsi_fixed", signals, book, "2026-12-08")
        self.assertEqual(set(new), {"EXIT"})
        self.assertEqual(book["events"][-1]["reason"], "insufficient_cash_preflight")

    def test_universe_matches_existing_canonical_503(self):
        self.assertEqual(len(self.symbols), 503)
        self.assertIn("AAPL", self.symbols)
        self.assertIn("BRK-B", self.symbols)
        self.assertEqual(set(self.book["books"]), set(self.config["strategies"]) | {"benchmark_spy"})
        self.assertEqual(self.book["first_session"], self.day)
        self.assertTrue(all(b["trades"] == [] for b in self.book["books"].values()))

    def test_universe_cannot_be_reduced(self):
        c = copy.deepcopy(self.config)
        c["universe_file"] = "paper_demo/universe_eight.csv"
        with self.assertRaises(ValueError):
            classic.verify_config(c)
        c = copy.deepcopy(self.config)
        c["initial_capital"] = 80000
        with self.assertRaises(ValueError):
            classic.verify_config(c)

    def test_next_open_503_equal_weight_benchmark_and_positions(self):
        prices = {"AAPL": {"open": 100, "low": 99, "high": 105, "close": 104},
                  "MSFT": {"open": 200, "low": 200, "high": 203, "close": 202},
                  "SPY": {"open": 400, "low": 398, "high": 406, "close": 405}}
        updated, changed = classic.settle(self.config, self.book, "2026-10-14",
                                          self.day, prices)
        self.assertTrue(changed)
        self.assertIn("AAPL", updated["books"]["buy_hold_equal_weight"]["positions"])
        self.assertIn("MSFT", updated["books"]["buy_hold_equal_weight"]["positions"])
        self.assertIn("SPY", updated["books"]["benchmark_spy"]["positions"])
        self.assertGreater(updated["books"]["buy_hold_equal_weight"]["nav"], 100000)
        self.assertEqual(self.book["last_session"], self.day)
        self.assertEqual(updated["last_session"], "2026-10-14")
        self.assertEqual(len(updated["books"]["macd_12_26_9"]["equity"]), 2)

    def test_missing_buy_bar_stays_unfilled_without_blocking_other_fills(self):
        original = copy.deepcopy(self.book)
        today = {"AAPL": {"open": 100, "high": 105, "low": 99, "close": 103},
                 "SPY": {"open": 400, "high": 405, "low": 399, "close": 404}}
        result, changed = classic.settle(
            self.config, self.book, "2026-10-14", self.day, today)
        self.assertTrue(changed)
        holdings = result["books"]["buy_hold_equal_weight"]
        self.assertIn("AAPL", holdings["positions"])
        self.assertNotIn("MSFT", holdings["positions"])
        self.assertEqual(holdings["pending"], {})
        unfilled = [e for e in holdings["events"]
                    if e["type"] == "unfilled_missing_dated_bar"]
        self.assertEqual([e["ticker"] for e in unfilled], ["MSFT"])
        self.assertEqual(unfilled[0]["date"], "2026-10-14")
        self.assertIn("SPY", result["books"]["benchmark_spy"]["positions"])
        self.assertEqual(original, self.book)
        # A missing buy cannot increase any other weight.
        budget = self.config["initial_capital"] * self.config["execution"]["capital_fraction"] / 503
        self.assertLessEqual(holdings["positions"]["AAPL"]["cost"], budget + 1e-7)

    def test_missing_benchmark_buy_never_fabricates_a_fill(self):
        today = {"AAPL": {"open": 100, "high": 105, "low": 99, "close": 103},
                 "MSFT": {"open": 200, "high": 204, "low": 197, "close": 202}}
        result, changed = classic.settle(
            self.config, self.book, "2026-10-14", self.day, today)
        self.assertTrue(changed)
        benchmark = result["books"]["benchmark_spy"]
        self.assertEqual(benchmark["positions"], {})
        self.assertEqual(benchmark["nav"], 100000)
        self.assertEqual(benchmark["events"][0]["type"], "unfilled_missing_dated_bar")
        self.assertEqual(benchmark["events"][0]["ticker"], "SPY")

    def test_unpriced_equal_weight_quarantines_only_that_book(self):
        invested = self._invested_state_oct16()
        original = copy.deepcopy(invested)
        quotes = {
            "MSFT": {"open": 203, "low": 201, "high": 210, "close": 208},
            "SPY": {"open": 403, "low": 401, "high": 409, "close": 406},
        }
        result, changed = classic.settle(
            self.config, invested, "2026-10-19", "2026-10-16", quotes,
            allow_partial=True)
        self.assertTrue(changed)
        self.assertEqual(invested, original)
        self.assertEqual(result["last_session"], "2026-10-19")
        paused = result["books"]["buy_hold_equal_weight"]
        self.assertEqual(paused["equity"][-1]["date"], "2026-10-16")
        self.assertEqual(paused["nav"], invested["books"]["buy_hold_equal_weight"]["nav"])
        self.assertEqual(paused["cash"], invested["books"]["buy_hold_equal_weight"]["cash"])
        self.assertEqual(paused["pending"], invested["books"]["buy_hold_equal_weight"]["pending"])
        self.assertEqual(paused["paused_missing_quotes"]["missing_tickers"], ["AAPL"])
        self.assertEqual(paused["events"][-1]["type"], "book_quarantined_missing_held_bar")
        benchmark = result["books"]["benchmark_spy"]
        self.assertEqual(benchmark["equity"][-1]["date"], "2026-10-19")
        self.assertGreater(benchmark["nav"], 0)
        self.assertNotIn("paused_missing_quotes", benchmark)
        classic.validate_state(result, self.config)
        frozen = classic.freeze(self.config, result, "2026-10-19", self.fake, self.diagnostic)
        self.assertEqual(frozen["books"]["buy_hold_equal_weight"], paused)

    def test_paused_book_cannot_skip_dates_or_fabricate_recovery(self):
        invested = self._invested_state_oct16()
        only_spy = {"SPY": {"open": 403, "low": 401, "high": 409, "close": 406}}
        paused, _ = classic.settle(
            self.config, invested, "2026-10-19", "2026-10-16", only_spy,
            allow_partial=True)
        # Even if today's quote magically reappears, a missing old session
        # must be reconciled independently before any paper book resumes.
        new_quotes = {
            "AAPL": {"open": 103, "low": 102, "high": 106, "close": 105},
            "MSFT": {"open": 203, "low": 202, "high": 206, "close": 205},
            "SPY": {"open": 406, "low": 404, "high": 409, "close": 407},
        }
        next_day, _ = classic.settle(
            self.config, paused, "2026-10-20", "2026-10-19", new_quotes,
            allow_partial=True)
        self.assertEqual(next_day["books"]["buy_hold_equal_weight"],
                         paused["books"]["buy_hold_equal_weight"])
        self.assertEqual(next_day["books"]["benchmark_spy"]["equity"][-1]["date"],
                         "2026-10-20")
        self.assertEqual(next_day["books"]["buy_hold_equal_weight"]["equity"][-1]["date"],
                         "2026-10-16")
        self.assertEqual(len(next_day["books"]["buy_hold_equal_weight"]["events"]),
                         len(paused["books"]["buy_hold_equal_weight"]["events"]))
        classic.validate_state(next_day, self.config)

    def test_daily_run_isolates_missing_held_mark_and_persists_reason(self):
        from unittest.mock import patch
        from tempfile import TemporaryDirectory
        import json
        invested = self._invested_state_oct16()
        quotes = {"SPY": {"open": 403, "low": 400, "high": 405, "close": 404}}
        with TemporaryDirectory() as td:
            path = Path(td) / "ledger.json"
            path.write_text(json.dumps(invested), encoding="utf-8")
            with (patch.object(classic.market, "calendar",
                               return_value=("2026-10-19", "2026-10-16",
                                             "2026-10-20", False)),
                  patch.object(classic, "fetch_live", return_value=({}, quotes)),
                  patch.object(classic, "rank_signals",
                               return_value=(self.fake, self.diagnostic))):
                result = classic.run(
                    Path(__file__).resolve().parents[1] / "config.json", path)
            self.assertEqual(result["status"], "paper_recorded_partial")
            self.assertEqual(result["paused_books"], ["buy_hold_equal_weight"])
            saved = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(saved["last_session"], "2026-10-19")
            self.assertEqual(saved["books"]["benchmark_spy"]["equity"][-1]["date"],
                             "2026-10-19")
            self.assertEqual(saved["books"]["buy_hold_equal_weight"]["equity"][-1]["date"],
                             "2026-10-16")
            self.assertEqual(saved["coverage"][-1]["paused_books_missing_held_quotes"],
                             {"buy_hold_equal_weight": ["AAPL", "MSFT"]})

    def test_daily_run_does_not_write_if_next_open_passes_during_calculation(self):
        from unittest.mock import patch
        from tempfile import TemporaryDirectory
        import json
        invested = self._invested_state_oct16()
        quotes = {"SPY": {"open": 403, "low": 400, "high": 405, "close": 404}}
        with TemporaryDirectory() as td:
            path = Path(td) / "ledger.json"
            path.write_text(json.dumps(invested), encoding="utf-8")
            original = path.read_bytes()
            with (patch.object(classic.market, "calendar", side_effect=[
                      ("2026-10-19", "2026-10-16", "2026-10-20", False),
                      ValueError("Next session already open")]),
                  patch.object(classic, "fetch_live", return_value=({}, quotes)),
                  patch.object(classic, "rank_signals", return_value=(self.fake, self.diagnostic))):
                with self.assertRaisesRegex(ValueError, "Next session already open"):
                    classic.run(Path(__file__).resolve().parents[1] / "config.json", path)
            self.assertEqual(path.read_bytes(), original)

    def test_invalid_trade_open_excludes_symbol_but_keeps_frozen_denominator(self):
        from unittest.mock import patch
        import pandas as pd
        days = pd.bdate_range("2026-06-01", periods=90)
        day = days[-1].date().isoformat()
        prices = pd.DataFrame({
            "Open": 100.0, "High": 104.0, "Low": 98.0,
            "Close": 102.0, "Volume": 1000000.0,
            "Stock Splits": 0.0, "Dividends": 0.0,
        }, index=days)
        invalid = prices.copy()
        invalid.loc[days[-1], "Open"] = 0.0
        config = copy.deepcopy(self.config)
        # Small synthetic universe, with the production minimum coverage
        # tested separately against the frozen 503 symbol configuration.
        config["execution"]["minimum_eligible_coverage"] = .5
        with (patch.object(classic, "verify_config", return_value=["AAPL", "BAD"]),
              patch.object(classic, "signal", return_value="buy")):
            orders, coverage = classic.rank_signals(
                config, {"AAPL": prices, "BAD": invalid}, day)
        self.assertEqual(coverage["eligible"], 1)
        self.assertEqual(coverage["total"], 2)
        self.assertEqual(coverage["ticker_coverage_pct"], 50.0)
        self.assertEqual(coverage["missing"], {"BAD": "invalid_current_ohlc"})
        for strategy_orders in orders.values():
            self.assertEqual([item[0] for item in strategy_orders], ["AAPL"])
        self.assertIn("BAD", ["AAPL", "BAD"])

    def test_missing_existing_holding_is_still_fatal(self):
        today = {"AAPL": {"open": 100, "high": 105, "low": 99, "close": 103},
                 "MSFT": {"open": 200, "high": 204, "low": 197, "close": 202},
                 "SPY": {"open": 400, "high": 405, "low": 399, "close": 404}}
        invested, _ = classic.settle(
            self.config, self.book, "2026-10-14", self.day, today)
        original = copy.deepcopy(invested)
        with self.assertRaisesRegex(ValueError, "Missing dated bar for held position"):
            classic.settle(self.config, invested, "2026-10-15", "2026-10-14",
                           {"SPY": today["SPY"], "MSFT": today["MSFT"]})
        self.assertEqual(invested, original)

    def test_daily_runner_publishes_explicit_missing_buy_diagnostic(self):
        from unittest.mock import patch
        from tempfile import TemporaryDirectory
        import json
        today = {"AAPL": {"open": 100, "high": 105, "low": 99, "close": 103},
                 "SPY": {"open": 400, "high": 405, "low": 399, "close": 404}}
        with TemporaryDirectory() as td:
            path = Path(td) / "ledger.json"
            path.write_text(json.dumps(self.book), encoding="utf-8")
            with (patch.object(classic.market, "calendar",
                               return_value=("2026-10-14", "2026-10-13",
                                             "2026-10-15", False)),
                  patch.object(classic, "fetch_live", return_value=({}, today)),
                  patch.object(classic, "rank_signals",
                               return_value=(self.fake, self.diagnostic))):
                result = classic.run(
                    Path(__file__).resolve().parents[1] / "config.json", path)
            self.assertEqual(result["status"], "paper_recorded")
            self.assertEqual(result["unfilled_pending_buys_missing_bar"], ["MSFT"])
            persisted = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(persisted["last_session"], "2026-10-14")
            self.assertEqual(persisted["coverage"][-1]
                             ["unfilled_pending_buys_missing_bar"], ["MSFT"])
            self.assertNotIn("MSFT",
                             persisted["books"]["buy_hold_equal_weight"]["positions"])

    def test_no_retroactive_reconstruction(self):
        with self.assertRaisesRegex(ValueError, "Missing market session"):
            classic.settle(self.config, self.book, "2026-10-15", "2026-10-14", {})
        same, changed = classic.settle(self.config, self.book, self.day, "2026-10-12", {})
        self.assertFalse(changed)
        self.assertEqual(same, self.book)

    def test_full_coverage_is_requested_not_faked(self):
        with self.assertRaisesRegex(ValueError, "insufficient dated data"):
            classic.rank_signals(self.config, {}, self.day)
        self.assertEqual(self.book["coverage"][0]["total"], 503)

    def test_sp500_new_diary_differs_from_legacy_book(self):
        legacy = classic.market.read(Path(__file__).resolve().parents[2] / "paper_demo/config.json")
        self.assertEqual(len(legacy["tickers"]), 8)
        self.assertNotEqual(classic.market.digest(legacy), self.book["config_hash"])
        self.assertEqual(self.book["currency"], "USD")


    def test_missing_mandatory_close_uses_shared_source_without_raw_retry(self):
        from unittest.mock import patch
        day = "2026-10-14"
        with self.common_source(day, {"AAPL": self.shared_row(day)}), patch.object(
                classic.market, "_download", return_value={}) as download:
            frames, bars = classic.fetch_live(self.config, day, "2026-10-13", ["AAPL"], required={"AAPL"})
        self.assertEqual(download.call_count, 1)  # Historical signals only.
        self.assertEqual(frames, {})
        self.assertEqual(bars["AAPL"]["close"], 102.)

    def test_issuer_confirmed_rename_only_after_effective_session(self):
        self.assertIsNone(classic.verified_price_symbol("PSKY", "2026-10-05"))
        self.assertEqual(classic.verified_price_symbol("PSKY", "2026-10-06"), "SKYD")
        self.assertEqual(classic.verified_price_symbol("PSKY", "2026-10-19"), "SKYD")
        self.assertIsNone(classic.verified_price_symbol("SPY", "2026-10-19"))

    def test_renamed_held_security_reads_shared_skyd_but_preserves_psky_key(self):
        from unittest.mock import patch
        day = "2026-10-19"
        with self.common_source(day, {"PSKY": self.shared_row(day)}), patch.object(
                classic.market, "_download", return_value={}) as download:
            frames, bars = classic.fetch_live(self.config, day, "2026-10-16", ["PSKY"], required={"PSKY"})
        self.assertEqual(download.call_count, 1)
        self.assertEqual(bars["PSKY"]["verified_price_source_symbol"], "SKYD")
        self.assertNotIn("SKYD", bars)

    def test_renamed_symbol_never_supplies_prior_or_missing_dated_prices(self):
        from unittest.mock import patch
        day = "2026-10-19"
        with self.common_source(day, {"PSKY": self.shared_row("2026-10-16")}), patch.object(
                classic.market, "_download", return_value={}) as download:
            frames, bars = classic.fetch_live(self.config, day, "2026-10-16", ["PSKY"], required={"PSKY"})
        self.assertEqual((frames, bars), ({}, {}))
        self.assertEqual(download.call_count, 1)

    def test_shared_source_never_fabricates_missing_mandatory_close(self):
        from unittest.mock import patch
        day = "2026-10-14"
        with self.common_source(day, {}), patch.object(classic.market, "_download", return_value={}) as download:
            frames, bars = classic.fetch_live(self.config, day, "2026-10-13", ["AAPL"], required={"AAPL"})
        self.assertEqual((frames, bars), ({}, {}))
        self.assertEqual(download.call_count, 1)

    def test_flat_gap_recovery_marks_missing_session_without_backdating_trades(self):
        state = classic.initialize(
            self.config, "2026-10-12", self.fake, self.diagnostic)
        frozen = copy.deepcopy(state)
        resumed, missed, expired = classic.recover_flat_gap(
            self.config, state, "2026-10-14", "2026-10-13",
            self.fake, self.diagnostic)
        self.assertEqual(state, frozen)
        self.assertEqual(missed, ["2026-10-13"])
        self.assertEqual(resumed["missed_sessions"], ["2026-10-13"])
        self.assertGreater(expired, 0)
        self.assertEqual(resumed["last_session"], "2026-10-14")
        for book in resumed["books"].values():
            self.assertEqual(book["positions"], {})
            self.assertEqual(book["trades"], [])
            self.assertEqual(book["nav"], 100000)
            self.assertEqual([v["date"] for v in book["equity"]],
                             ["2026-10-12", "2026-10-14"])
            self.assertEqual(book["events"][-1]["type"], "missed_session_unfilled")
            self.assertTrue(all(order["signal_date"] == "2026-10-14"
                                for order in book["pending"].values()))
        self.assertEqual(
            resumed["books"]["benchmark_spy"]["pending"]["SPY"]["signal_date"],
            "2026-10-14")

    def test_gap_without_minimum_universe_coverage_still_fails_closed(self):
        from unittest.mock import patch
        from tempfile import TemporaryDirectory
        import json
        state = classic.initialize(
            self.config, "2026-10-12", self.fake, self.diagnostic)
        state["books"]["benchmark_spy"]["positions"]["SPY"] = {"shares": 2}
        with TemporaryDirectory() as td:
            path = Path(td) / "ledger.json"
            path.write_text(json.dumps(state), encoding="utf-8")
            with (patch.object(classic.market, "calendar",
                               return_value=("2026-10-14", "2026-10-13",
                                             "2026-10-15", False)),
                  patch.object(classic, "fetch_live", return_value=({}, {}))):
                with self.assertRaisesRegex(
                        ValueError, "S&P500 insufficient dated data"):
                    classic.run(
                        Path(__file__).resolve().parents[1] / "config.json", path)
            self.assertEqual(json.loads(path.read_text(encoding="utf-8")), state)

    def _invested_state_oct16(self):
        orders = self.fake
        base = classic.initialize(self.config, "2026-10-15", orders, self.diagnostic)
        bars = {
            "AAPL": {"open": 100, "low": 99, "high": 104, "close": 101},
            "MSFT": {"open": 200, "low": 198, "high": 205, "close": 203},
            "SPY": {"open": 400, "low": 399, "high": 404, "close": 402},
        }
        state, _ = classic.settle(self.config, base, "2026-10-16", "2026-10-15", bars)
        return classic.freeze(self.config, state, "2026-10-16",
                              orders, self.diagnostic)

    def test_invested_gap_unpriced_holding_quarantines_only_one_book(self):
        from unittest.mock import patch
        from tempfile import TemporaryDirectory
        import json
        initial = self._invested_state_oct16()
        original = copy.deepcopy(initial)
        calls = []
        # Only AAPL is missing; SPY remains verifiably marked each session.
        # No historical AAPL fill or fake NAV is allowed.
        observed = {
            "MSFT": {"open": 204, "low": 203, "high": 210, "close": 208},
            "SPY": {"open": 405, "low": 404, "high": 408, "close": 406},
        }

        def prices(_config, session, previous, symbols, *, required=()):
            calls.append((session, previous))
            self.assertIn("AAPL", required)
            self.assertIn("SPY", required)
            return {}, observed

        def signals(_config, panel, session):
            return self.fake, self.diagnostic

        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "ledger.json"
            path.write_text(json.dumps(initial), encoding="utf-8")
            with (patch.object(classic.market, "calendar",
                               return_value=("2026-10-20", "2026-10-19",
                                             "2026-10-21", False)),
                  patch.object(classic, "fetch_live", side_effect=prices),
                  patch.object(classic, "rank_signals", side_effect=signals)):
                out = classic.run(
                    Path(__file__).resolve().parents[1] / "config.json", path)
            self.assertEqual(out["status"], "dated_paper_sessions_reconciled_partial")
            self.assertEqual(out["late_recorded_sessions"], ["2026-10-19", "2026-10-20"])
            self.assertEqual(out["paused_books"], ["buy_hold_equal_weight"])
            saved = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(saved["last_session"], "2026-10-20")
            self.assertEqual(saved["coverage"][-1]["paused_books_missing_held_quotes"],
                             {"buy_hold_equal_weight": ["AAPL"]})
            paused = saved["books"]["buy_hold_equal_weight"]
            self.assertEqual(paused["equity"][-1]["date"], "2026-10-16")
            self.assertEqual(paused["nav"], original["books"]["buy_hold_equal_weight"]["nav"])
            self.assertEqual(paused["positions"], original["books"]["buy_hold_equal_weight"]["positions"])
            self.assertEqual(paused["pending"], original["books"]["buy_hold_equal_weight"]["pending"])
            self.assertEqual(paused["paused_missing_quotes"]["since"], "2026-10-19")
            self.assertEqual(saved["books"]["benchmark_spy"]["equity"][-1]["date"],
                             "2026-10-20")
            self.assertEqual(calls, [("2026-10-19", "2026-10-16"),
                                     ("2026-10-20", "2026-10-19")])
            classic.validate_state(saved, self.config)
        self.assertEqual(initial, original)

    def test_invested_gap_replays_both_dated_sessions_and_freezes_new_signals(self):
        from unittest.mock import patch
        from tempfile import TemporaryDirectory
        import json
        initial = self._invested_state_oct16()
        self.assertIn("AAPL", initial["books"]["buy_hold_equal_weight"]["positions"])
        original = copy.deepcopy(initial)
        calls = []
        priced = {
            "AAPL": {"open": 102, "low": 101, "high": 106, "close": 104},
            "MSFT": {"open": 204, "low": 203, "high": 210, "close": 208},
            "SPY": {"open": 405, "low": 404, "high": 408, "close": 406},
        }

        def prices(_config, session, previous, symbols, *, required=()):
            calls.append(("prices", session, previous, tuple(sorted(required))))
            self.assertEqual(previous, "2026-10-16" if session == "2026-10-19"
                             else "2026-10-19")
            self.assertTrue({"AAPL", "MSFT", "SPY"} <= set(required))
            return {}, priced

        def signals(_config, panel, session):
            calls.append(("signals", session))
            return self.fake, self.diagnostic

        with TemporaryDirectory() as td:
            path = Path(td) / "ledger.json"
            path.write_text(json.dumps(initial), encoding="utf-8")
            with (patch.object(classic.market, "calendar",
                               return_value=("2026-10-20", "2026-10-19",
                                             "2026-10-21", False)),
                  patch.object(classic, "fetch_live", side_effect=prices),
                  patch.object(classic, "rank_signals", side_effect=signals)):
                out = classic.run(Path(__file__).resolve().parents[1] / "config.json", path)
                self.assertEqual(out["status"], "dated_paper_sessions_reconciled")
                self.assertEqual(out["late_recorded_sessions"],
                                 ["2026-10-19", "2026-10-20"])
                ledger_text = path.read_text(encoding="utf-8")
                repeat = classic.run(Path(__file__).resolve().parents[1] / "config.json", path)
                self.assertEqual(repeat["status"], "already_recorded")
                self.assertEqual(ledger_text, path.read_text(encoding="utf-8"))
        updated = json.loads(ledger_text)
        self.assertEqual(initial, original)
        self.assertEqual(updated["last_session"], "2026-10-20")
        self.assertEqual(
            [point["date"] for point in updated["books"]["benchmark_spy"]["equity"]],
            ["2026-10-15", "2026-10-16", "2026-10-19", "2026-10-20"])
        self.assertEqual(updated["late_recorded_sessions"], ["2026-10-19", "2026-10-20"])
        self.assertTrue(all(x.get("late_recorded_verified_date")
                            for x in updated["coverage"][-2:]))
        self.assertEqual([x[:2] for x in calls],
                         [("prices", "2026-10-19"), ("signals", "2026-10-19"),
                          ("prices", "2026-10-20"), ("signals", "2026-10-20")])

    def test_invested_gap_is_atomic_if_second_day_has_insufficient_coverage(self):
        from unittest.mock import patch
        from tempfile import TemporaryDirectory
        import json
        state = self._invested_state_oct16()
        bars = {
            "AAPL": {"open": 102, "low": 101, "high": 106, "close": 104},
            "MSFT": {"open": 204, "low": 203, "high": 210, "close": 208},
            "SPY": {"open": 405, "low": 404, "high": 408, "close": 406},
        }

        def prices(_config, session, previous, symbols, *, required=()):
            return {}, bars if session == "2026-10-19" else {"SPY": bars["SPY"]}

        def signals(_config, panel, session):
            if session == "2026-10-20":
                # A full-universe vendor outage remains a real failure:
                # NEVER write even the first day's tentative settlement.
                raise ValueError("S&P500 insufficient dated data 0/503")
            return self.fake, self.diagnostic

        with TemporaryDirectory() as td:
            path = Path(td) / "ledger.json"
            path.write_text(json.dumps(state), encoding="utf-8")
            before = path.read_bytes()
            with (patch.object(classic.market, "calendar",
                               return_value=("2026-10-20", "2026-10-19",
                                             "2026-10-21", False)),
                  patch.object(classic, "fetch_live", side_effect=prices),
                  patch.object(classic, "rank_signals", side_effect=signals)):
                with self.assertRaisesRegex(ValueError, "insufficient dated data"):
                    classic.run(
                        Path(__file__).resolve().parents[1] / "config.json", path)
            self.assertEqual(path.read_bytes(), before)

    def test_invested_gap_older_than_three_sessions_requires_review(self):
        state = self._invested_state_oct16()
        with self.assertRaisesRegex(ValueError, "bounded reconciliation"):
            classic.market_sessions_after(
                state["last_session"], "2026-10-23", "2026-10-22")

    def test_daily_run_recovers_cash_only_gap_then_is_idempotent(self):
        from unittest.mock import patch
        from tempfile import TemporaryDirectory
        import json
        state = classic.initialize(
            self.config, "2026-10-12", self.fake, self.diagnostic)
        with TemporaryDirectory() as td:
            path = Path(td) / "ledger.json"
            path.write_text(json.dumps(state), encoding="utf-8")
            with (patch.object(classic.market, "calendar",
                               return_value=("2026-10-14", "2026-10-13",
                                             "2026-10-15", False)),
                  patch.object(classic, "fetch_live", return_value=({}, {})) as fetch,
                  patch.object(classic, "rank_signals",
                               return_value=(self.fake, self.diagnostic))):
                outcome = classic.run(
                    Path(__file__).resolve().parents[1] / "config.json", path)
                self.assertEqual(outcome["status"], "flat_gap_recovered_no_backfill")
                self.assertEqual(outcome["missed_sessions"], ["2026-10-13"])
                self.assertEqual(fetch.call_args.kwargs["required"], set())
                unchanged = path.read_text(encoding="utf-8")
                second = classic.run(
                    Path(__file__).resolve().parents[1] / "config.json", path)
                self.assertEqual(second["status"], "already_recorded")
                self.assertEqual(path.read_text(encoding="utf-8"), unchanged)

    def test_code_push_never_runs_historical_market_open_fills(self):
        workflow = (Path(__file__).resolve().parents[2]
                    / ".github/workflows/classic_sp500.yml").read_text()
        self.assertIn(
            "if: github.event_name == 'schedule' || github.event_name == 'workflow_dispatch'",
            workflow)
        self.assertNotIn("if: github.event_name != 'pull_request'", workflow)
        self.assertIn("Record schedule health", workflow)
        self.assertIn("github.event_name == 'schedule'", workflow)

    def test_non_held_missing_symbols_are_not_individually_refetched(self):
        from unittest.mock import patch
        with self.common_source("2026-10-14", {}), patch.object(classic.market, "_download", return_value={}) as download:
            frames, bars = classic.fetch_live(
                self.config, "2026-10-14", "2026-10-13", ["AAPL"], required=set())
        self.assertEqual((frames, bars), ({}, {}))
        self.assertEqual(download.call_count, 1)



    def test_same_cycle_passive_close_recovery_never_supplies_a_tradable_bar(self):
        from unittest.mock import patch
        from tempfile import TemporaryDirectory
        import json
        prices={"AAPL":{"open":100.,"high":103.,"low":99.,"close":101.},
                "MSFT":{"open":100.,"high":103.,"low":99.,"close":101.},
                "SPY":{"open":400.,"high":405.,"low":399.,"close":402.}}
        state,_=classic.settle(self.config,self.book,"2026-10-14",self.day,prices)
        old=copy.deepcopy(state["books"]["buy_hold_equal_weight"])
        full={"SPY":prices["SPY"]}
        closes={**full,"AAPL":{"date":"2026-10-15","close":102.,"dividend":0.,"split":0.,"price_scope":"passive_close_only"},
                "MSFT":{"date":"2026-10-15","close":103.,"dividend":0.,"split":0.,"price_scope":"passive_close_only"}}
        with TemporaryDirectory() as folder:
            root=Path(folder);path=root/"ledger.json";path.write_text(json.dumps(state))
            (root/"market_data/snapshots/XNYS/2026-10-15.closes").mkdir(parents=True)
            (root/"market_data/corporate_action_reviews.json").write_text("{}")
            with (patch.object(classic,"ROOT",root),
                  patch.object(classic.market,"calendar",return_value=("2026-10-15","2026-10-14","2026-10-16",False)),
                  patch.object(classic,"fetch_live",return_value=({},full)),
                  patch.object(classic,"rank_signals",return_value=({},self.diagnostic)),
                  patch("market_data.close_marks.passive_marks",return_value=(closes,{"snapshot_sha256":"a"*64,"effective_sha256":"b"*64,"closing_mark_hashes":["c"*64]}))):
                result=classic.run(Path(__file__).resolve().parents[1]/"config.json",path)
            got=json.loads(path.read_text())["books"]["buy_hold_equal_weight"]
            self.assertNotIn("buy_hold_equal_weight",result["paused_books"])
            self.assertEqual(got["equity"][-1]["date"],"2026-10-15")
            self.assertEqual(got["positions"],old["positions"])
            self.assertEqual(got["cash"],old["cash"])
            self.assertEqual(got["trades"],old["trades"])
            self.assertEqual(got["equity"][:-1],old["equity"])


class SingleSessionRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.config = classic.market.read(Path(__file__).resolve().parents[1] / "config.json")
        self.coverage = {"eligible": 503, "total": 503, "missing": {}}
        self.identity = {"snapshot_sha256": "a" * 64, "effective_sha256": "b" * 64}
        self.normal = classic.initialize(self.config, "2026-10-13", {}, self.coverage)
        for book in self.normal["books"].values():
            book["pending"] = {}
        b = self.normal["books"]["macd_12_26_9"]
        b.update(cash=1000., nav=1100.)
        b["positions"] = {"AAA": {"shares": 1., "cost": 100., "entry_price": 100.,
            "entry_date": "2026-10-13", "dividends": 0., "stop": 90., "target": 120.}}
        b["pending"] = {"BBB": {"side": "buy", "signal_date": "2026-10-13"}}
        b["equity"][-1]["nav"] = 1100.
        self.state = copy.deepcopy(self.normal)
        self.state["last_session"] = "2026-10-14"
        for name, book in self.state["books"].items():
            if name == "macd_12_26_9":
                book["paused_missing_quotes"] = {"since": "2026-10-14",
                    "last_valued_session": "2026-10-13", "missing_tickers": ["AAA"]}
            else:
                book["equity"].append({"date": "2026-10-14", "nav": book["cash"]})
        self.bars = {"AAA": {"open": 100., "high": 125., "low": 89., "close": 105.},
                     "BBB": {"open": 50., "high": 52., "low": 49., "close": 51.}}
        self.decisions = {"macd_12_26_9": [("CCC", "buy", .1)]}

    def recover(self):
        return classic.recover_one_session_books(self.config, self.state, "2026-10-14",
            "2026-10-13", self.bars, self.decisions, self.coverage,
            quote_identity=self.identity, recorded_at="2026-10-15T08:00:00Z")

    def test_exact_same_execution_as_original_and_late_disclosure(self):
        before = copy.deepcopy(self.state)
        expected, _ = classic.settle(self.config, self.normal, "2026-10-14", "2026-10-13", self.bars)
        expected = classic.freeze(self.config, expected, "2026-10-14", self.decisions, self.coverage)
        result, recovered, blocked = self.recover()
        self.assertEqual(recovered, ["macd_12_26_9"])
        self.assertEqual(blocked, {})
        b, e = result["books"]["macd_12_26_9"], expected["books"]["macd_12_26_9"]
        for field in ("cash", "nav", "positions", "pending"):
            self.assertEqual(b[field], e[field])
        self.assertEqual(b["trades"][0]["reason"], "stop")
        self.assertEqual(b["trades"][0]["proceeds"], e["trades"][0]["proceeds"])
        self.assertTrue(b["trades"][0]["late_recorded_verified_date"])
        self.assertEqual(b["equity"][-1]["quote_identity"], self.identity)
        self.assertEqual(b["equity"][0], before["books"]["macd_12_26_9"]["equity"][0])
        for name in result["books"]:
            if name != "macd_12_26_9":
                self.assertEqual(result["books"][name], before["books"][name])
        self.assertEqual(before, self.state)
        twice, recovered, _ = classic.recover_one_session_books(self.config, result,
            "2026-10-14", "2026-10-13", self.bars, self.decisions, self.coverage,
            quote_identity=self.identity, recorded_at="later")
        self.assertEqual(result, twice)
        self.assertEqual(recovered, [])

    def test_missing_held_or_pending_buy_never_partially_writes(self):
        for ticker in ("AAA", "BBB"):
            bars = self.bars.copy()
            del self.bars[ticker]
            result, recovered, blocked = self.recover()
            self.assertEqual(result, self.state)
            self.assertEqual(recovered, [])
            self.assertEqual(blocked["macd_12_26_9"], "missing_exact_common_bar")
            self.bars = bars

    def test_corporate_action_or_invalid_ohlc_stays_quarantined(self):
        for key, value in [("dividend", .1), ("split", 2), ("close", float("nan")), ("high", 80)]:
            before = self.bars["AAA"].copy()
            self.bars["AAA"][key] = value
            result, recovered, blocked = self.recover()
            self.assertEqual(result, self.state)
            self.assertEqual(recovered, [])
            self.assertTrue(blocked)
            self.bars["AAA"] = before

    def test_stale_orders_and_multi_session_gaps_are_never_replayed(self):
        b = self.state["books"]["macd_12_26_9"]
        b["pending"]["BBB"]["signal_date"] = "2026-10-12"
        result, recovered, blocked = self.recover()
        self.assertEqual(result, self.state)
        self.assertEqual(recovered, [])
        self.assertIn("pending_order", blocked["macd_12_26_9"])
        b["pending"] = {}
        b["equity"][-1]["date"] = "2026-10-12"
        b["paused_missing_quotes"]["last_valued_session"] = "2026-10-12"
        result, recovered, blocked = self.recover()
        self.assertEqual(result, self.state)
        self.assertEqual(recovered, [])
        self.assertIn("multi_session", blocked["macd_12_26_9"])

    def test_missing_source_identity_or_insufficient_universe_fails(self):
        self.identity = {}
        with self.assertRaisesRegex(ValueError, "quote identity"):
            self.recover()
        self.identity = {"snapshot_sha256": "a", "effective_sha256": "b"}
        self.coverage["eligible"] = 1
        with self.assertRaisesRegex(ValueError, "signal coverage"):
            self.recover()




if __name__ == "__main__":
    unittest.main()
