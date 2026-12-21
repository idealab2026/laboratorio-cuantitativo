"""G05.04 · Compare the installed archive with section 12.1 and the HIMS renderer."""
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit
import hashlib
import json
import re
import subprocess
from thesis_contract import Tree, require

HERE = Path(__file__).resolve().parent
CONTRACT = "G05.04/documentos/2026-12-21.1"

def index_rows(tree):
    table, = [n for n in tree.all() if n.attrs.get("data-mc-key")=="table:document_index"]
    rows = []
    for tr in table.all("tr"):
        cells = [td.text for td in tr.all("td")]
        if not cells:
            continue
        link, = list(tr.all("a"))
        require(len(cells)==7 and all(cells[:4]),"índice documental incompleto")
        rows.append(dict(id=cells[0], title=cells[1], date=cells[3], href=link.attrs["href"]))
    require(rows and len(rows)==len({r["id"] for r in rows}), "referencias duplicadas o ausentes")
    return rows

def documents(ticker, rows, spec):
    groups, sources = spec["groups"], spec["sources"]
    require(re.fullmatch(r"[A-Z0-9.-]+",ticker) and len(groups)>=2 and
            len(set(groups.values()))==len(groups) and all(re.fullmatch("[a-z][a-z0-9-]*",g)
            and len(title.strip())>=4 for g,title in groups.items()), "categorías documentales")
    require(len(spec["permissions"].strip())>=24, "alcance de permisos")
    by_url = defaultdict(list)
    for row in rows:
        by_url[row["href"]].append(row)
    for code,(title,url) in spec.get("supplement",{}).items():
        require(url not in by_url and title.strip(), "fuente complementaria duplicada")
        by_url[url].append(dict(id=code,title=title,date="",href=url))
    records = []
    require(set(spec["labels"])=={b[0]["id"] for b in by_url.values()}, "cobertura del índice 12.1")
    for href,bundle in by_url.items():
        u = urlsplit(href)
        require(u.scheme=="https" and u.hostname and not u.username and not u.password and
                u.hostname not in ("docs.google.com","drive.google.com","localhost") and
                not re.search(r"[\s<>]",href), "enlace público directo")
        group,label = spec["labels"][bundle[0]["id"]]
        require(group in groups and len(label.strip())>=7,"clasificación y título legible")
        ext = Path(u.path.lower()).suffix
        kind = {".htm":"HTML",".html":"HTML",".txt":"TXT",".pdf":"PDF",".json":"JSON",
                ".xml":"XML",".csv":"CSV",".xlsx":"XLSX"}.get(ext,"Web")
        records.append(dict(href=href,group=group,label=label,kind=kind,
                            ids=[r["id"] for r in bundle],titles=[r["title"] for r in bundle],
                            date=max((r["date"] for r in bundle if re.match(r"^\d{4}-",r["date"])),default="")))
    ids = [i for r in records for i in r["ids"]]
    require(len(ids)==len(set(ids)) and set(groups)=={r["group"] for r in records},"grupos vacíos o ID repetidos")
    require(sources and all(k.strip() and v and set(v)<=set(ids) for k,v in sources.items()),"fuentes de la valoración")
    records.sort(key=lambda r:r["date"], reverse=True)
    return dict(ticker=ticker, records=records, groups=groups, sources=sources,
                permissions=spec["permissions"], count=len(rows), additional=list(spec.get("supplement",{})), extra=len(ids)-len(rows))

def render(ticker,rows,spec):
    data = documents(ticker,rows,spec)
    raw = json.dumps(spec, ensure_ascii=False,separators=(",",":")).replace("<","\\u003c")
    out = subprocess.run(["node",str(HERE/"thesis_archive.mjs")],input=json.dumps(data),
                         text=True,stdout=subprocess.PIPE,check=True)
    parts = json.loads(out.stdout)
    parts["web"] = '<script type="application/json" id="midas-documents">'+raw+'</script>'+parts["web"]
    return parts

