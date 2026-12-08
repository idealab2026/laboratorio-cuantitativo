"""Conditional HIMS DCF with a five-year operating/reinvestment transition.

Run with PYTHONDONTWRITEBYTECODE=1 python dcf_fade.py.
Read-only import of model.py; writes only dcf_fade* outputs in this folder.
All cash amounts are USD millions; shares are millions. No selected target.
"""
from __future__ import annotations

import copy
import csv
import hashlib
import json
from datetime import date
from pathlib import Path

import model


ROOT = Path(__file__).resolve().parent
AS_OF = date(2026, 12, 31)
FADE_YEARS = tuple(range(2032, 2037))
STEADY_ROICS = (0.10, 0.16, 0.25)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fade_path(cfg, result, steady_growth, steady_roic):
    """Interpolate growth and net reinvestment/NOPAT; hold EBIT margin fixed."""
    last = result['operating'][-1]
    if last['economic_fcff'] <= 0:
        return {'status': 'REQUIRES_RESTRUCTURING_NO_DCF', 'years': []}
    nopat_2031 = last['ebit'] - last['operating_tax']
    if nopat_2031 <= 0:
        return {'status': 'NONPOSITIVE_NOPAT_NO_DCF', 'years': []}
    reinvestment_2031 = (nopat_2031 - last['economic_fcff']) / nopat_2031
    reinvestment_steady = steady_growth / steady_roic
    revenue = last['revenue']
    years = []
    for step, year in enumerate(FADE_YEARS, start=1):
        weight = step / len(FADE_YEARS)
        growth = last['revenue_growth'] + weight * (steady_growth - last['revenue_growth'])
        ratio = reinvestment_2031 + weight * (reinvestment_steady - reinvestment_2031)
        revenue *= 1 + growth
        ebit = revenue * last['ebit_margin']
        tax = max(ebit, 0) * cfg['common']['tax_rate']
        nopat = ebit - tax
        reinvestment = nopat * ratio
        fcff = nopat - reinvestment
        years.append(dict(year=year, fade_weight=weight, revenue_growth=growth,
                          revenue=revenue, ebit_margin=last['ebit_margin'], ebit=ebit,
                          operating_tax=tax, nopat=nopat,
                          net_reinvestment_nopat_ratio=ratio,
                          net_reinvestment=reinvestment, economic_fcff=fcff))
    terminal_nopat = years[-1]['nopat'] * (1 + steady_growth)
    return dict(status='CONDITIONAL_FADE_DCF', years=years,
                nopat_2031=nopat_2031, fcff_2031=last['economic_fcff'],
                net_reinvestment_nopat_ratio_2031=reinvestment_2031,
                net_reinvestment_nopat_ratio_steady=reinvestment_steady,
                terminal_nopat_2037=terminal_nopat,
                terminal_fcff_2037=terminal_nopat * (1 - reinvestment_steady))


def capital_bridge(cfg, result, rate):
    """Match the original DCF: opening debt/cash and future legacy payments once."""
    dec26 = next(x for x in result['months'] if x['date'] == AS_OF.isoformat())
    debt = dec26['closing_old_debt'] + dec26['closing_new_debt']
    excess = max(0, dec26['closing_cash'] - cfg['common']['liquidity_floor'])
    obligations = sum(
        x['amount'] / (1 + rate) ** ((date.fromisoformat(x['date']) - AS_OF).days / 365.25)
        for x in result['ledger']
        if x['date'] > AS_OF.isoformat() and x['kind'] != 'principal'
    )
    fees = sum(
        x['financing_fees'] / (1 + rate) ** ((date.fromisoformat(x['date']) - AS_OF).days / 365.25)
        for x in result['months'] if x['year'] > 2026
    )
    return dict(opening_debt=debt, opening_excess_cash=excess,
                opening_shares=dec26['closing_shares'],
                pv_remaining_obligations=obligations, pv_financing_fees=fees)


