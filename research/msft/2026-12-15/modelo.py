"""MSFT · MIDAS. En la carpeta del archivo se requieren hipótesis y datos observados."""
import datetime as dt, json, statistics as st, math, copy
from pathlib import Path
root=Path(__file__).resolve().parent
def read(n):return json.loads((root/(n+'.json')).read_text())
obs=read('observado'); c=read('hipotesis'); P=c['ref'];N=(dt.date.fromisoformat(c['end'])-dt.date.fromisoformat(c['start'])).days/365.25
def ann(p,n=N):return (p/P)**(1/n)-1 if p and p>0 else None
def divide(a,b):return a/b if b is not None and b>0 else None
raw=obs['raw']
for j,h in enumerate(raw):
 h['lease_due']=c['lease_due'][j]
 h['wc']=h['ca']-h['cash']-(h['cl']-h['due']-h['cp']-h['lease_due'])
 h['nd']=h['debt']+h['lease']+h['cp']-h['cash']+h['restricted']
 h['capital']=h['equity']+h['nd'];h['nop']=h['ebit']*(1-c['tax'])
 h['fcf']=h['cfo']-h['cap'];h['da']=(h['dep'] or h['dep_proxy'] or 0)+h['am']
 h['ebitda']=h['ebit']+h['da'];h['eps']=h['ni']/h['dil']
 if j>=4:
  t=raw[j-4];h['dw']=h['wc']-t['wc']
  h['roc']=h['nop']/st.mean([h['capital'],t['capital']]);h['inc']=divide(h['nop']-t['nop'],h['capital']-t['capital'])
  h['norm']=h['nop']+h['da']-min(h['da'],h['cap'])-h['dw'];h['fcff']=h['nop']+h['da']-h['cap']-h['leaseadd']-h['dw']
def market(h,px):
 h['mc']=h['sh']*px;h['ev']=h['mc']+h['nd']
 for f in ('sales','ebitda','ebit','cfo','norm','fcf','fcff'):h['m'+f]=divide(h['ev'],h[f])
 h['pe']=px/h['eps'];h['ps']=h['mc']/h['sales']
 return h
# La empresa no tiene comparativo del circulante para septiembre de 2020 en este corte. Cotización y equivalencias sí son observables.
H=raw[3:]
for h in H:
 if 'norm' not in h:h.update(norm=None,fcff=None,dw=None)
 market(h,h['price'])
ref=market(dict(H[-1],price=P,pxdate=c['start']),P)
dist={}
for key in ('msales','ps','pe','mebitda','mebit','mcfo','mnorm','mfcf','mfcff'):
 a=[h[key] for h in H if h[key]!=None]
 dist[key]=[len(a),min(a),st.median(a),st.mean(a),max(a),st.stdev(a),ref[key],ref[key]/st.median(a)-1 if ref[key] else None]
peers=obs['peers']
for k,h in peers.items():
 t=h['wcprev'];debt=h['debtnc']+h['due']+h['lease']+h['preferred'];cash=h['cashonly']+h['invest']
 h['net']=debt-cash;h['ev']=h['sh']*h['p']+h['net'];h['fcf']=h['cfo']-h['cap']
 h['mnarrow']=h['ebit']*.8-(h['ar']-h['ap']-t['ar']+t['ap']); h['mx']=h['ev']/h['mnarrow']
 h['roc']=h['ebit']*.8/st.mean([h['equity']+h['net'],t['equity']+t['debtnc']+t['due']+t['lease']-t['cashonly']-t['invest']])
def tail(h,s,alt=False):
 # descuento a junio de 2031. Enfoque alternativo: ventas incrementales por dólar de capital y margen convergente.
 w,g,r=s['w'],s['g'],s['roc'];assert 0<g<w and r>g
 rows=[];prev=h;pv=0
 for j,u in enumerate(s['fade']+[g],1):
  sales=prev['sales']*(1+u); margin=h['om'] if not alt else h['om']+(min(h['om'],.415)-h['om'])*min(j/5,1)
  op=sales*margin;nop=op*(1-c['tax'])
  da=sales*h['da']/h['sales'];dw=.03*(sales-prev['sales'])
  inv=(sales-prev['sales'])/.48 if alt else (nop-prev['nop'])/r
  cap=da+inv-dw;fcff=nop-inv
  if j==6:
   inv=nop*g*(1/(.48*margin*(1-c['tax'])) if alt else 1/r);cap=da+inv-dw;fcff=nop-inv
  part=fcff/(1+w)**j if j<6 else fcff/(w-g)/(1+w)**5
  rows.append(dict(year=2031+j,sales=sales,growth=u,ebit=op,nop=nop,da=da,cap=cap,dw=dw,inv=inv,fcff=fcff,pv=part))
  prev=rows[-1];pv+=part
 return dict(rows=rows,ev=pv,mult=pv/h['norm'],explicit=pv-part,residual=part,p=(pv-h['net'])/h['dil'] if h['funded'] else None)
