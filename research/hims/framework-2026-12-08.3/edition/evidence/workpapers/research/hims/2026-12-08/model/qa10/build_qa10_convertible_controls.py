"""Finite QA10 correction: 2032 convertible intrinsic claim and hedge controls.

Run after build_quantitative_closure.py. Standard library only, no network.
The operating path and financing assumptions remain unchanged. USD millions.
These are intrinsic-value controls, not valuations of convertible time value.
"""
from __future__ import annotations

import copy
import csv
import hashlib
import json
import math
from pathlib import Path

import build_quantitative_closure as q

ROOT = Path(__file__).resolve().parent
FACE = 402.5
CONVERSION_RATE = 33.8590  # shares for USD1,000 principal, Q3 2026 Note 13
UNDERLYING_M = FACE / 1000 * CONVERSION_RATE
NOTE_STRIKE = FACE / UNDERLYING_M
HEDGE_STRIKE_REPORTED = 29.53
HEDGE_CAP = 50.15


def note_premium(price):
    return max(0.0, UNDERLYING_M * price - FACE)


def hedge_payout(price, coverage):
    return coverage * UNDERLYING_M * min(max(price-HEDGE_STRIKE_REPORTED, 0), HEDGE_CAP-HEDGE_STRIKE_REPORTED)


def legacy_claim(price, cfg):
    return sum(x['shares_m'] * max(price-x['strike'], 0) for x in cfg['common']['existing_vested_options'])


def price_with_claims(equity_after_nominal, ordinary_shares, cfg, coverage=0):
    if equity_after_nominal <= 0:
        return 0.0
    def claims(p):
        return ordinary_shares*p + legacy_claim(p, cfg) + note_premium(p) - hedge_payout(p, coverage)
    lo, hi = 0.0, max(1.0, equity_after_nominal/ordinary_shares*2)
    while claims(hi) < equity_after_nominal:
        hi *= 2
    for _ in range(160):
        mid = (lo+hi)/2
        if claims(mid) > equity_after_nominal:
            hi = mid
        else:
            lo = mid
    return (lo+hi)/2


def controls_for(row, cfg, coverage):
    p = price_with_claims(row['equity_before_legacy_options'], row['shares'], cfg, coverage)
    return dict(scenario=row['scenario'], policy=row['policy'], hedge_coverage_fraction=coverage,
        price=p, old_qa09_price=row['price'], change_from_qa09=p-row['price'],
        nominal_note_in_net_debt=FACE, note_underlying_shares_m=UNDERLYING_M,
        note_strike_from_conversion_rate=NOTE_STRIKE, hedge_strike_reported=HEDGE_STRIKE_REPORTED,
        hedge_cap=HEDGE_CAP, note_conversion_intrinsic_premium=note_premium(p),
        hedge_intrinsic_offset=hedge_payout(p, coverage),
        net_note_option_claim=note_premium(p)-hedge_payout(p, coverage),
        legacy_intrinsic_claim=legacy_claim(p, cfg), ordinary_shares=row['shares'],
        equity_after_nominal_before_legacy_and_note_options=row['equity_before_legacy_options'],
        cagr_exact_dates=(p/cfg['metadata']['reference_price'])**(1/q.YEARS)-1,
        cagr_five_year=(p/cfg['metadata']['reference_price'])**.2-1,
        control='INTRINSIC_ONLY_NOT_FAIR_VALUE_OR_ASSUMED_EARLY_CONVERSION',
        automatic_conversion_assumed=False, operating_or_funding_path_modified=False)


def read_numeric_csv(name):
    with (ROOT/name).open() as f:
        rows=list(csv.DictReader(f))
    for row in rows:
        for key in list(row):
            if row[key]=='':
                row[key]=None
            elif key not in ('scenario','policy','label','status','approved'):
                try:
                    row[key]=float(row[key])
                except ValueError:
                    pass
        row['approved']=False
    return rows