def calculate(cfg):
    rows, flow_rows, excluded, checks = [], [], [], []
    for name in cfg['scenarios']:
        result = model.run_capital(copy.deepcopy(cfg), name, 'economic_neutralization')
        last = result['operating'][-1]
        if name not in ('Base', 'Bull') or last['economic_fcff'] <= 0:
            excluded.append(dict(scenario=name,
                                 status='REQUIRES_RESTRUCTURING_NO_DCF' if last['economic_fcff'] <= 0
                                 else 'OUTSIDE_REQUESTED_FADE_SCOPE',
                                 fcff_2031=last['economic_fcff'], price=None))
            continue
        for roic in STEADY_ROICS:
            immediate_cfg = copy.deepcopy(cfg)
            immediate_cfg['sensitivity']['dcf_steady_roic'] = roic
            immediate = {(r['rate'], r['growth']): r
                         for r in model.dcf_contrast(immediate_cfg, result)}
            for growth in cfg['sensitivity']['dcf_growth']:
                fade = fade_path(cfg, result, growth, roic)
                assert fade['status'] == 'CONDITIONAL_FADE_DCF'
                assert abs(fade['years'][-1]['revenue_growth'] - growth) < 1e-12
                assert abs(fade['years'][-1]['net_reinvestment_nopat_ratio'] - growth / roic) < 1e-12
                assert abs(fade['terminal_fcff_2037'] - fade['years'][-1]['economic_fcff'] * (1 + growth)) < 1e-7
                for year in fade['years']:
                    assert abs(year['nopat'] - year['net_reinvestment'] - year['economic_fcff']) < 1e-7
                    flow_rows.append(dict(scenario=name, steady_growth=growth,
                                          steady_roic=roic, **year))
                for rate in cfg['sensitivity']['dcf_rates']:
                    assert rate > growth
                    capital = capital_bridge(cfg, result, rate)
                    pv_first = sum(x['economic_fcff'] / (1 + rate) ** (x['year'] - 2026)
                                   for x in result['operating'])
                    pv_fade = sum(x['economic_fcff'] / (1 + rate) ** (x['year'] - 2026)
                                  for x in fade['years'])
                    terminal_2036 = fade['terminal_fcff_2037'] / (rate - growth)
                    pv_terminal = terminal_2036 / (1 + rate) ** 10
                    enterprise = pv_first + pv_fade + pv_terminal
                    equity = (enterprise + capital['opening_excess_cash'] - capital['opening_debt']
                              - capital['pv_remaining_obligations'] - capital['pv_financing_fees'])
                    price = model.option_adjusted_price(
                        equity, capital['opening_shares'], cfg['common']['existing_vested_options'])
                    comparison = immediate[rate, growth]
                    assert abs(capital['pv_remaining_obligations'] - comparison['pv_remaining_obligations']) < 1e-7
                    assert abs(capital['pv_financing_fees'] - comparison['pv_fees']) < 1e-7
                    assert abs(pv_first - comparison['pv_explicit_fcff']) < 1e-7
                    immediate_fcff = fade['nopat_2031'] * (1 + growth) * (1 - growth / roic)
                    rows.append(dict(
                        scenario=name, status='CONDITIONAL_FADE_DCF', valuation_date=AS_OF.isoformat(),
                        rate=rate, steady_growth=growth, steady_roic=roic,
                        fcff_2031=fade['fcff_2031'], nopat_2031=fade['nopat_2031'],
                        net_reinvestment_nopat_ratio_2031=fade['net_reinvestment_nopat_ratio_2031'],
                        net_reinvestment_nopat_ratio_steady=fade['net_reinvestment_nopat_ratio_steady'],
                        fade_fcff_2032=fade['years'][0]['economic_fcff'],
                        immediate_fcff_2032_discontinuity_only=immediate_fcff,
                        fade_fcff_2036=fade['years'][-1]['economic_fcff'],
                        terminal_fcff_2037=fade['terminal_fcff_2037'],
                        pv_explicit_fcff_2027_2031=pv_first, pv_fade_fcff_2032_2036=pv_fade,
                        terminal_value_2036=terminal_2036, pv_terminal_2036=pv_terminal,
                        operating_enterprise_value=enterprise, **capital,
                        equity=equity, price=price, nonpositive_residual=equity <= 0,
                        immediate_equity_discontinuity_only=comparison['equity'],
                        immediate_price_discontinuity_only=comparison['price'],
                        equity_change_from_fade=equity - comparison['equity'],
                        price_change_from_fade=(price - comparison['price'])
                        if price is not None and comparison['price'] is not None else None))
        checks.append(dict(scenario=name, endpoints_match=True, reinvestment_identity=True,
                           terminal_2037_continuous=True, same_opening_capital_bridge=True,
                           same_pv_2027_2031=True, same_pv_obligations_and_fees=True))
    return dict(rows=rows, annual_fade_flows=flow_rows, excluded=excluded, checks=checks)


