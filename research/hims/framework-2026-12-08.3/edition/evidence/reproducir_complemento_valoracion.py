"""Reproduce las conciliaciones añadidas al borrador conservando sus escenarios."""
from __future__ import annotations

import csv
import json
import sys
from datetime import date
from math import isclose
from pathlib import Path

here = Path(__file__).resolve().parent
repo = here.parents[2]
stable = here.parent / "2026-12-08"
qa10 = stable / "model/qa10"
sys.path.insert(0, str(repo / "scripts"))
sys.path.insert(0, str(qa10))
sys.path.insert(0, str(qa10 / "basis"))
from build_qa10_convertible_controls import price_with_claims
from midas_valuation import entry_price, price_return, years_between
from midas_worksheet import normalized_cash, operating_working_capital, positive_median, valuation_matrix


def load(path):
    return json.loads(path.read_text())


def calculate(directory, base):
    history = load(base / "model/qa10/basis/history_inputs.json")
    extra = load(directory / "historical_extension_inputs.json")
    price_frame = load(directory / "G04_SALES_MULTIPLE_COMPARABILITY_2026-12-11.json")
    target_book = load(base / "expected_valuation.json")
    inputs = load(base / "model/qa10/basis/model_inputs.json")
    prior = history["opening_2020_working_capital"]["working_capital_idc_mapping"]
    audited_hist = []
    for year, row in history["years"].items():
        wc = operating_working_capital(row["inventory"], row["receivables"],
                                       row["accounts_payable"], row["deferred_revenue"])
        ebitda = row["ebit"] + row["da_total"]
        equivalents = normalized_cash(ebitda, row["maintenance_literal_mapping"],
                                      row["net_interest_income_reported"], row["tax_expense"],
                                      wc - prior, 0)
        cash_fcf = row["cfo"] - row["capex_total_paid"]
        assert isclose(cash_fcf, row["cash_fcf_reported_basis"], abs_tol=.00101)
        assert isclose(equivalents["fcf"], row["idc_fcf_literal_mapping_reported_interest"], abs_tol=.00101)
        shares = extra["annual"][year]["diluted_avg_shares"] / 1e6
        quote = row["year_end_market_diagnostic"]
        audited_hist.append({
            "year": row["year"], "ebit": row["ebit"], "ebitda": ebitda,
            "maintenance": row["maintenance_literal_mapping"],
            "interest_income_net": row["net_interest_income_reported"],
            "book_tax": row["tax_expense"], "working_capital_change": wc - prior,
            "cfo": row["cfo"], "capex_cash": row["capex_total_paid"], "cash_fcf": cash_fcf,
            "diluted_average_shares": shares, "equivalent_fcf_per_share": equivalents["fcf"] / shares,
            **equivalents, "net_income": row["net_income"],
            "net_debt": row["financial_debt_principal"] - row["liquid_cash_and_afs"],
            "market_cap": quote["market_cap"], "ev": quote["ev_financial_principal_less_cash_afs"],
            "income_statement_url": history["sources"][row["source_income_cash_flow"].split()[0]]["primary_url"],
            "balance_sheet_url": history["sources"][row["source_balance"].split()[0]]["primary_url"],
        })
        prior = wc

    final_csv = base / "model/qa11/basis/final_candidate_complete_scenarios.csv"
    with final_csv.open() as handle:
        central = next(r for r in csv.DictReader(handle) if r["scenario"] == "Base" and r["policy"] == "net_stock_settlement")
    policy = inputs["common"]
    revenue = float(central["revenue_2031"])
    ebit = float(central["ebit_2031"])
    da = revenue * policy["ppe_da_revenue_pct"][-1] + policy["existing_intangible_amortization"][-1]
    cash_capex = revenue * inputs["scenarios"]["Base"]["cash_capex_pct"][-1]
    maintenance = min(cash_capex, revenue * policy["maintenance_revenue_pct"])
    new_debt = float(central["new_debt_2031"])
    cash = float(central["cash_2031"])
    net_interest = cash * policy["cash_yield"] - new_debt * policy["new_financing_rate"] - policy["terminal_new_note_amortization"]
    book_tax = max(0, ebit + net_interest) * policy["tax_rate"]
    previous_revenue = revenue / (1 + inputs["scenarios"]["Base"]["growth"][-1])
    delta_wc = (revenue - previous_revenue) * inputs["scenarios"]["Base"]["wc_on_incremental_revenue"]
    ebitda = ebit + da
    equivalent = normalized_cash(ebitda, maintenance, net_interest, book_tax, delta_wc, 0)
    claims = {"ordinary_shares": float(central["shares"]), "net_debt": float(central["net_debt"])}
    ref = price_frame["reference_price"]
    years = years_between(date.fromisoformat(price_frame["reference_date"]), date.fromisoformat(price_frame["target_date"]))
    assert isclose(years, price_frame["horizon_years"], rel_tol=1e-12)
    assert price_frame["reference_date"] == target_book["reference_date"]
    assert ref == target_book["reference_price"]
    assert price_frame["target_date"] == target_book["target_date"]
    multiple = float(central["multiple"])
    unlevered = float(central["fcf_idc_normalized_unlevered"])
    ev_unlevered = unlevered * multiple
    valuation_central = price_with_claims(ev_unlevered - claims["net_debt"], claims["ordinary_shares"], inputs)
    assert isclose(valuation_central, target_book["base"]["price"], abs_tol=1e-9)
    ev_equivalent = equivalent["fcf"] * multiple
    same_multiple = price_with_claims(ev_equivalent - claims["net_debt"], claims["ordinary_shares"], inputs)
    comparison = {}
    terminal = {
        "pe_ex_cash": ebit + net_interest - book_tax, "ev_fcf": equivalent["fcf"],
        "ev_ocf": equivalent["ocf"], "ev_ebitda": ebitda, "ev_ebit": ebit,
    }
    hist_keys = {"pe_ex_cash":"net_income", "ev_fcf":"fcf", "ev_ocf":"ocf", "ev_ebitda":"ebitda", "ev_ebit":"ebit"}
    for key, field in hist_keys.items():
        bases = [r["market_cap"] + min(r["net_debt"], 0) if key == "pe_ex_cash" else r["ev"] for r in audited_hist]
        stat = positive_median(bases, [r[field] for r in audited_hist])
        comparison[key] = stat
    medians = {k: v["median"] for k, v in comparison.items() if v["median"] is not None}
    matrix = valuation_matrix(terminal, medians, claims["net_debt"], claims["ordinary_shares"], ref, years)
    for k, row in matrix["methods"].items():
        if row["status"] != "calculated":
            continue
        attributable = row["metric"] * row["multiple"] + row["equity_adjustment"]
        adjusted = price_with_claims(attributable, claims["ordinary_shares"], inputs)
        row["intrinsic_claims_adjusted_target"] = adjusted
        row["intrinsic_claims_adjusted_cagr"] = price_return(ref, adjusted, years)
        row["intrinsic_claims_adjusted_entry_prices"] = {
            str(rate): entry_price(adjusted, rate, years) for rate in (.10, .12, .15, .20)
        }

    return {
        "scope": "Contrastes diagnósticos. Trabajo de G04, marco, valoración y estados de revisión de la base preservados.",
        "source_commit": "4fe284c8b50395801c78fccdd2f62814088d7880",
        "reference_date": price_frame["reference_date"], "reference_price": ref,
        "target_date": price_frame["target_date"], "years": years,
        "historical": audited_hist, "historical_anchor": comparison,
        "terminal_central": {
            "ebit":ebit, "depreciation_and_amortization":da, "ebitda":ebitda, "maintenance":maintenance,
            "net_interest_income":net_interest, "book_tax_proxy":book_tax, "working_capital_change":delta_wc,
            "unlevered_normalized_fcf":unlevered, "economic_fcff":float(central["economic_fcff"]),
            "terminal_multiple":multiple, "reference_base_target":valuation_central,
            "same_multiple_target":same_multiple, "same_multiple_cagr":price_return(ref,same_multiple,years),
            "same_multiple_entry_prices": {str(rate): entry_price(same_multiple, rate, years)
                                           for rate in (.10, .12, .15, .20)},
            **claims, **equivalent,
        },
        "comparative_matrix": matrix["methods"],
        "limitations": [
            "El proxy literal de mantenimiento puede superar el capex total de caja en 2021 y 2022. El modelo principal aplica su propio límite.",
            "Múltiplos históricos de cierre fiscal ex post. Los estados se publicaron después del cierre bursátil utilizado.",
            "La diferencia de denominador se aísla manteniendo múltiplo y obligaciones de capital del central. Se comprueba la prima intrínseca de opciones y convertibles.",
            "Las medianas tienen dos o tres observaciones positivas. Los cinco resultados son sensibilidades diagnósticas del método, no precios objetivo rivales.",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(calculate(here, stable), ensure_ascii=False, indent=2, allow_nan=False))
