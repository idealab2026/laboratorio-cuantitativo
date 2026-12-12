"""HIMS QA11: finite mixed-funded downside; assumptions, not funding commitments.

Run python build_continuity.py. No network; no remote writes; standard library.
All amounts USD millions, shares millions, prices USD. QA10 basis is immutable.
"""
from __future__ import annotations

import calendar
import copy
import csv
import hashlib
import json
import math
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'basis'))
import qa10_model as legacy

INPUT = json.loads((ROOT / 'continuity_inputs.json').read_text())
BASE = json.loads((ROOT / 'basis/model_inputs.json').read_text())
STATS = json.loads((ROOT / 'basis/normalized_historical_statistics.json').read_text())
YEARS = (date(2031, 12, 31) - date.fromisoformat(INPUT['metadata']['reference_date'])).days / 365.25
FACE32, RATE32 = 402.5, 33.8590
NOTE_UNITS = FACE32 / 1000 * RATE32


def write_json(name, data):
    (ROOT / name).write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False) + '\n')


def write_csv(name, rows):
    if not rows:
        return
    keys = list(dict.fromkeys(k for row in rows for k in row))
    with (ROOT / name).open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=keys, lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def price_claims(equity, shares):
    """QA10 nominal already deducted; options/intrinsic premium counted once."""
    if equity <= 0:
        return 0.0
    def claim(p):
        options = sum(x['shares_m'] * max(0, p-x['strike']) for x in BASE['common']['existing_vested_options'])
        note = max(0, NOTE_UNITS*p - FACE32)
        return shares*p + options + note
    lo, hi = 0.0, max(1.0, 2*equity/shares)
    while claim(hi) < equity:
        hi *= 2
    for _ in range(160):
        mid = (lo+hi)/2
        if claim(mid) > equity:
            hi = mid
        else:
            lo = mid
    return (lo+hi)/2


def configured_operating(p):
    cfg = copy.deepcopy(BASE)
    s = cfg['scenarios']['Bear']
    o = p['operating']
    for key in ('revenue_2026', 'growth', 'cash_capex_pct', 'sbc_pct', 'capitalized_sbc_pct', 'wc_on_incremental_revenue'):
        s[key] = copy.deepcopy(o[key])
    s['ebit_margin'] = o['ebit_margin_before_incremental_adjustment_cost'][:]
    cfg['common']['maintenance_revenue_pct'] = o['maintenance_revenue_pct']
    path = legacy.operating_path(cfg, 'Bear')
    # Additional adjustment expense is included in GAAP operating cost and cash
    # exactly once; it is not the existing legal provision paid in the ledger.
    for i, y in enumerate(range(2027, 2032)):
        r = path[y]
        r['ebit_before_incremental_adjustment_cost'] = r['ebit']
        charge = o['incremental_adjustment_cash_expense'][i]
        r['incremental_adjustment_expense'] = charge
        r['ebit'] -= charge
        r['ebit_margin'] = r['ebit']/r['revenue']
        r['operating_tax'] = max(r['ebit'], 0)*cfg['common']['tax_rate']
        r['cash_fcf_before_comp'] = r['ebit']-r['operating_tax']+r['da']+r['sbc_expensed']-r['cash_capex']-r['delta_wc']
        r['economic_fcff'] = r['cash_fcf_before_comp']-r['comp_budget']
        r['maintenance_fcff'] = r['economic_fcff']+r['growth_capex']
    return cfg, path


