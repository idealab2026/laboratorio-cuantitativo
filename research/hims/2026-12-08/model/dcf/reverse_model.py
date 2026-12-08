"""HIMS QA08: terminal economic value and reverse operating requirements.

Run python reverse_model.py; Python standard library only. All money USD m.
Copied QA07 basis is immutable. No network, canonical target or IDC multiple.
"""
from __future__ import annotations

import copy
import csv
import hashlib
import itertools
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / 'basis'))
import model
import dcf_fade

CFG = copy.deepcopy(model.INPUTS)
ENTRY_DATE = date.fromisoformat(CFG['metadata']['reference_price_date'])
EXIT_DATE = date(2031, 12, 31)
YEARS = (EXIT_DATE - ENTRY_DATE).days / 365.25
CENTRAL = {'asset_discount_rate': .12, 'steady_growth': .03, 'steady_incremental_roic': .16}
POLICIES = ('economic_neutralization', 'net_stock_settlement')
RETURNS = (.10, .12, .15, .20)
TARGET_RETURN = .15
TARGET_PRICE = CFG['metadata']['reference_price'] * (1 + TARGET_RETURN) ** YEARS


def value(cfg, name, policy, asset_discount_rate=.12, steady_growth=.03,
          steady_incremental_roic=.16):
    r, g, roic = asset_discount_rate, steady_growth, steady_incremental_roic
    if not (r > g >= 0 and roic > g):
        raise ValueError('Require r > g >= 0 and ROIC > g')
    result = model.run_capital(copy.deepcopy(cfg), name, policy)
    s = result['summary']
    fade = dcf_fade.fade_path(cfg, result, g, roic)
    base = dict(scenario=name, policy=policy, valuation_date=EXIT_DATE.isoformat(),
                reference_date=ENTRY_DATE.isoformat(), reference_price=cfg['metadata']['reference_price'],
                asset_discount_rate=r, steady_growth=g, steady_incremental_roic=roic,
                revenue_2031=s['revenue_2031'], revenue_cagr=s['revenue_cagr'],
                ebit_margin_2031=s['ebit_margin_2031'], ebit_2031=s['ebit_2031'],
                economic_fcff_2031=s['economic_fcff_2031'],
                new_debt_2031=s['new_debt_2031'], old_debt_2031=s['convertible_2032_face'],
                cash_2031=s['cash_2031'], net_debt_2031=s['net_debt_after_cash_floor'],
                shares_2031=s['shares_2031'], first_conditional_financing=s['first_conditional_financing'],
                peak_new_debt=s['peak_new_debt'],
                new_gross_draws_2027=sum(x['new_financing'] for x in result['months'] if x['year'] == 2027),
                terminal_fcff_positive=s['economic_fcff_2031'] > 0)
    if fade['status'] != 'CONDITIONAL_FADE_DCF':
        return {**base, 'status': fade['status'], 'enterprise_value_2031': None,
                'equity_2031': None, 'price_2031': None, 'dated_return': None,
                'implied_ev_fcff_2031': None, 'entry_ceiling_10': None,
                'entry_ceiling_12': None, 'entry_ceiling_15': None, 'entry_ceiling_20': None}
    flows = fade['years']
    pv_fade = sum(x['economic_fcff'] / (1 + r) ** (x['year'] - 2031) for x in flows)
    terminal2036 = fade['terminal_fcff_2037'] / (r - g)
    pv_terminal = terminal2036 / (1 + r) ** 5
    ev = pv_fade + pv_terminal
    equity = ev - s['net_debt_after_cash_floor']
    price = model.option_adjusted_price(equity, s['shares_2031'], cfg['common']['existing_vested_options'])
    out = {**base, 'status': 'CONDITIONAL_ECONOMIC_VALUE' if price is not None else 'NONPOSITIVE_EQUITY_NO_PRICE',
           'pv_fade_2032_2036_at_2031': pv_fade, 'pv_terminal_at_2031': pv_terminal,
           'terminal_value_share_of_enterprise': pv_terminal / ev,
           'enterprise_value_2031': ev, 'equity_2031': equity, 'price_2031': price,
           'dated_return': (price / cfg['metadata']['reference_price']) ** (1 / YEARS) - 1 if price else None,
           'implied_ev_fcff_2031': ev / s['economic_fcff_2031'],
           'terminal_fcff_2037': fade['terminal_fcff_2037'],
           'growth_2031': result['operating'][-1]['revenue_growth'],
           'reinvestratio_2031': fade['net_reinvestment_nopat_ratio_2031'],
           'reinvestratio_2036': g / roic}
    for k in RETURNS:
        out[f'entry_ceiling_{round(k*100)}'] = price / (1 + k) ** YEARS if price else None
    return out


