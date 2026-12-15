"""Ensayo de investigación RKLB. Importes y acciones en millones, USD. Sin conexión de red."""
import csv,json,math,hashlib,copy
from pathlib import Path
from statistics import median,mean
from datetime import date
def data(f):return json.loads(Path(f).read_text())
def dump(f,x):Path(f).write_text(json.dumps(x,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def save(f,rows):
 with open(f,'w',encoding='utf-8-sig',newline='') as h:
  w=csv.DictWriter(h,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
assert hashlib.sha256(Path('G03_seleccion_previa.md').read_bytes()).hexdigest()=='21d26f4a4bb0d86e3afde595bf0b784f3ec3beb1f6e3c413bdc800f0671fc3b0'
st=data('9.4_estadisticos.json')
capm=st['capm'][0]
cost=.0486+.0462*capm['beta']
horizon=(date(2031,12,31)-date(2026,12,14)).days/365.25
def params(q4,el,price,neu,fare,ss,gm,rd,ga,inv,wc,terminal,roi):
 return dict(q4=q4,el=el,price=price,neu=neu,fare=fare,ss=ss,gm=gm,rd=rd,ga=ga,inv=inv,wc=wc,terminal=terminal,roi=roi)
# Trayectorias industriales de ensayo, no orientación de la dirección.
P={
'Bear':params([270,.34,168],[22,23,24,25,26],7.8,[0,0,0,1,2],55,[.10,.08,.08,.07,.07],[.32,.32,.33,.34,.345],[370,375,380,390,400],[252,257,260,265,270],[.17,.16,.15,.13,.12],.25,.085,.09),
'Base':params([280,.35,165],[26,28,30,32,34],8.7,[0,2,4,6,8],60,[.25,.20,.17,.14,.12],[.35,.36,.38,.40,.42],[380,395,410,435,460],[260,276,290,310,330],[.16,.145,.13,.11,.10],.18,.18,.13),
'Bull':params([290,.36,162],[28,32,36,40,44],9.3,[1,4,7,10,13],70,[.35,.29,.24,.20,.16],[.37,.401,.425,.45,.47],[390,420,460,505,550],[270,300,335,385,435],[.18,.16,.14,.12,.105],.14,.23,.17)}
P['Plan']=copy.deepcopy(P['Base'])
P['Plan'].update(gm=[.38,.41,.44,.47,.50],terminal=.20)
P['Extraordinario']=params([290,.36,162],[30,35,40,45,50],9.3,[2,6,10,14,18],70,[.40,.33,.28,.24,.20],[.38,.415,.46,.485,.50],[410,480,555,655,765],[280,330,390,455,530],[.195,.17,.15,.13,.11],.15,.25,.18)
def schedules():
 return {'sales':[1039,1099,1167,1242,1323,1405,1466,1531,1594],'cash':[395,444,484,529,-21,28,66,103,135]}
def trade(vwap,number=106.158479):
 assert vwap>0
 ratio=.4 if vwap<=67.5 else .24 if vwap>=112.5 else math.floor(27/vwap*10000+.5)/10000
 return ratio*number,27*number+229.236+18
def value(name,*,merge=False,w=cost,g=.025,sofr=.0439,margin=0,spend=1,vol=1,slip=0,orders=1,dev=1,rights=0,credit=0,cut=0,vwap=67.5,irfactor=1,irw=.095,irterm=None,plan=True,qdelta=(0,0,0),cap=0,refinance=False,contingent=0,suspend=False,reserve=.5,forward=0,rate=.0439,scale_neu=1,mature=0,tax=.21,step=4,pay_aireon=True,premium=.01,transaction=229.236,award=0,ir_cash=97.853,wc_rate=None,incremental=None,ss_start=1):
 if step not in range(5):raise ValueError('Etapa del contrafactual')
 level=step if name=='Plan' and plan else 0
 z=P['Base'] if name=='Plan' and level==0 else P[name]
 if wc_rate!=None or incremental!=None:
  z=z.copy()
  if wc_rate!=None:z['wc']=wc_rate
  if incremental!=None:z['roi']=incremental
 if not all(math.isfinite(x) for x in [w,g,sofr,vol,orders,spend,dev,rights,cut,cap,vwap,rate,scale_neu]):raise ValueError('Falta una entrada')
 if w<=g or g>=z['roi'] or irw<=g or min(vol,orders,spend,dev)<=0 or not 0<=reserve<=1 or not 0<=forward<=168 or not 0<=tax<1:raise ValueError('Dominio de tasa, retorno o escala')
 total,gm,opex=[x+y for x,y in zip(z['q4'],qdelta)]
 if total<=0 or not 0<gm<1 or opex<0:raise ValueError('Guía no válida')
 qlaunch=6*8.7
 ss=(total-qlaunch)*4*ss_start
 qebit=total*gm-opex
 qda=57.651/3
 qcap=84.185/3
 qwc=108.018/4
 qfcff=qebit+qda-qcap-qwc
 cash=4703.849+qfcff+45-cut
 netstart=cash-3.026
 # Para el modelo se imputan los 3,026 M de principal a pagar. La deuda contable en el histórico es 3,005 M.
 annual26=prior=total+702.248
 shares=680.423365+rights
 debt=3.026
 # Pago en efectivo del convertible en 2029. 1,716 M de otras deudas, reserva al inicio.
 cash-=1.716
 debt-=1.716
 debts=[0.,0.,0.,0.]
 if merge:issuance,acquisition=trade(vwap)
 else:issuance=acquisition=0
 if merge:acquisition+=transaction-229.236+award
 rows=[];missing=0;newmoney=0;floor=0;use=0;refidebt=0
 for i in range(10):
  y=2027+i
  if i<5:
   el=z['el'][i]*vol*z['price']
   mid=(z['neu'][i-slip] if i>=slip else 0)*z['fare']*scale_neu
   ss*=1+z['ss'][i]*orders
   sales=el+mid+ss
   m=z['gm'][i]+margin
   rd=z['rd'][i]*dev;ga=z['ga'][i]
   if level>=2:
    # Cumplimiento del extremo menos exigente, horizonte impuesto por el analista.
    rd=sales*(.38+(.18-.38)*(i+1)/5)*dev
   if level>=3:
    ga=sales*(.25+(.12-.25)*(i+1)/5)
   ebit=sales*m-rd-ga
   da=sales*(.08-.004*i)
   capex=sales*z['inv'][i]*spend
   nwc=(sales-prior)*z['wc']
   if i==4:
    anchor=(ebit/sales,m,rd/sales,ga/sales,da/sales,capex/sales,z['wc'],sales/prior-1)
  else:
   # Diluir la expansión hasta crecimiento terminal. Las tres ramas crecen al mismo ritmo de transición.
   t=(i-4)/5
   m0,gr0,rd0,ga0,da0,inv0,wc0,g0=anchor
   gr=g0+(g-g0)*t
   el*=1+gr;mid*=1+gr;ss*=1+gr;sales=el+mid+ss
   terminalMargin=P['Base']['terminal'] if name=='Plan' and level<4 else z['terminal']
   opmargin=m0+(terminalMargin+margin+mature-m0)*t
   m=gr0
   rd=sales*(m-opmargin)*rd0/(rd0+ga0);ga=sales*(m-opmargin)-rd
   if min(rd,ga)<0:raise ValueError('margen mayor que bruto')
   ebit=sales*opmargin
   da=sales*(da0+(.055-da0)*t)
   nwc=(sales-prior)*wc0
   # Capital requerido converge al incremento de NOPAT dividido por retorno incremental.
   target=max(0,ebit)*(1-tax)*gr/z['roi']
   capex=max(0,(sales*inv0)*(1-t)+(da+target-nwc)*t)
  taxes=max(ebit,0)*tax
  nopat=ebit-taxes
  upkeep=min(da,capex)
  norm=nopat+da-upkeep-nwc
  fcff=norm-(capex-upkeep)
  prior=sales
  irsales=ircf=0.
  draw=fee=interest=principal=0.
  start=cash
  carry=max(0,cash)*rate*(1-tax) if i<5 else 0
  trans=0.
  note=0.
  if y<=2029:
   interest=1.31*.0425*(1/12 if y==2029 else 1)
   if y==2029:note=1.310;debt=0.
  if merge:
   exposure=.5 if i==0 else 1
   sch=schedules()
   irsales=(sch['sales'][i] if i<9 else sch['sales'][-1]*(1+g))*exposure
   # Control externo por flujo de caja de la red. Transición y residual explícitos.
   ircf=(sch['cash'][i] if i<9 else (mean(sch['cash']) if irterm is None else irterm)*(1+g))*exposure*irfactor
   if i==0:
    shares+=issuance
    # Saldos congelados a septiembre, menos tres amortizaciones previstas antes de cierre.
    debts=[1774.721-3*18.25/4,50.,2109.5-1774.721-183.4-3*175*.03125,183.4]
    trans=acquisition-ir_cash
    aireon_cash=sum(debts[2:]) if pay_aireon else 0
    carry=max(0,cash-(trans+aireon_cash)*.5)*rate*(1-tax)
   opening=debts.copy()
   amort=[min(debts[0],18.25*exposure) if y<2030 else debts[0],debts[1] if y==2028 else 0,min(debts[2],175*.03125*4*exposure) if y<2028 else debts[2],debts[3] if y==2027 else 0]
   if i==0 and pay_aireon:amort[2]=opening[2]
   for j,am in enumerate(amort):debts[j]-=am
   principal=sum(amort)
   interest+=exposure*(opening[0]*(max(.0075,sofr)+.0275)+opening[1]*(sofr+.025)+opening[2]*(sofr+.0625)*(not pay_aireon))
   fee=exposure*50*.005 if y<=2028 else 0
   if i==0 and pay_aireon:fee+=premium*opening[2]
   if y==2030 and refinance:
    draw=amort[0];fee+=draw*.02
    refidebt+=draw
   elif refidebt:interest+=refidebt*(sofr+.035)
  # Pagos de compraventa opcionales en la prueba de límites.
  purchase=trans+(contingent if i==0 else 0)-(forward if y==2028 else 0)
  cash+=fcff+ircf+carry-interest-principal-note-purchase+draw-fee
  floor=(rd+ga)*reserve
  # Corte adicional al pago de septiembre 2030. Se devenga el 75 % del flujo anual y se reserva el interés anual entero.
  sep30=(start+.75*(fcff+ircf+carry)-interest-principal-note-purchase+draw-fee) if merge and y==2030 else None
  low=min(cash,sep30) if sep30!=None else cash
  need=max(0,floor-low)
  if need>0 and i<5 and cap>newmoney and credit>0:
   use=min(need,(cap-newmoney)*.98)
   newmoney+=use/.98;cash+=use;shares+=use/.98/credit
  else:use=0
  missing=max(missing,floor-low-use)
  db=debt+sum(debts)+refidebt
  rows.append(dict(caso=name,cierre=merge,year=y,launch_heredado=el,neutron=mid,sistemas=ss,ventas=sales,bruto=m*sales,id=rd,ga=ga,ebit=ebit,impuesto=taxes,nopat=nopat,da=da,mantenimiento=upkeep,capex=capex,delta_wc=nwc,norm=norm,fcff=fcff,ir_ventas=irsales,ir_fcff=ircf,apertura=start,rendimiento=carry,intereses=interest,principal=principal+note,compra_neta=purchase,credito=draw,comisiones=fee,ampliacion_neta=use,caja=cash,reserva=floor,deuda=db,acciones=shares,holgura=cash-floor,septiembre_2030=sep30,minimo_periodo=low+use,holgura_min=low+use-floor))
 # Salida por transición explícita y residual de capacidad. Sin prima de persistencia.
 t31=rows[4]
 terminal=rows[-1]['nopat']*(1+g)*(1-g/z['roi'])/(w-g)
 rk=sum(r['fcff']/(1+w)**(i+1) for i,r in enumerate(rows[5:]))+terminal/(1+w)**5
 ir=0
 if merge:
  irterminal=rows[-1]['ir_fcff']/(irw-g)
  ir=sum(r['ir_fcff']/(1+irw)**(i+1) for i,r in enumerate(rows[5:9]))+irterminal/(1+irw)**4
 excess=t31['caja']-t31['reserva']-t31['deuda']
 equity=rk+ir+excess
 eligible=missing<1e-7 and equity>0 and terminal>0 and not suspend
 # Comprobación de valor actual por flujos de operación autónomos. No se promedia con la salida.
 pv=(sum(r['fcff']/(1+w)**(i+1) for i,r in enumerate(rows))+terminal/(1+w)**10+netstart-t31['reserva']/(1+w)**5)/(1+w)**(horizon-5) if not merge and not forward and not contingent else None
 return dict(caso=name,cierre=merge,w=w,g=g,ventas26=annual26,ebit26=qebit-192.672,fcff4t=qfcff,ventas31=t31['ventas']+t31['ir_ventas'],ebit_rklb31=t31['ebit'],fcff31=t31['fcff']+t31['ir_fcff'],norm_rklb31=t31['norm'],caja31=t31['caja'],reserva31=t31['reserva'],deuda31=t31['deuda'],acciones31=t31['acciones'],ev_rklb31=rk,ev_ir31=ir,exceso31=excess,residual36=terminal,peso_residual=terminal/(1+w)**5/rk if rk>0 else None,ev_ventas31=(rk+ir)/(t31['ventas']+t31['ir_ventas']),deficit=max(0,missing),capital_nuevo=newmoney,continuidad=eligible,precio31=equity/t31['acciones'] if eligible else None,dcf_hoy=pv/(680.423365+rights) if eligible and pv and pv>0 and not newmoney else None),rows
def returns(o,spot):
 p=o['precio31']
 ok=bool(p and p>0 and spot and spot>0 and o['continuidad'])
 return dict(**o,cagr=(p/spot)**(1/horizon)-1 if ok else None,cagr5=(p/spot)**.2-1 if ok else None,entrada15=p/1.15**horizon if ok else None)
if __name__=='__main__':
 scenarios=[];flows=[]
 for merge in (False,True):
  for name in P:
   o,rows=value(name,merge=merge)
   scenarios.append(o);flows.extend(rows)
 spot=data('9.4_puentes.json')['referencia']['precio']
 cases=[returns(o,spot) for o in scenarios]
 save('9.2_actividad.csv',flows);dump('9.1_hipotesis.json',P)
 save('9.7_laboratorio.csv',cases)
 for x in cases:print(x['caso'],x['cierre'],[round(x[k],3) if x[k]!=None else None for k in ('ventas31','ebit_rklb31','fcff31','ev_rklb31','ev_ir31','deficit','precio31','dcf_hoy','cagr','entrada15')])

