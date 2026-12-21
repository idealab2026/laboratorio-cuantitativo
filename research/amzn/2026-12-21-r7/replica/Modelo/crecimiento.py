"""Reproducir la simetría y las pruebas de crecimiento desde el presupuesto de Amazon."""
import hashlib,json
from contraste7 import z,root,niveles,simetria,ensayos,H
decision=(root.parent/'Método'/'decision947.txt').read_text()
huella=hashlib.sha256(decision.encode()).hexdigest()
assert huella=='220879575012f09b77fc28f12f2ad8a0fdfa037b603ebbbe2b9846e957d9aea5'
def ruta(valores,year):
 rows=[]
 for i,level in enumerate(valores):
  prev=valores[i-1] if i else None
  delta=level-prev if i else None
  rate=delta/prev if i and prev>0 else None
  prior=rows[i-1]['rate'] if i else None
  change=rate-prior if rate is not None and prior is not None else None
  rows.append(dict(year=year+i,level=level,delta=delta,rate=rate,change=change))
 return rows
assumptions={
'aws':('ga2','Capacidad útil, compromisos y conversión en cargas facturadas. Tras el despliegue inicial se ensayan importes nuevos casi estables.','Precio efectivo inferior, retrasos en energía o escasez de clientes con carga rentable.','Más del 40 % en 2027 y 2028 según el objetivo comunicado. Las altas de 2029 a 2031 son supuestos.','Crecimiento del 40 % o menos en uno de los dos ejercicios o ventas superiores a la capacidad.'),
'ads':('gd2','Más inventario por visita y aprovechamiento de la intención de compra. Cada año exige más ingresos nuevos aunque descienda la tasa.','Menor retorno para el anunciante o deterioro de conversión al mostrar más anuncios.','17 % a 13 % entre 2027 y 2031 por hipótesis. No se publica precio por visita.','Crecimiento a más de dos puntos del presupuesto anual o deterioro de conversión.'),
'rest':('gr2','Entregas más densas y expansión de vendedores. Se mantienen los incrementos en dólares dentro de una banda estrecha.','La mezcla de ventas propias y comisiones puede mover los ingresos sin un cambio proporcional en unidades.','8 %, 8 %, 7 %, 7 % y 6 % entre 2027 y 2031. No es guía.','Crecimiento a más de dos puntos del presupuesto o sobrepasar el límite de capacidad ex AWS.')}
paths=[]
pairs=[]
def efecto(x):
 return dict(effect=x['price']-z['price'] if x['price'] is not None else None,usd=x['price'],annual=x['annual'],status=x['status'],fundingGap=x['deficit'],operatingFlow=x['ocf4'],ebit=x['ebit4'],shares=x['dil4'],multiple=x['mo'],dcf=x['dcf'],continuity=x['continuity'])
def alternativa(o,m,k):
 a=simetria[str(o)+'-'+m+'-'+k]
 return dict(inputs=a['entradas'],**efecto(a['resultado']))
def cambio(k,step):
 return {side:dict(shock=sign*step,**efecto(ensayos[k+str(sign)]))for side,sign in [('lower',-1),('upper',1)]}
for k,(param,reason,counter,duration,trigger) in assumptions.items():
 rows=ruta([r[1] for r in niveles[k]],2025)
 for j,row in enumerate(rows):
  row['kind']=['observado','nueve meses más previsión T4'][j] if j<2 else 'hipótesis condicionada'
  if j>1:
   old=rows[j-1];prior=rows[j-2]
   row['baseEffect']=old['delta']/old['level']-old['rate']
   row['activityEffect']=(row['delta']-old['delta'])/old['level']
   assert abs(row['baseEffect']+row['activityEffect']-row['change'])<1e-10
 a={str(2027+o):dict(constant_rate=alternativa(o,'tasa',k),constant_delta=alternativa(o,'incremento',k))for o in [0,2]}
 paths.append(dict(driver=k,unit='miles de millones USD',source='10-K 2025, ventas desglosadas por servicio. 10-Q T3 2026 y resultados del 29/10. Resto = consolidado menos AWS y publicidad.',available='2026-10-30',mechanism=reason,counter=counter,duration=duration,trigger=trigger,review='Resultados T4 de 2026 y cada trimestre hasta 2031. Contrastar ejercicios completos al cierre.',rows=rows,alternatives=a))
 pairs.append(dict(driver=k,parameter=param,year=2029,unit='cambio absoluto de tasa',**cambio(param,.02)))
