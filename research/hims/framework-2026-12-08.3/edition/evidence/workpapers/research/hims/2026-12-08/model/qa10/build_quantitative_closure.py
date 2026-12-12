"""Finite HIMS G03 workpaper. Standard library only, no network or remote writes.

Run from any directory: python build_quantitative_closure.py
The copied QA07 basis is immutable input, not a canonical gate decision.
All money USD millions; shares millions; prices USD per share.
"""
from __future__ import annotations

import calendar
import copy
import csv
import hashlib
import json
import math
import statistics
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'basis'))
import model

CFG = copy.deepcopy(model.INPUTS)
HISTORY = json.loads((ROOT / 'basis/history_inputs.json').read_text())
PEERS = json.loads((ROOT / 'basis/peer_ttm_comparison.json').read_text())
PEER_INPUTS = json.loads((ROOT / 'basis/peer_inputs.json').read_text())
ADDED = json.loads((ROOT / 'basis/normalization_inputs.json').read_text())
REFERENCE_DATE = date.fromisoformat(CFG['metadata']['reference_price_date'])
EXIT_DATE = date(2031, 12, 31)
YEARS = (EXIT_DATE - REFERENCE_DATE).days / 365.25


def write_json(name, data):
    (ROOT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')


def write_csv(name, rows):
    if not rows:
        return
    keys = list(dict.fromkeys(k for r in rows for k in r))
    with (ROOT / name).open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=keys)
        writer.writeheader()
        writer.writerows(rows)


def stats(values):
    if not values:
        return {'n': 0, 'mean': None, 'sigma_sample': None}
    ordered = sorted(values)
    def quantile(p):
        index = (len(ordered) - 1) * p
        lo = math.floor(index)
        hi = math.ceil(index)
        return ordered[lo] + (ordered[hi] - ordered[lo]) * (index - lo)
    mean = statistics.mean(values)
    sd = statistics.stdev(values) if len(values) > 1 else None
    return dict(n=len(values), mean=mean, median=statistics.median(values),
                sigma_sample=sd, p25=quantile(.25), p75=quantile(.75),
                minimum=min(values), maximum=max(values),
                mu_minus_sigma=max(0, mean-sd) if sd is not None else None,
                mu_plus_sigma=mean+sd if sd is not None else None)


def history_bridges():
    rows = []
    for y, h in HISTORY['years'].items():
        idc = h['idc_fcf_literal_mapping_reported_interest']
        capex = h['capex_total_paid']
        maintenance = h['maintenance_literal_mapping']
        dcwc = h['change_in_working_capital_idc_mapping']
        interest = h['net_interest_income_reported']
        tax = h['tax_expense']
        tax25 = max(0, h['ebit']+interest)*.25
        # This residual is an exact accounting identity, not a normalized cash item.
        core = h['ebit'] + h['da_total'] + interest - tax - dcwc
        residual = h['cfo'] - core - h['sbc_expensed']
        reconstructed_cash = idc + h['sbc_expensed'] + residual - (capex-maintenance)
        ev = h['year_end_market_diagnostic']['ev_financial_principal_less_cash_afs']
        tax_normalized = idc + tax - tax25
        without_wc_release = tax_normalized + min(0, dcwc)
        rows.append(dict(year=int(y), revenue=h['revenue'], ebit=h['ebit'],
            total_da=h['da_total'], capex=capex, maintenance_literal=maintenance,
            net_interest=interest, book_tax=tax, delta_wc_balance_mapping=dcwc,
            sbc_expensed=h['sbc_expensed'], cfo=h['cfo'],
            idc_literal=idc, cash_fcf=h['cash_fcf_reported_basis'],
            residual_cfo_mapping_other_noncash_and_wc=residual,
            cash_fcf_reconstructed=reconstructed_cash,
            reconstruction_error=reconstructed_cash-h['cash_fcf_reported_basis'],
            tax25_hypothesis=tax25, idc_tax25_diagnostic=tax_normalized,
            idc_tax25_no_wc_release_diagnostic=without_wc_release,
            ev=ev, ev_idc_literal=ev/idc if idc>0 else None,
            ev_idc_tax25_diagnostic=ev/tax_normalized if tax_normalized>0 else None,
            ev_idc_tax25_no_wc_release_diagnostic=ev/without_wc_release if without_wc_release>0 else None,
            regime_sensitivity_not_new_observed_sample=True))
    return rows


