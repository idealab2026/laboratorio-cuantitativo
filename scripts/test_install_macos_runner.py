"""Offline safety tests: no credentials, GitHub writes, service starts or downloads."""
from __future__ import annotations

import base64
import contextlib
import hashlib
import importlib.util
import io
import json
import subprocess
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest import mock

MODULE = Path(__file__).with_name("install_macos_runner.py")
SPEC = importlib.util.spec_from_file_location("install_macos_runner", MODULE)
runner = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(runner)


class FakeGitHub:
    def __init__(self):
        self.env = {"PATH": "/usr/bin:/bin"}
        self.current = None
        self.policy = runner.APPROVAL_POLICY
        self.policy_writable = True
        self.rows = []
        self.jobs = []
        self.requests = []
        self.writes = []
        self.sha = "a" * 40
        self.route = runner.ROUTING
        self.runner = {"id": 71, "name": "midas-mac-test", "status": "online", "busy": False,
                       "labels": [{"name": label} for label in ("self-hosted", "macOS", "midas", "ARM64")]}

    def selector(self):
        return self.current

    def set_selector(self, value):
        self.writes.append(value)
        self.current = value

    def main_sha(self):
        return self.sha

    def runners(self):
        return [self.runner]

    def collection(self, endpoint, key):
        self.requests.append(("GET", endpoint))
        if key == "jobs":
            return list(self.jobs)
        return list(self.rows)

    def api(self, endpoint, *, method="GET", fields=None, timeout=60):
        self.requests.append((method, endpoint))
        if endpoint == runner.APPROVAL_ENDPOINT:
            if method == "PUT":
                if not self.policy_writable:
                    raise runner.RunnerError("Permiso administrativo denegado")
                self.policy = fields["approval_policy"]
            return {"approval_policy": self.policy}
        if endpoint.endswith("registration-token"):
            return {"token": "temporary-registration-secret"}
        if "/contents/.github/workflows/" in endpoint:
            content = "jobs:\n  execute:\n    runs-on: " + self.route + "\n"
            return {"encoding": "base64", "content": base64.b64encode(content.encode()).decode()}
        if "/actions/runs/" in endpoint:
            suffix = endpoint.split("/actions/runs/", 1)[1]
            run_id = int(suffix.split("/", 1)[0])
            row = next(item for item in self.rows if item["id"] == run_id)
            if suffix.endswith("/cancel") and method == "POST":
                row.update(status="completed", conclusion="cancelled")
                return {}
            return dict(row)
        raise AssertionError("Unexpected API request: " + endpoint)


def active(run_id=42, *, origin=runner.REPO, path="operational-clock.yml", status="queued"):
    return {"id": run_id, "path": ".github/workflows/" + path, "status": status,
            "head_repository": {"full_name": origin}, "repository": {"full_name": runner.REPO},
            "head_branch": "main", "event": "workflow_dispatch", "head_sha": "c" * 40, "run_attempt": 1}


