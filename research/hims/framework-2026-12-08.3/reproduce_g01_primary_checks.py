#!/usr/bin/env python3
"""Check G01 issuer return comparisons against the frozen alternate monthly series."""
from pathlib import Path
import json, math
P=Path(__file__).parent
record=json.loads((P/"G01_PRIMARY_SOURCE_REVIEW_2026-12-09.json").read_text())
alpha=json.loads((P/"G01_ALPHA_CROSSCHECK_2026-12-09.json").read_text())
checks=record["market_return_checks"]["checks"]
assert len(checks)==5
for c in checks:
    rows=[r for r in alpha["observations"] if r["month"].startswith("2026-") and r["month"]<=c["end"]]
    inputs=[{"month":r["month"],"return_pct":r["comparison"][c["symbol"]]} for r in rows]
    assert inputs==c["observations"]
    ytd=100*(math.prod(1+x["return_pct"]/100 for x in inputs)-1)
    month=inputs[-1]["return_pct"]
    for actual, expected in [(month,c["alternate_month_pct"]),(ytd,c["alternate_ytd_pct"]),(month-c["official_month_pct"],c["month_diff_pp"]),(ytd-c["official_ytd_pct"],c["ytd_diff_pp"])]:
        assert math.isclose(actual,expected,rel_tol=1e-10,abs_tol=1e-10)
    assert abs(month-c["official_month_pct"])<=0.051
    assert abs(ytd-c["official_ytd_pct"])<=0.051
assert len({s["id"] for s in record["sources"]})==len(record["sources"])
assert record["gate"]=="pending"
print("G01 issuer-return comparisons and register consistency reproduced; no independent approval.")
