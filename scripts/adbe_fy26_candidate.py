"""ADBE FY26 post-results candidate, 2026-12-09; USD millions except prices.
Not ratified. No use of post-close indicative quotes. Standard library only.
"""
import json
P=220.58
M0=(21.35*365/(1-.205)+100)/28000
CASES={
    "bear": ([-.02,-.01,0,.01],.27,8,0,-.04),
    "central": ([.03,.04,.05,.05],.35,11,.01,.06),
    "bull": ([.06,.08,.09,.08],.38,17.87880995,.02,.12),
    "extra": ([.10,.13,.14,.12],.41,25.527,.03,.18),
}
def model(g, terminal_margin, multiple, buy, price_growth):
    revenue, shares, debt=28000,388,145
    rows=[]
    for i in range(5):
        if i==1: revenue=(28000-520)*(1+g[0])
        elif i>1: revenue*=1+g[i-1]
        margin=M0+(terminal_margin-M0)*i/4
        ebit=revenue*margin
        idc=(ebit-100)*.78+revenue*(.028-.009-.002)
        fcff=idc+78
        equity_cash=idc-.003*revenue-500
        end_shares=365 if i==0 else shares*(1-buy)
        repurchases=(shares-end_shares)*P*(1+price_growth)**i
        debt-=equity_cash-repurchases
        shares=end_shares
        rows.append(dict(year=2027+i,revenue=revenue,margin=margin,ebit=ebit,
                         idc=idc,fcff=fcff,equity_cash=equity_cash,
                         net_repurchase_proxy=repurchases,shares_proxy=shares,net_debt=debt))
    # Do not credit unvalidated cumulative excess cash in the principal estimate.
    # Retain opening net debt floor; separately show full cash sensitivity.
    price=(idc*multiple-max(145,debt))/shares
    full_cash=(idc*multiple-debt)/shares
    # Diagnostic FCFF DCF, distinct method; no double counting terminal cash.
    flows=[x["fcff"]-.003*x["revenue"]-500 for x in rows]
    dcf=(sum(f/1.10**(i+1) for i,f in enumerate(flows))+
         flows[-1]*1.025/(.10-.025)/1.10**5-145)/388
    return dict(rows=rows,price=price,cagr=(price/P)**.2-1,p15=price/1.15**5,
                full_cash_price=full_cash,dcf_diagnostic=dcf,
                sensitivity_multiple_one=idc/shares,
                sensitivity_margin_one_point=revenue*.0078*multiple/shares)
if __name__=="__main__":
    print(json.dumps({k:model(*v) for k,v in CASES.items()},indent=2))
