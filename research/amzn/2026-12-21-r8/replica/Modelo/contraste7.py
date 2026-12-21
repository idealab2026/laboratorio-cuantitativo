"""Contrastes reproducibles de la hipótesis de cotización y del presupuesto de Amazon."""
from motor import run,root
import json,statistics as st,math
from datetime import date
from pathlib import Path
H=json.loads((root/'datos.json').read_text())['hist']
peers=json.loads((root/'comparables.json').read_text())
z=run()[0]
def dist(a):
 xs=sorted(x for x in a if x is not None and x>0)
 q=st.quantiles(xs,n=100,method='inclusive')
 return dict(n=len(xs),excluidas=len(a)-len(xs),media=st.mean(xs),sigma=st.stdev(xs),p10=q[9],p25=q[24],p50=st.median(xs),p75=q[74],p90=q[89],min=xs[0],max=xs[-1])
def serie(h):
 return dict(operativo=h['ev']/h['cfo'],ajustado=h['ev']/(h['cfo']-h['sbc']),ebit=h['ev']/h['eb'],libre=h['ev']/h['fcf'] if h['fcf']>0 else None)
def universo(hh):
 return {k:dist([serie(h)[k]for h in hh]) for k in serie(H[-1])}
U={'cinco':universo([h for h in H if h['q']==4]),'veinte':universo(H),'cuatro':universo(H[-4:])}
h=H[-1]
ref=serie(dict(h,ev=h['sh']*z['spot']+h['nd']))
def puentes(nombre,ev):
 p=(ev+z['bridge'])/z['dil4']
 return [nombre,ev/z['ocf4'],ev/z['ebit4'],ev/z['flow'],p,(p/z['spot'])**(365.25/1839)-1,p/1.15**(1839/365.25)]
proyecciones=[puentes(n,m*z['ocf4'])for n,m in [
 ('Selección',z['ocfmult']),('Cierre −20 %',ref['ajustado']*.8),('Cierre',ref['ajustado']),('Cierre +20 %',ref['ajustado']*1.2),('Último publicado',serie(h)['ajustado']),('Mediana 4T',U['cuatro']['ajustado']['p50']),('Mediana 20T',U['veinte']['ajustado']['p50']),('Media 20T',U['veinte']['ajustado']['media'])]+[(l,U['cinco']['ajustado']['media']+d*U['cinco']['ajustado']['sigma']) for l,d in [('Media fiscal − σ',-1),('Media fiscal',0),('Media fiscal + σ',1)]]]
def evpeer(p):return p['close']*p['shares']+sum(p['debt'])+p['minor']-p['liquid']-p['assets']
par={k:evpeer(p)/p['ebit']for k,p in peers.items()}
parocf={k:evpeer(p)/p['ocf']for k,p in peers.items()}
grupo=['msft','googl','meta']
med=st.median([par[k]for k in grupo])
proyecciones += [puentes('Plataformas',med*z['ebit4'])]+[puentes(k.upper(),par[k]*z['ebit4']) for k in par]
def mutacion(d,caso=0):
 q=run(caso,d)[0]
 return {k:q[k]for k in ['status','actual0','actual1','sales4','aws4','ads4','rest4','ea4','eb4','da4','ebit4','intr4','ntax4','dw4','ocf4','cap4','fcff4','bridge','dil4','deficit','lowest','post','m','mn','mo','price','annual','entry','dcf','continuity']}
ensayos={}
for campo,paso in [('delta',.02),('eps',.01),('rep',.2),('upcap',.05),('util',.1),('ocfmult',3),('ga2',.02),('gd2',.02),('gr2',.02)]:
 for signo in [-1,1]:
  ensayos[campo+str(signo)] = mutacion({campo:z[campo]+paso*signo})
for n in [5,10,15,20]:ensayos['plazo'+str(n)]=mutacion({'horizon':n})
for n in [14,15,16]:ensayos['veces'+str(n)]=mutacion({'ocfmult':n})
for n in [-1,1]:
 ensayos['combinada'+str(n)]=mutacion(dict(delta=z['delta']+.02*n,eps=z['eps']+.01*n,ocfmult=15+3*n))