def peer_bridges():
    rows=[]
    for p in PEERS:
        t,s=p['ttm'],p['snapshot']
        dep=t['depreciation_ppe']
        software_da=t['amortization_software']
        if dep is not None and software_da is not None:
            maintenance=min(t['cash_capex_total_ex_mna'],dep+software_da)+t['cash_capex_software']
            low=high=maintenance
        else:
            maintenance=None
            # Only a structural range from nonnegative components of aggregate D&A.
            # It is not a probability range or approved maintenance assumption.
            low=t['cash_capex_software']
            high=min(t['cash_capex_total_ex_mna'],t['da_total'])+t['cash_capex_software']
        before_m_wc=t['ebit_gaap']+t['da_total']+t['net_interest_income']-t['tax_expense']
        all_sbc=t['sbc_expense']+t['sbc_capitalized'] if t['sbc_capitalized'] is not None else None
        cash_after_all_sbc=t['cash_fcf']-all_sbc if all_sbc is not None else None
        rows.append(dict(ticker=p['ticker'], period_end=p['ttm_period_end'],
            revenue=t['revenue'], ebit=t['ebit_gaap'], da=t['da_total'],
            interest=t['net_interest_income'], book_tax=t['tax_expense'],
            cfo=t['cfo'], total_cash_capex=t['cash_capex_total_ex_mna'],
            cash_fcf=t['cash_fcf'], sbc_expensed=t['sbc_expense'],
            sbc_capitalized=t['sbc_capitalized'],
            cash_fcf_less_all_known_sbc=cash_after_all_sbc,
            maintenance_literal=maintenance, maintenance_literal_lower=low,
            maintenance_literal_upper=high,
            idc_before_delta_wc_lower=before_m_wc-high,
            idc_before_delta_wc_upper=before_m_wc-low,
            delta_wc_idc_matched_ttm=None,
            matched_idc_multiple=None,
            ev=s['reported_balance_ev_proxy_usdm'],
            ev_cash_fcf=s['ev_cash_fcf'],
            ev_cash_after_all_known_sbc=(s['reported_balance_ev_proxy_usdm']/cash_after_all_sbc if cash_after_all_sbc is not None and cash_after_all_sbc>0 else None),
            homogeneous_cash_metric_only=True,
            usable_as_idc_selection_peer=False,
            limitation=('No balance-mapped Sep2025 to Sep2026 WC in frozen input; '
                + ('TTM PP&E/software D&A components unavailable; ' if maintenance is None else '')
                + ('capitalized SBC undisclosed; ' if all_sbc is None else '')
                + ('Dec4 EV uses Sep30 balance; November loan makes LFMD especially dated.' if p['ticker']=='LFMD' else 'Dec4 price with latest shares and Sep30 balance is dated EV proxy.'))))
    return rows


def terminal_bridge(run):
    s=run['summary']; op=run['operating'][-1]; c=CFG['common']
    neti=s['cash_2031']*c['cash_yield']-s['new_debt_2031']*c['new_financing_rate']-c['terminal_new_note_amortization']
    tax=max(0,op['ebit']+neti)*c['tax_rate']
    idc=op['ebit']+op['da']-op['maintenance_capex']+neti-tax-op['delta_wc']
    finance_removal=-neti+tax-op['operating_tax']
    maint=idc+finance_removal-op['sbc_capitalized']
    full=maint-op['growth_capex']
    return dict(scenario=s['scenario'], policy=s['policy'], ebit=op['ebit'],
       da=op['da'], maintenance_capex=op['maintenance_capex'],
       cash_capex=op['cash_capex'], growth_capex=op['growth_capex'],
       delta_wc=op['delta_wc'], net_interest_including_note_amortization=neti,
       normalized_book_tax_idc=tax, operating_tax=op['operating_tax'],
       capitalized_sbc=op['sbc_capitalized'], idc_literal_forecast=idc,
       remove_financing_after_tax=finance_removal,
       maintenance_economic_fcff=maint, total_capex_economic_fcff=full,
       error_maintenance=maint-op['maintenance_fcff'],
       error_economic=full-op['economic_fcff'])


def priced_sensitivity(run, multiple, label):
    s=run['summary']; f=s['fcf_idc_diagnostic_2031']
    ev=f*multiple
    equity=ev-s['net_debt_after_cash_floor']
    price=model.option_adjusted_price(equity,s['shares_2031'],CFG['common']['existing_vested_options']) if f>0 else None
    out=dict(scenario=s['scenario'],policy=s['policy'],label=label,
       multiple=multiple, same_flow=f, same_net_debt=s['net_debt_after_cash_floor'],
       same_shares=s['shares_2031'], enterprise_value=ev,equity_before_legacy_options=equity,
       price=price,valid_positive_flow_and_equity=price is not None,
       cagr_five_year=(price/CFG['metadata']['reference_price'])**.2-1 if price else None,
       cagr_exact_dates=(price/CFG['metadata']['reference_price'])**(1/YEARS)-1 if price else None,
       status='DIAGNOSTIC_HYBRID_IDC_ONLY_NOT_SELECTED',
       valuation_date=EXIT_DATE.isoformat(),reference_date=REFERENCE_DATE.isoformat(),
       exact_years=YEARS)
    for r in (.10,.12,.15,.20):
        out[f'entry_{round(100*r)}_five_year']=price/(1+r)**5 if price else None
        out[f'entry_{round(100*r)}_exact_dates']=price/(1+r)**YEARS if price else None
    return out


