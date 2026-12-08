#!/usr/bin/env python3
"""Reproducible Adobe thesis calculations, snapshot 8 December 2026.

Run: python3 scripts/adbe_review_math.py
The JSON is written to stdout; this script makes no network requests or file writes.
Money is in millions of USD, shares in millions, and per-share values in USD.
Full numerical precision preserves reproducibility and does not imply forecast certainty.
"""
from __future__ import annotations

import json
from math import prod
from statistics import mean, median, stdev


SOURCES = {
    "K21": "https://www.sec.gov/Archives/edgar/data/796343/000079634322000032/adbe-20211203.htm",
    "K22": "https://www.sec.gov/Archives/edgar/data/796343/000079634323000007/adbe-20221202.htm",
    "K23": "https://www.sec.gov/Archives/edgar/data/796343/000079634324000006/adbe-20231201.htm",
    "K24": "https://www.sec.gov/Archives/edgar/data/796343/000079634325000004/adbe-20241129.htm",
    "K25": "https://www.sec.gov/Archives/edgar/data/796343/000079634326000003/adbe-20251128.htm",
    "Q326": "https://www.sec.gov/Archives/edgar/data/796343/000079634326000156/adbe-20260828.htm",
    "E326": "https://www.sec.gov/Archives/edgar/data/796343/000079634326000147/adbeex991q326.htm",
    "E422": "https://www.sec.gov/Archives/edgar/data/796343/000079634322000225/adbeex991q422.htm",
    "E423": "https://www.sec.gov/Archives/edgar/data/796343/000079634323000252/adbeex991q423.htm",
    "E424": "https://www.sec.gov/Archives/edgar/data/796343/000079634324000250/adbeex991q424.htm",
    "PROXY26": "https://www.adobe.com/cc-shared/assets/investor-relations/pdfs/adbe-2026-proxy.pdf",
    "PRICE": "https://stockanalysis.com/stocks/adbe/history/",
    "PRICE_HISTORY": "https://stockanalysis.com/stocks/adbe/financials/ratios/",
}


def observed(value, source, locator, date=None):
    item = {"value": value, "kind": "observed", "source": source, "locator": locator}
    if date:
        item["date"] = date
    return item


def hypothesis(value, rationale):
    return {"value": value, "kind": "analyst_hypothesis", "rationale": rationale}


def enterprise_value(price, shares, debt, cash, short_term_investments=0):
    """Spot market cap plus financial debt minus cash and current investments."""
    return price * shares + debt - cash - short_term_investments


def fcf_idc(ebit, net_interest, tax_rate, da, maintenance, wc_outflow=0):
    """Documented interest-adjusted IDC convention; it is not pure FCFF."""
    return (ebit - net_interest) * (1 - tax_rate) + da - maintenance - wc_outflow


def terminal_price(fcf, multiple, net_debt, shares):
    if shares <= 0:
        raise ValueError("Shares must be positive")
    return (fcf * multiple - net_debt) / shares


def annual_return(terminal, initial, years=5):
    if terminal <= 0 or initial <= 0 or years <= 0:
        raise ValueError("Positive prices and horizon are required")
    return (terminal / initial) ** (1 / years) - 1


def dcf_value(flows, discount_rate, terminal_growth):
    """End-period FCFF DCF; terminal flow grows after the last explicit year."""
    if not flows or discount_rate <= terminal_growth:
        raise ValueError("Flows required, with discount rate greater than terminal growth")
    periods = len(flows)
    explicit = sum(flow / (1 + discount_rate) ** year for year, flow in enumerate(flows, 1))
    terminal = flows[-1] * (1 + terminal_growth) / (discount_rate - terminal_growth)
    pv_terminal = terminal / (1 + discount_rate) ** periods
    ev = explicit + pv_terminal
    return {
        "pv_explicit_flows": explicit,
        "terminal_ev": terminal,
        "pv_terminal_ev": pv_terminal,
        "pv_ev": ev,
        "terminal_fraction_of_ev": pv_terminal / ev,
    }


