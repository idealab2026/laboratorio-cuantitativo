"""Keep the existing paper operator sampling during one locked XNYS session."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import time
from datetime import datetime, timedelta, timezone

import operational_clock as market_clock

ROOT = market_clock.ROOT
LOCK = "forward_open_state/global-lock.json"
REPORT = "data/operational-clock.json"
BOOKS = (
    "capital_cycle_state/ledger.json", "buy_the_dip_state/ledger.json",
    "weekly_ml_daily_state/ledger.json", "classic_sp500_state/ledger.json",
    "tfg_state/ledger.json", "timesfm_state/ledger.json", "timesfm_daily_state/ledger.json",
    "multi_agent_state/ledger.json", "data/gs-quant-paper.json",
    "AGENTE/genetic_invest_agent/registro_historico/diario_portfolio_forward_2026-10-12.json",
)
MINUTE = timedelta(minutes=1)
HEARTBEAT = timedelta(minutes=5)


def utcnow():
    return datetime.now(timezone.utc)


def changed_books():
    return subprocess.check_output(
        ["git", "diff", "--name-only", "HEAD", "--", *BOOKS], cwd=ROOT, text=True
    ).splitlines()


def verify_publication():
    from native_forward_settlement import verify_published as native
    from forward_weekly_ml_settlement import verify_published as weekly
    from classic_forward_settlement import verify_published as classic
    from forward_ahp_settlement import verify_published as ahp
    from forward_timesfm_settlement import verify_published as timesfm
    from forward_genetic_settlement import verify_published as genetic
    from multi_agent.run import verify_published as debate
    from forward_gs_quant_settlement import verify_published as gs

    subprocess.run(["git", "fetch", "origin", "main"], cwd=ROOT, check=True)
    print(market_clock.verify_published_lock())
    for verify in (native, weekly, classic, ahp, timesfm, genetic, debate, gs):
        print(verify.__module__, verify())


def publish():
    """Publish the report and all native fills together, then verify the remote."""
    from strategy_comparison.publish_state import publish as publish_state

    expected = {name: (ROOT / name).read_bytes() for name in [REPORT, *changed_books()]}
    publish_state("Record MIDAS observed intraday paper session", [REPORT, LOCK, *BOOKS])
    verify_publication()
    # Check against the bytes from BEFORE any upstream rebase, including
    # a status-only publication and any new receipt not in the old report.
    for name, data in expected.items():
        remote = subprocess.check_output(["git", "show", "origin/main:" + name], cwd=ROOT)
        if remote != data:
            raise RuntimeError(f"Published state differs from observed state: {name}")


def next_tick(now, last_start):
    """Align with completed one-minute bars. Never replay a missed minute."""
    tick = now.replace(second=10, microsecond=0)
    if last_start is not None and last_start >= tick.replace(second=0):
        tick += MINUTE
    return max(now, tick)


def watch(*, continuation=None, clock=utcnow, sleep=time.sleep):
    """A second sequential job takes over the same plan on full-length days."""
    now = clock()
    market = market_clock.market_window(now)
    if not market or now >= market["close"] or now < market["open"]:
        print("Outside XNYS session, no continuous watch")
        return
    lock = market_clock._read(ROOT / LOCK)
    market_clock.verify_prepared_lock(lock, market)
    identity = lock["lock_sha256"]
    if continuation is not None and continuation != identity:
        raise ValueError("Intraday handoff changed the frozen plan")
    prior = market_clock.matching_prior_report(lock, market_clock._read(ROOT / REPORT))
    if not prior:
        raise ValueError("Missing same-session clock report")
    # Keep both jobs below six hours, including pre-open wait and setup.
    # A late start or an early close needs only one job.
    end = market["close"]
    if not continuation and end - now > timedelta(hours=4):
        end = market["open"] + timedelta(hours=3)
    last_publish = datetime.fromisoformat(prior["checked_at_utc"].replace("Z", "+00:00"))
    last_start = last_publish if last_publish >= market["open"] else None
    previous = prior.get("watch_checks") or []
    backoff = previous[-1]["backoff_minutes"] if previous else 0
    resume = last_publish + backoff * MINUTE
    checks = 0
    batch = []

    def flush():
        # Preserve evidence of all checks since the previous push, including
        # misses. No quote is replayed from this diagnostic information.
        report["watch_checks"] = batch
        market_clock._write(ROOT / REPORT, report)
        publish()
        batch.clear()

    while True:
        now = clock()
        target = max(next_tick(now, last_start), resume)
        if target >= end:
            break
        if target > now:
            sleep((target - now).total_seconds())
        started = clock()
        if started < target:
            raise RuntimeError("System clock moved backwards during watch")
        if started >= end:
            break
        if market_clock._read(ROOT / LOCK) != lock:
            raise ValueError("Intraday plan changed while watching")
        # No historic tape or previously seen quote enters a settlement.
        # The operator reads fresh prices and rechecks XNYS, age, stops,
        # ownership, opening/closing windows and idempotency on every pass.
        code = market_clock.main(["--stage", "observe"])
        if code:
            raise RuntimeError(f"Intraday observation refused ({code})")
        report = market_clock.matching_prior_report(lock, market_clock._read(ROOT / REPORT))
        if not report:
            raise ValueError("Missing intraday evidence")
        checked = datetime.fromisoformat(report["checked_at_utc"].replace("Z", "+00:00"))
        if not started <= checked <= market["close"]:
            raise ValueError("No current observation from the operator")
        budget = report["quote_budget"]
        limited = budget.get("provider_status") == "rate_limited"
        backoff = min(8, max(2, 2 * backoff)) if limited else 0
        resume = checked + backoff * MINUTE
        checks += 1
        gap = (started - last_start).total_seconds() if last_start else None
        sample = {"started_at_utc": market_clock.timestamp(started),
                  "checked_at_utc": report["checked_at_utc"],
                  "observed": budget["observed_symbols"], "requested": budget["requested_symbols"],
                  "missing": budget["missing_symbols"], "gap_seconds": gap,
                  "backoff_minutes": backoff}
        print(json.dumps(sample), flush=True)
        batch.append(sample)
        last_start = started
        if changed_books() or limited or checked - last_publish >= HEARTBEAT:
            flush()
            last_publish = checked
    if batch:
        flush()
    if end < market["close"] and clock() < market["close"]:
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            output.write(f"continue_lock={identity}\n")
    print(f"Completed {checks} live observation passes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--continue-lock")
    args = parser.parse_args()
    watch(continuation=args.continue_lock)
