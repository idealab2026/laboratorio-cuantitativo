import json
import re
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from market_data.publish_health import summarize, refresh_observed
from market_data.revisions import append_missing
from market_data.snapshot import make_snapshot, write_immutable


class PipelineHealthTests(unittest.TestCase):
    def test_source_validity_does_not_hide_failed_or_paused_consumers(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            day = "2026-10-27"
            row = {"date": day, "open": 100., "high": 102., "low": 99., "close": 101., "volume": 1.}
            record = make_snapshot(day, [f"S{i:03d}" for i in range(503)], {"SPY": row},
                                   captured_at_utc=day + "T23:00:00Z")
            write_immutable(root / "market_data/snapshots", record)
            path = root / "classic_sp500_state/ledger.json"
            path.parent.mkdir()
            path.write_text(json.dumps({"last_session": day, "books": {
                "one": {"equity": [{"date": day}]},
                "two": {"equity": [{"date": "2026-10-26"}], "paused_missing_quotes": {"since": day}}
            }}))
            result = summarize(root, day, {"consume-classic_sp500": {"result": "failure"}},
                               now=datetime(2026, 10, 28, tzinfo=timezone.utc))
            self.assertEqual(result["status"], "snapshot_verified")
            classic = result["consumers"]["classic_sp500"]
            self.assertEqual(classic["workflow_outcome"], "failure")
            self.assertEqual(classic["updated_books"], 1)
            self.assertEqual(classic["paused_books"], 1)
            self.assertEqual(classic["paused_book_ids"], ["two"])
            self.assertIsNone(result["consumers"]["weekly_ml_daily"]["updated_books"])

    def test_late_recovery_refreshes_observations_without_rewriting_run_outcome(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            day = "2026-10-27"
            row = {"date": day, "open": 100., "high": 102., "low": 99.,
                   "close": 101., "volume": 1.}
            snapshots = root / "market_data/snapshots"
            record = make_snapshot(day, [f"S{i:03d}" for i in range(503)],
                                   {"SPY": row}, captured_at_utc=day + "T23:00:00Z")
            write_immutable(snapshots, record)
            path = root / "classic_sp500_state/ledger.json"
            path.parent.mkdir()
            path.write_text(json.dumps({"last_session": day, "books": {
                "one": {"equity": [{"date": "2026-10-26"}],
                        "paused_missing_quotes": {"since": day}}}}))
            before = summarize(root, day, {"consume-classic_sp500": {"result": "failure"}},
                               now=datetime(2026, 10, 28, tzinfo=timezone.utc))
            before.update(run_id="original", trigger_event="schedule")
            append_missing(snapshots, day, {"S000": row},
                           captured_at_utc="2026-10-28T01:00:00Z")
            path.write_text(json.dumps({"last_session": day, "books": {
                "one": {"equity": [{"date": day}]}}}))
            now = datetime(2026, 10, 28, 2, tzinfo=timezone.utc)
            after = refresh_observed(root, before, now=now, run_id="recovery")
            self.assertEqual(after["coverage"]["observed"], 2)
            self.assertEqual(after["consumers"]["classic_sp500"]["paused_books"], 0)
            self.assertEqual(after["consumers"]["classic_sp500"]["workflow_outcome"], "failure")
            self.assertEqual(after["run_id"], "original")
            self.assertEqual(after["recovery_run_id"], "recovery")
            self.assertEqual(after["pipeline_checked_at_utc"], before["checked_at_utc"])
            self.assertEqual(refresh_observed(root, after, now=now, run_id="retry"), after)

    def test_pipeline_calls_are_gated_by_publication_and_pr_never_captures(self):
        root = Path(__file__).resolve().parents[2]
        workflow = (root / ".github/workflows/market_data_xnys.yml").read_text()
        self.assertIn("steps.capture.outputs.captured == 'true'", workflow)
        self.assertIn("needs.capture.outputs.published == 'success'", workflow)
        # A PR cannot replace a queued scheduled capture in GitHub's shared
        # concurrency group; all non-PR writers keep the same production lock.
        self.assertIn("github.event_name == 'pull_request' && format('midas-common-xnys-pr-{0}', github.event.pull_request.number) || 'midas-common-xnys-snapshot'", workflow)
        # A PR runs the checks but must never capture, publish, or run paper
        # consumers. Only explicitly named production events can capture.
        self.assertIn("github.event_name == 'schedule' || github.event_name == 'workflow_run' || github.event_name == 'push' || (github.event_name == 'workflow_dispatch' && inputs.capture_session)", workflow)
        for name in ["classic_sp500", "buy_the_dip_strategy", "capital_cycle", "weekly_ml_daily", "timesfm_daily", "timesfm_one_day"]:
            target = (root / (".github/workflows/" + name + ".yml")).read_text()
            self.assertIn("workflow_call:", target)
            self.assertIn("python market_data/health.py --eligible", target)
            if name in {"timesfm_daily", "timesfm_one_day"}:
                # TimesFM checks the PR ref only on PR events; all other events,
                # including a coordinated capture, read the published main.
                self.assertIn("github.event_name == 'pull_request' && github.ref || 'main'", target)
            else:
                self.assertIn("inputs.common_capture && 'main' || github.ref", target)
            self.assertIn("uses: ./.github/workflows/" + name + ".yml", workflow)

    def test_contract_ci_covers_all_coordinated_workflow_changes(self):
        root = Path(__file__).resolve().parents[2]
        ci = (root / ".github/workflows/market_data_contract_ci.yml").read_text()
        self.assertIn("pull_request:", ci)
        self.assertIn("python -m unittest discover -s market_data/tests -v", ci)
        for name in ["market_data_xnys", "classic_sp500", "buy_the_dip_strategy", "capital_cycle", "weekly_ml_daily", "timesfm_daily", "timesfm_one_day", "tfg_ahp_forward_daily", "gs_quant_paper", "public-market"]:
            self.assertIn(".github/workflows/" + name + ".yml", ci)
        for directory in ["market_data", "classic_sp500", "buy_the_dip_strategy", "capital_cycle", "weekly_ml", "timesfm_strategy", "strategy_comparison"]:
            self.assertIn(directory + "/**", ci)

    def test_external_consumers_reject_preflight_and_source_only_parent_runs(self):
        root = Path(__file__).resolve().parents[2]
        workflow = (root / ".github/workflows/market_data_xnys.yml").read_text()
        run_name = workflow.split("\non:", 1)[0]
        self.assertIn("github.event_name == 'workflow_dispatch' && !inputs.capture_session", run_name)
        self.assertIn("github.event_name == 'push'", run_name)
        markers = '["MIDAS XNYS preflight","MIDAS XNYS source-only recovery"]'
        for marker in json.loads(markers):
            self.assertIn(marker, run_name)
        for filename, job in [("tfg_ahp_forward_daily", "ahp-forward"),
                              ("gs_quant_paper", "cohort"), ("public-market", "validate")]:
            target = (root / (".github/workflows/" + filename + ".yml")).read_text()
            condition = re.search(r"\n  " + job + r":\n    if: >-\n(.*?)    runs-on:", target, re.S)
            self.assertIsNotNone(condition, filename)
            self.assertIn("github.event_name != 'workflow_run'", condition[1])
            self.assertIn("github.event.workflow_run.conclusion == 'success'", condition[1])
            self.assertIn("!contains(fromJSON('" + markers + "'), github.event.workflow_run.display_title)", condition[1])
