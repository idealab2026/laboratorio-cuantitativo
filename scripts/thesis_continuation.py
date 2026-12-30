"""Paired post-exit tests. The evaluator is also embedded in the reproducible report."""
from math import isclose, isfinite, prod
from statistics import median

VERSION = "G02.02/2026-12-29.1"


def insist(ok, message):
    if not ok:
        raise ValueError(f"{VERSION} · {message}")


def numeric(value):
    return type(value) in (float, int) and isfinite(value)


def describe(record, fields):
    for key in fields.split():
        value = record.get(key)
        insist(isinstance(value, str) and len(value.strip()) >= 12 and len(set(value.split())) >= 3, key)


def validate_plan(plan):
    c = plan.get("continuation")
    insist(isinstance(c, dict) and c.get("version") == VERSION, "falta plan de continuidad")
    describe(c, "basis evidence timing residual shock up down contrary trigger limits pricing")
    insist(len({c[k].strip() for k in ("up", "down", "contrary")}) == 3, "contrastes repetidos")
    insist(c.get("base") == "sales" and c.get("method") == "incremental"
           and c.get("rule") in ("rate", "delta", "fade"), "regla no reproducible")
    insist(all(type(c[k]) is int for k in ("short","duration","long"))
           and 0 < c["short"] < c["duration"] < c["long"], "duración sin ambas alternativas")
    insist(all(numeric(c[k]) for k in ("lowerTerminal","terminal","upperTerminal","step"))
           and -1 < c["lowerTerminal"] < c["terminal"] < c["upperTerminal"] and c["step"] > 0,
           "continuidad sin dos signos")
    insist(set(c["matched"]) == set(plan["businesses"]), "negocios sin comparación")
    for record in [c, *c["matched"].values()]:
        refs = record.get("refs")
        insist(isinstance(refs,list) and len(set(refs)) >= 2 and set(refs) <= plan["sources"].keys(),
               "fuentes de la continuidad")
    for name, row in c["matched"].items():
        describe(row, "positive negative test exposure reason sector")
        linked = plan["valuation"]["groups"][plan["businesses"][name]["benchmark"]]
        insist(row.get("sector") == linked["universe"], name + " · universo no emparejado")
        insist(row["positive"] != row["negative"], name + " · signos sin refutación")
    for group in plan["valuation"]["groups"].values():
        ref = group["reference"]
        insist(len(ref) == 5 and all(numeric(v) for v in ref) and ref[4] == c["duration"],
               "referencia no homologable")
        for label, r in group["cases"].items():
            years = dict(low=c["short"], central=c["duration"], high=c["long"])
            insist(r["years"] == years[label] and r["cost"] > c["upperTerminal"]
                   and r["roi"] > 0, "duración o coste incompatible")
            if "maturity" in plan:
                continue
            insist(isclose(r["investment"], r["growth"]/r["roi"], abs_tol=1e-8), "reinversión")
    if "maturity" in plan:
        check_maturity(plan)
    if "backtest" in c:
        history = c["backtest"]
        companies = {plan["ticker"]} | {r["issuer"] for group in plan["valuation"]["groups"].values()
                                    for r in group["current"]}
        insist(companies == set(history["sales"]), "muestra distinta del emisor y sus pares")
        first = history.get("firstYear", 2021)
        length = plan["baseYear"]-first
        insist(type(first) is int and length >= 3, "años de contraste")
        expected = set()
        for company, series in history["sales"].items():
            insist(len(series) == length and all(numeric(x) and x > 0 for x in series),
                   "serie anual incompleta o inválida")
            for j in range(1,length-1):
                for years in range(1,min(c["short"],length-j-1)+1):
                    expected.add((company,first+j,years))
        seen = set()
        for row in history["rows"]:
            key = row["name"], row["start"], row["years"]
            insist(key not in seen and row["years"] > 0 and
                   row["start"]+row["years"] < plan["baseYear"], "ventana histórica")
            seen.add(key)
            sales = history["sales"][row["name"]]
            j = row["start"] - history.get("firstYear", 2021)
            n = row["years"]
            insist(0 < j < len(sales)-n, "origen histórico")
            level = sales[j]
            g = level/sales[j-1]-1
            actual = sales[j+n]
            predicted = [level*(1+g)**n, level+n*(level-sales[j-1]),
                         level*prod(1+g+(c["terminal"]-g)*i/(c["duration"]+1) for i in range(1,n+1))]
            insist(same_tree([actual,predicted,[abs(x/actual-1) for x in predicted]],
                             [row["real"],row["estimate"],row["error"]]), "reproducción del contraste")
        insist(seen and seen == expected, "muestra vacía o parcial")
    else:
        describe(c, "missingHistory substitute")
    return c