def continuation(p, *, unlimited=False):
    cfg, ops = configured_operating(p)
    c, old = p['capital'], cfg['scenarios']['Bear']
    cash, debt = cfg['opening']['liquidity'], cfg['opening']['convertible_2030_face']+FACE32
    shares = cfg['metadata']['balance_shares']
    initial_shares = shares
    rescue_limit = float('inf') if unlimited else initial_shares*c['max_rescue_shares_fraction_opening']
    market = c['market_price_assumption']
    placement = market*(1-c['placement_discount'])
    fee_rate = c['placement_fee']
    floor = c['cash_floor']
    euc_issued = rescue_issued = early_rescue = aggregated_rescue = 0.0
    gross_equity = equity_fees = euc_cash_saved = 0.0
    refinance_debt = refinance_draw = refinance_fees = 0.0
    first_equity = None
    rows, events = [], []
    failure = None
    obligations = copy.deepcopy(legacy.obligation_ledger(cfg))
    restricted_cash = 0.0
    if c.get('rcf_exit_collateral', 0):
        obligations.append(dict(date=c['rcf_exit_collateral_date'], key='RCF_EXIT_RESTRICTED_COLLATERAL',
                                amount=c['rcf_exit_collateral'], kind='restricted_cash'))
        # Stable date-only order retains the inherited same-day payment order.
        obligations.sort(key=lambda x: x['date'])
    for item in obligations:
        if item['key'].startswith('EUC_DEFERRED_'):
            item['amount'] *= c['euc_nominal_obligation_multiplier']
    q4_cash = (old['q4_adj_ebitda']-old['q4_paid_adjustments']-old['q4_cash_capex']-old['q4_cash_tax']
               +old['q4_net_cash_interest']+old['q4_lease_other']-old['q4_delta_wc'])
    q4_comp = old['q4_sbc']+old['q4_capitalized_sbc']
    for y in range(2026, 2032):
        market = c.get('market_prices_by_year', {}).get(str(y), c['market_price_assumption'])
        placement = market*(1-c['placement_discount'])
        for m in range(10 if y==2026 else 1, 13):
            last = f'{y}-{m:02d}-{calendar.monthrange(y,m)[1]:02d}'
            row = dict(date=last,year=y,month=m,opening_cash=cash,opening_debt=debt+refinance_debt,opening_shares=shares,
                       obligations_total=0.0,obligation_cash=0.0,principal_paid=0.0,euc_share_value=0.0,
                       euc_shares=0.0,rescue_shares=0.0,rescue_gross=0.0,rescue_fees=0.0,
                       compensation_shares=0.0,compensation_cash=0.0,operating_cash=0.0,
                       contractual_claim_paid=0.0,early_rescue_shares=0.0,acquisition_aggregated_rescue_shares=0.0,
                       refinance_gross=0.0,refinance_fee=0.0,
                       refinance_repaid=0.0,refinance_interest=0.0,
                       market_price_assumption=market,placement_price=placement,restricted_cash_placed=0.0)

            def fund(day, amount_needed, reason, reserved_euc_shares=0.0):
                nonlocal cash,shares,rescue_issued,early_rescue,aggregated_rescue,gross_equity,equity_fees,first_equity,failure
                net = max(0.0, amount_needed)
                if net < 1e-9:
                    return True
                gross = net/(1-fee_rate)
                units = gross/placement
                budget_capacity = rescue_limit-rescue_issued
                # All early raises are conservatively aggregated with EUC.
                # This40m allowance is a conditional budget, not the verified
                # legal19.9% capacity (exact pre-close/free capacity undisclosed).
                combined_capacity = float('inf')
                acquisition_linked = (day <= c['early_rescue_issuance_aggregation_end'] or
                                      any(reason.startswith(prefix) for prefix in c['acquisition_linked_rescue_reason_prefixes']))
                if acquisition_linked:
                    combined_capacity = c['acquisition_aggregate_share_cap_assumption_m']-euc_issued-aggregated_rescue-reserved_euc_shares
                capacity = min(budget_capacity,combined_capacity)
                if units > capacity + 1e-9:
                    failure = dict(date=day,reason=reason,net_cash_needed=net,gross_equity_needed=gross,
                                   shares_needed=units,rescue_shares_available=max(0,budget_capacity),
                                   acquisition_aggregated_shares_available=(None if math.isinf(combined_capacity) else max(0,combined_capacity)),
                                   status='UNFUNDED_PATH_NOT_AUTOMATIC_ZERO',cash_before=cash)
                    return False
                fee = gross*fee_rate
                cash += gross-fee
                shares += units
                rescue_issued += units
                gross_equity += gross
                equity_fees += fee
                row['rescue_shares'] += units
                row['rescue_gross'] += gross
                row['rescue_fees'] += fee
                if day <= c['early_rescue_issuance_aggregation_end']:
                    early_rescue += units
                    row['early_rescue_shares'] += units
                if acquisition_linked:
                    aggregated_rescue += units
                    row['acquisition_aggregated_rescue_shares'] += units
                first_equity = first_equity or day
                events.append(dict(date=day,event='CONDITIONAL_EXTERNAL_EQUITY',reason=reason,market_price_assumption=market,
                                   placement_price=placement,gross=gross,fees=fee,net=net,shares=units,
                                   shares_issued_total=rescue_issued,acquisition_aggregated=acquisition_linked,committed=False))
                return True

            for item in [v for v in obligations if v['date'].startswith(f'{y}-{m:02d}')]:
                paid = item['amount']
                delivered = 0.0
                if item['key']=='CONVERTIBLE_2030_PRINCIPAL' and c.get('refinance_fraction_2030',0):
                    # Most recent complete fiscal year at May2030; no future
                    # full-year2030 earnings used to support a May loan.
                    funding_year = c['refinance_capacity_fiscal_year']
                    funding_op = ops[funding_year]
                    ebitda_without_sbc = funding_op['ebit']+funding_op['da']
                    ebitda_proxy = ebitda_without_sbc+funding_op['sbc_expensed']
                    gross_capacity=max(0,c['refinance_gross_ebitda_limit']*ebitda_proxy-FACE32)
                    draw=min(item['amount']*c['refinance_fraction_2030'],gross_capacity)
                    fee=draw*c['refinance_fee']
                    cash+=draw-fee;refinance_debt+=draw;refinance_draw+=draw;refinance_fees+=fee
                    row['refinance_gross']+=draw;row['refinance_fee']+=fee
                    events.append(dict(date=item['date'],event='CONDITIONAL_2030_PARTIAL_REFINANCE',gross=draw,fees=fee,
                                       net=draw-fee,capacity_fiscal_year=funding_year,
                                       ebitda_proxy=ebitda_proxy,ebitda_without_sbc=ebitda_without_sbc,
                                       gross_leverage_post_redemption=(FACE32+draw)/ebitda_proxy,
                                       ebitda_interest_coverage=ebitda_proxy/(draw*c['refinance_rate']) if draw else None,
                                       ebitda_without_sbc_interest_coverage=ebitda_without_sbc/(draw*c['refinance_rate']) if draw else None,
                                       ebit_interest_coverage=funding_op['ebit']/(draw*c['refinance_rate']) if draw else None,
                                       rate=c['refinance_rate'],maturity=c['refinance_maturity'],committed=False,
                                       interpretation='Analystgrossleveragecapacity;notcontractualcovenantcertificate'))
                if item['key'].startswith('EUC_DEFERRED_'):
                    requested = paid*c['euc_eligible_fraction']/market
                    delivered = min(requested,max(0,c['euc_free_share_capacity_m']-euc_issued),
                                    max(0,c['acquisition_aggregate_share_cap_assumption_m']-euc_issued-aggregated_rescue))
                    paid -= delivered*market
                # Complete the financing check before paying any cash.
                if not fund(item['date'],floor+paid-cash,item['key'],delivered):
                    break
                cash -= paid
                shares += delivered
                euc_issued += delivered
                euc_cash_saved += delivered*market
                row['obligations_total'] += item['amount']
                row['euc_shares'] += delivered
                row['euc_share_value'] += delivered*market
                row['contractual_claim_paid'] += item['amount']
                if item['kind']=='principal':
                    debt -= item['amount']
                    row['principal_paid'] += paid
                else:
                    row['obligation_cash'] += paid
                    if item['kind']=='restricted_cash':
                        restricted_cash += paid
                        row['restricted_cash_placed'] += paid
                events.append(dict(date=item['date'],event=item['key'],kind=item['kind'],claim_amount=item['amount'],
                                   cash_paid=paid,equity_value=delivered*market,shares=delivered,cash_after=cash))
            if failure:
                break
            if y==2026:
                pre = q4_cash/3
                comp = q4_comp/3
                interest = finance_tax = 0.0
            else:
                op = ops[y]
                pre,comp = op['cash_fcf_before_comp']/12,op['comp_budget']/12
                interest = cash*c['cash_yield']/12-refinance_debt*c.get('refinance_rate',0)/12
                finance_tax = max(op['ebit']/12+interest,0)*cfg['common']['tax_rate']-op['operating_tax']/12
            comp_cash = comp*c['net_settlement_withholding_fraction']
            units = (comp-comp_cash)/market
            flow = pre-comp_cash+interest-finance_tax
            if not fund(last,floor-cash-flow,'MONTHLY_OPERATING_BUDGET'):
                break
            cash += flow
            shares += units
            paid_refinance=min(refinance_debt,max(0,cash-floor))
            refinance_debt-=paid_refinance;cash-=paid_refinance
            row['refinance_repaid']=paid_refinance
            row['refinance_interest']=(refinance_debt+paid_refinance)*c.get('refinance_rate',0)/12
            row.update(cash_fcf_before_comp=pre,compensation_budget=comp,compensation_cash=comp_cash,
                       compensation_shares=units,net_cash_interest=interest,financing_tax_change=finance_tax,
                       operating_cash=flow,closing_cash=cash,closing_debt=debt+refinance_debt,closing_shares=shares,
                       cumulative_euc_shares=euc_issued,cumulative_rescue_shares=rescue_issued,
                       cumulative_early_rescue_shares=early_rescue,cumulative_acquisition_aggregated_rescue_shares=aggregated_rescue)
            calculated = row['opening_cash']+flow-row['obligation_cash']-row['principal_paid']+row['rescue_gross']-row['rescue_fees']+row['refinance_gross']-row['refinance_fee']-paid_refinance
            assert abs(calculated-cash)<1e-7
            assert abs(row['opening_shares']+row['euc_shares']+row['rescue_shares']+units-shares)<1e-7
            assert abs(row['opening_debt']-row['principal_paid']+row['refinance_gross']-paid_refinance-debt-refinance_debt)<1e-7
            assert cash>=floor-1e-7
            assert euc_issued <= c['euc_free_share_capacity_m']+1e-7
            assert euc_issued+aggregated_rescue <= c['acquisition_aggregate_share_cap_assumption_m']+1e-7
            rows.append(row)
        if failure:
            break
    summary = dict(status='UNFUNDED_PATH_NOT_AUTOMATIC_ZERO' if failure else 'CONDITIONAL_CONTINUATION',
                   first_external_equity=first_equity,external_equity_gross=gross_equity,external_equity_fees=equity_fees,
                   external_equity_net=gross_equity-equity_fees,rescue_shares=rescue_issued,
                   rescue_share_budget=None if unlimited else rescue_limit,euc_shares=euc_issued,euc_cash_saved=euc_cash_saved,
                   early_rescue_shares=early_rescue,acquisition_aggregated_rescue_shares=aggregated_rescue,
                   acquisition_aggregated_total_shares=euc_issued+aggregated_rescue,
                   market_price_assumption=c['market_price_assumption'],
                   market_prices_by_year=c.get('market_prices_by_year', {}),
                   placement_price=c['market_price_assumption']*(1-c['placement_discount']),
                   opening_shares=initial_shares,ordinary_shares=shares,cash=cash,debt=debt+refinance_debt,
                   refinance_draw=refinance_draw,refinance_fees=refinance_fees,refinance_debt=refinance_debt,
                   restricted_cash=restricted_cash,
                   future_funding_committed=False,failure=failure,completed_months=len(rows))
    if not failure:
        assert len(rows)==63
        assert abs(sum(v['principal_paid'] for v in rows)-1000)<1e-8
        assert abs(debt-FACE32)<1e-8
        excess = max(0,cash-floor)
        summary.update(cash_excess=excess,net_debt=debt+refinance_debt-excess,
                       compensation_shares=sum(r['compensation_shares'] for r in rows),
                       total_share_increase=shares-initial_shares,
                       cumulative_share_count_growth=shares/initial_shares-1,
                       ownership_dilution=1-initial_shares/shares,
                       source_of_cash='Operations,openingliquidity,finiteconditionalexternalEquity andcapped2030refinancing;noRPAor2028revolverplug')
    return dict(summary=summary,operating=list(ops.values()),months=rows,events=events,obligations=obligations)