def historical_series():
    # FY, fiscal close, price, spot shares, current debt, long debt, cash, STI,
    # GAAP EBIT, Figma fee, interest expense, interest income, D&A, PP&E D&A,
    # CFO, actual cash PP&E capex, current lease liability, long lease liability.
    inputs = [
        (2021, "2021-12-03", 616.53, 475, 0, 4123, 3844, 1954, 5802, 0, 113, 17, 788, 207, 7230, 348, 97, 453),
        (2022, "2022-12-02", 341.53, 462, 500, 3629, 4236, 1860, 6098, 0, 112, 61, 856, 189, 7838, 442, 87, 417),
        (2023, "2023-12-01", 612.47, 455, 0, 3634, 7141, 701, 6650, 0, 113, 269, 872, 235, 7302, 360, 73, 373),
        (2024, "2024-11-29", 515.93, 441, 1499, 4129, 7613, 273, 6741, 1000, 169, 341, 857, 239, 8056, 183, 75, 353),
        (2025, "2025-11-28", 320.13, 413, 0, 6210, 5431, 1164, 8706, 0, 263, 264, 818, 236, 10031, 179, 77, 361),
    ]
    rows = []
    for fy, date, price, shares, current_debt, long_debt, cash, sti, ebit, figma, expense, income, da, ppe_da, cfo, capex, lease_c, lease_l in inputs:
        normalized_ebit = ebit + figma
        net_interest = expense - income
        debt = current_debt + long_debt
        ev = enterprise_value(price, shares, debt, cash, sti)
        idc = fcf_idc(normalized_ebit, net_interest, .22, da, ppe_da)
        fcff = fcf_idc(normalized_ebit, 0, .22, da, ppe_da)
        rows.append({
            "fy": fy, "fiscal_close": date, "source": f"K{str(fy)[2:]}",
            "price_source": "PRICE_HISTORY",
            "price_locator": "Last Close Price row, fiscal-year column; rechecked 2026-12-08. Fiscal date from the annual report. Only prices are imported from this provider, not its market cap or EV.",
            "observed": {"price": price, "shares_spot_rounded": shares,
                         "debt_current": current_debt, "debt_long_term": long_debt,
                         "cash": cash, "short_term_investments": sti, "ebit_gaap": ebit,
                         "figma_termination_fee": figma, "interest_expense": expense,
                         "interest_income": income, "da_and_accretion": da,
                         "ppe_depreciation": ppe_da, "cfo": cfo, "cash_capex": capex,
                         "lease_current": lease_c, "lease_long_term": lease_l},
            "analytical_normalizations": {"tax_rate": .22, "wc_outflow": 0,
                                          "maintenance_proxy": ppe_da,
                                          "figma_fee_addback": figma,
                                          "operating_leases_excluded_from_ev": True},
            "calculated": {"market_cap": price * shares, "financial_debt": debt,
                           "net_debt": debt - cash - sti, "ev": ev,
                           "normalized_ebit": normalized_ebit, "net_interest": net_interest,
                           "fcf_idc": idc, "ev_fcf_idc": ev / idc,
                           "fcff_control": fcff, "ev_fcff_control": ev / fcff,
                           "cash_fcf": cfo - capex},
        })
    return rows


