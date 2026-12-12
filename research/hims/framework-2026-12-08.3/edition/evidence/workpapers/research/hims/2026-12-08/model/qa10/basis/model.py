"""HIMS: conditional cash/capital scenarios. Standard library only, no network.

Run python model.py. All monetary values USD millions; shares millions.
Outputs are research sensitivities, never an approved price target.
"""
from __future__ import annotations

import calendar
import copy
import csv
import json
import math
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
INPUTS = json.loads((ROOT / 'model_inputs.json').read_text())


def option_adjusted_price(equity, shares, options):
    """Three weighted-strike buckets, intrinsic-only legacy-claim sensitivity.

    Exercise proceeds enter once. Timing/expiry and strike heterogeneity are
    unresolved, so this is not an option fair-value calculation.
    """
    if equity <= 0:
        return None
    active=[]
    for opt in sorted(options,key=lambda o:o['strike']):
        p=(equity+sum(o['shares_m']*o['strike'] for o in active))/(shares+sum(o['shares_m'] for o in active))
        if p > opt['strike']:
            active.append(opt)
    return (equity+sum(o['shares_m']*o['strike'] for o in active))/(shares+sum(o['shares_m'] for o in active))


def operating_path(cfg, name):
    s, c = cfg['scenarios'][name], cfg['common']
    revenue = s['revenue_2026']
    path = {}
    for i, year in enumerate(range(2027, 2032)):
        prior = revenue
        revenue *= 1 + s['growth'][i]
        ebit = revenue * s['ebit_margin'][i]
        da = revenue * c['ppe_da_revenue_pct'][i] + c['existing_intangible_amortization'][i]
        capex = revenue * s['cash_capex_pct'][i]
        sbc = revenue * s['sbc_pct'][i]
        sbc_cap = revenue * s['capitalized_sbc_pct'][i]
        delta_wc = (revenue - prior) * s['wc_on_incremental_revenue']
        op_tax = max(ebit, 0) * c['tax_rate']
        comp_budget = (sbc + sbc_cap) * c['award_cash_cost_factor']
        cash_fcf_before_comp = ebit - op_tax + da + sbc - capex - delta_wc
        economic_fcff = cash_fcf_before_comp - comp_budget
        maintenance = min(capex, revenue * c['maintenance_revenue_pct'])
        # Economic maintenance flow removes financing and incorporates replacement
        # compensation once. The literal IDC financial/tax convention is below.
        maint_fcff = economic_fcff + (capex - maintenance)
        path[year] = dict(year=year, revenue=revenue, revenue_growth=s['growth'][i],
            ebit=ebit, ebit_margin=s['ebit_margin'][i], da=da, cash_capex=capex,
            maintenance_capex=maintenance, growth_capex=capex-maintenance,
            sbc_expensed=sbc, sbc_capitalized=sbc_cap, comp_budget=comp_budget,
            delta_wc=delta_wc, operating_tax=op_tax,
            cash_fcf_before_comp=cash_fcf_before_comp,
            economic_fcff=economic_fcff, maintenance_fcff=maint_fcff)
    return path