def same_tree(a, b):
    if isinstance(a, dict):
        return isinstance(b, dict) and a.keys() == b.keys() and all(same_tree(a[k],b[k]) for k in a)
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(same_tree(x,y) for x,y in zip(a,b))
    if numeric(a):
        return numeric(b) and isclose(a,b,abs_tol=1e-9,rel_tol=1e-9)
    return type(a) is type(b) and a == b


def continuation_path(g, n, terminal, rule):
    if rule == "rate":
        return [g]*n
    if rule == "delta":
        return [g/(1+i*g) for i in range(1,n+1)]
    insist(rule == "fade", "curva sin soporte")
    return [g+(terminal-g)*i/(n+1) for i in range(1,n+1)]


def flow_value(path, cost, roi, terminal, unit, stable_roi):
    insist(cost > terminal and stable_roi > terminal and roi > 0 and unit > 0, "residual inviable")
    value, weight = 0., 1.
    for rate in path:
        insist(numeric(rate) and rate > -1, "tasa inválida")
        weight *= (1+rate)/(1+cost)
        value += weight*(1-rate/roi)
    return unit*(value+weight*(1+terminal)*(1-terminal/stable_roi)/(cost-terminal))


CAPITAL_VERSION = "G02.02/2026-12-30.1"


def normalized_cash(rates, cost, perpetual, capital, explicit=False):
    """Annual net fixed investment on closing profit and working capital on the change."""
    net = capital['netFixed']
    working = capital['working']
    unit = capital['afterTax']
    insist(cost > perpetual and unit > 0, 'perpetuidad no financiable')
    factor, last, discount = 0., 1., 1.
    for rate in rates:
        level = last*(1+rate)
        flow = level*(unit-net) - working*(level-last)
        insist(flow > 0, 'financiación de la trayectoria')
        discount /= 1+cost
        factor += discount*flow
        last = level
    tail = discount*last*((1+perpetual)*(unit-net)-working*perpetual)/(cost-perpetual)
    return factor if explicit else factor+tail


def curve(rates, terminal, length):
    end = rates[-1]
    return list(rates)+[end+(terminal-end)*i/(length+1) for i in range(1,length+1)]


def paired(plan, group, market, issuer, n, cost, terminal, rule='rate', extra=None,
           anchor=None, capital=None):
    spec = plan['maturity']
    cap = spec['capital'] if capital is None else capital
    length = spec['transition'] if extra is None else extra
    ref = group['reference']
    current = group['currentMedian'] if anchor is None else anchor
    def side(g):
        path = curve(continuation_path(g,n,terminal,rule), terminal, length)
        return path,normalized_cash(path,cost,terminal,cap)
    # The observed anchor and its economic denominator stay fixed in every shock.
    origin = normalized_cash(curve([ref[0]]*ref[4],spec['steady'],spec['transition']),
                             ref[3],spec['steady'],spec['capital'])
    rates, bench = side(market)
    path, own = side(issuer)
    sector = current*bench/origin
    # Measure the premium on the finite cash window. Including terminal cash
    # in BOTH ratios would cancel all sector-specific information.
    finite = normalized_cash(path,cost,terminal,cap,explicit=True)
    finite_bench = normalized_cash(rates,cost,terminal,cap,explicit=True)
    premium = finite/finite_bench-1
    return dict(sectorPath=rates,issuerPath=path,sector=sector,excess=sector*premium,
                multiple=sector*(1+premium),premium=premium,reference=origin,own=own,
                benchmark=bench,explicit=finite,explicitSector=finite_bench)