class InstallerSafetyTests(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.record = {"repository": runner.REPO, "name": "midas-mac-test", "runner_id": 71}

    def test_dry_run_does_not_consult_credentials_or_mutate(self):
        with mock.patch.object(runner, "command", side_effect=AssertionError("external command")), \
                mock.patch.object(runner, "installation_lock", side_effect=AssertionError("write")), \
                contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(runner.main(["--activate", "--dry-run", "--install-deps"]), 0)
        plan = json.loads(output.getvalue())
        self.assertEqual(plan["repository"], runner.REPO)
        self.assertFalse(plan["execution_proven"])
        self.assertFalse(plan["dispatch_jobs"])

    def test_environment_token_is_rejected_without_disclosing_value(self):
        for key in runner.TOKEN_ENV:
            with self.subTest(key=key), self.assertRaises(runner.RunnerError) as caught:
                runner.clean_environment({key: "secret-do-not-log"})
            self.assertNotIn("secret-do-not-log", str(caught.exception))

    def test_command_error_does_not_include_secret_argv_or_output(self):
        secret = "registration-private-value"
        result = subprocess.CompletedProcess(["config.sh", "--token", secret], 1, secret, secret)
        with mock.patch.object(runner.subprocess, "run", return_value=result):
            with self.assertRaises(runner.RunnerError) as caught:
                runner.command(result.args, {}, "Configuración")
        self.assertNotIn(secret, str(caught.exception))
        with mock.patch.object(runner.subprocess, "run", side_effect=subprocess.TimeoutExpired(result.args, 1)):
            with self.assertRaises(runner.RunnerError) as caught:
                runner.command(result.args, {}, "Configuración")
        self.assertNotIn(secret, str(caught.exception))

    def test_institutional_identity_is_per_process_and_not_in_service_environment(self):
        base = runner.clean_environment({"PATH": "/usr/bin", "GH_DEBUG": "api", "BASH_ENV": "/tmp/env"})
        with mock.patch.object(runner, "command", side_effect=["saved-secret\n", '{"login":"idealab2026"}']) as cmd:
            gh = runner.institutional_github(base)
        self.assertNotIn("GH_TOKEN", gh.env)
        self.assertEqual(gh.auth_env["GH_TOKEN"], "saved-secret")
        self.assertNotIn("GH_DEBUG", gh.env)
        self.assertNotIn("BASH_ENV", gh.env)
        self.assertIn("--user", cmd.call_args_list[0].args[0])
        self.assertFalse(any("switch" in call.args[0] for call in cmd.call_args_list))

    def test_wrong_identity_fails_before_any_installation(self):
        with mock.patch.object(runner, "command", side_effect=["saved-secret", '{"login":"unrelated-owner"}']):
            with self.assertRaises(runner.RunnerError):
                runner.institutional_github({})

    def test_only_native_apple_silicon_can_install(self):
        with mock.patch.object(runner.os, "geteuid", return_value=501):
            runner.require_mac("Darwin", "arm64")
            for system, machine in (("Darwin", "x86_64"), ("Linux", "aarch64")):
                with self.assertRaises(runner.RunnerError):
                    runner.require_mac(system, machine)

    def test_fresh_mac_can_install_missing_libomp_when_prefix_query_fails(self):
        with tempfile.TemporaryDirectory() as temp:
            prefix = Path(temp) / "libomp"
            calls = []

            def execute(args, env, label, **kwargs):
                calls.append(args)
                if args == ["brew", "--prefix", "libomp"]:
                    if not prefix.exists():
                        raise runner.RunnerError("formula not installed")
                    return str(prefix)
                if args[0:2] == ["brew", "install"]:
                    (prefix / "lib").mkdir(parents=True)
                    (prefix / "lib" / "libomp.dylib").write_bytes(b"mock-installed")
                return "ok"

            with mock.patch.object(runner, "require_mac"), \
                    mock.patch.object(runner.shutil, "which", side_effect=lambda exe, **kw: None if exe == "jq" else "/bin/" + exe), \
                    mock.patch.object(runner, "command", side_effect=execute):
                runner.preflight({"PATH": "/bin"}, install_deps=True)
            self.assertIn(["brew", "install", "jq", "libomp"], calls)

    def release(self, body="", digest=None):
        return {"tag_name": "v2.999.0", "draft": False, "prerelease": False, "body": body,
                "assets": [{"name": "actions-runner-osx-arm64-2.999.0.tar.gz", "size": 10,
                            "browser_download_url": "https://github.com/actions/runner/releases/download/"
                                                    "v2.999.0/actions-runner-osx-arm64-2.999.0.tar.gz",
                            "digest": digest}]}

    def test_release_requires_one_official_checksum(self):
        valid = "a" * 64
        asset = runner.release_asset(self.release(digest="sha256:" + valid))
        self.assertEqual(asset["sha256"], valid)
        row = "| actions-runner-osx-arm64-2.999.0.tar.gz | " + valid + " |"
        self.assertEqual(runner.release_asset(self.release(body=row))["sha256"], valid)
        for body in ("", row + " " + "b" * 64):
            with self.assertRaises(runner.RunnerError):
                runner.release_asset(self.release(body=body))
        release = self.release(digest="sha256:" + valid)
        release["assets"][0]["browser_download_url"] = "https://example.test/runner.tar.gz"
        with self.assertRaises(runner.RunnerError):
            runner.release_asset(release)

    def test_download_mismatch_is_rejected_before_extraction(self):
        payload = b"not-the-reviewed-archive"
        with tempfile.TemporaryDirectory() as temp, \
                mock.patch.object(runner.urllib.request, "urlopen", return_value=io.BytesIO(payload)):
            asset = {"url": "https://github.com/actions/runner/releases/download/v1/test", "size": len(payload),
                     "sha256": hashlib.sha256(b"different").hexdigest()}
            with self.assertRaises(runner.RunnerError):
                runner.verified_download(asset, Path(temp) / "archive.tar.gz")

    def test_archive_cannot_escape_dedicated_directory(self):
        for name, symlink in (("../../outside", False), ("escape", True), (".credentials", False)):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as temp:
                archive = Path(temp) / "runner.tar.gz"
                destination = Path(temp) / "runner"
                destination.mkdir()
                with tarfile.open(archive, "w:gz") as tar:
                    item = tarfile.TarInfo(name)
                    if symlink:
                        item.type, item.linkname = tarfile.SYMTYPE, "/tmp"
                    tar.addfile(item)
                with self.assertRaises(runner.RunnerError):
                    runner.extract_verified(archive, destination)

    def test_existing_unowned_or_other_repository_runner_is_never_replaced(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            with self.assertRaises(runner.RunnerError):
                runner.read_installation(directory)
            (directory / runner.MARKER).write_text(json.dumps({"repository": runner.REPO, "name": "midas-mac-test"}))
            (directory / ".runner").write_text(json.dumps({"gitHubUrl": "https://github.com/unrelated-owner/example-repository",
                                                          "agentName": "midas-mac-test", "agentId": 71}))
            with self.assertRaises(runner.RunnerError):
                runner.read_installation(directory)
            self.assertIn("example-repository", (directory / ".runner").read_text())

    def test_policy_is_tightened_and_re_read(self):
        self.gh.policy = "first_time_contributors"
        self.assertEqual(runner.require_external_approval(self.gh), runner.APPROVAL_POLICY)
        self.assertEqual(self.gh.requests, [("GET", runner.APPROVAL_ENDPOINT),
                                           ("PUT", runner.APPROVAL_ENDPOINT),
                                           ("GET", runner.APPROVAL_ENDPOINT)])

    def test_policy_failure_blocks_activation(self):
        self.gh.policy = "first_time_contributors"
        self.gh.policy_writable = False
        with self.assertRaises(runner.RunnerError):
            runner.activate(self.gh, self.record)
        self.assertEqual(self.gh.writes, [])

    def test_old_approved_external_run_blocks_registration(self):
        self.gh.rows = [active(origin="outsider/fork", path="unrelated.yml")]
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            (directory / runner.MARKER).write_text(json.dumps({"repository": runner.REPO, "name": "midas-mac-test"}))
            with self.assertRaises(runner.RunnerError):
                runner.install_runner(self.gh, directory)
        self.assertFalse(any(path.endswith("registration-token") for _, path in self.gh.requests))

    def test_runner_must_be_online_idle_and_correctly_labelled(self):
        for changes in ({"status": "offline"}, {"busy": True}, {"labels": [{"name": "macOS"}]}):
            with self.subTest(changes=changes):
                gh = FakeGitHub()
                gh.runner.update(changes)
                with self.assertRaises(runner.RunnerError):
                    runner.activate(gh, self.record)
                self.assertEqual(gh.writes, [])

    def test_unmerged_or_untrusted_routing_blocks_activation(self):
        self.gh.route = "ubuntu-latest"
        with self.assertRaises(runner.RunnerError):
            runner.activate(self.gh, self.record)
        self.assertEqual(self.gh.writes, [])
        unsafe = runner.ROUTING.replace("github.event_name != 'pull_request' && ", "")
        with self.assertRaises(runner.RunnerError):
            runner.verify_routing_text("runs-on: " + unsafe, "test.yml")

    def test_all_nineteen_repository_workflows_match_gate(self):
        root = MODULE.parents[1]
        self.assertEqual(len(runner.WORKFLOWS), 19)
        for name in runner.WORKFLOWS:
            with self.subTest(workflow=name):
                runner.verify_routing_text((root / ".github" / "workflows" / name).read_text(), name)

    def test_queued_or_waiting_work_prevents_switch_without_cancelling(self):
        for status in runner.ACTIVE_STATUSES:
            with self.subTest(status=status):
                gh = FakeGitHub()
                gh.rows = [active(status=status)]
                with self.assertRaises(runner.RunnerError) as caught:
                    runner.activate(gh, self.record)
                self.assertIn("42", str(caught.exception))
                self.assertEqual(gh.writes, [])
                self.assertFalse(any(method != "GET" for method, _ in gh.requests))

    def test_main_change_between_checks_prevents_switch(self):
        with mock.patch.object(self.gh, "main_sha", side_effect=["a" * 40, "b" * 40]):
            with self.assertRaises(runner.RunnerError):
                runner.activate(self.gh, self.record)
        self.assertEqual(self.gh.writes, [])

    def test_clear_gates_switch_but_do_not_claim_execution(self):
        result = runner.activate(self.gh, self.record)
        self.assertEqual(self.gh.writes, ["mac"])
        self.assertFalse(result["execution_proven"])
        self.assertEqual(result["jobs_dispatched"], 0)
        self.assertFalse(any("dispatch" in path or "cancel" in path for _, path in self.gh.requests))

    def test_hosted_rollback_does_not_stop_or_replay_jobs(self):
        self.gh.current = "mac"
        with mock.patch.object(runner, "command", side_effect=AssertionError("process mutation")):
            result = runner.activate(self.gh, None, hosted=True)
        self.assertEqual(self.gh.writes, ["hosted"])
        self.assertEqual(result["selector"], "hosted")
        self.gh.current = "mac"
        self.gh.rows = [active()]
        with self.assertRaises(runner.RunnerError):
            runner.activate(self.gh, None, hosted=True)
        self.assertEqual(self.gh.writes, ["hosted"])

    def test_incomplete_api_inventory_fails_closed(self):
        gh = runner.GitHub({})
        with mock.patch.object(gh, "api", return_value={"total_count": 1, "workflow_runs": []}):
            with self.assertRaises(runner.RunnerError):
                gh.collection(runner.API + "/actions/runs?status=queued", "workflow_runs")

    def test_cancel_flag_requires_explicit_transition_mode(self):
        with contextlib.redirect_stderr(io.StringIO()), \
                mock.patch.object(runner, "command", side_effect=AssertionError("command")), \
                self.assertRaises(SystemExit) as caught:
            runner.main(["--cancel-unstarted"])
        self.assertEqual(caught.exception.code, 2)

    def test_opt_in_cancels_only_confirmed_unstarted_runs_and_clears_queue(self):
        self.gh.rows = [active(), active(43, status="waiting", path="gs_quant_paper.yml")]
        result = runner.activate(self.gh, self.record, cancel_unstarted=True)
        self.assertEqual(result["cancel_requested_ids"], [42, 43])
        self.assertEqual(result["cancelled_ids"], [42, 43])
        self.assertEqual(self.gh.writes, ["mac"])
        self.assertFalse(result["execution_proven"])
        self.assertEqual([path for method, path in self.gh.requests if method == "POST"],
                         [runner.API + "/actions/runs/42/cancel", runner.API + "/actions/runs/43/cancel"])

    def test_any_running_candidate_blocks_all_cancellations(self):
        self.gh.rows = [active(), active(43, status="in_progress")]
        with self.assertRaises(runner.RunnerError):
            runner.activate(self.gh, self.record, cancel_unstarted=True)
        self.assertFalse(any(method == "POST" for method, _ in self.gh.requests))
        self.assertEqual(self.gh.writes, [])

    def test_unknown_origin_or_pr_event_is_never_cancelled(self):
        for changes in ({"repository": None}, {"head_repository": None}, {"event": "pull_request"},
                        {"head_branch": "feature"}, {"head_repository": {"full_name": "other/fork"}}):
            with self.subTest(changes=changes):
                gh = FakeGitHub()
                candidate = active()
                candidate.update(changes)
                gh.rows = [candidate]
                report = {"cancel_requested_ids": [], "cancelled_ids": []}
                with self.assertRaises(runner.RunnerError):
                    runner.cancel_idle_runs(gh, report)
                self.assertEqual(report["cancel_requested_ids"], [])
                self.assertFalse(any(method == "POST" for method, _ in gh.requests))

    def test_started_or_completed_job_steps_prevent_cancellation(self):
        for job in (
            {"run_id": 42, "status": "queued", "started_at": "2026-12-07T21:00:00Z", "steps": []},
            {"run_id": 42, "status": "in_progress", "started_at": None, "steps": []},
            {"run_id": 42, "status": "queued", "started_at": None,
             "steps": [{"status": "completed", "conclusion": "success"}]},
            {"run_id": 42, "status": "queued", "steps": []},
        ):
            with self.subTest(job=job):
                gh = FakeGitHub()
                gh.rows, gh.jobs = [active()], [job]
                with self.assertRaises(runner.RunnerError):
                    runner.activate(gh, self.record, cancel_unstarted=True)
                self.assertFalse(any(method == "POST" for method, _ in gh.requests))
                self.assertEqual(gh.writes, [])

    def test_run_start_on_last_read_prevents_cancellation(self):
        self.gh.rows = [active()]
        original = self.gh.api
        reads = 0

        def api(endpoint, **kwargs):
            nonlocal reads
            if endpoint.endswith("/actions/runs/42"):
                reads += 1
                if reads == 3:
                    self.gh.rows[0]["status"] = "in_progress"
            return original(endpoint, **kwargs)

        with mock.patch.object(self.gh, "api", side_effect=api), self.assertRaises(runner.RunnerError):
            runner.activate(self.gh, self.record, cancel_unstarted=True)
        self.assertFalse(any(method == "POST" for method, _ in self.gh.requests))
        self.assertEqual(self.gh.writes, [])

    def test_cancellation_timeout_keeps_selector_and_reports_unconfirmed_requests(self):
        self.gh.rows = [active()]
        report = {"cancel_requested_ids": [], "cancelled_ids": []}
        with mock.patch.object(runner.time, "monotonic", side_effect=[0, 46]), \
                self.assertRaises(runner.RunnerError):
            runner.activate(self.gh, self.record, cancel_unstarted=True, cancellation_report=report)
        self.assertEqual(report, {"cancel_requested_ids": [42], "cancelled_ids": []})
        self.assertEqual(self.gh.writes, [])


if __name__ == "__main__":
    unittest.main()