def obligation_ledger(cfg):
    o, c = cfg['opening'], cfg['common']
    ledger = []
    def add(day, key, amount, kind):
        ledger.append(dict(date=day, key=key, amount=amount, kind=kind))
    for day, weight in [('2026-12-01',15),('2027-03-01',15),('2027-06-01',15),
                        ('2027-09-01',10),('2027-12-01',10)]:
        add(day, 'EUC_DEFERRED_' + day, o['eucalyptus_deferred_proxy']*weight/65, 'acquisition')
    residual_deferred = o['deferred_book'] - o['eucalyptus_deferred_proxy']
    add('2026-12-01', 'OTHER_DEFERRED_2026', 2, 'acquisition')
    add('2027-06-01', 'OTHER_DEFERRED_2027', residual_deferred-2, 'acquisition')
    # Carrying-value settlement proxy, not a contractual payout forecast.
    for day, amount in [('2027-03-31',40.096),('2028-03-31',26.944)]:
        add(day, 'ZAVA_FIXED_'+day, amount, 'acquisition')
    for day, amount in [('2027-03-31',46.542),('2028-03-31',28.592),('2029-03-31',28.592)]:
        add(day, 'RESIDUAL_EARNOUT_CARRYING_PROXY_'+day,
            amount*c['residual_earnout_payment_factor'], 'acquisition')
    add('2027-06-30', 'LEGAL_OPENING_PROVISION_PROXY', c['legal_cash_2027'], 'legal')
    add('2027-06-30', 'PEPTIDE_UNPAID_MILESTONE_PROXY', c['peptide_milestone_cash_2027'], 'milestone')
    add('2027-06-30', 'RPA_UNWIND_STRESS', c['rpa_unwind_2027'], 'rpa')
    add('2030-05-15', 'CONVERTIBLE_2030_PRINCIPAL', o['convertible_2030_face'], 'principal')
    return sorted(ledger, key=lambda x:x['date'])


