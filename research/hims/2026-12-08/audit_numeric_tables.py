#!/usr/bin/env python3
"""Candidate numerical reconciliation. Explicit field selectors, not value-only matching.
Run via reproduce_all.py after regenerating the frozen models. No self-ratification.
"""
from pathlib import Path
from datetime import date
import csv
import hashlib
import json
import math
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[3]
PACKAGE = Path(__file__).resolve().parent
Q = "model/qa10/"
B = "model/qa11/"
D = "model/dcf/"
POLICY = "net_stock_settlement"

def reconcile(model_root, output):
    model_root = Path(model_root)
    report = next(x for x in json.loads((ROOT / "data/thesis-reports.json").read_text())["reports"] if x["ticker"] == "HIMS")
    watch = next(x for x in json.loads((ROOT / "data/public-theses.json").read_text())["records"] if x["ticker"] == "HIMS")
    actual_lines = report["source_text"].splitlines()
    appendix_start=actual_lines.index("Retribución comparada y exposición económica de la dirección")
    appendix_end=actual_lines.index("5. Liquidez: financiación condicionada y reserva operativa")
    # The legacy model checks retain their original anchors. New appendix has its own explicit field checks.
    legacy_line_numbers=list(range(1,appendix_start+1))+list(range(appendix_end+1,len(actual_lines)+1))
    lines=[actual_lines[n-1] for n in legacy_line_numbers]
    assert len(lines)==1057 and lines[246]=="5. Liquidez: financiación condicionada y reserva operativa"
    records, mismatches, charts = [], [], []
    def load(path):
        return json.loads((model_root / path).read_text())
    def rows(path):
        with (model_root / path).open() as f:
            return list(csv.DictReader(f))
    def select(rs, **conditions):
        matches = [r for r in rs if all(str(r[k]) == str(v) for k,v in conditions.items())]
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one model row for {conditions}, found {len(matches)}")
        return matches[0]
    def parse(raw, style="es"):
        # A table declares its display convention; no arbitrary unit multiplier search.
        s = raw.strip().replace("−","-").replace("×","").replace("%","").replace("USD","").strip()
        if "," in s:
            s = s.replace(".","").replace(",",".")
        elif style == "es" and re.fullmatch(r"[-+]?\d{1,3}(?:\.\d{3})+",s):
            s = s.replace(".","")
        if not re.fullmatch(r"[-+]?\d+(?:\.\d+)?",s):
            raise ValueError("Non-numeric cell: " + raw)
        return float(s), len(s.split(".")[1]) if "." in s else 0
    def check(line, col, raw, expected, path, selector, field, formula, unit, kind="calculated", style="es"):
        actual_line = legacy_line_numbers[line-1] if line>0 else -line
        row = dict(line=actual_line, cell=col, displayed=raw, exact=expected, model_file=path, selector=selector, field=field, formula=formula, unit=unit, kind=kind)
        if expected in (None,""):
            ok = raw.strip() in {"N/D","No divulgado","No aplicable",""}
            row["tolerance"]=None
        elif isinstance(expected,str) and not re.fullmatch(r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?",expected):
            ok = raw.strip() == expected
            row["tolerance"]=None
        else:
            actual, decimals = parse(raw, style)
            tolerance = 0.5 * 10**(-decimals) + 1e-9
            ok = math.isclose(actual,float(expected),rel_tol=0,abs_tol=tolerance)
            row.update(exact=float(expected), displayed_numeric=actual,tolerance=tolerance)
        row["status"]="reconciled_to_model" if ok else "mismatch"
        records.append(row)
        if not ok: mismatches.append(row)
    def table(start, header):
        if lines[start-1] != header: raise ValueError(f"Changed table heading at {start}; review selectors before reuse")
        for i in range(start,len(lines)):
            if not lines[i].startswith("|"): break
            yield i+1,[c.strip() for c in lines[i].strip("|").split("|")]
    def cell(n,cells,col,value,path,sel,key,formula,unit="USD millions",kind="calculated",style="es"):
        check(n,col,cells[col],value,path,sel,key,formula,unit,kind,style)
    def fields(n,cells,model,path,sel,keys,formulas,units=None,style="es",kind="calculated",offset=1):
        for j,key in enumerate(keys):
            unit=units[j] if units else "USD millions"
            cell(n,cells,j+offset,model[key],path,sel,key,formulas[j],unit,kind,style)
    model = load(Q+"basis/model_inputs.json")
    bear = load(B+"continuity_inputs.json")
    cont = load(B+"continuity_results.json")
    stat = load(B+"basis/normalized_historical_statistics.json")
    history = load(Q+"basis/history_inputs.json")
    normalized = rows(Q+"normalized_historical_denominators.csv")
    ops_legacy = rows(Q+"annual_operating_capital_bridge.csv")
    ops_bear = rows(B+"operating_path.csv")
    targets = rows(Q+"final_candidate_complete_scenarios.csv")
    bearval = cont["valuation"]
    scenarios = ["Bear","Base","Bull"]
    legacy = {s:select(targets,scenario=s,policy=POLICY) for s in scenarios[1:]}
    def target(s,key):
        if s=="Bear":
            m={"price":"price","cagr_exact_dates":"cagr","entry_10_exact_dates":"price_for_10","entry_12_exact_dates":"price_for_12","entry_15_exact_dates":"price_for_15","entry_20_exact_dates":"price_for_20","enterprise_value":"enterprise_value","net_debt":"net_debt","equity_before_legacy_options":"equity_before_legacy_and_note_options","shares":"ordinary_shares","multiple":"multiple","fcf_idc_normalized_unlevered":"fcf_idc","economic_fcff":"economic_fcff"}
            return bearval[m[key]],B+"continuity_results.json","/valuation/"+m[key]
        key = "equity_after_nominal_before_legacy_and_note_options" if key == "equity_before_legacy_options" else key
        return legacy[s][key],Q+"final_candidate_complete_scenarios.csv",f"scenario={s};policy={POLICY};column={key}"
    # The reference and exact time interval are also tested against the published catalogue.
    reference=float(bear["metadata"]["reference_price"])
    years=(date.fromisoformat(watch["targetDate"])-date.fromisoformat(watch["referenceDate"])).days/365.25
    def tgt(n,c,col,s,key,scale=1,unit="USD/share",formula="Regenerated selected IDC price bridge"):
        v,p,sel=target(s,key)
        cell(n,c,col,float(v)*scale,p,sel,key,formula,unit)
    for k,s in enumerate(scenarios):
        t=float(target(s,"price")[0])
        for fld,actual,expected in [(s+"Target",watch[s.lower()+"Target"],t),(s+"Cagr",watch[s.lower()+"Cagr"],100*((t/reference)**(1/years)-1))]:
            if abs(actual-expected)>1e-8: raise AssertionError("Catalogue mismatch "+fld)
    if abs(watch["priceFor15"]-float(target("Base","entry_15_exact_dates")[0]))>1e-8 or watch["referencePrice"]!=reference:
        raise AssertionError("Catalogue P15/reference mismatch")
    for (n,c),s in zip(table(11,"| Escenario | Valor por acción en 2031 | Retorno anual desde 14,87 USD |"),scenarios):
        tgt(n,c,1,s,"price")
        tgt(n,c,2,s,"cagr_exact_dates",100,"percent","100*((price/reference)**(1/years)-1)")
    for n,c in table(16,"| Entrada compatible con el escenario central | P10 | P12 | P15 | P20 |"):
        for j,rate in enumerate((10,12,15,20),1):tgt(n,c,j,"Base",f"entry_{rate}_exact_dates",formula=f"price/(1+{rate}/100)**years")
    for n,c in table(405,"| Escenario | Precio 2031 USD | CAGR decimal | Entrada para 15% USD |"):
        s=c[0]
        tgt(n,c,1,s,"price")
        tgt(n,c,2,s,"cagr_exact_dates",1,"decimal","(price/reference)**(1/years)-1")
        tgt(n,c,3,s,"entry_15_exact_dates",formula="price/1.15**years")
    # Forecast inputs and calculated annual outputs.
    param_header="| Año | Crecimiento | Margen antes ajuste | CapEx/ventas | SBC/ventas | SBC cap./ventas |"
    op_header="| Año | Ventas | EBIT | Impuesto operativo | D&A | ΔWC |"
    fcf_header="| Año | CapEx total | Mantenimiento | SBC capitalizada | FCFF económico | IDC normalizado |"
    for s,starts in zip(scenarios,[(426,437,446),(459,470,479),(492,503,512)]):
        p=B+"continuity_inputs.json" if s=="Bear" else Q+"basis/model_inputs.json"
        cfg=bear["operating"] if s=="Bear" else model["scenarios"][s]
        pointer="/operating" if s=="Bear" else "/scenarios/"+s
        keys=["growth","ebit_margin_before_incremental_adjustment_cost" if s=="Bear" else "ebit_margin","cash_capex_pct","sbc_pct","capitalized_sbc_pct"]
        for n,c in table(starts[0],param_header):
            yr=int(c[0]);i=yr-2027
            for col,key in enumerate(keys,1):
                cell(n,c,col,cfg[key][i],p,f"{pointer}/{key}/{i}",key,"Frozen scenario assumption, economic rationale in report and INPUT_EVIDENCE.md","decimal","analyst_assumption")
        op_path=B+"operating_path.csv" if s=="Bear" else Q+"annual_operating_capital_bridge.csv"
        rs=ops_bear if s=="Bear" else ops_legacy
        for start,head,keys,formulas in [
            (starts[1],op_header,["revenue","ebit","operating_tax","da","delta_wc"],["prior revenue*(1+growth)","revenue*EBIT margin-incremental adjustment if Bear","max(EBIT,0)*tax rate","revenue*PPE DA ratio+acquired amortization","(revenue-prior revenue)*incremental WC ratio"]),
            (starts[2],fcf_header,["cash_capex","maintenance_capex","sbc_capitalized","economic_fcff","maintenance_fcff"],["revenue*CapEx ratio","min(total CapEx,revenue*maintenance ratio)","revenue*capitalized SBC ratio","EBIT-tax+DA-total CapEx-WC-capitalized SBC","economic FCFF+growth CapEx"])]:
            for n,c in table(start,head):
                cond={"year":c[0]} if s=="Bear" else {"year":c[0],"scenario":s,"policy":POLICY}
                fields(n,c,select(rs,**cond),op_path,cond,keys,formulas)
    # Monthly and annual financing roll-forwards, selected net-stock-settlement policy.
    months_b=rows(B+"monthly_capital_ledger.csv")
    months_l=rows(Q+"monthly_capital_ledger.csv")
    annual_b=rows(B+"annual_capital_bridge.csv")
    aheader="| Año | Caja final | Deuda final | Acciones finales | Caja obligaciones | Remuneración caja |"
    for s,start in zip(scenarios,(550,574,598)):
        for n,c in table(start,aheader):
            y=c[0]
            if s=="Bear":
                row=select(annual_b,year=y)
                vals=[row[k] for k in ("closing_cash","closing_debt","closing_shares","obligation_cash","compensation_cash")]
                path=B+"annual_capital_bridge.csv"
                keys=["closing_cash","closing_debt","closing_shares","obligation_cash","compensation_cash"]
            else:
                mm=[x for x in months_l if x["scenario"]==s and x["policy"]==POLICY and x["year"]==y]
                assert len(mm)==(3 if y=="2026" else 12)
                row=mm[-1];path=Q+"monthly_capital_ledger.csv"
                vals=[row["closing_cash"],float(row["closing_new_debt"])+float(row["closing_old_debt"]),row["closing_shares"],sum(float(x["obligation_cash"]) for x in mm),sum(float(x["compensation_cash"]) for x in mm)]
                keys=["closing_cash","closing_new_debt+closing_old_debt","closing_shares","sum(obligation_cash)","sum(compensation_cash)"]
            for j,(value,key,formula) in enumerate(zip(vals,keys,("last month cash","last month total debt","last month common shares","sum dated monthly obligations","sum monthly cash compensation")),1):
                cell(n,c,j,value,path,{"year":y,"scenario":s,"policy":POLICY},key,formula,"million shares" if j==3 else "USD millions")
    for n,c in table(560,"| Año | Equity bruto | Comisión equity | Acciones rescate | Acciones vendedores | Acciones empleados |"):
        fields(n,c,select(annual_b,year=c[0]),B+"annual_capital_bridge.csv",{"year":c[0]},["rescue_gross","rescue_fees","rescue_shares","euc_shares","compensation_shares"],["sum monthly gross placements","sum monthly placement fees","sum gross placement/placement price","sum seller shares issued","sum monthly equity-settled compensation/issue price"],["USD millions","USD millions","million shares","million shares","million shares"])
    for s,start in [("Base",584),("Bull",608)]:
        for n,c in table(start,"| Año | Deuda nueva bruta | Comisiones | Deuda nueva amortizada | Principal antiguo pagado | Acciones empleados |"):
            mm=[x for x in months_l if x["scenario"]==s and x["policy"]==POLICY and x["year"]==c[0]]
            for j,key in enumerate(("new_financing","financing_fees","new_debt_repaid","principal_repaid","compensation_shares"),1):
                cell(n,c,j,sum(float(x[key]) for x in mm),Q+"monthly_capital_ledger.csv",{"scenario":s,"policy":POLICY,"year":c[0]},key,"sum monthly "+key,"million shares" if j==5 else "USD millions")
    for start in (877,904,931):
        for n,c in table(start,"| Mes | Caja cierre | Deuda cierre | Acciones cierre | Equity bruto | Caja obligaciones |"):
            row=select(months_b,date=c[0])
            fields(n,c,row,B+"monthly_capital_ledger.csv",{"date":c[0]},["closing_cash","closing_debt","closing_shares","rescue_gross","obligation_cash"],["monthly cash rollforward","monthly debt rollforward","monthly share rollforward","gross conditional equity funding","cash paid for scheduled liabilities"],["USD millions","USD millions","million shares","USD millions","USD millions"])
            cell(n,c,0,row["date"],B+"monthly_capital_ledger.csv",{"date":c[0]},"date","month-end calendar","date","structural_metadata")
    # Historical numerators and denominators, not an inference from positive years alone.
    for n,c in table(631,"| Año | EBIT | Impuesto normalizado | Mantenimiento | ΔWC | SBC capitalizada |"):
        y=c[0];hist=history["years"][y];nr=select(normalized,year=y)
        cell(n,c,1,hist["ebit"],Q+"basis/history_inputs.json",{"year":y},"ebit","GAAP operating income; source_income_cash_flow in input","USD millions","reported_fact")
        fields(n,c,nr,Q+"normalized_historical_denominators.csv",{"year":y},["tax_operating","maintenance","delta_wc","capitalized_sbc"],["max(EBIT,0)*25%","min(cash capex,maintenance literal)","change in mapped working capital","capitalized SBC from source or undisclosed"],offset=2)
    for n,c in table(640,"| Año | D&A | FCF normalizado | EV histórico | EV/FCF | Criterio |"):
        y=c[0];hist=history["years"][y];nr=select(normalized,year=y)
        cell(n,c,1,hist["da_total"],Q+"basis/history_inputs.json",{"year":y},"da_total","reported depreciation and amortization","USD millions","reported_fact")
        fields(n,c,nr,Q+"normalized_historical_denominators.csv",{"year":y},["fcf_normalized_unlevered","ev","multiple"],["EBIT-normalized tax+DA-maintenance-WC-capitalized SBC","dated market cap+financial debt-cash/AFS","EV/positive normalized FCF"],["USD millions","USD millions","times"],style="mixed",offset=2)
    # End-of-horizon bridge and hurdle rates.
    for n,c in table(673,"| Escenario | EV | Deuda neta | Equity antes opciones y convertible | Acciones ordinarias | Precio |"):
        s=c[0]
        for j,(key,unit,formula) in enumerate(zip(["enterprise_value","net_debt","equity_before_legacy_options","shares","price"],["USD millions","USD millions","USD millions","million shares","USD/share"],["normalized FCF*multiple","debt-excess cash","EV-net debt","closing common shares from capital ledger","solve option and convertible intrinsic claims once"]),1):
            tgt(n,c,j,s,key,unit=unit,formula=formula)
    for n,c in table(684,"| Escenario | P10 | P12 | P15 | P20 |"):
        for j,rate in enumerate((10,12,15,20),1):tgt(n,c,j,c[0],f"entry_{rate}_exact_dates",formula=f"price/(1+{rate}/100)**years")
    # Bear DCF and funding sensitivities with explicit case selection.
    for n,c in table(702,"| Año | Ventas | NOPAT | Amortización adquirida | CapEx | FCFF |"):
        fields(n,c,select(rows(B+"dcf_explicit_central.csv"),year=c[0]),B+"dcf_explicit_central.csv",{"year":c[0]},["revenue","nopat","acquired_amortization","cash_capex","fcff"],["prior revenue*(1+g)","EBIT-max(EBIT,0)*tax","min(20,remaining amortization)","revenue*terminal CapEx ratio","NOPAT+DA-CapEx-SBC capitalized-WC"])
    controls=rows(B+"dcf_controls.csv")
    for n,c in table(712,"| WACC | g | PV explícito | PV perpetuidad | EV | Precio |"):
        w,g=parse(c[0])[0],parse(c[1])[0]
        rr=[r for r in controls if float(r["wacc"])==w and float(r["growth"])==g]
        if len(rr)!=1: raise ValueError("DCF grid key")
        fields(n,c,rr[0],B+"dcf_controls.csv",{"wacc":w,"growth":g},["explicit_fcff_pv","terminal_pv","enterprise_value","price"],["discount explicit annual FCFF to 2031","discount perpetuity FCFF/(WACC-g) to 2031","PV explicit+PV terminal","solve equity claims"],["USD millions","USD millions","USD millions","USD/share"],offset=2)
    dcfs=rows(Q+"qa10_independent_dcf_controls.csv")
    for n,c in table(756,"| Escenario | PV transición | PV perpetuidad | EV2031 | Deuda neta | Precio2031 |"):
        cond={"scenario":c[0],"policy":POLICY,"group":"central"}
        fields(n,c,select(dcfs,**cond),Q+"qa10_independent_dcf_controls.csv",cond,["pv_fade_2032_2036_at_2031","pv_terminal_at_2031","enterprise_value_2031","net_debt_2031","price_2031"],["PV 2032-2036 cash flows","PV terminal perpetuity","PV transition+PV terminal","closing net debt","solve equity claims"],["USD millions"]*4+["USD/share"])
    for start in (781,808):
        for n,c in table(start,"| Caso | Estado | Precio2031 | Equity bruto | Acciones rescate | Fallo |"):
            r=select(rows(B+"sensitivity_results.csv"),label=c[0])
            sel={"label":c[0]}
            for j,key,formula,unit in [(1,"status","model continuation condition","status"),(2,"price","conditional valuation, never zero by default","USD/share"),(3,"external_equity_gross","sum gross placements","USD millions"),(4,"rescue_shares","sum financing shares","million shares"),(5,"fail_date","first unfunded modeled event date","date")]:
                cell(n,c,j,r[key],B+"sensitivity_results.csv",sel,key,formula,unit)
    # Management facts rechecked against dated SEC statements and issuer guidance.
    mg=json.loads((PACKAGE/"management_source_inputs.json").read_text())
    mp="management_source_inputs.json"
    def prose(n,raw,value,path,sel,key,formula,unit,kind="calculated",style="es"):
        # Exact literal must occur once, or caller must disambiguate its cell.
        if lines[n-1].count(raw)!=1:
            raise ValueError(f"Ambiguous or missing prose literal at {n}: {raw}")
        check(n,-1,raw,value,path,sel,key,formula,unit,kind,style)
    for n,r in zip(range(213,218),mg["guidance"]):
        c=[x.strip() for x in lines[n-1].strip("|").split("|")]
        lowhigh,dt=c[1].split("; ")
        lo,hi=lowhigh.split(" a ")
        mid=(r["low"]+r["high"])/2
        for raw,key in [(lo,"low"),(hi,"high")]:
            check(n,1,raw,r[key],mp,{"year":r["year"],"source_ref":r["guide_ref"]},key,"published guidance bound","USD millions","management_guidance_point")
        d=date.fromisoformat(r["date"])
        assert dt==f"{d.day}/{d.month}/{d.year}"
        cell(n,c,0,r["year"],mp,{"year":r["year"]},"year","fiscal period","year","structural_metadata")
        cell(n,c,2,mid,mp,{"year":r["year"]},"midpoint","(low+high)/2")
        cell(n,c,3,r["actual"],mp,{"year":r["year"],"source_ref":r["actual_ref"]},"actual","reported adjusted EBITDA reconciliation","USD millions","reported_fact")
        cell(n,c,4,r["actual"]-mid,mp,{"year":r["year"]},"beat","reported adjusted EBITDA - guidance midpoint")
    m=mg["compensation"]
    for raw,key in [("494.792","salary"),("10.635.352","stock"),("11.000.000","options"),("585.763","incentive"),("243.000","other"),("22.958.907","total")]:
        # Some compensation inputs appear again in the explicit formula; validate both occurrences via this source row.
        assert raw in lines[226]
        check(227,1,raw,m[key],mp,{"block":"compensation","source_ref":"H01"},key,"proxy summary compensation table","USD","reported_fact")
    comp_total=sum(m[k] for k in ("salary","stock","options","incentive","other"))
    assert comp_total==m["total"]
    prose(227,"94,2351%",100*(m["stock"]+m["options"])/comp_total,mp,"/compensation","equity_award_fraction","100*(stock+options)/total","percent")
    prose(226,"93,724%",m["bonus_weight_revenue"]*m["bonus_achievement_revenue_pct"]+m["bonus_weight_ebitda"]*m["bonus_achievement_ebitda_pct"],mp,"/compensation","bonus_score","weighted achievement","percent")
    q3=mg["q3"]
    prose(229,"48,6492%",100*(q3["revenue_2026"]/q3["revenue_2025"]-1),mp,"/q3","revenue_yoy","100*(revenue_2026/revenue_2025-1)","percent")
    for raw,yr in [("57,1894%",2026),("73,8023%",2025)]:
        rev=q3[f"revenue_{yr}"];cost=q3[f"cost_revenue_{yr}"]
        prose(230,raw,100*(rev-cost)/rev,mp,"/q3",f"gross_margin_{yr}","100*(revenue-cost)/revenue","percent")
    prose(231,"6,37099%",100*q3["sbc_9m_2026"]/q3["revenue_9m_2026"],mp,"/q3","sbc_ratio","100*SBC/revenue","percent")
    o=mg["ownership"]
    owned=o["direct_a"]+o["trust_a"]+o["trust_v"]; issued=o["issued_a"]+o["issued_v"]
    prose(233,"7,749208943%",100*owned/issued,mp,"/ownership","economic_fraction","100*existing A and V / issued A and V","percent")
    u=mg["huberman"];cash=u["director_cash"]+u["advisory"]+u["advertising"]
    check(228,1,"8,55",cash,mp,"/huberman","annual_cash","director+advisory+advertising","USD millions")
    check(228,1,"9,55",cash+u["optional_videos"],mp,"/huberman","annual_optional_cash","annual_cash+optional_videos","USD millions")
    gi,gr=mg["guidance_2026"]["initial"],mg["guidance_2026"]["revised"]
    for field,raw in [("revenue","+12,142857%"),("ebitda","−20,888889%")]:
        v=(gr[field+"_low"]+gr[field+"_high"])/(gi[field+"_low"]+gi[field+"_high"])-1
        prose(237,raw,100*v,mp,"/guidance_2026",field+"_revision","100*(new midpoint / initial midpoint -1)","percent")
    # Market-size reconstruction with explicit output keys, no equal-value search.
    tw=load("tweet_calculations.json")["outputs"]
    for n,path in [(100,("apple_usd_bn","iPhone")),(101,("netflix_usd_bn",)),(102,("adjusted","tirzepatide")),(103,("adjusted","semaglutide")),(104,("reported","semaglutide")),(105,("adjusted","aggregate"))]:
        v=tw
        for k in path:v=v[k]
        c=[x.strip() for x in lines[n-1].strip("|").split("|")]
        cell(n,c,1,v,"tweet_calculations.json","/outputs/"+"/".join(path),path[-1],"issuer facts and specified Q4=Q3 extrapolation; see tweet_calculations.py","USD billions","management_guidance_point" if n==101 else "calculated")
    prose(107,"1,9647",tw["adjusted"]["ratio_to_netflix"],"tweet_calculations.json","/outputs/adjusted","ratio_to_netflix","aggregate adjusted / Netflix guidance","times")
    prose(109,"103,2515",tw["reported"]["aggregate"],"tweet_calculations.json","/outputs/reported","aggregate","sum included molecules after FX conversion","USD billions")
    # Distinguish the pre-claim equity bridge from equity after the convertible.
    for raw,key in [("12.948,525051","equity_after_nominal_before_legacy_and_note_options"),("230,314581","terminal_convertible_intrinsic_net_claim"),("12.718,210470","equity_before_legacy_options"),("39,28064865","legacy_option_exercise_proceeds"),("7,726715","vested_legacy_itm_option_shares")]:
        prose(678,raw,legacy["Bull"][key],Q+"final_candidate_complete_scenarios.csv",{"scenario":"Bull","policy":POLICY},key,"conditional convertible and vested options bridge","million shares" if "shares" in key else "USD millions")
    # EBIT quarterly bridge, source records retained in the figure inputs.
    fq=json.loads((PACKAGE/"figure_source_inputs.json").read_text())["quarterly"]
    p25=select(fq,period="2025Q3");p26=select(fq,period="2026Q3")
    for n,key,sign in [(143,"ebit_musd",0),(144,"gross_profit_musd",1),(145,"marketing_musd",-1),(146,"operations_support_musd",-1),(147,"technology_development_musd",-1),(148,"general_admin_musd",-1),(149,"ebit_musd",2)]:
        v=p25[key] if sign==0 else p26[key] if sign==2 else sign*(p26[key]-p25[key])
        c=[x.strip() for x in lines[n-1].strip("|").split("|")]
        cell(n,c,1,v,"figure_source_inputs.json",{"periods":["2025Q3","2026Q3"]},key,"reported EBIT" if sign in (0,2) else "signed Q3 year-on-year change","USD millions","reported_fact" if sign in (0,2) else "calculated")
    # Explicit checks of the summary and independent DCF transition tables.
    def row_cells(n):
        return [x.strip() for x in lines[n-1].strip("|").split("|")]
    bridge=rows(Q+"candidate_multiple_selection_bridge.csv")
    for s,start in zip(scenarios,(654,655,656)):
        c=row_cells(start)
        if s=="Bear":
            vals=[bearval[k] for k in ("anchor","maturity_factor","cash_realization","multiple","multiple")]
            path=B+"continuity_results.json";sel="/valuation"
            keys=["anchor","maturity_factor","cash_realization","multiple","multiple"]
        else:
            r=select(bridge,scenario=s,policy=POLICY)
            keys=["anchor_normalized","maturity_persistence_factor","cash_realization_ratio","initial_multiple_before_no_premium_rule","final_multiple"]
            vals=[r[k] for k in keys];path=Q+"candidate_multiple_selection_bridge.csv";sel={"scenario":s,"policy":POLICY}
        for j,(k,v) in enumerate(zip(keys,vals),1):
            cell(start,c,j,v,path,sel,k,["historical normalized anchor","analyst maturity factor","economic FCFF / maintenance FCFF","anchor*maturity*cash realization","selected multiple after premium cap"][j-1],"times" if j in (1,4,5) else "decimal","analyst_assumption" if j==2 else "calculated")
    base_bridge=select(bridge,scenario="Base",policy=POLICY)
    for n,key,formula in [(358,"anchor_normalized","normalized historic mean"),(359,"delta_maturity_and_post_2031_duration","anchor*(factor-1)"),(360,"delta_future_growth_reinvestment","anchor*factor*(realization_ratio-1)"),(361,"final_multiple","anchor*factor*realization_ratio")]:
        cell(n,row_cells(n),1,base_bridge[key],Q+"candidate_multiple_selection_bridge.csv",{"scenario":"Base","policy":POLICY},key,formula,"times")
    for j,s in enumerate(scenarios,1):
        if s=="Bear":
            op=select(ops_bear,year=2031); path=B+"operating_path.csv"; sel={"year":2031}; cfg=bear["operating"]
        else:
            sel={"year":2031,"scenario":s,"policy":POLICY};op=select(ops_legacy,**sel);path=Q+"annual_operating_capital_bridge.csv";cfg=model["scenarios"][s]
        for n,key,scale,unit,formula in [(275,"revenue",1,"USD millions","final operating revenue"),(279,"ebit_margin",100,"percent","final EBIT / revenue"),(280,"cash_capex",1,"USD millions","revenue*capex ratio"),(281,"maintenance_fcff",1,"USD millions","normalized maintenance FCFF"),(282,"economic_fcff",1,"USD millions","economic FCFF after all capex")]:
            cell(n,row_cells(n),j,float(op[key])*scale,path,sel,key,formula,unit)
        # 2026 base revenue is a selected guidance point; use the actual operating
        # model input key for annualized growth rather than price horizon.
        base_key=next((k for k in ("revenue_2026","revenue_2026_musd","fy2026_revenue") if k in cfg),None)
        if base_key:
            cell(276,row_cells(276),j,100*((float(op["revenue"])/float(cfg[base_key]))**.2-1),path,sel,"revenue_cagr","100*((revenue_2031/revenue_2026)**(1/5)-1)","percent")
        cell(277,row_cells(277),j,100*cfg["growth"][-1],B+"continuity_inputs.json" if s=="Bear" else Q+"basis/model_inputs.json",{"scenario":s},"growth[-1]","terminal growth assumption","percent","analyst_assumption")
        tgt(284,row_cells(284),j,s,"shares",unit="million shares",formula="closing common shares from capital ledger")
    base_op=select(ops_legacy,year=2031,scenario="Base",policy=POLICY)
    for n,v,key,formula in [(331,float(base_op["ebit"]),"ebit","revenue*margin"),(332,-float(base_op["operating_tax"]),"operating_tax","-max(EBIT,0)*tax"),(333,sum(float(base_op[k])*sgn for k,sgn in [("da",1),("maintenance_capex",-1),("delta_wc",-1),("sbc_capitalized",-1)]),"net_normalization","DA-maintenance-WC-capitalized SBC"),(334,float(base_op["maintenance_fcff"]),"maintenance_fcff","EBIT-tax+net normalization"),(335,-(float(base_op["cash_capex"])-float(base_op["maintenance_capex"])),"growth_capex","-(total capex-maintenance capex)"),(336,float(base_op["economic_fcff"]),"economic_fcff","maintenance FCFF-growth capex")]:
        cell(n,row_cells(n),1,v,Q+"annual_operating_capital_bridge.csv",{"scenario":"Base","policy":POLICY,"year":2031},key,formula)
    tgt(337,row_cells(337),1,"Base","enterprise_value",unit="USD millions",formula="maintenance FCFF*multiple")
    tgt(338,row_cells(338),1,"Base","net_debt",-1,"USD millions","-net debt")
    tgt(339,row_cells(339),1,"Base","price")
    # DCF transition in annual rows: use the frozen independently derived control
    # already reconciled to regenerated reverse_results.json by reproduce_all.py.
    control=load(Q+"basis/independent_dcf_control.json")["central"]
    for s,start in [("Base",737),("Bull",748)]:
        r=select(control,scenario=s,policy=POLICY);rev=r["revenue_2031"]
        for n in range(start,start+5):
            c=row_cells(n);yr=int(c[0]);f=(yr-2031)/5
            g=r["growth_2031"]+(r["steady_growth"]-r["growth_2031"])*f
            rr=r["reinvestratio_2031"]+(r["reinvestratio_2036"]-r["reinvestratio_2031"])*f
            rev*=1+g;nopat=rev*r["ebit_margin_2031"]*.75;reinvest=nopat*rr
            for j,(key,value,formula) in enumerate(zip(["growth","revenue","nopat","reinvestment","fcff"],[g,rev,nopat,reinvest,nopat-reinvest],["linear growth fade","prior revenue*(1+growth)","revenue*EBIT margin*(1-tax)","NOPAT*linear reinvestment ratio fade","NOPAT-reinvestment"]),1):
                cell(n,c,j,value,Q+"basis/independent_dcf_control.json",{"scenario":s,"policy":POLICY,"year":yr},key,formula,"decimal" if j==1 else "USD millions")
    stresses=load(Q+"bear_unfunded_residual.json")
    for n in range(770,774):
        c=row_cells(n)
        st=next(x for x in stresses if x["policy"]==c[0] and float(x["liquidity_floor"])==float(c[1]))
        for j,key,value in [(1,"liquidity_floor",st["liquidity_floor"]),(2,"failure.date",st["failure"]["date"]),(3,"recoverable_assets",st["recoverable_assets"]),(4,"senior_and_nondebt_claims_proxy",st["senior_and_nondebt_claims_proxy"]),(5,"common_equity_residual",st["common_equity_residual"])]:
            cell(n,c,j,value,Q+"bear_unfunded_residual.json",{"policy":c[0],"floor":c[1]},key,"conditional unfunded restructuring model","date" if j==2 else "USD millions","structural_metadata" if j==2 else "analyst_assumption" if j==1 else "calculated")
    from audit_management_detail import check_detail
    check_detail(PACKAGE,actual_lines,appendix_start,appendix_end,check)
    # Figures: parse exact embedded SVG paths. Tick calibration comes from the actual
    # axis tick marks and labels, not guessed pixel sizes or labels alone.
    data=json.loads((PACKAGE/"figure_source_inputs.json").read_text())
    fig_source=(ROOT/"src/thesis-historical-figures.mjs").read_text()
    m=re.search(r"const HIMS_ORIGINAL_SVG = \{(.*?)\n\};",fig_source,re.S)
    svgs=json.loads("{"+m.group(1).strip().rstrip(",")+"}")
    ns="{http://www.w3.org/2000/svg}"
    def svg(id):return ET.fromstring(svgs[id],parser=ET.XMLParser(target=ET.TreeBuilder(insert_comments=True)))
    def group(tree,fig,name):return next(e for e in tree.iter(ns+"g") if e.get("id")==f"hims_qa10_{fig}_{name}")
    def pts(tree,fig,name):
        node=group(tree,fig,name)
        path=next(e for e in node if e.tag==ns+"path")
        return [(float(x),float(y)) for x,y in re.findall(r"[ML]\s+(-?\d+(?:\.\d+)?)\s+(-?\d+(?:\.\d+)?)",path.get("d"))]
    def labels(tree):
        return [e.text.strip() for e in tree.iter() if e.tag is ET.Comment and e.text]
    def ticks(tree,fig,axis):
        out=[]
        for e in tree.iter(ns+"g"):
            if not re.fullmatch(f"hims_qa10_{fig}_{axis}tick_"+r"\d+",e.get("id","")):continue
            comments=labels(e)
            if not comments:continue
            tick_label=comments[0].replace("−","-").replace("%","")
            marks=[u for u in e.iter(ns+"use") if axis in u.attrib]
            if not marks:continue
            out.append((tick_label,float(marks[0].get(axis))))
        return out
    def calibration(ts):
        a,b=[(float(v),p) for v,p in ts[:2]]
        scale=(b[1]-a[1])/(b[0]-a[0]);origin=a[1]-a[0]*scale
        for v,p in ts:
            if abs(origin+float(v)*scale-p)>0.0001:raise AssertionError("SVG axis tick calibration")
        return origin,scale
    def chart_check(fig,field,value,coordinate,predicted,source,formula):
        ok=abs(coordinate-predicted)<=0.001
        row=dict(figure=fig,field=field,exact=value,rendered_coordinate=coordinate,expected_coordinate=predicted,source=source,formula=formula,status="reconciled" if ok else "mismatch")
        charts.append(row)
        if not ok:mismatches.append(row)
    tree=svg("1");orig,scale=calibration(ticks(tree,"1","y"))
    xt=ticks(tree,"1","x")
    q=data["quarterly"]
    assert [l.replace(" T","Q").replace(" ","") for l,x in xt]==[r["period"] for r in q]
    for series,path,fun in [
        ("gross margin","line2d_22",lambda x:x["gross_profit_musd"]/x["revenue_musd"]*100),
        ("gross less marketing and operations","line2d_23",lambda x:(x["gross_profit_musd"]-x["marketing_musd"]-x["operations_support_musd"])/x["revenue_musd"]*100),
        ("EBIT margin","line2d_24",lambda x:x["ebit_musd"]/x["revenue_musd"]*100)]:
        point=pts(tree,"1",path)
        assert len(point)==len(q)==11
        for j,r in enumerate(q):
            v=fun(r)
            chart_check(1,series+" "+r["period"],v,point[j][1],orig+scale*v,"figure_source_inputs.json:"+r["period"],series+"/revenue, percent")
            chart_check(1,series+" "+r["period"]+" x",j,point[j][0],xt[j][1],"figure_source_inputs.json:"+r["period"],"quarter axis")
    tree=svg("2");orig,scale=calibration(ticks(tree,"2","y"))
    q3=q[-1];base=data["base_2031_cost_percent"]
    start=q3["ebit_musd"]/q3["revenue_musd"]*100
    step=[base["gross_profit"]-q3["gross_profit_musd"]/q3["revenue_musd"]*100]+[q3[k+"_musd"]/q3["revenue_musd"]*100-base[k] for k in ("marketing","operations_support","technology_development","general_admin")]
    end=100*model["scenarios"]["Base"]["ebit_margin"][-1]
    assert abs(start+sum(step)-end)<1e-9
    level=0
    for j,(a,b) in enumerate([(0,start)]+[(start+sum(step[:i]),start+sum(step[:i+1])) for i in range(5)]+[(0,end)],3):
        v=pts(tree,"2","patch_"+str(j));chart_check(2,"patch "+str(j)+" start",a,v[0][1],orig+scale*a,"figure_source_inputs.json:Q3 2026 and Base 2031","waterfall cumulative pp")
        chart_check(2,"patch "+str(j)+" end",b,v[2][1],orig+scale*b,"figure_source_inputs.json:Q3 2026 and Base 2031","waterfall cumulative pp")
    labels2=labels(tree)
    for val in step:
        assert f"+{val:.2f} pp" in labels2
    assert "-7.43%" in labels2 and "8,00%" in labels2
    assert "61,7%" in " ".join(labels2) and round(100*step[-1]/(end-start),1)==61.7
    tree=svg("3");orig,scale=calibration(ticks(tree,"3","x"))
    sens=rows(Q+"qa10_candidate_maturity_factor_sensitivity.csv")
    values=[float(select(sens,scenario="Base",policy=POLICY,maturity_factor=f)["price"]) for f in (0.35,0.5,0.65)]
    values.append(float(select(dcfs,scenario="Base",policy=POLICY,group="central")["price_2031"]))
    for j,v in enumerate(values,3):
        p=pts(tree,"3","patch_"+str(j));chart_check(3,"bar "+str(j),v,p[1][0],orig+scale*v,"qa10 candidate maturity sensitivity and central DCF","width based on USD/share")
        assert f"{v:.2f}".replace(".",",") in labels(tree)
    # All supplemental dynamically rendered charts are computed from these catalogue inputs.
    # No Sankey is currently populated for HIMS; absence is declared rather than invented.
    sankey=next(x for x in json.loads((ROOT/"data/financial-sankeys.json").read_text())["companies"] if x["ticker"]=="HIMS")
    result={"schema":"hims_qa12_partial_numeric_reconciliation_v1","status":"PARTIAL_AUTHOR_CHECK_NOT_GATE_APPROVAL",
            "source_sha256":hashlib.sha256(report["source_text"].encode()).hexdigest(),"checked_table_cells":len(records),"matched_table_cells":sum(x["status"]=="reconciled_to_model" for x in records),"chart_geometry_checks":len(charts),"chart_geometry_passed":sum(x["status"]=="reconciled" for x in charts),"catalogue_targets_and_cagrs_reconciled":True,"hims_sankey_status":sankey["status"],"dynamic_charts_scope":"Input catalogue checked; final HTML and PDF rendering still require independent review.","records":records,"figure_checks":charts,"mismatches":mismatches,
            "remaining":"Other numeric occurrences and primary source verification, complete semantic registry and coverage, independent G01–G05, final visual and production release. No gate approval is claimed."}
    output=Path(output);output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps({k:v for k,v in result.items() if k not in ("records","figure_checks","mismatches")},ensure_ascii=False,indent=2))
    if mismatches:
        print(json.dumps(mismatches[:25],ensure_ascii=False,indent=2))
        raise AssertionError(f"{len(mismatches)} table/chart mismatches")