def margin_cfg(name, endpoint, timing):
    cfg = copy.deepcopy(CFG)
    old = cfg['scenarios'][name]['ebit_margin']
    delta = endpoint - old[-1]
    if timing == 'gradual':
        weights = [.2, .4, .6, .8, 1]
    elif timing == '2031_only':
        weights = [0, 0, 0, 0, 1]
    else:
        raise ValueError(timing)
    cfg['scenarios'][name]['ebit_margin'] = [x + delta * w for x, w in zip(old, weights)]
    return cfg


def growth_cfg(extra):
    cfg = copy.deepcopy(CFG)
    old = cfg['scenarios']['Base']['growth']
    # Keep terminal growth at 10%; extra growth cannot inflate terminal duration.
    cfg['scenarios']['Base']['growth'] = [x + (extra if i < 4 else 0) for i, x in enumerate(old)]
    return cfg


def reinvestment_constrained_value(cfg, name, policy, asset_discount_rate=.12,
                                   steady_growth=.03, steady_incremental_roic=.16):
    """Finite contrast: fixed incremental return and one-year investment lag.

    Keep the inherited revenue-growth fade, but require investment in t to
    produce NOPAT growth in t+1. Any 2031 investment shortfall is actual extra
    cash CapEx in the capital model, financed once before the 2031 valuation.
    """
    r,g,roic=asset_discount_rate,steady_growth,steady_incremental_roic
    if not (r>g>=0 and roic>g):
        raise ValueError('Require r > g >= 0 and ROIC > g')
    original=model.run_capital(copy.deepcopy(cfg),name,policy)
    last=original['operating'][-1]
    nopat0=last['ebit']-last['operating_tax']
    if nopat0<=0:
        raise ValueError('Positive terminal NOPAT required; no fabricated Bear recovery')
    growths=[last['revenue_growth']+i/5*(g-last['revenue_growth']) for i in range(1,6)]
    investment0=nopat0-last['economic_fcff']
    required0=nopat0*growths[0]/roic
    extra=max(0,required0-investment0)
    revised=copy.deepcopy(cfg)
    revised['scenarios'][name]['cash_capex_pct'][-1]+=extra/last['revenue']
    capital=model.run_capital(revised,name,policy)
    s=capital['summary']
    nopat=nopat0
    prior_investment=investment0+extra
    flows=[]
    for i,growth in enumerate(growths):
        old_nopat=nopat
        nopat*=1+growth
        next_growth=growths[i+1] if i<4 else g
        reinvestment=nopat*next_growth/roic
        fcff=nopat-reinvestment
        achieved=(nopat-old_nopat)/prior_investment if prior_investment>0 else None
        flows.append(dict(year=2032+i,growth=growth,nopat=nopat,
                          preceding_reinvestment=prior_investment,
                          implied_incremental_return=achieved,
                          next_year_growth=next_growth,net_reinvestment=reinvestment,
                          economic_fcff=fcff))
        prior_investment=reinvestment
    terminal_fcff=nopat*(1+g)*(1-g/roic)
    pv_fade=sum(x['economic_fcff']/(1+r)**(x['year']-2031) for x in flows)
    pv_terminal=terminal_fcff/(r-g)/(1+r)**5
    ev=pv_fade+pv_terminal
    equity=ev-s['net_debt_after_cash_floor']
    price=model.option_adjusted_price(equity,s['shares_2031'],cfg['common']['existing_vested_options'])
    out=dict(scenario=name,policy=policy,status='CONDITIONAL_ONE_YEAR_REINVESTMENT_LAG_CONTRAST',
             valuation_date=EXIT_DATE.isoformat(),reference_date=ENTRY_DATE.isoformat(),
             reference_price=cfg['metadata']['reference_price'],asset_discount_rate=r,
             steady_growth=g,steady_incremental_roic=roic,
             growth_2032=growths[0],nopat_2031=nopat0,
             inherited_net_reinvestment_2031=investment0,
             required_net_reinvestment_2031=required0,
             extra_cash_capex_2031=extra,
             cash_capex_pct_2031=revised['scenarios'][name]['cash_capex_pct'][-1],
             economic_fcff_2031=s['economic_fcff_2031'],
             enterprise_value_2031=ev,net_debt_2031=s['net_debt_after_cash_floor'],
             new_debt_2031=s['new_debt_2031'],old_debt_2031=s['convertible_2032_face'],
             shares_2031=s['shares_2031'],cash_2031=s['cash_2031'],
             equity_2031=equity,price_2031=price,
             dated_return=(price/cfg['metadata']['reference_price'])**(1/YEARS)-1 if price else None,
             entry_ceiling_15=price/1.15**YEARS if price else None,
             implied_ev_fcff_2031=ev/s['economic_fcff_2031'] if s['economic_fcff_2031']>0 else None,
             inherited_implied_incremental_return_2032=nopat0*growths[0]/investment0,
             annual_flows=flows,terminal_fcff_2037=terminal_fcff)
    return out