def run_capital(cfg, name, policy='economic_neutralization'):
    c, s, o = cfg['common'], cfg['scenarios'][name], cfg['opening']
    path = operating_path(cfg, name)
    ledger = obligation_ledger(cfg)
    cash, new_debt = o['liquidity'], 0.0
    old_debt = o['convertible_2030_face']+o['convertible_2032_face']
    shares = cfg['metadata']['balance_shares']
    issued_euc_shares = 0.0
    peak_debt = 0.0
    gross_draws = total_fees = 0.0
    first_financing = None
    months = []
    q4_cash = (s['q4_adj_ebitda']-s['q4_paid_adjustments']-s['q4_cash_capex']
               -s['q4_cash_tax']+s['q4_net_cash_interest']+s['q4_lease_other']-s['q4_delta_wc'])
    q4_comp = (s['q4_sbc']+s['q4_capitalized_sbc'])*c['award_cash_cost_factor']
    for year in range(2026, 2032):
        for month in range(10 if year==2026 else 1, 13):
            last_day = date(year,month,calendar.monthrange(year,month)[1]).isoformat()
            row = dict(scenario=name, policy=policy, date=last_day, year=year, month=month,
                       opening_cash=cash, opening_new_debt=new_debt, opening_old_debt=old_debt,
                       opening_shares=shares, obligation_cash=0.0, principal_repaid=0.0,
                       new_financing=0.0, financing_fees=0.0, new_debt_repaid=0.0,
                       euc_shares=0.0, compensation_shares=0.0, financing_events=[])

            def fund(day):
                nonlocal cash,new_debt,peak_debt,gross_draws,total_fees,first_financing
                if cash < c['liquidity_floor']-1e-9:
                    gross=(c['liquidity_floor']-cash)/(1-c['new_financing_fee'])
                    fee=gross*c['new_financing_fee']
                    cash += gross-fee
                    new_debt += gross
                    gross_draws += gross
                    total_fees += fee
                    row['new_financing'] += gross
                    row['financing_fees'] += fee
                    row['financing_events'].append(dict(date=day, gross=gross))
                    first_financing = first_financing or day
                    peak_debt=max(peak_debt,new_debt)

            for item in [x for x in ledger if x['date'].startswith(f'{year}-{month:02d}')]:
                paid=item['amount']
                if item['key'].startswith('EUC_DEFERRED') and c['eucalyptus_equity_fraction']:
                    requested=paid*c['eucalyptus_equity_fraction']/c['eucalyptus_share_settlement_price']
                    cap=c['eucalyptus_share_capacity_assumption']
                    assert cap is not None, 'Equity alternative requires explicit assumed free capacity'
                    delivered=min(requested,max(0,cap-issued_euc_shares))
                    paid-=delivered*c['eucalyptus_share_settlement_price']
                    shares+=delivered
                    issued_euc_shares+=delivered
                    row['euc_shares']+=delivered
                cash-=paid
                if item['kind']=='principal':
                    old_debt-=paid
                    row['principal_repaid']+=paid
                else:
                    row['obligation_cash']+=paid
                fund(item['date'])

            if year==2026:
                precomp=q4_cash/3
                comp=q4_comp/3
                # Cash budget already includes stated Q4 net interest assumption.
                interest=-new_debt*c['new_financing_rate']/12
                finance_tax_change=0
            else:
                op=path[year]
                precomp=op['cash_fcf_before_comp']/12
                comp=op['comp_budget']/12
                interest=cash*c['cash_yield']/12-new_debt*c['new_financing_rate']/12
                finance_tax_change=(max(op['ebit']/12+interest,0)*c['tax_rate']
                                    -op['operating_tax']/12)
            if policy=='economic_neutralization':
                comp_cash=comp
            elif policy=='net_stock_settlement':
                comp_cash=comp*c['net_settlement_withholding_fraction']
                issued=(comp-comp_cash)/s['stock_settlement_price']
                shares+=issued
                row['compensation_shares']=issued
            else:
                raise ValueError(policy)
            operating_cash=precomp-comp_cash+interest-finance_tax_change
            cash+=operating_cash
            fund(last_day)
            repayment=min(new_debt,max(cash-c['liquidity_floor'],0))
            new_debt-=repayment
            cash-=repayment
            row['new_debt_repaid']=repayment
            row.update(cash_fcf_before_comp=precomp,compensation_cash=comp_cash,
                       net_cash_interest=interest,finance_tax_change=finance_tax_change,
                       operating_cash_after_comp=operating_cash,
                       closing_cash=cash,closing_new_debt=new_debt,closing_old_debt=old_debt,
                       closing_shares=shares)
            cash_check=(row['opening_cash']+operating_cash-row['obligation_cash']
                        -row['principal_repaid']+row['new_financing']-row['financing_fees']-repayment)
            assert abs(cash_check-cash)<1e-7, 'Cash ledger does not balance'
            assert abs(row['opening_new_debt']+row['new_financing']-repayment-new_debt)<1e-7
            assert abs(row['opening_shares']+row['compensation_shares']+row['euc_shares']-shares)<1e-7
            assert cash>=c['liquidity_floor']-1e-7
            months.append(row)

    terminal=copy.deepcopy(path[2031])
    economic_net_debt=old_debt+new_debt-max(0,cash-c['liquidity_floor'])
    cash_interest_runrate=cash*c['cash_yield']-new_debt*c['new_financing_rate']
    # Disclosed structural IDC convention: includes financial income/cost and
    # normalized accounting taxes. Not interchangeable with FCFF multiples.
    net_interest_idc=cash_interest_runrate-c['terminal_new_note_amortization']
    tax_idc=max(0,terminal['ebit']+net_interest_idc)*c['tax_rate']
    fcf_idc=(terminal['ebit']+terminal['da']-terminal['maintenance_capex']
             +net_interest_idc-tax_idc-terminal['delta_wc'])
    years=(date(2031,12,31)-date.fromisoformat(cfg['metadata']['reference_price_date'])).days/365.25
    vals=[]
    for denominator,value in [('maintenance_unlevered_proxy',terminal['maintenance_fcff']),('economic_total_capex',terminal['economic_fcff'])]:
        for multiple in cfg['sensitivity']['exit_multiples']:
            equity=multiple*value-economic_net_debt
            valid = value > 0 and equity > 0
            price=option_adjusted_price(equity,shares,c['existing_vested_options']) if valid else None
            vals.append(dict(scenario=name,policy=policy,denominator=denominator,
                multiple=multiple,flow=value,terminal_equity=equity,terminal_price=price,
                valuation_valid=valid,
                invalid_reason=None if valid else ('NONPOSITIVE_FCF' if value<=0 else 'NONPOSITIVE_RESIDUAL_EQUITY'),
                price_before_vested_options=equity/shares if valid else None,
                cagr_dated=(price/cfg['metadata']['reference_price'])**(1/years)-1 if price is not None else None,
                cagr_five_year=(price/cfg['metadata']['reference_price'])**.2-1 if price is not None else None))
    required=[]
    for r in cfg['sensitivity']['required_returns']:
        target=cfg['metadata']['reference_price']*(1+r)**years
        option_claim=sum(o['shares_m']*max(0,target-o['strike']) for o in c['existing_vested_options'])
        enterprise=target*shares+option_claim+economic_net_debt
        required.append(dict(required_return=r,required_terminal_price=target,
           maintenance_unlevered_multiple=enterprise/terminal['maintenance_fcff'] if terminal['maintenance_fcff']>0 else None,
           economic_fcf_multiple=enterprise/terminal['economic_fcff'] if terminal['economic_fcff']>0 else None))
    summary=dict(scenario=name,policy=policy,revenue_2031=terminal['revenue'],
        revenue_cagr=(terminal['revenue']/s['revenue_2026'])**.2-1,
        ebit_margin_2031=terminal['ebit_margin'],ebit_2031=terminal['ebit'],
        economic_fcff_2031=terminal['economic_fcff'],maintenance_fcff_2031=terminal['maintenance_fcff'],fcf_idc_diagnostic_2031=fcf_idc,
        cash_capex_2031=terminal['cash_capex'],maintenance_capex_2031=terminal['maintenance_capex'],
        cash_2031=cash,new_debt_2031=new_debt,convertible_2032_face=old_debt,
        net_debt_after_cash_floor=economic_net_debt,shares_2031=shares,
        first_conditional_financing=first_financing,peak_new_debt=peak_debt,
        gross_financing_draws=gross_draws,financing_fees=total_fees,
        q4_2026_cash_budget_before_opening_obligations_and_comp=q4_cash,
        required_exit_multiples=required)
    assert abs(old_debt-o['convertible_2032_face'])<1e-8
    assert abs(sum(x['amount'] for x in ledger if x['key'].startswith('EUC_'))-o['eucalyptus_deferred_proxy'])<1e-8
    return dict(summary=summary,operating=list(path.values()),months=months,valuation_grid=vals,ledger=ledger)


