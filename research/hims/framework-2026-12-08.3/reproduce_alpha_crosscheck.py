#!/usr/bin/env python3
"""Verify cross-source monthly return comparisons and HC3 sensitivity, not gate approval."""
from pathlib import Path
import json, math
from statistics import mean
P=Path(__file__).parent
d=json.loads((P/"G01_ALPHA_CROSSCHECK_2026-12-09.json").read_text())
obs=d["observations"]
assert len(obs)==60
def near(x,y):
    assert math.isclose(x,y,abs_tol=1e-10,rel_tol=1e-10),(x,y)
for i,r in enumerate(obs):
    near(r["HIMS_price_return_pct"],100*(r["close_end"]/r["close_prev"]-1))
    if i: assert obs[i-1]["date_end"]==r["date_prev"] and obs[i-1]["close_end"]==r["close_prev"]
    assert r["date_end"][:7]==r["month"]
for key in ("HIMS","SPY","BIL","XLV"):
    diff=max(abs(r["original"][key]-(r["HIMS_price_return_pct"] if key=="HIMS" else r["comparison"][key])) for r in obs if r["original"][key] is not None)
    near(diff,d["results"]["max_abs_difference_percentage_points"][key])
def fit(rows,bench):
    n=len(rows)
    x=[(r[bench]-r["BIL"])/100 for r in rows]; y=[(r["HIMS"]-r["BIL"])/100 for r in rows]
    mx,my=mean(x),mean(y); xx=sum((v-mx)**2 for v in x)
    beta=sum((v-mx)*(w-my) for v,w in zip(x,y))/xx; a=my-beta*mx
    u=[w-a-beta*v for v,w in zip(x,y)]
    se=math.sqrt(sum((1/n-mx*(v-mx)/xx)**2*(e/(1-1/n-(v-mx)**2/xx))**2 for v,e in zip(x,u)))
    t={60:2.001717484,58:2.003240719}[n]
    return {"alpha_annualized":12*a,"beta":beta,"r2":1-sum(e*e for e in u)/sum((w-my)**2 for w in y),"alpha_ci95_hc3_t_approx":[12*(a-t*se),12*(a+t*se)]}
for label,rows in [("original_rounded",[r["original"] for r in obs]),("alternate_prices_and_vendor",[dict(HIMS=r["HIMS_price_return_pct"],**r["comparison"]) for r in obs])]:
    for k,n,b in [("SPY60",60,"SPY"),("XLV58",58,"XLV")]:
        result=fit(rows[:n],b); expect=d["results"][label][k]
        for field,v in result.items():
            if isinstance(v,list):
                for x,y in zip(v,expect[field]): near(x,y)
            else: near(v,expect[field])
print("G01: closes, vendor differences, regression and HC3 intervals reproduced. No independent approval.")
