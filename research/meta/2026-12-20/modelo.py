"""META · Modelo de decisión de IDEA LAB, 20/12/2026. Ejecución sin red, Python 3."""
import math,json,datetime as dt
from pathlib import Path
N=(dt.date(2031,12,31)-dt.date(2026,12,14)).days/365.25
REF=659.14
FX=1.0754
PLAN=json.loads((Path(__file__).parent/"credito.json").read_text())
# 2027–31. Volumen, ingreso unitario, EBIT, inversión, margen bruto, otros.
# 2032–41. Publicidad, margen de llegada, retorno de la inversión neta, retorno estable.
cases={
'Bajista':([6,5,4,3,3],[4,3,3,3,2],[29,28,29,30,31],[64,56,46,39,35],[75,73,72,72,73],13,[4.5,4,4,3.8,3.6,3.4,3.2,3,3,3],30,[12,12,12,12,12,12,12,12,12,12],12),
'Base':([10,9,8,6,5],[10.5,9.5,7.5,6.5,5],[33.3,33.6,34.5,36,37],[66,60,51,44,39],[77,76,76,76,77],25,[9.5,9,8.5,8,7.5,7,6,5,4.5,4],36,[19,20,21,22,22,21,20,19,18.5,18],18),
'Alcista':([11,10,9,8,7],[11,10,9,8,7],[35,37,39,40,41],[64,56,47,40,35],[78,78,79,79,79],32,[12,11,10,9,8,7,6,5.5,5,4],39,[24,25,26,27,27,26,25,25,24,24],24),
'Extraordinario':([12,11,10,9,8],[12,11,10,9,8],[35,38,40,42,43],[66,59,50,43,38],[78,79,80,81,81],38,[13,12,11,10,9,8,7,6,5,4.5],40,[25,26,27,28,28,27,26,25,25,25],25)}
resto={'Bajista':[9,8,7,6,5,4,4,3,3,3],'Base':[20,18,16,14,12,10,9,8,7,6],'Alcista':[23,21,19,17,15,13,11,9,8,7],'Extraordinario':[26,24,22,20,18,16,14,12,10,8]}
def activos(i,acum,cap,base,cap26):
 existing=[25000,22000,18500,14000,9500][i]
 opening=(89499+cap26-85824)*[.5,.8,1,1,1][i]
 return existing+(opening+acum+cap/2)*base
