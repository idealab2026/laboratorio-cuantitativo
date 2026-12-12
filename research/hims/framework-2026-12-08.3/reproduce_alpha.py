#!/usr/bin/env python3
"""Reproduce the analyst's alpha estimates from archived rounded monthly returns."""
import json, math
from pathlib import Path
from statistics import mean
P=Path(__file__).parent
rows=json.loads((P/'alpha_monthly_inputs.json').read_text())['observations']
expected=json.loads((P/'alpha_results.json').read_text())
def fit(rows, benchmark):
    n=len(rows)
    x=[(r[benchmark]-r['BIL'])/100 for r in rows]
    y=[(r['HIMS']-r['BIL'])/100 for r in rows]
    mx,my=mean(x),mean(y)
    xx=sum((v-mx)**2 for v in x)
    beta=sum((v-mx)*(w-my) for v,w in zip(x,y))/xx
    a=my-beta*mx
    rss=sum((w-a-beta*v)**2 for v,w in zip(x,y))
    tss=sum((w-my)**2 for w in y)
    se=math.sqrt(rss/(n-2)*(1/n+mx**2/xx))
    t={60:2.001717484,58:2.003240719,36:2.032244509}[n]
    def cagr(k): return math.prod(1+r[k]/100 for r in rows)**(12/n)-1
    return dict(n=n,alpha_monthly=a,alpha_annualized=12*a,beta=beta,
                r2=1-rss/tss,alpha_ci95_annualized=[12*(a-t*se),12*(a+t*se)],
                alpha_t=a/se,hims_cagr=cagr('HIMS'),benchmark_cagr=cagr(benchmark),
                excess_cagr=cagr('HIMS')-cagr(benchmark),cash_proxy_cagr=cagr('BIL'))
def near(a,b): return abs(a-b)<1e-10
for old, (sample,bench) in zip(expected['regressions'],[(rows,'SPY'),(rows[:58],'SPY'),(rows[:58],'XLV')]):
    cur=fit(sample,bench)
    for k,v in cur.items():
        assert all(near(x,y) for x,y in zip(v,old[k])) if isinstance(v,list) else near(v,old[k]),(bench,k,v,old[k])
for i, old in enumerate(expected['rolling_spy_36_months']):
    cur=fit(rows[i:i+36],'SPY')
    assert near(cur['alpha_annualized'],old['alpha']) and near(cur['beta'],old['beta'])
for k in ('HIMS','SPY','XLV'):
    v=100
    for i,r in enumerate(rows):
        if r[k] is None: assert expected['wealth_index'][i+1][k] is None; continue
        v*=1+r[k]/100
        assert near(v,expected['wealth_index'][i+1][k])
print('Alpha arithmetic reproduced; source truth and independent gate approval are not asserted.')