def csv_write(name, rows):
    if not rows:
        return
    with (ROOT / name).open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def write_rationale(data):
    selected = [x for x in data['rows']
                if x['rate'] == 0.12 and x['steady_growth'] == 0.03 and x['steady_roic'] == 0.16]
    def n(value):
        return 'n/a' if value is None else f'{value:,.3f}'
    lines = [
        '# HIMS — DCF con transición 2032–2036', '',
        '**Fecha de valoración: 31/12/2026. USD millones; precio en USD/acción. Investigación condicionada; sin precio objetivo seleccionado.**', '',
        '## Qué cambia', '',
        'La transición utiliza el FCFF económico con capex total de la política de neutralización de SBC. ',
        'Hasta 2031 conserva exactamente `model.py`. Desde 2032, crecimiento y reinversión neta/NOPAT convergen ',
        'linealmente durante cinco años. Mantiene el margen EBIT de 2031 y la fiscalidad operativa del escenario. ',
        'El terminal empieza en 2037 y se descuenta desde 2036. No selecciona ni retrocalcula un múltiplo.', '',
        '`w = (año−2031)/5; crecimiento = crecimiento2031 + w×(g−crecimiento2031)`.', '',
        '`q2031 = (NOPAT2031−FCFF2031)/NOPAT2031; q_año = q2031 + w×(g/ROIC−q2031)`.', '',
        '`FCFF_año = NOPAT_año×(1−q_año); TV2036 = FCFF2037/(r−g)`.', '',
        'La reinversión es neta: representa el conjunto capex menos D&A, WC y ajustes económicos de compensación capitalizada. ',
        'Sustituye su desglose después de 2031; no se añade encima del capex de la senda anterior. ',
        'No demuestra un ROIC alcanzable ni una puesta en servicio concreta de activos. Se contrastan ROIC de 10/16/25%, ',
        'g de 2/3/4% y tasas de descuento de 10/12/14%. Son hipótesis, no hechos ni probabilidades.', '',
        'El ROIC terminal es el retorno supuesto de la reinversión que sostiene g; no reproduce el ROIC ',
        'contable de cierre de la plantilla IDC ni constituye un retorno histórico observado.', '',
        '## Ejemplo comparable, sin selección de parámetros', '',
        'Se muestra r=12%, g=3%, ROIC=16% para aislar el efecto de la transición, no para recomendar ese valor.', '',
        '| Escenario | FCFF 2031 | FCFF 2032 inmediato | FCFF 2032 con transición | FCFF 2036 | Precio inmediato | Precio con transición |',
        '|---|---:|---:|---:|---:|---:|---:|',
    ]
    for x in selected:
        lines.append('| ' + ' | '.join([x['scenario'], n(x['fcff_2031']),
            n(x['immediate_fcff_2032_discontinuity_only']), n(x['fade_fcff_2032']),
            n(x['fade_fcff_2036']), n(x['immediate_price_discontinuity_only']), n(x['price'])]) + ' |')
    lines += [
        '', 'El DCF inmediato se conserva únicamente como sensibilidad a la discontinuidad de reinversión. ',
        'La transición puede aumentar el valor porque prolonga crecimiento superior a g durante cinco años: ',
        'no es un descuento conservador automático ni validación independiente de la misma trayectoria. ',
        'La variación de valor se muestra por separado en CSV/JSON.', '',
        '## Puente financiero y límites', '',
        'Se conserva caja excedentaria, deuda nominal y acciones al cierre de diciembre de 2026 del modelo original. ',
        'Se descuentan una vez los pagos futuros del ledger salvo principal; el principal ya figura en deuda inicial. ',
        'El shock RPA, si existe, permanece como salida de WC/obligación. Las comisiones futuras de financiación ',
        'se descuentan aparte con el mismo ledger mensual que el DCF inmediato. No se restan otra vez intereses ',
        'ni principal al FCFF. No se amplía aquí la tesorería mensual a 2036 ni se acredita refinanciación de 2032.', '',
        'Se reutiliza `option_adjusted_price`: sensibilidad intrínseca de opciones existentes por buckets y ',
        'proceeds de ejercicio una vez; no valoración de opciones ni calendario de ejercicios. Si el residual ',
        'de equity es no positivo, el precio queda nulo y se identifica el estado, no se transforma en un target cero.', '',
        'Bear queda `REQUIRES_RESTRUCTURING_NO_DCF` por FCFF2031 negativo. No recibe un terminal positivo ',
        'por normalizar su reinversión sin modelar una recuperación. Cualquier otro escenario con FCFF2031 ',
        'no positivo queda excluido por el mismo control.', '',
        '## Trazabilidad y verificación', '',
        'Entradas: `model_inputs.json`; operaciones y financiación: `model.py`, política ',
        '`economic_neutralization`; hechos subyacentes y tratamiento económico: `cash_model_review.md` ',
        'y `cash_model_inputs.json`. Los hashes exactos se conservan en `dcf_fade.json`.', '',
        f"Se generan {len(data['rows'])} escenarios de DCF y {len(data['annual_fade_flows'])} filas anuales únicas de transición. ",
        'Controles: identidad NOPAT−reinversión=FCFF, llegada exacta a g y g/ROIC en 2036, continuidad ',
        'del FCFF terminal 2037, mismo PV 2027–2031 y mismo puente de obligaciones/comisiones que el DCF inmediato.', '',
        'Ejecución: `PYTHONDONTWRITEBYTECODE=1 python dcf_fade.py`.', '',
    ]
    (ROOT / 'dcf_fade.md').write_text('\n'.join(lines))