def required_equity(cfg, result):
    option_claim = sum(o['shares_m'] * max(0, TARGET_PRICE - o['strike'])
                       for o in cfg['common']['existing_vested_options'])
    return TARGET_PRICE * result['shares_2031'] + option_claim


def solve_parameter(build, name, policy, low, high, params, valuation=value):
    def evaluate(x):
        cfg = build(x)
        out = valuation(cfg, name, policy, **params)
        if out['equity_2031'] is None:
            return -1e12, out, cfg
        return out['equity_2031'] - required_equity(cfg, out), out, cfg
    fl, _, _ = evaluate(low)
    fh, _, _ = evaluate(high)
    if fl > 0 or fh < 0:
        return dict(status='NO_BRACKETED_SOLUTION', low=low, high=high,
                    equity_error_low=fl, equity_error_high=fh)
    for _ in range(60):
        mid = (low + high) / 2
        fm, out, cfg = evaluate(mid)
        if fm < 0:
            low = mid
        else:
            high = mid
    return dict(status='SOLVED_CONDITIONAL_THRESHOLD', required_parameter=mid,
                target_return=TARGET_RETURN, target_price_2031=TARGET_PRICE,
                equity_error=fm, price_error=out['price_2031'] - TARGET_PRICE,
                ebit_margin_path=cfg['scenarios'][name]['ebit_margin'],
                revenue_growth_path=cfg['scenarios'][name]['growth'], result=out)


def write_csv(name, rows):
    fields = list(dict.fromkeys(k for row in rows for k in row))
    with (ROOT / name).open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)


