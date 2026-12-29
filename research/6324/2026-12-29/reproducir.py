"""6324 · Harmonic Drive Systems · MIDAS 9.4.7 · 29/12/2026.

Guarda este archivo junto a calculos.json y ejecuta python3 -I reproducir.py.
No requiere red ni librerías de terceros. Importes en millones de yenes salvo
el precio, el beneficio y el dividendo por acción. Cierres fiscales en marzo.
"""

import json
import math
from datetime import date
from pathlib import Path

START = date(2026, 12, 29)
EXIT = date(2031, 12, 31)
TERM = (EXIT - START).days / 365.25
PRICE = 7100
RESERVE = 5000
USES = ("industrial", "semis", "medico", "robotia", "aereo", "auto", "otros")
PAYMENTS = (1649.516, 1855.516, 1775.692, 1732.208, 1732.208, 1100)
LABELS = ("Adverso", "Central", "Favorable", "Extraordinario")


def require(ok, label):
    if not ok:
        raise ValueError("No concilia " + label)


def compare(row, **values):
    for key, value in values.items():
        require(math.isclose(row[key], value, rel_tol=1e-10, abs_tol=1e-7), key)


def scenario(model, idx, *, funding=True, extra_capex=0, reconcile=True):
    expected = model["cases"][idx]
    plan = model["ops"]
    group = model["sector"]["plan"]["valuation"]["groups"]["automatizacion"]
    multiple = group["cases"][plan["regime"][idx]]["multiple"]
    growth, marginal, wacc = (plan[k][idx] for k in ("g", "ron", "rate"))
    require(wacc > growth and marginal > growth and multiple > 0, "continuidad")
    issue = 6000 if funding and idx == 3 else 0
    cash, debt, equity = 20357, 10773, 83445
    minimum, equity_floor = cash, 1
    previous_sales = model["annual"][-1]["sales"]
    quarters = 0
    flows = []
    previous_dps = previous_shares = 0
    earnings_ok = True
    require(len(expected["rows"]) == 6 and len(expected["qtr"]) == 21, "calendario")
    for year in range(6):
        # El último tramo se anualiza para estimar la caja de abril a diciembre.
        base = min(year, 4)
        amounts = [v * (1 + growth if year == 5 else 1) for v in plan["sales"][idx][base]]
        sales = sum(amounts)
        profit = sales * plan["margin"][idx][base]
        pretax = profit - (200 if year == 0 else .015 * debt)
        earnings_ok = earnings_ok and pretax > 0
        income = pretax * (.72 if year == 0 else .70)
        depreciation = plan["depreciation"][idx][base]
        leases = 865 if year == 0 else 850
        wc = (sales - previous_sales) * plan["wc"][idx]
        capex = plan["capex"][idx][base] * (1 + extra_capex)
        if year == 5:
            capex = depreciation - leases + growth / marginal * profit * .70 - wc
        after_leases = income + depreciation - wc - capex - leases
        fcff = after_leases - income + .70 * profit
        shares = 96.3154 - 1.638685 + .01 * year + (issue / 4000 if year else 0)
        dps = 28 if not year else max(0, income / shares) * plan["pay"][idx]
        if year == 4:
            terminal_income, terminal_ebit = income, profit
        # En septiembre ya se conocen seis meses. El pago de diciembre de 2026
        # sale de la caja pero no corresponde al comprador del 29 de diciembre.
        periods = 4 if year else 2
        operating = (after_leases - (0 if year else 5875 - 2110 - 431)) / periods
        principal = PAYMENTS[year] / periods
        dividends = 0
        for q in range(1 if year else 3, 4 if year == 5 else 5):
            stamp = date(2027 + year - int(q < 4), (6, 9, 12, 3)[q - 1], (30, 30, 31, 31)[q - 1])
            payment = 0
            if q == 1:
                payment = 16 if year == 1 else previous_dps / 2
            elif q == 3:
                payment = dps / 2 if year else 12
            paid = payment * (previous_shares if q == 1 else shares) if year else (1136 if q == 3 else 0)
            if payment and year:
                flows.append(((stamp - START).days / 365.25, payment))
            raised = issue if year == 1 and q == 2 else 0
            dividends += paid
            cash += operating + raised - principal - paid
            debt -= principal
            minimum = min(minimum, cash)
            if reconcile:
                actual = expected["qtr"][quarters]
                require(stamp.isoformat() == actual["date"], "fecha de pago")
                compare(actual, cf=operating, raised=raised, repay=principal, div=paid, cash=cash, debt=debt)
            quarters += 1
        opening = equity if year else 80390.805
        equity += income * (.75 if year == 5 else 1) - (2986 if year == 0 else 0)
        equity += (issue if year == 1 else 0) - dividends
        if year < 5:
            equity_floor = min(equity_floor, equity / max(79401.665, opening))
        if reconcile:
            compare(expected["rows"][year], **dict(zip(USES, amounts)), sales=sales, ebit=profit,
                    bn=income, capex=capex, wc=wc, nocf=after_leases, fcff=fcff, shares=shares,
                    dps=dps, cash=cash, debt=debt, eq=equity, roe=2*income/(opening+equity))
        previous_sales, previous_dps, previous_shares = sales, dps, shares
    if minimum < RESERVE or equity_floor < .70 or not earnings_ok:
        return None, minimum
    price = terminal_income * multiple / shares
    next_profit = terminal_ebit * .70 * (1 + growth)**1.75
    enterprise = next_profit * (1 - growth / marginal) / (wacc - growth)
    discounted = (enterprise + cash - debt - RESERVE) / shares
    flows.append((TERM, price))

    def present(rate):
        return sum(amount / (1 + rate)**years for years, amount in flows)

    low, high = -.95, 10.
    for _ in range(90):
        mid = (low + high) / 2
        if present(mid) > PRICE:
            low = mid
        else:
            high = mid
    result = dict(px=price, mu=multiple, cagr=(price/PRICE)**(1/TERM)-1, c5=(price/PRICE)**.2-1,
                  entry=price/1.15**TERM, total=(low+high)/2, totalentry=present(.15), mincash=minimum,
                  final=shares, dcf=discounted, netcash=cash-debt-RESERVE)
    if reconcile:
        compare(expected, **result)
    return result, minimum


def main():
    model = json.loads(Path(__file__).with_name("calculos.json").read_text(encoding="utf-8"))
    compare(model, years=TERM)
    require([c["name"] for c in model["cases"]] == list(LABELS), "casos")
    print("Escenario        Salida      CAGR      TIR   Entrada 15%   Con pagos   Por flujos")
    for i, label in enumerate(LABELS):
        row, minimum = scenario(model, i)
        require(row is not None, label)
        print(f"{label:15} {row['px']:8.2f} {row['cagr']:9.2%} {row['total']:8.2%}"
              f" {row['entry']:11.2f} {row['totalentry']:11.2f} {row['dcf']:11.2f}")
    for change in (dict(funding=False), dict(extra_capex=.02)):
        row, minimum = scenario(model, 3, reconcile=False, **change)
        require(row is None and minimum < RESERVE, "suspensión sin fondos")
        print(f"Extraordinario suspendido con {change}. Caja mínima de {minimum:.2f} millones de JPY.")


if __name__ == "__main__":
    main()
