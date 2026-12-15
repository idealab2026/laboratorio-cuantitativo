"""Adobe · investigación MIDAS. Python 3.9+, sin librerías externas. Cifras en millones de USD y millones de títulos."""
import json, math, statistics as st
from datetime import date,timedelta
from pathlib import Path
root=Path(__file__).resolve().parent
D=json.loads((root/'datos.json').read_text())
P=D['reference']
N=(date.fromisoformat(D['end'])-date.fromisoformat(D['start'])).days/365.25
def cr(p,px=P,n=N):return (p/px)**(1/n)-1 if p and p>0 and px>0 else None
def ent(p,r=.15):return p/(1+r)**N if p and p>0 else None
def quotient(x,v):return x/v if x and x>0 and v and v>0 else None
def price(n,m,net,sh):return (n*m+net)/sh if m and m>0 and n and n>0 and sh>0 and n*m+net>0 else None
def hist(row,px=None):
 r=row.copy()
 if px:r['price']=px
 cc=lambda v:v[0]+v[1]-v[2]-v[3]
 r['cc']=cc(r['balances'][0])
 assert r['wc']==r['cc']-cc(r['balances'][1])
 for k,v in zip(['sales','cfo','cap','ebit','da'],r['parts']):
  assert abs(r[k]-(v[0] if len(v)==1 else v[0]+v[1]-v[2]))<.01
 r['nd']=r['debt']-r['cash']-r['inv']
 r['mc']=r['shares']*r['price']
 r['ev']=r['mc']+r['nd']
 r['nop']=r['ebit']*.78
 r['n']=r['nop']+r['da']-r['maint']-r['wc']
 r['eco']=r['n']+r['maint']-r['cap']
 r['c']=r['cfo']-r['cap']
 r['ebitda']=r['ebit']+r['da']
 for k,v in [('evs','sales'),('mg','gross'),('mult','n'),('mcash','c'),('me','ebit'),('med','ebitda')]:
  r[k]=quotient(r['ev'],r[v])
 r['ps']=r['mc']/r['sales']
 r['pe']=quotient(r['price'],r['eps'])
 return r
H=[hist(r) for r in D['series']]
A=H[::4]
R=hist(H[-1],P)
def select(h):
 old=[r['mult'] for r in h if r['p'].endswith('Q4') and 2021<=int(r['p'][:4])<=2024]
 recent=[r['mult'] for r in h[-4:]]
 if len(old)!=4 or not all(recent) or max(recent)>=st.median(old):raise ValueError('Revisar régimen')
 return st.median(recent)
M=select(H)
def term(nop,w,g,ri):
 if ri<=g or w<=g or nop<=0:raise ValueError("Dominio terminal")
 return nop*(1+g)*(1-g/ri)/(w-g)
