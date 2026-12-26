"""Cross-engine circuit tests. No network, no production writes."""
from datetime import datetime, timedelta, timezone
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import clock_preflight as preflight
from clock_guard import GROUPS, OWNERS, annotate, checks_slot, preflight_blocks
import operational_clock as op


class GuardTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ, {"MIDAS_BLOCKED_SLOTS": "[]"})
        for name in ("stdout", "stderr"):
            stream = patch("sys." + name, new=io.StringIO())
            stream.start()
            self.addCleanup(stream.stop)
        env.start()
        self.addCleanup(env.stop)
        opening = datetime(2026, 12, 28, 14, 30, tzinfo=timezone.utc)
        self.now = opening + timedelta(minutes=4)
        self.market = dict(session="2026-12-28", previous="2026-12-24",
                           open=opening, close=opening + timedelta(hours=6, minutes=30))
        self.tracks = {slot: dict(status="recorded", session="2026-12-24",
                                  holdings=["AAPL"], orders=[]) for slot in op.ACTIVE}
        self.lock = self.prepare({})
        self.report = op.status_report(self.lock, self.now, self.market, {})

    def prepare(self, blocked):
        return op.clock_plan(self.now - timedelta(hours=1), self.market, self.tracks,
                             "d"*40, blocked=blocked)

    def test_inventory_and_failure_scope(self):
        self.assertEqual(OWNERS - set(GROUPS["gs"] + GROUPS["debate"]), set(op.ACTIVE))
        self.assertEqual(len(OWNERS), sum(map(len, GROUPS.values())))

        class Broken(unittest.TestCase):
            @checks_slot("IL-012")
            def test_sold_successor(self):
                raise KeyError("KMB")

            def test_common(self):
                self.fail("common")

        result = Broken("test_sold_successor").run()
        self.assertEqual(preflight.failure_scope(result, "classic"), {"IL-012"})
        result = Broken("test_common").run()
        self.assertEqual(preflight.failure_scope(result, "classic"), set(GROUPS["classic"]))
        with self.assertRaises(ValueError):
            preflight.failure_scope(result, "shared")
        with self.assertRaises(ValueError):
            preflight.failure_scope(unittest.TestResult(), "classic")

    def test_live_exclusion_and_strict_pr(self):
        with tempfile.TemporaryDirectory() as work:
            env = Path(work) / "env"
            config = dict(GITHUB_REPOSITORY="idealab2026/laboratorio-cuantitativo",
                          GITHUB_REF="refs/heads/main", GITHUB_EVENT_NAME="schedule",
                          GITHUB_ENV=str(env), GITHUB_STEP_SUMMARY=str(Path(work) / "summary"))
            def run(group):
                if group == "classic":
                    return {"IL-012"}
                if group == "genetic":
                    raise ImportError("unavailable")
                return set()
            with patch.dict(os.environ, config), patch.object(preflight, "run_checks", side_effect=run):
                self.assertEqual(preflight.main(), 0)
                self.assertEqual((Path(work) / "summary").read_text().splitlines(),
                                 ["MIDAS ha bloqueado por fallo de validación a IL-012, IL-044"])
                os.environ["MIDAS_BLOCKED_SLOTS"] = env.read_text().split("=", 1)[1]
                self.assertEqual(set(preflight_blocks()), {"IL-012", "IL-044"})
                os.environ["GITHUB_EVENT_NAME"] = "pull_request"
                with self.assertRaises(SystemExit):
                    preflight.main()

    def test_strategy_class_and_subtest_are_local_but_shared_checks_still_fail(self):
        @checks_slot("IL-039")
        class BadConfig(unittest.TestCase):
            def test_config(self):
                with self.subTest(field="weights"):
                    self.fail("missing")
        failure = BadConfig("test_config").run()
        self.assertIn("forward_open_il039", preflight.CHECKS["monthly"][1])
        self.assertIn("forward_open_il039", preflight.CHECKS["shared"][0])
        self.assertEqual(preflight.failure_scope(failure, "monthly"), {"IL-039"})

    def test_blocked_lanes_cannot_use_another_books_quote_budget(self):
        self.tracks["IL-011"]["holdings"] = ["MSFT"]
        lock = self.prepare({})
        prior = op.status_report(lock, self.now, self.market, {})
        prior["engine_blocks"] = {"IL-011": "settlement_failed"}
        requested, omitted = op.budgeted_quote_targets(
            lock, prior, limit=1, now=self.now, market=self.market)
        self.assertEqual(requested, {"AAPL"})
        self.assertEqual(omitted, {})
        with patch.dict(os.environ, {"MIDAS_BLOCKED_SLOTS": '["IL-011"]'}):
            self.assertEqual(op.session_blocks(lock, prior), prior["engine_blocks"])
            self.assertEqual(op.budgeted_quote_targets(lock, limit=1), ({"AAPL"}, {}))

    def test_later_block_keeps_debate_receipt(self):
        self.report["debate"] = {"status": "settled_native_paper", "opening": {"fills": 2}}
        later = op.status_report(self.lock, self.now, self.market, {}, self.report)
        annotate(later, {"IL-R002": "settlement_failed"})
        self.assertEqual(later["debate"]["opening"], {"fills": 2})
        self.assertNotIn("engine_block", self.report["debate"])

    def test_shared_preflight_never_falls_through(self):
        with patch.object(preflight, "run_checks", side_effect=RuntimeError("calendar")):
            with self.assertRaisesRegex(RuntimeError, "calendar"):
                preflight.main()
        with patch.dict(os.environ, {"MIDAS_BLOCKED_SLOTS": '["bad"]'}):
            with self.assertRaises(ValueError):
                preflight_blocks()

    def test_block_in_lock_cannot_be_lifted_by_retry_or_handoff(self):
        blocked = {"IL-012": "preflight_failed"}
        lock = self.prepare(blocked)
        self.assertFalse(lock["slots"]["IL-012"]["execution_ready"])
        self.assertTrue(lock["slots"]["IL-013"]["execution_ready"])
        self.assertTrue(op.verify_prepared_lock(lock, self.market))
        report = op.status_report(lock, self.now, self.market, {})
        with patch.object(op, "_settle_engine", return_value={}) as engine:
            op.settle_engines(report, lock, self.now, self.market, {}, None, {})
            self.assertTrue(engine.called)
            self.assertTrue(all("IL-012" not in c.args[1] for c in engine.call_args_list))
            self.assertEqual(report["engine_blocks"], blocked)
            self.assertEqual(report["slots"]["IL-012"]["engine_block"], "preflight_failed")
            lock["engine_blocks"].clear()
            engine.reset_mock()
            with self.assertRaises(ValueError):
                op.settle_engines(report, lock, self.now, self.market, {}, None, {})
            engine.assert_not_called()

    def test_bad_evidence_does_not_commit_or_erase_other_books(self):
        def simulate(group, slots, report, lock, *args):
            if "IL-012" in slots:
                report["slots"]["IL-012"]["fills_count"] = 99
                lock["slots"].clear()
                raise ValueError("unverifiable ledger")
            self.assertTrue(lock["slots"])
            return {slot: {"test": True} for slot in slots}
        with patch.object(op, "_settle_engine", side_effect=simulate):
            changes = op.settle_engines(self.report, self.lock, self.now, self.market, {}, None, {})
        self.assertEqual(set(changes), set(op.ACTIVE)-{"IL-012"})
        self.assertNotIn("fills_count", self.report["slots"]["IL-012"])
        self.assertEqual(self.report["engine_blocks"], {"IL-012": "settlement_failed"})
        self.assertEqual(len(self.lock["slots"]), len(op.ACTIVE))
        later = op.status_report(self.lock, self.now, self.market, {}, self.report)
        with patch.object(op, "_settle_engine", return_value={}) as engine:
            op.settle_engines(later, self.lock, self.now, self.market, {}, self.report, {})
            self.assertTrue(all("IL-012" not in c.args[1] for c in engine.call_args_list))

    def test_duplicate_ownership_remains_a_shared_failure(self):
        with patch.object(op, "_settle_engine", return_value={"duplicate": {}}):
            with self.assertRaisesRegex(ValueError, "same canonical book"):
                op.settle_engines(self.report, self.lock, self.now, self.market, {}, None, {})

    def test_later_block_keeps_previously_verified_fills(self):
        lane = self.report["slots"]["IL-044"]
        lane.update(status="native_forward_settled", fills_count=1, fills=[{"ticker": "DE"}])
        annotate(self.report, {"IL-044": "settlement_failed"})
        self.assertEqual(lane["status"], "native_forward_settled")
        self.assertEqual(lane["fills"], [{"ticker": "DE"}])
        self.assertEqual(lane["engine_block"], "settlement_failed")
