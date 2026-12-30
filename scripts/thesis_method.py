"""Cross-check outside research, the locked valuation rule and the published selection."""
import math
import re
from datetime import date
from urllib.parse import urlsplit

from thesis_contract import schema_digest, compact
from thesis_growth import number, same

VERSION = "G02.02/2026-12-30.2"


def check(ok, reason):
    if not ok:
        raise ValueError(f"{VERSION} · {reason}")


def narrative(t):
    return isinstance(t, str) and len(set(t.lower().split())) >= 5


def validate(plan):
    rule = plan.get('methodReview', {})
    check(rule.get('version') == VERSION and rule.get('asOf') == plan['asOf'], 'plan previo de método')
    check(all(narrative(rule.get(k)) for k in ('purpose','choice','invalidate')), 'selección sin causa o sin refutación')
    check(rule.get('status') in ('conditional','forecast') and re.fullmatch('[A-Z]{3}',rule.get('unit','')), 'estado o moneda')
    check(set(rule) <= set('version asOf unit purpose selected methods choice invalidate status coverage observations searches'.split()),
          'resultado o selector adicional antes del precio')
    methods = rule['methods']
    check({'market','dcf'} <= methods.keys() and rule['selected'] in methods, 'faltan alternativas o selección')
    descriptions = set()
    check(len({compact(rule[k]).casefold() for k in ('purpose','choice','invalidate')})==3,
          'objetivo, criterio e invalidación indistinguibles')
    check(not re.search(r'(?i)^(mínimo|máximo|media|más (bajo|alto)|objetivo de (precio|rentabilidad))\b',
                        rule['choice'].strip()), 'elección mecánica')
    for key, case in methods.items():
        check(re.fullmatch('[a-z][a-z0-9_]*',key) and set(case)=={'reason','weakness'}, 'método o resultado previo')
        for s in case.values():
            check(narrative(s) and compact(s).casefold() not in descriptions, 'alternativas sin contraste específico')
            descriptions.add(compact(s).casefold())
    seen, issuers, kinds, metrics = set(), set(), set(), set()
    for x in rule['observations']:
        src = plan['sources'].get(x['source'], {})
        url = urlsplit(src.get('url',''))
        check(url.scheme=='https' and url.hostname and date.fromisoformat(src['available']) <= date.fromisoformat(plan['asOf'])
              and all(src.get(k) for k in ('locator','finding')), 'fuente externa ausente o posterior')
        k = x['kind']
        check(set(x)==set('kind source provider metric period unit value count action reason'.split()),
              'observación incompleta o selector añadido')
        check(url.hostname.lower().removeprefix('www.') not in ('localhost','127.0.0.1')
              and not url.username and not url.password, 'URL externa no válida')
        check(k in ('consensus','independent','proxy') and x['provider'].strip() and x['metric'] and x['unit']
              and number(x['value']) and type(x['count']) is int and x['count']>=1 and
              (k!='consensus' or x['count']>1), 'panel, autor o magnitud sin identificar')
        check(x['action'] in ('use','test','control') and narrative(x['reason']), 'impacto sin explicar')
        check(isinstance(x['period'],str) and re.fullmatch(r'\d{4}(-\d{4}|-\d\d-\d\d)?|\d+m',x['period']),
              'ejercicio o plazo sin identificar')
        if len(x['period'])==10:
            check(date.fromisoformat(x['period'])<=date.fromisoformat(plan['asOf']), 'fecha de observación')
        if x['metric']=='target':
            check(x['action']=='control','un objetivo de cotización no puede fijar el presupuesto')
        key = (url.hostname.lower().removeprefix('www.'),url.path.rstrip('/'),x['period'],x['metric'])
        check(key not in seen, 'observación duplicada')
        seen.add(key)
        issuers.add((url.hostname.lower().removeprefix('www.'),compact(x['provider']).casefold(),k))
        kinds.add(k)
        metrics.add(x['metric'])
    check({'sales','eps'} <= metrics and metrics.intersection(('fair','target','valuation')),
          'falta contraste operativo, por acción o de valoración')
    if rule['coverage']=='panel':
        check({'consensus','independent'} <= kinds and any(
              a!=b and p!=q for a,p,c in issuers for b,q,d in issuers
              if c=='consensus' and d=='independent'), 'falta investigación independiente del panel')
    else:
        check(rule['coverage']=='limited' and rule['status']=='conditional' and 'proxy' in kinds and
              len(set(rule.get('searches',[])))>=2 and all(narrative(s) for s in rule['searches']),
              'cobertura insuficiente sin búsqueda, sustituto y suspensión')
    return rule