def check_maturity(plan):
    m = plan.get('maturity', {})
    insist(m.get('version') == CAPITAL_VERSION, 'falta decisión de madurez')
    c = plan['continuation']
    describe(m, 'timeline decision rationale terminalEvidence marketChoice payout trigger uncertainty')
    insist(m['steady'] == c['terminal'] and all(type(m[k]) is int for k in
           ['transition','slower','faster']) and 0 < m['faster'] < m['transition'] < m['slower'],
           'transición sin contraste gradual')
    cap = m['capital']
    describe(cap,'reason operating expensed doubleCount alternative funding')
    insist(all(numeric(cap[k]) for k in ['netFixed','working','afterTax','gross','replacement',
                                         'margin','tax','workingSales','legacyReturn']) and
           0 < cap['margin'] <= 1 and 0 <= cap['tax'] < 1 and cap['legacyReturn'] > 0 and
           cap['gross'] >= cap['replacement'] >= 0 and cap['workingSales'] >= 0 and
           same_tree([cap['netFixed'],cap['working'],cap['afterTax']],
                     [(cap['gross']-cap['replacement'])/cap['margin'],
                      cap['workingSales']/cap['margin'],1-cap['tax']]), 'base de inversión y fiscalidad')
    insist(set(m['external'])==set(plan['businesses']), 'especialización por actividad')
    for key, x in m['external'].items():
        describe(x,'perimeter bias mechanism')
        src = plan['sources'][x['ref']]
        insist(src.get('url','').startswith('https://') and x['from'] < x['end'] and
               type(x['end']) is int and x['end'] > plan['baseYear'] and
               all(numeric(x[t]) and x[t] > 0 for t in ('opening','closing','rate')) and
               abs((x['closing']/x['opening'])**(1/(x['end']-x['from']))-1-x['rate']) < .002,
               key+' · previsión externa sin conciliar')
    estimates = m['estimates']
    describe(estimates,'basis revisions limitations impact contributors')
    insist(estimates['ref'] in plan['sources'] and estimates['period']>plan['baseYear'] and
           all(numeric(x) and x>0 for k in ('consensus','independent')
               for x in (estimates[k]['sales'],estimates[k]['eps'])) and
           estimates['independent']!=estimates['consensus'], 'consenso o contraste individual')
    track=m['management']
    describe(track,'scope decision risk')
    insist(track['ref'] in plan['sources'] and track['annual'] and track['quarters'] and
           all(row['release']<=plan['asOf'] and row['guidance']<row['release'] and
               row['low']<=row['high'] and row['actual']>0 and
               same_tree(row['error'],row['actual']/((row['low']+row['high'])/2)-1)
               for row in track['quarters']), 'guía o error realizado')
    insist(len({r['release'] for r in track['quarters']})==len(track['quarters']) and
           track['open']['actual'] is None and len(track['open']['steps'])>=2,
           'periodo abierto o repetición de guía')
    h=m['analogues']
    describe(h,'scope exclusion bridge')
    insist(h['expected']==len(h['rows']) and h['rows'] and
           len(set((x['issuer'],x['date']) for x in h['rows']))==h['expected'],
           'ventanas seleccionadas parcialmente')
    chosen=[]
    for x in h['rows']:
        keep=h['gMin']<=x['growth']<=h['gMax'] and h['mMin']<=x['margin']<=h['mMax']
        insist(x['publication']<=x['date']<=plan['asOf'] and x['ref'] in plan['sources']
               and x['include'] is keep and x['ebit']>0 and same_tree(x['multiple'],x['ev']/x['ebit']),
               'filtro histórico o múltiplo')
        if keep:
            chosen.append(x['multiple'])
    insist(chosen and same_tree([len(chosen),min(chosen),median(chosen),max(chosen)],h['summary']),
           'resumen de muestra histórica')
    for group in plan['valuation']['groups'].values():
        for case in group['cases'].values():
            x=case['growth']
            observed=paired(plan,group,x,x,case['years'],case['cost'],m['steady'],c['rule'],
                            anchor=group[case['anchor']+'Median'])
            insist(same_tree(observed['sector'],case['multiple']) and
                   same_tree(case['investment'],(cap['netFixed']+cap['working']*x/(1+x))/cap['afterTax']),
                   'sector o intensidad de capital')
    return m


