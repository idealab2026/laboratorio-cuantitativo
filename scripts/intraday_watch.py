"""Keep the existing paper operator sampling during one locked XNYS session."""
from __future__ import annotations

import argparse
import copy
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
    from importlib import import_module
    from clock_guard import GROUPS
    subprocess.run(["git", "fetch", "origin", "main"], cwd=ROOT, check=True)
    print(market_clock.verify_published_lock())
    report = market_clock._read(ROOT / REPORT)
    blocked = report.get("engine_blocks", {})
    for group, module in (
        ("monthly", "native_forward_settlement"), ("weekly", "forward_weekly_ml_settlement"),
        ("classic", "classic_forward_settlement"), ("ahp", "forward_ahp_settlement"),
        ("timesfm", "forward_timesfm_settlement"), ("genetic", "forward_genetic_settlement"),
        ("debate", "multi_agent.run"), ("gs", "forward_gs_quant_settlement"),
    ):
        # A failed import can only be isolated for a completely excluded engine
        # with no settlement to verify. Never suppress a receipt mismatch.
        if all(slot in blocked for slot in GROUPS[group]):
            if group == "gs":
                observed = any(v.get("fills") for v in report.get("gs_lanes", {}).values())
            elif group == "debate":
                observed = report.get("debate", {}).get("opening")
            else:
                observed = any(report["slots"][s]["status"] == "native_forward_settled"
                               for s in GROUPS[group])
            if not observed:
                continue
        print(module, import_module(module).verify_published())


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


def refresh_genetic_minute(lock, market, report, started, clock, sleep):
    """One bounded second look at IL-044 holdings whose newest bar was late.

    Never open positions, reuse a sampled price, seek a historical crossing
    or displace a scheduled close. The original paper engine owns all fills.
    """
    if "IL-044" in report.get("engine_blocks", {}) or "IL-044" in lock.get("engine_blocks", {}):
        return {}
    from forward_genetic_settlement import LEDGER, SLOT, marker_key, settle_genetic

    budget = report["quote_budget"]
    minutes = budget.get("genetic_quote_minutes", {})
    lane = lock["slots"].get(SLOT, {})
    minute = started.replace(second=0, microsecond=0)
    due = minute + timedelta(seconds=38)
    if (not minutes or not lane.get("execution_ready") or budget.get("provider_status")
            or SLOT in budget.get("omitted_algorithm_lanes", {})
            or clock() >= due or minute < market["open"] or minute >= market["close"] - 6 * MINUTE):
        return {}
    book = market_clock._read(ROOT / LEDGER)
    if (book["last_session"] != market["previous"] or any(book["pending"].values())
            or (lane["orders"] and marker_key(market["session"], "open")
                not in book.get("forward_executions", {}))):
        return {}
    held = set(book["positions"]).intersection(lane["monitor_tickers"])
    wanted = {t for t in held if t in minutes and minutes[t] != market_clock.timestamp(minute)}
    if not wanted or budget["requested_symbols"] + len(wanted) > market_clock.LIMIT:
        return {}
    sleep(max(0., (due - clock()).total_seconds()))
    now = clock()
    if not due <= now < minute + timedelta(seconds=48):
        return {}
    if market_clock._read(ROOT / LOCK) != lock:
        raise ValueError("Frozen plan changed before protective price refresh")
    market_clock.verify_lock(lock, market, now)
    diagnostic = {}
    received = market_clock.quote_batch(wanted, now, market, diagnostics=diagnostic)
    checked = clock()
    result = {"checked_at_utc": market_clock.timestamp(checked), "requested": sorted(wanted),
              "received": [], "provider_status": diagnostic.get("provider_status")}
    if checked < now:
        raise RuntimeError("System clock moved backwards during protective refresh")
    if checked >= minute + MINUTE:
        return result
    quotes = {t:q for t,q in received.items() if t in wanted
              and market_clock._quote_valid(q, checked, market)
              and q["quote_at_utc"] == market_clock.timestamp(minute)
              and datetime.fromisoformat(q["observed_at_utc"].replace("Z", "+00:00")) >= now}
    result["received"] = sorted(quotes)
    if not quotes:
        return result
    if market_clock._read(ROOT / LOCK) != lock or market_clock._read(ROOT / LEDGER) != book:
        raise ValueError("Genetic source changed during price refresh")
    from clock_guard import annotate, block
    draft = copy.deepcopy(report)
    try:
        updated, evidence = settle_genetic(lock, checked, market, quotes)
        if not updated:
            return result
        entry = evidence[SLOT]
        if (not entry["operations"] or any(f["side"] != "sell" or f["ticker"] not in quotes
                                           for f in entry["operations"])):
            raise ValueError("Unexpected trade during protective price refresh")
        record = draft["slots"][SLOT]
        record.update(status="native_forward_settled", native_settlement=entry["status"])
        market_clock.reconcile_genetic(draft, updated[LEDGER])
    except Exception as exc:
        blocks = dict(report.get("engine_blocks", {}))
        block(blocks, [SLOT], "settlement_failed", exc)
        annotate(report, blocks)
        return result
    market_clock._write(ROOT / LEDGER, updated[LEDGER])
    report.update(draft)
    result["fills"] = entry["fills"]
    return result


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
        primary_checked = report["checked_at_utc"]
        # Do not delay the publication of a primary fill for a second read.
        extra = {} if changed_books() else refresh_genetic_minute(
            lock, market, report, started, clock, sleep)
        limited = (budget.get("provider_status") == "rate_limited"
                   or extra.get("provider_status") == "rate_limited")
        if extra:
            checked = datetime.fromisoformat(extra["checked_at_utc"].replace("Z", "+00:00"))
            report["checked_at_utc"] = extra["checked_at_utc"]
            if limited:
                budget["provider_status"] = "rate_limited"
        backoff = min(8, max(2, 2 * backoff)) if limited else 0
        resume = checked + backoff * MINUTE
        checks += 1
        gap = (started - last_start).total_seconds() if last_start else None
        sample = {"started_at_utc": market_clock.timestamp(started),
                  "checked_at_utc": report["checked_at_utc"],
                  "observed": budget["observed_symbols"], "requested": budget["requested_symbols"],
                  "missing": budget["missing_symbols"], "gap_seconds": gap,
                  "backoff_minutes": backoff}
        if budget.get("genetic_quote_minutes"):
            sample["genetic_quote_minutes"] = budget["genetic_quote_minutes"]
        if extra:
            sample["primary_checked_at_utc"] = primary_checked
            sample["genetic_refresh"] = extra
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
