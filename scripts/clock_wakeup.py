"""Mac watchdog that wakes the existing institutional workflows on main.

Only dispatches workflows. Source, lock, quote and settlement validation stays
inside the existing operator. No market data or campaign ledger is written.
"""
from __future__ import annotations

import argparse
import base64
import fcntl
import hashlib
import json
import os
import re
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
GLOBAL_CYCLE = "il_r003.yml"


def command(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True, timeout=30).stdout


def api(path):
    return json.loads(command("gh", "api", API + "/" + path))


def remote_file(path, ref="main"):
    record = api("contents/" + path + "?ref=" + ref)
    return json.loads(base64.b64decode(record["content"], validate=False))


def verified_publisher(run, health, created, now):
    """Prove supersession only. Never replace current health or consumer outcomes."""
    deadline = now
    seen = set()
    for _ in range(4):
        run_id = str(health.get("run_id", ""))
        if not re.fullmatch(r"[1-9][0-9]*", run_id) or run_id in seen:
            return None
        seen.add(run_id)
        publisher = api("actions/runs/" + run_id)
        if (publisher.get("id") != int(run_id) or
                publisher.get("workflow_id") != run["workflow_id"] or
                publisher.get("path") != run["path"] or publisher.get("head_branch") != "main" or
                publisher.get("event") not in ("schedule", "workflow_dispatch", "workflow_run") or
                publisher.get("status") != "completed"):
            return None
        started = datetime.fromisoformat(publisher["created_at"].replace("Z", "+00:00"))
        ended = datetime.fromisoformat(publisher["updated_at"].replace("Z", "+00:00"))
        if not created < started <= ended <= deadline:
            return None
        if publisher.get("conclusion") == "success":
            return int(run_id)
        # A failed consumer can republish the same verified snapshot. Follow
        # only this run's immutable input, never a moving branch or a new date.
        ref = publisher.get("head_sha")
        if (publisher.get("conclusion") != "failure" or
                not isinstance(ref, str) or not re.fullmatch(r"[0-9a-f]{40}", ref) or
                health.get("schema") != "midas.xnys_source_health.v1" or
                not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(health.get("expected_session"))) or
                any(not re.fullmatch(r"[0-9a-f]{64}", str(health.get(k)))
                    for k in ("sha256", "effective_sha256", "view_sha256"))):
            return None
        prior = remote_file("market_data/source_health.json", ref)
        identity = ("schema", "status", "expected_session", "captured_at_utc",
                    "sha256", "effective_sha256", "view_sha256")
        if any(prior.get(k) != health[k] for k in identity):
            return None
        health, deadline = prior, started
    return None


def superseded_recovery(run, health, now, evidence=None):
    """Recognize only an unstarted source-only push superseded by a real capture."""
    path = ".github/workflows/" + CAPTURE
    if (run.get("event") != "push" or run.get("path") != path or
            run.get("head_branch") != "main" or run.get("status") != "queued" or
            run.get("run_attempt") != 1 or run.get("conclusion") is not None or
            run.get("created_at") != run.get("updated_at") or
            type(run.get("id")) is not int or type(run.get("workflow_id")) is not int or
            health.get("status") != "snapshot_verified" or
            not re.fullmatch(r"[0-9]+", str(health.get("run_id", "")))):
        return False

    def stamp(value):
        return datetime.fromisoformat(value.replace("Z", "+00:00"))

    created = stamp(run["created_at"])
    captured = stamp(health["captured_at_utc"])
    if now - created < timedelta(days=1) or not created < captured <= now:
        return False

    # A clock age alone is not evidence. Verify the later health publisher
    # independently, then check all attempts and re-read the queued push.
    verified = verified_publisher(run, health, created, now)
    if verified is None:
        return False
    endpoint = "actions/runs/" + str(run["id"])
    jobs = api(endpoint + "/jobs?filter=all&per_page=1")
    if type(jobs.get("total_count")) is not int or jobs["total_count"] != 0 or jobs.get("jobs") != []:
        return False
    current = api(endpoint)
    fields = ("id", "workflow_id", "head_sha", "path", "head_branch", "event",
              "status", "conclusion", "run_attempt", "created_at", "updated_at")
    if not run.get("head_sha") or any(current.get(k) != run.get(k) for k in fields):
        return False
    if evidence is not None:
        evidence.update(superseded_push_run_id=run["id"], verified_capture_run_id=verified)
        if verified != int(health["run_id"]):
            evidence["failed_recheck_run_id"] = int(health["run_id"])
    return True


