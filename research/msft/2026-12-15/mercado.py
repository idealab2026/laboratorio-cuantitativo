"""Revisión 9.4.6. Ejecutar python mercado.py junto con modelo.py y los dos JSON de origen.
Importes y títulos en millones. Flujos anuales al cierre fiscal. No necesita conexión."""
from modelo import *
from datetime import date
def qtile(xs,q):
 a=sorted(xs);p=q*(len(a)-1);i=int(p)
 return a[i]+(a[min(i+1,len(a)-1)]-a[i])*(p-i)
def select(minimum=.5):
 sample=[h['mebit'] for h in H if h['ebit']>0 and h['cfo']>0 and h['cap']/h['cfo']>=minimum]
 return [len(sample),st.median(sample) if sample else None]
n,m=select()
assert n>=4
fixed=ref['mebit']
benchmark=422
def bridge(x,k):
 h=x['path'][-1]
 if not h['funded'] or min(h['ebit'],k,h['dil'])<=0:return None
 return (k*h['ebit']-h['net'])/h['dil']
def hurdle(h,p=P,years=N,r=.15):return (p*(1+r)**years*h['dil']+h['net'])/h['ebit']
def solve(fun,target,low,hi):
 if not fun(low)>=target>=fun(hi):return None
 for _ in range(90):
  mid=(low+hi)/2
  if fun(mid)>target:low=mid
  else:hi=mid
 return (low+hi)/2
def years(t):return (t-date.fromisoformat(c['start'])).days/365.25
def analysis(k,x):
 h=x['path'][-1];s=c['scenarios'][k];p=bridge(x,m);Q=h['dil'];d=x['stage'];w=s['w'];g=s['g']
 if not p:return {'name':k,'suspended':True}
 first=x['path'][0];fy27=first['fcff']
 # Septiembre se elimina del presupuesto anual. El D&A de la hipótesis es la suma de las dos notas.
 q1=c['h1'][2]*(1-c['tax'])+c['h1'][5]-c['h1'][4]-c['h1'][7]-(H[-1]['wc']-H[-2]['wc'])
 f=1-years(date(2027,6,30))*365.25/(date(2027,6,30)-date(2026,9,30)).days
 # Pro forma. Al tomar deuda nominal, la colocación se reconoce por el coste neto.
 net=H[-1]['cash']-H[-1]['restricted']-c['mincash']-c['bonds']-H[-1]['lease']+c['proceeds']-c['face']+f*(fy27-q1-first['finance']*(1-c['tax']))-7279
 interim=[(years(date(hh['year'],6,30)),(fy27-q1)*(1-f) if i==0 else hh['fcff'])for i,hh in enumerate(x['path'])]
 va=sum(v/(1+w)**y for y,v in interim)
 today=(va+d['ev']/(1+w)**N+net)/Q
 inverse=((P*Q-net-va)*(1+w)**N-d['explicit'])*(1+w)**5*(w-g)
 sustained=(m*h['ebit']-d['explicit'])*(1+w)**5*(w-g)
 # Dividendos futuros simulados al fin de cada trimestre. El dividendo del 10/12 ya se pagó.
 dv=[(years(date(y,mo,day)),c['dps'][y-2027])for y in range(2027,2032) for mo,day in [(3,31),(6,30)]]+[(years(date(y,mo,day)),c['dps'][y-2026])for y in range(2027,2031) for mo,day in [(9,30),(12,31)]]
 irr=solve(lambda r:p/(1+r)**N+sum(v/(1+r)**y for y,v in dv),P,-.7,1.5)
 flow=d['rows'][-1]['fcff']
 weq=solve(lambda r:sum(z['fcff']/(1+r)**j for j,z in enumerate(d['rows'][:5],1))+flow/(r-g)/(1+r)**5,m*h['ebit'],g+1e-5,.30)
 return dict(name=k,p=p,cagr=ann(p),five=ann(p,5),entry=p/1.15**N,irr=irr,dps=sum(v for _,v in dv),fixed=bridge(x,fixed),req=hurdle(h),ev=m*h['ebit'],net=net,stub=interim[0][1],q1=q1,interim=interim,pv=va,today=today,reverse=inverse,at_exit=sustained,terminal=flow,reverseRatio=inverse/flow,exitRatio=sustained/flow,w_equiv=weq,dcf=x['price'],dcfCagr=x['cagr'],sales=h['sales'],ebit=h['ebit'],netCash=-h['net'],shares=Q,fcff=h['fcff'],margin=h['om'],norm=h['norm'],cfo=h['cfo'])
out=[analysis(k,x) for k,x in cases.items()]
tests={k:dict(p=bridge(x,m),cagr=ann(bridge(x,m)),fixed=bridge(x,fixed),dcf=x['price'])for k,x in trials.items()}
ls=[h['mebit'] for h in H]
stats=[qtile(ls,q) for q in [.1,.25,.5,.75,.9]]
def validate(lag=4):
 errors=[[],[],[],[]]
 for i in range(3,len(ls)-lag):
  a=ls[:i+1];actual=ls[i+lag]
  for e,v in zip(errors,[a[-1],st.mean(a),st.median(a),st.median(a[-4:])]):e.append(v-actual)
 return [[len(e),st.mean(map(abs,e)),st.mean(e)] if e else [0,None,None] for e in errors]
def duration(extra):
 s=c['scenarios']['Central'];w=s['w'];g=s['g'];r=s['roc'];op=end['nop'];pv=0
 for j,u in enumerate([.115]*extra+s['fade'],1):
  prev=op;op*=1+u;pv+=(op-(op-prev)/r)/(1+w)**j
 pv+=op*(1+g)*(1-g/r)/(w-g)/(1+w)**j
 return (pv-end['net'])/end['dil']
idc={'IDC OCF':1329,'IDC EBIT':1267,'MIDAS OCF 24':base['idc'],'MIDAS EBIT 24':bridge(base,24),'MIDAS':out[1]['p'],'Sensibilidad 15.38':bridge(base,15.38),'DCF':base['price']}
report=dict(out=out,tests=tests,history=dict(mean=st.mean(ls),percentiles=stats,sample=n,multiple=m,now=fixed,conditions=[select(l)for l in [.35,.4,.45,.5,.55,.6]],walk={str(i):validate(i)for i in [4,8,12,20]}),idc={k:[p,(p/benchmark)**.2-1] for k,p in idc.items()},duration={str(i):duration(i) for i in [0,5,10,15]})
if __name__=="__main__":
 print(json.dumps(report,ensure_ascii=False,indent=2))
