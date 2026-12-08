"""Occurrence-specific author checks against frozen model and additional primary inputs.
Not an independent verdict. Each new record has the actual source token column.
"""
import csv,json,sys
from pathlib import Path
from datetime import date

def audit_remaining(package, model_root, lines, check):
    package=Path(package);root=Path(model_root)
    sys.path.insert(0,str(package.parents[2]/"scripts"))
    from audit_thesis_standard import NUMBER_RE,LEXICAL_MASKS
    Q="model/qa10/";B="model/qa11/";POL="net_stock_settlement"
    qi=Q+"basis/model_inputs.json";bi=B+"continuity_inputs.json";cp=B+"continuity_results.json";hp=Q+"basis/history_inputs.json"
    def j(path):return json.loads((root/path).read_text())
    def rows(path):
        with (root/path).open() as f:return list(csv.DictReader(f))
    def select(rs,**kw):
        out=[x for x in rs if all(str(x[k])==str(v) for k,v in kw.items())]
        assert len(out)==1,(kw,len(out))
        return out[0]
    def scalar(rs,key,v,**kw):
        out=[x for x in rs if float(x[key])==float(v) and all(str(x[k])==str(z) for k,z in kw.items())]
        assert len(out)==1,(key,v,kw,len(out))
        return out[0]
    def toks(n):
        s=lines[n-1]
        for rx in LEXICAL_MASKS:s=rx.sub(lambda m:" "*len(m.group()),s)
        return list(NUMBER_RE.finditer(s))
    def ev(v,path,selector,field,formula,unit="USD millions",kind="calculated",style="es"):
        return (float(v),path,selector,field,formula,unit,kind,style)
    def at(n,i,e):
        m=toks(n)[i-1];v,path,sel,field,formula,unit,kind,style=e
        check(-n,-1,m.group().strip(),v,path,{"model_selector":sel,"source_column":m.start()+1,"token_index":i},field,formula,unit,kind,style)
    def batch(n,values):
        for i,e in values.items():at(n,i,e)
    def seq(n,values):
        assert len(toks(n))==len(values),(n,len(toks(n)),len(values))
        for i,e in enumerate(values,1):
            if e is not None:at(n,i,e)
    def lit(n,raw,e,which=0):
        hits=[i for i,m in enumerate(toks(n),1) if m.group().strip()==raw]
        assert hits,(n,raw)
        at(n,hits[which],e)
    def const(v,reason,unit="dimensionless"):return ev(v,qi,"/common",reason,reason,unit,"method_constant")
    def yr(v):return ev(v,qi,"/metadata","fiscal_period","Calendar / fiscal model period","year","structural_metadata")
    model=j(qi);bear=j(bi);cont=j(cp);summary=cont["continuation"]["summary"];val=cont["valuation"];common=model["common"]
    hist=j(hp)["years"];stats=j(B+"basis/normalized_historical_statistics.json")
    selected=rows(Q+"final_candidate_complete_scenarios.csv")
    base=select(selected,scenario="Base",policy=POL);bull=select(selected,scenario="Bull",policy=POL)
    stress=next(x for x in j(Q+"bear_unfunded_residual.json") if x["policy"]==POL and x["liquidity_floor"]==0)
    sr=rows(B+"sensitivity_results.csv");dcf=next(x for x in cont["dcf_controls"] if x["central"])
    dc=rows(Q+"qa10_independent_dcf_controls.csv")
    def fromrow(row,path,sel,k,scale=1,unit="USD millions",kind="calculated"):
        return ev(float(row[k])*scale,path,sel,k,"Regenerated field from the specified model; see executable source and inputs",unit,kind)
    def sc(s,k,scale=1,unit="USD millions"):return fromrow(base if s=="Base" else bull,Q+"final_candidate_complete_scenarios.csv",{"scenario":s,"policy":POL},k,scale,unit)
    def bs(k,scale=1,unit="USD millions"):return fromrow(summary,cp,"/continuation/summary",k,scale,unit)
    def bv(k,scale=1,unit="USD millions"):return fromrow(val,cp,"/valuation",k,scale,unit)
    def inp(obj,path,pointer,k,scale=1,unit="fraction",index=None):
        value=obj[k] if index is None else obj[k][index]
        return ev(value*scale,path,pointer+"/"+k+("/"+str(index) if index is not None else ""),k,"Explicit conditional analyst input, not a reported result",unit,"analyst_assumption")
    def co(k,scale=1,unit="fraction",index=None):return inp(common,qi,"/common",k,scale,unit,index)
    def cap(k,scale=1,unit="fraction"):return inp(bear["capital"],bi,"/capital",k,scale,unit)
    def op(k,scale=1,unit="fraction",index=None):return inp(bear["operating"],bi,"/operating",k,scale,unit,index)
    def sp(s,k,scale=1,unit="fraction",index=None):return inp(model["scenarios"][s],qi,"/scenarios/"+s,k,scale,unit,index)
    def opening(k):return fromrow(model["opening"],qi,"/opening",k,kind="reported_fact")
    def st(k,scale=1,unit="USD millions"):return fromrow(stress,Q+"bear_unfunded_residual.json",{"policy":POL,"liquidity_floor":0},k,scale,unit)
    def d(s,k,scale=1,unit="USD millions",group="central"):return fromrow(select(dc,scenario=s,policy=POL,group=group),Q+"qa10_independent_dcf_controls.csv",{"scenario":s,"policy":POL,"group":group},k,scale,unit)
    def bd(k,scale=1,unit="USD millions"):return fromrow(dcf,cp,"/dcf_controls/central",k,scale,unit)
    def sen(k,i,scale=1,unit="fraction"):return inp(bear["sensitivities"],bi,"/sensitivities",k,scale,unit,i)
    def calc(v,path,sel,k,formula,unit="USD millions"):return ev(v,path,sel,k,formula,unit)
    def neg(e):return (-e[0],*e[1:])
    one=const(1,"Identity constant in arithmetic");zero=const(0,"Nonnegative floor in formula")
    ref=float(model["metadata"]["reference_price"])
    years=(date(2031,12,31)-date.fromisoformat(model["metadata"]["reference_price_date"])).days/365.25
    refe=ev(ref,qi,"/metadata/reference_price","reference_price","Dated frozen market observation","USD/share","archived_market_observation")
    yrse=calc(years,qi,"/metadata/reference_price_date","exact_years","calendar days between dates /365.25","years")
    fp="supplemental_source_inputs.json";facts=json.loads((package/fp).read_text())["facts"]
    def f(k):return facts[k]["value"]
    def fact(k):
        a=facts[k];return ev(a["value"],fp,{"pointer":"/facts/"+k,"source_ref":a["source"],"period":a["period"],"locator":a["locator"]},k,a["locator"],a["unit"],"reported_fact")
    def fc(v,ks,k,formula,unit="USD millions"):return calc(v,fp,{"operands":["/facts/"+x for x in ks]},k,formula,unit)
    lit(29,"98,5%",fc(100*f("online_2025")/f("revenue_2025"),["online_2025","revenue_2025"],"online_share","100*online/total","percent"))
    for raw,k in [("70%","personalized_us_lower_bound"),("45%","hers_us_approx")]:lit(43,raw,fact(k))
    for raw,k in [("-8,4%","q1"),("15,7%","q2"),("20,9%","q3")]:
        ks=["us_"+k+"_26","us_"+k+"_25"];lit(122,raw,fc(100*(f(ks[0])/f(ks[1])-1),ks,"US_revenue_yoy","100*(current US revenue/prior-1)","percent"))
    for raw,k in [("2,891","sub_q2_26"),("2,788","sub_q3_26")]:lit(128,raw,fact(k))
    lit(128,"-103.000",fc((f("sub_q3_26")-f("sub_q2_26"))*1e6,["sub_q2_26","sub_q3_26"],"subscriber_delta","(Q3-Q2)*1e6","subscribers"))
    lit(128,"-3,56%",fc(100*(f("sub_q3_26")/f("sub_q2_26")-1),["sub_q2_26","sub_q3_26"],"subscriber_delta_pct","100*(Q3/Q2-1)","percent"))
    lit(130,"105",fact("arpu_q3"));lit(130,"10",fact("arpu_one_time_effect"))
    q=json.loads((package/"figure_source_inputs.json").read_text())["quarterly"];p25=select(q,period="2025Q3");p26=select(q,period="2026Q3")
    for raw,k0,k1,p0 in [("60,02","sub_q2_25","sub_q3_25",p25),("59,78","sub_q2_26","sub_q3_26",p26)]:
        lit(132,raw,calc(p0["gross_profit_musd"]/((f(k0)+f(k1))/2)/3,fp,{"gross_profit_source":"figure_source_inputs.json:"+p0["period"],"subscriber_operands":[k0,k1]},"gross_profit_per_avg_subscriber_month","gross profit / ((opening+closing subscribers)/2) / 3","USD per average subscriber per month"))
    for raw,k in [("62,5","legal_9m"),("41,9","restructuring_9m"),("58,5","intangible_amort_9m"),("187,0","adjusted_ebitda_9m")]:lit(138,raw,fact(k))
    ebit9=sum(x["ebit_musd"] for x in q if x["period"] in ("2026Q1","2026Q2","2026Q3"))
    for raw,v,k,form in [("-137,2",ebit9+f("legal_9m")+f("restructuring_9m"),"ebit_excluding_charges","EBIT GAAP + legal contingencies + restructuring"),("-78,7",ebit9+f("legal_9m")+f("restructuring_9m")+f("intangible_amort_9m"),"ebita_excluding_charges","adjusted EBIT + intangible amortization")]:
        lit(138,raw,calc(v,fp,{"ebit_source":"figure_source_inputs.json:9M2026","adjustments":["legal_9m","restructuring_9m","intangible_amort_9m"]},k,form))
    lit(157,"151,482",ev(p26["general_admin_musd"],"figure_source_inputs.json",{"period":"2026Q3"},"general_admin_musd","GAAP statement G&A","USD millions","reported_fact"))
    for raw,k in [("49,753","ga_personnel"),("36,923","ga_sbc"),("35,417","acquisition_adjustment"),("27,3","intangible_amort_q3")]:lit(157,raw,fact(k))
    lit(157,"64,806",calc(p26["general_admin_musd"]-f("ga_personnel")-f("ga_sbc"),fp,{"operands":["ga_personnel","ga_sbc","figure_source_inputs.json:2026Q3/general_admin_musd"]},"ga_other","G&A less employee compensation and SBC"))
    lit(245,"238,9",fact("assets_not_in_service"));lit(307,"433,3",fact("rpa_proceeds"))
    for raw,k in [("193,4","lease_liabilities"),("1.077,3","contractual_commitments"),("607,0","commitments_next_12m")]:lit(311,raw,fact(k))
    batch(66,{1:fact("ro_monthly"),2:fact("ro_annual")});batch(86,{4:fact("ro_intro"),5:fact("ro_monthly"),6:fact("ro_annual")})
    batch(317,{2:sp("Base","revenue_2026",1,"USD millions"),3:sp("Base","growth",100,"percent",0),5:sp("Base","growth",100,"percent",4),6:yr(2031),7:sp("Base","ebit_margin",100,"percent",0),8:sp("Base","ebit_margin",100,"percent",4),9:sp("Bull","revenue_2026",1,"USD millions"),10:sp("Bull","growth",100,"percent",0),11:sp("Bull","growth",100,"percent",4),12:sp("Bull","ebit_margin",100,"percent",4)})
    batch(328,{1:bs("refinance_debt"),2:sc("Base","new_debt_2031"),3:sc("Bull","new_debt_2031")})
    fr=rows(Q+"qa10_candidate_financing_rate_sensitivity.csv");aw=rows(Q+"future_award_issue_price_sensitivity.csv")
    def frv(rate,k,scale=1,unit="USD/share"):return fromrow(scalar(fr,"new_financing_rate",rate,scenario="Base",policy=POL),Q+"qa10_candidate_financing_rate_sensitivity.csv",{"scenario":"Base","policy":POL,"rate":rate},k,scale,unit)
    def awv(price,k):return fromrow(scalar(aw,"award_issue_price_assumption",price,scenario="Base",policy=POL),Q+"future_award_issue_price_sensitivity.csv",{"scenario":"Base","policy":POL,"issue_price":price},k,unit="USD/share")
    seq(333,[sc("Base","peak_new_debt"),sc("Base","new_debt_2031"),opening("convertible_2032_face"),yr(2032),sc("Bull","peak_new_debt"),sc("Bull","cash_2031"),co("liquidity_floor",1,"USD millions"),co("new_financing_rate",100,"percent"),co("new_financing_fee",100,"percent"),frv(.06,"new_financing_rate",100,"percent"),frv(.12,"new_financing_rate",100,"percent"),frv(.06,"price"),frv(.12,"price"),awv(7.5,"award_issue_price_assumption"),awv(15,"award_issue_price_assumption"),awv(22.5,"award_issue_price_assumption"),awv(7.5,"price_2031"),awv(15,"price_2031"),awv(22.5,"price_2031")])
    seq(337,[op("revenue_2026",1,"USD millions"),yr(2026),*[op("growth",100,"percent",i) for i in range(5)],yr(2027),yr(2031),calc(cont["continuation"]["operating"][-1]["revenue"],cp,"/continuation/operating/4/revenue","revenue","compound scenario growth"),op("ebit_margin_before_incremental_adjustment_cost",100,"percent",4),sp("Base","ebit_margin",100,"percent",4),*[op("ebit_margin_before_incremental_adjustment_cost",100,"percent",i) for i in range(5)],op("incremental_adjustment_cash_expense",1,"USD millions",0),op("incremental_adjustment_cash_expense",1,"USD millions",1),yr(2027),yr(2028),op("cash_capex_pct",100,"percent",0),op("cash_capex_pct",100,"percent",4),op("maintenance_revenue_pct",100,"percent"),op("wc_on_incremental_revenue",100,"percent")])
    batch(341,{1:bs("external_equity_gross"),2:bs("external_equity_fees"),4:bs("external_equity_net"),5:bs("rescue_shares",1,"million shares"),11:bs("euc_cash_saved"),12:bs("euc_cash_saved")})
    batch(343,{1:cap("euc_eligible_fraction",100,"percent"),2:cap("euc_free_share_capacity_m",1,"million shares"),3:cap("acquisition_aggregate_share_cap_assumption_m",1,"million shares"),4:bs("early_rescue_shares",1,"million shares"),5:bs("acquisition_aggregated_rescue_shares",1,"million shares"),6:bs("acquisition_aggregated_total_shares",1,"million shares"),7:cap("acquisition_aggregate_share_cap_assumption_m",1,"million shares"),9:cap("max_rescue_shares_fraction_opening",100,"percent")})
    for i,v in [(1,1.1),(2,1.2)]:at(345,i,calc(100*(v-1),bi,"/sensitivities/euc_obligation_multipliers","payment_increase","100*(nominal multiplier-1)","percent"))
    batch(345,{4:sen("market_prices",0,1,"USD/share"),5:sen("market_prices",1,1,"USD/share")})
    batch(347,{1:opening("convertible_2030_face"),3:bs("refinance_draw"),4:cap("refinance_rate",100,"percent"),5:cap("refinance_fee",100,"percent"),6:bs("refinance_fees"),8:cap("refinance_fraction_2030",100,"percent"),10:opening("convertible_2032_face"),11:yr(2032)})
    batch(355,{1:bs("opening_shares",1,"million shares"),2:bs("compensation_shares",1,"million shares"),3:bs("euc_shares",1,"million shares"),4:bs("rescue_shares",1,"million shares"),6:bs("cumulative_share_count_growth",100,"percent"),7:bs("ownership_dilution",100,"percent"),10:opening("convertible_2032_face"),12:bs("refinance_debt")})
    for i,k in [(2,"cash_before"),(3,"scheduled_payment")]:at(361,i,fromrow(stress["failure"],Q+"bear_unfunded_residual.json",{"policy":POL,"floor":0,"field":"failure"},k))
    at(361,4,co("liquidity_floor",1,"USD millions"))
    for i,k in [(1,"cash"),(2,"receivables"),(3,"inventory")]:at(363,i,ev(100*stress["liquidation_recovery_assumptions"][k],Q+"bear_unfunded_residual.json",{"policy":POL,"floor":0,"field":"liquidation_recovery_assumptions"},k,"Conditional stress recovery assumption","percent","analyst_assumption"))
    for i,k in [(4,"recoverable_assets"),(5,"senior_and_nondebt_claims_proxy"),(6,"paid_opening_claims"),(7,"excess_goodwill_or_franchise_realization_required")]:at(363,i,st(k))
    for n in (19,1062):lit(n,"0,00",st("common_price_residual",1,"USD/share"))
    lit(19,"-100%",st("cagr_if_no_interim_distribution",100,"percent"));lit(19,"6,77",sc("Base","entry_15_exact_dates",1,"USD/share"))
    mat=rows(Q+"qa10_candidate_maturity_factor_sensitivity.csv")
    def mv(v,k="price",unit="USD/share"):return fromrow(scalar(mat,"maturity_factor",v,scenario="Base",policy=POL),Q+"qa10_candidate_maturity_factor_sensitivity.csv",{"scenario":"Base","policy":POL,"maturity_factor":v},k,unit=unit)
    mp=rows(Q+"qa10_candidate_maintenance_mapping_sensitivity.csv")
    lo=select(mp,scenario="Base",policy=POL,mapping="historical_lower_maintenance_bound_not_observed");hi=select(mp,scenario="Base",policy=POL,mapping="historical_capped_DA_proxy")
    batch(410,{1:calc(100*(1-float(base["multiple"])/stats["median"]),B+"basis/normalized_historical_statistics.json",{"multiple":"selected Base","median":"normalized historic median"},"median_discount","100*(1-M/median)","percent"),3:mv(.35,"maturity_factor","fraction"),4:mv(.5,"maturity_factor","fraction"),5:mv(.65,"maturity_factor","fraction"),6:mv(.35),7:mv(.5),8:mv(.65),9:fromrow(lo,Q+"qa10_candidate_maintenance_mapping_sensitivity.csv",{"scenario":"Base","policy":POL,"mapping":lo["mapping"]},"multiple",unit="times"),10:fromrow(hi,Q+"qa10_candidate_maintenance_mapping_sensitivity.csv",{"scenario":"Base","policy":POL,"mapping":hi["mapping"]},"multiple",unit="times"),11:fromrow(lo,Q+"qa10_candidate_maintenance_mapping_sensitivity.csv",{"scenario":"Base","policy":POL,"mapping":lo["mapping"]},"price",unit="USD/share"),12:sc("Base","price",1,"USD/share")})
    cv=rows(Q+"convertible2032_intrinsic_sensitivity.csv")
    def cvv(h,k,scale=1,unit="USD/share"):return fromrow(scalar(cv,"hedge_coverage_fraction",h,scenario="Bull",policy=POL),Q+"convertible2032_intrinsic_sensitivity.csv",{"scenario":"Bull","policy":POL,"hedge":h},k,scale,unit)
    seq(418,[cvv(0,"hedge_coverage_fraction",100,"percent"),cvv(.5,"hedge_coverage_fraction",100,"percent"),cvv(1,"hedge_coverage_fraction",100,"percent"),cvv(0,"price"),cvv(.5,"price"),cvv(1,"price"),cvv(0,"note_conversion_intrinsic_premium",1,"USD millions"),cvv(1,"old_qa09_price")])
    batch(422,{2:d("Base","asset_discount_rate",100,"percent"),3:d("Base","steady_growth",100,"percent"),4:d("Base","steady_incremental_roic",100,"percent"),5:d("Base","price_2031",1,"USD/share"),6:d("Bull","price_2031",1,"USD/share"),7:d("Base","price_2031",1,"USD/share","reinvestment_contrast"),8:d("Bull","price_2031",1,"USD/share","reinvestment_contrast"),9:d("Base","steady_incremental_roic",100,"percent")})
    for i,s in [(1,"Base"),(2,"Bull")]:
        z=select(dc,scenario=s,policy=POL,group="central");at(424,i,calc(100*(float((base if s=="Base" else bull)["enterprise_value"])/float(z["enterprise_value_2031"])-1),Q+"qa10_independent_dcf_controls.csv",{"scenario":s,"policy":POL,"other_source":"final_candidate_complete_scenarios.csv"},"IDC_over_DCF","100*(IDC EV / central DCF EV - 1)","percent"))
    batch(426,{1:d("Base","inherited_implied_incremental_return_2032",100,"percent","reinvestment_contrast"),2:d("Bull","inherited_implied_incremental_return_2032",100,"percent","reinvestment_contrast"),4:d("Base","steady_incremental_roic",100,"percent","reinvestment_contrast"),5:d("Base","extra_cash_capex_2031",1,"USD millions","reinvestment_contrast"),6:d("Bull","extra_cash_capex_2031",1,"USD millions","reinvestment_contrast")})
    batch(428,{1:bd("price",1,"USD/share"),2:bd("cagr",100,"percent"),9:bd("enterprise_value")});lit(1062,"0,656",bd("price",1,"USD/share"))
    o=select(rows(B+"operating_path.csv"),year=2027)
    def bo(k,scale=1,unit="USD millions"):return fromrow(o,B+"operating_path.csv",{"year":2027},k,scale,unit)
    rev=bo("revenue");prior=op("revenue_2026",1,"USD millions");eb=bo("ebit");da=bo("da");wc=bo("delta_wc");cx=bo("cash_capex");mx=bo("maintenance_capex");gx=bo("growth_capex");sb=bo("sbc_expensed");cs=bo("sbc_capitalized");cb=bo("comp_budget");pre=bo("cash_fcf_before_comp");ff=bo("economic_fcff");idc=bo("maintenance_fcff")
    seq(878,[yr(2027),prior,calc(1+bear["operating"]["growth"][0],bi,"/operating/growth/0","growth_factor","1+growth","times"),rev,rev,op("ebit_margin_before_incremental_adjustment_cost",100,"percent",0),neg(op("incremental_adjustment_cash_expense",1,"USD millions",0)),eb,eb,zero,co("tax_rate",100,"percent"),bo("operating_tax"),rev,co("ppe_da_revenue_pct",100,"percent",0),co("existing_intangible_amortization",1,"USD millions",0),da,rev,prior,op("wc_on_incremental_revenue",100,"percent"),wc,rev,op("cash_capex_pct",100,"percent",0),cx,rev,op("maintenance_revenue_pct",100,"percent"),mx,gx,rev,op("sbc_pct",100,"percent",0),sb,rev,op("capitalized_sbc_pct",100,"percent",0),cs,cb,eb,da,sb,cx,wc,pre,pre,cb,ff,ff,gx,idc])
    nh=rows(Q+"normalized_historical_denominators.csv")
    for y,offset in [(2024,0),(2025,11)]:
        rr=select(nh,year=y)
        def he(k):return fromrow(hist[str(y)],hp,"/years/"+str(y),k,kind="reported_fact")
        def hr(k,scale=1,unit="USD millions"):return fromrow(rr,Q+"normalized_historical_denominators.csv",{"year":y},k,scale,unit)
        vals=[yr(y),he("ebit"),hr("tax_operating"),he("da_total"),hr("maintenance"),hr("delta_wc"),hr("capitalized_sbc",-1),hr("fcf_normalized_unlevered"),hr("ev"),hr("fcf_normalized_unlevered"),hr("multiple",1,"times")]
        for i,e in enumerate(vals,offset+1):at(880,i,e)
    pe=bs("placement_price",1,"USD/share");gross=bs("external_equity_gross");fees=bs("external_equity_fees");net=bs("external_equity_net");rs=bs("rescue_shares",1,"million shares");opening_sh=bs("opening_shares",1,"million shares");end_sh=bs("ordinary_shares",1,"million shares")
    seq(882,[cap("market_price_assumption",1,"USD/share"),one,cap("placement_discount",100,"percent"),pe,gross,fees,net,gross,pe,rs,bs("refinance_draw"),cap("refinance_fee",100,"percent"),bs("refinance_fees"),bs("refinance_debt"),opening("convertible_2032_face"),bs("cash_excess"),bs("net_debt"),opening_sh,bs("compensation_shares",1,"million shares"),bs("euc_shares",1,"million shares"),rs,end_sh,one,opening_sh,end_sh,bs("ownership_dilution",100,"percent"),bs("cumulative_share_count_growth",100,"percent")])
    bf=sc("Base","fcf_idc_normalized_unlevered");bm=sc("Base","multiple",1,"times");ev0=sc("Base","enterprise_value");nd=sc("Base","net_debt");eq=sc("Base","equity_before_legacy_options");os=sc("Base","vested_legacy_itm_option_shares",1,"million shares");pro=sc("Base","legacy_option_exercise_proceeds");sh=sc("Base","shares",1,"million shares");pr=sc("Base","price",1,"USD/share")
    seq(884,[bf,bm,ev0,ev0,nd,eq,os,pro,eq,pro,sh,os,pr,const(15,"P15 denotes required annual return","percent"),pr,const(1.15,"1 + required return 0.15","times"),yrse,sc("Base","entry_15_exact_dates",1,"USD/share"),pr,refe,one,yrse,const(-1,"Subtract one to convert growth factor to return"),sc("Base","cagr_exact_dates",100,"percent")])
    prefixes={"JOINT_MARKET_":"market_prices","RESCUE_BUDGET_":"rescue_share_budgets","EUC_ELIGIBLE_":"euc_eligible_fractions","EUC_CAP_":"euc_free_share_capacities_m","MATURITY_":"maturity_factors","TERMINAL_MARGIN_DELTA_":"terminal_margin_changes_pp","EUC_OBLIGATION_":"euc_obligation_multipliers","MAINTENANCE_":"maintenance_pct","ADJUSTMENT_COST_":"operating_adjustment_cost_multiplier","REFINANCE_FRACTION_":"refinance_fractions","REFINANCE_RATE_":"refinance_rates"}
    for n in list(range(827,852))+list(range(854,870)):
        label=lines[n-1].split("|")[1].strip()
        for prefix,k in prefixes.items():
            if label.startswith(prefix):
                value=float(label[len(prefix):]);i=bear["sensitivities"][k].index(value)
                e=sen(k,i,1,"USD/share" if k=="market_prices" else "million shares" if k=="euc_free_share_capacities_m" else "percentage points" if k=="terminal_margin_changes_pp" else "fraction")
                at(n,1,(*e[:-1],"mixed"));break
        else:
            if label in bear["sensitivities"]["annual_market_price_paths"]:
                for i,(y,v) in enumerate(bear["sensitivities"]["annual_market_price_paths"][label].items(),1):
                    at(n,i,ev(v,bi,"/sensitivities/annual_market_price_paths/"+label+"/"+y,"annual_market_price","Conditional annual issue-price path","USD/share","analyst_assumption"))
            elif label=="RCF_EXIT_COLLATERAL_14.42":
                at(n,1,ev(14.42,B+"build_continuity.py","sensitivity_set/RCF_EXIT_COLLATERAL_14.42","restricted_cash","Explicit restricted-cash sensitivity, not new expense","USD millions","analyst_assumption","mixed"))
    for n in range(758,767):
        rr=next(x for x in cont["dcf_controls"] if x["wacc"]==[.10,.12,.14][(n-758)//3] and x["growth"]==[.01,.02,.03][(n-758)%3])
        for i,k in [(1,"wacc"),(2,"growth")]:at(n,i,ev(rr[k],cp,{"wacc":rr["wacc"],"growth":rr["growth"]},k,"DCF grid analyst assumption","fraction","analyst_assumption"))
    for n,k,indices,scale,unit in [(892,"operating_adjustment_cost_multiplier",[3,4,5],1,"times"),(893,"maintenance_pct",[2,3,4],100,"percent"),(897,"rescue_share_budgets",[2,3,4],100,"percent"),(898,"euc_free_share_capacities_m",[3,4,5,6],1,"million shares"),(900,"euc_eligible_fractions",[2,3,4,5],100,"percent"),(901,"refinance_fractions",[4,5,6,7],100,"percent"),(903,"refinance_rates",[3,4,5],100,"percent")]:
        for idx,i in enumerate(indices):at(n,i,sen(k,idx,scale,unit))
    for i in (1,2):at(892,i,op("incremental_adjustment_cash_expense",1,"USD millions",i-1))
    batch(894,{1:co("ppe_da_revenue_pct",100,"percent",0),2:co("ppe_da_revenue_pct",100,"percent",4)})
    for n,indices in [(895,[4,5,6,7]),(896,[3,4,5,6])]:
        for ix,i in enumerate(indices):at(n,i,sen("market_prices",ix,1,"USD/share"))
    at(896,7,ev(1,bi,"/sensitivities/annual_market_price_paths/LATE_DECLINE_6_4_2_1/2031","annual_market_price","Adverse sensitivity price in 2031","USD/share","analyst_assumption"));at(899,2,bs("acquisition_aggregated_total_shares",1,"million shares"))
    for n,i in [(901,2),(587,3)]:at(n,i,opening("convertible_2030_face"))
    at(902,3,opening("convertible_2032_face"))
    for i,v in enumerate((.06,.08,.10,.12),3):at(904,i,frv(v,"new_financing_rate",100,"percent"))
    for i,v in enumerate((.1,.12,.14),2):at(906,i,ev(100*v,bi,"/valuation/dcf_control/wacc_grid","wacc_grid","Discount rate sensitivity","percent","analyst_assumption"))
    for i,v in enumerate((.01,.02,.03),4):at(907,i,ev(100*v,bi,"/valuation/dcf_control/growth_grid","growth_grid","Growth sensitivity","percent","analyst_assumption"))
    at(907,3,op("growth",100,"percent",4));batch(908,{2:sp("Base","wc_on_incremental_revenue",100,"percent"),3:sp("Bull","wc_on_incremental_revenue",100,"percent")})
    seq(909,[*[op("growth",100,"percent",i) for i in range(5)],*[sp("Base","growth",100,"percent",i) for i in range(5)],*[sp("Bull","growth",100,"percent",i) for i in range(5)]])
    seq(910,[op("cash_capex_pct",100,"percent",0),op("cash_capex_pct",100,"percent",4),sp("Base","cash_capex_pct",100,"percent",0),sp("Base","cash_capex_pct",100,"percent",4),sp("Bull","cash_capex_pct",100,"percent",0),sp("Bull","cash_capex_pct",100,"percent",4),co("maintenance_revenue_pct",100,"percent")])
    lit(920,"63",bs("completed_months",1,"months"))