def active(workflow, *, health=None, now=None, evidence=None):
    # A long-running watcher must never fall outside an arbitrary page of
    # completed jobs. More than one queued run always blocks a new dispatch.
    for status in ACTIVE_STATUSES:
        runs = api("actions/workflows/" + workflow + "/runs?branch=main&status=" + status + "&per_page=1")
        total = runs.get("total_count")
        rows = runs.get("workflow_runs")
        if (type(total) is not int or total < 0 or not isinstance(rows, list) or
                len(rows) != min(total, 1)):
            raise ValueError("Invalid workflow inventory")
        if not total:
            continue
        if (workflow == CAPTURE and status == "queued" and total == 1 and
                health is not None and now is not None and evidence is not None and
                superseded_recovery(rows[0], health, now, evidence)):
            continue
        if workflow == CAPTURE and evidence is not None:
            evidence.update(blocking_run_id=rows[0].get("id"), blocking_status=status,
                            blocking_count=total)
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
    output = command(*args)
    requests[key]["status"] = "dispatched"
    receipt = re.search(r"^https://github\.com/idealab2026/laboratorio-cuantitativo/actions/runs/([0-9]+)\s*$",
                        output, re.MULTILINE)
    if receipt:
        requests[key].update(run_id=int(receipt[1]), run_url=receipt[0].strip())
    save(path, state)
    return {"status": "workflow_dispatched", "key": key, "workflow": workflow}


def reconcile_request(request):
    run_id = request.get("run_id")
    if type(run_id) is not int or run_id <= 0:
        return None
    run = api("actions/runs/" + str(run_id))
    if (run.get("id") != run_id or run.get("head_branch") != "main" or
            run.get("event") != "workflow_dispatch" or
            run.get("path") != ".github/workflows/" + request["workflow"] or
            type(run.get("run_attempt")) is not int or run["run_attempt"] < 1):
        raise ValueError("Workflow receipt does not match local request")
    request.update(run_status=run["status"], conclusion=run.get("conclusion"),
                   run_attempt=run["run_attempt"])
    return run


def retry_capture(state, path, key, run, now):
    request = state["requests"][key]
    retries = request.setdefault("retries", [])
    if any(item["run_attempt"] == run["run_attempt"] for item in retries):
        return {"status": "capture_retry_already_requested", "key": key}
    if len(retries) >= 2 or run["run_attempt"] >= 3:
        return {"status": "capture_retry_limit", "run_id": run["id"]}
    last_request = retries[-1]["requested_at_utc"] if retries else request["requested_at_utc"]
    if now - datetime.fromisoformat(last_request.replace("Z", "+00:00")) < timedelta(minutes=15):
        return {"status": "capture_retry_cooldown", "run_id": run["id"]}
    retry = {"run_attempt": run["run_attempt"], "requested_at_utc": timestamp(now), "status": "intent"}
    retries.append(retry)
    save(path, state)
    # Repeat the same pipeline so immutable-source validation and recovery of
    # still-missing bars precede every consumer, even if capture passed before.
    command("gh", "run", "rerun", str(run["id"]), "--repo", REPO)
    retry["status"] = "submitted"
    save(path, state)
    return {"status": "capture_pipeline_retried", "run_id": run["id"], "session": key[:10]}