def no_financing_bear(policy='net_stock_settlement', cash_floor=0):
    """Stop before the first payment that cannot be made without new capital.

    Uses actual stock-settlement budget as central stress; economic neutralization
    is only an alternative. No negative cash, future borrowing, or phantom cap.
    No claim that every possible restructuring or asset sale has been exhausted.
    """
    cfg=copy.deepcopy(CFG); c=cfg['common']; s=cfg['scenarios']['Bear']
    path=model.operating_path(cfg,'Bear'); obligations=model.obligation_ledger(cfg)
    cash=cfg['opening']['liquidity']; shares=cfg['metadata']['balance_shares']
    q4=(s['q4_adj_ebitda']-s['q4_paid_adjustments']-s['q4_cash_capex']-s['q4_cash_tax']
        +s['q4_net_cash_interest']+s['q4_lease_other']-s['q4_delta_wc'])
    q4comp=s['q4_sbc']+s['q4_capitalized_sbc']
    rows=[]; paid=[]; fail=None; accumulated_net_ppe=0
    for y in range(2026,2032):
        for m in range(10 if y==2026 else 1,13):
            day=f'{y}-{m:02d}-{calendar.monthrange(y,m)[1]:02d}'
            for item in [x for x in obligations if x['date'].startswith(f'{y}-{m:02d}')]:
                if cash-item['amount'] < cash_floor-1e-9:
                    fail=dict(date=item['date'],event=item['key'],cash_before=cash,
                        scheduled_payment=item['amount'],external_funding_needed=item['amount']-cash+cash_floor,
                        residual_unpaid_obligation=item['amount'], shares=shares)
                    break
                before=cash;cash-=item['amount'];paid.append(item)
                rows.append(dict(date=item['date'],event=item['key'],opening_cash=before,amount=-item['amount'],closing_cash=cash,shares=shares))
            if fail:break
            if y==2026:
                pre=q4/3;comp=q4comp/3;interest=0;taxchange=0
                ppe_increment=s['q4_cash_capex']/3
            else:
                op=path[y];pre=op['cash_fcf_before_comp']/12;comp=op['comp_budget']/12
                interest=cash*c['cash_yield']/12
                taxchange=max(op['ebit']/12+interest,0)*c['tax_rate']-op['operating_tax']/12
                ppe_increment=(op['cash_capex']-(op['da']-c['existing_intangible_amortization'][y-2027]))/12
            comp_cash=comp if policy=='economic_neutralization' else comp*c['net_settlement_withholding_fraction']
            issuance=0 if policy=='economic_neutralization' else (comp-comp_cash)/s['stock_settlement_price']
            flow=pre-comp_cash+interest-taxchange
            if cash+flow<cash_floor-1e-9:
                fail=dict(date=day,event='MONTHLY_OPERATING_CASH_BUDGET',cash_before=cash,
                    scheduled_payment=-flow,external_funding_needed=cash_floor-cash-flow,
                    residual_unpaid_obligation=-flow,shares=shares)
                break
            before=cash;cash+=flow;shares+=issuance;accumulated_net_ppe+=ppe_increment
            rows.append(dict(date=day,event='MONTHLY_OPERATING_CASH_BUDGET',opening_cash=before,amount=flow,closing_cash=cash,shares=shares))
        if fail:break
    # Explicit stress recovery assumptions, not an appraisal or future balance.
    # Freeze non-cash September balances except cash investment/depreciation proxy.
    # Deduct known settled opening claims once; omit unaccrued legal/milestone claims
    # from the creditor-friendly upper-bound check to avoid overstating liabilities.
    opening_assets={'receivables':427.847,'inventory':107.848,'prepaid':73.186,
                    'ppe_software':391.079,'intangibles':397.261,'other_long_term':28.757}
    opening_nondebt_claims=515.690+200.100+144.074+563.098+170.766+193.363+9.120
    paid_opening=sum(x['amount'] for x in paid if x['kind'] in ('acquisition','legal'))
    financial_principal=cfg['opening']['convertible_2030_face']+cfg['opening']['convertible_2032_face']
    claims=financial_principal+opening_nondebt_claims-paid_opening
    cash_on_restructure=fail['cash_before'] if fail else cash
    ppe=opening_assets['ppe_software']+accumulated_net_ppe
    # Base downside recoveries: cash100%, AR75%, inventory50%, PPE50%, other0%.
    recoveries=cash_on_restructure+.75*opening_assets['receivables']+.50*opening_assets['inventory']+.50*ppe
    # Favorable recovery diagnostic: all September non-goodwill assets at book,
    # INCLUDING ROU and deferred-tax assets, with cash/PPE roll-forward proxies.
    # It is not a forecast appraisal or universal upper bound on franchise value.
    high=cash_on_restructure+sum(v for k,v in opening_assets.items() if k!='ppe_software')+ppe+176.861+121.118
    equity=max(0,recoveries-claims)
    return dict(scenario='Bear_unfunded_restructuring',policy=policy,liquidity_floor=cash_floor,
        failure=fail,events=rows,paid_opening_claims=paid_opening,
        projected_ppe_investment_less_depreciation_proxy=accumulated_net_ppe,
        liquidation_recovery_assumptions={'cash':1,'receivables':.75,'inventory':.5,'ppe_software':.5,
           'prepaid':0,'intangibles':0,'goodwill':0,'deferred_tax_assets':0,'other_long_term':0},
        recoverable_assets=recoveries,senior_and_nondebt_claims_proxy=claims,
        asset_recovery_shortfall=claims-recoveries,common_equity_residual=equity,
        common_price_residual=equity/(fail['shares'] if fail else shares),
        all_assets_at_book_except_goodwill=high,
        excess_goodwill_or_franchise_realization_required=max(0,claims-high),
        zero_equity_claim='CONDITIONAL_STRESS_NOT_UNCONDITIONAL_COMPANY_VALUE',
        future_balance_limitation='Noncash balance frozen except PPE proxy; creditor ranking, sale costs, new WC, goodwill and sale value are not forecast facts.',
        no_new_financing=True,new_debt=0,
        cagr_if_no_interim_distribution=-1.0 if equity==0 else None,
        positive_required_return_entry_ceiling=0 if equity==0 else None)