def valuation(run,p):
    s=run['summary']
    if s['failure']:
        return dict(status=s['status'],price=None,cagr=None,reason=s['failure'])
    op=run['operating'][-1]
    flow,total = op['maintenance_fcff'],op['economic_fcff']
    if flow<=0 or total<=0:
        return dict(status='NONPOSITIVE_FLOW_NOT_VALUED_BY_MULTIPLE',price=None,cagr=None)
    ratio=total/flow
    anchor=STATS['mu_minus_sigma']
    multiple=anchor*p['valuation']['maturity_factor']*ratio
    ev=flow*multiple
    equity=ev-s['net_debt']
    price=price_claims(equity,s['ordinary_shares'])
    result=dict(status='CONDITIONAL_VALUATION',price=price,cagr=(price/p['metadata']['reference_price'])**(1/YEARS)-1,
                exact_years=YEARS,fcf_idc=flow,economic_fcff=total,anchor=anchor,maturity_factor=p['valuation']['maturity_factor'],
                cash_realization=ratio,multiple=multiple,enterprise_value=ev,net_debt=s['net_debt'],
                equity_before_legacy_and_note_options=equity,ordinary_shares=s['ordinary_shares'],
                remaining_note_nominal=FACE32,note_intrinsic_premium=max(0,NOTE_UNITS*price-FACE32),
                legacy_option_intrinsic=sum(x['shares_m']*max(0,price-x['strike']) for x in BASE['common']['existing_vested_options']),
                multiple_distance_from_history_sigma=(multiple-STATS['mean'])/STATS['sigma_sample'],
                multiple_deviation_from_history_median=multiple/STATS['median']-1,
                probabilities=None)
    for rate in (.10,.12,.15,.20):
        result[f'price_for_{round(rate*100)}']=price/(1+rate)**YEARS
    assert abs(price*s['ordinary_shares']+result['note_intrinsic_premium']+result['legacy_option_intrinsic']-max(equity,0))<1e-7
    return result


