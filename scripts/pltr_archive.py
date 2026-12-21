"""PLTR 9.4.7. Rebuild the documentary addendum from the signed section 12.1."""
from thesis_contract import Tree, require
from thesis_archive import index_rows, render
import re

GROUPS = dict(presentation="Presentaciones", earnings="Resultados y previsiones",
              quarterly="Informes trimestrales", annual="Informes anuales",
              governance="Gobierno y remuneración", trades="Operaciones de directivos",
              sec="Datos y registros de la SEC", market="Mercado y tipos de interés",
              peer="Empresas comparables", model="Cálculos de IDEA LAB")
SOURCES = {"Cuentas y previsiones": ["K","Q","R","D"],
           "Capital y remuneración": ["V","H"],
           "Cotización, tipos y comparable": ["B","T","M21","MP"],
           "Reproducción de los escenarios": ["C"]}
LABELS = {
    "D": ("presentation","Actualización del negocio · T3 2026"),
    "H": ("sec","Palantir · Datos contables de la SEC"),
    "S": ("sec","Palantir · Registro de documentos de la SEC"),
    "P": ("sec","EDGAR · Consulta de empresas comparables"),
    "B": ("market","Palantir · Cierres en Nasdaq"),
    "T": ("market","Tesoro de Estados Unidos · Curva de tipos de 2026"),
    "A": ("market","Palantir · Historial ajustado"),
    "SPY": ("market","SPY · Historial ajustado"),
    "MP": ("market","Microsoft · Historial de cotización"),
    "M": ("peer","Microsoft Fabric · Ontología y fuentes de datos"),
    "MSFT": ("peer","Microsoft · Resultados del T1 fiscal de 2027"),
    "SNOW": ("peer","Snowflake · Resultados trimestrales"),
    "NOW": ("peer","ServiceNow · Resultados del T3 2026"),
    "C": ("model","Palantir · Modelo y cálculos reproducibles"),
}

def describe(row):
    code,title,date = row["id"],row["title"],row["date"]
    if code in LABELS:
        return LABELS[code]
    if code in ("GA","GB"):
        return "earnings","Previsión para 2021 · "+date
    if code.startswith("SD"):
        return "trades",title+" · "+date
    if code.startswith("P"):
        return "peer",title+" · "+date
    if re.fullmatch(r"M\d+",code):
        form="10-K" if "10k" in row["href"] or title.endswith("-06-30") else "10-Q"
        return "peer",title+" · "+form
    if title=="DEF 14A":
        return "governance","DEF 14A · Junta y remuneración · "+date
    year,month=map(int,date.split("-")[:2])
    if title=="10-K":
        return "annual","10-K · Ejercicio "+str(year-1)+" · "+date
    require(title in ("8-K","10-Q"),"clasificar "+code)
    q=(month-1)//3 or 4
    period=f"T{q} {year-int(q==4)}"
    if title=="10-Q":
        return "quarterly","10-Q · "+period+" · "+date
    return "earnings","8-K · "+period+" · "+date

def manifest(rows):
    by_url={}
    for row in rows:
        by_url.setdefault(row["href"],[]).append(row)
    require(len(rows)==116 and len(by_url)==110,"cobertura PLTR 9.4.7")
    catalog={}
    for bundle in by_url.values():
        dated=[x for x in bundle if re.match(r"^\d{4}-",x["date"])]
        row=dated[-1] if dated else bundle[0]
        group,label=describe(row)
        catalog[bundle[0]["id"]]=[group,label]
    catalog["IGV"]=["market","IGV · Historial ajustado · Referencia sectorial del alfa"]
    return dict(supplement={"IGV":["IGV · Serie sectorial del apartado 9.11","https://stockanalysis.com/etf/igv/history/"]},groups=GROUPS,sources=SOURCES,labels=catalog,
        permissions="Los originales y los cálculos se consultan en los enlaces públicos. El PDF de la tesis y la hoja de valoración requieren permiso del propietario.")

def build(original):
    tree=Tree(original).root
    rows=index_rows(tree)
    archive=render("PLTR",rows,manifest(rows))
    old,=[n for n in tree.all() if n.id=="report-documents"]
    end,=[n for n in tree.all() if n.id=="source-end"]
    header=original[:old.start].replace('>Modelo y datos</a>', '>Modelo y datos</a> <a href="#report-documents">Documentación oficial</a>')
    return header+archive["web"]+original[old.end:end.start]+archive["print"]+original[end.end:]
