"""MIDAS · RKLB 1.10 · Reproducción local a partir de modelo.json, sin red.
Revisar el código y los archivos antes de ejecutarlos. Se necesitan Python 3 y Node.
"""
import hashlib,json,sys,subprocess,math,csv
from pathlib import Path
base=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_text(encoding="utf-8"))
m=base/'modelo.json'
if not __debug__ or hashlib.sha256(m.read_bytes()).hexdigest()!='5069f7c9a1dca8803b2f3455c2363a22e2796a866fdebe5341ddcac3bef27aa9':raise ValueError('Comprobar el archivo de entrada y activar aserciones')
out=base/'RKLB-1.10'
out.mkdir(exist_ok=False)
for key,text in read(m).items():
 path=(out/key).resolve()
 if out not in path.parents or path.suffix not in ('.py','.mjs','.csv','.json','.md'):raise ValueError(key)
 path.parent.mkdir(parents=True,exist_ok=True)
 path.write_bytes(text.encode('utf-8'))
subprocess.run([sys.executable,'-B','calcular.py'],cwd=out,check=True)
res=out/'resultados'
s=read(res/'seleccion.json')
assert read(res/'control_946.json')['pruebas']==399
for field,n in [('grupo',4.695935359123177),('precio',26.622682859398232),('cagr',-.14884208167144053),('sotphoy',5.180308011295618),('sotp',8.969876197486624),('entrada',13.171759764170721)]:
 assert math.isclose(s[field],n,abs_tol=1e-8),field
for file,size in [('planes',9),('simulador',196),('trimestres',21),('prueba_temporal',471),('regimenes',17)]:
 with (res/(file+'.csv')).open(encoding='utf-8-sig',newline='')as f:rows=list(csv.DictReader(f))
 assert len(rows)==size,file
 if file in ('planes','simulador','regimenes'):
  for row in rows:
   v=lambda k:float(row[k])
   if row['viable']=='False':
    assert all(not row[k] for k in ['grupo','precio','cagr','entrada','sotp'])
    continue
   assert math.isclose(v('precio')*v('titulos'),v('grupo')*v('total')+v('puente'),abs_tol=1e-6)
   assert math.isclose((v('precio')/59.93)**(365.25/1839)-1,v('cagr'),abs_tol=1e-8)
print('RKLB 1.10 · 399 pruebas · 196 combinaciones · precio y valor económico conciliados')