a=alternativa(0,'incremento','grupo')
assert a['status']==2 and a['usd'] is None
a['unavailable']='El incremento fijo desde 2027 agota la financiación. Se suspende el precio y se muestra el déficit.'
tests=dict(constant_delta=a,constant_rate=alternativa(0,'tasa','grupo'),pairs=pairs,afterGuidance=dict(constant_rate=alternativa(2,'tasa','grupo'),constant_delta=alternativa(2,'incremento','grupo')),
 duration=dict(effect=ensayos['plazo20']['continuity']-z['continuity'],unit='USD por acción en control de continuidad, de diez a veinte años',results={str(k):efecto(ensayos['plazo'+str(k)])for k in (5,10,15,20)}),
 margin=dict(effect=ensayos['delta1']['price']-z['price'],unit='USD por acción con dos puntos más de margen AWS',aws=cambio('delta',.02),rest=cambio('eps',.01)),
 multiple=cambio('ocfmult',3),combined=cambio('combinada',1),combinedUnits='Un paso son dos puntos de margen AWS, uno de margen del resto y tres vueltas del múltiplo.')
byYear=[]
for j in range(7):
 year=2025+j
 if j==0:sales,ebit,shares=H[-4]['rev'],H[-4]['eb'],H[-4]['sh']+.2225
 elif j==1:sales,ebit,shares=z['sales'],79.389+z['qeb'],z['shares']+z['prev']
 else:
  i=str(j-2)
  sales,ebit,shares=z['sales'+i],z['ebit'+i],z['dil'+i]
 x=dict(year=year,sales=sales,ebit=ebit,shares=shares,margin=ebit/sales,ebitPerShare=ebit/shares,kind=paths[0]['rows'][j]['kind'])
 assert abs(sum(s['rows'][j]['level']for s in paths)-sales)<1e-8
 if j>=2:
  x.update({k:z[k+i]for k in ('intr','ntax','dw','da','ocf','fcff','cap','stockpay','debt','cash')})
  x['operatingEPS']=(ebit-x['intr']-x['ntax'])/shares
 byYear.append(x)
transition=[dict(year=2032+i,**{k:z[k+str(i)]for k in ['fade','forward','fund','pv']})for i in range(10)]
growth=dict(version='9.4.7',ticker='AMZN',cutoff='2026-12-18',baseYear=2026,horizon=2031,status='conditional',forecast=None,decision=decision,decision_sha256=huella,series=paths,tests=tests,
 base=dict(price=z['price'],cagr=z['annual'],ocf=z['ocf4'],multiple=z['mo'],bridge=z['bridge'],entry=z['entry'],dcf=z['dcf'],continuity=z['continuity']),
 units='Cifras de empresa y títulos en miles de millones. Tasas en tanto unitario. Efectos en USD por título frente al caso base salvo indicación expresa. Estado 2 suspende el precio.',
 available=[dict(url=h['url'],filed=h['filed'])for h in (H[-4],H[-1])],
 operating=byYear,derived={k:ruta([q[k]for q in byYear],2025)for k in ('sales','margin','ebit','shares','ebitPerShare')},
 operatingEPS=ruta([q['operatingEPS']for q in byYear[2:]],2027),
 perimeter='Títulos equivalentes de cierre. En 2025, 10,731 ordinarias más 0,2225 pendientes de consolidar según 10-K, nota de remuneración. En 2026, 10,8371 y 0,1972 del puente. El EBIT por título no es el BPA contable. T086 deduce intereses e impuestos del modelo desde 2027 y excluye ganancias de cartera. No hay un BPA ajustado homogéneo de 2026.',
 guide='El escenario de 2026 incluye los centros de los intervalos de ingresos y EBIT del cuarto trimestre. El objetivo AWS para 2027 y 2028 es distinto de la hipótesis del 41 %. Desde 2029 no se aplica guía. Mezcla, divisa y adquisiciones no se estiman por separado sin desglose verificable.',
 transition=transition,terminal=dict(wacc=z['w'],incrementalReturn=z['roe'],rate=z['g'],year=2042,pv=z['tv'],cash=z['forward9']*(1+z['g'])*(1-z['g']/z['roe']),rule='Control por descuento. El crecimiento converge linealmente desde la reinversión financiada. El supuesto estable exige reinvertir la tasa dividida por el retorno incremental.'),
 prior=dict(version='R5',price=133.39032810467558,change=z['price']-133.39032810467558,driver='Mismo plan de ventas. El supuesto anterior limitaba las rentas al ciclo de equipos. Hoy se prueba una referencia de mercado sobre flujo operativo y la continuidad se valora aparte.'),
 locations=['Web y PDF, 8.1, 9.1–3, 9.4.7 y 9.10. T077, T082, T084, T086, T103 y T134.','R7 Operaciones B61:B64, B110:B487. Prueba de 2029 en B252:B254, duración en B664, márgenes en B40:B41.','Modelo/contraste7.py calcula los dos orígenes y los pares. Modelo/crecimiento.py reproduce este archivo.'])
if __name__=='__main__':(root/'calculos.json').write_text(json.dumps({'growth':growth},ensure_ascii=False,indent=2,allow_nan=False)+'\n')

