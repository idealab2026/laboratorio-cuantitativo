import json
import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import patch

from scripts import preopen_clock_backup as backup


class PreopenClockBackupTests(unittest.TestCase):
    def setUp(self):
        self.opening = datetime(2026, 12, 4, 14, 30, tzinfo=timezone.utc)
        self.market = {"session": "2026-12-04", "previous": "2026-12-03", "open": self.opening}
        self.source = {"status": "snapshot_verified", "expected_session": "2026-12-03", "missing_symbols": ["AES"],
                       "sha256": "a" * 64, "effective_sha256": "b" * 64, "view_sha256": "c" * 64}
        self.health = {"status": "snapshot_verified", "expected_session": "2026-12-03",
                       "sha256": "a" * 64, "effective_sha256": "b" * 64, "view_sha256": "c" * 64}
        self.now = self.opening - timedelta(minutes=70)

    def evaluate(self, *, now=None, market=None, source=None, health=None, lock=None, runs=None):
        return backup.decision(now or self.now, self.market if market is None else market,
                               self.source if source is None else source,
                               self.health if health is None else health, lock,
                               [{"status": "completed"}] if runs is None else runs)

    def test_only_verified_preopen_with_no_plan_or_active_clock_wakes(self):
        self.assertEqual(self.evaluate(), "wake")
        self.assertEqual(self.evaluate(health={**self.health, "view_sha256": "d" * 64}), "pipeline_health_not_current")
        self.assertEqual(self.evaluate(lock={"session": "2026-12-04"}), "preopen_lock_exists")
        for status in ("queued", "in_progress", "waiting", "pending", "requested", "unknown"):
            with self.subTest(status=status):
                self.assertEqual(self.evaluate(runs=[{"status": status}]), "operator_already_running")

    def test_strict_real_clock_boundaries_never_wake_after_open(self):
        self.assertEqual(self.evaluate(now=self.opening-timedelta(minutes=90)), "wake")
        for now in (self.opening-timedelta(minutes=91), self.opening-timedelta(minutes=15),
                    self.opening, self.opening+timedelta(minutes=1)):
            with self.subTest(now=now):
                self.assertEqual(self.evaluate(now=now), "outside_backup_window")
        self.assertEqual(backup.decision(self.now, None, self.source, self.health, None, []), "exchange_closed")
        with self.assertRaisesRegex(ValueError, "Timezone-aware"):
            backup.decision(self.now.replace(tzinfo=None), self.market, self.source, self.health, None, [])

    def test_missing_stale_or_invalid_source_and_pipeline_block_dispatch(self):
        for source in ({"status": "snapshot_absent"},
                       {**self.source, "expected_session": "2026-12-02"},
                       {**self.source, "missing_symbols": ["SPY"]},
                       {**self.source, "missing_symbols": None}):
            self.assertEqual(self.evaluate(source=source), "source_not_verified")
        self.assertEqual(self.evaluate(health={"status": "snapshot_verified", "expected_session": "2026-12-02"}),
                         "pipeline_health_not_current")
        self.assertEqual(self.evaluate(health={**self.health, "effective_sha256": "c" * 64}),
                         "pipeline_health_not_current")

    def test_invalid_lock_and_unreadable_operator_inventory_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "Malformed"):
            self.evaluate(lock={})
        with self.assertRaisesRegex(ValueError, "Future lock"):
            self.evaluate(lock={"session": "2026-12-07"})
        with self.assertRaisesRegex(ValueError, "Cannot verify"):
            self.evaluate(runs=[{}])

    def test_inventory_checks_each_nonterminal_status_not_only_recent_runs(self):
        def fake_api(_command, url):
            status = url.rsplit("=", 1)[-1]
            return {"total_count": int(status == "in_progress"), "workflow_runs": []}
        with patch.object(backup, "gh_json", side_effect=fake_api):
            self.assertEqual(backup.active_operator_runs(), [{"status": "in_progress"}])
        with patch.object(backup, "gh_json", return_value={"workflow_runs": []}):
            with self.assertRaisesRegex(ValueError, "Invalid operator inventory"):
                backup.active_operator_runs()

    def test_parent_audit_must_be_scheduled_success_on_main(self):
        with tempfile.TemporaryDirectory() as tmp:
            event = Path(tmp) / "event.json"
            env = {"GITHUB_EVENT_NAME": "workflow_run", "GITHUB_EVENT_PATH": str(event),
                   "GITHUB_REPOSITORY": "idealab2026/laboratorio-cuantitativo"}
            parent = {"name": "Auditoria y publicacion institucional", "head_branch": "main",
                      "event": "schedule", "conclusion": "success"}
            with patch.dict(os.environ, env), patch.object(backup, "market_window", return_value=None), \
                 patch.object(backup, "gh_json", side_effect=AssertionError("no GitHub call")):
                for change in ({"event": "push"}, {"conclusion": "failure"}, {"head_branch": "other"},
                               {"name": "other"}):
                    event.write_text(json.dumps({"workflow_run": {**parent, **change}}))
                    with self.assertRaisesRegex(ValueError, "parent audit"):
                        backup.run()
                event.write_text(json.dumps({"workflow_run": parent}))
                self.assertEqual(backup.run()["status"], "exchange_closed")

    def test_manual_backup_only_accepts_main_and_the_expected_repository(self):
        env = {"GITHUB_EVENT_NAME": "workflow_dispatch", "GITHUB_REF": "refs/heads/main",
               "GITHUB_REPOSITORY": "idealab2026/laboratorio-cuantitativo"}
        with patch.dict(os.environ, env), patch.object(backup, "market_window", return_value=None), \
             patch.object(backup, "gh_json", side_effect=AssertionError("no GitHub call")):
            self.assertEqual(backup.run()["status"], "exchange_closed")
            for name in ("workflow_dispatch", "schedule"):
                with patch.dict(os.environ, {"GITHUB_EVENT_NAME": name}):
                    self.assertEqual(backup.run()["status"], "exchange_closed")
                    with patch.dict(os.environ, {"GITHUB_REF": "refs/heads/other"}):
                        with self.assertRaisesRegex(ValueError, "main branch"):
                            backup.run()
            with patch.dict(os.environ, {"GITHUB_REPOSITORY": "other/repo"}):
                with self.assertRaisesRegex(ValueError, "repository"):
                    backup.run()
            with patch.dict(os.environ, {"GITHUB_EVENT_NAME": "push"}):
                with self.assertRaisesRegex(ValueError, "authorized manual event"):
                    backup.run()

    def test_dispatch_is_rechecked_and_only_uses_the_existing_auto_clock(self):
        class FixedDateTime(datetime):
            @classmethod
            def now(cls, tz=None):
                return datetime(2026, 12, 4, 13, 20, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "market_data").mkdir()
            (root / "market_data/source_health.json").write_text(json.dumps(self.health))
            event = root / "event.json"
            event.write_text(json.dumps({"workflow_run": {
                "name": "Auditoria y publicacion institucional", "head_branch": "main",
                "event": "schedule", "conclusion": "success"}}))
            env = {"GITHUB_EVENT_NAME": "workflow_run", "GITHUB_EVENT_PATH": str(event),
                   "GITHUB_REPOSITORY": "idealab2026/laboratorio-cuantitativo"}
            with patch.dict(os.environ, env), patch.object(backup, "ROOT", root), \
                 patch.object(backup, "datetime", FixedDateTime), \
                 patch.object(backup, "market_window", return_value=self.market), \
                 patch.object(backup, "inspect_source", return_value=self.source), \
                 patch.object(backup, "active_operator_runs", return_value=[]), \
                 patch.object(backup.subprocess, "run") as command:
                command.return_value.stdout = "https://github.com/example/run/123\n"
                self.assertEqual(backup.run()["status"], "operator_dispatched")
                argv = command.call_args.args[0]
                self.assertEqual(argv[-2:], ["-f", "stage=auto"])
                self.assertIn("operational-clock.yml", argv)
                command.reset_mock()
                with patch.object(backup, "active_operator_runs", return_value=[{"status": "in_progress"}]):
                    self.assertEqual(backup.run()["status"], "operator_already_running")
                    command.assert_not_called()
                with patch.object(backup, "market_window", side_effect=[self.market, None]):
                    self.assertEqual(backup.run()["status"], "exchange_closed")
                    command.assert_not_called()
                with patch.dict(os.environ, {"GITHUB_EVENT_NAME": "workflow_dispatch",
                                             "GITHUB_REF": "refs/heads/main"}):
                    self.assertEqual(backup.run()["status"], "operator_dispatched")
                    command.assert_called_once()
                    command.reset_mock()
                    with patch.object(backup, "active_operator_runs", return_value=[{"status": "queued"}]):
                        self.assertEqual(backup.run()["status"], "operator_already_running")
                        command.assert_not_called()
                with patch.dict(os.environ, {"GITHUB_EVENT_NAME": "schedule", "GITHUB_REF": "refs/heads/main"}):
                    self.assertEqual(backup.run()["status"], "operator_dispatched")
                    command.assert_called_once()

    def test_workflows_preserve_auto_operator_and_audited_trigger(self):
        root = Path(__file__).resolve().parents[1] / ".github/workflows"
        clock = (root / "operational-clock.yml").read_text()
        pages = (root / "pages.yml").read_text()
        wake = (root / "preopen-clock-backup.yml").read_text()
        self.assertIn("          - auto\n", clock)
        self.assertIn("cron: '17 8 * * 1-5'\n      timezone: 'America/New_York'", pages)
        self.assertIn("github.event.workflow_run.event == 'schedule'", wake)
        self.assertIn("github.event.workflow_run.conclusion == 'success'", wake)
        self.assertIn("if: github.event_name != 'pull_request'", wake)
        self.assertIn("workflow_dispatch:", wake)
        self.assertIn("cron: '14,44 8 * * 1-5'", wake)
        self.assertIn("github.ref == 'refs/heads/main'", wake)


if __name__ == "__main__":
    unittest.main()
