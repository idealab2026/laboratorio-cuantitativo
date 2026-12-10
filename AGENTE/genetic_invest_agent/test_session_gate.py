import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch
from datetime import datetime, timezone
from session_gate import session_due, automatic_plan, ensure_signal_window, resume_outage
from forward_portfolio import _new_state


class SessionGateTests(unittest.TestCase):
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
