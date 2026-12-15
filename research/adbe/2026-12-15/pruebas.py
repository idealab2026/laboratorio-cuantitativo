"""Pruebas internas del modelo. Ejecutar python3 pruebas.py desde la carpeta descomprimida."""
import json,math,statistics
from pathlib import Path
from modelo import *
from copy import deepcopy
results={}
def check(label,condition):
 if not condition:raise AssertionError(label)
 results[label]=True
def eq(a,b):return abs(a-b)<1.e-7
for i,r in enumerate(H):
 check('Calendario '+r['p'],r['end']<r['event']<r['eventDate'] and r['event']<=r['pub']<r['date'] and r['sd']<=r['date'] if i!=20 else r['end']<r['event']<r['date'])
 check('Caja '+r['p'],eq(r['ev'],r['price']*r['shares']+r['debt']-r['cash']-r['inv']) and eq(r['n'],.78*r['ebit']+r['da']-r['maint']-r['wc']))
check('Múltiplo reciente',eq(M,(H[-3]['mult']+H[-2]['mult'])/2))
check('Ingresos y costes 2026',R['sales']==25871+333+438 and R['sales']-2955-4829-7309-1971-150==R['ebit'])
check('FCF FY26',R['c']==7646+2802-180-50==10218)
check('Margen del plan',eq(B['annual'][0]['op'],.355) and eq(B['annual'][0]['adjusted'],12600))
check('BPA y CFO del plan',eq(B['annual'][0]['eps'],21.35) and eq(B['annual'][0]['cfo'],11000))
check('Doble ponderación',eq(B['annual'][0]['avg'],365) and eq((380*14+(372+B['annual'][0]['sh'])/2*39)/53,365))
for k,a in cases.items():
 for i,r in enumerate(a['annual']):
  m=a['liquidity'][12*i:12*(i+1)]
  check(k+' caja '+str(i),eq(r['cash'],r['opening']+r['cfo']-r['cap']-r['ma']-r['buy']-r['payment']-r['neutral']) and eq(r['cash'],m[-1][-1]) and all(o[-1]>=D['reserve'] for o in m))
  check(k+' ventas '+str(i),eq(sum(r[t] for t in ['creativity','productivity','cxo','rest']),r['sales']) and eq(r['ebit'],r['gp']-r['sales']*(r['rd']+r['sm']+r['ga'])))
  check(k+' FCFF '+str(i),eq(r['eco'],r['nop']+r['da']-r['wc']-r['cap']-r['ma']) and eq(r['available'],r['eco']-r['interest']*(1-r['tax'])+r['other']))
 e=a['annual'][-1]
 v=(min(e['norm']*M,e['nop']*(1+a['g'])*(1-a['g']/a['ri'])/(a['w']-a['g']))+e['cash']-e['debt']-D['reserve'])/e['sh']
 check(k+' retorno',eq(v,a['p']) and eq(a['entry']*1.15**N,v) and eq((1+a['cagr'])**N*P,v) and eq((1+a['five'])**5*P,v))
 check(k+' deuda',eq(e['debt'],1250) and eq(sum(x[4] for x in a['liquidity']),4900))
 check(k+' DCF',eq((sum(a['pv'])+a['tv']/(1+a['w'])**N-6150+5947-3000)/388,a['spot']))
check('Suma de efectos',eq(B['p'],402.3569829057193))
check('Plazo',eq(N,1810/365.25))
for test in ('prior_price','target','required_return','original_multiple'):
 D[test]=1e6
 check('Entrada inerte '+test,eq(model()['p'],B['p']) and eq(select(H),M))
 del D[test]
for kw in ['unit','margin','salesdelta','cost','rate','execute','cash_bridge','cap_delta']:
 v={'execute':205}.get(kw,0);d={'execute':15,'cash_bridge':300,'salesdelta':100,'rate':.02,'cap_delta':.003}.get(kw,.01)
 a,b=[model(**{kw:v+sign*d}) for sign in (-1,1)]
 check('Respuesta '+kw,a['p']!=b['p'] and min(a['p'],b['p'])<=B['p']<=max(a['p'],b['p']))
for kw in [dict(shock=5000),dict(execute=250),dict(sh0=392)]:
 a=model(**kw)
 check(str(kw),a['state']=='Sin fondos' and a['shortfall']>0 and all(a[k] is None for k in ['p','entry','cagr']))
check('Sin reducción neta',eq(model(buy=0)['annual'][-1]['sh'],388))
check('Plan no vigente',model(eligible=False)['p'] is None)
check('Puente de emergencia',model(shock=5000,raise_cap=6000)['issue']>0 and model(shock=5000,raise_cap=100)['p'] is None)
for x in [None,0,-1]:
 check('Ausente o sin sentido '+str(x),price(x,M,0,1) is None and price(1,x,0,1) is None and quotient(1,x) is None)
check('Perturbación de fuente',model(plan={**D['plan'],'ventas':27900})['p']!=B['p'])
check('Efectivo destruido',eq(B['p']-E['free']/E['sh'],B['ev']/E['sh']))
check('Régimen no elegible',len(H)==21)
try:select(H[:-1]+[dict(H[-1],mult=50)]);raise AssertionError('Cambio de régimen')
except ValueError:pass
check('Alfa y mercado',len(D['monthly'])==61 and alpha(D['monthly'])[0]==60 and abs(alpha(D['monthly'])[4]-1.3832397027513337)<1e-8)
for arg in [dict(execute=0),dict(execute=-1),dict(sh0=-1),dict(raise_cap=-1),dict(buy=-1),dict(buy=1),dict(fee=-1),dict(eqcost=-1),dict(gt=.095),dict(plan={}),dict(plan={**D['plan'],'ventas':0}),dict(plan={**D['plan'],'impuesto':1}),dict(cost=float('inf'))]:
 invalid=model(**arg)
 check('Bloqueo '+str(arg),invalid['state'] in ('N/M','Revisar plan') and all(invalid.get(k) is None for k in ['p','entry','five','cagr']))
check('BPA con rescate',model(shock=5000,raise_cap=6000)['annual'][0]['eps']<B['annual'][0]['eps'])
print(len(results),'comprobaciones internas superadas')
(root/'pruebas.json').write_text(json.dumps(results,indent=2,ensure_ascii=False))