def evaluate_continuation(sector):
    p, rel, base = sector["plan"], sector["relative"], sector["exit"]["base"]
    c = validate_plan(p)
    groups = p["valuation"]["groups"]
    out = {}
    for key, item in rel["businesses"].items():
        group = groups[p["businesses"][key]["benchmark"]]
        ref = group["reference"]
        unit = item.get("cashPerUnit")
        stable = item.get("stableReturn")
        insist(numeric(unit) and numeric(stable) and unit > 0 and stable > c["upperTerminal"],
               "convertir el denominador nativo a flujo disponible")
        ref_value = flow_value(continuation_path(ref[0],ref[4],c["terminal"],c["rule"]),
                               ref[3],ref[2],c["terminal"],unit,stable)
        rows = sector["paths"][key]["rows"]
        insist(rows[-2]["sales"] > 0, "base sin continuidad, documentar una referencia válida")
        own = rows[-1]["sales"]/rows[-2]["sales"]-1
        scenarios = {}
        for label, r in group["cases"].items():
            market = r["growth"]
            lift = group[r["anchor"]+"Median"]/ref_value
            def trial(rate=market, issuer=own, n=r["years"], terminal=c["terminal"], rule=c["rule"]):
                if "maturity" in p:
                    return paired(p,group,rate,issuer,n,r['cost'],terminal,rule,anchor=group[r['anchor']+'Median'])
                def side(g):
                    path = continuation_path(g,n,terminal,rule)
                    return path, flow_value(path,r["cost"],r["roi"],terminal,unit,stable)
                rates, benchmark = side(rate)
                series, own_value = side(issuer)
                level = lift*benchmark
                incremental = own_value-benchmark
                insist(level > 0 and level+incremental > 0, "múltiplo inviable")
                return dict(sectorPath=rates, issuerPath=series, sector=level, excess=incremental,
                            multiple=level+incremental, premium=incremental/level)
            initial = trial()
            result = item["cases"][label]
            insist(same_tree(initial["sector"],r["multiple"]) and
                   same_tree(initial["issuerPath"],result["growth"]) and
                   same_tree(initial["multiple"],result["multiple"]) and
                   same_tree(initial["premium"],result["premium"]), "asimetría o prima incoherente " + key)
            scenarios[label] = initial
            if label != "central":
                continue
            probes = {"central":initial, "short":trial(n=c["short"]), "long":trial(n=c["long"]),
                      "lower":trial(terminal=c["lowerTerminal"]), "upper":trial(terminal=c["upperTerminal"])}
            if "maturity" in p:
                for name, length in (("abrupt",0),("faster",p["maturity"]["faster"]),("slower",p["maturity"]["slower"])):
                    probes[name] = paired(p,group,market,own,r["years"],r["cost"],c["terminal"],c["rule"],length)
            for rule in ("rate","delta","fade"):
                probes[rule] = trial(rule=rule)
            for sign, side in ((-1,"Down"),(1,"Up")):
                shock = sign*c["step"]
                moved = trial(rate=market+shock)
                other = trial(issuer=own+shock)
                moved["fixed"] = moved["sector"]*(1+initial["premium"])
                for test in (moved,other):
                    insist(not isclose(test["multiple"],initial["multiple"],rel_tol=1e-6),
                           "cancelación de mercado o de emisor")
                insist(not isclose(moved["sector"],initial["sector"],rel_tol=1e-6),
                       "perturbación sectorial inerte")
                moved["passThrough"] = ((moved["multiple"]-initial["multiple"])/
                                        (moved["sector"]-initial["sector"]))
                probes["market"+side] = moved
                probes["issuer"+side] = other
                probes["both"+side] = trial(rate=market+shock,issuer=own+shock)
        out[key] = dict(cases=scenarios, probes=probes)
    totals = {}
    for name in probes:
        def aggregate(column):
            return sum(rel["businesses"][key]["basis"]*value["probes"][name][column]
                       for key, value in out.items())/base["basis"]
        def price(m):
            return (base["basis"]*m+base["bridge"])/base["shares"]
        multiple = aggregate("multiple")
        totals[name] = dict(multiple=multiple, price=price(multiple), sector=aggregate("sector"))
        if name.startswith("market"):
            totals[name]["fixedPrice"] = price(aggregate("fixed"))
        if name.startswith(("issuer","market")):
            insist(not isclose(price(multiple), base["price"], rel_tol=1e-6), "cancelación consolidada")
    insist(same_tree(totals["central"]["price"],base["price"]), "puente de continuidad")
    record=dict(version=c["version"],segments=out,tests=totals)
    if "maturity" in p:
        record['capital']=capital_trace(sector,out,totals)
    return record


