"""Explicit field-level checks of the expanded HIMS management analysis.
Primary inputs are transcribed from the cited proxy and 10-Q. Author review,
not independent ratification; no inference of individual wrongdoing.
"""
import json
import math
from pathlib import Path

def check_detail(package, lines, start, end, check):
    path="management_detail_inputs.json"
    d=json.loads((Path(package)/path).read_text())
    issued=d["issued"]["class_a"]+d["issued"]["class_v"]
    def line_of(prefix):
        matches=[i+1 for i in range(start,end) if lines[i].startswith(prefix)]
        if len(matches)!=1: raise ValueError(f"Missing/ambiguous management detail anchor: {prefix}")
        return matches[0]
    def cells(n):
        return [s.strip() for s in lines[n-1].strip("|").split("|")]
    def vcheck(n,col,raw,value,selector,field,formula,unit,kind="calculated"):
        check(-n,col,raw,value,path,selector,field,formula,unit,kind)
    for r in d["executives"]:
        n=line_of("| "+r["id"]+" (")
        c=cells(n)
        assert len(c)==7
        sel={"executive":r["id"],"source_refs":["MGT-PAY","MGT-OWN"]}
        existing=sum(r["existing"]);rights=r["rsu"]+r["acquirable_options"]
        assert existing+rights==r["beneficial"]
        if r["total"] is not None:
            assert sum(r[k] for k in ("salary","bonus","stock","options","incentive","other"))==r["total"]
        for col,val,key,formula,unit,kind in [
            (1,r["salary"],"salary","proxy Summary Compensation Table","USD","reported_fact"),
            (2,None if r["total"] is None else r["stock"]+r["options"],"stock_plus_options","grant-date stock award+option award fair values","USD","calculated"),
            (3,r["total"],"total","proxy Summary Compensation Table","USD","reported_fact"),
            (4,existing,"existing","sum identified issued A/V holdings in footnote","shares","calculated"),
            (5,rights,"rights","RSU+options exercisable or vestable in the disclosed window","shares","calculated"),
            (6,100*existing/issued,"economic_fraction","100*issued holdings/(issued class A+V)","percent","calculated")]:
            vcheck(n,col,c[col],val,sel,key,formula,unit,kind)
    for r in d["former_neos"]:
        assert sum(r[k] for k in ("salary","bonus","stock","options","incentive","other"))==r["total"]
    n=line_of("El caso del CTO requiere especial atención:")
    cto=next(r for r in d["executives"] if r["id"]=="Elshenawy")
    ceo=next(r for r in d["executives"] if r["id"]=="Dudum")
    for literal,value,key,formula,unit,kind in [
        ("60,870",cto["total"]/1e6,"cto_total","reported total/1e6","USD millions","calculated"),
        ("22,959",ceo["total"]/1e6,"ceo_total","reported total/1e6","USD millions","calculated"),
        ("2,65",cto["total"]/ceo["total"],"relative_pay","CTO total / CEO total","times","calculated"),
        ("3",cto["bonus"]/1e6,"cto_signon","sign-on cash bonus/1e6","USD millions","calculated"),
        ("1.036.339",cto["rsu_grant"],"rsu_grant","proxy FY2025 hiring grant","shares","reported_fact"),
        ("25%",d["cto_vesting"]["first_vest_pct"],"first_vest_pct","proxy grant vesting terms","percent","reported_fact")]:
        # Distinguish the sign-on 3 by its exact adjacent wording, not substring matching.
        anchor="incorporación de 3 MUSD" if key=="cto_signon" else literal
        assert anchor in lines[n-1], (n,anchor)
        vcheck(n,-1,literal,value,{"source_ref":"MGT-PAY","anchor":anchor},key,formula,unit,kind)
    for r in d["cash_periods"]:
        n=line_of("| "+r["period"]+" |")
        c=cells(n)
        capex=r["capex_assets"]+r["capex_software"]
        shares=(r["basic_a"]+r["basic_v"])/1e6
        assert math.isclose(r["cfo"]-capex,r["reported_fcf"],rel_tol=0,abs_tol=1e-8)
        sel={"period":r["period"],"source_ref":"MGT-CASH"}
        for col,val,key,formula,unit,kind in [
            (1,r["cfo"],"cfo","issuer cash flow statement","USD millions","reported_fact"),
            (2,capex,"capex","cash purchases of assets + capitalized software","USD millions","calculated"),
            (3,r["reported_fcf"],"reported_fcf","CFO - total cash CapEx; reported FCF","USD millions","calculated"),
            (4,r["sbc_expense"],"sbc_expense","reported expensed share-based compensation","USD millions","reported_fact"),
            (5,shares,"weighted_average_a_v","(basic A+basic V weighted-average shares)/1e6","million shares","calculated"),
            (6,r["reported_fcf"]/shares,"fcf_per_share","reported FCF / basic weighted average shares","USD/share","calculated"),
            (7,(r["reported_fcf"]-r["sbc_expense"])/shares,"economic_sbc_diagnostic","(reported FCF-expensed SBC)/basic weighted average shares","USD/share","calculated")]:
            vcheck(n,col,c[col],val,sel,key,formula,unit,kind)
    e=d["euc"];n=line_of("La contraprestación contable inicial de Eucalyptus")
    assert math.isclose(e["upfront_cash"]+e["deferred"]+e["contingent_fair_value"],e["accounting_price"],rel_tol=0,abs_tol=1e-8)
    for raw,key,formula in [
        ("225,0","upfront_cash","cash at closing"),
        ("683,9","deferred","deferred acquisition consideration"),
        ("59,6","contingent_fair_value","acquisition-date fair value of contingent consideration"),
        ("968,5","accounting_price","upfront+deferred+contingent fair value"),
        ("96,6","contingent_ceiling","maximum nominal contingent payment"),
        ("130,3","deferred_paid","cash deferred payments already made"),
        ("19,9%","settlement_share_cap_pct","contractual issuance limit; no guaranteed remaining capacity")]:
        assert lines[n-1].count(raw)==1
        vcheck(n,-1,raw,e[key],{"source_ref":"MGT-EUC"},key,formula,"percent" if key.endswith("pct") else "USD millions","calculated" if key=="accounting_price" else "reported_fact")
