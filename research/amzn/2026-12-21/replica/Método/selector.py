"""AMZN 9.4.2 | decisión ciega 2026-12-21 UTC | corte 2026-12-18, EV 2031-12-31.

Solo operaciones. La elección termina en el valor de empresa. Véase previo.md.
No importa datos ni lee archivos. Importar con python3 -B.
"""
from math import ceil, fsum, isclose, isfinite

VERSION = "AMZN-942-R5-1"
CUTOFF = "2026-12-18"
EXIT = "2031-12-31"
FIELDS = ("name", "sales", "ebit", "da", "capital", "replacement", "life")
# Referencias condicionales si no hay mejor evidencia operativa por cohorte.
LIFE_AWS = 5.0
LIFE_STORES = 6.5


def _number(x, label):
    if type(x) not in (int, float) or not isfinite(x):
        raise ValueError(f"{label}: se necesita un número finito")
    return float(x)


def _suspended(reason):
    return dict(status="suspended", reason=reason, ev=None, fcf=None,
                multiple=None, units=[], version=VERSION, cutoff=CUTOFF, exit=EXIT)


def _survival(life, remaining):
    if not 1 <= life <= 100:
        raise ValueError("Revisar el plazo de renovación, en años")
    if remaining is None:
        return [1.0 - j / life for j in range(ceil(life))]
    # Fracción de la contribución original que termina cada año, desde 2032.
    if not isinstance(remaining, (list, tuple)) or not 1 <= len(remaining) <= ceil(life):
        raise ValueError("Las cohortes deben cubrir el plazo de renovación")
    weights = [_number(v, "remaining") for v in remaining]
    if min(weights) < 0 or not isclose(fsum(weights), 1.0, rel_tol=0, abs_tol=1e-10):
        raise ValueError("Las cohortes deben ser no negativas y sumar uno")
    return [fsum(weights[j:]) / fsum(weights) for j in range(len(weights))]


def _unit(row, r, tax, g):
    if not isinstance(row, dict) or set(row) not in (set(FIELDS), set(FIELDS) | {"remaining"}):
        raise ValueError(f"Se requieren exactamente {FIELDS} y, en su caso, remaining")
    name = row["name"]
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Unidad sin nombre")
    sales, ebit, da, k, m, life = [_number(row[f], f) for f in FIELDS[1:]]
    if min(sales, k, m) <= 0 or da < 0:
        raise ValueError(f"{name}: revisar ventas, capital, reposición o amortización")
    s = _survival(life, row.get("remaining"))
    n = (ebit + da - m) * (1 - tax)
    if n <= 0:
        raise ValueError(f"{name}: resultado recurrente insuficiente, modelar transición")
    excess = n - r * k
    duration = fsum(v / (1 + r)**t for t, v in enumerate(s, 1))
    # No premiar a una actividad deficitaria frente al coste del capital
    # suponiendo expansión o recuperación al renovar.
    below = excess < 0
    gi = 0.0 if below else g
    steady = n / k if below else r
    ev = n / r if below else k + excess * duration
    fcf = n - gi * k
    path = []
    for t, v in enumerate(s, 1):
        opening = k * (1 + gi)**(t - 1)
        profit = n if below else r * opening + excess * v
        net = gi * opening
        cash = profit - net
        path.append(dict(year=2031+t, capital_open=opening, surviving=v,
                         nopat=profit, net_investment=net, fcff=cash,
                         pv=cash / (1 + r)**t))
    closing = k * (1 + gi)**len(s)
    next_cash = (steady - gi) * closing
    tail = next_cash / (r - gi)
    check = fsum(item["pv"] for item in path) + tail / (1 + r)**len(s)
    if not all(map(isfinite, (ev, fcf, check))) or fcf <= 0 or ev <= 0:
        raise ValueError(f"{name}: revisar flujo recurrente o capital")
    if not isclose(ev, check, rel_tol=1e-11):
        raise ArithmeticError("El capital y la caja no concilian")
    return dict(name=name.strip(), sales=sales, ebit=ebit, da=da, replacement=m,
                capital=k, life=life, intensity=k/sales,
                nopat_reported_basis=ebit*(1-tax), replacement_delta=(da-m)*(1-tax),
                nopat=n, roic=n/k, spread=excess/k, excess=excess, duration=duration,
                below_cost=below, growth=gi, steady_roic=steady, reinvestment=gi*k,
                fcf=fcf, ev=ev, multiple=ev/fcf, path=path, next_fcff=next_cash,
                tail=tail, cash_check=check, perpetual_roic_ev=fcf/(r-gi),
                no_expansion_ev=n/r)


def select(units, *, rate, tax, funded, growth=0.02):
    """Unidades homogéneas en M USD. 'funded' tiene que ser True, sin coerción.

    'fcf' es el flujo normalizado de 2032, 'multiple' es EV/FCF de ese año.
    Una suspensión no equivale a una empresa sin valor.
    """
    if funded is not True:
        return _suspended("Falta demostrar continuidad y financiación")
    try:
        r = _number(rate, "rate")
        tax = _number(tax, "tax")
        g = _number(growth, "growth")
        if not (0 <= g < r < 1 and 0 <= tax < 1):
            raise ValueError("Exigir 0 ≤ g < r < 1 y 0 ≤ impuesto < 1")
        if not isinstance(units, (list, tuple)) or not units:
            raise ValueError("Faltan unidades")
        rows = [_unit(u, r, tax, g) for u in units]
        if len({u["name"].casefold() for u in rows}) != len(rows):
            raise ValueError("Unidad repetida")
        totals = {key: fsum(u[key] for u in rows) for key in
                  ("ev", "fcf", "capital", "sales", "nopat", "reinvestment",
                   "perpetual_roic_ev", "no_expansion_ev", "cash_check")}
        multiple = totals["ev"] / totals["fcf"]
        if not all(map(isfinite, (*totals.values(), multiple))):
            raise ValueError("Comprobar escala de los importes")
        return dict(version=VERSION, cutoff=CUTOFF, exit=EXIT, status="conditional",
                    rate=r, tax=tax, growth=g, units=rows, multiple=multiple, **totals)
    except (ValueError, ArithmeticError) as error:
        return _suspended(str(error))


def premium_test(result, premium):
    """Control posterior aislado. Prima relativa común, aplicada al EV de cada unidad."""
    if result.get("status") != "conditional":
        raise ValueError("Sin salida condicional")
    p = _number(premium, "premium")
    if p <= -1:
        raise ValueError("El factor de contraste debe ser positivo")
    r, tax = result["rate"], result["tax"]
    rows = []
    for u in result["units"]:
        target = u["ev"] * (1 + p)
        k = u["capital"]
        required = r * target if target < k else r*k + (target-k)/u["duration"]
        required_ebit = required/(1-tax) - u["da"] + u["replacement"]
        rows.append(dict(name=u["name"], required_nopat=required,
                         required_roic=required/k, required_ebit=required_ebit,
                         required_margin=required_ebit/u["sales"],
                         delta_ebit=required_ebit-u["ebit"],
                         required_fcf=required-(result["growth"]*k if target >= k else 0)))
    return dict(premium=p, units=rows, required_ebit=fsum(x["required_ebit"] for x in rows),
                required_fcf=fsum(x["required_fcf"] for x in rows))