def model(name='Central',salesdelta=0,margin=0,unit=0,cost=0,rate=0,ronic=None,buy=None,execute=None,eligible=True,fee=0,sh0=388,raise_cap=0,shock=0,base_mult=None,cap_delta=0,days=0,eqcost=1.,cash_bridge=0,gt=None,plan=None):
 def stop(state='N/M'):
  return dict(state=state,p=None,cagr=None,entry=None,five=None,dcf=None,spot=None,ret=None)
 def num(x):return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)
 p=D['plan'] if plan is None else plan
 if not eligible or not isinstance(p,dict) or not all(num(p.get(k)) for k in D['plan']):return stop('Revisar plan')
 if not (27900<=p['ventas']<=28100 and 21.25<=p['eps']<=21.45 and 0<=p['semanas']<p['ventas'] and 0<p['ebit']<1 and 0<=p['impuesto']<1 and 0<p['acciones']<=p['q1acciones'] and 0<=p['sbc']<1 and min(p['cfo'],p['crea'],p['prod'],p['cxo'])>0):return stop('Revisar plan')
 if name not in D['cases'] or not all(num(v) for v in [salesdelta,margin,unit,cost,rate,fee,sh0,raise_cap,shock,cap_delta,days,eqcost,cash_bridge]):return stop()
 if not all(v is None or (num(v) and v>0) for v in [ronic,execute,base_mult]) or (buy is not None and (not num(buy) or buy<0)) or (gt is not None and not num(gt)):return stop()
 if sh0<=0 or min(fee,raise_cap,shock,eqcost)<0 or unit<=-1 or not num(D['execution']) or D['execution']<=0 or D['reserve']<0:return stop()
 if sh0<p['q1acciones']:return stop('Revisar plan')
 ds,dm,vc,vp,vx,yieldmix,gross,rd,sm,admin,capr,acq,w,g,ri,budget=D['cases'][name]
 w+=rate
 if gt is not None:g=gt
 if ronic is not None:ri=ronic
 if ri<=g or w<=g or ri<=0 or w<=0 or g<=-1 or capr+cap_delta<0:return stop()
 px=D['execution'] if execute is None else execute
 sh=sh0;liq=H[-1]['cash']+H[-1]['inv'];debt=D['par'];prev=H[-1]['sales'];reserve=D['reserve']
 pro=[];liquidity=[];issue=0;limit=D['authority']

 if buy is not None:budget=buy
 q1ret=2*(sh0-p['q1acciones']) if budget else 0
 if budget and buy is None:
  budget=(sh0-p['acciones']-.5*q1ret)/(39/106)
 if q1ret<0 or budget<q1ret or budget>=sh0:return stop()
 for j in range(5):
  year=2027+j;opening=liq
  if not j:
   x=p['prod']*(1+p['crecimientoP']);y=p['cxo']*(1+p['crecimientoX']);z=p['crea']*(1+unit)+ds+salesdelta
   residual=p['ventas']-(x+y+p['crea'])
   u=1.; b=z+x+y+residual
   gb=.886; research=.182; marketing=.273;ga=gb-research-marketing-(p['ebit']+dm)
   tax=p['impuesto'];interest=p['ventas']*p['ebit']-p['eps']*p['acciones']/(1-tax)
   avg=(sh-q1ret/2)*14/53+(sh-q1ret-(budget-q1ret)/2)*39/53
   idx=100*(b-p['semanas'])/prev
  else:
   if j==1:
    factor=1-p['semanas']/prev
    x*=factor;y*=factor;z*=factor;residual*=factor
   z*=(1+vc[j-1])*(1+yieldmix);x*=(1+vp[j-1])*(1+yieldmix);y*=(1+vx[j-1])*(1+yieldmix)
   u*=1+yieldmix;b=x+y+z+residual
   idx=b/(H[-1]['sales']*u)*100
   gb=.886+(gross-.886)*j/4;research=.182+(rd-.182)*j/4;marketing=.273+(sm-.273)*j/4
   ga0=.886-.182-.273-p['ebit']-dm
   ga=ga0+(admin-ga0)*j/4
   tax=.22;interest=D['interest'][j];avg=sh
  gb+=margin-cost;op=gb-research-marketing-ga
  if min(x,y,z,residual,b)<=0 or not 0<gb<=1 or not 0<op<1 or avg<=0:return stop()
  ebit=b*op;nop=ebit*(1-tax);ni=(ebit-interest)*(1-tax)
  da=b*(.029-j*.002);cap=b*(capr+cap_delta);maint=min(cap,.009*b)
  wc=-(b-prev)*.02+b*days/365
  stock=b*(p['sbc'] if not j else .08);adj=b*(.01 if not j else .005)
  norm=nop+da-maint-wc
  ma=0 if not j else b*acq
  eco=norm-(cap-maint)-ma
  other=0
  if not j:
   other=p['cfo']-(p['eps']*p['acciones']+p['ventas']*(.029+p['sbc'])+.02*(p['ventas']-H[-1]['sales']))+cash_bridge
  cfo=ni+da+stock-wc+other
  spent=stock*eqcost # liquidación de SBC equivalente en caja. Desde 2028 se simula remuneración en efectivo
  available=cfo-cap-ma-spent
  payment=D['maturities'][j]
  debt-=payment;netbuy=budget if not j else 0
  if not j and netbuy*px+spent>D['authority']:return dict(state='Revisar autorización',p=None,entry=None,cagr=None)
  if not j:limit-=netbuy*px+spent
  new=0
  for t in range(12):
   pay=({2:850,4:500} if not j else {1:payment} if j in [1,3] else {4:payment}).get(t,0)
   if j==3:pay={1:700,2:1300}.get(t,0)
   rep=0 if j else (q1ret/3 if t<3 else (netbuy-q1ret)/9)
   need=(shock if j+t==0 else 0)
   outflow=pay+rep*px+need+fee*rep*px
   generated=available*((14/159 if t<3 else 39/477) if not j else 1/12)
   before=liq;liq+=generated-outflow
   top=min(max(0,reserve-liq),max(0,raise_cap-issue));issue+=top
   new+=top/px;sh+=top/px-rep;liq+=top
   liquidity.append([year,t+1,before,generated,pay,rep*px,need,top,liq])
   if liq<reserve-1e-7:
    return dict(state='Sin fondos',liquidity=liquidity,shortfall=reserve-liq,p=None,entry=None,cagr=None,annual=pro)
  if new>0:
   avg+=sum(liquidity[12*j+t][7]/px*((12-t-.5)/12 if j else (53-(t+.5)*14/3)/53 if t<3 else (12-t-.5)*39/9/53) for t in range(12))
  pro.append(dict(year=year,sales=b,growth=b/prev-1,creativity=z,productivity=x,cxo=y,rest=residual,volume=idx,unit=u,gm=gb,gp=gb*b,rd=research,sm=marketing,ga=ga,op=op,ebit=ebit,ni=ni,nop=nop,eps=ni/avg,ebitda=ebit+da,adjusted=ebit+stock+adj,interest=interest,tax=tax,da=da,cap=cap,maint=maint,ma=ma,wc=wc,norm=norm,eco=eco,stock=stock,adj=adj,cfo=cfo,other=other,available=available,payment=payment,opening=opening,cash=liq,debt=debt,free=liq-debt-reserve,buy=netbuy*px,neutral=spent,avg=avg,sh=sh,new=new))
  prev=b
 e=pro[-1]
 tv=term(e['nop'],w,g,ri)
 economic=tv/e['norm']
 anchor=M if base_mult is None else base_mult
 mult=min(economic,anchor)
 ev=mult*e['norm'];pr=price(e['norm'],mult,e['free'],e['sh'])
 if not pr:return dict(state='N/M',p=None,entry=None,cagr=None)
 # control por activos a fecha de salida, más DCF presente con acciones iniciales
 dcf=(tv+e['free'])/e['sh']
 years=[(date(2031,11,28)-timedelta(weeks=t*52)-date.fromisoformat(D['start'])).days/365.25 for t in range(4,-1,-1)]
 pv=[a['eco']/(1+w)**n for a,n in zip(pro,years)]
 ev0=sum(pv)+tv/(1+w)**N
 spot=(ev0+R['cash']+R['inv']-D['par']-reserve)/sh0
 return dict(name=name,state='Viable en el ensayo',annual=pro,liquidity=liquidity,low=min(r[-1] for r in liquidity),limit=limit,issue=issue,w=w,g=g,ri=ri,tv=tv,dcf=dcf,future=tv*(w-g),spot=spot,pv=pv,ev0=ev0,years=years,economic=economic,mult=mult,ev=ev,p=pr,cagr=cr(pr),five=cr(pr,n=5),entry=ent(pr),ret=pr/P-1)
