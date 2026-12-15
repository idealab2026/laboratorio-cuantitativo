from modelo import *
from math import isclose
history=data('9.4_puentes.json')
spot=history['referencia']['precio']
def eq(x,y):assert isclose(x,y,abs_tol=1e-6),(x,y)
def case(name='Base',**kw):return returns(value(name,**kw)[0],spot)
tests=[]
def validate(label,condition):
 assert condition,label
 tests.append(label)
def expect_error(label,**kw):
 try:case(**kw)
 except ValueError:tests.append(label);return
 raise AssertionError(label)
for v in history['serie']+[history['referencia']]:
 eq(v['capitalizacion'],v['precio']*(v['ordinarias']+v['preferentes']))
 eq(v['ev'],v['capitalizacion']+v['deuda']-v['caja']-v['valores'])
 eq(v['normalizado_min'],v['normalizado_max']-v['capex'])
 eq(v['normalizado_min']+v['sbc']+v['puente_otros'],v['fcf_caja'])
 validate(v['sesion']+' · denominadores excluidos',v['ev_fcf_normalizado']==v['ev_fcf_caja']=='N/M')
checks=[]
runs=0
for merge in [False,True]:
 for name in P:
  a,r=value(name,merge=merge)
  for t in r:
   eq(t['ventas'],t['launch_heredado']+t['neutron']+t['sistemas'])
   eq(t['ebit'],t['bruto']-t['id']-t['ga'])
   eq(t['fcff'],t['nopat']+t['da']-t['capex']-t['delta_wc'])
   eq(t['caja'],t['apertura']+t['fcff']+t['ir_fcff']+t['rendimiento']-t['intereses']-t['principal']-t['compra_neta']+t['credito']-t['comisiones']+t['ampliacion_neta'])
   runs+=4
  b=returns(a,spot)
  if b['continuidad']:
   eq(b['precio31']*b['acciones31'],b['ev_rklb31']+b['ev_ir31']+b['exceso31'])
   eq(b['precio31'],spot*(1+b['cagr'])**horizon)
   eq(b['precio31'],spot*(1+b['cagr5'])**5)
   eq(b['precio31'],b['entrada15']*1.15**horizon)
  else:validate(name+' · suspensión',all(b[k]==None for k in ('precio31','entrada15','cagr','cagr5','dcf_hoy')))
for label,options in [('gasto I+D',[('dev',.9),('dev',1.1)]),('crecimiento en sistemas',[('orders',.8),('orders',1.2)]),('cadencia',[('vol',.9),('vol',1.1)]),('margen',[('margin',-.025),('margin',.025)]),('inversión',[('spend',.8),('spend',1.2)]),('tipo de descuento',[('w',cost-.02),('w',cost+.02)]),('crecimiento residual',[('g',.015),('g',.035)]),('sin ventas Neutron y demora',[('scale_neu',0),('slip',2)]),('ingresos guía',[('qdelta',(-10,0,0)),('qdelta',(10,0,0))]),('margen guía',[('qdelta',(0,-.01,0)),('qdelta',(0,.01,0))]),('gastos guía',[('qdelta',(0,0,-3)),('qdelta',(0,0,3))]),('derechos',[('rights',11.169834),('rights',11.169834+0.255585)]),('límites de pago',[('forward',168),('contingent',50)]),('ingresos por caja',[('rate',0),('rate',.025)]),('reserva operativa',[('reserve',0),('reserve',.25)]),('margen de madurez',[('mature',-.05),('mature',.05)])]:
 for k,v in options:
  for merge in (False,True):
   b=case(merge=merge,**{k:v})
   checks.append(dict(prueba=label,variable=k,nivel=str(v),**b))
for name in P:
 for k,v in [('sin recursos',dict(cut=4500)),('sustituir deuda 2030',dict(refinance=True)),('ampliación limitada',dict(cap=100,credit=20)),('ampliación con capacidad',dict(cap=750,credit=20)),('retirar la mejora de Neutron',dict(scale_neu=0)),('canje alto',dict(vwap=112.5)),('canje medio',dict(vwap=90)),('tipo +100 pb',dict(sofr=.0539)),('tipo -100 pb',dict(sofr=.0339)),('reposición persistente',dict(irterm=135,refinance=True)),('fin del ciclo',dict(irterm=mean([395,444,484,529]),refinance=True)),('caja red inferior',dict(irfactor=.8)),('caja red superior',dict(irfactor=1.2))]:
  b=case(name,merge=True,**v)
  checks.append(dict(prueba=k,variable='rama',nivel=str(v),**b))
