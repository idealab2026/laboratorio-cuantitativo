import json
import re
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

from market_data.health import inspect_source, verified_capture_parent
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

    def test_completed_run_requires_the_matching_timely_verified_capture(self):
        day = "2026-10-27"
        now = datetime(2026, 10, 27, 23, 10, tzinfo=timezone.utc)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "snapshots"
            row = {"date": day, "open": 100., "high": 102., "low": 99., "close": 101., "volume": 1.}
            write_immutable(root, make_snapshot(day, [f"S{i:03d}" for i in range(503)],
                            {"SPY": row}, captured_at_utc=day + "T23:00:00Z"))
            path = root.parent / "source_health.json"
            receipt = dict(inspect_source(root, day, now=now), run_id="42", trigger_event="workflow_dispatch")
            path.write_text(json.dumps(receipt))
            self.assertTrue(verified_capture_parent(root, "42", now=now))
            self.assertFalse(verified_capture_parent(root, "41", now=now))
            self.assertFalse(verified_capture_parent(root, "42", now=datetime(2026, 10, 28, 14, tzinfo=timezone.utc)))
            self.assertFalse(verified_capture_parent(root, "42", now=datetime(2026, 10, 28, 23, tzinfo=timezone.utc)))
            path.write_text(json.dumps(dict(receipt, trigger_event="push_mark_only_recovery")))
            self.assertFalse(verified_capture_parent(root, "42", now=now))
            for invalid in ({"view_sha256": "wrong"}, {"status": "snapshot_absent"}):
                path.write_text(json.dumps(dict(receipt, **invalid)))
                with self.assertRaisesRegex(ValueError, "published market view"):
                    verified_capture_parent(root, "42", now=now)

    def test_independent_consumers_gate_the_writer_on_the_parent_receipt(self):
        root = Path(__file__).resolve().parents[2] / ".github/workflows"
        for name in ("genetic_sp500", "multi_agent_paper"):
            text = (root / f"{name}.yml").read_text()
            self.assertIn("workflows: [MIDAS common XNYS OHLC capture]", text)
            self.assertIn("github.event.workflow_run.head_repository.full_name == github.repository", text)
            self.assertIn("github.event.workflow_run.head_branch == 'main'", text)
            self.assertIn('python market_data/health.py --completed-run "$PARENT_RUN_ID"', text)
            self.assertIn("steps.parent_capture.outputs.verified == 'true'", text)
        pages = (root / "pages.yml").read_text()
        self.assertIn("github.event.workflow_run.name == 'MIDAS original SP500 genetic agent' && "
                      "github.event.workflow_run.event == 'workflow_run' && "
                      "github.event.workflow_run.conclusion == 'success'", pages)
        genetic = (root / "genetic_sp500.yml").read_text()
        self.assertIn("vars.GENETIC_PUBLIC_ACTIVE == 'true'", genetic)
        self.assertIn("steps.parent_capture.outputs.verified == 'true' || inputs.mode == 'trade'", genetic)
        debate = (root / "multi_agent_paper.yml").read_text()
        self.assertIn("vars.MIDAS_YAHOO_RIGHTS_CONFIRMED == 'true'", debate)
        self.assertIn("if: steps.source.outcome == 'success'\n        run: python multi_agent/run.py --daily", debate)

    def test_debate_release_validates_without_advancing_a_paper_session(self):
        path = Path(__file__).resolve().parents[2] / ".github/workflows/multi_agent_paper.yml"
        workflow = path.read_text()
        triggers, jobs = workflow.split("\njobs:", 1)
        self.assertIn("multi_agent/run.py", triggers.split("  push:", 1)[1].split("  schedule:", 1)[0])
        validation, writer = jobs.split("\n  paper:", 1)
        self.assertIn("python multi_agent/run.py --check", validation)
        self.assertNotIn("--daily", validation)
        guard = writer.split("    concurrency:", 1)[0]
        self.assertNotIn("'push'", guard)
        for event in ("workflow_run", "schedule", "workflow_dispatch"):
            self.assertIn(f"github.event_name == '{event}'", guard)
        self.assertIn("needs: validate", guard)
        self.assertIn("python market_data/health.py --eligible", writer)

    def test_contract_ci_covers_all_coordinated_workflow_changes(self):
        root = Path(__file__).resolve().parents[2]
        ci = (root / ".github/workflows/market_data_contract_ci.yml").read_text()
        self.assertIn("pull_request:", ci)
        self.assertIn("python -m unittest discover -s market_data/tests -v", ci)
        for name in ["market_data_xnys", "classic_sp500", "buy_the_dip_strategy", "capital_cycle", "weekly_ml_daily", "timesfm_daily", "timesfm_one_day", "tfg_ahp_forward_daily", "gs_quant_paper", "genetic_sp500", "multi_agent_paper", "public-market"]:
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
                              ("genetic_sp500", "genetic"), ("multi_agent_paper", "validate"),
                              ("gs_quant_paper", "cohort"), ("public-market", "validate")]:
            target = (root / (".github/workflows/" + filename + ".yml")).read_text()
            condition = re.search(r"\n  " + job + r":\n    if: >-\n(.*?)    runs-on:", target, re.S)
            self.assertIsNotNone(condition, filename)
            self.assertIn("github.event_name != 'workflow_run'", condition[1])
            self.assertIn("github.event.workflow_run.conclusion == 'success'", condition[1])
            self.assertIn("!contains(fromJSON('" + markers + "'), github.event.workflow_run.display_title)", condition[1])