def correct_price_row(old):
    selected=controls_for(old,q.CFG,0)
    price=selected['price']
    active=[x for x in q.CFG['common']['existing_vested_options'] if price>x['strike']]
    legacy_shares=sum(x['shares_m'] for x in active)
    legacy_proceeds=sum(x['shares_m']*x['strike'] for x in active)
    after_note_option=old['equity_before_legacy_options']-selected['net_note_option_claim']
    changed=dict(old,price=price,cagr_exact_dates=selected['cagr_exact_dates'],
        cagr_five_year=selected['cagr_five_year'],old_qa09_price=old['price'],
        selected_hedge_coverage_fraction=0,
        terminal_convertible_intrinsic_net_claim=selected['net_note_option_claim'],
        equity_after_nominal_before_legacy_and_note_options=old['equity_before_legacy_options'],
        equity_before_legacy_options=after_note_option,
        vested_legacy_itm_option_shares=legacy_shares,
        legacy_option_exercise_proceeds=legacy_proceeds,
        shares_after_itm_legacy_options=old['shares']+legacy_shares,
        equity_including_legacy_option_exercise_proceeds=after_note_option+legacy_proceeds,
        terminal_convertible_value_policy='Nominal once plus conversion intrinsic premium; no hedge benefit; time value not modeled',
        price_with_full_hedge_intrinsic=controls_for(old,q.CFG,1)['price'],
        status='QA10_CORRECTED_CANDIDATE_PENDING_INDEPENDENT_VERDICT',
        qa10_change='2032 conversion intrinsic premium charged without hedge credit; no operating change')
    for r in (.10,.12,.15,.20):
        changed[f'entry_{round(100*r)}_exact_dates']=price/(1+r)**q.YEARS
        changed[f'entry_{round(100*r)}_five_year']=price/(1+r)**5
    assert abs(price-(after_note_option+legacy_proceeds)/(old['shares']+legacy_shares))<1e-10
    return changed


