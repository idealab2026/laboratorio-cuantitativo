"""Protect trusted-runner routing and the original economic writer boundaries."""
from __future__ import annotations

import itertools
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = ROOT / ".github/workflows"
JOBS = {
    "operational-clock": ("market-clock", "market-close"),
    "preopen-clock-backup": ("backup",),
    "operational-status": ("check",),
    "market_data_xnys": ("capture", "recover-expired-marks", "source-health"),
    "recover_held_marks": ("recover",),
    "classic_sp500": ("classic",),
    "classic_passive_recovery": ("passive-recover",),
    "buy_the_dip_strategy": ("buy-the-dip",),
    "capital_cycle": ("capital-cycle",),
    "weekly_ml_daily": ("daily",),
    "weekly_ml": ("weekly",),
    "timesfm_daily": ("paper-daily",),
    "timesfm_one_day": ("timesfm-one-day",),
    "timesfm_weekly": ("timesfm-weekly",),
    "tfg_ahp": ("tfg",),
    "tfg_ahp_forward_daily": ("ahp-forward",),
    "gs_quant_paper": ("cohort",),
    "multi_agent_paper": ("validate", "paper"),
    "genetic_sp500": ("genetic",),
}
PRODUCTION_GROUPS = {
    "preopen-clock-backup": "midas-preopen-backup-",
    "market_data_xnys": "midas-common-xnys-snapshot",
    "recover_held_marks": "midas-common-xnys-snapshot",
    "classic_sp500": "midas-classic-sp500",
    "classic_passive_recovery": "midas-classic-sp500",
    "buy_the_dip_strategy": "midas-buy-the-dip",
    "capital_cycle": "midas-capital-cycle",
    "weekly_ml_daily": "midas-weekly-ml",
    "weekly_ml": "midas-weekly-ml",
    "timesfm_daily": "midas-timesfm-eur",
    "timesfm_one_day": "midas-timesfm-eur",
    "timesfm_weekly": "midas-timesfm-eur",
    "tfg_ahp": "midas-tfg-corrected",
    "tfg_ahp_forward_daily": "midas-tfg-corrected",
    "gs_quant_paper": "midas-clock-production",
    "genetic_sp500": "midas-original-genetic-",
}


def workflow(name):
    return (WORKFLOWS / (name + ".yml")).read_text(encoding="utf-8")


def job_blocks(text):
    """Read job boundaries without adding a YAML runtime dependency."""
    jobs = text.split("\njobs:\n", 1)[1]
    matches = list(re.finditer(r"^  ([\w-]+):\s*$", jobs, re.M))
    return {
        match[1]: jobs[match.end():matches[i + 1].start() if i + 1 < len(matches) else len(jobs)]
        for i, match in enumerate(matches)
    }


def evaluate_route(expression, context):
    """Evaluate the small Actions boolean/string subset used by runs-on.

    This interprets the expression under test, rather than duplicating its
    predicate in a production helper. Unknown syntax fails the contract test.
    """
    match = re.fullmatch(r"\$\{\{\s*fromJSON\((.*)\)\s*\}\}", expression)
    if not match:
        raise ValueError("Expected a JSON runner-label expression")
    source = match[1]
    token_re = re.compile(r"\s*('(?:[^']|'')*'|[A-Za-z_][\w.]*|==|!=|&&|\|\|)")
    tokens = []
    position = 0
    while position < len(source):
        found = token_re.match(source, position)
        if not found:
            if source[position:].strip():
                raise ValueError("Unsupported routing syntax")
            break
        tokens.append(found[1])
        position = found.end()
    index = 0

    def value():
        nonlocal index
        token = tokens[index]
        index += 1
        if token.startswith("'"):
            return token[1:-1].replace("''", "'")
        return context.get(token, "")

    def comparison():
        nonlocal index
        left = value()
        if index < len(tokens) and tokens[index] in ("==", "!="):
            operation = tokens[index]
            index += 1
            right = value()
            # Actions compares strings without case sensitivity.
            if isinstance(left, str) and isinstance(right, str):
                left, right = left.casefold(), right.casefold()
            return left == right if operation == "==" else left != right
        return left

    def conjunction():
        nonlocal index
        left = comparison()
        while index < len(tokens) and tokens[index] == "&&":
            index += 1
            right = comparison()
            left = right if left else left
        return left

    result = conjunction()
    while index < len(tokens) and tokens[index] == "||":
        index += 1
        right = conjunction()
        result = result if result else right
    if index != len(tokens):
        raise ValueError("Incomplete routing expression")
    return json.loads(result)