# FY2025 Amazon 10-K, nota de ingresos por producto. El resto excluye AWS y anuncios.
inicio=dict(aws=128.725,ads=68.635,rest=716.924-128.725-68.635)
plan=[('ga','aws'),('gd','ads'),('gr','rest')]
simetria={}
def cambiar(origen,criterio,variables):
 # 0 conserva el crecimiento observado entre 2025 y el puente de 2026.
 # 2 mantiene la guía de AWS hasta 2028 y cambia solo 2029 en adelante.
 d={}
 for sig,k in plan:
  if k not in variables:continue
  previo,actual=(inicio[k],z[k])if origen==0 else(z[k+'0'],z[k+'1'])
  aumento=actual-previo;tasa=actual/previo-1
  for i in range(origen,5):
   t=tasa if criterio=='tasa'else aumento/actual
   d[sig+str(i)]=t;actual=actual*(1+t)
 if origen==0:d['require']=0
 return d
for origen in [0,2]:
 for modo in ['tasa','incremento']:
  for variables in [*inicio,'grupo']:
   d=cambiar(origen,modo,inicio if variables=='grupo'else [variables])
   simetria[str(origen)+'-'+modo+'-'+variables]=dict(entradas=d,resultado=mutacion(d))
def anual(k):
 valores=[inicio[k],z[k]]+[z[k+str(i)]for i in range(5)]
 return [[2025+i,x,x-valores[i-1] if i else None,x/valores[i-1]-1 if i else None]for i,x in enumerate(valores)]
niveles={k:anual(k)for k in inicio}
# 10 años explícitos. El resultado de 2042 se encuentra financiado en 2041.
w,g=z['w'],z['g']; tasa=z['roe']
ex=sum(z['pv'+str(i)]for i in range(10))
F=z['forward9']*(1+g)*(1-g/tasa)
def inverso(ev):
 t=(ev-ex)*(1+w)**10
 n=z['forward9']*(1+g)
 crecimiento=(t*w-n)/(t-n/tasa)
 return dict(ev=ev,residual=t,flujo=t*(w-g),veces=t*(w-g)/F,crecimiento=crecimiento,reinversion=crecimiento/tasa)
valor_actual=(h['sh']*z['spot']+h['nd'])
pv=sum(z['fcff'+str(i)]/(1+w)**(((date(2027+i,12,31)-date(2026,12,18)).days)/365.25)for i in range(5))
inv={'mercado':inverso(z['ev']),'control':inverso(z['dcfev']),'cierre_simple':inverso((valor_actual-pv)*(1+w)**(1839/365.25)),'cierre_ajustado':inverso((valor_actual-z['value']+z['buffer']+z['unpaid']-pv)*(1+w)**(1839/365.25))}
assert abs(inv['control']['flujo']-F)<1e-8
assert abs(proyecciones[0][4]-z['price'])<1e-9
# Margen del presupuesto. La calibración utiliza costes, capacidad y ventas, nunca el precio.
def presupuesto_margen():
 libre=run(0,dict(delta=0,eps=0))[0]
 aws,otros=libre['aws4'],libre['oth4']
 peso=aws/(aws+otros)
 ref=[dict(periodo=h['end'],aws=h['op']/h['aws'],otros=(h['eb']-h['op'])/(h['rev']-h['aws']))for h in H[-12:]]
 for h in ref:h['grupo']=peso*h['aws']+(1-peso)*h['otros']
 medias={str(k):{c:st.median(h[c]for h in ref[-k:])for c in ('aws','otros','grupo')}for k in (4,8,12)}
 meta=.18
 ma=.36
 mb=(meta-ma*peso)/(1-peso)
 da=ma-libre['ea4']/aws
 db=mb-libre['eb4']/otros
 for a,b in [(da,z['delta']),(db,z['eps']),(z['margin4'],meta),(z['ea4']/aws,ma),(z['eb4']/otros,mb)]:assert abs(a-b)<1e-10
 casos={k:mutacion(d)for k,d in [('sinMejoras5',dict(fastlife=5,delta=0,eps=0)),('sinMejoras55',dict(delta=0,eps=0)),('mejoraAWS',dict(eps=0)),('base',{}),('vida5',dict(fastlife=5)),('vida6',dict(fastlife=6)),('menos',dict(delta=da-.02,eps=db-.01)),('mas',dict(delta=da+.02,eps=db+.01))]}
 return dict(historia=ref,medianas=medias,pesoAWS=peso,margen=meta,margenAWS=ma,margenOtros=mb,delta=da,eps=db,proporcion=[0,.25,.5,.75,1],pruebas=casos)
margen=presupuesto_margen()
def guardar():
 (root/'contraste7.json').write_text(json.dumps(dict(margen=margen,estadistica=U,referencia=ref,pares_ebit=par,pares_cfo=parocf,proyecciones=proyecciones,ensayos=ensayos,niveles=niveles,simetria=simetria,inverso=inv),ensure_ascii=False,indent=2))
if __name__=='__main__':guardar()