def dcf_controls(run,p):
    """Independent2031DCF: explicit2032-2037, finite acquired amortization.

    Preserve2031EBITA margin, growth2%, PPE D&A2.6%, cashCapEx3.5%,
    capitalizedSBC0.3%, incrementalWC15%. Not used to select IDC multiple.
    The disclosed2031+ amortization aggregate123.808 is exhausted exactly;
    no perpetual addback of acquired intangibles. Future SBC cost stays in EBIT.
    """
    if run['summary']['failure']:
        return []
    out=[]
    last=run['operating'][-1]
    terminal_ebita_margin=(last['ebit']+BASE['common']['existing_intangible_amortization'][-1])/last['revenue']
    for rate in p['valuation']['dcf_control']['wacc_grid']:
        for growth in p['valuation']['dcf_control']['growth_grid']:
            revenue=last['revenue']
            remainder=123.808-BASE['common']['existing_intangible_amortization'][-1]
            flows=[]
            pv=0.0
            for y in range(2032,2038):
                prior=revenue;revenue*=1+growth
                amort=min(20.0,max(0,remainder));remainder-=amort
                ebit=revenue*terminal_ebita_margin-amort
                nopat=ebit-max(ebit,0)*BASE['common']['tax_rate']
                ppe_da=revenue*BASE['common']['ppe_da_revenue_pct'][-1]
                capex=revenue*p['operating']['cash_capex_pct'][-1]
                cap_sbc=revenue*p['operating']['capitalized_sbc_pct'][-1]
                wc=(revenue-prior)*p['operating']['wc_on_incremental_revenue']
                fcf=nopat+ppe_da+amort-capex-cap_sbc-wc
                pv+=fcf/(1+rate)**(y-2031)
                flows.append(dict(year=y,revenue=revenue,ebit=ebit,nopat=nopat,ppe_da=ppe_da,
                                  acquired_amortization=amort,cash_capex=capex,capitalized_sbc=cap_sbc,delta_wc=wc,fcff=fcf))
            assert abs(remainder)<1e-8
            next_revenue=revenue*(1+growth)
            next_nopat=next_revenue*terminal_ebita_margin*(1-BASE['common']['tax_rate'])
            terminal_fcf=(next_nopat+next_revenue*BASE['common']['ppe_da_revenue_pct'][-1]
                          -next_revenue*(p['operating']['cash_capex_pct'][-1]+p['operating']['capitalized_sbc_pct'][-1])
                          -(next_revenue-revenue)*p['operating']['wc_on_incremental_revenue'])
            tv=terminal_fcf/(rate-growth)
            ev=pv+tv/(1+rate)**6
            equity=ev-run['summary']['net_debt']
            price=price_claims(equity,run['summary']['ordinary_shares'])
            out.append(dict(wacc=rate,growth=growth,steady_ebita_margin=terminal_ebita_margin,
                            explicit_fcff_pv=pv,terminal_pv=tv/(1+rate)**6,
                            enterprise_value=ev,net_debt=run['summary']['net_debt'],price=price,
                            cagr=(price/p['metadata']['reference_price'])**(1/YEARS)-1,
                            terminal_fcff=terminal_fcf,terminal_reinvestment=next_nopat-terminal_fcf,
                            implied_steady_incremental_roic=(growth/(1-terminal_fcf/next_nopat) if next_nopat else None),
                            central=(rate==p['valuation']['dcf_control']['wacc'] and growth==p['valuation']['dcf_control']['growth']),flows=flows))
    return out


