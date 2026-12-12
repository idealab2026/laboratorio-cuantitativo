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

# Supplementary horizon comparisons; exact inputs remain frozen.
from collections import Counter
import re
new=json.loads((P/"G01_MARKET_FRESHNESS_CLOSURE_2026-12-09.json").read_text())
original=json.loads((P/"alpha_monthly_inputs.json").read_text())
assert len(new["windows"])==12
diffs=[]
for w in new["windows"]:
    sym,end,n=w["symbol"],w["end_month"],w["months"]
    oo=[r for r in original["observations"] if r["month"]<=end][-n:]
    aa=[r for r in alpha["observations"] if r["month"]<=end][-n:]
    assert len(oo)==len(aa)==n
    assert [r["month"] for r in oo]==[r["month"] for r in aa]==w["calendar_months"]
    for field,values in [("original",[r[sym] for r in oo]),("alternate",[r["comparison"][sym] for r in aa])]:
        assert values==w[field+"_monthly_returns"]
        if any(v is None for v in values):
            assert w[field+"_annualized_pct"] is None and w[field+"_delta_pp"] is None
            continue
        result=100*(math.prod(1+v/100 for v in values)**(12/n)-1)
        delta=result-w["official_market_value_annualized_pct"]
        assert math.isclose(result,w[field+"_annualized_pct"],abs_tol=1e-10)
        assert math.isclose(delta,w[field+"_delta_pp"],abs_tol=1e-10)
        diffs.append(abs(delta))
assert len(diffs)==new["summary"]["comparisons"]==22
assert math.isclose(max(diffs),new["summary"]["max_abs_delta_pp"],abs_tol=1e-10)
assert new["gate"]=="pending"
# Local file existence is distinct from semantic evidence coverage.
md=(P/"HIMS.md").read_text()
html=(P/"HIMS-review.html").read_text()
is_local=lambda s:not re.match(r"^(?:[a-z][a-z0-9+.-]*:|//|#)",s,re.I)
md_refs=[v for v in re.findall(r"!?[\[][^\]\n]*\]\(([^)\n]+)\)",md) if is_local(v)]
html_refs=[v for v in re.findall(r'\bhref="([^"]+)"',html) if is_local(v)]
for ref in set(md_refs+html_refs):
    assert (P/ref.split("#")[0].split("?")[0]).exists(),ref
# Preserve the historical G01 counts; authorize only the explicit current candidate delta.
migration=json.loads((P/"MIGRATION.json").read_text())
delta=migration.get("editorial",{}).get("sales_market_extension",{}).get("local_links",{})
extra_md=set(delta.get("added_md_refs",[]))
extra_html=set(delta.get("added_html_refs",[]))
assert extra_md <= set(md_refs) and extra_html <= set(html_refs)
assert len(set(md_refs)-extra_md)==new["local_links"]["md_unique"]
assert len(set(html_refs)-extra_html)==new["local_links"]["html_unique"]
if delta:
    assert len(set(md_refs))==delta["md_unique"]
    assert len(set(html_refs))==delta["html_unique"]
print("G01: 12 horizon windows, 22 comparisons and local reference targets reproduced; not independent approval.")
