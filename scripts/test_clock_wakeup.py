import json
import subprocess
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import clock_wakeup as wakeup


class ClockWakeupTest(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 8, 13, 30, tzinfo=timezone.utc)
        self.market = wakeup.market_window(self.now)

    def test_calendar_respects_holidays_half_days_and_prepare_deadline(self):
        holiday = datetime(2026, 12, 25, 14, tzinfo=timezone.utc)
        self.assertIsNone(wakeup.operating_phase(holiday, wakeup.market_window(holiday)))
        half_day = datetime(2026, 11, 27, 16, 56, tzinfo=timezone.utc)
        self.assertEqual(wakeup.operating_phase(half_day, wakeup.market_window(half_day)), "preclose")
        self.assertIsNone(wakeup.operating_phase(self.market["open"] - timedelta(minutes=15), self.market))

    def test_missing_lock_prevents_intraday_and_preclose_dispatch(self):
        for now in (self.market["open"] + timedelta(minutes=5),
                    self.market["close"] - timedelta(minutes=4)):
            with patch.object(wakeup, "remote_file", return_value={"session": "2026-12-02"}), \
                 patch.object(wakeup, "dispatch") as sent:
                result = wakeup.tick({}, Path("unused"), clock=lambda: now)
                self.assertIn(result["status"], ("missing_session_lock", "outside_dispatch_window"))
                sent.assert_not_called()

    def test_invalid_lock_is_blocked_and_unverified_source_only_requests_capture(self):
        with patch.object(wakeup, "remote_file", return_value={"session": "2026-12-08"}), \
             patch.object(wakeup, "dispatch") as sent:
            with self.assertRaises(ValueError):
                wakeup.tick({}, Path("unused"), clock=lambda: self.now)
            sent.assert_not_called()
        with patch.object(wakeup, "remote_file", return_value={"session": "2026-12-02"}), \
             patch.object(wakeup, "active", return_value=False), \
             patch.object(wakeup, "dispatch", return_value={"status": "workflow_dispatched"}) as sent:
            result = wakeup.tick({}, Path("unused"), clock=lambda: self.now)
            self.assertEqual(result["status"], "workflow_dispatched")
            self.assertEqual(sent.call_args.args[3], wakeup.CAPTURE)

    def test_active_operator_blocks_another_dispatch(self):
        with patch.object(wakeup, "remote_file", return_value={"session": "2026-12-02"}), \
             patch.object(wakeup, "active", return_value=True), \
             patch.object(wakeup, "dispatch") as sent:
            self.assertEqual(wakeup.tick({}, Path("unused"), clock=lambda: self.now)["status"],
                             "operator_or_backup_active")
            sent.assert_not_called()

    def test_preopen_wakes_only_the_guarded_backup(self):
        health = {"status": "snapshot_verified", "expected_session": "2026-12-07",
                  "missing_symbols": [], "sha256": "a" * 64,
                  "effective_sha256": "b" * 64, "view_sha256": "c" * 64}
        records = {"forward_open_state/global-lock.json": {"session": "2026-12-02"},
                   "market_data/source_health.json": health}
        with patch.object(wakeup, "remote_file", side_effect=records.__getitem__), \
             patch.object(wakeup, "active", return_value=False), \
             patch.object(wakeup, "dispatch", return_value={"status": "workflow_dispatched"}) as sent:
            wakeup.tick({}, Path("unused"), clock=lambda: self.now)
            self.assertEqual(sent.call_args.args[2:5], ("2026-12-08:preopen:", wakeup.BACKUP, {}))

    def test_network_delay_cannot_cross_the_backup_deadline(self):
        times = iter([self.market["open"] - timedelta(minutes=16),
                      self.market["open"] - timedelta(minutes=14)])
        with patch.object(wakeup, "remote_file", return_value={"session": "2026-12-02"}), \
             patch.object(wakeup, "active", return_value=False), \
             patch.object(wakeup, "decision", return_value="wake"), \
             patch.object(wakeup, "dispatch") as sent:
            self.assertEqual(wakeup.tick({}, Path("unused"), clock=lambda: next(times))["status"],
                             "dispatch_window_elapsed")
            sent.assert_not_called()

    def test_ambiguous_dispatch_is_durable_and_not_automatically_repeated(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "state.json"
            state = {"requests": {}}
            with patch.object(wakeup, "command", side_effect=subprocess.TimeoutExpired("gh", 30)):
                with self.assertRaises(subprocess.TimeoutExpired):
                    wakeup.dispatch(state, path, "2026-12-08:preopen:", wakeup.BACKUP, {}, self.now)
            persisted = json.loads(path.read_text())
            self.assertEqual(persisted["requests"]["2026-12-08:preopen:"]["status"], "intent")
            with patch.object(wakeup, "command") as sent:
                self.assertEqual(wakeup.dispatch(persisted, path, "2026-12-08:preopen:", wakeup.BACKUP,
                                                 {}, self.now)["status"], "already_requested")
                sent.assert_not_called()

    def test_capture_is_only_requested_for_an_eligible_missing_close(self):
        now = datetime(2026, 12, 7, 23, 0, tzinfo=timezone.utc)
        with patch.object(wakeup, "remote_file", return_value={"expected_session": "2026-12-04"}), \
             patch.object(wakeup, "active", return_value=False), \
             patch.object(wakeup, "dispatch", return_value={"status": "workflow_dispatched"}) as sent:
            result = wakeup.tick({}, Path("unused"), clock=lambda: now)
            self.assertEqual(result["status"], "workflow_dispatched")
            self.assertEqual(sent.call_args.args[2:5],
                             ("2026-12-07:capture", wakeup.CAPTURE,
                              {"capture_session": "true", "run_consumers": "true"}))
        with patch.object(wakeup, "remote_file", return_value={"expected_session": "2026-12-07",
                                                              "status": "snapshot_verified"}), \
             patch.object(wakeup, "active", return_value=False), \
             patch.object(wakeup, "dispatch") as sent:
            self.assertEqual(wakeup.tick({}, Path("unused"), clock=lambda: now)["status"], "source_current")
            sent.assert_not_called()

    def test_dispatch_saves_the_real_workflow_url_for_reconciliation(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "state.json"
            state = {"requests": {}}
            url = "https://github.com/idealab2026/laboratorio-cuantitativo/actions/runs/123"
            with patch.object(wakeup, "command", return_value=url + "\n"):
                wakeup.dispatch(state, path, "2026-12-07:capture", wakeup.CAPTURE, {}, self.now)
            record = json.loads(path.read_text())["requests"]["2026-12-07:capture"]
            self.assertEqual(record["run_id"], 123)
            self.assertEqual(record["run_url"], url)

    def capture_request(self):
        return {"requests": {"2026-12-07:capture": {
            "workflow": wakeup.CAPTURE, "run_id": 123, "status": "dispatched",
            "requested_at_utc": "2026-12-07T22:30:00Z"}}}

    def capture_run(self, conclusion="failure", attempt=1):
        return {"id": 123, "head_branch": "main", "event": "workflow_dispatch",
                "path": ".github/workflows/" + wakeup.CAPTURE,
                "run_attempt": attempt, "status": "completed", "conclusion": conclusion}

    def test_capture_retry_reconciles_real_run_and_rechecks_full_pipeline(self):
        now = datetime(2026, 12, 7, 23, 0, tzinfo=timezone.utc)
        state = self.capture_request()
        with tempfile.TemporaryDirectory() as tmp, \
             patch.object(wakeup, "api", return_value=self.capture_run()), \
             patch.object(wakeup, "active", return_value=False), \
             patch.object(wakeup, "remote_file", return_value={"expected_session": "2026-12-07",
                                                              "status": "snapshot_verified"}), \
             patch.object(wakeup, "command", return_value="") as sent:
            path = Path(tmp) / "state.json"
            result = wakeup.tick(state, path, clock=lambda: now)
            self.assertEqual(result["status"], "capture_pipeline_retried")
            sent.assert_called_once_with("gh", "run", "rerun", "123", "--repo", wakeup.REPO)
            result = wakeup.tick(state, path, clock=lambda: now)
            self.assertEqual(result["status"], "capture_retry_already_requested")
            self.assertEqual(sent.call_count, 1)

    def test_mismatched_receipts_and_expired_capture_never_retry(self):
        now = datetime(2026, 12, 7, 23, 0, tzinfo=timezone.utc)
        run = self.capture_run()
        with patch.object(wakeup, "api", return_value={**run, "head_branch": "other"}), \
             patch.object(wakeup, "command") as sent:
            with self.assertRaises(ValueError):
                wakeup.tick(self.capture_request(), Path("unused"), clock=lambda: now)
            sent.assert_not_called()

        before = datetime(2026, 12, 8, 14, 29, tzinfo=timezone.utc)
        times = iter([before, before + timedelta(minutes=2)])
        with patch.object(wakeup, "api", return_value=run), \
             patch.object(wakeup, "active", return_value=False), \
             patch.object(wakeup, "remote_file", return_value={}), \
             patch.object(wakeup, "command") as sent:
            with self.assertRaises(ValueError):
                wakeup.tick(self.capture_request(), Path("unused"), clock=lambda: next(times))
            sent.assert_not_called()

    def test_confirmed_github_startup_failure_uses_the_same_guarded_retry(self):
        now = datetime(2026, 12, 7, 23, 0, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as tmp, \
             patch.object(wakeup, "api", return_value=self.capture_run("startup_failure")), \
             patch.object(wakeup, "active", return_value=False), \
             patch.object(wakeup, "remote_file", return_value={}), \
             patch.object(wakeup, "command", return_value="") as sent:
            state = self.capture_request()
            result = wakeup.tick(state, Path(tmp) / "state.json", clock=lambda: now)
            self.assertEqual(result["status"], "capture_pipeline_retried")
            sent.assert_called_once_with("gh", "run", "rerun", "123", "--repo", wakeup.REPO)

    def test_capture_retry_is_bounded_and_preserves_cancellations(self):
        now = datetime(2026, 12, 7, 23, 30, tzinfo=timezone.utc)
        state = self.capture_request()
        state["requests"]["2026-12-07:capture"]["retries"] = [
            {"run_attempt": 1, "requested_at_utc": "2026-12-07T22:45:00Z"},
            {"run_attempt": 2, "requested_at_utc": "2026-12-07T23:00:00Z"}]
        with patch.object(wakeup, "api", return_value=self.capture_run(attempt=3)), \
             patch.object(wakeup, "active", return_value=False), \
             patch.object(wakeup, "remote_file", return_value={}), \
             patch.object(wakeup, "command") as sent:
            self.assertEqual(wakeup.tick(state, Path("unused"), clock=lambda: now)["status"],
                             "capture_retry_limit")
            state["requests"]["2026-12-07:capture"]["retries"] = []
            self.assertEqual(wakeup.tick(state, Path("unused"), clock=lambda: now)["status"],
                             "capture_retry_limit")
            sent.assert_not_called()
        with patch.object(wakeup, "api", return_value=self.capture_run("cancelled")), \
             patch.object(wakeup, "active", return_value=False), \
             patch.object(wakeup, "remote_file", return_value={"expected_session": "2026-12-07",
                                                              "status": "snapshot_verified"}), \
             patch.object(wakeup, "command") as sent:
            self.assertEqual(wakeup.tick(self.capture_request(), Path("unused"), clock=lambda: now)["status"],
                             "source_current")
            sent.assert_not_called()

    def test_capture_retry_cooldown_and_ambiguous_retry_are_preserved(self):
        state = self.capture_request()
        with tempfile.TemporaryDirectory() as tmp, \
             patch.object(wakeup, "api", return_value=self.capture_run()), \
             patch.object(wakeup, "active", return_value=False), \
             patch.object(wakeup, "remote_file", return_value={}), \
             patch.object(wakeup, "command", side_effect=subprocess.TimeoutExpired("gh", 30)) as sent:
            path = Path(tmp) / "state.json"
            early = datetime(2026, 12, 7, 22, 35, tzinfo=timezone.utc)
            self.assertEqual(wakeup.tick(state, path, clock=lambda: early)["status"], "capture_retry_cooldown")
            sent.assert_not_called()
            now = datetime(2026, 12, 7, 23, 0, tzinfo=timezone.utc)
            with self.assertRaises(subprocess.TimeoutExpired):
                wakeup.tick(state, path, clock=lambda: now)
            persisted = json.loads(path.read_text())
            self.assertEqual(persisted["requests"]["2026-12-07:capture"]["retries"][0]["status"], "intent")
            self.assertEqual(wakeup.tick(persisted, path, clock=lambda: now)["status"],
                             "capture_retry_already_requested")
            self.assertEqual(sent.call_count, 1)


if __name__ == "__main__":
    unittest.main()
