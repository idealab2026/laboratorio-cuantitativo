import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
from session_gate import session_due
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