def normalized_history():
    out=[]
    for y,h in HISTORY['years'].items():
        cap_sbc=ADDED['hims_capitalized_sbc'].get(y)
        maintenance=min(h['capex_total_paid'],h['maintenance_literal_mapping'])
        maintenance_lower=min(h['capex_total_paid'],h['capex_software_paid'])
        subtotal=h['ebit']-max(0,h['ebit'])*.25+h['da_total']-maintenance-h['change_in_working_capital_idc_mapping']
        flow=subtotal-cap_sbc if cap_sbc is not None else None
        flow_lower_maintenance=flow+maintenance-maintenance_lower if flow is not None else None
        ev=h['year_end_market_diagnostic']['ev_financial_principal_less_cash_afs']
        out.append(dict(year=int(y),tax_operating=max(0,h['ebit'])*.25,
          maintenance=maintenance,maintenance_literal=h['maintenance_literal_mapping'],
          maintenance_mapping_lower_bound=maintenance_lower,
          delta_wc=h['change_in_working_capital_idc_mapping'],
          capitalized_sbc=cap_sbc,fcf_normalized_unlevered=flow,
          fcf_upper_bound_if_capitalized_sbc_unreported=subtotal if cap_sbc is None else None,
          ev=ev,multiple=ev/flow if flow is not None and flow>0 else None,
          fcf_under_lower_maintenance_bound=flow_lower_maintenance,
          multiple_under_lower_maintenance_bound=ev/flow_lower_maintenance if flow_lower_maintenance is not None and flow_lower_maintenance>0 else None,
          status='NORMALIZATION_PROPOSED_NOT_APPROVED',
          exclusions_reason='Nonpositive FCF, even before nonnegative unreported SBC' if cap_sbc is None else ('Nonpositive FCF' if flow<=0 else None)))
    return out


def normalized_annual_peers():
    out=[]
    for ticker,b in ADDED['peer_annual_wc'].items():
        p=PEER_INPUTS['peers'][ticker]
        unit=p['unit_multiplier']/1_000_000
        a={k:(v*unit if isinstance(v,(float,int)) else v) for k,v in p['annual'].items()}
        def wc(x):return x['receivables']+x['inventory']-x['accounts_payable']-x['deferred_revenue']
        delta=wc(b['closing'])-wc(b['opening'])
        capex=a['cash_capex_ppe']+a['cash_capex_software']+a['cash_capex_other_intangibles']
        literal=min(capex,a['depreciation_ppe']+a['amortization_software'])+a['cash_capex_software']
        maintenance=min(capex,literal)
        maintenance_dep_ppe_only=min(capex,min(capex,a['depreciation_ppe'])+a['cash_capex_software'])
        fcf=a['ebit_gaap']-max(0,a['ebit_gaap'])*.25+a['da_total']-maintenance-delta-a['sbc_capitalized']
        fcf_dep_only=fcf+maintenance-maintenance_dep_ppe_only
        ev=next(x['snapshot']['reported_balance_ev_proxy_usdm'] for x in PEERS if x['ticker']==ticker)
        out.append(dict(ticker=ticker,flow_period_end=p['annual_period_end'],price_date='2026-12-04',
          ebit=a['ebit_gaap'],operating_tax=max(0,a['ebit_gaap'])*.25,da=a['da_total'],
          maintenance=maintenance,maintenance_literal=literal,
          maintenance_depppe_only_sensitivity=maintenance_dep_ppe_only,
          cash_capex=capex,delta_wc_mapped=delta,
          capitalized_sbc=a['sbc_capitalized'],fcf_normalized_unlevered=fcf,ev_dated_proxy=ev,
          multiple=ev/fcf if fcf>0 else None,
          fcf_depppe_only_sensitivity=fcf_dep_only,
          multiple_depppe_only_sensitivity=ev/fcf_dep_only if fcf_dep_only>0 else None,
          same_formula_as_hims=True,contemporaneous_calendar_homogeneous=False,
          pooled_into_hims_anchor=False,
          limitation=b['limitation']))
    return out


