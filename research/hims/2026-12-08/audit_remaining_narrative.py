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


    # Final author pass: exact model occurrences, calendar semantics and
    # formula operands. No assignment by numeric coincidence across paragraphs.
    import copy, importlib.util
    spec=importlib.util.spec_from_file_location("hims_model_review_extra",root/Q/"basis/model.py")
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    def draw(s,floor,policy=POL):
        cfg=copy.deepcopy(model);cfg["common"]["liquidity_floor"]=floor
        run=mod.run_capital(cfg,s,policy)
        return calc(sum(x["new_financing"] for x in run["months"] if str(x["date"]).startswith("2027")),Q+"basis/model.py",{"scenario":s,"policy":policy,"cash_floor":floor,"year":2027},"gross_draws_2027","Sum new financing by month in 2027, holding all other model inputs fixed")
    def floor(v):return ev(v,qi,"/common/liquidity_floor","sensitivity_cash_floor","Explicit tested operating cash floor","USD millions","analyst_assumption")
    for n,v in [(301,0),(302,100),(303,200)]:batch(n,{1:floor(v),2:draw("Base",v)})
    batch(298,{1:draw("Base",200),3:floor(200)})
    batch(305,{1:floor(200),2:draw("Bull",200),4:draw("Base",200,"economic_neutralization")})
    figure=json.loads((package/"figure_source_inputs.json").read_text())
    bc=figure["base_2031_cost_percent"];be=bear["operating"]["terminal_cost_bridge"]
    # Bull bridge is an explicit author scenario in the source itself, not a reported segment margin.
    bull_cost={"gross_profit":60,"marketing":24,"operations_support":9.5,"technology_development":6,"general_admin":7.5}
    assert abs(bull_cost["gross_profit"]-sum(v for k,v in bull_cost.items() if k!="gross_profit")-100*model["scenarios"]["Bull"]["ebit_margin"][-1])<1e-10
    def bcost(k):return ev(bc[k],"figure_source_inputs.json","/base_2031_cost_percent/"+k,k,"Explicit Base terminal cost assumption","percent","analyst_assumption")
    def ucost(k):return ev(bull_cost[k],"data/thesis-reports.json","HIMS source line 911, Bull cost bridge",k,"Explicit Bull terminal cost assumption; arithmetic sum reconciled to selected model EBIT margin","percent","analyst_assumption")
    def ecost(k):return inp(be,bi,"/operating/terminal_cost_bridge",k,100,"percent")
    batch(323,{1:ecost("gross_margin"),2:bcost("gross_profit"),3:ucost("gross_profit")})
    lit(161,"26,5%",calc(bull_cost["gross_profit"]-bull_cost["marketing"]-bull_cost["operations_support"],"data/thesis-reports.json","HIMS source line 911","bull_contribution_proxy","Gross margin - marketing - operations","percent"))
    seq(911,[op("ebit_margin_before_incremental_adjustment_cost",100,"percent",4),sp("Base","ebit_margin",100,"percent",4),sp("Bull","ebit_margin",100,"percent",4),*[ecost(k) for k in ("gross_margin","marketing_pct","operations_pct","technology_pct","general_admin_pct")],*[bcost(k) for k in ("gross_profit","marketing","operations_support","technology_development","general_admin")],*[ucost(k) for k in ("gross_profit","marketing","operations_support","technology_development","general_admin")]])
    fq=[x for x in figure["quarterly"] if x["period"].startswith("2025")]
    assert len(fq)==4
    fy_revenue=sum(x["revenue_musd"] for x in fq)
    fy_marketing=sum(x["marketing_musd"] for x in fq)
    fy_ga=sum(x["general_admin_musd"] for x in fq)
    fy_ebit=sum(x["ebit_musd"] for x in fq)
    endrev=cont["continuation"]["operating"][-1]["revenue"]
    endmarketing=endrev*be["marketing_pct"];endga=endrev*be["general_admin_pct"]
    def bridgecalc(v,key,formula,unit="USD millions"):
        return calc(v,"figure_source_inputs.json",{"period":"FY2025","other_model":"QA11 continuity operating and terminal cost bridge"},key,formula,unit)
    batch(339,{7:bridgecalc(100*fy_ebit/fy_revenue,"fy2025_ebit_margin","100*sum(EBIT)/sum(revenue)","percent"),10:bridgecalc(endmarketing,"bear_marketing_2031","Bear terminal revenue * marketing_pct"),11:bridgecalc(100*(endmarketing/fy_marketing-1),"marketing_growth","100*(terminal marketing/FY2025 marketing-1)","percent"),12:bridgecalc(fy_marketing,"fy2025_marketing","Sum quarterly marketing"),14:bridgecalc(100*(endrev/fy_revenue-1),"revenue_growth","100*(terminal revenue/FY2025 revenue-1)","percent"),15:bridgecalc(endga,"bear_ga_2031","Bear terminal revenue * general_admin_pct"),16:bridgecalc(fy_ga,"fy2025_ga","Sum quarterly G&A")})
    balance=fromrow(model["metadata"],qi,"/metadata","balance_shares",unit="million shares",kind="reported_fact")
    datedshares=fromrow(model["metadata"],qi,"/metadata","reference_shares",unit="million shares",kind="reported_fact")
    batch(569,{3:balance,8:datedshares})
    lit(243,"234,40",balance)
    lit(573,"60%",calc(100*(1-common["net_settlement_withholding_fraction"]),qi,"/common/net_settlement_withholding_fraction","net_award_share_fraction","100*(1-cash withholding fraction)","percent"))
    batch(583,{8:balance,9:calc(model["metadata"]["balance_shares"]*bear["capital"]["max_rescue_shares_fraction_opening"],bi,"/capital/max_rescue_shares_fraction_opening","rescue_share_budget","Opening economic shares times conditional rescue budget","million shares")})
    batch(585,{2:calc(100*(bear["sensitivities"]["euc_obligation_multipliers"][1]-1),bi,"/sensitivities/euc_obligation_multipliers/1","uplift","100*(factor-1)","percent"),3:calc(100*(bear["sensitivities"]["euc_obligation_multipliers"][2]-1),bi,"/sensitivities/euc_obligation_multipliers/2","uplift","100*(factor-1)","percent")})
    batch(587,{6:opening("convertible_2032_face")})
    lit(479,"30",op("incremental_adjustment_cash_expense",1,"USD millions",0));lit(479,"15",op("incremental_adjustment_cash_expense",1,"USD millions",1))
    # Three chronological stock settlement paths: each annual value has its own pointer.
    paths=bear["sensitivities"]["annual_market_price_paths"]
    for first,label in [(3,"LATE_DECLINE_8_7_6_4"),(12,"LATE_DECLINE_8_6_4_2"),(17,"LATE_DECLINE_6_4_2_1")]:
        for i,y in enumerate(range(2028,2032)):
            at(351,first+i,ev(paths[label][str(y)],bi,"/sensitivities/annual_market_price_paths/"+label+"/"+str(y),"annual_stock_price","Conditional issue price path","USD/share","analyst_assumption"))
    batch(351,{1:cap("market_price_assumption",1,"USD/share"),2:calc(bear["capital"]["market_price_assumption"]*(1-bear["capital"]["placement_discount"]),bi,"/capital","placement_price","Market price*(1-discount)","USD/share"),9:cap("placement_discount",100,"percent"),10:fromrow(select(sr,label="LATE_DECLINE_8_7_6_4"),B+"sensitivity_results.csv",{"label":"LATE_DECLINE_8_7_6_4"},"shares",unit="million shares"),11:fromrow(select(sr,label="LATE_DECLINE_8_7_6_4"),B+"sensitivity_results.csv",{"label":"LATE_DECLINE_8_7_6_4"},"price",unit="USD/share")})
    # Valuation values and independent DCF assumptions.
    for n in (11,1095):lit(n,"14,87",refe)
    for n in (369,672):lit(n,"25%",co("tax_rate",100,"percent"))
    lit(373,"3%",co("maintenance_revenue_pct",100,"percent"))
    lit(382,"16,9962",sc("Base","multiple",1,"times"))
    br=rows(Q+"candidate_multiple_selection_bridge.csv")
    rb=select(br,scenario="Base",policy=POL)
    lit(404,"0,50",fromrow(rb,Q+"candidate_multiple_selection_bridge.csv",{"scenario":"Base","policy":POL},"maturity_persistence_factor",unit="fraction",kind="analyst_assumption"))
    lit(405,"0,70294",fromrow(rb,Q+"candidate_multiple_selection_bridge.csv",{"scenario":"Base","policy":POL},"cash_realization_ratio",unit="fraction"))
    for n in (400,424):lit(n,"17",sc("Base","multiple",1,"times"))
    
    # Repeated equation constants are not financial observations.
    for n,raw,reason in [(19,"15","Required annual return percent"),(450,"15%","Required annual return percent"),(1062,"15%","Required annual return percent")]:lit(n,raw,const(15,reason,"percent"))
    for n in (16,456,729):
        for v in (10,12,15,20):lit(n,str(v),const(v,"Required annual return label","percent"))
    for n in (890,808):
        for raw,v in (("0",0),("200",200)):
            if any(m.group().strip()==raw for m in toks(n)): 
                for i,m in enumerate(toks(n),1):
                    if m.group().strip()==raw:at(n,i,floor(v))
    # Convertible contractual inputs and finite amortisation DCF.
    cvinfo={"reported_conversion_price":1000/33.859}
    def cv(k,u="USD millions"):return fromrow(cvinfo,Q+"build_qa10_convertible_controls.py","1000/CONVERSION_RATE",k,unit=u,kind="reported_fact")
    face=opening("convertible_2032_face")
    conv=ev(33.859,Q+"build_qa10_convertible_controls.py","CONVERSION_RATE","conversion_rate","Disclosed initial conversion rate per $1,000; Q3 debt note","shares per USD1000","reported_fact")
    und=calc(402.5/1000*33.859,Q+"build_qa10_convertible_controls.py","FACE/1000*CONVERSION_RATE","underlying_shares_m","Principal/1000 * conversion rate","million shares")
    batch(416,{2:face,3:cv("reported_conversion_price","USD/share")})
    batch(708,{2:face,3:face,4:const(1000,"Note face denomination","USD"),5:conv,6:und,7:und,8:neg(face),9:zero})
    amort=co("existing_intangible_amortization",1,"USD millions",4)
    remaining=calc(f("amort_2031_plus")-common["existing_intangible_amortization"][-1],fp,{"operand":"amort_2031_plus","model":"2031 amortization"},"remaining_amortization","2031 and thereafter amortization less 2031 allocated amortization")
    batch(741,{7:amort,8:fact("amort_2031_plus"),9:amort,10:remaining,11:amort,12:amort,13:amort,14:amort,15:amort,16:calc(f("amort_2031_plus")-6*common["existing_intangible_amortization"][-1],fp,{"operand":"amort_2031_plus","model":"2031 amortization"},"last_amortization","Remaining amortization after six annual allocations"),17:co("tax_rate",100,"percent")})
    dcfi=bear["valuation"]["dcf_control"]
    def di(k,scale=100,index=None):return inp(dcfi,bi,"/valuation/dcf_control",k,scale,"percent",index)
    batch(743,{11:di("wacc"),12:di("growth"),13:di("wacc_grid",100,0),14:di("wacc_grid",100,1),15:di("wacc_grid",100,2),16:di("growth_grid",100,0),17:di("growth_grid",100,1),18:di("growth_grid",100,2)})
    batch(771,{4:d("Base","steady_growth",100,"percent"),5:d("Base","steady_incremental_roic",100,"percent"),6:d("Base","asset_discount_rate",100,"percent")})
    for i,k in [(6,"Bear"),(7,"Base"),(8,"Bull")]:
        at(905,i,op("growth",100,"percent",4) if k=="Bear" else sp(k,"growth",100,"percent",4))
    lit(999,"0,35",inp(bear["valuation"],bi,"/valuation","maturity_factor",1,"fraction"))
    for raw,s in (("0,50","Base"),("0,75","Bull")):lit(999,raw,fromrow(select(br,scenario=s,policy=POL),Q+"candidate_multiple_selection_bridge.csv",{"scenario":s,"policy":POL},"maturity_persistence_factor",unit="fraction",kind="analyst_assumption"))
    lit(1043,"62,5",fact("legal_9m"))


    # Re-opened issuer / SEC sources, with explicit dated facts.
    batch(66,{3:fact("hims_monthly"),4:fact("hims_intro")})
    batch(67,{1:fact("amazon_message_start"),2:fact("amazon_video_start")})
    batch(86,{2:fact("hims_intro"),3:fact("hims_monthly")})
    batch(87,{2:fact("amazon_message_start"),3:fact("amazon_video_start")})
    batch(122,{1:fact("euc_q3_approx_revenue"),2:fc(100*((f("q3_total_revenue")-f("euc_q3_approx_revenue"))/f("prior_q3_total_revenue")-1),["q3_total_revenue","euc_q3_approx_revenue","prior_q3_total_revenue"],"growth_ex_euc","100*((current revenue-approximate Eucalyptus contribution)/prior revenue-1); not organic growth","percent")})
    lit(109,"36",calc(json.loads((package/"tweet_calculations.json").read_text())["outputs"]["adjusted"]["semaglutide"],"tweet_calculations.json","/outputs/adjusted/semaglutide","adjusted_semaglutide","Rounded adjusted sales estimate","USD billions"))
    lit(132,"11",calc(len(figure["quarterly"]),"figure_source_inputs.json","/quarterly","count_quarters","Number of quarters in operative evidence","quarters"))
    mg=json.loads((package/"management_source_inputs.json").read_text())
    m0=mg["guidance"][0];mid=(m0["low"]+m0["high"])/2
    def mgv(k,sign=1):return fromrow(m0,"management_source_inputs.json","/guidance/0",k,sign,kind="management_guidance_point" if k in ("low","high") else "reported_fact")
    def mcalc(v,k,formula):return calc(v,"management_source_inputs.json","/guidance/0",k,formula)
    batch(236,{2:const(2,"Two guidance endpoints"),4:mgv("low"),5:mgv("high",-1),6:const(2,"Two guidance endpoints"),7:mcalc(mid,"midpoint","(low+high)/2"),8:mgv("actual"),9:mcalc(mid,"midpoint","(low+high)/2"),10:mcalc(m0["actual"]-mid,"beat","actual-midpoint")})
    # Collateral example is a sensitivity, not a quoted bank undertaking.
    lc= f("letters_credit")
    collat=ev(103,B+"build_continuity.py","sensitivity_set/RCF_EXIT_COLLATERAL_14.42","collateral_percentage","Explicit collateral stress ratio; 103% of disclosed historical letters of credit","percent","analyst_assumption")
    restricted=fc(lc*1.03,["letters_credit"],"restricted_collateral","Historical letters of credit * 1.03 sensitivity")
    for n,ids in [(349,(1,2,3)),(587,(11,13,12))]:batch(n,{ids[0]:restricted,ids[1]:collat,ids[2]:fact("letters_credit")})
    lit(353,"50%",cap("max_rescue_shares_fraction_opening",100,"percent"))
    # Reproduce the earlier no-refinancing comparison at May 2030 under
    # identical operating inputs. Only the exact prior horizon-specific
    # diagnostic is accepted; a changed result remains a visible gap.
    spec2=importlib.util.spec_from_file_location("hims_continuity_author_review",root/B/"build_continuity.py")
    m2=importlib.util.module_from_spec(spec2);spec2.loader.exec_module(m2)
    prior_cfg=copy.deepcopy(bear);prior_cfg["capital"]["refinance_fraction_2030"]=0
    prev=m2.continuation(prior_cfg,unlimited=True)
    may=[x for x in prev["months"] if str(x["date"]).startswith("2030-05")]
    if may:
        need=float(may[-1]["cumulative_rescue_shares"])
        budget=model["metadata"]["balance_shares"]*bear["capital"]["max_rescue_shares_fraction_opening"]
        # The prior-version diagnostic may differ by event vs month-end.
        # If not equal at stated precision do not bind this historical output.
        if abs(need-119.77)<.005000001:
            sel={"scenario":"Bear","refinance_fraction_2030":0,"unlimited":True,"month":"2030-05"}
            def eqdiag(v,k,form,u="million shares"):return calc(v,B+"build_continuity.py",sel,k,form,u)
            batch(353,{3:eqdiag(need,"required_rescue_shares","Cumulative rescue issuance in May 2030"),4:eqdiag(budget,"rescue_budget","Opening shares*rescue cap fraction"),5:eqdiag(need-budget,"share_shortfall","Required shares-budget"),6:eqdiag((need-budget)*bear["capital"]["market_price_assumption"]*(1-bear["capital"]["placement_discount"]),"gross_shortfall","Share shortfall * conditional issue price","USD millions")})
    # Exact day-count and the five-year alternative, which is not the selected horizon.
    batch(386,{1:calc(float(base["equity_before_legacy_options"])/float(base["shares"]),Q+"final_candidate_complete_scenarios.csv",{"scenario":"Base","policy":POL},"simple_price_before_options","Pre-option equity / common shares","USD/share"),3:refe,5:yrse,8:yrse,9:const(15,"Required annual return percent","percent"),10:calc(float(base["price"])/(1.15**5),Q+"final_candidate_complete_scenarios.csv",{"scenario":"Base","policy":POL},"five_year_entry_15","Selected price / (1.15)^5, diagnostic not exact-date result","USD/share")})
    lit(398,"32,01",fromrow(select(rows(Q+"normalized_annual_peer_control.csv"),ticker="DOCS"),Q+"normalized_annual_peer_control.csv",{"ticker":"DOCS"},"multiple",unit="times"))
    # Opening acquisition amounts and the explicit ledger proxy schedule.
    o=model["opening"]
    led=mod.obligation_ledger(model)
    def le(key):
        row=select(led,key=key)
        return fromrow(row,Q+"basis/model.py",{"ledger_key":key},"amount",kind="analyst_assumption")
    euc=fc(f("euc_deferred_original")-f("euc_deferred_paid"),["euc_deferred_original","euc_deferred_paid"],"euc_deferred_proxy","Original deferred consideration - paid cash; accounting proxy")
    batch(666,{1:fact("euc_deferred_original"),2:fact("euc_deferred_paid"),3:euc,16:opening("deferred_book"),17:euc,18:calc(o["deferred_book"]-o["eucalyptus_deferred_proxy"],qi,"/opening","other_deferred","Book deferred consideration - Euc proxy"),19:le("OTHER_DEFERRED_2026"),20:le("OTHER_DEFERRED_2027"),21:le("ZAVA_FIXED_2027-03-31"),22:le("ZAVA_FIXED_2028-03-31"),25:le("RESIDUAL_EARNOUT_CARRYING_PROXY_2027-03-31"),26:le("RESIDUAL_EARNOUT_CARRYING_PROXY_2028-03-31"),27:le("RESIDUAL_EARNOUT_CARRYING_PROXY_2029-03-31"),31:le("LEGAL_OPENING_PROVISION_PROXY"),32:le("PEPTIDE_UNPAID_MILESTONE_PROXY"),33:le("RPA_UNWIND_STRESS"),36:le("CONVERTIBLE_2030_PRINCIPAL")})
    dates=["2026-12-01","2027-03-01","2027-06-01","2027-09-01","2027-12-01"]
    for i,day in enumerate(dates):
        w=select(led,key="EUC_DEFERRED_"+day)["amount"]*65/o["eucalyptus_deferred_proxy"]
        at(666,4+2*i,calc(w,Q+"basis/model.py",{"ledger_key":"EUC_DEFERRED_"+day},"schedule_weight","Ledger amount * total weights / deferred proxy","weight"))
        at(666,5+2*i,const(65,"Sum of five explicitly stated deferred installment weights","weight"))
    batch(710,{7:fc(f("ceo_june2020_grant1")+f("ceo_june2020_grant2"),["ceo_june2020_grant1","ceo_june2020_grant2"],"ceo_total_granted","Sum both CEO performance option tranches","million options"),8:fact("ceo_june2020_exercised")})
    # Stress source inputs and recovery ratios, never a forecast of actual sale proceeds.
    def rec(k):return ev(stress["liquidation_recovery_assumptions"][k]*100,Q+"bear_unfunded_residual.json",{"policy":POL,"floor":0,"field":"liquidation_recovery_assumptions"},k,"Conditional asset recovery ratio","percent","analyst_assumption")
    batch(810,{1:rec("receivables"),2:fact("receivables"),3:rec("inventory"),4:fact("inventory"),5:rec("ppe_software"),6:fact("ppe_software"),7:calc(o["convertible_2030_face"]+o["convertible_2032_face"],qi,"/opening","financial_principal","Sum outstanding convertible principal"),8:fact("accounts_payable"),9:fact("accrued_liabilities"),10:fact("deferred_revenue"),11:fc(f("deferred_current")+f("deferred_noncurrent"),["deferred_current","deferred_noncurrent"],"deferred_book","Sum current and noncurrent deferred acquisition payable"),12:fc(f("earnout_current")+f("earnout_noncurrent"),["earnout_current","earnout_noncurrent"],"earnout_book","Sum current and noncurrent earn-out consideration"),13:fc(f("lease_current")+f("lease_noncurrent"),["lease_current","lease_noncurrent"],"lease_book","Sum current and noncurrent operating lease liabilities"),14:fact("other_noncurrent_liabilities"),15:fact("rou_assets"),16:fact("dta")})
    lit(898,"19,9%",fact("euc_contract_share_cap"))
    for idx,year in [(4,2024),(5,2025)]:
        at(905,idx,calc(100*(hist[str(year)]["revenue"]/hist[str(year-1)]["revenue"]-1),hp,{"year":year,"previous_year":year-1},"historical_sales_growth","100*(FY revenue/prior FY revenue-1)","percent"))
    lit(1043,"60",fact("ftc_accrual_approx"))
    # Mathematical constants in the explicitly named equation positions.
    for n,indices,v,reason in [(229,[5],1,"Subtract one for relative change"),(229,[6],100,"Decimal to percent"),(231,[5],100,"Decimal to percent"),(233,[11],100,"Decimal to percent"),(237,[4,8,17,21],2,"Two guidance endpoints"),(237,[12,25],1,"Subtract one for relative change"),(237,[13,26],100,"Decimal to percent"),(386,[4,6,7],1,"Exponent numerator, subtraction and compounding identity"),(460,[1],-1,"Prior annual time index t-1"),(460,[2],1,"One plus growth"),(462,[1],-1,"Prior annual time index t-1"),(579,[1],1,"Gross financing denominator identity"),(583,[2,5],1,"Discount and fee denominator identity"),(589,[1],1,"Ownership complement"),(589,[2],-1,"Relative increase minus one"),(672,[2],1000000,"Shares to million shares"),(693,[5,11],2,"Two eligible positive observations"),(693,[7],-1,"Sample variance denominator n-1"),(726,[1,3],1,"Return formula identity"),(726,[2],-1,"Subtract one for CAGR"),(743,[7,9,19],1,"Discount/reinvestment formula identity"),(743,[10],6,"Six explicit annual periods"),(773,[5,11,12,13,16,17,20,22],1,"Transition, discount and reinvestment formula identity"),(773,[6,23],5,"Five explicit annual transition periods"),(775,[5],0,"Nonnegative incremental capital expenditure floor"),(775,[7],1,"One-period forward NOPAT index"),(821,[1],100,"Explicit warning against certainty, not assigned probability"),(905,[9],2,"Two eligible historical multiple observations")]:
        for idx in indices:at(n,idx,const(v,reason))

    # The reinforced-review threshold is the literal comparator in the original QA10 executable red-team rule.
    import ast
    threshold_path=Q+"build_quantitative_closure.py"
    rule=[node.value for node in ast.walk(ast.parse((root/threshold_path).read_text())) if isinstance(node,ast.keyword) and node.arg=="red_team_gt_25pct_median"]
    assert len(rule)==1 and isinstance(rule[0],ast.Compare) and isinstance(rule[0].comparators[0],ast.Constant)
    lit(410,"25%",ev(100*rule[0].comparators[0].value,threshold_path,"AST keyword red_team_gt_25pct_median / comparator","red_team_median_threshold","Explicit QA10 enhanced-review policy: absolute multiple deviation from historical median exceeds threshold; not an observed market value or probability","percent","method_constant"))
