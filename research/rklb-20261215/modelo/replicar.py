"""Ejecutar en una copia de la carpeta modelo con Python 3.9 o posterior, sin conexión."""
import csv,math,statistics as st,subprocess,sys,os
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
from modelo import data,save
def inputs(file):
 with open(file,encoding='utf-8-sig') as f:
  return [{k:float(v) if k in ('rf','RKLB','SPY','UFO') else v for k,v in x.items()} for x in csv.DictReader(f)]
monthly=inputs('9.11_meses.csv')
def ols(r,k):
 n=len(r)
 xs=[x[k]-x['rf'] for x in r];ys=[x['RKLB']-x['rf'] for x in r]
 xm=st.mean(xs);ym=st.mean(ys)
 sxx=sum((x-xm)**2 for x in xs)
 beta=sum((x-xm)*(y-ym) for x,y in zip(xs,ys))/sxx
 alpha=ym-xm*beta
 err=[y-alpha-beta*x for x,y in zip(xs,ys)]
 sse=sum(e*e for e in err)
 se=math.sqrt(sse/(n-2)*(1/n+xm*xm/sxx))
 # Pesos de la constante. Sensibilidad de Newey-West a tres retardos.
 z=[e*(1/n-xm*(x-xm)/sxx) for e,x in zip(err,xs)]
 hac=math.sqrt((sum(a*a for a in z)+2*sum((1-j/4)*sum(a*b for a,b in zip(z[j:],z)) for j in [1,2,3]))*n/(n-2))
 t={60:2.001717484,36:2.032244509}[n]
 ann=lambda sym:math.prod(1+x[sym] for x in r)**(12/n)-1
 rk,idx=ann('RKLB'),ann(k)
 return dict(indice=k,desde=r[0]['desde'],hasta=r[-1]['hasta'],n=n,cagr_rklb=rk,cagr_indice=idx,diferencia=rk-idx,beta=beta,alfa_mes=alpha,alfa_anual=12*alpha,r2=1-sse/sum((v-ym)**2 for v in ys),ee_anual=12*se,ic95_inf=12*(alpha-t*se),ic95_sup=12*(alpha+t*se),ee_hac=12*hac,hac95_inf=12*(alpha-1.96*hac),hac95_sup=12*(alpha+1.96*hac))
mets=[ols(monthly,k) for k in ('SPY','UFO')]
rolling=[ols(monthly[i:i+36],k) for k in ('SPY','UFO') for i in range(len(monthly)-35)]
assert len(rolling)==50

save('9.11_ventanas.csv',rolling)
save('9.11_jensen.csv',mets)
rates=inputs('9.11_rentabilidades.csv')
def beta(rows):
 x=[a['SPY']-a['rf'] for a in rows]
 y=[a['RKLB']-a['rf'] for a in rows]
 xx=st.mean(x)
 yy=st.mean(y)
 return sum((a-xx)*(b-yy) for a,b in zip(x,y))/sum((a-xx)**2 for a in x)
stats=data('9.4_estadisticos.json')
assert abs(beta(rates)-stats['capm'][0]['beta'])<1e-8
for z,r in zip(mets,stats['mensual']):
 for field in ('beta','alfa_anual','cagr_indice','cagr_rklb','hac95_inf','hac95_sup'):
  assert abs(z[field]-r[field])<1e-8
hist=data('9.4_puentes.json')
obs=hist['serie']+[hist['referencia']]
save('9.4_historico.csv',obs)
assert len(obs)==22
assert abs(st.median(x['ev_ventas'] for x in obs[:-1])-stats['ev_ventas']['mediana'])<1e-8
for x in obs:
 assert abs(x['fcf_caja']-x['cfo']+x['capex'])<1e-8
 assert abs(x['ev_ventas']-x['ev']/x['sales'])<1e-8
for name in ['modelo.py','pruebas.py']:
 subprocess.run([sys.executable,'-B',name],check=True)
print('Modelo 1.1 · diez casos. Resultados y controles en 9.7_laboratorio.csv y controles.json')
