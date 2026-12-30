"""Scope failures to their owners. No prices, signals or ledger writes here."""
from __future__ import annotations

import json
import os
import sys

GROUPS = {
    "monthly": ("IL-038", "IL-039"),
    "weekly": tuple(f"IL-{i:03d}" for i in range(19, 28)),
    "classic": tuple(f"IL-{i:03d}" for i in (*range(10, 19), 57, 68)),
    "ahp": ("IL-037",),
    "timesfm": ("IL-040", "IL-041", "IL-042", "IL-043"),
    "genetic": ("IL-044",),
    "gs": ("GS-01", "GS-02", "GS-03", "GS-04", "GS-05", "GS-SPY"),
    "debate": ("IL-R002",),
}
OWNERS = frozenset().union(*GROUPS.values())


def preflight_blocks():
    names = json.loads(os.environ.get("MIDAS_BLOCKED_SLOTS", "[]"))
    if not isinstance(names, list) or not set(names) <= OWNERS:
        raise ValueError("Invalid clock preflight result")
    return dict.fromkeys(names, "preflight_failed")


def block(blocks, slots, reason, exc=None):
    """Only public reason codes leave the runner. Do not expose provider errors."""
    new = sorted(set(slots) - blocks.keys())
    if not new:
        return
    if not set(new) <= OWNERS:
        raise ValueError("Unknown algorithm owner")
    blocks.update(dict.fromkeys(new, reason))
    print("::warning title=MIDAS::" + ", ".join(new) + " " + reason +
          (" (" + type(exc).__name__ + ")" if exc else ""), file=sys.stderr)


def annotate(report, blocks):
    if not blocks:
        return
    report["engine_blocks"] = dict(blocks)
    for slot, reason in blocks.items():
        if slot in report["slots"]:
            lane = report["slots"][slot]
            # Do not erase earlier verified movements if a later tick failed.
            if lane.get("status") != "native_forward_settled":
                lane["status"] = "source_stale_or_unavailable"
        elif slot == "IL-R002":
            lane = report.setdefault("debate", {})
            if "opening" not in lane:
                lane["status"] = "evidence_error"
        else:
            lane = report.setdefault("gs_lanes", {}).setdefault(slot, {})
            if not lane.get("fills"):
                lane.update(status="evidence_error", fills=0)
        lane["engine_block"] = reason


def checks_slot(slot):
    """Mark a test that exercises just one isolated strategy."""
    if slot not in OWNERS:
        raise ValueError("Unknown algorithm owner")
    def decorate(test):
        test.clock_owner = slot
        return test
    return decorate