def alpha(data,k=2):
 n=len(data)-1
 rf=[(1+r[4]/100)**(1/12)-1 for r in data[:-1]]
 def excess(j):return [b[j]/a[j]-1-t for a,b,t in zip(data,data[1:],rf)]
 x,y=excess(k),excess(1)
 mx,my=st.mean(x),st.mean(y);sx=sum((i-mx)**2 for i in x)
 beta=sum((i-mx)*(j-my) for i,j in zip(x,y))/sx
 a=my-beta*mx
 sigma=(sum((j-a-beta*i)**2 for i,j in zip(x,y))/(n-2))**.5
 band=1.96*12*sigma*(1/n+mx*mx/sx)**.5
 c=lambda j:(data[-1][j]/data[0][j])**(12/n)-1
 return [n,c(1),c(k),c(1)-c(k),beta,a*12,beta*st.stdev(x)/st.stdev(y),a*12-band,a*12+band]
cases={k:model(k) for k in D['cases']}
B=cases['Central'];E=B['annual'][-1]
if __name__=='__main__':
 for k,o in cases.items():print(k,*[round(o.get(a) or 0,4) for a in ('p','entry','cagr','low','mult','economic','dcf','spot')],o['state'])
 print('M',M,'N',N,'alpha',alpha(D['monthly']))
 print(B['annual'][0],E)
 (root/'calculos.json').write_text(json.dumps(dict(historical=H,reference=R,N=N,anchor=M,cases=cases,alpha=alpha(D['monthly'])),indent=2,ensure_ascii=False))