def sensitivity_set():
    cases=[]
    def put(label, category, mutate):
        p=copy.deepcopy(INPUT);mutate(p);cases.append((label,category,p))
    for v in INPUT['sensitivities']['market_prices']:
        put(f'JOINT_MARKET_{v}','market_price',lambda p,v=v:p['capital'].update(market_price_assumption=v))
    for label, path in INPUT['sensitivities']['annual_market_price_paths'].items():
        put(label,'declining_market_price',lambda p,path=path:p['capital'].update(market_prices_by_year=path))
    for v in INPUT['sensitivities']['rescue_share_budgets']:
        put(f'RESCUE_BUDGET_{v}','equity_budget',lambda p,v=v:p['capital'].update(max_rescue_shares_fraction_opening=v))
    for v in INPUT['sensitivities']['euc_eligible_fractions']:
        put(f'EUC_ELIGIBLE_{v}','vendor_eligibility',lambda p,v=v:p['capital'].update(euc_eligible_fraction=v))
    for v in INPUT['sensitivities']['euc_free_share_capacities_m']:
        put(f'EUC_CAP_{v}','vendor_capacity',lambda p,v=v:p['capital'].update(euc_free_share_capacity_m=v))
    for v in INPUT['sensitivities']['maturity_factors']:
        put(f'MATURITY_{v}','multiple_only',lambda p,v=v:p['valuation'].update(maturity_factor=v))
    for v in INPUT['sensitivities']['terminal_margin_changes_pp']:
        def margin(p,v=v):
            p['operating']['ebit_margin_before_incremental_adjustment_cost'][-1]+=v/100
        put(f'TERMINAL_MARGIN_DELTA_{v}','margin_terminal',margin)
    for v in INPUT['sensitivities']['euc_obligation_multipliers']:
        put(f'EUC_OBLIGATION_{v}','payment_amount',lambda p,v=v:p['capital'].update(euc_nominal_obligation_multiplier=v))
    for v in INPUT['sensitivities']['maintenance_pct']:
        put(f'MAINTENANCE_{v}','maintenance',lambda p,v=v:p['operating'].update(maintenance_revenue_pct=v))
    for v in INPUT['sensitivities']['operating_adjustment_cost_multiplier']:
        put(f'ADJUSTMENT_COST_{v}','execution_cost',lambda p,v=v:p['operating'].update(incremental_adjustment_cash_expense=[x*v for x in INPUT['operating']['incremental_adjustment_cash_expense']]))
    for v in INPUT['sensitivities']['refinance_fractions']:
        put(f'REFINANCE_FRACTION_{v}','refinance_capacity',lambda p,v=v:p['capital'].update(refinance_fraction_2030=v))
    for v in INPUT['sensitivities']['refinance_rates']:
        put(f'REFINANCE_RATE_{v}','refinance_cost',lambda p,v=v:p['capital'].update(refinance_rate=v))
    put('RCF_EXIT_COLLATERAL_14.42','existing_rcf_exit',lambda p:p['capital'].update(rcf_exit_collateral=14.42))
    put('NO_EXTERNAL_EQUITY','funding_absence',lambda p:p['capital'].update(max_rescue_shares_fraction_opening=0))
    put('NO_SELLER_OR_EXTERNAL_EQUITY','funding_absence',lambda p:p['capital'].update(max_rescue_shares_fraction_opening=0,euc_eligible_fraction=0))
    return cases