base=case()
for label,v in [('WACC igual a g',dict(w=.025)),('ROIC terminal insuficiente',dict(g=.13,w=.16)),('dato ausente',dict(vol=math.nan)),('sin ventas de partida',dict(qdelta=(-280,0,0))),('sin actividad válida',dict(orders=0))]:expect_error(label,**v)
validate('Control sin capital adicional',case(merge=True)['precio31'] is None)
validate('Sin ampliar si se retira la reserva',case(merge=True,reserve=0)['continuidad'])
validate('Importe insuficiente',not case(merge=True,cap=100,credit=20)['continuidad'])
validate('Financiación hipotética',case(merge=True,cap=750,credit=20)['continuidad'])
validate('No se ignora la dilución',case(merge=True,cap=750,credit=20)['acciones31']>case(merge=True)['acciones31'])
validate('Préstamo sustitutivo sigue en balance',case(merge=True,refinance=True)['deuda31']>1700)
validate('Sin precio de referencia no se calcula el retorno',returns(value('Base')[0],None)['cagr']==None)
validate('Precio histórico independiente de la salida',returns(value('Base')[0],spot*3)['precio31']==base['precio31'])
validate('Supresión explícita del plan',case('Plan',plan=False)['precio31']!=case('Plan')['precio31'])
for key in ('ventas31','precio31','fcff31','ev_rklb31','caja31','entrada15'):
 eq(case('Plan',plan=False)[key],base[key])
validate('Sin doble conteo de la prima de dirección',case('Plan')['ventas31']==base['ventas31'])
validate('Control de signos',case(dev=1.1)['precio31']<base['precio31']<case(dev=.9)['precio31'])
validate('El gasto de 4T modifica la caja',case(qdelta=(0,0,3))['precio31']<base['precio31']<case(qdelta=(0,0,-3))['precio31'])
validate('Sin volumen nuevo desciende la salida',case(scale_neu=0)['precio31']<base['precio31'])
validate('No hay valor sin continuidad',case(cut=5000)['precio31']==None)
validate('No reutilizar techo del anticipo',case(forward=168)['precio31']>base['precio31'])
for val,ratio in [(49,.40),(67.5,.4),(90,.3),(95,.2842),(112.5,.24),(120,.24)]:eq(trade(val)[0],106.158479*ratio)
save('9.10_pruebas.csv',checks)
sens=[]
for w in (cost-.04,cost-.02,cost,cost+.02,cost+.04):
 for g in (.015,.025,.035):
  c=case(w=w,g=g)
  sens.append({k:c[k] for k in ['w','g','dcf_hoy','precio31','cagr','entrada15']})
save('9.10_tasas.csv',sens)
# Compatibilidad de referencia sectorial: ventana 30/09 de 3.14. Solo diagnóstico.
observed=st['ev_ventas'];current=observed['referencia']
peers=data('pares.json')
peer_values=[float(x[-1][:-1].replace(',','.')) for x in peers if x[0] in ('MDA','RDW','FLY')]
assert len(peer_values)==3
control=[]
for k,v in [('Salida operativa',base['ev_ventas31']),('EV/ventas actual',current),('Mediana 21',observed['mediana']),('Media 21',observed['media']),('Mediana industrial parcial',median(peer_values)),('Actual menos 20 %',.8*current),('Actual más 20 %',1.2*current)]:
 p=(v*base['ventas31']+base['exceso31'])/base['acciones31']
 control.append(dict(prueba=k,ev_s=v,precio=p,cagr=(p/spot)**(1/horizon)-1,entrada=p/1.15**horizon))
eq(control[0]['precio'],base['precio31'])
save('9.4_referencias.csv',control)
direction=[]
for m in [False,True]:
 a1,r1=value('Base',merge=m);a2,r2=value('Plan',merge=m)
 for x,y in zip(r1[:5],r2[:5]):
  direction.append(dict(cierre=m,year=x['year'],**{k:y[k]-x[k] for k in ['ventas','bruto','id','ga','ebit','impuesto','norm','fcff','reserva','caja','holgura_min','acciones']}))
save('9.1_direccion.csv',direction)
print('Identidades anuales:',runs,'Pruebas condicionales:',len(tests),'Perturbaciones:',len(checks))
print('Controles estáticos',[(v['prueba'],round(v['ev_s'],3),round(v['precio'],2)) for v in control])
print('Salida WACC bajo, alto:',round(min(r['precio31'] for r in sens),2),round(max(r['precio31'] for r in sens),2))
dump('controles.json',dict(identidades_anuales=runs,condiciones=tests,perturbaciones=len(checks),puntos_tasas=len(sens),anclas=len(control),alcance='Controles del autor. Sin dictamen independiente.'))

