import copy
import sys
import unittest
import tempfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "weekly_ml"))
from daily import freeze_signal, process_day, ENGINE_VERSION
from paper import digest
import daily
from market_data.snapshot import make_snapshot, write_immutable


class CommonDailyPriceTests(unittest.TestCase):
    DAY = "2026-10-27"

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.root_patch = patch.object(daily, "ROOT", self.root)
        self.root_patch.start()
        self.addCleanup(self.root_patch.stop)
        names = ["AAPL"] + [f"S{i:03d}" for i in range(502)]
        row = {"date": self.DAY, "open": 100., "high": 103., "low": 99.,
               "close": 102., "volume": 500., "dividend": 0., "split": 0.}
        record = make_snapshot(self.DAY, names,
                               {"AAPL": row, "SPY": row, "S000": row},
                               captured_at_utc="2026-10-27T22:00:00+00:00")
        self.path, _ = write_immutable(self.root / "market_data/snapshots", record)
        self.sha = record["sha256"]

    def test_snapshot_recovers_empty_vendor_with_hash_and_requested_symbols_only(self):
        import pandas as pd
        prior = self.path.read_bytes()
        diagnostic = {}
        with patch("yfinance.download", return_value=pd.DataFrame()):
            got = daily.download_bars(["AAPL", "SPY"], self.DAY, diagnostics=diagnostic)
        self.assertEqual(set(got), {"AAPL", "SPY"})
        self.assertEqual(got["AAPL"]["close"], 102.)
        self.assertEqual(diagnostic["hash"], self.sha)
        self.assertEqual(self.path.read_bytes(), prior)

    def test_partial_vendor_keeps_disagreement_and_recovers_other_ticker(self):
        import pandas as pd
        raw = pd.DataFrame({("AAPL", "Open"): [100.], ("AAPL", "Close"): [101.],
                            ("AAPL", "High"): [103.], ("AAPL", "Low"): [99.]},
                           index=pd.DatetimeIndex([self.DAY]))
        info = {}
        with patch("yfinance.download", return_value=raw):
            got = daily.download_bars(["AAPL", "SPY"], self.DAY, diagnostics=info)
        self.assertEqual(got["AAPL"]["close"], 102.)
        self.assertEqual(got["SPY"]["close"], 102.)
        self.assertEqual(info["status"], "common_raw_primary")

    def test_missing_benchmark_outside_snapshot_is_never_substituted(self):
        import pandas as pd
        with patch("yfinance.download", return_value=pd.DataFrame()):
            with self.assertRaisesRegex(ValueError, "RSP"):
                daily.download_bars(["AAPL", "RSP"], self.DAY)

    def test_wrong_session_and_tampering_remain_closed(self):
        import pandas as pd
        with patch("yfinance.download", return_value=pd.DataFrame()):
            with self.assertRaisesRegex(ValueError, "Missing verified common"):
                daily.download_bars(["AAPL"], "2026-10-28")
            self.path.write_text(self.path.read_text().replace(self.sha, "bad"))
            with self.assertRaisesRegex(ValueError, "Missing verified common"):
                daily.download_bars(["AAPL"], self.DAY)

    def test_independent_rsp_bad_batch_retries_exact_raw_bar(self):
        import pandas as pd
        valid = pd.DataFrame({"Open": [200.], "High": [205.], "Low": [198.],
                              "Close": [203.], "Volume": [500.]},
                             index=pd.DatetimeIndex([self.DAY]))
        invalid = valid.copy()
        invalid["Close"] = float("nan")
        original = self.path.read_bytes()
        with patch("yfinance.download", side_effect=[invalid, valid]) as provider:
            info = {}
            got = daily.download_bars(["AAPL", "RSP"], self.DAY, diagnostics=info)
        self.assertEqual(provider.call_count, 2)
        self.assertEqual(got["RSP"]["close"], 203.)
        self.assertEqual(got["AAPL"]["close"], 102.)
        self.assertEqual(info["independent_missing"], [])
        self.assertEqual(self.path.read_bytes(), original)
        self.assertTrue(all(not call.kwargs["auto_adjust"] for call in provider.call_args_list))

    def test_independent_rsp_invalid_retry_remains_missing(self):
        import pandas as pd
        invalid = pd.DataFrame({"Open": [200.], "High": [205.], "Low": [198.],
                                "Close": [float("nan")], "Volume": [500.]},
                               index=pd.DatetimeIndex([self.DAY]))
        with patch("yfinance.download", return_value=invalid) as provider:
            with self.assertRaisesRegex(ValueError, "Barra OHLC fechada ausente: RSP"):
                daily.download_bars(["RSP"], self.DAY)
        self.assertEqual(provider.call_count, 2)

    def test_nan_vendor_open_is_missing_and_uses_verified_bar(self):
        import pandas as pd
        raw = pd.DataFrame({"Open": [float("nan")], "Close": [101.]},
                           index=pd.DatetimeIndex([self.DAY]))
        with patch("yfinance.download", return_value=raw):
            got = daily.download_bars(["AAPL"], self.DAY)
        self.assertEqual(got["AAPL"]["open"], 100.)