def normalized_price(run,multiple,label):
    s=run['summary']; f=s['maintenance_fcff_2031']
    ev=multiple*f;equity=ev-s['net_debt_after_cash_floor']
    price=model.option_adjusted_price(equity,s['shares_2031'],CFG['common']['existing_vested_options']) if f>0 else None
    itm=[o for o in CFG['common']['existing_vested_options'] if price is not None and price>o['strike']]
    option_shares=sum(o['shares_m'] for o in itm)
    proceeds=sum(o['shares_m']*o['strike'] for o in itm)
    out=dict(scenario=s['scenario'],policy=s['policy'],label=label,
      fcf_idc_normalized_unlevered=f,economic_fcff=s['economic_fcff_2031'],multiple=multiple,
      revenue_2031=s['revenue_2031'],revenue_cagr=s['revenue_cagr'],ebit_2031=s['ebit_2031'],
      ebit_margin_2031=s['ebit_margin_2031'],cash_2031=s['cash_2031'],
      new_debt_2031=s['new_debt_2031'],old_debt_2031=s['convertible_2032_face'],
      first_conditional_financing=s['first_conditional_financing'],peak_new_debt=s['peak_new_debt'],
      enterprise_value=ev,net_debt=s['net_debt_after_cash_floor'],shares=s['shares_2031'],
      equity_before_legacy_options=equity,price=price,
      vested_legacy_itm_option_shares=option_shares,legacy_option_exercise_proceeds=proceeds,
      shares_after_itm_legacy_options=s['shares_2031']+option_shares,
      equity_including_legacy_option_exercise_proceeds=equity+proceeds,
      ev_over_total_capex_economic_fcf=ev/s['economic_fcff_2031'] if s['economic_fcff_2031']>0 else None,
      cagr_five_year=(price/CFG['metadata']['reference_price'])**.2-1 if price else None,
      cagr_exact_dates=(price/CFG['metadata']['reference_price'])**(1/YEARS)-1 if price else None,
      approved=False,status='EXCEPTION_REQUEST_CANDIDATE')
    for r in (.10,.12,.15,.20):
        out[f'entry_{round(100*r)}_five_year']=price/(1+r)**5 if price else None
        out[f'entry_{round(100*r)}_exact_dates']=price/(1+r)**YEARS if price else None
    return out


def candidate_selection(runs,normal_stats):
    rows=[];bridges=[];sensitivity=[]
    # Explicit analyst judgment frozen in separate inputs, never solved from price,
    # required return, a DCF, or a peer's different cash denominator.
    factors=ADDED['candidate_multiple_policy']['maturity_persistence_factor']
    base_run=next(r for r in runs if r['summary']['scenario']=='Base')
    base_summary=base_run['summary']
    base_multiple=normal_stats['mean']*factors['Base']*base_summary['economic_fcff_2031']/base_summary['maintenance_fcff_2031']
    for run in runs:
        s=run['summary'];n=s['scenario']
        anchor={'Bear':normal_stats['mu_minus_sigma'],'Base':normal_stats['mean'],'Bull':normal_stats['mu_plus_sigma']}[n]
        if n=='Bear':
            rows.append(dict(scenario=n,policy=s['policy'],multiple=None,price=0.0,
                cagr_five_year=-1.0,cagr_exact_dates=-1.0,
                status='UNFUNDED_RESTRUCTURING_RESIDUAL_SEPARATE_FROM_NEGATIVE_FCF',approved=False,
                entry_10_five_year=0,entry_12_five_year=0,entry_15_five_year=0,entry_20_five_year=0,
                entry_10_exact_dates=0,entry_12_exact_dates=0,entry_15_exact_dates=0,entry_20_exact_dates=0))
            bridges.append(dict(scenario=n,anchor=anchor,final_multiple=None,
                applicability='No continuation capital: use explicit residual waterfall, not negative-FCF multiple'))
            continue
        factor=factors[n]
        ratio=s['economic_fcff_2031']/s['maintenance_fcff_2031']
        mature=anchor*factor
        initial=mature*ratio
        multiple=min(initial,base_multiple) if n=='Bull' else initial
        bridges.append(dict(scenario=n,policy=s['policy'],anchor_normalized=anchor,
            growth_2031=CFG['scenarios'][n]['growth'][-1],
            maturity_persistence_factor=factor,
            delta_maturity_and_post_2031_duration=mature-anchor,
            cash_realization_ratio=ratio,
            delta_future_growth_reinvestment=initial-mature,
            initial_multiple_before_no_premium_rule=initial,
            delta_remove_unverified_bull_premium=multiple-initial,
            delta_moat_pricing=0.0,delta_margin=0.0,delta_roic=0.0,delta_regulation=0.0,
            final_multiple=multiple,
            distance_from_historical_mean=multiple-normal_stats['mean'],
            distance_in_sigma=(multiple-normal_stats['mean'])/normal_stats['sigma_sample'],
            deviation_from_historical_median=multiple/normal_stats['median']-1,
            red_team_gt_one_sigma=abs(multiple-normal_stats['mean'])>normal_stats['sigma_sample'],
            red_team_gt_25pct_median=abs(multiple/normal_stats['median']-1)>.25,
            maturity_factor_is_estimate_not_observation=True,
            no_dcf_or_target_return_input=True))
        rows.append(normalized_price(run,multiple,'analyst_policy_candidate'))
        for lam in ADDED['candidate_multiple_policy']['maturity_factor_sensitivity'][n]:
            raw_m=anchor*lam*ratio
            applied_m=min(raw_m,base_multiple) if n=='Bull' else raw_m
            sensitivity.append({**normalized_price(run,applied_m,'maturity_factor_sensitivity'),
                                'maturity_factor':lam,'uncapped_multiple':raw_m,
                                'fixed_fcf_and_capital':True})
    return rows,bridges,sensitivity


