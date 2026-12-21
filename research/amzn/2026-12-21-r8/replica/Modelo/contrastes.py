from motor import *
from hashlib import sha256
z=run()[0]
aws25=128.725*2/(110.683+190.055)
oth25=588.199*2/(252.665-110.683+357.025-190.055)
a=[165.106,190.055,223.056,263.750,313.009]
o=[v-p for v,p in zip([324.435,357.025,397.458,446.046,508.862],a)]
def prod(v,s,n):return s*2/(v[0]+v[-1]+(2*sum(v[1:-1]) if n==4 else 0))*n
def rot(n):return dict(util=prod(a,161.382,n)/aws25,utilb=prod(o,636.073,n)/oth25)
def step(s):return {'budget'+str(i):p for i,p in enumerate(s)}
planoff={'ga0':.32,'ga1':.28,'require':0}
trials={
'Cumplimiento condicionado':{},'Presupuesto inicial':step(original[0][3]),'Calendario de R4':step([275,300,315,325,335]),
'Rotación de septiembre':rot(1),'Rotación reciente sin filtro':dict(**rot(1),require=0),'Media trimestral reciente':rot(4),
'Rotación trimestral relativa':dict(util=0.803518,utilb=0.944745),'Sin guía, mismo presupuesto':planoff,'Sin guía, menos inversión':dict(**planoff,**step(presupuestos[4])),
'Inversión +5 %':{'upcap':.05},'Inversión −5 %':{'upcap':-.05},'Uso 10 % inferior':{'slip':.10},'Uso 25 % inferior':{'slip':.25},
'Margen AWS −2 pp':{'delta':z['delta']-.02},'Margen AWS +2 pp':{'delta':z['delta']+.02},'Publicidad al tope incremental':{'mix':1},
'Prioridad de pago de equipo':{'arrears':48.473,'unpaid':0},'Con crédito condicionado':dict(vendor=80),'Pagos uniformes':{'front':1},'Alquileres omitidos':{'missrent':1},'Compras omitidas':{'missother':1},'Todos los gastos omitidos':{'missrent':1,'missother':1},
'Planta a 30 años':{'slowlife':30},'Servidor a 4 años':{'fastlife':4},'Servidor a 6 años':{'fastlife':6},
'Reposición +20 %':{'rep':1.2},'Reposición −10 %':{'rep':.9},'Sin participaciones':{'portcut':1},'Conversión a 650 USD':{'conv':650},'Bajas del 10 %':{'forfeit':.10},'Retención del 30 %':{'retain':.30},'Compensación al 3,3 %':{'sbc':.033},
'Transición de 5 años':dict(horizon=5),'Transición de 20 años':dict(horizon=20),'Coste de capital de R4':dict(risk=.0486,prem=.042),'WACC 100 pb inferior':dict(risk=.0498-.01/.93),'WACC 100 pb superior':dict(risk=.0498+.01/.93),
'Demanda y cartera adversas':dict(util=rot(1)['util'],delta=z['delta']-.02,portcut=.5,upcap=.05,require=0),
'Extra con crecimiento de Bull':dict(**{'ga'+str(i):x/100 for i,x in enumerate(plan[2][0])}),
'Capacidad Extra sin mejora':dict(util=1,utilb=1),'Salida 12 veces':dict(ocfmult=12),'Salida 18 veces':dict(ocfmult=18),'Flujo con 15 veces':dict(ocfmult=15),'Margen resto +1 pp':dict(eps=z['eps']+.01),'Margen resto −1 pp':dict(eps=z['eps']-.01),'Sin ahorros, cinco años':dict(delta=0,eps=0,fastlife=5),'Sin ahorros, 5,5 años':dict(delta=0,eps=0)}
stress={k:run(3 if 'Extra'in k else 0,v)[0]for k,v in trials.items()}
metrics='status compliance cash4 lowest deficit actual0 actual1 aws4 sales4 ea4 eb4 ebit4 da4 margin4 ka kb ev bridge dil4 price annual entry mo m mn dcf perma peer ocfcase'.split()
if __name__=="__main__":
 for k,r in stress.items():print(k,r["status"],r["price"],r["dcf"])