class DailyPaperTests(unittest.TestCase):
    def setUp(self):
        self.config = {
            "models": ["lgbm_return"], "currency": "USD",
            "paper_policy": {
                "capital": 100000, "commission": 0.001, "slippage": 0.0005,
                "invest_fraction": 0.95, "max_entry_weight": 0.12,
                "max_positions": 10, "min_predicted_return": 0.005,
                "min_direction_probability": .55,
                "ensemble_min_positive_votes": 3,
                "fractional_shares": True, "share_precision": 6,
                "min_notional": 10
            }
        }

    def signal(self, day="2026-10-09"):
        return {
            "asof": day, "config_hash": digest(self.config),
            "models": {"lgbm_return": {"AAA": {"predicted_return": 0.02}}}
        }

    def first(self):
        state, changed = freeze_signal(self.config, self.signal())
        self.assertTrue(changed)
        self.assertEqual(state["engine"], ENGINE_VERSION)
        self.assertEqual(state["last_session"], "2026-10-09")
        return state

    def monday(self):
        state = self.first()
        return process_day(self.config, state, "2026-10-12",
                           {"AAA": {"open": 100, "close": 105},
                            "SPY": {"open": 700, "close": 705},
                            "RSP": {"open": 200, "close": 203}},
                           previous_session="2026-10-09",
                           week_end=False)[0]

    def test_frozen_signal_does_not_book_historical_open(self):
        state = self.first()
        self.assertEqual(state["strategies"]["lgbm_return"]["trades"], [])
        self.assertFalse(state["strategies"]["lgbm_return"]["positions"])
        self.assertEqual(len(state["strategies"]["lgbm_return"]["pending"]), 1)
        second, changed = freeze_signal(self.config, self.signal(), state)
        self.assertFalse(changed)
        self.assertEqual(second, state)
        with self.assertRaisesRegex(ValueError, "revisada"):
            changed_signal = self.signal()
            changed_signal["models"]["lgbm_return"]["AAA"]["predicted_return"] = 0.03
            freeze_signal(self.config, changed_signal, state)

    def test_open_day_marks_position_and_costs_then_closes_on_friday(self):
        state = self.monday()
        book = state["strategies"]["lgbm_return"]
        self.assertTrue(book["positions"])
        self.assertFalse(book["pending"])
        self.assertEqual(book["equity"][-1]["date"], "2026-10-12")
        self.assertNotEqual(book["nav"], 100000)
        self.assertLess(book["cash"], 100000)
        self.assertEqual(len(book["trades"]), 0)
        for day, prev, close in [
            ("2026-10-13", "2026-10-12", 106),
            ("2026-10-14", "2026-10-13", 104),
            ("2026-10-15", "2026-10-14", 103),
            ("2026-10-16", "2026-10-15", 110)
        ]:
            state, changed = process_day(self.config, state, day,
                       {"AAA": {"open": 103, "close": close},
                        "SPY": {"open": 710, "close": 705},
                        "RSP": {"open": 204, "close": 205}},
                       previous_session=prev,
                       week_end=(day == "2026-10-16"))
            self.assertTrue(changed)
        book = state["strategies"]["lgbm_return"]
        self.assertFalse(book["positions"])
        self.assertAlmostEqual(book["cash"], book["nav"])
        self.assertEqual(len(book["trades"]), 1)
        self.assertEqual(book["trades"][0]["entry_date"], "2026-10-12")
        self.assertEqual(book["trades"][0]["exit_date"], "2026-10-16")
        self.assertEqual(len(book["equity"]), 6)
        self.assertEqual([e["date"] for e in book["equity"][-5:]],
                         ["2026-10-12","2026-10-13","2026-10-14","2026-10-15","2026-10-16"])
        state2, changed = freeze_signal(self.config, self.signal("2026-10-16"), state)
        self.assertTrue(changed)
        self.assertEqual(state2["last_signal_session"], "2026-10-16")
        self.assertEqual(state2["strategies"]["lgbm_return"]["nav"], book["nav"])

    def test_run_publishes_unaffected_books_and_retries_only_paused_book(self):
        quotes = {"SPY": {"open": 700, "close": 705}, "RSP": {"open": 200, "close": 201}}
        state = self.first()
        with tempfile.TemporaryDirectory() as path:
            config, output = Path(path) / "config.json", Path(path) / "ledger.json"
            daily.write(config, self.config)
            daily.write(output, state)
            with patch.object(daily, "live_calendar", return_value=("2026-10-12", "2026-10-09", "2026-10-13", False)), patch.object(
                    daily, "download_bars", side_effect=[quotes, {"AAA": {"open": 100, "close": 105}}]) as download:
                partial = daily.run(config, path, output, "daily")
                books = daily.read(output)["strategies"]
                self.assertEqual(partial["status"], "paper_recorded_partial")
                self.assertEqual(list(partial["paused_books"]), ["lgbm_return"])
                blocked = books["lgbm_return"]
                self.assertEqual(blocked["cash"], state["strategies"]["lgbm_return"]["cash"])
                self.assertEqual(blocked["equity"], state["strategies"]["lgbm_return"]["equity"])
                self.assertEqual(blocked["pending"], state["strategies"]["lgbm_return"]["pending"])
                self.assertEqual(books["benchmark_rsp"]["equity"][-1]["date"], "2026-10-12")
                self.assertEqual(books["benchmark_spy"]["equity"][-1]["date"], "2026-10-12")
                next_day, _ = process_day(self.config, daily.read(output), "2026-10-13",
                                          {**quotes, "AAA": {"open": 100, "close": 105}},
                                          previous_session="2026-10-12", week_end=False)
                missed_open = next_day["strategies"]["lgbm_return"]
                self.assertEqual(missed_open["equity"], blocked["equity"])
                self.assertEqual(missed_open["pending"], blocked["pending"])
                self.assertEqual(missed_open["positions"], {})
                self.assertEqual(daily.run(config, path, output, "daily")["status"], "daily_recorded")
                final = daily.read(output)["strategies"]
                self.assertEqual(final["benchmark_rsp"], books["benchmark_rsp"])
                self.assertEqual(final["benchmark_spy"], books["benchmark_spy"])
                self.assertEqual(download.call_args.args[0], {"AAA"})
                self.assertTrue(final["lgbm_return"]["equity"][-1]["late_recorded_verified_date"])
                self.assertEqual([e["type"] for e in final["lgbm_return"]["events"]],
                                 ["signal_frozen", "weekly_book_paused", "buy"])
                self.assertEqual(daily.run(config, path, output, "daily")["status"], "already_recorded")

    def test_late_marks_do_not_recreate_orders_or_missed_weekly_sales(self):
        state = self.monday()
        peer_prices = {"SPY": {"close": 705}, "RSP": {"close": 201}}
        partial, _ = process_day(self.config, state, "2026-10-13", peer_prices,
                                 previous_session="2026-10-12", week_end=False)
        quotes = {**peer_prices, "AAA": {"close": 108}}
        identity = {"snapshot_sha256": "example"}
        recovered, _ = process_day(self.config, partial, "2026-10-14", quotes,
                                   previous_session="2026-10-13", week_end=False,
                                   historical={"2026-10-13": (quotes, identity)})
        book = recovered["strategies"]["lgbm_return"]
        self.assertEqual(book["positions"], state["strategies"]["lgbm_return"]["positions"])
        self.assertEqual(book["trades"], [])
        self.assertTrue(book["equity"][-2]["late_mark_only"])
        self.assertEqual(book["equity"][-2]["quote_identity"], identity)
        across_week, _ = process_day(self.config, partial, "2026-10-19", quotes,
                                     previous_session="2026-10-16", week_end=False,
                                     historical={"2026-10-16": (quotes, identity)})
        blocked = across_week["strategies"]["lgbm_return"]
        self.assertEqual(blocked["equity"], partial["strategies"]["lgbm_return"]["equity"])
        self.assertEqual(blocked["paused_missing_quotes"]["reason"], "unreconciled_session")

    def test_frozen_friday_signal_can_admit_a_recovered_book_once(self):
        state = self.monday()
        for day, previous in [("2026-10-13", "2026-10-12"), ("2026-10-14", "2026-10-13"),
                              ("2026-10-15", "2026-10-14")]:
            state, _ = process_day(self.config, state, day,
                                   {"AAA": {"close": 102}, "SPY": {"close": 705}, "RSP": {"close": 201}},
                                   previous_session=previous, week_end=False)
        state, _ = process_day(self.config, state, "2026-10-16",
                               {"SPY": {"close": 705}, "RSP": {"close": 201}},
                               previous_session="2026-10-15", week_end=True)
        forecast = self.signal("2026-10-16")
        state, _ = freeze_signal(self.config, forecast, state)
        self.assertEqual(state["strategies"]["lgbm_return"]["last_signal_session"], "2026-10-09")
        self.assertEqual(state["strategies"]["benchmark_spy"]["last_signal_session"], "2026-10-16")
        settled, _ = process_day(self.config, state, "2026-10-16", {"AAA": {"close": 106}},
                                 previous_session="2026-10-15", week_end=True)
        frozen, changed = freeze_signal(self.config, forecast, settled)
        self.assertTrue(changed)
        model = frozen["strategies"]["lgbm_return"]
        self.assertEqual(len(model["trades"]), 1)
        self.assertEqual(model["pending"][0]["signal_date"], "2026-10-16")
        self.assertEqual(frozen["strategies"]["benchmark_spy"], state["strategies"]["benchmark_spy"])
        self.assertEqual(freeze_signal(self.config, forecast, frozen), (frozen, False))

    def test_post_cutover_friday_requires_real_observed_exit(self):
        state = self.monday()
        state["last_session"] = "2026-11-12"
        book = state["strategies"]["lgbm_return"]
        book["equity"][-1]["date"] = "2026-11-12"
        holdings_before = copy.deepcopy(book["positions"])
        cash_before = book["cash"]
        trades_before = copy.deepcopy(book["trades"])
        friday = {"AAA": {"date": "2026-11-13", "open": 101, "high": 111,
                           "low": 100, "close": 110, "dividend": 0, "split": 0}}
        closed, changed = process_day(self.config, state, "2026-11-13", friday,
                                      previous_session="2026-11-12", week_end=True)
        self.assertTrue(changed)
        held = closed["strategies"]["lgbm_return"]
        self.assertEqual(held["positions"], holdings_before)
        self.assertEqual(held["cash"], cash_before)
        self.assertEqual(held["trades"], trades_before)
        self.assertEqual(held["paused_missing_quotes"]["reason"], "unobserved_weekly_exit")
        self.assertEqual(held["paused_missing_quotes"]["missed_exit_sessions"], ["2026-11-13"])
        self.assertNotIn("simulated_week_close",
                         [x.get("execution") for x in held["events"]])
        again, changed = process_day(self.config, closed, "2026-11-13", friday,
                                     previous_session="2026-11-12", week_end=True)
        self.assertFalse(changed)
        self.assertEqual(again, closed)

    def contingency_fixture(self):
        # A future weekly close, not the already reconciled 4-Dec incident.
        state = self.monday()
        day = "2026-12-11"
        state["last_session"] = "2026-12-10"
        state["last_signal_session"] = "2026-12-04"
        for book in state["strategies"].values():
            book["equity"][-1]["date"] = "2026-12-10"
            book["last_signal_session"] = "2026-12-04"
            for pos in book["positions"].values():
                pos.update(entry_date="2026-12-07", signal_date="2026-12-04")
        prices = {t: {"date": day, "open": p, "high": p+1, "low": p-1,
                      "close": p, "volume": 5000, "split": 0, "dividend": 0}
                  for t, p in {"AAA": 110, "SPY": 710, "RSP": 205}.items()}
        source = {"status": "common_raw_primary", "session": day,
                  "hash": "a"*64, "effective_sha256": "b"*64,
                  "view_sha256": "c"*64, "independent_symbols": ["RSP"]}
        return state, day, prices, source

    def test_weekly_contingency_sells_only_at_scheduled_verified_close_with_costs(self):
        state, day, prices, source = self.contingency_fixture()
        original = copy.deepcopy(state)
        before = state["strategies"]["lgbm_return"]
        shares = before["positions"]["AAA"]["shares"]
        price = 110*(1-self.config["paper_policy"]["slippage"])
        fee = shares*price*self.config["paper_policy"]["commission"]
        closed, changed = process_day(self.config, state, day, prices,
                                      previous_session="2026-12-10", week_end=True,
                                      contingency_source=source)
        self.assertTrue(changed)
        self.assertEqual(state, original)
        for book in closed["strategies"].values():
            self.assertFalse(book["positions"])
            self.assertNotIn("paused_missing_quotes", book)
            self.assertEqual(book["equity"][-1]["contingency_exit_count"], 1)
        book = closed["strategies"]["lgbm_return"]
        self.assertAlmostEqual(book["cash"], before["cash"]+shares*price-fee)
        self.assertAlmostEqual(book["nav"], book["cash"])
        trade = book["trades"][-1]
        self.assertEqual(trade["execution"], "simulated_week_close")
        self.assertEqual(trade["exit_date"], day)
        self.assertAlmostEqual(trade["sell_price"], price)
        self.assertAlmostEqual(trade["sell_commission"], fee)
        receipt = trade["contingency"]
        self.assertEqual(receipt["scheduled_session"], day)
        self.assertEqual(receipt["raw_close"], 110)
        self.assertEqual(receipt["bar_sha256"], digest(prices["AAA"]))
        self.assertEqual(receipt["snapshot_sha256"], "a"*64)
        self.assertEqual(receipt["source"], "verified_common_raw_close")
        self.assertEqual(closed["strategies"]["benchmark_rsp"]["trades"][-1]["contingency"]["source"],
                         "independent_exact_raw_close")
        event = next(e for e in book["events"] if e.get("contingency"))
        self.assertEqual(event["signal_date"], "2026-12-04")
        self.assertNotIn("observed_at_utc", event)
        self.assertEqual(process_day(self.config, closed, day, prices,
                                     previous_session="2026-12-10", week_end=True,
                                     contingency_source=source), (closed, False))
        frozen, _ = freeze_signal(self.config, self.signal(day), closed)
        self.assertEqual(frozen["strategies"]["lgbm_return"]["pending"][0]["signal_date"], day)

    def test_weekly_contingency_does_not_replace_observed_fills_or_economic_rejections(self):
        state, day, prices, source = self.contingency_fixture()
        before = state["strategies"]["lgbm_return"]
        # Represent an already settled observed sale, with the proceeds recorded.
        before["positions"] = {}
        before["cash"] = 101000
        before["events"].append({"date": day, "type": "sell", "ticker": "AAA",
                                 "execution": "observed_preclose_paper"})
        before["trades"].append({"ticker": "AAA", "exit_date": day, "execution": "observed_preclose_paper"})
        observed = copy.deepcopy(before["trades"])
        closed, _ = process_day(self.config, state, day, prices,
                                previous_session="2026-12-10", week_end=True, contingency_source=source)
        self.assertEqual(closed["strategies"]["lgbm_return"]["trades"], observed)
        self.assertEqual(closed["strategies"]["lgbm_return"]["nav"], 101000)
        self.assertNotIn("contingency_exit_count", closed["strategies"]["lgbm_return"]["equity"][-1])

    def test_weekly_contingency_refuses_missing_or_wrong_session_data_and_old_positions(self):
        state, day, prices, source = self.contingency_fixture()
        for bad in (None, {**source, "session": "2026-12-10"},
                    {**source, "hash": "not-a-hash"},
                    {**source, "missing": ["AAA"]}):
            closed, _ = process_day(self.config, state, day, prices,
                                    previous_session="2026-12-10", week_end=True, contingency_source=bad)
            self.assertTrue(closed["strategies"]["lgbm_return"]["positions"])
            self.assertNotIn("contingency_exit_count", closed["strategies"]["lgbm_return"]["equity"][-1])
        for bad_bar in ({**prices["AAA"], "date": "2026-12-10"},
                        {**prices["AAA"], "volume": 0},
                        {**prices["AAA"], "split": 2},
                        {**prices["AAA"], "dividend": 1}):
            closed, _ = process_day(self.config, state, day, {**prices, "AAA": bad_bar},
                                    previous_session="2026-12-10", week_end=True, contingency_source=source)
            self.assertTrue(closed["strategies"]["lgbm_return"]["positions"])
        older = copy.deepcopy(state)
        older["strategies"]["lgbm_return"]["positions"]["AAA"]["entry_date"] = "2026-11-30"
        closed, _ = process_day(self.config, older, day, prices,
                                previous_session="2026-12-10", week_end=True, contingency_source=source)
        self.assertTrue(closed["strategies"]["lgbm_return"]["positions"])
        not_due, _ = process_day(self.config, state, day, prices,
                                 previous_session="2026-12-10", week_end=False, contingency_source=source)
        self.assertTrue(not_due["strategies"]["lgbm_return"]["positions"])

    def test_paused_weekly_positions_keep_passive_nav_without_sales(self):
        state = self.monday()
        state["last_session"] = "2026-11-16"
        book = state["strategies"]["lgbm_return"]
        book["equity"][-1]["date"] = "2026-11-16"
        book["paused_missing_quotes"] = {"date": "2026-11-16",
            "reason": "unobserved_weekly_exit", "missing_tickers": [],
            "missed_exit_sessions": ["2026-11-06", "2026-11-13"]}
        before_cash = book["cash"]
        before_positions = copy.deepcopy(book["positions"])
        before_trades = copy.deepcopy(book["trades"])
        prices = {"AAA": {"date": "2026-11-17", "open": 104, "high": 111,
                          "low": 103, "close": 109, "volume": 1000, "dividend": 0, "split": 0}}
        next_day, changed = process_day(self.config, state, "2026-11-17", prices,
                                        previous_session="2026-11-16", week_end=False)
        self.assertTrue(changed)
        kept = next_day["strategies"]["lgbm_return"]
        self.assertEqual(kept["equity"][-1]["date"], "2026-11-17")
        self.assertTrue(kept["equity"][-1]["inactive_no_fills"])
        self.assertEqual(kept["positions"], before_positions)
        self.assertEqual(kept["cash"], before_cash)
        self.assertEqual(kept["trades"], before_trades)
        self.assertEqual(kept["paused_missing_quotes"]["reason"], "unobserved_weekly_exit")
        self.assertEqual(kept["paused_missing_quotes"]["missed_exit_sessions"],
                         ["2026-11-06", "2026-11-13"])
        missing, _ = process_day(self.config, next_day, "2026-11-18", {},
                                 previous_session="2026-11-17", week_end=False)
        self.assertEqual(missing["strategies"]["lgbm_return"], kept)

    def test_idempotence(self):
        state = self.monday()
        again, changed = process_day(self.config, state, "2026-10-12", {},
                        previous_session="2026-10-09",
                        week_end=False)
        self.assertFalse(changed)
        self.assertEqual(again, state)

    def test_paused_exact_dividend_mark_is_atomic_repeatable_and_keeps_missed_exit(self):
        from datetime import datetime, timezone
        state = self.monday()
        state["last_session"] = "2026-12-07"
        for b in state["strategies"].values():
            b["equity"][-1]["date"] = "2026-12-07"
        book = state["strategies"]["lgbm_return"]
        book["equity"][-1]["date"] = "2026-12-04"
        book["paused_missing_quotes"] = {"date": "2026-12-04",
            "reason": "unobserved_weekly_exit", "missing_tickers": [],
            "missed_exit_sessions": ["2026-12-04"]}
        before = copy.deepcopy(state)
        prices = {"AAA": {"date": "2026-12-07", "open": 104., "high": 111.,
            "low": 103., "close": 109., "volume": 1000., "dividend": 1.1, "split": 0.}}
        review = {"ticker": "AAA", "vendor_ex_session": "2026-12-07",
            "kind": "cash_dividend", "currency": "USD", "amount": 1.1,
            "issuer_ex_date": "2026-12-07", "issuer_record_date": "2026-12-07",
            "issuer_payment_date": "2026-12-21", "announced_on": "2026-11-24",
            "verified_on": "2026-12-08", "source_url": "https://issuer.example/dividend"}
        identity = {"snapshot_sha256": "a" * 64, "effective_sha256": "b" * 64}
        with patch.object(daily, "datetime", wraps=datetime) as clock:
            clock.now.return_value = datetime(2026, 12, 8, 11, tzinfo=timezone.utc)
            rejected, changed = process_day(self.config, state, "2026-12-07", prices,
                previous_session="2026-12-04", week_end=False, quote_identity=identity)
            self.assertFalse(changed)
            self.assertEqual(rejected, state)
            result, changed = process_day(self.config, state, "2026-12-07", prices,
                previous_session="2026-12-04", week_end=False, quote_identity=identity,
                corporate_reviews={"reviews": [review]})
        self.assertTrue(changed)
        self.assertEqual(state, before)
        repaired = result["strategies"]["lgbm_return"]
        amount = book["positions"]["AAA"]["shares"] * 1.1
        self.assertAlmostEqual(repaired["cash"], book["cash"] + amount)
        self.assertEqual(repaired["positions"]["AAA"],
                         {**book["positions"]["AAA"], "dividends": amount})
        self.assertEqual(repaired["trades"], book["trades"])
        self.assertEqual(repaired["pending"], [])
        self.assertEqual(repaired["equity"][-1]["date"], "2026-12-07")
        self.assertEqual(repaired["paused_missing_quotes"],
                         {**book["paused_missing_quotes"], "date": "2026-12-07"})
        for name in ("benchmark_spy", "benchmark_rsp"):
            self.assertEqual(result["strategies"][name], state["strategies"][name])
        again, changed = process_day(self.config, result, "2026-12-07", prices,
            previous_session="2026-12-04", week_end=False, quote_identity=identity,
            corporate_reviews={"reviews": [review]})
        self.assertFalse(changed)
        self.assertEqual(again, result)

    def test_daily_run_loads_reviewed_dividend_without_manual_ledger_edit(self):
        from datetime import datetime, timezone
        state = self.monday()
        state["last_session"] = "2026-12-07"
        for b in state["strategies"].values():
            b["equity"][-1]["date"] = "2026-12-07"
        b = state["strategies"]["lgbm_return"]
        b["equity"][-1]["date"] = "2026-12-04"
        b["paused_missing_quotes"] = {"date": "2026-12-04",
            "reason": "unobserved_weekly_exit", "missing_tickers": [],
            "missed_exit_sessions": ["2026-12-04"]}
        review = {"ticker": "AAA", "vendor_ex_session": "2026-12-07",
            "kind": "cash_dividend", "currency": "USD", "amount": 1.1,
            "issuer_ex_date": "2026-12-07", "issuer_record_date": "2026-12-07",
            "issuer_payment_date": "2026-12-21", "announced_on": "2026-11-24",
            "verified_on": "2026-12-08", "source_url": "https://issuer.example/dividend"}
        prices = {"AAA": {"date": "2026-12-07", "open": 104., "high": 111.,
            "low": 103., "close": 109., "volume": 1000., "dividend": 1.1, "split": 0.}}
        def download(_symbols, _day, **kwargs):
            kwargs["diagnostics"].update(hash="a" * 64, effective_sha256="b" * 64)
            return prices
        with tempfile.TemporaryDirectory() as path:
            root = Path(path)
            config, output = root / "config.json", root / "ledger.json"
            daily.write(config, self.config)
            daily.write(output, state)
            daily.write(root / "market_data/corporate_action_reviews.json", {"reviews": [review]})
            with patch.object(daily, "ROOT", root), patch.object(daily, "datetime", wraps=datetime) as clock, \
                    patch.object(daily, "live_calendar", return_value=("2026-12-07", "2026-12-04", "2026-12-08", False)), \
                    patch.object(daily, "download_bars", side_effect=download):
                clock.now.return_value = datetime(2026, 12, 8, 11, tzinfo=timezone.utc)
                first = daily.run(config, path, output, "daily")
                self.assertTrue(first["changed"])
                saved = daily.read(output)
                self.assertEqual(saved["strategies"]["lgbm_return"]["equity"][-1]["date"], "2026-12-07")
                self.assertEqual(first["status"], "paper_recorded_partial", "Missed exit remains paused")
                second = daily.run(config, path, output, "daily")
                self.assertFalse(second["changed"])
                self.assertEqual(daily.read(output), saved)

    def test_refuse_old_signal(self):
        forecast = self.signal("2026-10-02")
        result, changed = freeze_signal(self.config, forecast)
        self.assertIsNone(result)
        self.assertFalse(changed)



    def contingency_fixture(self):
        state, _ = freeze_signal(self.config, self.signal("2026-12-04"))
        prices = {ticker: {"date": "2026-12-07", "open": 100., "high": 105.,
                           "low": 99., "close": 104., "volume": 500.,
                           "dividend": 0., "split": 0.}
                  for ticker in ("AAA", "SPY", "RSP")}
        for name, book in state["strategies"].items():
            daily.fill_pending_at_observed_open(name, book, "2026-12-07", prices,
                self.config["paper_policy"], execution="forward_observed_paper")
        for day, prev in [("2026-12-07", "2026-12-04"),
                          ("2026-12-08", "2026-12-07"),
                          ("2026-12-09", "2026-12-08"),
                          ("2026-12-10", "2026-12-09")]:
            state, _ = process_day(self.config, state, day,
                {k: {**v, "date": day} for k, v in prices.items()},
                previous_session=prev, week_end=False)
        close = {k: {**v, "date": "2026-12-11", "close": 105.}
                 for k, v in prices.items()}
        source = {"status": "common_raw_primary", "session": "2026-12-11",
                  "hash": "a" * 64, "effective_sha256": "b" * 64,
                  "view_sha256": "c" * 64, "independent_symbols": ["RSP"],
                  "missing": [], "independent_missing": []}
        return state, close, source

    def test_contingency_weekly_close_is_auditable_and_idempotent(self):
        state, prices, source = self.contingency_fixture()
        original = copy.deepcopy(state)
        result, changed = process_day(self.config, state, "2026-12-11", prices,
            previous_session="2026-12-10", week_end=True, contingency_source=source)
        self.assertTrue(changed)
        self.assertEqual(state, original)
        for name, book in result["strategies"].items():
            old = state["strategies"][name]
            self.assertFalse(book["positions"])
            self.assertNotIn("paused_missing_quotes", book)
            self.assertEqual(len(book["trades"]), len(old["trades"]) + 1)
            trade = book["trades"][-1]
            pos = old["positions"][trade["ticker"]]
            expected_price = 105. * (1 - self.config["paper_policy"]["slippage"])
            expected_fee = pos["shares"] * expected_price * self.config["paper_policy"]["commission"]
            self.assertAlmostEqual(trade["sell_price"], expected_price)
            self.assertAlmostEqual(trade["sell_commission"], expected_fee)
            self.assertAlmostEqual(book["cash"], old["cash"] + expected_price * pos["shares"] - expected_fee)
            self.assertAlmostEqual(book["nav"], book["cash"])
            self.assertEqual(trade["exit_date"], "2026-12-11")
            self.assertEqual(trade["execution"], "simulated_week_close")
            receipt = trade["contingency"]
            self.assertEqual(receipt["policy"], "weekly_exit_contingency_v1")
            self.assertEqual(receipt["raw_close"], 105.)
            self.assertEqual(receipt["snapshot_sha256"], source["hash"])
            self.assertEqual(receipt["bar_sha256"], digest(prices[trade["ticker"]]))
            sell = [e for e in book["events"] if e["type"] == "sell"][-1]
            self.assertEqual(sell["contingency"], receipt)
            self.assertNotIn("observed_at_utc", sell)
            self.assertEqual(book["equity"][-1]["contingency_exit_count"], 1)
        self.assertEqual(process_day(self.config, result, "2026-12-11", prices,
            previous_session="2026-12-10", week_end=True, contingency_source=source), (result, False))
        frozen, changed = freeze_signal(self.config, self.signal("2026-12-11"), result)
        self.assertTrue(changed)
        self.assertEqual(frozen["strategies"]["lgbm_return"]["pending"][0]["signal_date"], "2026-12-11")

    def test_contingency_rejects_bad_evidence_and_never_replays_past_exit(self):
        state, prices, source = self.contingency_fixture()
        book = state["strategies"]["lgbm_return"]
        for invalid in [None, {**source, "session": "2026-12-10"},
                        {**source, "hash": "bad"}, {**source, "missing": ["AAA"]}]:
            result, _ = process_day(self.config, state, "2026-12-11", prices,
                previous_session="2026-12-10", week_end=True, contingency_source=invalid)
            held = result["strategies"]["lgbm_return"]
            self.assertEqual(held["positions"], book["positions"])
            self.assertEqual(held["trades"], book["trades"])
        for bad in [{"volume": 0.}, {"dividend": 0.25}, {"split": 2.}, {"date": "2026-12-10"}]:
            bad_prices = {**prices, "AAA": {**prices["AAA"], **bad}}
            self.assertIsNone(daily.weekly_close_contingency(book, "2026-12-11",
                bad_prices, source, "2026-12-11T22:30:00Z"))
        stale = copy.deepcopy(book)
        stale["positions"]["AAA"]["entry_date"] = "2026-12-01"
        self.assertIsNone(daily.weekly_close_contingency(stale, "2026-12-11",
            prices, source, "2026-12-11T22:30:00Z"))
        duplicate = copy.deepcopy(book)
        duplicate["events"].append({"date": "2026-12-11", "type": "sell",
            "ticker": "AAA", "execution": "observed_preclose_paper"})
        self.assertIsNone(daily.weekly_close_contingency(duplicate, "2026-12-11",
            prices, source, "2026-12-11T22:30:00Z"))
        paused = copy.deepcopy(book)
        paused["paused_missing_quotes"] = {"date": "2026-12-04", "reason": "unobserved_weekly_exit"}
        self.assertIsNone(daily.weekly_close_contingency(paused, "2026-12-11",
            prices, source, "2026-12-11T22:30:00Z"))

    def test_contingency_retries_missing_close_before_next_open(self):
        state, prices, source = self.contingency_fixture()
        partial, _ = process_day(self.config, state, "2026-12-11",
            {k: v for k, v in prices.items() if k != "AAA"},
            previous_session="2026-12-10", week_end=True, contingency_source=source)
        self.assertEqual(partial["strategies"]["lgbm_return"]["paused_missing_quotes"]["reason"], "missing_ohlc")
        recovered, _ = process_day(self.config, partial, "2026-12-11", prices,
            previous_session="2026-12-10", week_end=True, contingency_source=source)
        self.assertFalse(recovered["strategies"]["lgbm_return"]["positions"])
        self.assertEqual(recovered["strategies"]["benchmark_spy"], partial["strategies"]["benchmark_spy"])
        self.assertEqual(recovered["strategies"]["benchmark_rsp"], partial["strategies"]["benchmark_rsp"])


if __name__ == "__main__":
    unittest.main()