class MacRunnerRoutingContract(unittest.TestCase):
    def test_only_explicitly_selected_trusted_main_can_use_the_mac(self):
        for name, expected_jobs in JOBS.items():
            blocks = job_blocks(workflow(name))
            actual_jobs = {job for job, block in blocks.items() if "runs-on:" in block}
            self.assertEqual(actual_jobs, set(expected_jobs), name)
            for job in expected_jobs:
                match = re.search(r"^    runs-on: (.+)$", blocks[job], re.M)
                self.assertIsNotNone(match, (name, job))
                for repository, ref, event, selected in itertools.product(
                    ("idealab2026/laboratorio-cuantitativo", "external/fork"),
                    ("refs/heads/main", "refs/heads/feature", "refs/pull/12/merge", "refs/tags/main"),
                    ("schedule", "push", "workflow_dispatch", "workflow_run", "pull_request", "pull_request_target"),
                    ("", "github", "mac"),
                ):
                    context = {"github.repository": repository, "github.ref": ref,
                               "github.event_name": event, "vars.MIDAS_EXECUTION_RUNNER": selected}
                    permitted = (repository == "idealab2026/laboratorio-cuantitativo"
                                 and ref == "refs/heads/main" and selected == "mac"
                                 and event in {"schedule", "push", "workflow_dispatch", "workflow_run"})
                    expected = ["self-hosted", "macOS", "midas"] if permitted else ["ubuntu-latest"]
                    with self.subTest(workflow=name, job=job, **context):
                        self.assertEqual(evaluate_route(match[1], context), expected)

    def test_dedicated_ci_workflows_stay_on_hosted_runners(self):
        for name in ("genetic_sp500_ci", "market_data_contract_ci", "tfg_ahp_ci",
                     "tfm_shadow_ci", "weekly_ml_ci"):
            text = workflow(name)
            self.assertNotIn("self-hosted", text, name)
            self.assertNotIn("MIDAS_EXECUTION_RUNNER", text, name)

    def test_mac_and_hosted_jobs_keep_the_same_economic_writer_groups(self):
        for name, expected in PRODUCTION_GROUPS.items():
            text = workflow(name)
            groups = re.findall(r"^\s+group: (.+)$", text, re.M)
            self.assertEqual(len(groups), 1, name)
            self.assertIn(expected, groups[0], name)
            self.assertNotIn("MIDAS_EXECUTION_RUNNER", groups[0], name)
            self.assertIn("cancel-in-progress: false", text, name)
        clock = workflow("operational-clock")
        self.assertIn("group: midas-clock-${{ github.event_name == 'pull_request' && format('ci-{0}', github.event.pull_request.number) || 'production' }}", clock)
        debate = workflow("multi_agent_paper")
        self.assertIn("group: midas-idea-lab-debate-alpha", debate)
        self.assertIn("group: midas-clock-production", debate)
        self.assertNotRegex(clock + debate, r"group:.*MIDAS_EXECUTION_RUNNER")

    def test_every_mac_job_isolates_packages_before_any_installation(self):
        for name, jobs in JOBS.items():
            for job in jobs:
                block = job_blocks(workflow(name))[job]
                with self.subTest(workflow=name, job=job):
                    self.assertEqual(block.count("python -m venv"), 1)
                    self.assertLess(block.index("actions/setup-python@"), block.index("python -m venv"))
                    self.assertLess(block.index("python -m venv"), block.index("pip install"))
                    self.assertIn("runner.environment == 'self-hosted' && runner.os == 'macOS'", block)
                    self.assertIn('>> "$GITHUB_PATH"', block)
                    self.assertIn('>> "$GITHUB_ENV"', block)

    def test_venv_creation_is_unique_and_preserves_existing_runner_files(self):
        block = job_blocks(workflow("operational-clock"))["market-clock"]
        isolated = block.split("      - name: Isolate Python packages on the Mac runner\n", 1)[1]
        body = isolated.split("        run: |\n", 1)[1].split("      - ", 1)[0]
        script = "\n".join(line[10:] for line in body.splitlines() if line.strip())
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            marker = root / "unrelated-runner-file"
            marker.write_text("preserve")
            paths, envfile = root / "paths", root / "environment"
            env = dict(os.environ, RUNNER_TEMP=directory, GITHUB_JOB="clock",
                       GITHUB_RUN_ID="123", GITHUB_RUN_ATTEMPT="1",
                       GITHUB_PATH=str(paths), GITHUB_ENV=str(envfile))
            for _ in range(2):
                subprocess.run(["bash", "-euo", "pipefail", "-c", script], env=env,
                               check=True, capture_output=True, text=True, timeout=60)
            created = paths.read_text().splitlines()
            self.assertEqual(len(set(created)), 2)
            for location in created:
                bindir = Path(location)
                self.assertEqual(bindir.parent.parent, root)
                self.assertTrue((bindir / "python").exists())
                self.assertIn("VIRTUAL_ENV=" + str(bindir.parent), envfile.read_text().splitlines())
            self.assertEqual(marker.read_text(), "preserve")

    def test_weekly_ml_uses_platform_appropriate_tensorflow_and_openmp(self):
        requirements = (ROOT / "weekly_ml/requirements-live.txt").read_text()
        tensorflow = [line for line in requirements.splitlines() if line.startswith("tensorflow")]
        self.assertEqual(set(tensorflow), {
            'tensorflow-cpu==2.21.0; sys_platform != "darwin"',
            'tensorflow==2.21.0; sys_platform == "darwin"',
        })
        text = workflow("weekly_ml")
        linux = text.split("      - name: Install Linux OpenMP runtime\n", 1)[1].split("      - ", 1)[0]
        mac = text.split("      - name: Verify native Mac ML prerequisites\n", 1)[1].split("      - ", 1)[0]
        self.assertIn("if: runner.os == 'Linux'", linux)
        self.assertIn("apt-get install -y libgomp1", linux)
        self.assertIn("if: runner.os == 'macOS'", mac)
        self.assertNotIn("apt-get", mac)
        self.assertIn('"$(uname -m)" != arm64', mac)
        self.assertIn("libomp.dylib", mac)


if __name__ == "__main__":
    unittest.main()