def main():
    basis_hashes = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in (ROOT / 'basis').iterdir() if p.is_file()}
    central = [value(CFG, n, p, **CENTRAL) for n, p in itertools.product(('Base', 'Bull'), POLICIES)]
    grid = [value(CFG, n, p, r, g, roic)
            for n, p, r, g, roic in itertools.product(('Base', 'Bull'), POLICIES,
                                                       (.10, .12, .14), (.02, .03, .04), (.10, .16, .25))]
    excluded = [value(CFG, 'Bear', p, **CENTRAL) for p in POLICIES]
    margin_roots = []
    # Central + one-axis economic sensitivities; no probability weighting.
    paramsets = [('illustration', CENTRAL)]
    for key, vals in [('asset_discount_rate', (.10, .14)),
                      ('steady_growth', (.02, .04)),
                      ('steady_incremental_roic', (.10, .25))]:
        for val in vals:
            paramsets.append((f'{key}_{val}', {**CENTRAL, key: val}))
    for tag, params in paramsets:
        for policy in POLICIES:
            for timing in ('gradual', '2031_only'):
                sol = solve_parameter(lambda m: margin_cfg('Base', m, timing), 'Base', policy, .04, .35, params)
                margin_roots.append(dict(test=tag, policy=policy, timing=timing, **params, **sol))
    growth_roots = []
    for policy in POLICIES:
        sol = solve_parameter(growth_cfg, 'Base', policy, 0, .60, CENTRAL)
        growth_roots.append(dict(policy=policy, method='extra_growth_2027_2030_terminal_unchanged', **sol))
    finance = []
    for name, policy, rate in itertools.product(('Base', 'Bull'), POLICIES, (.06, .08, .10, .12)):
        cfg = copy.deepcopy(CFG)
        cfg['common']['new_financing_rate'] = rate
        finance.append(dict(new_financing_rate=rate, **value(cfg, name, policy, **CENTRAL)))
    award_price = []
    for name, factor in itertools.product(('Base', 'Bull'), (2/3, 1, 4/3)):
        cfg = copy.deepcopy(CFG)
        cfg['scenarios'][name]['stock_settlement_price'] *= factor
        award_price.append(dict(assumed_award_price=cfg['scenarios'][name]['stock_settlement_price'],
                                **value(cfg, name, 'net_stock_settlement', **CENTRAL)))
    margin_stress = []
    for name, policy, shock in itertools.product(('Base', 'Bull'), POLICIES, (.01, .03)):
        cfg = copy.deepcopy(CFG)
        cfg['scenarios'][name]['ebit_margin'] = [m-shock for m in cfg['scenarios'][name]['ebit_margin']]
        margin_stress.append(dict(annual_ebit_margin_reduction=shock,
                                 shock_interpretation='Gross margin loss OR marketing cost increase; one cost shock, not two',
                                 **value(cfg,name,policy,**CENTRAL)))
    reinvestment_contrast=[reinvestment_constrained_value(CFG,n,p,**CENTRAL)
                          for n,p in itertools.product(('Base','Bull'),POLICIES)]
    constrained_margin=[]
    for policy in POLICIES:
        sol=solve_parameter(lambda m:margin_cfg('Base',m,'gradual'),'Base',policy,.04,.35,
                            CENTRAL,valuation=reinvestment_constrained_value)
        constrained_margin.append(dict(policy=policy,timing='gradual',**sol))

    checks = []
    def check(name, passed, detail=None):
        checks.append(dict(name=name, passed=bool(passed), detail=detail))
        assert passed, name
    check('explicit_date_return_uses_1853_days', (EXIT_DATE-ENTRY_DATE).days == 1853)
    check('no_bear_positive_terminal_from_negative_fcff', all(x['price_2031'] is None for x in excluded))
    for row in central:
        key = row['scenario'] + '/' + row['policy']
        price = row['price_2031']
        claims = price * row['shares_2031'] + sum(o['shares_m'] * max(0, price-o['strike']) for o in CFG['common']['existing_vested_options'])
        check(key+'/legacy_option_claim_conservation', abs(claims-row['equity_2031']) < 1e-7)
        check(key+'/entry15_rollforward_same_date', abs(row['entry_ceiling_15']*1.15**YEARS-price) < 1e-10)
        check(key+'/terminal_equity_bridge_only_net_debt', abs(row['enterprise_value_2031']-row['net_debt_2031']-row['equity_2031']) < 1e-9)
        check(key+'/retains_2032_principal', row['old_debt_2031'] == 402.5)
    check('all_margin_roots_solved_accurately', all(x['status']=='SOLVED_CONDITIONAL_THRESHOLD' and abs(x['price_error'])<1e-7 for x in margin_roots))
    check('all_growth_roots_solved_accurately', all(x['status']=='SOLVED_CONDITIONAL_THRESHOLD' and abs(x['price_error'])<1e-7 for x in growth_roots))
    check('constrained_margin_roots_solved_accurately',all(x['status']=='SOLVED_CONDITIONAL_THRESHOLD' and abs(x['price_error'])<1e-7 for x in constrained_margin))
    for row in reinvestment_contrast:
        key=row['scenario']+'/'+row['policy']
        check(key+'/transition_ROIC16_lag_identity',all(abs(x['implied_incremental_return']-.16)<1e-10 for x in row['annual_flows']))
        before=next(x for x in central if x['scenario']==row['scenario'] and x['policy']==row['policy'])
        check(key+'/extra2031_capex_paid_once_in_fcff',abs(before['economic_fcff_2031']-row['economic_fcff_2031']-row['extra_cash_capex_2031'])<1e-7)
        check(key+'/extra2031_capex_retains_legacy2032_debt',row['old_debt_2031']==before['old_debt_2031']==402.5)
    for p in POLICIES:
        pair={x['timing']:x for x in margin_roots if x['test']=='illustration' and x['policy']==p}
        check(p+'/later_profit_requires_higher_margin', pair['2031_only']['required_parameter']>pair['gradual']['required_parameter'])
        check(p+'/higher_asset_discount_lowers_value', next(x['price_2031'] for x in grid if x['scenario']=='Base' and x['policy']==p and x['asset_discount_rate']==.10 and x['steady_growth']==.03 and x['steady_incremental_roic']==.16)>next(x['price_2031'] for x in grid if x['scenario']=='Base' and x['policy']==p and x['asset_discount_rate']==.14 and x['steady_growth']==.03 and x['steady_incremental_roic']==.16))
    for r, g in itertools.product((.10,.12,.14),(.02,.03,.04)):
        factor=(1+g)*(1-g/r)/(r-g)
        check(f'steady_value_neutral_growth_when_ROIC_equals_discount_{r}_{g}',abs(factor-(1+g)/r)<1e-10)
    check('basis_unchanged', basis_hashes=={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'basis').iterdir() if p.is_file()})
    metadata = dict(status='RESEARCH_CONDITIONAL_NO_CANONICAL_MULTIPLE_OR_TARGET',
                    reference_date=ENTRY_DATE.isoformat(), terminal_date=EXIT_DATE.isoformat(),
                    years=YEARS, required_terminal_price_for15=TARGET_PRICE,
                    unit_money='USD_millions', unit_shares='millions', basis_sha256=basis_hashes,
                    selected_multiple=None, selected_price_target=None,
                    terminal_valuation='FCFF2032_2036_plus_perpetuity2037_based_on_growth_and_incremental_ROIC',
                    future_comp_policy='economic_compensation_cost_retained_after2031_for_both_policies',
                    entry_ceiling='terminal_share_value_discounted_by_investor_return_no_interim_dividends',
                    asset_discount_rates_are='Unselected hypotheses; not measured WACC',
                    cost_of_financing='Generic conditional debt, not committed funding',
                    canonical_IDC_rule='No DCF calibration or selection of IDC exit multiple')
    data=dict(metadata=metadata, central=central, terminal_grid=grid, excluded=excluded,
              margin_thresholds=margin_roots, growth_thresholds=growth_roots,
              financing_rate_sensitivity=finance, stock_award_price_sensitivity=award_price,
              margin_stress=margin_stress,reinvestment_contrast=reinvestment_contrast,
              constrained_margin_thresholds=constrained_margin)
    (ROOT/'reverse_results.json').write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
    (ROOT/'reverse_validation.json').write_text(json.dumps(dict(status='PASS_INTERNAL_NOT_FORMAL_GATE',checks=checks),indent=2)+'\n')
    write_csv('terminal_economic_grid.csv',grid)
    write_csv('central_scenarios.csv',central)
    write_csv('margin_thresholds.csv',[{k:v for k,v in x.items() if k!='result'}|{f'result_{k}':v for k,v in x.get('result',{}).items()} for x in margin_roots])
    write_csv('growth_thresholds.csv',[{k:v for k,v in x.items() if k!='result'}|{f'result_{k}':v for k,v in x.get('result',{}).items()} for x in growth_roots])
    write_csv('financing_rate_sensitivity.csv',finance)
    write_csv('stock_award_price_sensitivity.csv',award_price)
    write_csv('margin_stress.csv',margin_stress)
    write_csv('reinvestment_contrast.csv',[{k:v for k,v in x.items() if k!='annual_flows'} for x in reinvestment_contrast])
    write_csv('reinvestment_contrast_flows.csv',[dict(scenario=x['scenario'],policy=x['policy'],**y) for x in reinvestment_contrast for y in x['annual_flows']])
    print(json.dumps(dict(status='PASS',checks=len(checks),terminal_cases=len(grid),margin_thresholds=len(margin_roots),growth_thresholds=len(growth_roots),central=central),indent=2))


if __name__=='__main__':
    main()
