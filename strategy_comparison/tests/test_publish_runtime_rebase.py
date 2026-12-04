"""Regression tests for preserving successful MIDAS workflow retries."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from strategy_comparison.publish_state import (
    should_restore_runtime, preserve_newer_runtime, runtime_rank,
    require_classic_window_if_changed,
)


def record(run, attempt, outcome="success", name="buy_the_dip_strategy"):
    return {
        "schema_version": 1,
        "workflow_key": name,
        "workflow_name": "MIDAS Buy The Dip paper",
        "event": "schedule",
        "outcome": outcome,
        "run_id": 38990573157,
        "run_number": run,
        "run_attempt": attempt,
    }


class PublishRuntimeTests(unittest.TestCase):
    def test_direct_script_entrypoint_resolves_repository_calendar(self):
        root = Path(__file__).resolve().parents[2]
        probe = (
            "import runpy; "
            "runpy.run_path('strategy_comparison/publish_state.py'); "
            "from timesfm_strategy.run import calendar; "
            "assert callable(calendar)"
        )
        subprocess.run([sys.executable, '-I', '-c', probe], cwd=root, check=True,
                       capture_output=True, text=True)

    def test_classic_changed_ledger_must_still_be_in_its_prospective_window(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "ledger.json"
            path.write_text(json.dumps({"last_session": "2026-12-02"}), encoding="utf-8")
            with patch("strategy_comparison.publish_state.git", return_value=SimpleNamespace(returncode=1)):
                with patch("timesfm_strategy.run.calendar", return_value=("2026-12-02", "2026-12-01", "2026-12-03", False)):
                    require_classic_window_if_changed(path)
                with patch("timesfm_strategy.run.calendar", side_effect=ValueError("Next session already open")):
                    with self.assertRaisesRegex(ValueError, "already open"):
                        require_classic_window_if_changed(path)
                with patch("timesfm_strategy.run.calendar", return_value=("2026-12-03", "2026-12-02", "2026-12-04", False)):
                    with self.assertRaisesRegex(ValueError, "no longer eligible"):
                        require_classic_window_if_changed(path)

    def test_classic_unchanged_ledger_does_not_block_runtime_reporting(self):
        with patch("strategy_comparison.publish_state.git", return_value=SimpleNamespace(returncode=0)):
            with patch("timesfm_strategy.run.calendar", side_effect=AssertionError("must not query")):
                require_classic_window_if_changed(Path("absent.json"))
    def test_same_run_later_success_replaces_previous_failure(self):
        self.assertTrue(should_restore_runtime(
            record(58, 2), record(58, 1, "failure")))
        self.assertEqual(runtime_rank(record(58, 2)), ("buy_the_dip_strategy", 58, 2))

    def test_newer_number_is_not_overwritten_by_older_retry(self):
        self.assertFalse(should_restore_runtime(record(58, 2), record(59, 1)))
        self.assertFalse(should_restore_runtime(record(58, 1), record(58, 2)))

    def test_same_attempt_and_other_workflow_are_not_overwritten(self):
        self.assertFalse(should_restore_runtime(record(58, 1), record(58, 1, "failure")))
        self.assertFalse(should_restore_runtime(
            record(58, 2), record(57, 1, name="classic_sp500")))
        self.assertFalse(should_restore_runtime(
            {**record(58, 2), "event": "push"}, record(58, 1)))
        self.assertIsNone(runtime_rank({"event": "schedule", "run_number": "bad"}))

    def test_rebase_restores_only_owned_newer_record(self):
        candidate = record(58, 2)
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "buy_the_dip.json"
            path.write_text(json.dumps(record(58, 1, "failure")), encoding="utf-8")
            self.assertEqual(preserve_newer_runtime({str(path): candidate}), [str(path)])
            self.assertEqual(json.loads(path.read_text())["outcome"], "success")
            self.assertEqual(json.loads(path.read_text())["run_attempt"], 2)
            # Stable: no second rewrite when the already-published record wins.
            self.assertEqual(preserve_newer_runtime({str(path): candidate}), [])
            path.write_text(json.dumps(record(59, 1, "failure")), encoding="utf-8")
            self.assertEqual(preserve_newer_runtime({str(path): candidate}), [])
            self.assertEqual(json.loads(path.read_text())["run_number"], 59)


if __name__ == "__main__":
    unittest.main()