def audit(ticker, source):
    tree = Tree(source).root
    raw = [n for n in tree.all("script") if n.id=="midas-documents"]
    require(len(raw)==1, "G05 · falta el archivo común de HIMS")
    spec = json.loads(raw[0].inner)
    rows = index_rows(tree)
    rendered = render(ticker,rows,spec)
    for side in ("web","print"):
        require(source.count(rendered[side])==1, "archivo alterado o incompleto · "+side)
    require(any(a.attrs.get("href")=="#report-documents" for h in tree.all("header") for a in h.all("a")),
            "acceso desde la portada")
    require(sum(n.id=="report-documents" for n in tree.all())==1 and
            sum(n.id=="source-end" for n in tree.all())==1,"archivo ambiguo")
    data = documents(ticker,rows,spec)
    summary = dict(contract=CONTRACT, references=len(rows), supplement=data["extra"],
                   documents=len(data["records"]), groups=len(spec["groups"]),
                   digest=hashlib.sha256(json.dumps(data,ensure_ascii=False).encode()).hexdigest())
    return summary, data

def linked_labels(pages):
    """Extract the horizontal glyphs under each annotation, joining wrapped lines."""
    for page in pages:
        glyphs = []
        for block in page.get_text("rawdict")["blocks"]:
            for line in block.get("lines", []):
                if line["dir"] != (1, 0):
                    continue
                for span in line["spans"]:
                    for char in span["chars"]:
                        x,y,u,v = char["bbox"]
                        glyphs.append((((x+u)/2,(y+v)/2),char["c"]))
        for note in page.get_links():
            if note.get("uri"):
                label = "".join(c for point,c in glyphs if point in note["from"])
                yield note["uri"], re.sub(r"\s+", "",label)


def verify_captions(fragments, data):
    # Check each target against its visible words, even for repeated shortcuts.
    by_id = {i:r for r in data["records"] for i in r["ids"]}
    expected = [by_id[i] for ids in data["sources"].values() for i in ids]
    expected.extend(r for k in data["groups"] for r in data["records"] if r["group"]==k)
    parts = iter(fragments)
    for record in expected:
        name = record["label"]+" · "+" / ".join(record["ids"])+" · "+record["kind"]
        pending = re.sub(r"\s+","",name)
        while pending:
            url,text = next(parts,(None,None))
            require(url==record["href"] and text and pending.startswith(text),
                    "rótulo o destino del PDF incorrecto · "+name)
            pending = pending[len(text):]
    require(next(parts,None) is None,"enlaces sobrantes en el anexo")


def inspect_pdf(path, data):
    """Read real pages after the last chapter, not a print-style simulation."""
    import fitz
    with fitz.open(str(path)) as pdf:
        at = [p for depth,_,p in pdf.get_toc() if depth==1]
        require(len(at)==14 and at[-2]<at[-1]<=len(pdf),"anexo independiente tras la conclusión")
        pages = list(pdf)[at[-1]-1:]
        actual = {link["uri"] for pg in pages for link in pg.get_links() if link.get("uri")}
        expected = {r["href"] for r in data["records"]}
        require(actual==expected, "destinos del anexo PDF")
        def compact(s):
            return re.sub(r"\s+","",s)
        text = compact(" ".join(pg.get_text() for pg in pages))
        for item in ["1. Fuentes de la valoración","2. Archivo por tipo de documento",
                     data["permissions"],*data["sources"],*data["groups"].values()]:
            require(compact(item) in text,"falta en el PDF · "+item)
        verify_captions(linked_labels(pages), data)
        return dict(first_page=at[-1],last_page=len(pdf),destinations=len(actual))

# Historical approvals have no retrospective effect. Both signed receipt AND served
# article must be unchanged. The previous PLTR edition cannot be reinstalled.
FROZEN = {
    "MSFT": ("57a851a35ab408dd8433f564704ec54d2482f4d106f4d3f602e66f7c84f3207b","55706b84c90dcb596923f40f1f4a2b9c140dff52956ecc983024c0774b74c386"),
    "META": ("c45e9de1335f03c57a60002f556b179876e17c001818098c0335d3f703adfdd7","2d3809b430d5c8bf8e13476041cbe06755f70324878ad5dba232f61809229d4f"),
    "RKLB": ("36d58648cdeaf59b1b6a91bde821d8d3181404931b9c670755b605069316733e","f001587c759f9f6712fe3f36d86205985426399df16b6e6a397d0dcc5f45a26b"),
    "AMZN": ("5f3577c9447d3d749d694e24d49e31f5e3dcef579d760f3852feaa2f494c29c8","9aa43a599e30fce09eef5d7fd4ba40cbc8f4545a8b90ccad94346f6d168db5f9"),
}