def res(case='Base',q4=75500,expense=177000,cap26=140000,w=.095,g=.03,ron=None,vd=0,pd=0,md=0,cd=0,borrow=100000,forward=True,conv=1.6,extra=0,rl=15000,share=0,fx=FX,legal=0,ref=REF,delay=0,over=1,exit=2031,mezcla=.10,rsu=1,rcdelta=0,delta=0,recorte=10,limit=1.35,cap_abs=None,plazo=46,programa=True):
 v,p,m,c,b,other,tr,margin,ire,r=cases[case]
 ron=ron if ron is not None else r/100
 inputs=(q4,expense,cap26,w,g,ron,vd,pd,md,cd,borrow,conv,extra,rl,share,fx,legal,ref,over,mezcla,rsu,rcdelta,delta,limit,plazo,delay)
 if any(not isinstance(a,(int,float)) or not math.isfinite(a) for a in inputs):raise ValueError("Falta un dato o su valor no es finito")
 if min(q4,ref,conv,fx)<=0 or min(plazo,over,rsu,mezcla,borrow,limit,rl)<0 or share<=-1 or cap26<85824 or expense<127077:raise ValueError("Importes o derechos incompatibles")
 if min(v)+vd<=-100 or min(p)+pd<=-100 or min(tr)+delta<=-100 or min(c)+cd<0:raise ValueError("Actividad o inversión fuera del dominio")
 if cap_abs is not None and (len(cap_abs)!=5 or any(not isinstance(e,(int,float)) or not math.isfinite(e) or e<0 for e in cap_abs)):raise ValueError("Se requieren cinco importes de inversión no negativos")
 if exit not in (2030,2031) or not isinstance(recorte,int) or not 1<=recorte<=10:raise ValueError("Horizonte fuera del modelo")
 if not(w>g>=0 and ron>g):raise ValueError("Continuidad incompatible")
 # El 3 % no publicitario del T4 se separa de la subasta. Otros y RL juntos.
 rev=181712+q4;ad=177449+q4*.97;other0=rev-ad
 init=dict(ventas=rev,ebit=rev-expense,aj=rev-expense+9890,cap=cap26,ad=ad,otros=other0,q4=q4,cost=expense-127077)
 cash=82449;debt=84000;shares=2556.241253; floor=20000
 # Factor de interés contractual medio sobre nominal pendiente. Supuesto para nuevas emisiones.
 interest=4400;book=253222;units=100;per=ad/100;new=0;acum=0
 out=[];months=[];first=None
 for i in range(-1,exit-2026):
  y=2027+i;start=cash;olddebt=debt;oldsh=shares;old=rev
  if i<0:
   rev=q4;eb=q4-init['cost'];da=8000;cap=cap26-85824;cc=rev*.04-59893*.04;gr=rev/59893-1;gross=rev*.79;index=100;price=per
  else:
   vg=(v[i]+vd)/100;pg=(p[i]+pd)/100
   units*=1+vg;per*=1+pg;index=units;price=per
   ad=units*per;other0*=1+other/100;rev=ad+other0;gr=rev/old-1
   eb=rev*(m[i]+md)/100-(rl-15000 if i==0 else 0);gross=rev*b[i]/100
   cap=rev*(c[i]+cd)/100;cc=(rev-old)*.04
   if cap_abs is not None: cap=cap_abs[i]
   da=activos(i,acum,cap,mezcla,cap26)
   eb-=da-activos(i,acum,cap,.10,cap26)
   acum+=cap
  nop=eb*.84; norm=nop-cc; fcff=norm+da-cap
  book+=cap-da
  # Conversión del gasto económico a caja disponible, con entrega neta de títulos.
  sbc=rsu*(7363 if i<0 else rev*[.10,.095,.09,.085,.08][i])
  withheld=sbc*(12768/21053)
  unitsrsu=rsu*(8 if i<0 else [34,33,32,31,30][i])
  n=3 if i<0 else 12;events=dict(interest=0,mat=0,raised=0,eq=0,pref=0,div=0,law=0,bridge=0,costs=0)
  for month in range(13-n,13):
   dtm=str(y)+'-'+str(month).zfill(2);opening=cash;due=0;debtin=eq=fee=0
   if dtm=='2026-10':eq=12500*over
   if dtm=='2026-11':
    debtin=15000+9000*fx;interest+=3250*.0585+3250*.0625+4000*.0655+1750*.0735+2750*.075+fx*(1750*.043+1250*.0465+1000*.049+1750*.054+1750*.0605+1500*.064);fee=debtin*.006
   if dtm=='2027-11' and forward:eq=plazo*622.91875;shares+=plazo
   if dtm=='2029-08':shares+=12.5*conv*over
   # Distribución preferente en efectivo con prorrateo en el primer cupón.
   pref=(12500*over*.065*(109/365 if dtm=='2027-02' else .25) if '2027-02'<=dtm<='2029-08' and month in [2,5,8,11] else 0)
   shares+=unitsrsu/n
   div=shares*.525 if month%3==0 else 0
   law=(1270+legal if y>=2027 and month==6 else 75 if dtm=='2026-12' else 0)
   due={'2027-08':2750,'2028-05':1500,'2029-08':1000,'2030-11':5000,'2031-05':3000,'2031-11':3250+1750*fx}.get(dtm,0)
   intr=interest/12
   if due:interest*=1-due/debt
   debt+=debtin-due
   operating=(norm+da+sbc)/n;inv=cap/n
   spend=inv+withheld/n+due+pref+law+div+intr*.84+fee
   before=opening+debtin+eq-spend
   programado=PLAN[case].get(dtm,0) if programa else 0
   draw=max(0,min(max(programado,(floor-before)/.99),borrow-new,max(0,limit*(eb+da)-debt))) if i>=0 else 0
   debt+=draw;new+=draw;interest+=.07*draw
   after=before+draw*.99
   if after<floor-.001 and first==None:first=dtm
   cash=after+operating
   months.append(dict(date=dtm,open=opening,operating=operating,spend=spend,known=debtin,draw=draw,eq=eq,low=after,cash=cash,debt=debt,shares=shares))
   for k,x in zip(events,[intr,due,debtin,eq,pref,div,law,draw,fee+draw*.01]):events[k]+=x
  if i>=0:shares*=1+share
  net=(eb-events['interest'])*.84
  fcf=fcff+sbc-withheld-events['interest']*.84-events['law']
  assert abs(start+fcf+events['raised']+events['bridge']+events['eq']-events['mat']-events['pref']-events['div']-events['costs']-cash)<1e-5
  out.append(dict(y=y,start=start,rep=rev,gr=gr,ad=ad if i>=0 else q4*.97,other=other0 if i>=0 else q4*.03,eb=eb,mg=eb/rev,da=da,gross=gross,nop=nop,net=net,cap=cap,cc=cc,norm=norm,fcff=fcff,sbc=sbc,withheld=withheld,rsu=unitsrsu,cfo=fcf+cap+withheld,fcf=fcf,book=book,cash=cash,debt=debt,sh=shares,openingSh=oldsh,units=index,per=price,**events))
  if i<0:rev=init['ventas']
 x=out[-1];lt=[];pv=0
 if exit==2030:
  last=res(case,q4,expense,cap26,w,g,ron,vd,pd,md,cd,borrow,forward,conv,extra,rl,share,fx,legal,ref,delay,over,2031,mezcla,rsu,rcdelta,delta,recorte,limit,cap_abs,plazo,programa)
  t=last['years'][-1];pv=t['fcff']/(1+w);rev=t['rep'];lastmg=t['mg']
 else:lastmg=x['mg']
 anchor=t if exit==2030 else x
 ads=anchor['ad'];otherrev=anchor['other']
 steps=[]
 for j in range(recorte):
  ads*=1+(tr[j]+delta)/100
  otherrev*=1+resto[case][j]/100
  growth=(ads+otherrev)/rev-1;rev=ads+otherrev
  mar=lastmg+((margin+md)/100-lastmg)*(j+1)/recorte
  nop=rev*mar*.84
  steps.append((rev,growth,mar,nop,ads,otherrev))
 for j,(rev,growth,mar,nop,ads,otherrev) in enumerate(steps):
  nxt=steps[j+1][3] if j+1<len(steps) else nop*(1+g)
  ri=(ire[j]+rcdelta)/100 if j+1<len(steps) else ron
  if ri<=0:raise ValueError('Retorno de transición inválido')
  reinv=(nxt-nop)/ri + rev*(cd*.5+delay)/100
  fcff=nop-reinv
  disc=(1+w)**(j+1+2031-exit);pv+=fcff/disc
  lt.append(dict(y=2032+j,v=rev,growth=growth,margin=mar,nop=nop,inv=reinv,flow=fcff,pv=fcff/disc,da=rev*(anchor['da']/anchor['rep']+(.14-anchor['da']/anchor['rep'])*(j+1)/recorte),ad=ads,otros=otherrev,ri=ri,nxt=nxt))
 cont=nop*(1+g)*(1-g/ron);tv=cont/(w-g);resid=tv/(1+w)**(2031+recorte-exit)
 ev=pv+resid
 # Reserva mínima y valor presente de las cuotas judiciales pendientes tras la salida.
 rem=sum((1270+legal)/(1.05**j) for j in range(1,2037-exit));nd=debt-cash+floor+rem+extra
 if min(shares,x['norm'],x['eb'])<=0:raise ValueError('Denominador o resultado inviable')
 value=(ev-nd)/shares if first==None and ev>nd else None
 n=((dt.date(exit,12,31)-dt.date(2026,12,14)).days/365.25)
 direct=x['nop']*(1+g)*(1-g/ron)/(w-g)
 return dict(name=case,init=init,years=out,months=months,transition=lt,perpetuity=cont,tv=tv,pv=pv,resid=resid,ev=ev,nd=nd,rem=rem,sh=shares,w=w,g=g,ron=ron,mult=ev/x['norm'],new=new,first=first,value=value,annual=(value/ref)**(1/n)-1 if value else None,c5=(value/ref)**.2-1 if value else None,buy=value/1.15**n if value else None,control=direct,alt=(direct-nd)/shares if value else None)
