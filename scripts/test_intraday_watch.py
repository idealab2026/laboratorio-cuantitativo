"""Continuity of the shared clock, with a virtual exchange clock and no network."""
from __future__ import annotations

import copy
import io
import os
import sys
import tempfile
import unittest
from contextlib import ExitStack, redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

import intraday_watch as watch
import operational_clock as op
from clock_guard import checks_slot


class IntradayTests(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        self.root = Path(stack.enter_context(tempfile.TemporaryDirectory()))
        self.output = self.root / "output"
        self.open = datetime(2026, 12, 16, 14, 30, tzinfo=timezone.utc)
        self.market = dict(session="2026-12-16", previous="2026-12-15",
                           open=self.open, close=self.open + timedelta(minutes=390))
        self.now = self.open + timedelta(minutes=4)
        self.times = []
        self.saved = []
        self.evidence = []
        self.limited = False
        self.changed = False
        self.trigger = None
        track = {"status": "recorded", "session": self.market["previous"],
                 "holdings": ["DE"], "orders": []}
        self.lock = op.clock_plan(self.open - timedelta(minutes=30), self.market,
                                  {"IL-044": track}, "a" * 40)
        self.identity = self.lock["lock_sha256"]
        self.report = dict(session=self.market["session"], lock_sha256=self.identity,
                           slots={}, checked_at_utc=op.timestamp(self.now))
        op._write(self.root / watch.LOCK, self.lock)
        op._write(self.root / watch.REPORT, self.report)
        stack.enter_context(patch.dict(os.environ, GITHUB_OUTPUT=str(self.output)))
        stack.enter_context(redirect_stdout(io.StringIO()))
        stack.enter_context(patch.object(watch, "ROOT", self.root))
        stack.enter_context(patch.object(op, "market_window", return_value=self.market))
        stack.enter_context(patch.object(op, "main", side_effect=self.observe))
        stack.enter_context(patch.object(watch, "changed_books", side_effect=lambda: self.changed))
        stack.enter_context(patch.object(watch, "publish", side_effect=self.save))

    def observe(self, args):
        self.assertEqual(args, ["--stage", "observe"])
        self.assertLess(self.now, self.market["close"])
        self.times.append(self.now)
        if self.trigger:
            self.trigger()
        budget = dict(requested_symbols=1, observed_symbols=1, missing_symbols=[])
        if self.limited:
            budget.update(provider_status="rate_limited", observed_symbols=0, missing_symbols=["DE"])
        self.now += timedelta(seconds=12)
        self.report.update(checked_at_utc=op.timestamp(self.now), quote_budget=budget)
        op._write(self.root / watch.REPORT, self.report)
        return 0

    def save(self):
        self.saved.append(self.now)
        self.evidence.extend(op._read(self.root / watch.REPORT)["watch_checks"])
        self.changed = False

    def advance(self, seconds):
        self.assertGreater(seconds, 0)
        self.now += timedelta(seconds=seconds)

    def simulate(self, continuation=None):
        watch.watch(clock=lambda: self.now, sleep=self.advance, continuation=continuation)

    def test_regular_session_handoff_preserves_minute_checks_and_close_window(self):
        self.simulate()
        self.assertEqual(self.output.read_text(), f"continue_lock={self.identity}\n")
        before = len(self.times)
        self.now += timedelta(seconds=34)
        self.simulate(self.identity)
        self.assertGreater(len(self.times), before)
        self.assertEqual([int((t - self.open).total_seconds() // 60) for t in self.times],
                         list(range(5, 390)))
        self.assertLess(len(self.saved), len(self.times) // 3)
        self.assertEqual(self.saved[-1], self.now)
        self.assertEqual([x["started_at_utc"] for x in self.evidence],
                         [op.timestamp(t) for t in self.times])
        self.assertEqual(len([t for t in self.times if t >= self.market["close"] - 5 * watch.MINUTE]), 5)

    def test_short_day_and_late_start_never_extend_past_the_real_close(self):
        self.market["close"] = self.open + 210 * watch.MINUTE
        self.now = self.market["close"] - 6 * watch.MINUTE
        self.simulate()
        self.assertEqual(len(self.times), 6)
        self.assertFalse(self.output.exists())
        self.now = self.market["close"]
        self.simulate()
        self.now = self.open - 3 * watch.MINUTE
        self.simulate()
        self.assertEqual(len(self.times), 6)

    def test_stale_lock_and_wrong_successor_abort_before_reading_prices(self):
        with self.assertRaisesRegex(ValueError, "handoff"):
            self.simulate("b" * 64)
        self.lock["session"] = "2026-12-15"
        op._write(self.root / watch.LOCK, self.lock)
        with self.assertRaisesRegex(ValueError, "hash mismatch"):
            self.simulate()
        self.assertFalse(self.times)

    def test_late_wake_does_not_replay_missing_minutes(self):
        self.now = self.market["close"] - 4 * watch.MINUTE
        watch.watch(clock=lambda: self.now, sleep=lambda seconds: self.advance(seconds + 150))
        self.assertEqual(len(self.times), 1)
        self.assertGreater(self.times[0], self.market["close"] - 2 * watch.MINUTE)

    def test_provider_backoff_never_spins_or_uses_a_previous_quote(self):
        self.now = self.market["close"] - 12 * watch.MINUTE
        self.limited = True
        self.simulate()
        self.assertEqual(len(self.times), 3)
        self.assertGreaterEqual(self.times[1] - self.times[0], 2 * watch.MINUTE)
        self.assertGreaterEqual(self.times[2] - self.times[1], 4 * watch.MINUTE)
        self.assertEqual(len(self.saved), 3)

    @checks_slot("IL-044")
    def test_delayed_genetic_close_gets_one_new_read_and_no_replay(self):
        from forward_genetic_settlement import LEDGER, settle_genetic
        from AGENTE.genetic_invest_agent.forward_portfolio import _new_state
        import forward_genetic_settlement as genetic
        original = _new_state()
        original.update(last_session=self.market["previous"], cash=99000.,
                        equity_history={self.market["previous"]: 100000.},
                        positions={"DE": {"shares": 1., "entry": 650., "sl": 602.84, "tp": 750.}})
        path = self.root / LEDGER
        path.parent.mkdir(parents=True, exist_ok=True)
        op._write(path, original)
        self.report["slots"] = {"IL-044": {"status": "active_no_orders"}}
        start = self.now.replace(second=10)
        self.now = start
        latest = op.timestamp(start.replace(second=0))
        budget = {"requested_symbols": 1, "genetic_quote_minutes": {"DE": latest}}
        self.report["quote_budget"] = budget

        def check():
            return watch.refresh_genetic_minute(self.lock, self.market, self.report,
                                                start, lambda: self.now, self.advance)

        def native(*args):
            return settle_genetic(*args, reader=lambda _: op._read(path), frozen=lambda *_: original)

        def fresh(symbols, now, market, **kwargs):
            self.assertEqual(symbols, {"DE"})
            self.assertEqual(now.second, 38)
            return {"DE": {"price": 601.37, "observed_at_utc": op.timestamp(now),
                           "quote_at_utc": latest}}
        with patch.object(op, "quote_batch", side_effect=fresh) as vendor, \
                patch.object(genetic, "settle_genetic", side_effect=native):
            self.assertFalse(check())  # newest minute already in first pass
            budget["genetic_quote_minutes"]["DE"] = op.timestamp(start.replace(second=0)-watch.MINUTE)
            budget["provider_status"] = "rate_limited"
            self.assertFalse(check())
            del budget["provider_status"]
            budget["requested_symbols"] = op.LIMIT
            self.assertFalse(check())
            budget["requested_symbols"] = 1
            self.assertEqual(check()["fills"], 1)
            self.assertFalse(check())
            vendor.assert_called_once()
        book = op._read(path)
        self.assertEqual(len(book["trades"]), 1)
        self.assertEqual(book["trades"][0]["quote_at_utc"], latest)
        self.assertEqual(book["trades"][0]["reason"], "STOP_OBSERVED")
        self.assertEqual(self.report["slots"]["IL-044"]["fills_count"], 1)
        self.assertTrue(self.report["slots"]["IL-044"]["session_fill_reconciled"])

    @checks_slot("IL-044")
    def test_refresh_never_executes_an_older_minute_or_reopens_pending_orders(self):
        from forward_genetic_settlement import LEDGER, settle_genetic
        from AGENTE.genetic_invest_agent.forward_portfolio import _new_state
        import forward_genetic_settlement as genetic
        path = self.root / LEDGER
        path.parent.mkdir(parents=True, exist_ok=True)
        current = _new_state()
        current.update(last_session=self.market["previous"], positions={"DE": {"shares": 1.}})
        current["pending"]["sells"] = ["DE"]
        op._write(path, current)
        start = self.now
        self.report["quote_budget"] = {"requested_symbols": 1, "genetic_quote_minutes": {"DE": None}}
        def check():
            return watch.refresh_genetic_minute(self.lock, self.market, self.report,
                                                start, lambda: self.now, self.advance)
        with patch.object(op, "quote_batch") as vendor, patch.object(genetic, "settle_genetic") as engine:
            self.assertFalse(check())
            vendor.assert_not_called()
            current["pending"]["sells"] = []
            op._write(path, current)
            vendor.return_value = {"DE": {"price": 601., "quote_at_utc": op.timestamp(start-watch.MINUTE),
                                          "observed_at_utc": op.timestamp(start+timedelta(seconds=38))}}
            self.assertEqual(check()["received"], [])
            engine.assert_not_called()
            self.assertEqual(op._read(path), current)

    @checks_slot("IL-044")
    def test_extra_read_is_skipped_during_closing_window_and_after_late_wake(self):
        from forward_genetic_settlement import LEDGER, settle_genetic
        from AGENTE.genetic_invest_agent.forward_portfolio import _new_state
        path = self.root / LEDGER
        path.parent.mkdir(parents=True, exist_ok=True)
        b = _new_state()
        b.update(last_session=self.market["previous"], positions={"DE": {"shares": 1.}})
        op._write(path, b)
        self.report["quote_budget"] = {"requested_symbols": 1, "genetic_quote_minutes": {"DE": None}}
        with patch.object(op, "quote_batch") as vendor:
            self.now = self.market["close"] - 6 * watch.MINUTE
            self.assertFalse(watch.refresh_genetic_minute(
                self.lock, self.market, self.report, self.now, lambda: self.now, self.advance))
            self.now = self.open + 10 * watch.MINUTE
            self.assertFalse(watch.refresh_genetic_minute(
                self.lock, self.market, self.report, self.now, lambda: self.now,
                lambda delay: self.advance(delay + 60)))
            vendor.assert_not_called()

    @checks_slot("IL-044")
    def test_short_crossing_between_old_polls_is_sold_once_and_published_immediately(self):
        from forward_genetic_settlement import LEDGER, settle_genetic
        from AGENTE.genetic_invest_agent.forward_portfolio import _new_state
        # A fresh lower minute between two higher samples, repeated below
        # the stop and followed by a rebound. No daily low or future data.
        start = self.open + 17 * watch.MINUTE
        self.now = start
        self.market["close"] = start + 9 * watch.MINUTE
        original = _new_state()
        original.update(last_session=self.market["previous"], cash=99000.,
                        equity_history={self.market["previous"]: 100000.},
                        positions={"DE": {"shares": 1., "entry": 650., "sl": 602.84, "tp": 750.}})
        current = copy.deepcopy(original)

        def sample():
            minute = int((self.now - start).total_seconds() // 60)
            price = 602.75 if minute in (4, 5) else 604.
            quoted = self.now - (4 * watch.MINUTE if minute == 2 else timedelta(seconds=10))
            quote = {"price": 601. if minute == 2 else price,
                     "quote_at_utc": op.timestamp(quoted), "observed_at_utc": op.timestamp(self.now)}
            updated, _ = settle_genetic(self.lock, self.now, self.market, {"DE": quote},
                                        reader=lambda path: current, frozen=lambda sha, path: original)
            if updated:
                current.update(updated[LEDGER])
                self.changed = True

        self.trigger = sample
        self.simulate()
        self.assertEqual(len(current["trades"]), 1)
        self.assertEqual(len(self.evidence), 9)
        trade = current["trades"][0]
        self.assertEqual(trade["reason"], "STOP_OBSERVED")
        self.assertEqual(trade["quote_at_utc"], "2026-12-16T14:51:00Z")
        self.assertIn(start + timedelta(minutes=4, seconds=22), self.saved)
        self.assertNotIn("DE", current["positions"])
        self.assertIn("DE", original["positions"])


class ProductionWorkflowTest(unittest.TestCase):
    def test_remote_must_retain_the_pre_rebase_observation(self):
        # If a concurrent writer wins a rebase, a matching local/remote
        # report after that rebase is insufficient evidence of this tick.
        with (tempfile.TemporaryDirectory() as directory,
              patch.object(watch, "ROOT", Path(directory)),
              patch.object(watch, "changed_books", return_value=[]),
              patch("strategy_comparison.publish_state.publish") as push,
              patch.object(watch, "verify_publication"),
              patch.object(watch.subprocess, "check_output", return_value=b"{}"),
              self.assertRaisesRegex(RuntimeError, "differs from observed")):
            op._write(watch.ROOT / watch.REPORT, {"session": "2026-12-16"})
            watch.publish()
        push.assert_called_once()

    def test_no_parallel_writer_and_checkout_of_latest_published_plan(self):
        flow = (ROOT / ".github/workflows/operational-clock.yml").read_text()
        first, second = flow.split("\n  market-close:\n")
        self.assertIn("cancel-in-progress: false", first)
        self.assertIn("steps.intraday.outputs.continue_lock", first)
        self.assertIn("needs: market-clock", second)
        self.assertIn("github.event_name != 'pull_request'", second)
        self.assertIn("needs.market-clock.outputs.continue_lock != ''", second)
        self.assertIn("ref: main", second)
        self.assertIn('--continue-lock "$PLAN_HASH"', second)
        self.assertNotIn("--watch-preclose", first)