def settle(terms, value):
    check(number(value) and value>0 and terms['basic']>0, 'capital sin continuidad')
    lo, hi = 0., value/terms['basic']
    for _ in range(90):
        px = (lo+hi)/2
        paid = px*terms['basic']+sum(x['count']*max(0,px-x['strike']) for x in terms['rights'])
        if paid > value:
            hi = px
        else:
            lo = px
    check(same(paid,value), 'derechos')
    return px


def measures(s):
    rule = validate(s['plan'])
    t, b = s['capitalTerms'],s['exit']['base']
    capital = s['continuity']['capital']
    horizon = (date.fromisoformat(t['end'])-date.fromisoformat(t['start'])).days/365.25
    values = {'market':b['basis']*b['multiple'], 'dcf':capital['dcf']['enterprise']}
    if 'additive' in rule['methods']:
        rel=s['relative']
        from thesis_continuation import paired
        bench=0.
        for key,z in rel['businesses'].items():
            group=s['plan']['valuation']['groups'][s['plan']['businesses'][key]['benchmark']]
            row=group['cases']['central']
            k=row['growth']
            bench+=z['basis']*paired(s['plan'],group,k,k,row['years'],row['cost'],s['plan']['maturity']['steady'])['benchmark']
        values['additive']=values['dcf']-capital['legacy']-bench+b['basis']*rel['cases']['central']['sector']
    for name in set(rule['methods'])-values.keys():
        parts=s['methodComponents'][name]
        check(parts and all(number(x['amount']) and narrative(x['basis']) and x['ref'] in s['plan']['sources']
                            for x in parts), 'descomposición especial')
        values[name]=sum(x['amount'] for x in parts)
    results={}
    for name,ev in values.items():
        px=settle(t,ev+b['bridge'])
        results[name]=dict(price=px,multiple=ev/b['basis'],shares=(ev+b['bridge'])/px,
                           cagr=(px/t['price'])**(1/horizon)-1,entry15=px/1.15**horizon)
    return results


