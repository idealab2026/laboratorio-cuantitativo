import unittest
from pathlib import Path


class PublishWorkflowSyntaxTests(unittest.TestCase):
    def test_timesfm_weekly_installs_calendar_before_shared_tests(self):
        root = Path(__file__).resolve().parents[2] / ".github/workflows"
        text = (root / "timesfm_weekly.yml").read_text(encoding="utf-8")
        install = text.index("python -m pip install -r timesfm_strategy/requirements-daily.txt")
        tests = text.index("python -m unittest discover -s timesfm_strategy/tests")
        heavy = text.index("python -m pip install -r timesfm_strategy/requirements-weekly.txt")
        self.assertLess(install, tests)
        self.assertLess(tests, heavy)

    def test_pull_requests_do_not_share_production_writer_queues(self):
        root = Path(__file__).resolve().parents[2] / ".github/workflows"
        groups = {
            "classic_sp500": "midas-classic-sp500",
            "classic_passive_recovery": "midas-classic-sp500",
            "recover_held_marks": "midas-common-xnys-snapshot",
            "timesfm_daily": "midas-timesfm-eur",
            "timesfm_one_day": "midas-timesfm-eur",
            "timesfm_weekly": "midas-timesfm-eur",
            "weekly_ml_daily": "midas-weekly-ml",
            "buy_the_dip_strategy": "midas-buy-the-dip",
            "capital_cycle": "midas-capital-cycle",
            "tfg_ahp_forward_daily": "midas-tfg-corrected",
        }
        for name, group in groups.items():
            with self.subTest(workflow=name):
                text = (root / (name + ".yml")).read_text(encoding="utf-8")
                self.assertIn("github.event_name == 'pull_request' && format('midas-ci-{0}-{1}', github.workflow, github.event.pull_request.number) || '" + group + "'", text)
                self.assertIn("cancel-in-progress: false", text)

    def test_all_state_writers_use_shared_publish_helper(self):
        root = Path(__file__).resolve().parents[2]
        workflows = [
            root / ".github/workflows/paper_us.yml",
            root / ".github/workflows/capital_cycle.yml",
            root / ".github/workflows/tfm_es.yml",
            root / ".github/workflows/buy_the_dip_strategy.yml",
            root / ".github/workflows/weekly_ml.yml",
            root / ".github/workflows/tfg_ahp.yml",
        ]
        for path in workflows:
            text = path.read_text(encoding="utf-8")
            self.assertIn("strategy_comparison/publish_state.py", text, str(path))
            self.assertNotIn("\n            git push", text, str(path))

    def test_publish_state_shell_continuations_are_single_backslashes(self):
        root = Path(__file__).resolve().parents[2]
        workflows = [
            root / ".github/workflows/paper_us.yml",
            root / ".github/workflows/capital_cycle.yml",
            root / ".github/workflows/tfm_es.yml",
        ]
        for path in workflows:
            text = path.read_text(encoding="utf-8")
            lines = text.splitlines()
            for index, line in enumerate(lines):
                if "publish_state.py" not in line:
                    continue
                block = lines[index:index + 6]
                self.assertTrue(block, str(path))
                for continuation in block[:-1]:
                    if continuation.strip():
                        self.assertFalse(
                            continuation.rstrip().endswith("\\\\"),
                            f"{path}: double shell escape in {continuation!r}",
                        )


if __name__ == "__main__":
    unittest.main()