def main():
    cfg = copy.deepcopy(model.INPUTS)
    hashes = {name: sha256(ROOT / name) for name in ('model.py', 'model_inputs.json', 'dcf_fade.py')}
    assert cfg == json.loads((ROOT / 'model_inputs.json').read_text()), 'Imported inputs changed before calculation'
    result = calculate(cfg)
    assert hashes['model.py'] == sha256(ROOT / 'model.py'), 'Model changed during calculation'
    assert hashes['model_inputs.json'] == sha256(ROOT / 'model_inputs.json'), 'Inputs changed during calculation'
    result['metadata'] = dict(status='RESEARCH_CONDITIONAL_NO_TARGET', valuation_date=AS_OF.isoformat(),
                              currency='USD', money_unit='USD_millions', shares_unit='millions',
                              policy='economic_neutralization', fade_years=list(FADE_YEARS),
                              terminal_first_flow_year=2037, terminal_valuation_year=2036,
                              source_sha256=hashes, selected_price_target=None,
                              source_facts_review='cash_model_review.md',
                              immediate_dcf_role='Discontinuity sensitivity only; not selected valuation')
    (ROOT / 'dcf_fade.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    csv_write('dcf_fade.csv', result['rows'])
    csv_write('dcf_fade_annual_flows.csv', result['annual_fade_flows'])
    write_rationale(result)
    print(json.dumps({'status': 'PASS_INTERNAL_TRANSITION_CHECKS_NOT_GATE',
                      'dcf_cases': len(result['rows']), 'annual_flow_rows': len(result['annual_fade_flows']),
                      'excluded': result['excluded']}, indent=2))


if __name__ == '__main__':
    main()
