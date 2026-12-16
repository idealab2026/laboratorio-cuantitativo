from modelo import *
from statistics import median,mean
def contraste(m,flow,endrow=end,plan=True):
 if not endrow.get('funded'):return 'Sin fondos',None
 if not plan:return 'Revisar plan',None
 if any(x in (None,'')for x in (m,flow)):return 'N/D',None
 if min(m,flow,endrow['dil'])<=0:return 'N/M',None
 p=(flow*m-endrow['net'])/endrow['dil']
 return ('Válido',p) if p>0 else ('N/M',None)
sensitivity={}
for k,m in [('Elegido',base['stage']['mult']),('Actual',ref['mnorm']),('Mediana',dist['mnorm'][2]),('Media',dist['mnorm'][3]),('Pares · proxy estrecha',mean(x['mx'] for x in peers.values())),('Actual −20 %',ref['mnorm']*.8),('Actual +20 %',ref['mnorm']*1.2),('Elegido −20 %',base['stage']['mult']*.8),('Elegido +20 %',base['stage']['mult']*1.2)]:
 p=contraste(m,end["norm"])[1];sensitivity[k]=[m,p,ann(p),p/1.15**N]
def value(w,g,r=.20):
 return tail(end,dict(S,w=w,g=g,roc=r))['p']
def threshold(p):
 a,b=.041,.18
 for _ in range(90):
  m=(a+b)/2
  if value(m,S['g'])>p:a=m
  else:b=m
 return (a+b)/2
def ocf(m):return contraste(m,end['cfo'])[1]
def required(p):return (p*end['dil']+end['net'])/end['cfo']
goal=P*1.15**N
mult0=base['stage']['mult']; bull=cases['Alcista'];extra=cases['Extraordinario']
x=extra['path'][-1];y=bull['path'][-1]
conv=(x['norm']*bull['stage']['mult']-x['net'])/x['dil']
incr=[bull['price'],conv,extra['price']]
grid=[[value(w,g)for g in [.025,.035,.045]]for w in [.08,.09,.10]]
rivals={'IDC lámina':1329,'Mismo múltiplo del club':ocf(24),'Mediana 21 fechas':ocf(dist['mcfo'][2]),'Múltiplo al corte':ocf(ref['mcfo']),'Hurdle':goal,'DCF por activos':base['check']['p'],'Central':base['price']}
panel={k:dict(p=p,w=threshold(p),m=required(p),g=ann(p),five=ann(p,5),entry=p/1.15**N)for k,p in rivals.items()}
bridge=[503.1429942418426,(end['norm']*17.28224171241655+56070)/7294,(base['stage']['ev']+56070)/7294,(base['stage']['ev']-end['net'])/7294,base['price']]
if __name__=='__main__':
 for x in ('',None,0,-1):
  assert contraste(x,50)==contraste(24,x)==('N/D' if x in ('',None) else 'N/M',None)
 assert contraste(24,60,dict(end,funded=False))[0]=='Sin fondos'
 assert contraste(24,60,plan=False)[0]=='Revisar plan'
 print(panel);print(grid,incr,bridge,sensitivity);print('mínimo',min(v['cash']for v in base['path']));print('exigencia',goal,base['stage']['residual']/base['stage']['ev'])
 for a in list(cases.values())+list(trials.values()):
  for h in a['path']:
   assert abs(h['start']+h['cashop']+h['proceeds']-h['uses']+h['borrow']*(1-c['fee'])-h['cash'])<1e-5
   assert abs(h['fcff']-(h['nop']+h['da']-h['cap']-h['leased']-h['dw']))<1e-6
  assert (a['price'] is not None)==a['path'][-1]['funded']
  if a['price']:
   z=a['path'][-1];assert abs((a['stage']['ev']-z['net'])/z['dil']-a['price'])<1e-6
   assert abs((1+a['cagr'])**N*P-a['price'])<1e-6
 assert abs(ocf(24)-base['idc'])<1e-6 and abs(base['price']-value(.09,.035))<1e-6
 assert all(h['ts'][:10]<h['pxdate'] for h in H)
 (root/'contraste.json').write_text(json.dumps(dict(sensitivity=sensitivity,grid=grid,panel=panel,incr=incr,bridge=bridge),indent=2,ensure_ascii=False))