def dcf_contrast(cfg,result):
    """Independent reinvestment/ROIC terminal. As of forecast 2026-12-31.

    Does not calibrate a terminal multiple. Uses economic neutralization policy.
    Subtract opening principal once; later principal repayments are not FCFF.
    """
    c=cfg['common']
    dec26=next(x for x in result['months'] if x['date']=='2026-12-31')
    debt=dec26['closing_old_debt']+dec26['closing_new_debt']
    excess=max(0,dec26['closing_cash']-c['liquidity_floor'])
    rows=[]
    for r in cfg['sensitivity']['dcf_rates']:
        pv_fcff=sum(x['economic_fcff']/(1+r)**(x['year']-2026) for x in result['operating'])
        pv_obligations=sum(x['amount']/(1+r)**((date.fromisoformat(x['date'])-date(2026,12,31)).days/365.25)
                          for x in result['ledger'] if x['date']>'2026-12-31' and x['kind'] != 'principal')
        pv_fees=sum(x['financing_fees']/(1+r)**((date.fromisoformat(x['date'])-date(2026,12,31)).days/365.25)
                    for x in result['months'] if x['year']>2026)
        for g in cfg['sensitivity']['dcf_growth']:
            nopat=max(0,result['operating'][-1]['ebit'])*(1-c['tax_rate'])
            fcf_next=nopat*(1+g)*(1-g/cfg['sensitivity']['dcf_steady_roic'])
            tv=fcf_next/(r-g)
            equity=pv_fcff+tv/(1+r)**5+excess-debt-pv_obligations-pv_fees
            rows.append(dict(scenario=result['summary']['scenario'],rate=r,growth=g,
               steady_roic=cfg['sensitivity']['dcf_steady_roic'],pv_explicit_fcff=pv_fcff,
               pv_terminal=tv/(1+r)**5,pv_remaining_obligations=pv_obligations,pv_fees=pv_fees,
               equity=equity,price=option_adjusted_price(equity,dec26['closing_shares'],c['existing_vested_options']),
               nonpositive_residual=equity<=0))
    return rows


