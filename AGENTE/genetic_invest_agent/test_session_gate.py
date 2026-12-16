import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from datetime import datetime, timezone
from session_gate import signal_download_end, session_due, automatic_plan, ensure_signal_window, resume_outage
from forward_portfolio import _new_state


class SessionGateTests(unittest.TestCase):
    def test_signal_scan_includes_eligible_close_on_both_sides_of_utc_midnight(self):
        day = "2026-12-11"
        for clock in (datetime(2026, 12, 11, 23, 8, tzinfo=timezone.utc),
                      datetime(2026, 12, 12, 0, 7, tzinfo=timezone.utc)):
            self.assertEqual(signal_download_end(day, now=clock), "2026-12-12")
        self.assertEqual(signal_download_end(day, now=datetime(2026, 12, 13, tzinfo=timezone.utc)), "2026-12-13")
        with self.assertRaises(ValueError):
            signal_download_end("2026-12-14", now=clock)

    def test_common_source_requires_spy_and_rejects_future_captures(self):
        from session_gate import common_quotes
        day = "2026-12-15"
        record = {"bars": {}, "last_captured_at_utc": "2099-12-15T23:00:00Z"}
        with patch("market_data.revisions.load_effective", return_value=record):
            with self.assertRaisesRegex(ValueError, "Missing SPY"):
                common_quotes(Path("."), day)
            record["bars"]["SPY"] = {}
            with self.assertRaisesRegex(ValueError, "future"):
                common_quotes(Path("."), day)

    def test_existing_session_skips_even_after_open(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "diary.json"
            state = _new_state()
            state.update(last_session="2026-10-28", equity_history={"2026-10-28": 100000})
            path.write_text(json.dumps(state))
            check = Mock(side_effect=RuntimeError("late"))
            self.assertFalse(session_due(path, "2026-10-28", check))
            check.assert_not_called()
            with self.assertRaisesRegex(RuntimeError, "late"):
                session_due(path, "2026-10-29", check)

    def test_missing_diary_never_restarts(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(RuntimeError, "missing"):
                session_due(Path(directory) / "absent.json", "2026-10-29")

    def test_calendar_rejects_missed_sessions_before_training(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "diary.json"
            state = _new_state()
            state.update(last_session="2026-11-30", equity_history={"2026-11-30": 100000})
            path.write_text(json.dumps(state))
            self.assertTrue(session_due(path, "2026-12-01", Mock()))
            with self.assertRaisesRegex(RuntimeError, "Missed or invalid"):
                session_due(path, "2026-12-02", Mock())
            self.assertEqual(json.loads(path.read_text()), state)

    def test_calendar_accepts_weekends_and_rejects_non_session_dates(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "diary.json"
            state = _new_state()
            state.update(last_session="2026-11-27", equity_history={"2026-11-27": 100000})
            path.write_text(json.dumps(state))
            self.assertTrue(session_due(path, "2026-11-30", Mock()))
            with self.assertRaisesRegex(RuntimeError, "Missed or invalid"):
                session_due(path, "2026-11-29", Mock())

    def test_late_schedule_recovers_instead_of_starting_expensive_training(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "diary.json"
            state = _new_state()
            state.update(last_session="2026-12-08", equity_history={"2026-12-08": 100000})
            path.write_text(json.dumps(state))
            early = datetime(2026, 12, 10, 3, 7, tzinfo=timezone.utc)
            short = datetime(2026, 12, 10, 11, 0, tzinfo=timezone.utc)
            late = datetime(2026, 12, 10, 14, 2, tzinfo=timezone.utc)
            self.assertTrue(automatic_plan(path, root=root, now=early)["due"])
            self.assertEqual(automatic_plan(path, root=root, now=short)["reason"],
                             "insufficient_training_runway")
            plan = automatic_plan(path, root=root, now=late)
            self.assertEqual(plan, {"due": False, "recover": True,
                             "session": "2026-12-09", "reason": "signal_window_closed"})
            self.assertEqual(json.loads(path.read_text()), state)

    def test_frozen_plan_blocks_even_an_early_training_run(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            lock = root / "forward_open_state/global-lock.json"
            lock.parent.mkdir()
            lock.write_text(json.dumps({"session": "2026-12-10"}))
            with self.assertRaisesRegex(RuntimeError, "already frozen"):
                ensure_signal_window("2026-12-09", root=root,
                    now=datetime(2026, 12, 10, 3, 7, tzinfo=timezone.utc))

    def test_recovery_with_observed_fills_marks_inventory_without_new_signals(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path = root / "diary.json"
            (root / "market_data").mkdir()
            (root / "market_data/corporate_action_reviews.json").write_text("{}")
            state = _new_state()
            state.update(last_session="2026-12-08", equity_history={"2026-12-08": 100000},
                         cash=99000, positions={"ABC":{"shares":10,"entry":100,"entry_date":"2026-12-09",
                                                       "sl":80,"tp":120}},
                         trades=[{"session":"2026-12-09","ticker":"ABC","execution":"forward_observed_paper"}])
            path.write_text(json.dumps(state))
            identity={"session":"2026-12-09","snapshot_sha256":"a"*64,"effective_sha256":"a"*64}
            bars={"ABC":{"Open":100,"High":105,"Low":99,"Close":102,"Dividends":0,"Stock Splits":0}}
            stamp=datetime(2026,12,10,14,2,tzinfo=timezone.utc)
            with patch("session_gate.common_quotes",return_value=(bars,identity)):
                resume_outage(path,root=root,write=True,now=stamp)
            recovered=json.loads(path.read_text())
            self.assertEqual(recovered["trades"],state["trades"])
            self.assertEqual(recovered["positions"],state["positions"])
            self.assertEqual(recovered["equity_history"]["2026-12-09"],100020)
            self.assertEqual(recovered["pending"],{"buys":{},"sells":[]})
            self.assertEqual(recovered["equity_provenance"]["2026-12-09"]["trades_executed"],1)
            self.assertNotIn("2026-12-09",recovered.get("inactive_sessions",[]))


class RecoveredSignalRetryTest(unittest.TestCase):
    def fixture(self, root):
        state = _new_state()
        identity = {"session": "2026-12-11", "snapshot_sha256": "a" * 64,
                    "effective_sha256": "b" * 64}
        state.update(last_session="2026-12-11", equity_history={"2026-12-11": 100000},
                     equity_provenance={"2026-12-11": {
                         "kind": "observed_forward_mark_no_new_signals",
                         "quote_identity": identity}})
        path = root / "diary.json"
        path.write_text(json.dumps(state))
        return path, state, identity

    def test_failed_signal_without_fills_can_retry_once_and_only_for_its_next_open(self):
        from session_gate import freeze_recovered_close_signals
        day = "2026-12-15"
        identity = {"session": day, "snapshot_sha256": "a" * 64, "effective_sha256": "b" * 64}
        stamp = datetime(2026, 12, 15, 23, 28, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "market_data").mkdir()
            (root / "market_data/corporate_action_reviews.json").write_text("{}")
            path = root / "diary.json"
            before = _new_state()
            before.update(last_session="2026-12-14", equity_history={"2026-12-14": 100000.})
            path.write_text(json.dumps(before))
            with patch("session_gate.common_quotes", return_value=({}, identity)):
                resume_outage(path, root=root, write=True, now=stamp, failed_signal_session=day)
                marked = json.loads(path.read_text())
                plan = automatic_plan(path, root=root, now=stamp)
                self.assertTrue(plan["due"] and plan["retry_recovered_signal"])
                self.assertFalse(automatic_plan(path, root=root,
                    now=datetime(2026, 12, 16, 11, tzinfo=timezone.utc))["due"])
                lock = root / "forward_open_state/global-lock.json"
                lock.parent.mkdir()
                lock.write_text(json.dumps({"session": "2026-12-16"}))
                with self.assertRaisesRegex(RuntimeError, "already frozen"):
                    freeze_recovered_close_signals(path, day, {}, [], root=root, now=stamp)
                lock.unlink()
                with patch("session_gate.common_quotes", return_value=({}, {})):
                    with self.assertRaisesRegex(ValueError, "identity changed"):
                        freeze_recovered_close_signals(path, day, {}, [], root=root, now=stamp)
                self.assertEqual(json.loads(path.read_text()), marked)
                done = freeze_recovered_close_signals(path, day, {}, [], root=root, now=stamp)
                self.assertEqual(done["recovered_signal_receipts"][day]["target_session"], "2026-12-16")
                self.assertEqual({k:v for k,v in done.items() if k != "recovered_signal_receipts"}, marked)
                self.assertFalse(automatic_plan(path, root=root, now=stamp)["due"])

    def test_manual_different_day_and_multi_session_marks_do_not_retry(self):
        stamp = datetime(2026, 12, 15, 23, 28, tzinfo=timezone.utc)
        for previous, failed in (("2026-12-14", None), ("2026-12-14", "2026-12-14"),
                                 ("2026-12-11", "2026-12-15")):
            with self.subTest(previous=previous, failed=failed), tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / "market_data").mkdir()
                (root / "market_data/corporate_action_reviews.json").write_text("{}")
                path = root / "diary.json"
                state = _new_state()
                state.update(last_session=previous, equity_history={previous: 100000.})
                path.write_text(json.dumps(state))
                def quotes(root, day):
                    return {}, {"session": day, "snapshot_sha256": "a"*64, "effective_sha256": "b"*64}
                with patch("session_gate.common_quotes", side_effect=quotes):
                    resume_outage(path, root=root, write=True, now=stamp, failed_signal_session=failed)
                self.assertFalse(automatic_plan(path, root=root, now=stamp)["due"])

    def test_only_documented_recovered_close_retries_before_future_signal_deadline(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path, state, identity = self.fixture(root)
            now = datetime(2026, 12, 12, 10, 0, tzinfo=timezone.utc)
            plan = automatic_plan(path, root=root, now=now)
            self.assertTrue(plan["due"])
            self.assertTrue(plan["retry_recovered_signal"])
            self.assertFalse(plan["recover"])
            self.assertEqual(plan["session"], "2026-12-11")
            self.assertFalse(automatic_plan(path, root=root,
                now=datetime(2026, 12, 14, 11, 0, tzinfo=timezone.utc))["due"])
            lock = root / "forward_open_state/global-lock.json"
            lock.parent.mkdir(); lock.write_text(json.dumps({"session": "2026-12-14"}))
            self.assertFalse(automatic_plan(path, root=root, now=now)["due"])
            lock.unlink()
            for change in [{"pending": {"buys": {"ABC": {}}, "sells": []}},
                           {"recovered_signal_receipts": {"2026-12-11": {}}},
                           {"equity_provenance": {}}]:
                path.write_text(json.dumps({**state, **change}))
                self.assertFalse(automatic_plan(path, root=root, now=now)["due"])

    def test_freezing_retry_preserves_every_accounting_field_and_rejects_replay(self):
        from session_gate import freeze_recovered_close_signals
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path, original, identity = self.fixture(root)
            now = datetime(2026, 12, 12, 10, 0, tzinfo=timezone.utc)
            with patch("session_gate.common_quotes", return_value=({}, identity)):
                updated = freeze_recovered_close_signals(path, "2026-12-11",
                    {"ABC": .15}, [], .1, .2, root=root, now=now)
            self.assertEqual(updated["pending"]["buys"]["ABC"]["weight"], .15)
            self.assertEqual(updated["recovered_signal_receipts"]["2026-12-11"]["target_session"],
                             "2026-12-14")
            self.assertEqual({k:v for k,v in updated.items()
                              if k not in ("pending", "recovered_signal_receipts")},
                             {k:v for k,v in original.items() if k != "pending"})
            with self.assertRaisesRegex(ValueError, "not eligible"):
                freeze_recovered_close_signals(path, "2026-12-11", {}, [], root=root, now=now)

    def test_retry_rejects_changed_source_without_writing(self):
        from session_gate import freeze_recovered_close_signals
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            path, original, identity = self.fixture(root)
            with patch("session_gate.common_quotes", return_value=({}, {})):
                with self.assertRaisesRegex(ValueError, "identity changed"):
                    freeze_recovered_close_signals(path, "2026-12-11", {}, [], root=root,
                        now=datetime(2026, 12, 12, 10, 0, tzinfo=timezone.utc))
            self.assertEqual(json.loads(path.read_text()), original)


if __name__ == "__main__":
    unittest.main()
