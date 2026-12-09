#!/usr/bin/env python3
"""Regenerate the dated HIMS model in temporary storage. Arithmetic only."""
import csv
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
EXPECTED = json.loads((ROOT / "expected_valuation.json").read_text())
checks = []

def near(label, actual, expected, tolerance=1e-8):
    actual, expected = float(actual), float(expected)
    if not math.isclose(actual, expected, rel_tol=0, abs_tol=tolerance):
        raise AssertionError(f"{label}: {actual} != {expected}")
    checks.append(label)

def run(script, folder):
    proc = subprocess.run([sys.executable, str(folder / script)], cwd=folder,
                          env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
                          capture_output=True, text=True, timeout=180, check=False)
    if proc.returncode:
        raise RuntimeError(f"{script} failed: {proc.stdout[-2000:]}\n{proc.stderr[-3000:]}")

def compare_numeric(a, b, label):
    if isinstance(a, dict):
        for k, v in a.items():
            if k not in b:
                raise AssertionError(f"{label}: missing {k}")
            compare_numeric(v, b[k], f"{label}/{k}")
    elif isinstance(a, list):
        if len(a) != len(b):
            raise AssertionError(f"{label}: different lengths")
        for i, (x, y) in enumerate(zip(a, b)):
            compare_numeric(x, y, f"{label}/{i}")
    elif isinstance(a, (int, float)) and not isinstance(a, bool):
        near(label, b, a, 1e-7)

with tempfile.TemporaryDirectory(prefix="midas-hims-model-") as temp:
    root = Path(temp)
    shutil.copytree(ROOT / "model", root / "model")
    for f in ("tweet_calculations.py", "tweet_calculations.json"):
        shutil.copy2(ROOT / f, root / f)
    dcf = root / "model/dcf"
    q10 = root / "model/qa10"
    q11 = root / "model/qa11"
    run("tweet_calculations.py", root)
    run("reverse_model.py", dcf)
    reverse = json.loads((dcf / "reverse_results.json").read_text())
    frozen = json.loads((q10 / "basis/independent_dcf_control.json").read_text())
    compare_numeric(frozen["central"], reverse["central"], "dcf/central")
    compare_numeric(frozen["reinvestment_contrast"], reverse["reinvestment_contrast"], "dcf/reinvestment")
    run("build_quantitative_closure.py", q10)
    run("build_qa10_convertible_controls.py", q10)
    with (q10 / "final_candidate_complete_scenarios.csv").open() as stream:
        selected = {r["scenario"].lower(): r for r in csv.DictReader(stream)
                    if r["policy"] == "net_stock_settlement"}
    for scenario in ("base", "bull"):
        r = selected[scenario]
        near(scenario + "/price", r["price"], EXPECTED[scenario]["price"])
        if scenario == "base":
            near("base/cagr", r["cagr_exact_dates"], EXPECTED["base"]["cagr"])
            near("base/p15", r["entry_15_exact_dates"], EXPECTED["base"]["p15"])
    near("restructuring_stress/price", selected["bear"]["price"], 0)
    for filename in ("normalized_historical_statistics.json", "final_candidate_complete_scenarios.csv", "bear_unfunded_residual.json"):
        shutil.copy2(q10 / filename, q11 / "basis" / filename)
    run("build_continuity.py", q11)
    result = json.loads((q11 / "continuity_results.json").read_text())
    for key, field in (("price","price"), ("cagr","cagr"), ("p15","price_for_15")):
        near("bear/" + key, result["valuation"][field], EXPECTED["bear"][key])
    near("bear/dcf", next(x["price"] for x in result["dcf_controls"] if x["central"]), EXPECTED["bear"]["dcf"])
    if len(result["continuation"]["months"]) != 63:
        raise AssertionError("The Bear ledger must cover Oct 2026 through Dec 2031")
    checks.append("bear/monthly_coverage")
    if "--numeric-review" in sys.argv:
        from audit_numeric_tables import reconcile
        reconcile(root, ROOT.parents[2] / "thesis-preview" / "numeric_review_partial.json")
    print(json.dumps({"status":"ARITHMETIC_PASS_NOT_GATE_APPROVAL",
                      "checks":len(checks), "verified":checks[-15:],
                      "targets":{s:EXPECTED[s]["price"] for s in ("bear","base","bull")},
                      "scope":"DCF controls and model regeneration against frozen targets; no validation of source truth, every printed numeral, financing availability or independent ratification."},
                     ensure_ascii=False, indent=2))