def main():
    run=continuation(INPUT)
    val=valuation(run,INPUT)
    unrestricted=continuation(INPUT,unlimited=True)
    comparisons=[]
    for label,category,p in sensitivity_set():
        r=continuation(p);v=valuation(r,p);s=r['summary']
        comparisons.append(dict(label=label,category=category,status=s['status'],price=v['price'],cagr=v['cagr'],
                                external_equity_gross=s['external_equity_gross'],rescue_shares=s['rescue_shares'],
                                euc_shares=s['euc_shares'],shares=s['ordinary_shares'],cash=s['cash'],debt=s['debt'],refinance_draw=s['refinance_draw'],
                                fail_date=s['failure']['date'] if s['failure'] else None,
                                fail_reason=s['failure']['reason'] if s['failure'] else None,
                                market_price=p['capital']['market_price_assumption'],
                                market_prices_by_year=json.dumps(p['capital'].get('market_prices_by_year',{}),sort_keys=True),
                                maturity_factor=p['valuation']['maturity_factor']))
    annual=[]
    for year in range(2026,2032):
        rows=[r for r in run['months'] if r['year']==year]
        if not rows:continue
        annual.append(dict(year=year,opening_cash=rows[0]['opening_cash'],closing_cash=rows[-1]['closing_cash'],
                           opening_shares=rows[0]['opening_shares'],closing_shares=rows[-1]['closing_shares'],
                           closing_debt=rows[-1]['closing_debt'],**{k:sum(r[k] for r in rows) for k in
                           ['obligation_cash','principal_paid','rescue_gross','rescue_fees','rescue_shares','euc_shares','euc_share_value',
                            'compensation_shares','compensation_cash','operating_cash','net_cash_interest','financing_tax_change',
                            'refinance_gross','refinance_fee','refinance_repaid','refinance_interest',
                            'acquisition_aggregated_rescue_shares','restricted_cash_placed']}))
    # Original Base and Bull rows are read, never repriced by this correction.
    with (ROOT/'basis/final_candidate_complete_scenarios.csv').open() as f:
        baseline=list(csv.DictReader(f))
    preserved=[r for r in baseline if r['scenario'] in ('Base','Bull') and r['policy']=='net_stock_settlement']
    stress=json.loads((ROOT/'basis/bear_unfunded_residual.json').read_text())
    dcfs=dcf_controls(run,INPUT)
    results=dict(metadata=INPUT['metadata'],inputs_sha256=hashlib.sha256((ROOT/'continuity_inputs.json').read_bytes()).hexdigest(),
                 continuation=run,valuation=val,uncapped_rescue_diagnostic=unrestricted['summary'],
                 dcf_controls=dcfs,sensitivities=comparisons,preserved_baseline_rows=preserved,
                 legacy_restructuring_stress=stress,
                 gate_status='ANALYST_CANDIDATE_REQUIRES_INDEPENDENT_G03_G04_G05',self_approved=False)
    write_json('continuity_results.json',results)
    write_csv('operating_path.csv',run['operating'])
    write_csv('monthly_capital_ledger.csv',run['months'])
    write_csv('financing_and_payment_events.csv',run['events'])
    write_csv('annual_capital_bridge.csv',annual)
    write_csv('sensitivity_results.csv',comparisons)
    write_csv('dcf_controls.csv',[{k:v for k,v in x.items() if k!='flows'} for x in dcfs])
    if dcfs:write_csv('dcf_explicit_central.csv',next(x['flows'] for x in dcfs if x['central']))
    write_json('preserved_base_bull.json',preserved)
    print(json.dumps(dict(summary=run['summary'],valuation=val,central_dcf=next(({k:v for k,v in x.items() if k!='flows'} for x in dcfs if x['central']),None),
                          failed_sensitivities=[r for r in comparisons if r['status']!='CONDITIONAL_CONTINUATION']),indent=2))


if __name__=='__main__':
    main()
