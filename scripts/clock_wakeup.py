"""Mac watchdog that wakes the existing institutional workflows on main.

Only dispatches workflows. Source, lock, quote and settlement validation stays
inside the existing operator. No market data or campaign ledger is written.
"""
from __future__ import annotations

import argparse
import base64
import fcntl
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from forward_open_il039 import market_window, timestamp
from operational_clock import verify_prepared_lock
from preopen_clock_backup import ACTIVE_STATUSES, decision
from timesfm_strategy.run import calendar

REPO = "idealab2026/laboratorio-cuantitativo"
API = "repos/" + REPO
CLOCK = "operational-clock.yml"
BACKUP = "preopen-clock-backup.yml"
CAPTURE = "market_data_xnys.yml"


def command(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True, timeout=30).stdout


def api(path):
    return json.loads(command("gh", "api", API + "/" + path))


def remote_file(path):
    record = api("contents/" + path + "?ref=main")
    return json.loads(base64.b64decode(record["content"], validate=False))


def active(workflow):
    # Query every nonterminal state. A long-running watcher must never fall
    # outside an arbitrary page of more recent, completed jobs.
    for status in ACTIVE_STATUSES:
        runs = api("actions/workflows/" + workflow + "/runs?branch=main&status=" + status + "&per_page=1")
        if type(runs.get("total_count")) is not int or not isinstance(runs.get("workflow_runs"), list):
            raise ValueError("Invalid workflow inventory")
        if runs["total_count"]:
            return True
    return False


def operating_phase(now, market):
    if not market:
        return None
    opening, closing = market["open"], market["close"]
    # The backup starts the same operator, which can arm its <=80-minute
    # opening watcher. Allow setup time while staying in the backup window.
    if opening - timedelta(minutes=75) <= now < opening - timedelta(minutes=15):
        return "preopen"
    if opening <= now < closing - timedelta(minutes=65):
        return "intraday"
    if closing - timedelta(minutes=65) <= now < closing - timedelta(minutes=10):
        return "preclose"
    return None


def save(path, state):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(state, sort_keys=True, indent=2) + "\n")
    os.replace(temporary, path)


def dispatch(state, path, key, workflow, fields, now):
    requests = state.setdefault("requests", {})
    if key in requests:
        return {"status": "already_requested", "key": key}
    # Persist intent BEFORE calling GitHub. An ambiguous timeout never causes
    # a duplicate dispatch. The existing monitoring task reconciles failures.
    requests[key] = {"workflow": workflow, "requested_at_utc": timestamp(now), "status": "intent"}
    save(path, state)
    args = ["gh", "workflow", "run", workflow, "--repo", REPO, "--ref", "main"]
    for field, value in fields.items():
        args.extend(["-f", field + "=" + value])
    command(*args)
    requests[key]["status"] = "dispatched"
    save(path, state)
    return {"status": "workflow_dispatched", "key": key, "workflow": workflow}


def tick(state, path, *, clock=lambda: datetime.now(timezone.utc)):
    now = clock()
    market = market_window(now)
    phase = operating_phase(now, market)
    if phase:
        lock = remote_file("forward_open_state/global-lock.json")
        current_lock = lock.get("session") == market["session"]
        if current_lock:
            verify_prepared_lock(lock, market)
        elif phase != "preopen":
            return {"status": "missing_session_lock", "session": market["session"]}
        workflow = BACKUP if phase == "preopen" and not current_lock else CLOCK
        if active(CLOCK) or active(BACKUP):
            return {"status": "operator_or_backup_active", "session": market["session"]}
        if workflow == BACKUP:
            health = remote_file("market_data/source_health.json")
            verdict = decision(now, market, health, health, lock, [])
            if verdict != "wake":
                return {"status": verdict, "session": market["session"]}
        # A network delay must not move this request to a different phase.
        again = clock()
        if operating_phase(again, market_window(again)) != phase:
            return {"status": "dispatch_window_elapsed"}
        period = str(int((now - market["open"]).total_seconds() // 900)) if phase == "intraday" else ""
        key = market["session"] + ":" + phase + ":" + period
        return dispatch(state, path, key, workflow,
                        {} if workflow == BACKUP else {"stage": "observe"}, again)

    # The existing calendar enforces close+90min and strictly-before-next-open.
    # During an open session its expected ValueError is avoided explicitly.
    if market and market["open"] <= now < market["close"] + timedelta(minutes=90):
        return {"status": "outside_dispatch_window"}
    eligible = calendar(now)
    if eligible is None:
        return {"status": "no_eligible_close"}
    session = eligible[0]
    health = remote_file("market_data/source_health.json")
    if health.get("expected_session") == session and health.get("status") == "snapshot_verified":
        return {"status": "source_current", "session": session}
    if active(CAPTURE):
        return {"status": "capture_active", "session": session}
    # Use the same calendar again after all network operations, before dispatch.
    again = clock()
    if calendar(again) != eligible:
        return {"status": "capture_window_elapsed"}
    return dispatch(state, path, session + ":capture", CAPTURE,
                    {"capture_session": "true", "run_consumers": "true"}, again)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state", required=True, type=Path)
    args = parser.parse_args()
    args.state.parent.mkdir(parents=True, exist_ok=True)
    with args.state.with_suffix(".lock").open("a") as guard:
        try:
            fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print(json.dumps({"status": "local_watchdog_active"}))
            return
        # Select the institutional account without changing the machine default.
        os.environ.pop("GH_TOKEN", None)
        os.environ.pop("GITHUB_TOKEN", None)
        os.environ["GH_TOKEN"] = command("gh", "auth", "token", "--hostname", "github.com", "--user", "idealab2026").strip()
        if json.loads(command("gh", "api", "user"))["login"] != "idealab2026":
            raise ValueError("Institutional account required")
        state = json.loads(args.state.read_text()) if args.state.exists() else {"requests": {}}
        if not isinstance(state.get("requests"), dict):
            raise ValueError("Invalid local dispatch journal")
        try:
            result = tick(state, args.state)
        except Exception as error:
            # Do not log subprocess arguments, output or credentials.
            state["last_check"] = {"at_utc": timestamp(datetime.now(timezone.utc)),
                                   "status": "error", "error_type": type(error).__name__}
            save(args.state, state)
            raise SystemExit("MIDAS watchdog failed: " + type(error).__name__) from None
        state["last_check"] = {"at_utc": timestamp(datetime.now(timezone.utc)), **result}
        save(args.state, state)
        print(json.dumps(state["last_check"], sort_keys=True))


if __name__ == "__main__":
    main()
