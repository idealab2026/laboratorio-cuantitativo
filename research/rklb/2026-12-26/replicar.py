from pathlib import Path
import json,sys,subprocess,hashlib
assert __debug__
root=Path(__file__).resolve().parent
src=root/'modelo.json'
if hashlib.sha256(src.read_bytes()).hexdigest()!='6e7058e93441d66c2b5b7ce5866da017566a649b7363d93e83b320f2e8f1b4b7':raise ValueError('Compruebe el archivo original del modelo')
output=root/'RKLB-1.13'
output.mkdir(exist_ok=False)
for key,data in json.loads(src.read_text(encoding='utf-8')).items():
 t=output/key
 if t.is_absolute() and not t.resolve().is_relative_to(output):raise ValueError(key)
 t.parent.mkdir(parents=True,exist_ok=True)
 t.write_bytes(data.encode('utf-8'))
subprocess.run([sys.executable,'-B','proyectar.py'],cwd=output,check=True)
