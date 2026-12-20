"""META. Ejecutar python3 mercado.py junto a modelo.py, observado.json y credito.json.
Unidades en millones de USD y de acciones. Fecha bursátil 14/12/2026. Cierre 31/12/2031.
Los escenarios laterales son hipótesis. La selección central ignora el objetivo de retorno.
"""
import json, statistics, math
from pathlib import Path
from modelo import res, cases, N, REF

def seleccionar(rows):
    sample=[r for r in rows if r['cap']>=.30 and r['growth']>0 and r['margin']>=.30]
    if len(sample)<4: raise ValueError('Muestra insuficiente')
    return round(statistics.median(r['ev']/r['op'] for r in sample)),[r['q'] for r in sample]

def precio(a,m):
    x=a['years'][-1]
    if a['first'] or min(a['sh'],x['eb'],x['norm'],m)<=0:
        return None
    ev=x['eb']*m
    if ev<=a['nd']:return None
    return (ev-a['nd'])/a['sh']

def ejecutar():
    hist=json.loads((Path(__file__).parent/'observado.json').read_text())
    base,sample=seleccionar(hist['quarterly'])
    result=[]
    for name,m in zip(cases,[15,base,22,24]):
        a=res(name)
        x=a['years'][-1]
        p=precio(a,m)
        if p is None: raise ValueError('Revisar financiación de '+name)
        ev=x['eb']*m
        for y in a['years']:
            assert abs(y['start']+y['fcf']+y['eq']+y['bridge']+y['raised']-y['mat']-y['pref']-y['div']-y['costs']-y['cash'])<1e-5
        assert all(t['low']>=19999.999 for t in a['months']) and len(a['months'])==63
        assert math.isclose(a['sh'],2556.241253+46+20+sum(t['rsu'] for t in a['years']))
        assert math.isclose(p*a['sh'],ev-a['nd'])
        assert math.isclose(a['value']*a['sh']+a['nd'],sum(r['pv'] for r in a['transition'])+a['resid'])
        result.append(dict(name=name,m=m,ebit=x['eb'],ev=ev,norm=x['norm'],netCash=-a['nd'],shares=a['sh'],p=p,cagr=(p/REF)**(1/N)-1,five=(p/REF)**.2-1,entry=p/1.15**N,dcf=a['value'],annual=a['annual'],funding=a['new'],coverage=min(t['low']for t in a['months'])))
    tests={}
    for k,kw in [('Sin crédito',dict(borrow=0)),('Techo de 40000',dict(borrow=40000)),('Sin venta',dict(forward=False)),('Inversión +5 pp',dict(cd=5)),('Crédito a demanda',dict(programa=False)),('Sin mejora RL',dict(rl=19193)),('Tipo alto',dict(w=.105)),('Tipo bajo',dict(w=.085)),('Plan medio',dict(q4=74500)),('Precio +2 pp',dict(pd=2)),('Volumen -2 pp',dict(vd=-2)),('Margen -1 pp',dict(md=-1)),('Conversión mínima',dict(conv=1.362)),('Precio anterior alterado',dict(ref=10)),('Adelanto de caja restringida',dict(extra=30000))]:
        a=res(**kw)
        tests[k]=dict(first=a['first'],p=precio(a,base),dcf=a['value'])
        assert bool(a['first'])==(precio(a,base) is None)
    assert tests['Sin crédito']['p'] is None and tests['Sin venta']['p'] is None
    assert tests['Precio anterior alterado']['p']==tests['Tipo bajo']['p']==result[1]['p']
    assert tests['Tipo bajo']['dcf']>result[1]['dcf']>tests['Tipo alto']['dcf']
    return dict(sample=sample,out=result,tests=tests,curve={m:precio(res(),m) for m in range(10,29)})
if __name__=='__main__':print(json.dumps(ejecutar(),ensure_ascii=False,indent=2,allow_nan=False))