def capture_tick(state, path, now, clock):
    # Reuse the production calendar, including its close+90min and next-open
    # bounds. A retry concerns this exact, failed capture run and its inputs.
    eligible = calendar(now)
    if eligible is None:
        return {"status": "no_eligible_close"}
    session = eligible[0]
    key = session + ":capture"
    request = state.get("requests", {}).get(key)
    if request and request.get("workflow") != CAPTURE:
        raise ValueError("Capture request belongs to another workflow")
    run = reconcile_request(request) if request else None
    health = remote_file("market_data/source_health.json")
    evidence = {}
    if active(CAPTURE, health=health, now=now, evidence=evidence):
        return {"status": "capture_active", "session": session, **evidence}
    retryable = (run is not None and run["status"] == "completed" and
                 run.get("conclusion") in ("failure", "timed_out", "startup_failure"))
    if not retryable and health.get("expected_session") == session and health.get("status") == "snapshot_verified":
        return {"status": "source_current", "session": session, **evidence}
    again = clock()
    if calendar(again) != eligible:
        return {"status": "capture_window_elapsed"}
    if retryable:
        result = retry_capture(state, path, key, run, again)
    else:
        result = dispatch(state, path, key, CAPTURE,
                          {"capture_session": "true", "run_consumers": "true"}, again)
    return {**result, **evidence}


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
                if verdict in ("source_not_verified", "pipeline_health_not_current"):
                    return capture_tick(state, path, now, clock)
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
    return capture_tick(state, path, now, clock)


def cycle_window(now, market):
    """Leave time for the scheduled 21:21 and 22:19 UTC runs and runner setup."""
    if not market or now < market["close"] or market["session"] < "2026-12-31":
        return None
    utc = now.astimezone(timezone.utc)
    if utc.date().isoformat() != market["session"]:
        return None
    if utc.hour == 21 and 26 <= utc.minute < 46:
        return "observe"
    if utc.hour == 22 and 24 <= utc.minute < 54:
        return "confirm"
    return None


def cycle_backup(state, path, *, clock=lambda: datetime.now(timezone.utc)):
    """Only wake the existing prospective operator. It owns all data and cutoffs."""
    now = clock()
    if now.astimezone(timezone.utc).hour not in (21, 22):
        return None
    market = market_window(now)
    phase = cycle_window(now, market)
    if not phase:
        return None
    session = market["session"]
    key = f"{session}:il-r003:{phase}"
    if state.get("cycle_checks", {}).get(key, {}).get("status") == "recorded":
        return None
    ledger = remote_file("buy_the_dip_global_cycle_v1/ledger.json")
    body = {k: v for k, v in ledger.items() if k != "sha256"}
    raw = json.dumps(body, sort_keys=True, separators=(",", ":"), allow_nan=False)
    if (ledger.get("schema") != "midas.il-r003.prospective.v1" or
            ledger.get("id") != "IL-R003" or ledger.get("mode") != "paper" or
            hashlib.sha256(raw.encode()).hexdigest() != ledger.get("sha256")):
        raise ValueError("Invalid IL-R003 ledger")
    last = ledger["closes"][-1]["date"] if ledger["closes"] else ""
    staged = (ledger["stage"] or {}).get("date") == session
    if last >= session or (phase == "observe" and staged):
        return {"status": "recorded", "key": key}
    if key in state.get("requests", {}):
        return {"status": "requested_unconfirmed", "key": key}
    if active(GLOBAL_CYCLE):
        return {"status": "operator_active", "key": key}
    again = clock()
    if cycle_window(again, market) != phase:
        return {"status": "dispatch_window_elapsed", "key": key}
    return dispatch(state, path, key, GLOBAL_CYCLE, {}, again)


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
            result = {"status": "error", "error_type": type(error).__name__}
        state["last_check"] = {"at_utc": timestamp(datetime.now(timezone.utc)), **result}
        # A missing research receipt must never delay the primary capture or
        # change its result. Retain the latest check for each phase separately.
        try:
            cycle = cycle_backup(state, args.state)
            if cycle:
                state.setdefault("cycle_checks", {})[cycle["key"]] = {
                    "at_utc": timestamp(datetime.now(timezone.utc)), **cycle}
        except Exception as error:
            state["last_cycle_error"] = {"at_utc": timestamp(datetime.now(timezone.utc)),
                                         "error_type": type(error).__name__}
        save(args.state, state)
        if result["status"] == "error":
            raise SystemExit("MIDAS watchdog failed: " + result["error_type"])
        print(json.dumps(state["last_check"], sort_keys=True))


if __name__ == "__main__":
    main()