def run(s,delta=0,deltaE=0,deltaG=0,credit=None,shock=0,withdraw=False,extra=0,life=None):
 deltaG+=c['q2'][0]-c['q2'][1]-63750
 delta+=c['q2'][0]-96550; deltaE+=c['q2'][0]-sum(c['q2'][1:])-45200
 s=copy.deepcopy(s);life=life or c['life'];limit=c['credit'] if credit==None else credit
 h=H[-1];cash=h['cash']-h['restricted'];loans=c['bonds'];ls=h['lease'];ordinary=h['sh'];shares=ordinary+20
 seg=c['base'][:];last=sum(seg);rows=[];funded=True; vint=[]; new=0; bridge=c['h1']
 for j in range(5):
  start=cash;yr=j+2027;fraction=.75 if j==0 else 1
  seg=[v*(1+s[k][j]/100) for k,v in zip(('az','o','other'),seg)]
  if j==0:seg[0]+=delta
  sales=sum(seg); gross=sales*s['gm'][j]/100;op=sales*s['om'][j]/100
  if not j:gross+=deltaG-delta*s['gm'][0]/100;op+=deltaE-delta*s['om'][0]/100
  om=op/sales;gm=gross/sales
  cap=s['cashCap'][j]*1000*(1+extra);leased=s['leases'][j]*1000;vint.append(cap+leased)
  da=c['legacy'][j]+sum(v*(c['short']/life+(1-c['short'])/25)*(.5 if i==j else 1) for i,v in enumerate(vint))
  dw=s['wc'][j];sbc=sales*c['sbc'];nop=op*(1-c['tax']);ebitda=op+da
  norm=nop+da-min(da,cap+leased)-dw;fcff=nop+da-dw-cap-leased
  # Proyección de caja desde septiembre, sin volver a cargar el primer trimestre.
  issued=c['face'] if not j and not withdraw else 0;proceeds=c['proceeds'] if issued else 0
  amort=c['repay'][j]-(0 if not withdraw else [0,0,3000,4250,0][j])
  add=leased-(bridge[7] if not j else 0)
  existing=c['rent'][j]
  oldbalance=70973-sum(a['oldpaid'] for a in rows)
  oldpaid=existing-oldbalance*c['leaseRate']*fraction
  paid=oldpaid+sum(a['add'] for a in rows)/13+add*fraction/26
  interest=(loans-amort/2)*c['rate']*fraction+issued*c['rate']*(.66 if not j else 0)+(existing-oldpaid)+(ls-oldbalance+(add-paid+oldpaid)/2)*c['leaseRate']*fraction
  inc=max(0,start-c['mincash'])*c['investRate']*fraction
  finance=interest-inc
  ni=(op-(bridge[2] if not j else 0)-finance)*(1-c['tax'])+(36629 if not j else 0)
  # dw incluye anticipos de componentes, tratados fuera del CFO en los estados.
  wc_cash=dw-(h['wc']-H[-2]['wc'] if j==0 else 0)
  prepay=wc_cash*.5
  cashop=ni-(36629 if not j else 0)+da-(bridge[5] if not j else 0)+sbc-(bridge[6] if not j else 0)-(wc_cash-prepay)
  cfo=cashop+(bridge[3] if not j else 0);fcf=cfo-cap
  remain=cap-(bridge[4] if not j else 0);offset=sbc-(bridge[6] if not j else 0)
  dividend=c['dps'][j]*ordinary*(3 if not j else 4); hit=shock if not j else 0
  uses=remain+offset+dividend+amort+paid+prepay+hit
  before=start+cashop+proceeds-uses
  loans+=issued-amort;ls+=add-paid
  need=max(0,c['mincash']-before)/(1-c['fee'])
  borrow=min(max(0,limit*ebitda-loans-ls),need);cash=before+borrow*(1-c['fee']);loans+=borrow
  if cash<c['mincash']-.0001:funded=False
  net=loans+ls-(cash-c['mincash']);new+=borrow
  rows.append(dict(year=yr,seg=seg[:],sales=sales,growth=sales/last-1,gm=gm,gross=gross,om=om,ebit=op,opx=gross-op,nop=nop,da=da,ebitda=ebitda,sbc=sbc,dw=dw,prepay=prepay,norm=norm,fcff=fcff,interest=interest,inc=inc,finance=finance,ni=ni,cfo=cfo,fcf=fcf,cap=cap,leased=leased,add=add,oldpaid=oldpaid,paid=paid,amort=amort,offset=offset,dividend=dividend,uses=uses,hit=hit,remain=remain,start=start,cashop=cashop,proceeds=proceeds,issued=issued,before=before,need=need,borrow=borrow,cash=cash,loans=loans,ls=ls,net=net,dil=shares,sh=ordinary,funded=funded))
  last=sales
 end=rows[-1];a=tail(end,s);b=tail(end,s,True);p=a['p']
 return dict(path=rows,stage=a,check=b,debtnew=new,price=p,cagr=ann(p),five=ann(p,5),entry=p/(1.15**N) if p else None,idc=(end['cfo']*24-end['net'])/shares if funded else None,med=(end['cfo']*dist['mcfo'][2]-end['net'])/shares if funded else None)