def validate_results(sector, record):
    rule=validate(sector['plan'])
    report=sector.get('methodResult',{})
    check(report.get('plan')==schema_digest(rule) and report.get('selected')==rule['selected'], 'cambio de método')
    methods=measures(sector)
    check(set(methods)==set(report['methods']), 'contraste omitido')
    for key,m in methods.items():
        check(all(same(report['methods'][key].get(k),v) for k,v in m.items()), 'resultado de '+key)
    chosen=methods[rule['selected']]
    if 'currency' in record:
        check(record['currency']==rule['unit'],'moneda de valoración distinta')
    if 'recordedPrice' in record and record.get('priceDate')==record.get('referenceDate'):
        check(same(record['recordedPrice'],record['referencePrice']),'precio divergente para la misma sesión')
    check(any(x['action'] in ('use','test') for x in rule['observations']),
          'ninguna hipótesis contrastada con el exterior')
    check(all(same(record.get(k),v) for k,v in [('baseTarget',chosen['price']),('baseCagr',100*chosen['cagr']),
          ('priceFor15',chosen['entry15'])]), 'la ficha no refleja la elección')
    check(rule['status']!='conditional' or 'suspendida' in record['valuationStatus'].lower(), 'previsión no suspendida')
    check(all(narrative(report.get(k)) for k in ('reconciliation','counter','limits')), 'motivación o sensibilidad')
    rows=report['comparisons']
    check(len(rows)==len(rule['observations']), 'observaciones sin conciliar')
    totals={}
    for path in sector['paths'].values():
        for r in path['rows']:
            totals[str(r['year'])]=totals.get(str(r['year']),0)+r['sales']
    for x,y in zip(rule['observations'],rows):
        check(y['source']==x['source'] and y['period']==x['period'] and y['metric']==x['metric'] and
              narrative(y['bridge']), 'base no reconciliada')
        if x['metric']=='sales' and x['period'] in totals:
            check(same(y['own'],totals[x['period']]),'ventas divergentes')
        if y['own'] is None:
            check(x['action']=='control' and y['difference'] is None and narrative(y.get('incompatible')),
                  'incompatibilidad no explicada')
        else:
            check(number(y['own']) and same(y['difference'],y['own']-x['value']) and
                  (x['action']!='use' or same(y['own'],x['value'])), 'diferencia externa o adopción')
    for k in ('lower','upper'):
        test=report['stress'][k]
        check(narrative(test['cause']) and number(test['price']) and test['price']>0 and
              (test['price']<chosen['price'] if k=='lower' else test['price']>chosen['price']),
              'falta estrés de ambos signos')
    check(number(report['externalPrice']) and report['externalPrice']>0 and narrative(report['externalBasis']),
          'escenario externo sin cuantificar')
    check(same(report['premium'], methods['dcf']['multiple']/sector['relative']['cases']['central']['sector']-1),
          'prima de los flujos sobre el sector')
    scenarios=report['scenarios']
    for k in ('ref','external','short','long','discountDown','discountUp'):
        z=scenarios[k]
        path=z['rows']
        t=sector['capitalTerms']
        y0=int(t['end'][:4])
        base=next(q for q in path if q['year']==y0)
        later=[q for q in path if q['year']>y0]
        check(later and [q['year'] for q in later]==list(range(y0+1,y0+len(later)+1))
              and same(base['sales'],z['sales']) and same(base['ebit'],z['ebit'])
              and number(z['bridge']),
              'puente de escenario '+k)
        r=z['r']
        terminal=later[-1]
        check(r>terminal['growth'], 'perpetuidad')
        tail=terminal['funds']/(r-terminal['growth'])/(1+r)**(len(later)-1)
        ev=tail+sum(q['funds']/(1+r)**(q['year']-y0) for q in later[:-1])
        px=settle(t,ev+z['bridge'])
        check(same(z['methods']['flujos']['price'],px) and same(z['weight'],tail/ev)
              and same(z['methods']['flujos']['mult'],ev/z['ebit']),
              'valoración no reproducible '+k)
    ref=scenarios['ref']
    check(all(same(totals[str(q['year'])],q['sales']) for q in ref['rows'] if q['year']<=y0)
          and same(ref['bridge'],sector['exit']['base']['bridge']) and
          same(ref['methods']['flujos']['price'],methods['dcf']['price']), 'escenario de partida')
    check(scenarios['discountDown']['r'] < ref['r'] < scenarios['discountUp']['r']
          and all(scenarios[name]['rows']==ref['rows'] and same(scenarios[name]['bridge'],ref['bridge'])
                  for name in ('discountDown','discountUp')), 'no se aísla el descuento')
    check(len(scenarios['short']['rows'])<len(ref['rows'])<len(scenarios['long']['rows']),
          'duraciones sin contraste')
    check(same(report['externalPrice'],scenarios['external']['methods']['flujos']['price'])
          and (rule['selected']!='dcf' or
               (same(report['stress']['lower']['price'],scenarios['short']['methods']['flujos']['price'])
                and same(report['stress']['upper']['price'],scenarios['long']['methods']['flujos']['price']))),
          'escenario externo o de duración ajeno al cálculo')
    if sector['plan'].get('ticker')=='PLTR':
        check(all(same(z['bridge'],next(q['cash'] for q in z['rows'] if q['year']==y0)-.05*z['sales']+185.383-117.119)
                  for z in scenarios.values()), 'reserva y caja PLTR')
    for obs,comp in zip(rule['observations'],rows):
        if obs['metric']=='salesCAGR' and obs['action']=='test':
            start,end=map(int,obs['period'].split('-'))
            actual=next(q['real'] for q in sector['plan']['maturity']['management']['annual']
                        if q['fy']==start and q['metrica']=='Ingresos')
            for key,expected in [('ref',comp['own']),('external',obs['value'])]:
                sales=next(q['sales'] for q in scenarios[key]['rows'] if q['year']==end)
                check(same((sales/actual)**(1/(end-start))-1,expected), 'crecimiento ajeno al panel')
    return chosen


def visible(sector,sections):
    rule=sector['plan']['methodReview']
    proof=sector['methodResult']
    def mark(section,key,expected):
        root=sections['sub-'+section]
        hits=[q for q in root.all('span','td') if q.attrs.get('data-method')==key]
        check(len(hits)==1 and compact(hits[0].text)==compact(expected), 'contraste visible '+key)
        node=hits[0]
        while node:
            check(not set(node.attrs).intersection(('hidden','aria-hidden','style','inert'))
                  and not set(node.attrs.get('class','').split()).intersection(('hidden','sr-only','visually-hidden')),
                  'contraste oculto')
            node=node.parent
    def fmt(x):
        return f'{x:.2f}'.replace('.',',')
    mark('9-4','choice',rule['choice'])
    mark('9-4','invalidate',rule['invalidate'])
    mark('9-4','bridge',proof['reconciliation'])
    for i,x in enumerate(rule['observations']):
        mark('9-1','source-'+str(i),x['provider']+' · '+x['period']+' · '+fmt(x['value'])+' '+x['unit'])
    for k,m in proof['methods'].items():
        mark('9-4',k,fmt(m['price']))
        mark('9-4',k+'-rate',fmt(100*m['cagr']))
    mark('9-4','external',fmt(proof['externalPrice']))
    mark('9-5','selected',fmt(proof['methods'][rule['selected']]['price']))
    mark('13-2','return',fmt(100*proof['methods'][rule['selected']]['cagr']))
