import hashlib
import json
import subprocess
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

import clock_wakeup as wakeup


class CycleBackupTest(unittest.TestCase):
    def seal_fixture(self):
        self.ledger.pop("sha256", None)
        raw = json.dumps(self.ledger, sort_keys=True, separators=(",", ":"))
        self.ledger["sha256"] = hashlib.sha256(raw.encode()).hexdigest()

    def setUp(self):
        self.obs = datetime(2026, 12, 31, 21, 28, tzinfo=timezone.utc)
        self.confirm = self.obs + timedelta(hours=1)
        self.ledger = dict(schema="midas.il-r003.prospective.v1", id="IL-R003",
                           mode="paper", closes=[], stage=None)
        self.seal_fixture()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "state.json"
        self.state = {}

    def run_at(self, now):
        return wakeup.cycle_backup(self.state, self.path, clock=lambda: now)

    def test_calendar_and_deadlines(self):
        with patch.object(wakeup, "remote_file") as read:
            for now in (self.obs - timedelta(days=1), self.obs + timedelta(days=1),
                        self.obs.replace(minute=21), self.obs.replace(minute=46),
                        self.confirm.replace(minute=19), self.confirm.replace(minute=54),
                        self.confirm.replace(hour=23)):
                self.assertIsNone(self.run_at(now))
            read.assert_not_called()
        for date in ("2027-07-30", "2027-11-26"):
            now = datetime.fromisoformat(date + "T21:28:00+00:00")
            self.assertEqual(wakeup.cycle_window(now, wakeup.market_window(now)), "observe")

    def test_dispatch_once_per_phase_and_verify_receipt(self):
        with patch.object(wakeup, "remote_file", return_value=self.ledger), \
             patch.object(wakeup, "active", return_value=False), \
             patch.object(wakeup, "command", return_value="") as cmd:
            for now, phase in ((self.obs, "observe"), (self.confirm, "confirm")):
                self.assertEqual(self.run_at(now)["key"], "2026-12-31:il-r003:" + phase)
                self.assertEqual(self.run_at(now)["status"], "requested_unconfirmed")
                if phase == "observe":
                    self.ledger["stage"] = {"date": "2026-12-31"}
                else:
                    self.ledger["closes"].append({"date": "2026-12-31"})
                self.seal_fixture()
                self.assertEqual(self.run_at(now)["status"], "recorded")
            self.assertEqual(cmd.call_count, 2)
            cmd.assert_called_with("gh", "workflow", "run", "il_r003.yml", "--repo",
                                   wakeup.REPO, "--ref", "main")

    def test_active_corrupt_or_late_must_not_dispatch(self):
        with patch.object(wakeup, "remote_file", return_value=self.ledger), \
             patch.object(wakeup, "active", return_value=True) as active, \
             patch.object(wakeup, "dispatch") as sent:
            self.assertEqual(self.run_at(self.obs)["status"], "operator_active")
            active.return_value = False
            times = iter((self.obs, self.confirm))
            result = wakeup.cycle_backup(self.state, self.path, clock=lambda: next(times))
            self.assertEqual(result["status"], "dispatch_window_elapsed")
            self.ledger["sha256"] = ""
            with self.assertRaises(ValueError):
                self.run_at(self.obs)
            sent.assert_not_called()

    def test_primary_capture_result_survives_cycle_failure(self):
        with patch.object(wakeup.sys, "argv", ["watchdog", "--state", str(self.path)]), \
             patch.dict(wakeup.os.environ), patch.object(wakeup, "command", side_effect=["", '{"login":"idealab2026"}']), \
             patch.object(wakeup, "tick", return_value={"status": "source_current"}), \
             patch.object(wakeup, "cycle_backup", side_effect=ValueError("test")):
            wakeup.main()
        state = json.loads(self.path.read_text())
        self.assertEqual(state["last_check"]["status"], "source_current")
        self.assertEqual(state["last_cycle_error"]["error_type"], "ValueError")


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

    def test_source_only_push_does_not_hide_a_missing_close_or_duplicate_a_live_capture(self):
        now = datetime(2026, 12, 13, 11, 0, tzinfo=timezone.utc)
        push = {"id": 91, "workflow_id": 42, "event": "push", "head_sha": "a" * 40,
                "path": ".github/workflows/" + wakeup.CAPTURE, "head_branch": "main",
                "status": "queued", "conclusion": None, "run_attempt": 1,
                "created_at": "2026-12-07T19:13:03Z", "updated_at": "2026-12-07T19:13:03Z"}
        publisher = {**push, "id": 92, "event": "schedule", "status": "completed",
                     "created_at": "2026-12-11T00:01:00Z", "updated_at": "2026-12-11T00:10:00Z",
                     "conclusion": "success"}
        health = {"expected_session": "2026-12-10", "status": "snapshot_verified",
                  "run_id": "92", "captured_at_utc": "2026-12-11T00:03:00Z"}
        empty = {"total_count": 0, "jobs": []}

        def inventory(queued=push, later=publisher, jobs=empty, current=push, extra=None):
            def get(path):
                if path == "actions/runs/92":
                    return later
                if path == "actions/runs/91/jobs?filter=all&per_page=1":
                    return jobs
                if path == "actions/runs/91":
                    return current
                status = path.split("status=")[1].split("&")[0]
                count = (1 if status == "queued" else 0) + int(extra == status)
                return {"total_count": count, "workflow_runs": [queued] if count else []}
            return get

        with patch.object(wakeup, "remote_file", return_value=health), \
             patch.object(wakeup, "dispatch", return_value={"status": "workflow_dispatched"}) as sent:
            for case in (inventory(extra="queued"), inventory(extra="in_progress"),
                         inventory(extra="waiting"), inventory(jobs={"total_count": 1, "jobs": [{}]}),
                         inventory(queued={**push, "event": "schedule"}),
                         inventory(queued={**push, "event": "workflow_dispatch"}),
                         inventory(queued={**push, "run_attempt": 2}),
                         inventory(current={**push, "status": "in_progress"}),
                         inventory(later={**publisher, "conclusion": "failure"}),
                         inventory(later={**publisher, "workflow_id": 43}),
                         inventory(later={**publisher, "head_branch": "other"})):
                with patch.object(wakeup, "api", side_effect=case):
                    result = wakeup.tick({}, Path("unused"), clock=lambda: now)
                    self.assertEqual(result["status"], "capture_active")
                    sent.assert_not_called()
            with patch.object(wakeup, "api", side_effect=inventory()):
                result = wakeup.tick({}, Path("unused"), clock=lambda: now)
                self.assertEqual(result["superseded_push_run_id"], 91)
                self.assertEqual(result["verified_capture_run_id"], 92)
                self.assertEqual(sent.call_args.args[2:4], ("2026-12-11:capture", wakeup.CAPTURE))
                sent.assert_called_once()
                health["expected_session"] = "2026-12-11"
                result = wakeup.tick({}, Path("unused"), clock=lambda: now)
                self.assertEqual(result["status"], "source_current")
                sent.assert_called_once()

    def test_failed_recheck_of_identical_snapshot_preserves_proof_and_live_guards(self):
        now = datetime(2026, 12, 30, 22, 40, tzinfo=timezone.utc)
        push = {"id": 91, "workflow_id": 42, "event": "push", "head_sha": "a" * 40,
                "path": ".github/workflows/" + wakeup.CAPTURE, "head_branch": "main",
                "status": "queued", "conclusion": None, "run_attempt": 1,
                "created_at": "2026-12-07T19:13:03Z", "updated_at": "2026-12-07T19:13:03Z"}
        good = {**push, "id": 92, "event": "schedule", "status": "completed",
                "created_at": "2026-12-30T07:50:12Z", "updated_at": "2026-12-30T07:55:35Z",
                "conclusion": "success"}
        failed = {**good, "id": 93, "conclusion": "failure", "head_sha": "b" * 40,
                  "created_at": "2026-12-30T14:26:00Z", "updated_at": "2026-12-30T14:32:15Z"}
        prior = {"schema": "midas.xnys_source_health.v1", "expected_session": "2026-12-29",
                 "captured_at_utc": "2026-12-29T22:51:40+00:00", "status": "snapshot_verified",
                 "sha256": "a" * 64, "effective_sha256": "b" * 64, "view_sha256": "c" * 64,
                 "run_id": "92"}
        health = {**prior, "run_id": "93", "consumers": {"timesfm": {"workflow_outcome": "failure"}}}
        records = {"actions/runs/93": failed, "actions/runs/92": good, "actions/runs/91": push,
                   "actions/runs/91/jobs?filter=all&per_page=1": {"total_count": 0, "jobs": []}}

        def inventory(path):
            if path in records:
                return records[path]
            queued = "status=queued&" in path
            return {"total_count": int(queued), "workflow_runs": [push] if queued else []}

        with patch.object(wakeup, "api", side_effect=inventory), \
                patch.object(wakeup, "remote_file", side_effect=[health, prior]) as remote, \
                patch.object(wakeup, "dispatch", return_value={"status": "sent"}) as sent:
            result = wakeup.tick({}, Path("unused"), clock=lambda: now)
            remote.assert_called_with("market_data/source_health.json", failed["head_sha"])
            self.assertEqual(result, {"status": "sent", "superseded_push_run_id": 91,
                                      "verified_capture_run_id": 92, "failed_recheck_run_id": 93})
            sent.assert_called_once()
            self.assertEqual(sent.call_args.args[2:4], ("2026-12-30:capture", wakeup.CAPTURE))
            self.assertEqual(health["consumers"]["timesfm"]["workflow_outcome"], "failure")

        def blocked(previous=prior, **overrides):
            with patch.dict(records, overrides), patch.object(wakeup, "api", side_effect=inventory), \
                    patch.object(wakeup, "remote_file", side_effect=[health, previous]), \
                    patch.object(wakeup, "dispatch") as sent:
                result = wakeup.tick({}, Path("unused"), clock=lambda: now)
                self.assertEqual(result["status"], "capture_active")
                self.assertEqual(result["blocking_run_id"], 91)
                self.assertNotIn("verified_capture_run_id", result)
                sent.assert_not_called()

        for field in ("status", "schema", "expected_session", "captured_at_utc",
                      "sha256", "effective_sha256", "view_sha256"):
            with self.subTest(field=field):
                blocked({**prior, field: "d" * 64})
        blocked(health)  # cyclic receipt
        for change in ({"head_branch": "other"}, {"workflow_id": 99}, {"status": "in_progress"},
                       {"conclusion": "cancelled"}, {"updated_at": "2026-12-30T14:27:00Z"}):
            blocked(**{"actions/runs/92": {**good, **change}})
        blocked(**{"actions/runs/93": {**failed, "head_sha": "main"}})
        blocked(**{"actions/runs/91": {**push, "status": "in_progress"}})
        blocked(**{"actions/runs/91/jobs?filter=all&per_page=1": {"total_count": 1, "jobs": [{}]}})

    def test_recent_or_unverified_push_and_other_workflows_still_block(self):
        now = datetime(2026, 12, 13, 11, 0, tzinfo=timezone.utc)
        push = {"id": 20, "workflow_id": 42, "event": "push", "head_sha": "a" * 40,
                "path": ".github/workflows/" + wakeup.CAPTURE, "head_branch": "main",
                "status": "queued", "conclusion": None, "run_attempt": 1,
                "created_at": "2026-12-13T04:00:00Z", "updated_at": "2026-12-13T04:00:00Z"}
        health = {"status": "snapshot_verified", "run_id": "21",
                  "captured_at_utc": "2026-12-13T05:10:00Z"}
        with patch.object(wakeup, "api", return_value={"total_count": 1, "workflow_runs": [push]}):
            for workflow in (wakeup.CLOCK, wakeup.BACKUP, wakeup.CAPTURE):
                self.assertTrue(wakeup.active(workflow, health=health, now=now, evidence={}))
            self.assertTrue(wakeup.active(wakeup.CAPTURE, health={}, now=now, evidence={}))
        with patch.object(wakeup, "api", return_value={"total_count": 1, "workflow_runs": []}):
            with self.assertRaises(ValueError):
                wakeup.active(wakeup.CAPTURE, health=health, now=now, evidence={})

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