def main():
    # Rebuild from the primary CSV, not formatted prose; run_output is historical.
    candidate=read_numeric_csv('candidate_complete_scenarios.csv')
    controls, final, checks = [], [], []
    for old in candidate:
        if old['scenario'] == 'Bear':
            final.append({**old, 'qa10_change':'Unchanged conditional no-financing restructuring residual',
                          'terminal_convertible_intrinsic_net_claim':0,
                          'selected_hedge_coverage_fraction':0})
            continue
        rows = [controls_for(old,q.CFG,h) for h in (0,.5,1)]
        controls.extend(rows)
        selected = rows[0]  # preserve original no-capped-call-benefit policy
        price = selected['price']
        changed=correct_price_row(old)
        # Full-conversion algebra is a control only: remove principal once and add
        # underlying shares, then legacy exercise. No actual settlement is asserted.
        converted=q.model.option_adjusted_price(old['equity_before_legacy_options']+FACE,
            old['shares']+UNDERLYING_M,q.CFG['common']['existing_vested_options'])
        if price > NOTE_STRIKE:
            checks.append(dict(check=f"{old['scenario']}/{old['policy']}/fully_converted_identity",
                passed=abs(converted-price)<1e-10, fully_converted_control_price=converted,
                intrinsic_premium_price=price, principal_removed_once=True))
        checks.append(dict(check=f"{old['scenario']}/{old['policy']}/hedge_monotonicity",
            passed=rows[0]['price']<=rows[1]['price']<=rows[2]['price']))
        if old['scenario']=='Base':
            checks.append(dict(check=f"Base/{old['policy']}/unchanged",
                passed=abs(old['price']-price)<1e-10))
        final.append(changed)
    corrected_sensitivity_files=[]
    for source in ('candidate_maintenance_mapping_sensitivity.csv','candidate_maturity_factor_sensitivity.csv',
                   'candidate_financing_rate_sensitivity.csv','normalized_sigma_same_fcf_sensitivity.csv'):
        output='qa10_'+source
        corrected=[correct_price_row(x) for x in read_numeric_csv(source)]
        q.write_csv(output,corrected)
        corrected_sensitivity_files.append(dict(source=source,output=output,rows=len(corrected)))
    independent=json.loads((ROOT/'basis/independent_dcf_control.json').read_text())
    dcfs=[]
    selected_by_key={(x['scenario'],x['policy']):x for x in final if x['scenario']!='Bear'}
    for group in ('central','range_control','reinvestment_contrast'):
        for old in independent[group]:
            selected=selected_by_key[old['scenario'],old['policy']]
            net_debt=old.get('net_debt_2031',selected['net_debt'])
            shares=old.get('shares_2031',selected['shares'])
            nominal_equity=old['enterprise_value_2031']-net_debt
            p=price_with_claims(nominal_equity,shares,q.CFG,0)
            corrected_dcf=dict(old,group=group,old_qa08_price_2031=old['price_2031'],price_2031=p,
                selected_hedge_coverage_fraction=0,net_debt_2031=net_debt,shares_2031=shares,
                terminal_convertible_intrinsic_net_claim=note_premium(p),
                dated_return=(p/q.CFG['metadata']['reference_price'])**(1/q.YEARS)-1,
                entry_ceiling_15=p/(1.15)**q.YEARS,
                equity_before_legacy_options_after_note_option=nominal_equity-note_premium(p),
                source_for_multiple_selection=False)
            for r in (.10,.12,.15,.20):
                corrected_dcf[f'entry_ceiling_{round(r*100)}']=p/(1+r)**q.YEARS
            dcfs.append(corrected_dcf)
    q.write_csv('qa10_independent_dcf_controls.csv',dcfs)
    # Stock-settlement pricing affects future share count, not operating cash.
    award_rows=[]
    for name, levels in [('Base',(7.5,15,22.5)),('Bull',(15,25,35))]:
        chosen=next(x for x in final if x['scenario']==name and x['policy']=='net_stock_settlement')
        for issue_price in levels:
            cfg=copy.deepcopy(q.CFG)
            cfg['scenarios'][name]['stock_settlement_price']=issue_price
            run=q.model.run_capital(cfg,name,'net_stock_settlement')
            raw=q.normalized_price(run,chosen['multiple'],'award_issuance_price_only')
            corrected=controls_for(raw,cfg,0)
            award_rows.append(dict(scenario=name,policy='net_stock_settlement',
                award_issue_price_assumption=issue_price,ordinary_shares_2031=raw['shares'],
                enterprise_value=raw['enterprise_value'],net_debt=raw['net_debt'],
                price_2031=corrected['price'],cagr_exact_dates=corrected['cagr_exact_dates'],
                entry_15_exact_dates=corrected['price']/(1.15)**q.YEARS,
                source='Same fixed operating path; new awards issued at explicit fixed assumed price',
                endogenous_share_price_model=False,hedge_coverage_fraction=0))
    assert all(x['passed'] for x in checks), checks
    q.write_csv('convertible2032_intrinsic_sensitivity.csv',controls)
    q.write_csv('final_candidate_complete_scenarios.csv',final)
    q.write_csv('future_award_issue_price_sensitivity.csv',award_rows)
    q.write_json('qa10_convertible_validation.json',dict(status='CALCULATIONS_PASS_NOT_GATE_APPROVAL',checks=checks))
    q.write_json('convertible2032_source_and_policy.json',dict(
        company_id='Hims & Hers Health, Inc.; CIK0001773751',ticker='HIMS',as_of_date='2026-12-06',
        review_date='2026-12-07',currency='USD',units='USD millions; shares millions',
        source_url='https://www.sec.gov/Archives/edgar/data/1773751/000177375126000246/hims-20260930.htm',
        locator='Note13 — 2032 Convertible Notes and 2032 Capped Calls, printed pp26–28',
        local_text_source='hims_review/sources/q3_2026.txt',
        contractual_facts=dict(face_usdm=FACE,maturity='2032-06-01',coupon=0,
            conversion_shares_per_1000usd=CONVERSION_RATE,underlying_shares_m=UNDERLYING_M,
            reported_conversion_price=29.53,effective_conversion_price_from_rate=NOTE_STRIKE,
            hedge_strike_reported=HEDGE_STRIKE_REPORTED,hedge_cap_reported=HEDGE_CAP,
            early_conversion='Before2032-03-01 conditional on specified triggers; price trigger130% for20of30tradingdays in prior quarter is not verified for2031',
            settlement='Cash, shares or combination at issuer election; no actual conversion assumed'),
        selected_policy='Charge nominal once and intrinsic conversion premium; no hedge credit. Hedge0/50/100% are bounded sensitivities, not probabilities.',
        limitations=['Before maturity, intrinsic premium omits option time value and credit/debt fair-value effects.',
            'No forecast of conversion trigger occurrence, actual settlement timing, extraordinary adjustments, counterparty performance or option volatility.',
            'Hedge uses reported rounded strike29.53; note uses exact disclosed conversion rate. Small full-hedge rounding surplus is retained transparently.',
            'Hedge premium already paid before opening balance is not paid again.',
            '2030 note is paid once in existing ledger; it is not also converted here.'],
        approval_status='PENDING_INDEPENDENT_AUDITOR'))
    result=dict(selected_rows=[x for x in final if x['policy']=='net_stock_settlement'],
        convertible_controls=controls,award_issuance_controls=award_rows,checks_passed=len(checks),
        sensitivity_outputs=corrected_sensitivity_files,
        independent_dcf_central=[x for x in dcfs if x['group']=='central'],
        independent_dcf_reinvestment=[x for x in dcfs if x['group']=='reinvestment_contrast'])
    q.write_json('qa10_summary.json',result)
    print(json.dumps({'checks_passed':len(checks),'selected':[{k:x.get(k) for k in ('scenario','price','cagr_exact_dates','entry_15_exact_dates','terminal_convertible_intrinsic_net_claim','price_with_full_hedge_intrinsic')} for x in final if x['policy']=='net_stock_settlement']},indent=2))


if __name__=='__main__':
    main()