def main():
    history=history_bridges(); peers=peer_bridges()
    values=[r['ev_idc_literal'] for r in history if r['ev_idc_literal'] is not None]
    statistic=stats(values)
    statistic.update(status='BENCHMARK_INSUFFICIENT',positive_years=[r['year'] for r in history if r['ev_idc_literal'] is not None],
      raw_anchor_preserved=True,confidence_interval=False,probability_interpretation=False,
      approved_for_terminal_selection=False)
    regimes=[]
    for key in ('ev_idc_literal','ev_idc_tax25_diagnostic','ev_idc_tax25_no_wc_release_diagnostic'):
        rows=[r[key] for r in history if r[key] is not None]
        regimes.append({'definition':key,**stats(rows),'observed_sample':key=='ev_idc_literal'})
    runs=[model.run_capital(copy.deepcopy(CFG),n,p) for n in CFG['scenarios']
          for p in ('economic_neutralization','net_stock_settlement')]
    bridges=[terminal_bridge(r) for r in runs]
    anchors=[('mu_minus_sigma',statistic['mu_minus_sigma']),('mu',statistic['mean']),('mu_plus_sigma',statistic['mu_plus_sigma'])]
    sigma=[priced_sensitivity(r,m,label) for r in runs if r['summary']['scenario']=='Base' for label,m in anchors]
    full_candidate=[]
    for r in runs:
        n=r['summary']['scenario']; label,m=anchors[{'Bear':0,'Base':1,'Bull':2}[n]]
        val=priced_sensitivity(r,m,label)
        full_candidate.append({**r['summary'],**val,'scenario_price_selected':None,
            'price_is_only_unadjusted_anchor_counterfactual':True})
    annual=[]
    monthly=[]
    for r in runs:
        for op in r['operating']:
            ms=[x for x in r['months'] if x['year']==op['year']]
            row={'scenario':r['summary']['scenario'],'policy':r['summary']['policy'],**op}
            for key in ('net_cash_interest','finance_tax_change','cash_fcf_before_comp','compensation_cash','operating_cash_after_comp','obligation_cash','principal_repaid','new_financing','financing_fees','new_debt_repaid','compensation_shares'):
                row['annual_'+key]=sum(m[key] for m in ms)
            for key in ('closing_cash','closing_new_debt','closing_old_debt','closing_shares'):
                row[key]=ms[-1][key]
            annual.append(row)
        monthly.extend(r['months'])
    stresses=[no_financing_bear(p,floor) for p in ('net_stock_settlement','economic_neutralization') for floor in (0,200)]
    norm_history=normalized_history()
    norm_statistics=stats([r['multiple'] for r in norm_history if r['multiple'] is not None])
    norm_statistics.update(status='BENCHMARK_INSUFFICIENT_NORMALIZATION_REQUESTED',approved=False,
        raw_hybrid_mu_not_transferred=True,positive_years=[r['year'] for r in norm_history if r['multiple'] is not None])
    low_mapping_stats=stats([r['multiple_under_lower_maintenance_bound'] for r in norm_history if r['multiple_under_lower_maintenance_bound'] is not None])
    norm_peers=normalized_annual_peers()
    candidate,selection_bridge,maturity_sensitivity=candidate_selection(runs,norm_statistics)
    low_mapping_candidate,_,_=candidate_selection(runs,low_mapping_stats)
    mapping_sensitivity=[]
    for r in low_mapping_candidate:
        if r['scenario']=='Bear':continue
        mapping_sensitivity.append({**r,'mapping':'historical_lower_maintenance_bound_not_observed',
           'historical_mu_used':low_mapping_stats['mean'],'same_forecast_fcf_and_capital':True})
    for r in candidate:
        if r['scenario']=='Bear':continue
        mapping_sensitivity.append({**r,'mapping':'historical_capped_DA_proxy',
           'historical_mu_used':norm_statistics['mean'],'same_forecast_fcf_and_capital':True})
    norm_sigma=[normalized_price(r,m,label) for r in runs if r['summary']['scenario']=='Base'
       for label,m in [('mu_minus_sigma',norm_statistics['mu_minus_sigma']),('mu',norm_statistics['mean']),('mu_plus_sigma',norm_statistics['mu_plus_sigma'])]]
    financing_sensitivity=[]
    for n in ('Base','Bull'):
        for policy in ('economic_neutralization','net_stock_settlement'):
            fixed_multiple=next(r['multiple'] for r in candidate if r['scenario']==n and r['policy']==policy)
            for rate in (.06,.08,.10,.12):
                changed=copy.deepcopy(CFG);changed['common']['new_financing_rate']=rate
                financed=model.run_capital(changed,n,policy)
                financing_sensitivity.append({**normalized_price(financed,fixed_multiple,'financing_rate_only'),
                    'new_financing_rate':rate,'multiple_and_operating_fcff_unchanged':True})
    # Read the independent control only AFTER the multiple policy is fully computed.
    independent=json.loads((ROOT/'basis/independent_dcf_control.json').read_text())
    dcf_comparison=[]
    for r in candidate:
        if r['scenario']=='Bear':continue
        d=next(x for x in independent['central'] if x['scenario']==r['scenario'] and x['policy']==r['policy'])
        dcf_comparison.append(dict(scenario=r['scenario'],policy=r['policy'],valuation_date=EXIT_DATE.isoformat(),
            proposed_idc_multiple=r['multiple'],proposed_idc_price=r['price'],
            proposed_idc_ev=r['enterprise_value'],proposed_ev_over_total_economic_fcf=r['ev_over_total_capex_economic_fcf'],
            independent_dcf_price=d['price_2031'],independent_dcf_ev=d['enterprise_value_2031'],
            independent_dcf_ev_over_total_economic_fcf=d['implied_ev_fcff_2031'],
            enterprise_value_difference=r['enterprise_value']-d['enterprise_value_2031'],
            enterprise_value_difference_pct=r['enterprise_value']/d['enterprise_value_2031']-1,
            source_for_selection=False,targets_not_averaged=True))
    checks=[]
    def check(name,passed,detail=None):
        checks.append(dict(name=name,passed=bool(passed),detail=detail))
        assert passed,name
    check('historical_idc_cash_exact_identity',all(abs(r['reconstruction_error'])<1e-9 for r in history))
    check('terminal_idc_fcff_exact_identity',all(abs(r['error_maintenance'])<1e-9 and abs(r['error_economic'])<1e-9 for r in bridges))
    check('sigma_sample_exact_n2',statistic['n']==2 and abs(statistic['mean']-31.367896)<1e-6)
    check('sigma_sensitivity_same_fcf_debt_shares_by_policy',all(len({(r['same_flow'],r['same_net_debt'],r['same_shares']) for r in sigma if r['policy']==p})==1 for p in ('economic_neutralization','net_stock_settlement')))
    check('no_eligible_idc_peers_fabricated',all(not r['usable_as_idc_selection_peer'] for r in peers))
    check('no_terminal_multiple_selected',CFG['metadata']['terminal_multiple_selected'] is None)
    check('explicit_cagr_dates',abs(YEARS-1853/365.25)<1e-12)
    for r in sigma+full_candidate:
        p=r['price']
        if p is not None:
            claims=p*r['same_shares']+sum(o['shares_m']*max(0,p-o['strike']) for o in CFG['common']['existing_vested_options'])
            check(f"{r['scenario']}/{r['policy']}/{r['label']}/legacy_option_identity",abs(claims-r['equity_before_legacy_options'])<1e-7)
    check('cash_without_financing_never_negative',all(all(x['closing_cash']>=s['liquidity_floor']-1e-9 for x in s['events']) for s in stresses))
    check('no_funding_bear_zero_common_residual_explicit',all(s['failure'] and s['common_equity_residual']==0 for s in stresses))
    check('old2030_principal_paid_once_funded_cases',all(abs(sum(x['principal_repaid'] for x in r['months'])-1000)<1e-9 for r in runs))
    check('old2032_face_retained_once',all(r['summary']['convertible_2032_face']==402.5 for r in runs))
    check('distributions_not_probabilities',statistic['probability_interpretation'] is False)
    check('normalized_benchmark_rebuilt_never_hybrid_mu',norm_statistics['n']==2 and abs(norm_statistics['mean']-statistic['mean'])>1)
    check('normalized_maintenance_never_exceeds_cash_capex_history',all(r['maintenance']<=HISTORY['years'][str(r['year'])]['capex_total_paid']+1e-10 for r in norm_history))
    check('normalized_maintenance_never_exceeds_cash_capex_peers',all(r['maintenance']<=r['cash_capex']+1e-10 for r in norm_peers))
    check('candidate_bridge_exact',all(b['final_multiple'] is None or abs(b['anchor_normalized']+b['delta_maturity_and_post_2031_duration']+b['delta_future_growth_reinvestment']+b['delta_remove_unverified_bull_premium']-b['final_multiple'])<1e-10 for b in selection_bridge))
    check('candidate_capex_adjustment_exact_before_premium_cap',all(abs(b['initial_multiple_before_no_premium_rule']-b['anchor_normalized']*b['maturity_persistence_factor']*b['cash_realization_ratio'])<1e-10 for b in selection_bridge if b['final_multiple'] is not None))
    check('bull_has_no_multiple_expansion',all(abs(r['multiple']-next(b['multiple'] for b in candidate if b['scenario']=='Base' and b['policy']==r['policy']))<1e-10 for r in candidate if r['scenario']=='Bull'))
    check('finance_rate_does_not_change_operating_enterprise_value',all(len({round(r['enterprise_value'],8) for r in financing_sensitivity if r['scenario']==n and r['policy']==p})==1 for n in ('Base','Bull') for p in ('economic_neutralization','net_stock_settlement')))
    for r in candidate+norm_sigma+maturity_sensitivity:
        if r['scenario']=='Bear':continue
        p=r['price']
        if p is not None:
            claims=p*r['shares']+sum(o['shares_m']*max(0,p-o['strike']) for o in CFG['common']['existing_vested_options'])
            check(f"{r['scenario']}/{r['policy']}/{r['label']}/{r.get('maturity_factor','')}/candidate_option_identity",abs(claims-r['equity_before_legacy_options'])<1e-7)
    manifest=[]
    for path in sorted((ROOT/'basis').iterdir()):
        if path.is_file():manifest.append({'path':'basis/'+path.name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'bytes':path.stat().st_size})
    write_json('frozen_input_manifest.json',manifest)
    write_json('historical_statistics.json',{'literal':statistic,'regime_diagnostics':regimes})
    write_json('normalized_historical_statistics.json',norm_statistics)
    write_json('historical_maintenance_mapping_range.json',{'selected_proxy_statistics':norm_statistics,'lower_maintenance_bound_statistics':low_mapping_stats,
       'lower_bound_is_not_ppe_zero_forecast_or_observed_depreciation':True,'additional_automatic_discount_selected':False})
    write_csv('normalized_historical_denominators.csv',norm_history)
    write_csv('normalized_annual_peer_control.csv',norm_peers)
    write_csv('candidate_multiple_selection_bridge.csv',selection_bridge)
    write_csv('candidate_complete_scenarios.csv',candidate)
    write_csv('normalized_sigma_same_fcf_sensitivity.csv',norm_sigma)
    write_csv('candidate_maturity_factor_sensitivity.csv',maturity_sensitivity)
    write_csv('candidate_financing_rate_sensitivity.csv',financing_sensitivity)
    write_csv('candidate_maintenance_mapping_sensitivity.csv',mapping_sensitivity)
    write_csv('independent_dcf_comparison.csv',dcf_comparison)
    write_csv('historical_denominator_reconciliation.csv',history)
    write_csv('peer_denominator_reconciliation.csv',peers)
    write_csv('terminal_denominator_reconciliation.csv',bridges)
    write_csv('sigma_same_fcf_sensitivity.csv',sigma)
    write_csv('complete_operating_capital_scenarios.csv',full_candidate)
    write_csv('annual_operating_capital_bridge.csv',annual)
    write_csv('monthly_capital_ledger.csv',[{k:v for k,v in r.items() if k!='financing_events'} for r in monthly])
    write_json('bear_unfunded_residual.json',stresses)
    write_csv('bear_unfunded_residual_summary.csv',[{k:v for k,v in s.items() if k not in ('events','liquidation_recovery_assumptions','failure')}|{'failure_date':s['failure']['date'],'funding_gap_at_failure':s['failure']['external_funding_needed']} for s in stresses])
    write_json('quantitative_calculation_validation.json',{'status':'CALCULATIONS_PASS_NOT_CANONICAL_VALUATION_PASS','checks':checks,'count':len(checks)})
    print(json.dumps({'checks_passed':len(checks),'literal_statistics':statistic,'normalized_statistics':norm_statistics,'candidate':candidate,'normalized_peers':norm_peers,'sigma_base_prices':[{'policy':r['policy'],'label':r['label'],'price':r['price']} for r in sigma],
        'bear_unfunded':[{'policy':s['policy'],'floor':s['liquidity_floor'],'failure':s['failure'],'residual':s['common_equity_residual'],'upper_asset_franchise_gap':s['excess_goodwill_or_franchise_realization_required']} for s in stresses]},indent=2))


if __name__=='__main__':
    main()