def calculate():
    history = historical_series()
    multiples = [row["calculated"]["ev_fcf_idc"] for row in history]
    mean5, median5, sd5 = mean(multiples), median(multiples), stdev(multiples)
    fcf25 = history[-1]["calculated"]["fcf_idc"]
    anchor = multiples[-1]
    inputs = {
        "price": observed(214.91, "PRICE", "Regular-session close", "2026-12-07"),
        "shares_spot": observed(389.2, "Q326", "Cover: common shares outstanding", "2026-09-18"),
        "debt": observed(6363, "Q326", "Balance sheet: financial debt, current plus long-term", "2026-08-28"),
        "cash": observed(4359, "Q326", "Balance sheet: cash and equivalents", "2026-08-28"),
        "short_term_investments": observed(1280, "Q326", "Balance sheet: short-term investments", "2026-08-28"),
        "guidance_revenue_low": observed(26576, "E326", "FY2026 revenue guidance, not reported annual revenue", "2026-09-10"),
        "guidance_revenue_high": observed(26626, "E326", "FY2026 revenue guidance, not reported annual revenue", "2026-09-10"),
        "growth_fy27_31": hypothesis([.085, .08, .07, .06, .05], "Archived deceleration scenario; not Adobe guidance. Paid conversion and pricing are not independently forecast."),
        "ebit_margin_fy26": hypothesis(.355, "Rounded analytical starting margin, informed by 9M FY2026 EBIT/revenue=7010/19776; not full-year guidance."),
        "ebit_margin_fy31": hypothesis(.375, "Archived margin recovery assumption. Competition and compute costs can prevent recovery."),
        "tax_rate": hypothesis(.22, "Normalized IDC effective tax assumption; neither FY2025 actual tax nor cash taxes."),
        "da_ratio": hypothesis(.028, "Archived forecast D&A/total revenue; includes acquired-intangible amortization."),
        "maintenance_ratio": hypothesis(.009, "Archived maintenance proxy. PP&E cash capex is not total economic reinvestment."),
        "wc_ratio": hypothesis(.002, "Archived forecast cash working-capital outflow/total sales; distinct from historical normalized zero."),
        "net_interest_fy31": hypothesis(100, "Original forecast assumption documented in the October calculation. Not a forecast of gross debt coupons and cash interest income separately."),
        "net_interest_fy27_30_illustration": hypothesis(100, "Explicit illustration extending the terminal assumption unchanged to earlier years. These are not archived annual IDC predictions."),
        "wacc": hypothesis(.09, "Illustrative discount rate retained from the old DCF; no current beta/risk-free-rate calculation is claimed."),
        "terminal_growth": hypothesis(.03, "Illustrative perpetual cash-flow growth. Ongoing reinvestment and its marginal return are unproven."),
        "extra_growth_capex_ratio": hypothesis(.003, "Additional cash-investment stress; does not deduct operating R&D or hosting a second time."),
        "annual_mna_stress": hypothesis(500, "Hypothetical annual acquisition/capacity spending in the explicit years, not announced commitments. The lower final net flow is also capitalized into perpetuity."),
        "stress_revenue_growth": hypothesis(0, "Freeze nominal revenue at FY2026 guidance midpoint to isolate loss of growth from substitution/cannibalization."),
        "stress_ebit_margin": hypothesis(.30, "Analyst-designed deterioration to 30%; a stress magnitude, not an estimated competitor/compute elasticity."),
        "stress_debt": hypothesis(2000, "Retain the archived stress net-debt assumption; not a reconciled funding forecast."),
        "stress_shares": hypothesis(400, "Retain the archived stress denominator. Above the 389.2 M latest reported common shares; no benefit from net share retirement is assumed."),
        "stress_multiple": hypothesis(10, "Separate valuation stress below the mixed-date current proxy. Not a peer median, intrinsic multiple or estimated probability."),
        "base_terminal_net_debt": hypothesis(750, "Archived terminal net debt. No complete annual cash/debt bridge has validated it."),
        "base_shares_start": hypothesis(400, "Archived modeled starting denominator; not the 389.2 M common-share observation."),
        "base_share_reduction_rate": hypothesis(.01, "Archived annual net reduction for five years. Gross buybacks and SBC issuance require a separate cash bridge."),
        "bear_fcf_factor": hypothesis(.8, "Archived 20% haircut to the optimistic base FCF, not a downside percentile."),
        "bear_multiple": hypothesis(17.17, "Archived rounded Gordon-like stress. The formula (1+g)/(WACC-g) is a FCFF perpetuity, not a homogeneous IDC peer multiple."),
        "bull_fcf_factor": hypothesis(1.1, "Archived 10% increase to base FCF, not a probability-weighted forecast."),
        "bull_net_debt": hypothesis(0, "Archived no-net-debt hypothesis."),
        "bull_shares": hypothesis(370, "Archived denominator hypothesis; funding remains conditional."),
    }
    v = lambda key: inputs[key]["value"]
    revenue26 = (v("guidance_revenue_low") + v("guidance_revenue_high")) / 2
    net_debt = v("debt") - v("cash") - v("short_term_investments")
    ev_proxy = enterprise_value(v("price"), v("shares_spot"), v("debt"), v("cash"), v("short_term_investments"))
    multiple_proxy = ev_proxy / fcf25
    base_shares = v("base_shares_start") * (1 - v("base_share_reduction_rate")) ** 5
    annual = []
    revenue = revenue26
    for period, growth in enumerate(v("growth_fy27_31"), 1):
        revenue *= 1 + growth
        margin = v("ebit_margin_fy26") + (v("ebit_margin_fy31") - v("ebit_margin_fy26")) * period / 5
        ebit = revenue * margin
        tax = ebit * v("tax_rate")
        da, maintenance, wc = (revenue * v(key) for key in ("da_ratio", "maintenance_ratio", "wc_ratio"))
        fcff = ebit - tax + da - maintenance - wc
        extra_capex = revenue * v("extra_growth_capex_ratio")
        stressed_fcff = fcff - extra_capex - v("annual_mna_stress")
        interest = v("net_interest_fy31") if period == 5 else v("net_interest_fy27_30_illustration")
        annual.append({"fy": 2026 + period, "period": period, "revenue_growth": growth,
                       "revenue": revenue, "ebit_margin": margin, "ebit": ebit,
                       "tax_on_ebit": tax, "nopat": ebit - tax, "da": da,
                       "maintenance_capex": maintenance, "wc_outflow": wc,
                       "fcff": fcff, "net_interest_hypothesis": interest,
                       "idc_interest_status": "original_terminal_assumption" if period == 5 else "constant_interest_illustration",
                       "fcf_idc_illustration": fcf_idc(ebit, interest, v("tax_rate"), da, maintenance, wc),
                       "extra_growth_capex": extra_capex, "mna_stress": v("annual_mna_stress"),
                       "fcff_after_extra_reinvestment": stressed_fcff,
                       "pv_factor": 1 / (1 + v("wacc")) ** period,
                       "pv_fcff": fcff / (1 + v("wacc")) ** period,
                       "pv_fcff_stress": stressed_fcff / (1 + v("wacc")) ** period})
    final = annual[-1]
    legacy_idc = final["fcf_idc_illustration"]
    legacy = []
    for name, fcf, multiple, debt, shares in [
        ("Bear archived", legacy_idc * v("bear_fcf_factor"), v("bear_multiple"), v("stress_debt"), v("stress_shares")),
        ("Base archived", legacy_idc, anchor, v("base_terminal_net_debt"), base_shares),
        ("Bull archived", legacy_idc * v("bull_fcf_factor"), mean(multiples[-2:]), v("bull_net_debt"), v("bull_shares")),
    ]:
        price = terminal_price(fcf, multiple, debt, shares)
        legacy.append({"name": name, "fcf_idc": fcf, "multiple": multiple, "net_debt": debt,
                       "shares": shares, "terminal_price": price,
                       "cagr_historical_reference_241_05": annual_return(price, 241.05),
                       "cagr_reference_214_91_five_year_convention": annual_return(price, v("price")),
                       "fcf_cagr_fy25_to_fy31_six_years": annual_return(fcf, fcf25, 6),
                       "entry_prices": {str(h): price / (1 + h / 100) ** 5 for h in (10, 12, 15, 20)}})
    baseline = dcf_value([row["fcff"] for row in annual], v("wacc"), v("terminal_growth"))
    extra = dcf_value([row["fcff_after_extra_reinvestment"] for row in annual], v("wacc"), v("terminal_growth"))
    temporary_extra = {
        "pv_explicit_flows": extra["pv_explicit_flows"],
        "pv_terminal_ev": baseline["pv_terminal_ev"],
        "pv_ev": extra["pv_explicit_flows"] + baseline["pv_terminal_ev"],
        "nature": "Additional investment affects only the five explicit years; the terminal cash flow reverts to baseline. This is a separate temporary-expense sensitivity.",
    }
    for case in (baseline, extra, temporary_extra):
        case["pv_equity"] = case["pv_ev"] - net_debt
        case["present_value_per_share"] = case["pv_equity"] / v("shares_spot")
    baseline["terminal_price_using_archived_debt_shares"] = (baseline["terminal_ev"] - v("base_terminal_net_debt")) / base_shares
    wacc_g = []
    for wacc in (.08, .09, .10, .11, .12):
        for g in (.01, .02, .03):
            ev = dcf_value([row["fcff"] for row in annual], wacc, g)["pv_ev"]
            wacc_g.append({"wacc_hypothesis": wacc, "g_hypothesis": g,
                           "present_value_per_share": (ev - net_debt) / v("shares_spot")})
    stress_rev = revenue26 * (1 + v("stress_revenue_growth")) ** 5
    stress_ebit = stress_rev * v("stress_ebit_margin")
    stress_da, stress_maint, stress_wc = (stress_rev * v(key) for key in ("da_ratio", "maintenance_ratio", "wc_ratio"))
    stress_fcf = fcf_idc(stress_ebit, v("net_interest_fy31"), v("tax_rate"), stress_da, stress_maint, stress_wc)
    stress_cases = []
    for name, multiple in (("Operating stagnation, same mixed-date proxy multiple", multiple_proxy),
                           ("Operating stagnation, additional compression to 10x", v("stress_multiple"))):
        price = terminal_price(stress_fcf, multiple, v("stress_debt"), v("stress_shares"))
        stress_cases.append({"name": name, "revenue": stress_rev, "ebit_margin": v("stress_ebit_margin"),
                             "ebit": stress_ebit, "net_interest": v("net_interest_fy31"),
                             "tax_on_ebit_less_interest": (stress_ebit - v("net_interest_fy31")) * v("tax_rate"),
                             "da": stress_da, "maintenance": stress_maint, "wc_outflow": stress_wc,
                             "fcf_idc": stress_fcf, "multiple": multiple, "net_debt": v("stress_debt"),
                             "shares": v("stress_shares"), "terminal_price": price,
                             "total_price_return": price / v("price") - 1,
                             "cagr_five_calendar_years": annual_return(price, v("price")),
                             "entry_for_15_percent": price / 1.15 ** 5})
    matrix = []
    for fcf_factor in (.6, .8, 1, 1.2):
        for multiple_factor in (.75, 1, 1.25):
            fcf, multiple = fcf25 * fcf_factor, multiple_proxy * multiple_factor
            price = terminal_price(fcf, multiple, v("stress_debt"), v("stress_shares"))
            matrix.append({"fcf_factor_vs_fy25": fcf_factor, "fcf": fcf,
                           "multiple_factor_vs_proxy": multiple_factor, "multiple": multiple,
                           "terminal_price": price, "cagr_five_years": annual_return(price, v("price"))})
    facts = {
        "financial_debt_q3": {"value": 1597 + 4766, "formula": "1597+4766", "source": "Q326 balance sheet: current plus long-term financial debt"},
        "deferred_revenue_q3": {"value": 7094 + 110, "formula": "7094+110", "source": "Q326 balance sheet: current plus long-term deferred revenue"},
        "cash_fcf_fy25": {"value": 10031 - 179, "formula": "10031-179", "source": "K25 cash flow"},
        "cash_fcf_minus_sbc_fy25_heuristic": {"value": 10031 - 179 - 1942, "formula": "10031-179-1942", "source": "K25 cash flow; heuristic, not IDC or GAAP"},
        "buybacks_to_cash_fcf_fy25": {"value": 11281 / (10031 - 179), "formula": "11281/(10031-179)", "source": "K25 cash flow"},
        "cash_fcf_9m26": {"value": 7646 - 180, "formula": "7646-180", "source": "Q326 cash flow"},
        "cash_fcf_growth_9m26": {"value": (7646 - 180) / (6871 - 145) - 1, "formula": "(7646-180)/(6871-145)-1", "source": "Q326 cash flow"},
        "cash_fcf_minus_sbc_9m26_heuristic": {"value": 7646 - 180 - 1582, "formula": "7646-180-1582", "source": "Q326 cash flow; heuristic, not IDC or GAAP"},
        "buybacks_to_cash_fcf_9m26": {"value": 6821 / 7466, "formula": "6821/(7646-180)", "source": "Q326 cash flow"},
        "buybacks_mna_excess_cash_fcf_9m26": {"value": 6821 + 1560 - 7466, "formula": "6821+1560-(7646-180)", "source": "Q326 cash flow; before all other flows"},
        "revenue_growth_q3": {"value": 6760 / 5988 - 1, "formula": "6760/5988-1", "source": "Q326 income statement"},
        "ebit_growth_q3": {"value": 2354 / 2173 - 1, "formula": "2354/2173-1", "source": "Q326 income statement"},
        "margin_q3_26": {"value": 2354 / 6760, "formula": "2354/6760", "source": "Q326 income statement"},
        "margin_q3_25": {"value": 2173 / 5988, "formula": "2173/5988", "source": "Q326 income statement"},
        "margin_delta_q3_pp": {"value": 100 * (2354 / 6760 - 2173 / 5988), "formula": "100*(2354/6760-2173/5988)", "source": "Q326 income statement"},
        "margin_9m26": {"value": 7010 / 19776, "formula": "7010/19776", "source": "Q326 income statement"},
        "margin_9m25": {"value": 6445 / 17575, "formula": "6445/17575", "source": "Q326 income statement"},
        "subscription_cost_ratio_q3_26": {"value": 633 / 6582, "formula": "633/6582", "source": "Q326 income statement"},
        "subscription_cost_ratio_q3_25": {"value": 510 / 5791, "formula": "510/5791", "source": "Q326 income statement"},
        "subscription_cost_growth_q3": {"value": 633 / 510 - 1, "formula": "633/510-1", "source": "Q326 income statement"},
        "subscription_cost_ratio_delta_pp": {"value": 100 * (633 / 6582 - 510 / 5791), "formula": "100*(633/6582-510/5791)", "source": "Q326 income statement"},
    }
    guidance_record = []
    for fy, low, high, actual, source in ((2023, 19100, 19300, 19409, "E422"),
                                          (2024, 21300, 21500, 21505, "E423"),
                                          (2025, 23300, 23550, 23769, "E424")):
        midpoint = (low + high) / 2
        guidance_record.append({"fy": fy, "guidance_low": low, "guidance_high": high,
                                "guidance_source": source, "guidance_nature": "Management forecast published before the fiscal-year result; FY2023 was also previewed in October2022.",
                                "actual_revenue": actual, "actual_source": "K25 comparative income statement",
                                "guidance_midpoint": midpoint, "actual_minus_midpoint": actual - midpoint,
                                "actual_vs_midpoint": actual / midpoint - 1,
                                "formula": "midpoint=(low+high)/2; deviation=actual/midpoint-1"})
    return {
        "schema": "adbe_review_math_v1", "as_of": "2026-12-08", "ticker": "ADBE",
        "units": {"money": "MUSD", "shares": "millions", "price": "USD/share", "rates": "decimal; pp explicitly labeled"},
        "new_stress_horizon": {"start": "2026-12-07", "end": "2031-12-07", "calendar_years": 5,
                               "basis": "Five calendar anniversaries, terminal price informed by FY2031 operating assumptions. Price return before taxes, fees, FX and any dividends."},
        "sources": SOURCES, "inputs": inputs, "historical_rows": history,
        "historical_normalization_notes": ["Observed data are not normalized cash taxes or maintenance capex.", "Historical market prices are separately sourced to Stock Analysis's Last Close Price row, not attributed to SEC financial statements. Market cap and EV are independently calculated from the displayed inputs.", "FY2024 Figma fee is added back once. Tax 22% is an analytical convention, not a claim that the nondeductible fee produced a tax benefit.", "Historical working-capital outflow is normalized to zero. Forecast WC is separately modeled.", "Operating lease liabilities are disclosed but excluded from EV because rent remains in EBIT.", "IDC is interest-adjusted and distinct from unlevered FCFF. Do not mix their multiples.", "FY-end common shares are rounded to millions and differ from weighted diluted EPS shares."],
        "historical_statistics": {"n": len(multiples), "mean": mean5, "median": median5, "sample_sd": sd5,
                                  "mean_minus_sd": mean5 - sd5, "mean_plus_sd": mean5 + sd5,
                                  "fy25_z_score": (anchor - mean5) / sd5, "fy25_vs_median": anchor / median5 - 1,
                                  "nature": "Descriptive fiscal observations, not probabilities or intrinsic values."},
        "latest_proxy": {"net_debt": net_debt, "ev": ev_proxy, "multiple_to_fy25_idc": multiple_proxy,
                         "formula": "(214.91*389.2+6363-4359-1280)/7373.46",
                         "warning": "Dec2026 price, Sep2026 shares, Aug2026 balance and FY2025 FCF: mixed-date diagnostic, not spot EV/TTM FCF.",
                         "archived_base_multiple_recovery_vs_proxy": anchor / multiple_proxy - 1},
        "annual_model": annual, "legacy_scenarios": legacy,
        "legacy_notes": ["Archived target arithmetic is reproduced, not newly approved.", "100 M net interest is an original FY2031 assumption; annual IDC before 2031 is an explicitly labeled constant-interest illustration.", "The old Bear is 80% of the positive-growth Base, not a capital-loss stress.", "Archived returns used 241.05 USD on 8 Oct 2026 and a five-year convention, not exact time to fiscal FY2031."],
        "dcf": {"baseline": baseline, "extra_reinvestment": extra,
                "extra_reinvestment_explicit_period_only": temporary_extra,
                "wacc_g_sensitivity": wacc_g,
                "nature": "Illustrative present-value DCF, not FY2031 price targets or independent validation of optimistic operating assumptions.",
                "terminal_correction": "The recovered equations produce 516.519179 USD with debt 750 M and shares 380.396020 M. The earlier 515.97 USD statement is not reproduced.",
                "reinvestment_terminal_note": "FY2027-31 deduct 0.3% sales plus 500 M M&A per year; the lower last-year net flow also grows at 3% in perpetuity. This is a persistent stress, not just five temporary expenses."},
        "operating_downside_stresses": stress_cases,
        "downside_notes": ["Designed stresses without assigned probabilities; they are not new fair-value targets or worst-case bounds.", "Thirty-percent EBIT margin versus 9M FY2026 represents material deterioration, with no claimed measured causal elasticity.", "Four hundred million shares implies modest net dilution relative to 389.2 M; it must not be described as literally constant shares.", "A simultaneous cash-flow shock and multiple compression tests two distinct assumptions. It is not an automatic causal haircut applied twice."],
        "fcf_multiple_sensitivity": {"net_debt": v("stress_debt"), "shares": v("stress_shares"), "cells": matrix,
                                    "nature": "Analyst-selected axes isolate cash-flow and exit-pricing sensitivity; no scenario probabilities."},
        "facts_and_calculations": facts,
        "guidance_track_record": guidance_record,
        "model_risks": {"base_revenue_cagr_fy26_31": prod(1 + g for g in v("growth_fy27_31")) ** .2 - 1,
                        "base_margin_improvement_vs_9m26_pp": 100 * (v("ebit_margin_fy31") - 7010 / 19776),
                        "margin_stress_vs_9m26_pp": 100 * (v("stress_ebit_margin") - 7010 / 19776),
                        "stress_shares_change_vs_observed": v("stress_shares") / v("shares_spot") - 1,
                        "two_pp_margin_shock_price_impact": final["revenue"] * .02 * (1 - v("tax_rate")) * anchor / base_shares,
                        "capital_allocation": "Terminal debt and shares need a full annual cash reconciliation. An illustrative single-year buyback budget does not establish funding. Do not subtract gross dilution-offsetting buybacks from a cash-budget starting point that already expenses SBC without reconciling its noncash addback."},
    }


if __name__ == "__main__":
    print(json.dumps(calculate(), ensure_ascii=False, indent=2))