cases={k:run(s)for k,s in c['scenarios'].items()};base=cases['Central'];S=c['scenarios']['Central'];end=base['path'][-1]
def stress(k,**kw):
 s=copy.deepcopy(S)
 if k=='margen':s['om']=[v-3 for v in s['om']]
 if k=='demora':s['az']=[v-6 for v in s['az']]
 if k=='central sin eficiencia':s['om']=[44,42,41,40,39]
 if k=='maquinaria':
  for j,v in enumerate(base['path']):
   s['om'][j]-=100*(v['da']-c['legacy'][j])*(.75/5-.75/6)/(.75/6+.25/25)/v['sales']
 return run(s,**kw)
trials={'Q2 bajo':run(S,-550,-700,-650),'Q2 alto':run(S,550,700,650),'Sin prima de ejecución':base,'Sin guía, ritmo Q1':run(S,81273*92279/77673-96550,38275*45915/37961-45200,55295*62559/53630-63750),'Solo ventas de guía':run(S,0,38275*45915/37961-45200-(81273*92279/77673-96550),55295*62559/53630-63750-(81273*92279/77673-96550)),'Menos margen':stress('margen'),'Azure pierde 6 pp':stress('demora'),'CapEx +15 %':stress('cap',extra=.15),'Sin crédito adicional':run(S,credit=0),'Sin emisión ni crédito':run(S,credit=0,withdraw=True),'Reclamación fiscal bruta':run(S,shock=28900),'Equipos a 5 años':stress('maquinaria',life=5),'Sin eficiencia':stress('central sin eficiencia'),'Choque sin respaldo':run(S,credit=0,extra=.20,shock=28900),'Extraordinario con presión':run(c['scenarios']['Extraordinario'],credit=0,extra=.25),'Éxito sin crédito':run(c['scenarios']['Extraordinario'],credit=0)}
monthly=obs['monthly']
def alpha(t,k):
 rows=[]
 for a,b in zip(t,t[1:]):
  rf=(1+a['rf'])**(1/12)-1;rows.append((b[k]/a[k]-1-rf,b['msft']/a['msft']-1-rf))
 n=len(rows);x,y=map(st.mean,zip(*rows));xx=sum((u-x)**2 for u,v in rows);beta=sum((u-x)*(v-y)for u,v in rows)/xx
 intercept=y-beta*x;err=sum((v-intercept-beta*u)**2 for u,v in rows)
 ci=(2.0025 if n==59 else 2.0322)*12*math.sqrt(err/(n-2)*(1/n+x*x/xx))
 return dict(start=t[0]['date'],end=t[-1]['date'],n=n,index=k,beta=beta,alpha=12*intercept,ci=ci,r2=1-err/sum((v-y)**2 for u,v in rows),stock=(t[-1]['msft']/t[0]['msft'])**(12/n)-1,bench=(t[-1][k]/t[0][k])**(12/n)-1)
alphas={k:[alpha(monthly,k)]+[alpha(monthly[j-36:j+1],k)for j in range(36,len(monthly))]for k in ('spy','igv')}
def valuation(mult,flow=end['norm']):return (flow*mult-end['net'])/end['dil']
if __name__=='__main__':
 for k,a in {**cases,**trials}.items():print(k,*[round(a[x],4)if a[x] else None for x in ('price','cagr','five','entry','idc','med','debtnew')],round(a['check']['p'] or 0,1))
 for h in base['path']:print(*[int(h[x]) for x in 'year sales gross opx ebit da cfo cap fcf fcff norm start before borrow cash net'.split()])
 print(dist,alphas['spy'][0]);print(end);print(base['stage'])
 (root/'calculos.json').write_text(json.dumps(dict(H=H,ref=ref,dist=dist,cases=cases,trials=trials,peers=peers,alphas=alphas,N=N),indent=1,ensure_ascii=False))