# 9.1. Orden fijo de incorporación y retirada de la información de dirección.
effects=[];stepflow=[]
for m in (False,True):
 prev=None
 for label,options in [('01 Continuidad del 3T26',dict(qdelta=(-12.166,-.013706,4.26))),('02 Ventas 4T',dict(qdelta=(0,-.013706,4.26))),('03 Margen 4T',dict(qdelta=(0,0,4.26))),('04 Gasto 4T',dict()),('05 Margen bruto del plan',dict(step=1)),('06 Proporción de I+D',dict(step=2)),('07 Proporción de administración',dict(step=3)),('08 Margen maduro',dict(step=4))]:
  a,r=value('Plan' if 'step' in options else 'Base',merge=m,**options)
  z=returns(a,spot)
  delta=z['precio31']-prev['precio31'] if prev and prev['precio31'] and z['precio31'] else None
  effects.append(dict(etapa=label,diferencia=delta,**z))
  stepflow.extend([dict(etapa=label,**t) for t in r]);prev=z
 eq(effects[-1]['caja31'],case('Plan',merge=m)['caja31'])
 if not m:eq(sum(v['diferencia'] for v in effects[1:]),effects[-1]['precio31']-effects[0]['precio31'])
save('9.1_efecto.csv',effects);save('9.1_pasos.csv',stepflow)
# 9.4. Prueba inversa posterior a la obtención de valor.
reverse=[]
for name in P:
 a,r=value(name)
 t=r[4]
 for h in [0,.15]:
  p=spot*(1+h)**horizon
  equity=p*t['acciones'];ev=equity-a['exceso31']
  net=t['nopat']+t['rendimiento']-t['intereses']
  reverse.append(dict(caso=name,umbral=h,precio_exigido=p,capitalizacion=equity,ev=ev,ev_ventas=ev/t['ventas'],ev_ebit=ev/t['ebit'] if t['ebit']>0 else None,eps_aprox=net/t['acciones'],per=equity/net if net>0 else None,fcff_exigido_2032=ev*(cost-.025),ventas_a_multiplo_modelo=ev/a['ev_ventas31'] if a['ev_ventas31']>0 else None))
save('9.4_inversa.csv',reverse)
# 9.10. Discriminar hipótesis de riesgo, financiación y reinversión.
extra=[]
for label,options in [('circulante observado',dict(wc_rate=.33)),('circulante favorable',dict(wc_rate=.10)),('retorno incremental bajo',dict(incremental=.08)),('retorno incremental alto',dict(incremental=.20)),('Sistemas a nueve meses anualizados',dict(ss_start=(540.925*4/3)/911.2)),('beta mensual SPY',dict(w=.0486+.0462*st['mensual'][0]['beta'])),('rebajar margen bruto en cinco puntos',dict(margin=-.05)),('coste fiscal 15 %',dict(tax=.15)),('coste fiscal 28 %',dict(tax=.28)),('prima por riesgo al 3,62 %',dict(w=.0486+.0362*capm['beta'])),('prima por riesgo al 5,62 %',dict(w=.0486+.0562*capm['beta'])),('red al 7,5 %',dict(irw=.075,refinance=True)),('red al 11,5 %',dict(irw=.115,refinance=True)),('sin amortización de deuda con cargo a caja en 2030',dict(refinance=True)),('margen de cinco puntos menos y retraso',dict(margin=-.05,slip=2)),('coste nulo de caja excedente',dict(rate=0)),('reserva de tres meses',dict(reserve=.25)),('reserva de nueve meses',dict(reserve=.75))]:
 for m in [False,True]:
  z=case(merge=m,**options)
  extra.append(dict(prueba=label,opciones=str(options),**z))
for label,options in [('Aireon a vencimiento',dict(pay_aireon=False)),('exención de prima',dict(premium=0)),('sin caja adquirida',dict(ir_cash=0)),('reducción ilustrativa de costes',dict(transaction=150)),('cargar todos los incentivos en caja',dict(award=93.799)),('costes de 300 M',dict(transaction=300))]:
 z=case(merge=True,**options)
 extra.append(dict(prueba=label,opciones=str(options),**z))