def capital_trace(sector, segments, probes):
    from datetime import date
    p, rel = sector['plan'], sector['relative']
    m, h = p['maturity'], p['horizon']
    c, cap, terms = p['continuation'], m['capital'], sector['capitalTerms']
    base = sector['exit']['base']
    start, end = date.fromisoformat(terms['start']),date.fromisoformat(terms['end'])
    duration = (end-start).days / 365.25
    insist(start.isoformat()==p['asOf'] and end.year==h and duration>0 and
           terms['price']>0 and terms['basic']>0, 'fechas o capital inicial')
    def settle(enterprise):
        value = enterprise+base['bridge']
        price = value/terms['basic']
        for _ in range(60):
            price = (value-sum(x['count']*max(0,price-x['strike']) for x in terms['rights']))/terms['basic']
        insist(price>0 and same_tree(value,price*terms['basic']+
            sum(x['count']*max(0,price-x['strike']) for x in terms['rights'])), 'derechos')
        return dict(enterprise=enterprise, price=price, shares=value/price,
                    cagr=(price/terms['price'])**(1/duration)-1)
    for probe in probes.values():
        probe['settled']=settle(base['basis']*probe['multiple'])
    insist(same_tree(probes['central']['settled']['price'],base['price']), 'acciones propias')
    def year(y, sales, before, market, legacy):
        earnings = sales*cap['margin']*cap['afterTax']
        gross = sales*cap['gross']
        replacement = sales*cap['replacement']
        working = (sales-before)*cap['workingSales']
        inv = gross-replacement+working
        old = (sales-before)*cap['margin']*cap['afterTax']/cap['legacyReturn']
        return dict(year=y,sales=sales,rate=sales/before-1,market=market,nopat=earnings,
                    gross=gross,depreciation=replacement,working=working,investment=inv,
                    previousRule=old,legacy=legacy,flow=earnings-inv+legacy)
    def turnover(i):
        return sum(v['rows'][i]['sales'] for v in sector['paths'].values())
    sales=turnover(-1)
    insist(same_tree(sales*cap['margin'],base['basis']), 'denominador de la inversión')
    timeline=[year(h,sales,turnover(-2),None,terms['legacy'][0])]
    insist(same_tree(timeline[0]['flow'],terms['lastFlow']), 'salto de base en el último año explícito')
    levels={key: path['rows'][-1]['sales'] for key,path in sector['paths'].items()}
    market_set=[segments[key]['cases']['central'] for key in levels]
    r={g['cases']['central']['cost'] for g in p['valuation']['groups'].values()}
    insist(len(r)==1, 'se requiere descuento consolidado conciliado')
    cost=r.pop()
    terminal=m['steady']
    n=c['duration']+m['transition']
    insist(len(terms['legacy'])==n+2 and terms['legacy'][-1]==0,'cola de derechos')
    for j in range(1,n+2):
        weighted=0
        for key,z in zip(levels,market_set):
            weighted+=levels[key]*(z['sectorPath']+[terminal])[j-1]
            levels[key]*=1+(z['issuerPath']+[terminal])[j-1]
        timeline.append(year(h+j,sum(levels.values()),sales,weighted/sales,terms['legacy'][j]))
        sales=sum(levels.values())
    pv=sum(x['flow']/(1+cost)**j for j,x in enumerate(timeline[1:-1],1))
    tail=timeline[-1]['flow']/(cost-terminal)/(1+cost)**n
    legacy=sum(x['legacy']/(1+cost)**j for j,x in enumerate(timeline[1:-1],1))
    insist(same_tree(sum(rel['businesses'][k]['basis']*z['cases']['central']['own']
                         for k,z in segments.items())+legacy,pv+tail), 'flujos y múltiplo desalineados')
    contrasts={}
    for key, path in sector['paths'].items():
        x=m['external'][key]
        until=min(h,x['end'])
        contrasts[key]=dict(end=until,index=path['rows'][0]['sales']*(1+x['rate'])**(until-p['baseYear']),
                            sales=path['rows'][until-p['baseYear']]['sales'])
    tests={}
    for name, scale, shock in [('light',.5,0),('heavy',2.,0),('cheap',1.,-.01),('dear',1.,.01)]:
        capital=dict(cap,netFixed=cap['netFixed']*scale,working=cap['working']*scale)
        enterprise=0
        for key,business in rel['businesses'].items():
            group=p['valuation']['groups'][p['businesses'][key]['benchmark']]
            row=group['cases']['central']
            growth=segments[key]['cases']['central']['issuerPath'][0]
            moved=paired(p,group,row['growth'],growth,c['duration'],cost+shock,terminal,
                         capital=capital,anchor=group[row['anchor']+'Median'])
            enterprise+=business['basis']*moved['multiple']
        tests[name]=settle(enterprise)
    estimates=m['estimates']
    own=turnover(estimates['period']-p['baseYear'])
    for name in ('consensus','independent'):
        tests[name]=dict(settle(base['basis']*base['multiple']*estimates[name]['sales']/own),
                         difference=own/estimates[name]['sales']-1)
    return dict(version=CAPITAL_VERSION,timeline=timeline,dated=duration,transition=pv,tail=tail,
                weight=tail/(pv+tail),legacy=legacy,dcf=settle(pv+tail),comparisons=contrasts,
                tests=tests)