def write_csv(name, rows):
    if not rows:return
    with (ROOT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)


def main():
    runs=[run_capital(INPUTS,name,policy) for name in INPUTS['scenarios']
          for policy in ['economic_neutralization','net_stock_settlement']]
    stress=[]
    settings=[('RPA_100',{'rpa_unwind_2027':100}),('RPA_250',{'rpa_unwind_2027':250}),
       ('CASH_FLOOR_150',{'liquidity_floor':150}),('CASH_FLOOR_250',{'liquidity_floor':250}),
       ('NEW_DEBT_12_PERCENT',{'new_financing_rate':.12}),
       ('AWARDS_COST_150_PERCENT',{'award_cash_cost_factor':1.5}),
       ('RESIDUAL_EARNOUT_200_PERCENT',{'residual_earnout_payment_factor':2}),
       ('LEGAL_125',{'legal_cash_2027':125}),
       ('EUC_HALF_EQUITY_CONDITIONAL',{'eucalyptus_equity_fraction':.5,'eucalyptus_share_capacity_assumption':20}),
       ('MAINTENANCE_2_5_PERCENT',{'maintenance_revenue_pct':.025}),
       ('MAINTENANCE_3_5_PERCENT',{'maintenance_revenue_pct':.035})]
    for label,overrides in settings:
        cfg=copy.deepcopy(INPUTS);cfg['common'].update(overrides)
        result=run_capital(cfg,'Base')
        sm=result['summary']
        stress.append(dict(stress=label,peak_new_debt=sm['peak_new_debt'],
            new_debt_2031=sm['new_debt_2031'],cash_2031=sm['cash_2031'],shares_2031=sm['shares_2031'],
            maintenance_fcff_2031=sm['maintenance_fcff_2031'],economic_fcff_2031=sm['economic_fcff_2031'],
            maintenance_price_at20=next(x['terminal_price'] for x in result['valuation_grid'] if x['denominator']=='maintenance_unlevered_proxy' and x['multiple']==20),
            economic_price_at20=next(x['terminal_price'] for x in result['valuation_grid'] if x['denominator']=='economic_total_capex' and x['multiple']==20)))
    dcf=[r for x in runs if x['summary']['policy']=='economic_neutralization' for r in dcf_contrast(INPUTS,x)]
    data=dict(metadata=INPUTS['metadata'],runs=runs,sensitivities=stress,dcf_contrast=dcf,
        checks=dict(monthly_cash_debt_shares_identity=True,capital_minimum_conditional_on_funding=True,
                    convertible_2030_paid_once=True,convertible_2032_retained=True,
                    no_selected_terminal_multiple=True,no_canonical_price_target=True,post_interest_idc_has_no_price_output=True))
    (ROOT/'model_results.json').write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
    write_csv('operating_scenarios.csv',[dict(scenario=x['summary']['scenario'],**r) for x in runs if x['summary']['policy']=='economic_neutralization' for r in x['operating']])
    write_csv('monthly_capital_ledger.csv',[{k:v for k,v in r.items() if k!='financing_events'} for x in runs for r in x['months']])
    write_csv('valuation_sensitivity.csv',[r for x in runs for r in x['valuation_grid']])
    write_csv('capital_stress.csv',stress)
    write_csv('dcf_contrast.csv',dcf)
    print(json.dumps([x['summary'] for x in runs],indent=2))


if __name__=='__main__':
    main()
