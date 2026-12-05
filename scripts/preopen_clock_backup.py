"""Wake the existing operator only during a verified, source-ready pre-open.

No prices, orders, ledgers or locks are written here. The original operator
remains the only writer and independently enforces the exchange clock.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from forward_open_il039 import market_window
from market_data.health import inspect_source

ACTIVE_STATUSES = ("queued", "in_progress", "requested", "pending", "waiting", "action_required")

def decision(now, market, source, health, lock, runs):
    """Return a reason; only `wake` permits dispatch of the same operator."""
    if now.tzinfo is None:
        raise ValueError("Timezone-aware clock required")
    if not market:
        return "exchange_closed"
    opening = market["open"]
    if not opening - timedelta(minutes=90) <= now < opening - timedelta(minutes=15):
        return "outside_backup_window"
    previous = market["previous"]
    missing = source.get("missing_symbols")
    base = source.get("sha256")
    effective = source.get("effective_sha256")
    view = source.get("view_sha256")
    if (source.get("status") != "snapshot_verified" or
            source.get("expected_session") != previous or
            not isinstance(missing, list) or "SPY" in missing or
            not isinstance(base, str) or len(base) != 64 or
            not isinstance(effective, str) or len(effective) != 64 or
            not isinstance(view, str) or len(view) != 64):
        return "source_not_verified"
    if (health.get("status") != "snapshot_verified" or health.get("expected_session") != previous or
            health.get("sha256") != base or health.get("effective_sha256") != effective or
            health.get("view_sha256") != view):
        return "pipeline_health_not_current"
    if lock is not None:
        if not isinstance(lock, dict) or not isinstance(lock.get("session"), str):
            raise ValueError("Malformed existing lock")
        if lock["session"] == market["session"]:
            return "preopen_lock_exists"
        if lock["session"] > market["session"]:
            raise ValueError("Future lock cannot be replaced")
    if not isinstance(runs, list) or any(not isinstance(run, dict) or "status" not in run for run in runs):
        raise ValueError("Cannot verify existing operator runs")
    # Unknown or future GitHub statuses also block a second operator.
    if any(run["status"] != "completed" for run in runs):
        return "operator_already_running"
    return "wake"


def gh_json(*args):
    result = subprocess.run(["gh", *args], check=True, text=True, capture_output=True, timeout=30)
    return json.loads(result.stdout)


def active_operator_runs():
    # Filter each nonterminal status server-side: a long running observer must
    # not disappear behind a page of newer completed test runs.
    root = "repos/idealab2026/laboratorio-cuantitativo/actions/workflows/operational-clock.yml/runs"
    runs = []
    for status in ACTIVE_STATUSES:
        result = gh_json("api", root + "?per_page=1&status=" + status)
        if not isinstance(result.get("total_count"), int) or not isinstance(result.get("workflow_runs"), list):
            raise ValueError("Invalid operator inventory response")
        if result["total_count"]:
            runs.append({"status": status})
    return runs


def run():
    if os.environ.get("GITHUB_REPOSITORY") != "idealab2026/laboratorio-cuantitativo":
        raise ValueError("Unexpected repository")
    event_name = os.environ.get("GITHUB_EVENT_NAME")
    if event_name == "workflow_run":
        event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text(encoding="utf-8"))
        parent = event.get("workflow_run") or {}
        if (parent.get("event") != "schedule" or parent.get("conclusion") != "success" or
                parent.get("head_branch") != "main" or
                parent.get("name") != "Auditoria y publicacion institucional"):
            raise ValueError("Untrusted or unsuccessful parent audit")
    elif event_name in ("workflow_dispatch", "schedule"):
        if os.environ.get("GITHUB_REF") != "refs/heads/main":
            raise ValueError("Independent backup requires the main branch")
    else:
        raise ValueError("Backup requires an audited, scheduled or authorized manual event")
    now = datetime.now(timezone.utc)
    market = market_window(now)
    if not market:
        return {"status": "exchange_closed"}
    source = inspect_source(ROOT / "market_data/snapshots", market["previous"], now=now)
    health = json.loads((ROOT / "market_data/source_health.json").read_text(encoding="utf-8"))
    lock_path = ROOT / "forward_open_state/global-lock.json"
    lock = json.loads(lock_path.read_text(encoding="utf-8")) if lock_path.exists() else None
    # Avoid GitHub API calls when the source, lock or real clock already rules
    # out a wake. No missing/failed input is converted into permission to run.
    status = decision(now, market, source, health, lock, [])
    if status != "wake":
        return {"status": status, "session": market["session"]}
    runs = active_operator_runs()
    status = decision(now, market, source, health, lock, runs)
    if status != "wake":
        return {"status": status, "session": market["session"]}
    # A slow API call cannot move the dispatch past its conservative window.
    again = datetime.now(timezone.utc)
    status = decision(again, market_window(again), source, health, lock, runs)
    if status != "wake":
        return {"status": status, "session": market["session"]}
    sent = subprocess.run(["gh", "workflow", "run", "operational-clock.yml", "--repo",
                           "idealab2026/laboratorio-cuantitativo", "--ref", "main",
                           "-f", "stage=auto"], check=True, text=True, capture_output=True, timeout=30)
    return {"status": "operator_dispatched", "session": market["session"],
            "run_url": sent.stdout.strip() or None}


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True))