save('9.10_complementos.csv',extra)
ctrl=data('controles.json')
ctrl.update(complementos=len(extra),pasos=len(effects),anualidades_contrafactuales=len(stepflow),inversas=len(reverse),meses=60,ventanas_moviles=50)
dump('controles.json',ctrl)

# Duración que exigiría el precio. Se reemplaza la transición tras 2031 únicamente en este ensayo inverso.
dur=[]
central,details=value('Base')
for gr,ret in [(.15,.25),(.20,.30),(.25,.35),(.30,.40),(.35,.45)]:
 for years in (5,10,15,20):
  op=details[4]['nopat']
  pv=0
  for y in range(1,years+1):
   cf=op*(1-gr/ret)
   eq(op*gr,ret*(op-cf))
   pv+=cf/(1+cost)**y
   op*=1+gr
  pv+=op*(1-.025/.13)/(cost-.025)/(1+cost)**years
  px=(pv+central['exceso31'])/central['acciones31']
  dur.append(dict(crecimiento=gr,retorno=ret,reinversion=gr/ret,plazo=years,desde=2032,hasta=2031+years,nopat_2032=details[4]['nopat'],nopat_primer_anio_maduro=op,ev_2031=pv,precio_2031=px,cagr=(px/spot)**(1/horizon)-1,conserva=px>=spot,alcanza_15=px>=spot*1.15**horizon))
save('9.4_duracion.csv',dur)
ctrl.update(duracion=len(dur))
dump('controles.json',ctrl)
print([(r['crecimiento'],r['plazo'],round(r['precio_2031'],3),round(r['nopat_primer_anio_maduro'],1)) for r in dur])
# Control por activos a 30/09/2026, empleado por separado.
balance=[('Patrimonio',6568.707-766.137),('Tangible',6568.707-766.137-307.849-301.420),('Liquidez menos todos los pasivos',4703.849-766.137)]
eq(balance[0][1],5802.570)
save('9.6_activos.csv',[dict(fecha='2026-09-30',concepto=k,importe=v,titulos=680.114963,unitario=v/680.114963,fuente='Q326 · balance consolidado') for k,v in balance])
# Calendario mensual aproximado. Se aíslan el salto de adquisición y el pago de septiembre de 2030.
cal=[]
for name in P:
 for m in [False,True]:
  obj,rs=value(name,merge=m)
  for delay in [0,2]:
   for i,x in enumerate(rs[:5]):
    year=x['year'];start=x['apertura']
    months=6 if m and i==0 else 12
    for month in range(1,13):
     # Retrasar dos meses los flujos netos positivos de la red dentro del ejercicio.
     live=month>12-months
     shift=delay if x['ir_fcff']>0 else 0
     inflow=x['ir_fcff']/(months-shift) if month>12-months+shift else 0
     cf=x['fcff']/12+inflow
     closing=m and year==2027 and month==6
     transaction=x['compra_neta'] if closing else 0
     if year==2027: principal=(x['principal']-9.125 if closing else 0)+(4.5625 if m and month in [9,12] else 0)
     elif year==2028:principal=(50 if m and month==9 else 0)+(4.5625 if m and month in [3,6,9,12] else 0)
     elif year==2029:principal=(1.31 if month==2 else 0)+(4.5625 if m and month in [3,6,9,12] else 0)
     elif year==2030:principal=x['principal'] if month==9 else 0
     else:principal=0
     # Para los intereses y la comisión se impone el calendario simplificado del modelo anual.
     active_months=9 if m and year==2030 else months
     interest=x['intereses']/active_months if live and not (m and year==2030 and month>9) else 0
     fee=x['comisiones'] if (closing or year==2028 and month==9) else 0
     final=start+cf+x['rendimiento']/12-transaction-principal-interest-fee
     cal.append(dict(caso=name,cierre=m,retraso=delay,fecha=f'{year}-{month:02d}',inicio=start,fcff_rklb=x['fcff']/12,fcff_red=inflow,rendimiento=x['rendimiento']/12,compra=transaction,principal=principal,intereses=interest,comision=fee,caja=final,reserva=x['reserva'],holgura=final-x['reserva']))
     start=final
    eq(final,x['caja'])
save('9.3_mensual.csv',cal)
for n in [0,2]:
 part=[t for t in cal if t['caso']=='Base' and t['cierre'] and t['retraso']==n]
 low=min(part,key=lambda t:t['caja'])
 print('caja mensual mínima',n,low['fecha'],low['caja'],low['holgura'])
ctrl.update(meses_financieros=len(cal),cuadres_anuales_mensuales=100,contrastes_activos=3)
dump('controles.json',ctrl)
