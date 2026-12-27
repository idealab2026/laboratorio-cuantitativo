"""RKLB 1.17 · Reproducción sin red en una carpeta temporal con Python 3.11+."""
from pathlib import Path
import hashlib
import json
import math
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
DIGEST = "8018d09df286212bc3067b7bd69506e27b3eb35e1ede3d5665ca3f227622c120"


def compare(a, b, name="resultados"):
    if isinstance(a, dict) and isinstance(b, dict) and a.keys() == b.keys():
        for k in a:
            compare(a[k], b[k], name + "." + k)
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            compare(x, y, f"{name}[{i}]")
    elif type(a) in (float, int) and type(b) in (float, int) and math.isclose(a, b, rel_tol=1e-11, abs_tol=1e-8):
        return
    elif a != b or type(a) != type(b):
        raise ValueError(f"No se reproduce {name}")


def main():
    data = (ROOT / "modelo.json").read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Huella del motor incorrecta")
    with tempfile.TemporaryDirectory() as temp:
        w = Path(temp).resolve()
        for name, body in json.loads(data).items():
            f = (w / name).resolve()
            if not f.is_relative_to(w):
                raise ValueError("Ruta no permitida")
            f.parent.mkdir(exist_ok=True, parents=True)
            f.write_bytes(body.encode("utf-8"))
        subprocess.run([sys.executable, "-E", "-s", "-B", "ejecutar.py"], cwd=w, check=True)
        results = json.loads((w / "resultados.json").read_bytes())
        compare(results, json.loads((ROOT / "resultados.json").read_bytes()))
        for v in results["casos"]:
            if v["nombre"] in {"Pesimista", "Central", "Optimista", "Extraordinario"}:
                print(v["nombre"], round(v["precio"]["precio"], 2), "USD")
        print(len(results["casos"]), "planes reproducidos")


if __name__ == "__main__":
    main()