def frozen(ticker,receipt,web):
    return FROZEN.get(ticker)==(receipt,web)

def verify(ticker,source,seal):
    summary, data = audit(ticker,source)
    proof = seal["editorial"].get("archive",{})
    require(proof.get("index")==summary,"archivo distinto del cotejado con 12.1")
    pdf = proof.get("print",{})
    require(pdf.get("destinations")==summary["documents"] and
            1 < pdf.get("first_page",0) <= pdf.get("last_page",0)==seal["editorial"]["pages"],
            "falta inspección privada del anexo")
    review = seal.get("archive_review",{})
    require(review.get("status")=="PASS" and
            review.get("review")==seal["reviews"][-1]["sha256"]==seal["editorial"]["independent_review"]
            and review.get("index")==summary["digest"] and
            review.get("web")==seal["web"]==hashlib.sha256(source.encode()).hexdigest()
            and review.get("pdf")==seal["pdf"]==seal["editorial"]["pdf"],
            "sin dictamen documental independiente y exacto")
    checks = review.get("evidence",{})
    require(set(checks)=={"hims","desktop","mobile","search","index","print","permissions"}
            and all(re.fullmatch("[a-f0-9]{64}",v) for v in checks.values()) and
            len(set(checks.values()))==len(checks),"falta evidencia por criterio documental")
    return data

def exercise(page,data):
    """Use the installed reader, including listeners and responsive CSS."""
    root = page.locator("#report-documents")
    groups = root.locator("details[data-source-type]")
    box = root.locator('input[type="search"]')
    page.locator('header a[href="#report-documents"]').first.click(timeout=5000)
    box.wait_for(state="visible",timeout=5000)
    lead = root.locator("details.archive-valuation")
    lead.locator("summary").click(timeout=5000)
    require(lead.locator("a:visible").count()==sum(map(len,data["sources"].values())),
            "atajos de valoración ausentes")
    lead.locator("summary").click(timeout=5000)
    group_ids = list(data["groups"])
    require(groups.count()==len(group_ids),"familias ocultas")
    for i,group in enumerate(group_ids):
        panel = groups.nth(i)
        panel.locator("summary").click(timeout=5000)
        expected = [r["href"] for r in data["records"] if r["group"]==group]
        require(panel.locator("li a:visible").evaluate_all("(a)=>a.map(n=>n.getAttribute('href'))")==expected,
                "enlaces ocultos o reclasificados · "+group)
        require(panel.evaluate("""p=>[...p.querySelectorAll('li a,li span,summary')].every(a=>{
            const b=a.getBoundingClientRect();
            return a.checkVisibility({opacityProperty:true,visibilityProperty:true}) &&
                   b.width>0 && b.height>0 && b.left>=-1 && b.right<=innerWidth+1 &&
                   a.scrollWidth<=a.clientWidth+2;
        })"""),"documentos recortados · "+group)
        if i:
            panel.locator("summary").click(timeout=5000)
    box.fill("zzz-archivo-sin-coincidencias-000")
    require(root.locator("output").inner_text()=="Sin resultados" and
            root.locator("li:visible").count()==0,"filtro sin resultados")
    for record in (data["records"][0], data["records"][-1]):
        box.fill(record["ids"][-1]+" "+record["kind"])
        require(record["href"] in root.locator("li a:visible").evaluate_all("(a)=>a.map(n=>n.href)"),
                "búsqueda por referencia y formato")
    box.fill("")
    require(groups.evaluate_all("(a)=>a.every((g,i)=>!g.hidden && g.open===(i===0) && Number(g.querySelector('small').textContent)===g.querySelectorAll('li:not([hidden])').length)"),
            "el buscador no recupera los grupos y recuentos")
    groups.first.locator("summary").click(timeout=5000)
    root.locator(":scope > summary").click(timeout=5000)
    page.evaluate("()=>{history.replaceState(null,'',location.pathname);scrollTo(0,0)}")
