"""Amazon · revisión 8. Cifras monetarias y acciones en millardos, divisa USD."""
import json,re,math,sys,csv,datetime
from pathlib import Path
from calendario import bonds,service31
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'Método'))
from selector import select
def arr(v):return [v]*5 if not isinstance(v,list) else v
period=1839/365.25
outnames=['Base','Bajista','Alcista','Extraordinario','Sin guía']
original=[
([41,41,28,22,17],[17,16,15,14,13],[8,8,7,7,6],[250,260,275,290,305]),
([24,21,15,12,9],[12,10,9,8,7],[6,5,5,4,4],[250,235,220,210,210]),
([44,43,33,26,21],[20,19,18,16,14],[10,9,9,8,8],[255,280,305,335,365]),
([47,46,41,35,30],[22,21,20,19,18],[11,11,10,10,9],[270,310,370,430,490]),
([32,28,24,20,16],[17,16,15,14,13],[8,8,7,7,6],[250,260,275,290,305])]
presupuestos=[[240,230,260,315,335],[205,175,170,170,180],[245,260,295,340,400],[250,265,330,435,520],[225,210,220,260,300]]
plan=[(*r[:3],p)for r,p in zip(original,presupuestos)]
# Las columnas nativas y el cálculo Python parten del mismo registro de fórmulas.
# La réplica de la salida se verifica aparte con el selector independiente.
def _run(j=0,mut=None):
 z={} ;form={} ;meta={} ;inputs=[];mut=mut or {}; masks=[]
 def put(k,n,x,fmt='n',src='',editable=False):
  if k in z:raise ValueError(k)
  if editable:
   inputs.append(k)
   if k in mut:x=mut[k]
  if type(x)==str:
   form[k]=x
   def ref(m):
    t=m[0]
    if t not in z:raise ValueError((k,t))
    return 'z["'+t+'"]'
   f=re.sub(r'\b[a-z][a-z0-9_]*\b',ref,x)
   try:x=eval(f.replace('^','**'),{'__builtins__':{}},dict(z=z,MIN=min,MAX=max,ABS=abs,IF=lambda b,c,d:c if b else d))
   except Exception as e:raise RuntimeError(k,f)from e
  z[k]=x
  meta[k]=[n,fmt,src]
  return k
 def entry(k,n,x,fmt='n',src='Supuesto de análisis'):
  return put(k,n,arr(x)[j],fmt,src,True)
 def line(k,n):put(k,n,0,'h')
 line('setup','01    ·    Hipótesis y fuentes')
 entry('spot','Cotización inicial · USD',264.38,'p','AMZN · cierre del 18/12/26')
 entry('tax','Tipo fiscal operativo',.22,'r','Supuesto de ciclo completo')
 entry('risk','Tesoro 10 años',.0498,'r','Tesoro EE. UU. · 18/12/26')
 entry('prem','Prima de mercado',.0462,'r','NYU Stern · 01/12/26')
 entry('beta','Beta de AMZN',1.494897039219207,'n','AMZN y SPY · 59 retornos mensuales')
 entry('debtwt','Deuda / financiación',.07,'r','Composición aproximada a mercado')
 entry('kd','Coste de deuda',.055,'r','Hipótesis nominal en USD')
 put('w','Coste medio del capital','(risk+beta*prem)*(1-debtwt)+debtwt*kd*(1-tax)','r')
 entry('g','Expansión estable sin prima',.02,'r','Solo si se cubre el coste del capital')
 entry('roe','Retorno para DCF de contraste',.16,'r','Control independiente de la salida')
 entry('require','Exigir el plan anunciado · 1 = sí',[1,0,1,1,0],'i','Sin guía y bajista permiten incumplimiento')
 entry('qrev','Ventas T4 2026',243.5,'n','Resultados T3 · banda 240–247')
 entry('qeb','Beneficio operativo T4',31,'n','Resultados T3 · banda 28,5–33,5')
 entry('qaws','Crecimiento de AWS en T4',.40,'r','Frente a 39,3 % en T3')
 entry('qads','Crecimiento de publicidad en T4',.18,'r','Hipótesis frente a la base del T4 2025')
 entry('cap26','Inversión de caja anual 2026',220,'n','Anuncio de octubre · aproximada')
 entry('buffer','Reserva mínima de tesorería',50,'n','Política de análisis, no covenant')
 entry('line','Crédito renovable disponible',15,'n','10-Q · Item 5 · vence octubre 2031')
 entry('vendor','Crédito de proveedores solicitado',0,'n','Cero salvo prueba · tope condicional 80')
 entry('vprice','Tipo de interés de proveedores',.06,'r','Proxy variable, 5 años por giro')
 entry('arrears','Aumento de pagos de equipo pendientes',21.473,'n','10-Q nota 1 · incremento neto de 9 meses')
 entry('unpaid','Equipo impagado al cierre de 2025',27,'n','10-K nota 3 · se descuenta una vez del valor del capital')
 entry('cover','Compras de equipo a pagar en 2027',1,'r','Incluidas dentro de los pagos de inversión')
 entry('missrent','Fracción de nuevos alquileres fuera de costes',0,'r','Estrés de omisión, 1 carga el total')
 entry('missother','Fracción de otras compras fuera de costes',0,'r','Energía, medios, retirada y licencias')
 entry('port','Anthropic N · aproximación clase A',155.07,'p','Clase A · 18/12/26, no liquidez de N')
 entry('portcut','Pérdida sobre participaciones',0,'r','Se aplica una sola vez en el puente')
 entry('antcall','Desembolso futuro Anthropic',15,'n','10-Q nota 2 · total condicionado')
 entry('conv','Precio de liquidación en 2030',400,'p','Prueba de promedio, no predicción')
 entry('fastlife','Vida de equipos de AWS en años',5.5,'n','10-K nota 1 · servidores de 5 a 6')
 entry('slowlife','Vida de red física e instalaciones',20,'n','Hipótesis de componente largo')
 entry('equip','Vida de equipo logístico',23.184/(13.317/11.5+9.867/6.5),'n','Pesados 11,5 y otros equipos 6,5')
 entry('lifea','Solo estrés R5 · AWS',5,'n','Selector previo · renovación')
 entry('lifeb','Solo estrés R5 · resto',6.5,'n','Selector previo · renovación')
 entry('aa','Peso de AWS en altas',147.236/196.910,'r','10-Q p. 26 · 9 meses')
 entry('fa','Alta corta AWS · aproximación',(172.492-113.156)/96.496,'r','10-K · variación de servidores / altas AWS')
 entry('fb','Alta corta de otras áreas',(65.545+63.376-52.228-53.509)/(142.352-96.496),'r','Variación de equipos físicos / otras altas')
 entry('delta','Margen AWS antes de depreciación · ajuste',[0.02970866626640717,-.04,.02,.03,0.02970866626640717],'r','Base y sin guía · 0 a 100 % del ajuste en cuatro pasos')
 entry('eps','Otras áreas · ajuste de margen',[0.007847527092877336,-.015,.01,.015,0.007847527092877336],'r','Misma rampa fuera de AWS, incluye publicidad')
 entry('mix','Ventaja incremental de la publicidad',0,'r','Sin desglose propio, límite por incremento observado')
 entry('util','Productividad de la red AWS',[1,.9,1.08,1.18,1],'r','Multiplicador de productividad FY25')
 entry('utilb','Productividad restante',[1,.95,1.03,1.05,1],'r','Multiplicador de productividad FY25')
 entry('slip','Capacidad pendiente de entrar en uso',0,'r','Fracción adicional al desfase observado')
 entry('upcap','Cambio del presupuesto de inversión',0,'r','Sobre cada año, incluye pagos pendientes')
 entry('wc','Consumo de circulante por venta incremental',0,'r','Sin financiar crecimiento por circulante')
 entry('rep','Coste unitario de reposición',1,'r','Duración y precios constantes. Estrés separado')
 entry('sbc','Remuneración en acciones / ventas',19.873/797.455,'r','2,49 % en doce meses · hipótesis')
 entry('forfeit','Baja en derechos por consolidar',0,'r','El máximo bruto diluye la base')
 entry('retain','Retención de acciones para impuestos',0,'r','Pago de caja si hay retención')
 entry('grant','Valor por nueva unidad adjudicada',224,'p','10-Q nota 6 · 9 meses de 2026')
 entry('newsbc','Factor de nuevas adjudicaciones',1,'r','Coste variable con las nuevas concesiones')
 entry('antval','Recuperación de futuras aportaciones',0,'r','Sin valor automático a derechos condicionados')
 entry('front','Pagos de inversión a ritmo uniforme',0,'r','0 patrón de 2025, 1 pagos uniformes')
 entry('delay','Aplazar giros de marzo a septiembre',0,'r','1 para posponer el primer bloque')
 entry('cashshock','Salida de caja extraordinaria en T4',0,'n','Prueba de retirada de fondos')
 entry('mult','EV / EBIT externo · solo contraste',20.4007,'n','Mediana MSFT, GOOGL y META')
 entry('ocfmult','EV / flujo operativo · salida de mercado',15,'n','Hipótesis de mercado · 15 veces, véase 9.4.6')
 line('start','02    ·    Punto de partida y productividad')
 put('sales','Ventas 2026','584.069+qrev')
 put('aws','AWS 2026','125.803+35.579*(1+qaws)')
 put('ads','Publicidad 2026','56.689+21.317*(1+qads)')
 put('rest','Resto 2026','sales-aws-ads')
 put('free','Flujo operativo T4','54.459+(qeb-24.977)*(1-tax)+0.025*(qrev-213.386)')
 put('cash','Caja y valores de cierre','114.226+free-cap26+172.188-0.901+12.96-1.385-cashshock')
 put('debt','Deuda de cierre','204.553-0.901+13')
 put('shares','Acciones tras T4','10.811+0.0261*(1-forfeit)*(1-retain)')
 put('q4net','Caja tras retención de derechos T4','cash-0.0261*(1-forfeit)*retain*grant')
 put('sa','Inmovilizado de AWS','313.009+(cap26-172.188)*aa-9.230')
 put('sb','Inmovilizado de otras áreas','508.862-313.009+(cap26-172.188)*(1-aa)-5.912')
 put('wa','Ventas por unidad de activo medio AWS','128.725*2/(110.683+190.055)*util*(1-slip)')
 put('wb','Ventas por unidad de activo medio restante','(716.924-128.725)*2/(252.665-110.683+357.025-190.055)*utilb*(1-slip)')
 put('basea','Margen AWS antes de depreciación física','(61.020+21.450+24.583-14.882)/161.382+delta','r')
 put('baseb','Margen restante antes de depreciación física','(104.366-61.020+15.503+4.907+13.346+3.916-11.273-3.592)/(797.455-161.382)+eps','r')
 put('stocka','Depreciación anual inicial AWS','9.230*4')
 put('stockb','Depreciación anual inicial resto','5.912*4')
 put('deprate','Amortización de altas AWS','fa/fastlife+(1-fa)/slowlife','r')
 put('deprb','Amortización de altas restantes','fb/equip+(1-fb)/slowlife','r')
 put('working','Circulante operativo ajustado','-46.049+unpaid+arrears','n','Se excluye el saldo estimado de equipo por pagar')
 put('prev','Adjudicaciones previas sin consolidar','0.2233-0.0261')
 put('fc','Remuneración pendiente al inicio','22.3*197.2/223.3','n','Prorrateo estimado de la parte pendiente tras T4')
 for i in range(5):
  year=2027+i;yr=str(year)
  line('sec'+str(i),yr+'    ·    Producción, derechos y caja')
  p=str(i-1)if i else ''
  def a(n,l,s,fmt='n',src=''):
   return put(n+str(i),l,s.replace('@',str(i)).replace('~',p),fmt,src)
  def e(n,l,v,fmt='r',src='Senda de demanda o presupuesto'):
   return entry(n+str(i),l+' · '+yr,v,fmt,src)
  e('ga','Demanda de AWS',[r[0][i]/100 for r in plan])
  e('gd','Crecimiento de publicidad',[r[1][i]/100 for r in plan])
  e('gr','Crecimiento del resto',[r[2][i]/100 for r in plan])
  e('budget','Presupuesto pagado',[r[3][i] for r in plan],'n')
  for key,lab,vals in [('ds','Principal e interés de deuda',[16.566,19.567,39.185,12.489,service31]),('ol','Alquileres operativos',[15.889,14.938,13.760,12.213,0]),('fl','Arrendamientos financieros',[1.956,2.061,1.824,1.4,0]),('fo','Otros pagos financieros',[.739,.752,.765,.778,0]),('nl','Alquileres por comenzar',[12.448,11.477,12.193,11.385,0]),('pp','Equipo comprometido',[63.900,25.220,25.400,28.941,0]),('en','Energía, licencias y medios',[10.152,10.209,8.759,8.185,0]),('ot','Otros compromisos',[2.692,1.381,1.092,.982,0])]:
   put(key+str(i),lab,vals[i],'n','10-Q · nota 4' if i<4 else '2031 sin desglose · solo servicio estimado')
  a('allpay','Pagos identificados','ds@+ol@+fl@+fo@+nl@+pp@+en@+ot@')
  a('cap','Inversión pagada','budget@*(1+upcap)')
  a('pay','Compras anteriores pagadas','arrears*cover' if i==0 else 'arrears*(1-cover)' if i==1 else '0')
  a('add','Inversión devengada','cap@-pay@')
  a('adda','Altas físicas AWS','add@*aa')
  a('addb','Altas físicas restantes','add@-adda@')
  for key,l,life,share in [('a','AWS','fastlife','fa'),('b','Otras áreas','equip','fb')]:
   # Cada alta tiene medio año de gasto el primer ejercicio. El último nunca consume más del saldo.
   legacy=f'MIN(stock{key},MAX(0,s{key}-{i}*stock{key}))'
   vr='+'.join(f'add{key}{k}*({share}*MIN(1,MAX(0,{life}-{i-k}+.5))/{life}+(1-{share})*MIN(1,MAX(0,slowlife-{i-k}+.5))/slowlife)'for k in range(i))
   a('dep'+key,'Depreciación · '+l,legacy+'+0.5*add'+key+'@*'+('deprate' if key=='a'else'deprb')+('+'+vr if vr else ''))
   a('s'+key,'Stock de cierre · '+l,'s'+key+'~+add'+key+'@-dep'+key+'@')
   a('lim'+key,'Capacidad de ventas · '+l,'(s'+key+'~+s'+key+'@)*0.5*w'+key)
  a('da','Depreciación física','depa@+depb@')
  a('demand','Demanda sin restricción AWS','aws~*(1+ga@)')
  a('aws','Ventas AWS','MIN(demand@,lima@)')
  a('want','Demanda de anuncios y otras ventas','ads~*(1+gd@)+rest~*(1+gr@)')
  a('oth','Ventas fuera de AWS','MIN(want@,limb@)')
  a('ads','Publicidad','ads~*(1+gd@)*oth@/want@')
  a('rest','Otras ventas','oth@-ads@')
  a('sales','Ventas del grupo','aws@+oth@')
  a('actual','Crecimiento efectivo de AWS','aws@/aws~-1','r')
  a('uncovered','Compromisos fuera del coste estimado','nl@*missrent+(en@+ot@)*missother')
  # El ajuste se calibra una vez en el presupuesto sin perturbaciones.
  # Los escenarios de choque mantienen sus ajustes propios desde 2027.
  rampa=i/4 if j in (0,4) else 1
  a('prea','AWS antes de depreciación',f'aws@*(basea-delta*(1-{rampa}))-uncovered@*aa')
  a('preb','Resto antes de depreciación',f'oth@*(baseb-eps*(1-{rampa}))+MIN(mix,(104.366-61.020+22.807-79.975+45.606-20.410)/(636.073-588.199))*(ads@-oth@*78.006/636.073)-uncovered@*(1-aa)')
  a('oldvest','Consolidación anterior · desde 2031 estimada',str([.0994,.0628,.0252,.0075,.0023][i]))
  a('oldcost','Gasto de derechos ya otorgados','fc*oldvest@/prev')
  a('new','Gasto de nuevas concesiones','MAX(0,sales@*sbc-oldcost@)*newsbc')
  a('stockpay','Coste de personal en acciones','oldcost@+new@')
  a('issued','Nuevas concesiones en acciones','new@/grant')
  # Estado estacionario de nuevas concesiones con vesting 50/30/15/5. El coste previsto se distribuye
  # sobre varios años. El saldo pendiente a la salida se identifica como derecho futuro.
  a('newvest','Nuevos derechos consolidados','+'.join(f'issued{i-k}*{v}'for k,v in enumerate([.5,.3,.15,.05][:i+1])))
  a('gross','Derechos brutos del periodo','oldvest@+newvest@')
  a('net','Acciones entregadas netas','gross@*(1-forfeit)*(1-retain)')
  a('withhold','Caja por retenciones','gross@*(1-forfeit)*retain*grant')
  a('pending','Derechos al cierre','prev~+issued@-gross@')
  a('prev','Pendientes para el año siguiente','pending@')
  a('convshares','Conversión por encima del techo','0.0380978*MAX(0,conv-524.96)/conv' if i==3 else '0')
  a('shares','Títulos efectivamente emitidos','shares~+net@+convshares@')
  a('dil','Derechos equivalentes a la salida','shares@+pending@*(1-forfeit)')
  a('costdiff','Cambio de coste de las concesiones','stockpay@-sales@*(19.873/797.455)')
  a('ea','EBIT AWS','prea@-depa@-costdiff@*aws@/sales@')
  a('eb','EBIT de las demás actividades','preb@-depb@-costdiff@*oth@/sales@')
  a('ebit','Beneficio operativo','ea@+eb@')
  a('margin','Margen EBIT','ebit@/sales@','r')
  a('costs','Otros costes tras obligaciones conocidas','sales@-ebit@-da@-stockpay@-ol@-nl@-en@-ot@')
  a('nop','Beneficio operativo neto de impuestos','ebit@*(1-tax)')
  a('dw','Inversión incremental en circulante','(sales@-sales~)*wc')
  a('working','Saldo de circulante','working~+dw@')
  a('eligible','Límite físico de financiación · hipótesis','adda@*fa')
  a('draw','Giro de financiación de equipo','MIN(vendor/2,40,eligible@)' if i<2 else '0')
  a('loans','Crédito acumulado',('loans~+' if i else '')+'draw@')
  a('interest','Interés ordinario previsto',str([8.5,8,7.5,6.1,5.8][i]))
  a('intr','Interés pagado total','interest@+'+str([.108,.0975,.0975,.049,0][i])+'+(loans@-draw@*(0.5+delay*0.25))*vprice')
  a('principal','Principal de deuda y alquiler financiero','ds@+fl@+fo@-interest@'+('+13'if i==3 else ''))
  a('debt','Deuda financiera al cierre','debt~+draw@-principal@')
  a('ntax','Impuestos en caja','MAX(0,(ebit@-intr@)*tax)')
  a('ocf','Operativo después de remuneración','ebit@+da@-intr@-ntax@-dw@')
  a('cfo','Operativo antes de pagos por acciones','ocf@+stockpay@')
  a('cashflow','Flujo de caja tras inversión','cfo@-cap@')
  a('fcff','Caja libre operativa devengada','nop@+da@-add@-dw@')
  a('ant','Reserva para desembolsos de Anthropic',['antcall*2/3','antcall/3','0','0','0'][i])
  a('open','Caja inicial','cash~-costline~' if i else 'q4net')
  a('cash','Caja previa al coste de línea','open@+cashflow@+draw@-principal@-ant@-withhold@')
  a('remain','Principal de otros instrumentos','principal@-'+str(sum(bonds[year])))
  for t in range(4):
   w=(t+1)/4
   income=f'{[17.015,49.530,85.055,139.514][t]}/139.514'
   cap=f'{[24.255,55.623,89.851,128.320][t]}/128.320'
   draw='1' if t>=2 else '0.5*(1-delay)'
   a('q'+str(t+1)+'_','Caja antes de línea · '+yr+' T'+str(t+1),f'open@+cfo@*{income}-cap@*({cap}*(1-front)+{w}*front)+draw@*{draw}-remain@*{w}-{sum(bonds[year][:t+1])}-(ant@+withhold@)*{w}')
  a('minimum','Caja trimestral mínima','MIN(q1_@,q2_@,q3_@,q4_@)')
  a('costline','Coste máximo de usar la línea','MAX(0,buffer-minimum@)*kd')
  a('need','Falta después de la línea','MAX(0,buffer-minimum@+costline@-line,buffer-cash@+costline@)')
  a('lock','Control de obligaciones, saldos y flujos','MIN(add@-pp@,costs@,remain@,cap@,sales@,aws@,oth@,sa@,sb@,da@,pending@+0.000001,0.000001-ABS(cash@-q4_@))')
 line('exit','08    ·    Renovación y rendimiento de los activos')
 put('lowest','Mínimo trimestral antes de la línea','MIN(q4net,minimum0,minimum1,minimum2,minimum3,minimum4)')
 put('deficit','Brecha tras la línea contratada','MAX(0,buffer-q4net,need0,need1,need2,need3,need4)')
 put('compliance','Cumplimiento de las cuatro condiciones','IF(MIN(qrev-240,247-qrev,qeb-28.5,33.5-qeb)>-0.0000001,IF(MIN(actual0,actual1)>0.40000001,1,0),0)','i')
 put('capacity','Plan exigido y no cubierto','require*(1-compliance)','i')
 put('costgate','Saldo mínimo de controles de operación','MIN(lock0,lock1,lock2,lock3,lock4)')
 for t,label,sales,mult in [('a','AWS','aws4','wa'),('b','Otras áreas','oth4','wb')]:
  def u(k,n,x,fmt='n'):
   put(k+t,label+' · '+n,x.replace('@',t).replace('?',sales),fmt)
  u('productive','Capital físico en uso',f'MIN((s@3+s@4)*0.5*(1-slip),?*(1-slip)*MIN(1,{"util" if t=="a" else "utilb"})/{mult})')
  u('k','Capital productivo neto','productive@+working4*?/sales4')
  u('spare','Importe fuera de base productiva','s@4-productive@')
  u('replace','Reposición económica','dep@4*rep')
  u('n','Resultado neto normalizado','(e@4+dep@4-replace@)*(1-tax)')
  u('return','Retorno normalizado','n@/k@','r')
  u('excess','Beneficio económico','n@-w*k@')
  u('duration','Factor de duración','+'.join(f'MAX(0,1-{i}/life@)/(1+w)^{i+1}' for i in range(20)))
  u('ev','EV de estrés R5','IF(excess@<0,n@/w,k@+excess@*duration@)')
  u('g','Crecimiento estable','IF(excess@<0,0,g)','r')
  u('flow','Flujo recurrente siguiente','n@-g@*k@')
  u('keep','Rentabilidad sin erosión','flow@/(w-g@)')
 line('cont','10    ·    Control de continuidad tras reponer activos')
 entry('horizon','Años hasta que las altas ganan su coste',10,'n','Modificar entre 1 y 20. No es la duración del servidor.')
 entry('decay','Pérdida anual de la renta positiva inicial',0,'r','Escenario rival. Cero equivale a conservarla en dólares.')
 entry('newpremium','Fracción de la prima para las altas',1,'r','De 0 a 1. Retornos incrementales, no reposición.')
 put('legacy','EV con rentas limitadas al equipo','eva+evb')
 put('prevflow','FCFF estable sobre capital productivo R5','flowa+flowb')
 for t,label,sales in [('a','AWS','aws'),('b','Otras áreas','oth')]:
  def u6(k,n,x,fmt='n'):
   put(k+t,label+' · '+n,x.replace('@',t).replace('?',sales),fmt)
  u6('invested','Capital completo a cierre','s@4+working4*?4/sales4')
  u6('rtn','Retorno inicial de todo el capital','n@/invested@','r')
  u6('p0','Exceso inicial anual','MAX(0,n@-w*invested@)')
  u6('franchise','Operación instalada a cierre','n@/w-p0@/w+p0@/(w+decay)')
  u6('expan','Expansión inicial financiable','IF(rtn@>w,MAX(0,MIN(?4/?3-1,(add@4-dep@4+dw4*?4/sales4)/invested@)),0)','r')
  u6('mature','Expansión final','IF(rtn@>w,g,0)','r')
  u6('steady','Caja normalizada a crecimiento estable','n@-mature@*invested@')
  line('cohorts'+t,'R6    ·    '+label+' · ampliación, retorno y caja')
  for i in range(1,21):
   k=t+str(i)
   def annual6(key,name,f,fmt='n'):
    put(key+k,str(2031+i)+' · '+label+' · '+name,f.replace('@',t).replace('~',k).replace('!',t+str(i-1)),fmt)
   annual6('opening','Capital inicial','(opening!+exp!)'if i>1 else'invested@')
   annual6('share','Ventaja de la nueva inversión',f'MAX(0,1-{i}/horizon)','r')
   annual6('exp','Expansión pagada','opening~*(mature@+(expan@-mature@)*share~)')
   annual6('increment','Rentabilidad de la ampliación','w+MAX(0,rtn@-w)*share~*newpremium','r')
   annual6('earn','Beneficio tras reposición',('earn!+exp!*increment!-p0@*decay*(1-decay)^'+str(i-2))if i>1 else 'n@')
   annual6('free','Flujo libre disponible','earn~-exp~')
   annual6('pvg','Valor hoy del excedente nuevo',f'exp~*(increment~-w)/w/(1+w)^{i}')
  u6('options','Valor de ampliaciones','+'.join(f'pvg@{i}'for i in range(1,21)))
  u6('total','Valor operativo por actividad','franchise@+options@')
 put('business','EV económico por continuidad','totala+totalb')
 put('ev','Valor de empresa a salida · OCF','ocfmult*ocf4')
 put('flow','Caja normalizada · capital completo','steadya+steadyb')
 put('actualcash','Caja prevista tras expansión 2032','freea1+freeb1')
 put('value','Cartera neta, hipótesis','(1.936452353*port*(1-tax)+50+antcall*antval)*(1-portcut)')
 put('linecost','Interés prudencial de la línea','costline0+costline1+costline2+costline3+costline4')
 put('bridge','Ajuste de deuda y cartera','cash4-buffer-debt4+value-costline4-unpaid')
 put('cost','Beneficio económico persistente','keepa+keepb')
 put('endrate','Rendimiento a ritmo maduro','flow/ev','r')
 put('pre','Resultado del activo normalizado','na+nb')
 put('first','Crecimiento financiado del control','(add4-da4-dw4)*roe/pre','r')
 put('step','Tesorería al iniciar la renovación','cash4-costline4-unpaid')
 # Servicio contractual de 2032 y posteriores sin desglose anual: prueba de concentración de todo el saldo.
 for k in range(10):
  p=str(k-1) if k else ''
  def tr(name,lab,x,fmt='n'):put(name+str(k),str(2032+k)+' · '+lab,x.replace('@',str(k)).replace('~',p),fmt)
  tr('fade','Crecimiento del control',f'first+(g-first)*{k}/10','r')
  tr('forward','Resultado después de impuesto',('forward~'if k else 'pre')+'*(1+fade@)')
  tr('fund','Expansión que se paga hoy',f'forward@*(first+(g-first)*{k+1}/10)/roe')
  tr('pv','Flujo de contraste a 2031',f'(forward@-fund@)/(1+w)^{k+1}')
  if k<5:
   # Sensibilidad de caja por reposición concentrada de equipos. El bloque largo y legado reservan su consumo anual.
   for t,life,share in [('a','fastlife','fa'),('b','equip','fb')]:
    renew='+'.join(f'add{t}{i}*{share}*MAX(0,1-ABS({5+k-i}-{life}))' for i in range(5))
    tr('renew'+t,'Cohortes de renovación '+t.upper(),renew)
    tr('ex'+t,'Sobrecoste de renovación '+t.upper(),f'MAX(0,renew{t}@-(dep{t}4-stock{t})*{share}*slowlife/({share}*slowlife+(1-{share})*{life}))*rep')
    tr('fut'+t,'Flujo recurrente '+t.upper(),f'free{t}{k+1}')
   tr('refresh','Renovación rápida adicional','exa@+exb@')
   tr('scheduled','Principal de proveedores que vence','draw'+str(k) if k<2 else '0')
   tr('debtcost','Intereses adicionales',(['loans4*vprice','draw1*vprice','0','0','0'][k]))
   tr('service','Escalón de caja tras principal y renovación','step~+futa@+futb@-refresh@-scheduled@-debtcost@')
   tr('step','Saldo para el ejercicio siguiente','service@')
 put('tv','Residual descontado de contraste','forward9*(1+g)*(1-g/roe)/(w-g)/(1+w)^10')
 put('dcfev','EV del control por flujos','tv+'+'+'.join('pv'+str(i) for i in range(10)))
 put('post','Margen de tesorería con vencimiento concentrado','MIN(step0,step1,step2,step3,step4)-buffer-(debt4-loans4)*(1+kd)')
 put('thesis','Modelo viable antes de contraste','MIN(ka,kb,na,nb,flow,ev,ebit4,ocf4,dil4,post,ev+bridge,cap0,cap1,cap2,cap3,cap4)')
 line('output','09    ·    Valor por acción y contrastes')
 checks=['ocfmult>0','horizon>=1','horizon<=20','decay>=0','decay<=1','newpremium>=0','newpremium<=1','w<1','unpaid>=0','mix>=0','risk>0','prem>=0','spot>0','beta>0','debtwt>=0','debtwt<1','kd>0','g>=0','g<w','tax>=0','tax<1','buffer>=0','line>=0','line<=15','vendor>=0','vendor<=80','vprice>=0','arrears>=0','cap26>172.188','qrev>0','qeb>0','qaws>-1','qads>-1','conv>0','grant>0','port>=0','fastlife>=4','fastlife<=10','slowlife>=10','slowlife<=40','equip>=4','equip<=15','util>0','utilb>0','slip<1','slip>=0','sbc>0','newsbc>=0','rep>0','antcall>=0','antcall<=15','upcap>-1','ABS(require*(1-require))<0.00000001','costgate>=-0.00000001','thesis>0']
 for v in ['retain','forfeit','front','delay','aa','fa','fb','portcut','antval','missrent','missother','cover']:
  checks+=[v+'>=0',v+'<=1']
 for v in ['ga','gd','gr']:
  checks+=['MIN('+','.join(v+str(i) for i in range(5))+')>-1']
 for h in range(0,len(checks),12):
  put('valid'+str(h),'Validación de parámetros · '+str(1+h//12),'*'.join('IF('+t+',1,0)' for t in checks[h:h+12]),'i')
 put('valid','Entradas válidas','MIN('+','.join('valid'+str(h)for h in range(0,len(checks),12))+')','i')
 put('status','Estado · 1 válido, 2 liquidez, 3 plan, 4 datos','IF(deficit>0.000001,2,IF(capacity>0,3,IF(valid>0,1,4)))','i')
 def safe(k,lab,expr,fmt='p',test=None):
  put(k,lab,expr,fmt)
  if z['status']!=1 or test and not eval(re.sub(r'\b[a-z][a-z0-9_]*\b',lambda m:'z["'+m[0]+'"]',test),{'__builtins__':{}},{'z':z}):z[k]=None
  masks.append((k,test))
 safe('legacyprice','Estrés a vida del equipo','(legacy+bridge)/dil4')
 safe('pvgo','Rentas · valor incremental por título','(optionsa+optionsb)/dil4')
 safe('pflat','Rentas sin prima de expansión','(franchisea+franchiseb+bridge)/dil4')
 safe('mold','EV / caja con la definición R5','ev/prevflow','n','prevflow>0')
 safe('mtrue','EV / caja tras la inversión 2032','ev/actualcash','n','actualcash>0')
 safe('continuity','Rentas nominales · USD','(business+bridge)/dil4')
 safe('ocfred','Salida a 12 veces · USD','(12*ocf4+bridge)/dil4')
 safe('ocfup','Salida a 18 veces · USD','(18*ocf4+bridge)/dil4')
 safe('ocflimit','EV / operativo para exigir el 15 %','(spot*1.15^(1839/365.25)*dil4-bridge)/ocf4','n')
 safe('ocfneed','Flujo mínimo al 15 % anual','(spot*1.15^(1839/365.25)*dil4-bridge)/ocfmult','n')
 safe('price','Precio de salida · 31/12/2031','(ev+bridge)/dil4')
 if z['price']==None:z['price']=1
 safe('annual','CAGR 1.839 días','(price/spot)^(365.25/1839)-1','r')
 safe('five','CAGR 5 años exactos','(price/spot)^0.2-1','r')
 safe('entry','Precio que exige el 15 %','price/(1.15^(1839/365.25))')
 safe('m','EV / EBIT','ev/ebit4')
 safe('mn','EV / caja a ritmo maduro','ev/flow')
 safe('mo','EV / operativo comparable','ev/ocf4')
 safe('dcf','Control por flujos con reinversión','(dcfev+bridge)/dil4','p','roe>g')
 safe('perma','Control R5 · capital productivo','(cost+bridge)/dil4')
 safe('peer','Aplicando la mediana de los pares','(mult*ebit4+bridge)/dil4','p','mult>0')
 safe('ocfcase','Comprobación de la salida por OCF','(ocfmult*ocf4+bridge)/dil4','p','ocfmult>0')
 if z['status']!=1:z['price']=None
 if z['price'] is not None:
  units=[dict(name=t,sales=z[rev],ebit=z['e'+t+'4'],da=z['dep'+t+'4'],capital=z['k'+t],replacement=z['replace'+t],life=z['life'+t])for t,rev in [('a','aws4'),('b','oth4')]]
  calc=select(units,rate=z['w'],tax=z['tax'],growth=z['g'],funded=True)
  assert abs(calc['ev']-z['legacy'])<1e-6 and abs(calc['fcf']-z['prevflow'])<1e-6
 return z,meta,form,inputs,dict(masks)
def run(j=0,mut=None):
 if not mut:return _run(j)
 # Los controles alternativos son independientes de la viabilidad del negocio.
 dz,dm,df,di,mask=_run(j)
 if set(mut)-set(di):raise KeyError(set(mut)-set(di))
 changes=dict(mut);off=[]
 for key,result in [('roe','dcf'),('mult','peer'),('lifea','legacyprice'),('lifeb','legacyprice')]:
  if key in changes and (type(changes[key]) not in (int,float) or not math.isfinite(changes[key]) or changes[key]<=0 or (result=='legacyprice' and not 1<=changes[key]<=20)):
   del changes[key];off.append(result)
 try:
  if any(type(x)not in (int,float)or not math.isfinite(x)for x in changes.values()):raise ValueError('Faltan entradas')
  data=_run(j,changes)
 except (ZeroDivisionError,RuntimeError,ValueError,TypeError,ArithmeticError):
  d={k:mut.get(k,v if k in di else None)for k,v in dz.items()}
  d['status']=4;d['valid']=0
  return d,dm,df,di,mask
 for v in off:data[0][v]=None
 return data
if __name__=='__main__':
 results=[run(j)[0]for j in range(5)]
 for z in results:print({k:round(z[k],4)if z[k]!=None else None for k in 'lowest status sales4 ebit4 da4 ea4 eb4 post n a ev bridge dil4 price annual m mn mo dcf perma peer ocfcase'.replace('n a','na').split()})
 (root/'escenarios.json').write_text(json.dumps(results,indent=2))

