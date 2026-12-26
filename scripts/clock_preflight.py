"""Run every clock check. PRs fail on any failure. A live clock excludes failed owners."""
import os
from pathlib import Path
import py_compile
import json
import sys
import unittest

from clock_guard import GROUPS, OWNERS, block

# The calendar, price/time checks, Git reader, handoff and publication are common.
# Never give an unclassified test in the common suites a narrower default scope.
CHECKS = {
    "shared": (("operational_clock", "intraday_watch", "forward_open_il039",
                "native_forward_settlement", "clock_guard"),
               ("operational_clock", "intraday_watch", "clock_guard")),
    # Compilation of the shared calendar adapter above remains mandatory.
    # The standalone opening tests read only the Buy The Dip configuration.
    "monthly": ((), ("native_forward_settlement", "forward_open_il039")),
    "classic": (("classic_forward_settlement", "classic_sp500/run"), ("classic_forward_settlement",)),
    "weekly": (("forward_weekly_ml_settlement", "weekly_ml/daily"), ("forward_weekly_ml_settlement",)),
    "ahp": (("forward_ahp_settlement", "tfg_ahp/forward"), ("forward_ahp_settlement",)),
    "timesfm": (("forward_timesfm_settlement", "timesfm_strategy/forward_execution",
                 "timesfm_strategy/run", "timesfm_strategy/daily_run"), ("forward_timesfm_settlement",)),
    "genetic": (("forward_genetic_settlement", "AGENTE/genetic_invest_agent/forward_portfolio"),
                ("forward_genetic_settlement",)),
    "gs": (("forward_gs_quant_settlement", "gs_quant_paper"),
           ("forward_gs_quant_settlement", "gs_quant_paper")),
    "debate": (("multi_agent/run",), ()),
}


def failure_scope(result, group):
    if not result.testsRun:
        raise ValueError(f"No clock tests ran for {group}")
    affected = set()
    for test, _ in result.errors + result.failures:
        test = getattr(test, "test_case", test)  # unittest subTest
        method = getattr(test, getattr(test, "_testMethodName", ""), None)
        slot = getattr(method, "clock_owner", getattr(test, "clock_owner", None))
        if slot and slot in GROUPS.get(group, OWNERS):
            affected.add(slot)
        elif group in GROUPS:
            affected.update(GROUPS[group])
        else:
            raise ValueError("Shared clock checks failed")
    if result.unexpectedSuccesses or (not result.wasSuccessful() and not affected):
        raise ValueError("Unclassified clock test failure")
    return affected


def run_checks(group):
    modules, tests = CHECKS[group]
    for name in modules:
        py_compile.compile((name if "/" in name else "scripts/" + name) + ".py", doraise=True)
    loader = unittest.TestLoader()
    suite = (loader.discover("multi_agent/tests") if group == "debate" else
             loader.loadTestsFromNames(["scripts.test_" + name for name in tests]))
    return failure_scope(unittest.TextTestRunner(verbosity=2).run(suite), group)


def main():
    if set(CHECKS) != set(GROUPS) | {"shared"}:
        raise ValueError("Incomplete clock check inventory")
    blocked = {}
    for group in CHECKS:
        try:
            failed = run_checks(group)
        except Exception as exc:
            if group == "shared":
                raise
            block(blocked, GROUPS[group], "preflight_failed", exc)
        else:
            block(blocked, failed, "preflight_failed")
    live = (os.environ.get("GITHUB_REF") == "refs/heads/main" and
            os.environ.get("GITHUB_EVENT_NAME") in {"schedule", "push", "workflow_dispatch"} and
            os.environ.get("GITHUB_REPOSITORY") == "idealab2026/laboratorio-cuantitativo")
    if blocked and (not live or set(blocked) == OWNERS):
        raise SystemExit("Engine checks failed")
    if live:
        with Path(os.environ["GITHUB_ENV"]).open("a", encoding="utf8") as env:
            print("MIDAS_BLOCKED_SLOTS=" + json.dumps(sorted(blocked)), file=env)
        if blocked:
            message = "MIDAS ha bloqueado por fallo de validación a " + ", ".join(sorted(blocked))
            with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a", encoding="utf8") as out:
                print(message, file=out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
