"""MIDAS · lectura sin ejecutar scripts, registro en orden real y control G05."""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from collections import Counter
from html import escape, unescape
from html.parser import HTMLParser
from pathlib import Path


def require(test, message):
    if not test:
        raise ValueError("G05 · " + message)


def digest(s):
    return hashlib.sha256(s.encode() if isinstance(s, str) else s).hexdigest()


def compact(s):
    return " ".join(unicodedata.normalize("NFC", s).split())


class Element:
    def __init__(self, source, tag, attrs, start, opening, parent):
        self.source, self.tag, self.attrs = source, tag, dict(attrs)
        self.start, self.opening, self.parent = start, opening, parent
        self.stop = self.end = start + len(opening)
        self.children = []

    @property
    def raw(self):
        return self.source[self.start:self.end]

    @property
    def inner(self):
        return self.source[self.start+len(self.opening):self.stop]

    @property
    def text(self):
        return compact(unescape(re.sub(r"<[^>]*>", " ", self.inner)))

    @property
    def id(self):
        return self.attrs.get("id", "")

    def has(self, name):
        return name in self.attrs.get("class", "").split()

    def inside(self, *tags):
        p = self.parent
        while p:
            if p.tag in tags or any(p.has(t) for t in tags):
                return True
            p = p.parent
        return False

    def all(self, *tags):
        for n in self.children:
            if not tags or n.tag in tags:
                yield n
            yield from n.all(*tags)


class Tree(HTMLParser):
    """Conservar el HTML revisado byte a byte incluso al cambiar el orden de bloques."""
    void = set("area base br col embed hr img input link meta param source track wbr".split())

    def __init__(self, raw):
        super().__init__(convert_charrefs=False)
        self.raw = raw
        self.lines = [0] + [m.end() for m in re.finditer("\n", raw)]
        self.root = self.current = Element(raw, "root", [], 0, "", None)
        self.feed(raw)
        self.close()
        require(self.current == self.root, "etiqueta sin cerrar " + self.current.tag)

    def position(self):
        line, column = self.getpos()
        return self.lines[line-1]+column

    def handle_starttag(self, tag, attrs):
        opening = self.get_starttag_text()
        n = Element(self.raw, tag, attrs, self.position(), opening, self.current)
        require(len(attrs)==len(n.attrs), "atributo duplicado en " + tag)
        self.current.children.append(n)
        if tag not in self.void and not opening.endswith("/>"):
            self.current = n

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if tag in self.void:
            return
        n = self.current
        require(n.tag==tag, "cierre de "+tag+" en "+n.tag)
        n.stop = self.position()
        n.end = self.raw.index(">", n.stop)+1
        self.current = n.parent


def splice(text, edits):
    out, start = [], 0
    for pos, end, value in sorted(edits):
        require(pos >= start, "cambios solapados")
        out.extend((text[start:pos],value))
        start=end
    return "".join(out)+text[start:]


def numbers(f):
    return {f"{i}.{j}": (key, title) for i,(key,_) in enumerate(f["sections"],1)
            for j,title in enumerate(f["subsections"][key],1)}


def subhead(code, title, detail="", level=4):
    flag = " data-midas94-heading" if code.startswith("9.4.") else ""
    if code == "9.10.1":
        flag += ' data-extraordinary-heading class="xe-chapter"'
    if detail and compact(unescape(re.sub("<[^>]+>", "", detail))).casefold() == title.casefold():
        detail = ""
    if detail:
        detail = '<small class="mc-context">'+detail+'</small>'
    return (f'<h{level} id="sub-{code.replace(".", "-")}" data-mc-part="{code}"{flag}>'
            f'{code}. {escape(title)}{detail}</h{level}>')


def each_part(f, code):
    return [(number, title) for number,title in f["parts"].items()
            if number.rsplit(".",1)[0]==code]


def market(body, f, verdict):
    nodes=Tree(body).root.children
    cash=next(n for n in nodes if n.id=="cash-94")
    modern=cash.children
    archive=[n for n in nodes if n.id not in {"cash-94","market94-data"} and n.tag!="h3"]
    # Preserve the input blocks, including the print panels and source calculations.
    require(len(archive)==16 and len(modern)==41, "ha cambiado el material de 9.4")
    groups=[
        archive[:4]+modern[:5],
        archive[4:5]+[modern[6],modern[11]],
        archive[5:6]+[modern[5]]+modern[12:16],
        archive[6:]+modern[7:11]+modern[16:18]+modern[21:23],
        [],
        modern[18:21]+modern[23:36],
        modern[36:]
    ]
    require(Counter(sum(groups, []))==Counter(archive+modern), "pérdida o duplicado en 9.4")
    # Prior print-only panels in the sealed edition used a different share
    # date for 2021Q4. Preserve their signed bytes in the archived master.
    # The reader builds every physical panel from the one visible data matrix.
    old=archive[8]
    require(old.has("print-panels") and digest(old.raw)=="f83bc7259abbf64e2f8d53ae4bdda668cfd99d2bed926580ed35d45eac305268",
            "versión del panel histórico de 9.4.4")
    headings=each_part(f,"9.4")
    require(len(headings)==len(groups), "orden de mercado")
    blocks=[]
    for i,((num,label), rows) in enumerate(zip(headings, groups)):
        blocks.append('<div class="m94-order-block">'+subhead(num,label)+(verdict if i==4 else "")
                      +"".join(('<p class="note">La comparación mantiene los títulos y el balance del mismo cierre. '
                                 'En el último trimestre de 2021 se usan las acciones a 31 de diciembre. '
                                 'Los paneles históricos del expediente empleaban la portada del 18 de febrero de 2022. '
                                 'La edición vigente imprime la misma serie que la web.</p>') if x is old else x.raw
                                for x in rows)+'</div>')
    return nodes[0].raw+'<div class="m94" id="cash-94" data-midas-94-layout="editorial">'+"".join(blocks)+'</div>'


def sensitivities(body,f):
    nodes=Tree(body).root.children
    require(len(nodes)==6 and nodes[-1].id=="hims-exito", "material de sensibilidad")
    title,a,b,c,style,success=nodes
    parts=each_part(f,"9.10")
    require([len(n.children) for n in (a,b,c)]==[7,5,2] and len(parts)==7,"bloques de 9.10")
    piece=success.raw
    notes=each_part(f,"9.10.1")
    require(len(list(success.all("h5")))==len(notes),"análisis de éxito")
    for h,(code,name) in zip(success.all("h5"),notes):
        require(h.text==name,"subtítulo de éxito")
        piece=piece.replace(h.raw,subhead(code,name,level=5),1)
    first=next(success.all("h4"))
    require(first.text=="9.10.1. "+parts[0][1],"cambio en 9.10.1")
    piece=piece.replace(first.raw,subhead(*parts[0]),1)
    sections=[a.children[1:3],a.children[3:5]+c.children,a.children[5:],b.children[:3],
              b.children[3:],a.children[:1]]
    require(Counter(sum(sections,[]))==Counter(a.children+b.children+c.children),"pérdida en 9.10")
    result=title.raw+style.raw+piece
    for (code,name),items in zip(parts[1:],sections):
        result+='<div class="m94 decision-body">'+subhead(code,name)+"".join(n.raw for n in items)
        if code=="9.10.7":
            result+=('<div class="m94-text"><p>La conclusión sigue siendo esperar evidencia. '
                     'Revisar el escenario central si el crecimiento de las altas y el coste por abonado '
                     'confirman la mejora de caja sin aumentar la dilución prevista. Comprobar primero '
                     'la financiación de los vencimientos y después el retorno de la reinversión. '
                     'Si falta liquidez, suspender el precio. Una subida aislada del múltiplo o una '
                     'bajada del coste de capital no acredita una mejora operativa.</p>'
                     '<p>Contrastar con <a href="#sub-9-3">financiación</a>, '
                     '<a href="#sub-11-4">invalidación</a> y <a href="#sub-13-1">conclusión</a>.</p></div>')
        result+='</div>'
    return result


def arrange(markup, f, verdict, headings_by_section):
    # The archived note for the calls appeared before its own heading.
    markup,count=re.subn(r'(<section id="sub-12-2">)(<div.*?</div>)(<h3>12\.2\..*?</h3>)',r'\1\3\2',markup,count=1,flags=re.S)
    require(count==1,"orden de 12.2")
    tree=Tree(markup).root
    secs=[n for n in tree.all("section") if n.id.startswith("sub-")]
    require([n.id[4:].replace("-",".") for n in secs]==list(numbers(f)), "orden de epígrafes")
    edits=[]
    for n in secs:
        code=n.id[4:].replace("-",".")
        if code in ("9.4","9.10"):
            body=market(n.inner, f, verdict) if code=="9.4" else sensitivities(n.inner, f)
            edits.append((n.start+len(n.opening),n.stop,body))
            continue
        headings=[x for x in n.all("h4") if not x.inside("figure") and not x.id]
        for (num,name),index in zip(each_part(f,code), headings_by_section.get(code,[])):
            h=headings[index]
            edits.append((h.start,h.end,subhead(num,name,h.inner)))
    expanded=splice(markup,edits)
    # Analytical sublabels have a stable address inside their parent. Captions
    # remain captions, not additional analytical positions.
    for number,labels in f["checks"].items():
        for i,label in enumerate(labels,1):
            original="<h4>"+escape(label)+"</h4>"
            require(expanded.count(original)==1,"rótulo analítico "+label)
            target="analysis-"+number.replace(".","-")+"-"+str(i)
            expanded=expanded.replace(original,'<h4 id="'+target+'" data-mc-check="'+number+'">'+escape(label)+'</h4>',1)
    return math_projection(expanded)


def hims_bindings(root):
    return json.loads((root/"docs/THESIS_HIMS_BINDINGS.json").read_text(encoding="utf-8"))


def schema_digest(frame):
    return digest(json.dumps(frame,sort_keys=True,ensure_ascii=False,separators=(",",":")))


def validate_frame(f):
    mains=numbers(f)
    require(len(f["sections"])==13 and len(mains)==99 and list(f["plan"])==list(mains),
            "capítulos o epígrafes del contrato")
    wanted=[v for items in f["plan"].values() for v in items]
    require(len(wanted)==len(set(wanted)), "identificador de entrega duplicado")
    rows={}
    for kind in ("table","chart","part"):
        expected=list(f["parts"]) if kind=="part" else [row[0] for row in f[kind+"s"]]
        require([v.split(":",1)[1] for v in wanted if v.startswith(kind+":")]==expected, "orden de "+kind)
        if kind!="part":
            rows.update({kind+":"+r[0]:r for r in f[kind+"s"]})
    require(set(f["series"])=={r[0]for r in f["charts"]} and all(
        values and len(set(values))==len(values) and all(v.strip() for v in values)
        for values in f["series"].values()), "series o dimensiones de gráficas")
    require(set(f["calculations"])|set(f["notes"])|set(f["checks"]) <= (set(mains)|set(f["parts"])), "cálculo fuera de la jerarquía")
    for code,items in f["plan"].items():
        current=code
        counts=Counter()
        for ref in items:
            if ref.startswith("part:"):
                target=ref[5:]
                parent=target.rsplit(".",1)[0]
                counts[parent]+=1
                require((current==parent or current.startswith(parent+".")) and
                        target==parent+"."+str(counts[parent]) and target.startswith(code+"."),
                        "subepígrafe fuera de orden "+ref)
                current=target
            else:
                require(ref in rows and (rows[ref][1],rows[ref][3])==mains[code],"ubicación de "+ref)
    require(len(each_part(f,"9.10"))==7 and len(each_part(f,"9.4"))==7, "sensibilidad o múltiplos incompletos")


def series_or_columns(f, key):
    kind,name=key.split(":",1)
    if kind=="chart":
        return f["series"][name]
    return next(row[4] for row in f["tables"] if row[0]==name)


def clean_source(raw):
    # Only the presentation layer and the base URL change between media.
    raw=re.sub(r'<(text|span) data-midas-mark="(?:panel|series)"[^>]*>@IdeaLabES</\1>',"",raw)
    return (raw.replace("<details open","<details").replace("https://idealab2026.github.io/laboratorio-cuantitativo/src/","../../src/"))


def tokens(n):
    return re.findall(r"[-+−]?\d+(?:[.,]\d+)*(?:\s*[%×])?", n.text)


def items_in(sec):
    for el in sec.all("h4","h5","table","figure"):
        if el.inside("print-panels"):
            continue
        if el.tag in ("h4","h5") and "data-mc-part" not in el.attrs:
            continue
        yield el


def locate(f, markup):
    root=Tree(clean_source(markup)).root
    chapters=[n for n in root.all("section") if not n.inside("section")]
    require([(n.id,n.children[0].text)for n in chapters]==[(key,str(i)+". "+name)
            for i,(key,name) in enumerate(f["sections"],1)], "capítulos, títulos u orden")
    sections=[n for n in root.all("section") if n.id.startswith("sub-")]
    main=numbers(f)
    require(len(sections)==len(main) and len(list(root.all("section")))==len(chapters)+len(main),"sección inesperada o ausente")
    for (number,(sid,title)),sec in zip(main.items(),sections):
        require((sec.parent.id,sec.id,sec.children[0].tag,sec.children[0].text)==
                (sid,"sub-"+number.replace(".","-"),"h3",number+". "+title),"jerarquía o título "+number)
    return root, dict(zip(main,sections))


def table_columns(node):
    return [col.text for col in next(node.all("tr")).children if col.tag in ("th","td")]


def inspect_hims(markup, f, annotated=False):
    """Manifest of the actual analytical nodes, not a count of the template."""
    root,sections=locate(f,markup)
    verify_equations(root)
    all_ids=[n.id for n in root.all() if n.id]
    require(len(all_ids)==len(set(all_ids)), "ancla repetida en la tesis")
    result,edits={},[]
    total=Counter()
    for code,sec in sections.items():
        heading=code
        checks=[]
        for h in sec.all("h4","h5","h6"):
            if h.attrs.get("data-mc-part"):
                heading=h.attrs["data-mc-part"]
            if "data-mc-check" in h.attrs:
                require(h.attrs["data-mc-check"]==heading,"análisis desplazado "+h.text)
                checks.append((heading,h.text))
        require(checks==[(n,s) for n,labels in f["checks"].items() if n.startswith(code+".") for s in labels],
                "análisis no registrado o desplazado "+code)
        seen=list(items_in(sec))
        expected=f["plan"][code]
        require(len(seen)==len(expected),"elemento ausente o adicional en "+code)
        entries={}
        parent=code
        for key,node in zip(expected,seen):
            typ,label=key.split(":",1)
            if typ=="part":
                require(node.attrs.get("data-mc-part")==label and node.id=="sub-"+label.replace(".","-")
                        and node.tag=="h"+str(label.count(".")+2)
                        and node.text.startswith(label+". "+f["parts"][label]),"subepígrafe "+label)
                parent=label
                continue
            require(node.tag==("figure" if typ=="chart" else "table"),"tipo/orden "+key)
            anchor=node.id or "mc-"+typ+"-"+label
            if annotated:
                require(node.attrs.get("data-mc-slot")==key and node.id==anchor,"identificador "+key)
            else:
                attrs=' data-mc-slot="'+key+'"'+(' id="'+anchor+'"' if not node.id else "")
                edits.append((node.start+len(node.opening)-1,node.start+len(node.opening)-1,attrs))
            values=tokens(node)
            entry={"at":parent,"anchor":anchor,"values":len(values),"numeric":digest("|".join(values)),
                   "data":digest(node.inner)}
            if typ=="table":
                columns=table_columns(node)
                require(len(columns)==len(series_or_columns(f,key)) and len(list(node.all("tr")))>1, "columnas "+key)
                entry["columns"]=columns
            else:
                panels=list(node.all("svg"))
                require(bool(panels), "gráfica sin paneles "+key)
                entry["panels"]=len(panels)
                entry["series"]=digest(json.dumps([series_or_columns(f,key),*[p.inner for p in panels]],ensure_ascii=False))
            entries[key]=entry
        # Physical fragments are generated only at display time from a logical table.
        fragments=[t for t in sec.all("table") if t.inside("print-panels")]
        require(not fragments,"panel de impresión no registrado")
        for el in sec.all("table","figure","svg","math"):
            total[el.tag]+=1
        raw=re.sub(r' data-mc-slot="[^"]+"(?: id="mc-[^"]+")?',"",sec.inner)
        result[code]={"content":digest(raw),"items":entries,
                      "equations":[digest(n.inner)for n in sec.all("math")],
                      "headings":[n.text for n in sec.all("h4","h5","h6") if not n.inside("figure") and "data-mc-part" not in n.attrs]}
    for tag in total:
        require(total[tag]==sum(not n.inside("midas-front") for n in root.all(tag)),"elemento fuera de epígrafe "+tag)
    return result,edits


def compare(actual,expected):
    require(list(actual)==list(expected),"inventario de epígrafes")
    for key,base in expected.items():
        candidate=actual[key]
        require(list(candidate['items'])==list(base['items']),"orden de tablas y gráficas "+key)
        for item,record in base["items"].items():
            require(record==candidate["items"][item],"datos, serie, columnas o localizador de "+item)
        require(candidate==base,"texto, fórmulas o encabezados sin registrar en "+key)


def print_index(frame, inventory):
    """Human-readable links also yield real named destinations in Chromium's PDF."""
    link=lambda anchor,title: '<a href="#'+anchor+'">'+escape(title)+'</a>'
    rows=[]
    for number,record in inventory.items():
        row=[link("sub-"+number.replace(".","-"),number)]
        count=Counter()
        for key in frame["plan"][number]:
            typ,name=key.split(":",1)
            count[typ]+=1
            if typ=="part":
                row.append(link("sub-"+name.replace(".","-"),name))
            else:
                row.append(link(record["items"][key]["anchor"],("T" if typ=="table" else "G")+str(count[typ])))
        row[0]=link("sub-"+number.replace(".","-"),number+" "+numbers(frame)[number][1])
        rows.append("<div>"+row[0]+("<br>"+" · ".join(row[1:]) if len(row)>1 else "")+"</div>")
    return ('<div class="mc-directory"><strong>Localizadores de la tesis</strong>'
            '<p>Los enlaces siguen el orden de lectura de cada epígrafe. T identifica las tablas y G las gráficas. '
            'La numeración de cada tipo empieza de nuevo en cada epígrafe.</p><div>'+"".join(rows)+"</div></div>")


LAYOUT = """<style>
[data-mc-part]{color:#102d4b;scroll-margin-top:var(--mr-offset,55px);break-after:avoid}
h4[data-mc-part],#cash-94 h4[data-mc-part]{font:700 1.17rem/1.26 Georgia,serif;padding:0 0 .45em;margin:1.55em 0 .75em;background:transparent;border-bottom:1px solid #bc9551}
.mc-context{display:block;color:#435e76;font:500 .88em/1.35 Arial,sans-serif;margin:.32em 0 0}
@media print,screen and (min-width:950px){
 body #cash-94 .m94-order-block>p,.m94-editorial-verdict p{column-count:2;column-gap:6mm;column-fill:balance;text-align:justify!important;text-align-last:left!important;break-inside:avoid-page}
}
@media print{
 h4[data-mc-part],#cash-94 h4[data-mc-part]{font-size:12pt!important;margin:12pt 0 6pt!important}
 .mc-directory{break-before:page;font:9pt/1.39 Arial,sans-serif;color:#173f60}
 .mc-directory>strong{font:700 17pt Georgia,serif}
 .mc-directory>div{column-count:2;column-gap:13pt;column-rule:1px solid #ccd9e5}
 .mc-directory>div>div{break-inside:avoid;border-top:.5pt solid #dae5ef;padding:2pt 0}
 .mc-directory a:first-child{font-weight:bold}
 #cash-94 .table-wrap.table-wide-screen{display:none!important}
 #cash-94 .print-panels{display:block!important}
 body.mr-ready #cash-94 .m94-order-block figure.m94-fig{break-inside:avoid-page!important;page-break-inside:avoid!important;display:inline-block!important;width:100%!important;box-sizing:border-box;vertical-align:top}
 body.mr-ready #cash-94 #sales_cash_ltm,body.mr-ready #cash-94 #cash_price_divergence{break-before:page!important}
 #cash-94 .print-panels .table-wrap{display:block!important}
}
</style>"""


def certify_markup(root, markup, f, printing):
    validate_frame(f)
    receipt=hims_bindings(root)
    require(receipt["version"]==f["version"] and receipt["schema_sha256"]==schema_digest(f),"contrato sin ratificar")
    actual,edits=inspect_hims(markup,f)
    compare(actual,receipt["sections"])
    # Correct offsets for open details and fully qualified print URLs.
    doc=Tree(markup).root
    exhibits=[n for n in doc.all("table","figure")if not n.inside("print-panels")]
    edits=[(n.start+len(n.opening)-1,n.start+len(n.opening)-1,edit[2]) for n,edit in zip(exhibits,edits)]
    result=splice(markup,edits).replace('<header class="review-cover">',LAYOUT+'<header class="review-cover">',1)
    require(result.count(LAYOUT)==1,"faltan estilos del contrato")
    if printing:
        # The signed reader divides wide tables into physical panels. Point PDF
        # destinations at the first visible panel, never the display:none original.
        result=result.replace("</html>", """<script>
for(const w of document.querySelectorAll(".table-wrap.table-wide-screen")){
 const t=w.querySelector("table[data-mc-slot]"), panels=w.nextElementSibling;
 if(t && panels?.classList.contains("print-panels")){
   panels.id=t.id;t.removeAttribute("id");
 }
}
</script></html>""",1)
    if printing:
        pivot='</section></section><script>'
        require(result.count(pivot)==1,"destino del índice PDF")
        result=result.replace(pivot,'</section></section>'+print_index(f,actual)+'<script>')
    # Compare each physical panel (including repeated identifying columns)
    # to its source. An integrity failure makes the PDF fail G05 as well.
    audit="""<script>
(()=>{
 const issues=[],panels=[...document.querySelectorAll("section .print-panels")];
 for(const p of panels){
  const source=p.previousElementSibling?.querySelector("table[data-mc-slot]");
  if(!source){issues.push("source");continue}
  const covered=new Set();
  for(const wrapper of p.querySelectorAll("[data-original-columns]")){
   const cols=wrapper.dataset.originalColumns.split(",").map(Number),copy=wrapper.querySelector("table");
   if(!copy||copy.rows.length!==source.rows.length){issues.push("rows");continue}
   for(const [i,row] of [...copy.rows].entries()){
    if(row.cells.length!==cols.length || cols.some((n,k)=>row.cells[k].textContent!==source.rows[i].cells[n]?.textContent))issues.push("values");
   }
   for(const n of cols)covered.add(n);
  }
  if(covered.size!==source.rows[0].cells.length)issues.push("columns");
 }
 if(panels.length!==document.querySelectorAll("section .table-wide-screen").length)issues.push("panels");
 document.documentElement.dataset.mcPanels=issues.length?"error":"ok";
 if(issues.length){document.body.prepend("MC_PANEL_MISMATCH");throw Error("Paneles sin conciliar")}
})();
</script>"""
    return result.replace("</html>",audit+"</html>",1)


def previous_catalogue(f, receipt):
    """Project the archived version for its pre-existing digest, never for new approvals."""
    prior=receipt["legacy"]
    old={key:f[key] for key in ("sections","subsections")}
    for kind in ("charts","tables"):
        by_key={row[0]:row for row in f[kind]+prior["prior"][kind]}
        old[kind]=[by_key[k] for k in prior[kind]]
    return old


def expected_destinations(f, inventory):
    ids={"sub-"+n.replace(".","-") for n in list(numbers(f))+list(f["parts"])}
    for sec in inventory.values():
        for item in sec["items"].values():
            require(item["anchor"] not in ids, "destino repetido")
            ids.add(item["anchor"])
    return ids


def audit_destinations(f, inventory, pages, total):
    ids=expected_destinations(f,inventory)
    require(set(pages)==ids and all(type(p) is int and 1<p<=total for p in pages.values()),
            "destinos físicos PDF ausentes, repetidos o fuera de rango")
    last=1
    for code,record in inventory.items():
        anchors=["sub-"+code.replace(".","-")]
        anchors.extend("sub-"+key[5:].replace(".","-") if key.startswith("part:") else
                       record["items"][key]["anchor"] for key in f["plan"][code])
        for anchor in anchors:
            require(pages[anchor]>=last,"orden en PDF de "+anchor)
            last=pages[anchor]


def verify_publication(root, frame, article, print_html, printed):
    """Validate both rendered artifacts separately against the independently bound release."""
    validate_frame(frame)
    receipt=hims_bindings(root)
    require(receipt["schema_sha256"]==schema_digest(frame) and receipt["version"]==frame["version"],
            "versión o contrato sin revisión")
    evidence=receipt["evidence"]
    require(evidence and all(digest((root/path).read_bytes())==sha for path,sha in evidence.items()),
            "registro, motor o fuente de figuras alterados")
    binding=printed["contract"]
    require(binding["sha256"]==digest((root/"docs/THESIS_HIMS_BINDINGS.json").read_bytes())
            and binding["version"]==frame["version"],"recibo estructural de otra edición")
    web,_=inspect_hims(article,frame,True)
    pdf,_=inspect_hims(print_html,frame,True)
    compare(web,receipt["sections"])
    compare(pdf,web)
    verify_market_bridge(root,article)
    require(set(receipt["trace"])=={k for r in web.values() for k in r["items"]},
            "entrega sin referencia de trazabilidad")
    require(all(node["path"] in evidence and node["locator"] for node in receipt["trace"].values()),
            "referencia de origen sin vincular")
    pages=binding["pages"]
    audit_destinations(frame,web,pages,printed["pdf"]["pages"])
    for k,item in web.items():
        require(printed["subsections"]["sub-"+k.replace(".","-")]==pages["sub-"+k.replace(".","-")],
                "página de "+k)
    return {key:dict(at=entry["at"],page=pages[entry["anchor"]],anchor="#"+entry["anchor"],
                     numeric_sha256=entry["numeric"],data_sha256=entry["data"],source=receipt["trace"][key])
            for record in web.values() for key,entry in record["items"].items()}


def release_pdf_map(root,source,frame):
    """Read the actual private file locally. Only the page map and hashes can leave this step."""
    from pypdf import PdfReader
    reader=PdfReader(source)
    raw={name.lstrip("/"):reader.get_destination_page_number(n)+1 for name,n in reader.named_destinations.items()}
    manifest=hims_bindings(root)["sections"]
    wanted=expected_destinations(frame,manifest)
    pages={key:raw[key] for key in sorted(wanted) if key in raw}
    audit_destinations(frame,manifest,pages,len(reader.pages))
    return {"version":frame["version"],"sha256":digest((root/"docs/THESIS_HIMS_BINDINGS.json").read_bytes()),
            "pages":pages}


def positions(f):
    for number in numbers(f):
        yield "main:"+number,number
        parent=number
        for key in f["plan"][number]:
            if key.startswith("part:"):
                parent=key[5:]
            yield key,parent


def verify_candidate(frame, coverage, registry, ticker):
    """New editions must supply two separately extracted manifests in reading order."""
    expected=list(positions(frame))
    required=[key for key,where in expected]
    require(coverage.get("parts")==frame["parts"] and coverage.get("calculations")==frame["calculations"],
            "faltan subepígrafes o familias de cálculo")
    rows={kind+":"+v["id"]:v for kind in ("chart","table") for v in coverage[kind+"s"]}
    from audit_thesis_standard import extract_numeric_tokens
    require(coverage.get("checks")==frame["checks"],"faltan controles analíticos")
    signatures=[]
    bound=set()
    for channel in ("web","pdf"):
        document=coverage.get("rendered",{}).get(channel,{})
        require(re.fullmatch(r"[a-f0-9]{64}",document.get("sha256","")),"huella de "+channel)
        records=document.get("elements",[])
        require([node.get("key") for node in records]==required,"elementos ausentes, adicionales, duplicados o desordenados en "+channel)
        seen=set()
        page=0
        signature=[]
        for (key,where),node in zip(expected,records):
            locator=node.get("locator","")
            require(node.get("at")==where and locator and locator not in seen,"ubicación o localizador duplicado "+key)
            seen.add(locator)
            if channel=="pdf":
                require(type(node.get("page")) is int and page<=node["page"]<=document.get("pages",0)
                        and node["page"]>0,"paginación de "+key)
                page=node["page"]
            else:
                require(re.fullmatch(r"#[\w.-]+",locator),"destino web de "+key)
            row=rows.get(key)
            text=node.get("text","")
            require(isinstance(text,str) and text.strip() and node.get("content_sha256")==digest(text),
                    "texto exportado sin vincular "+key)
            status=node.get("status")
            require(status in ("rendered","not_applicable","owner_exception"),"estado de "+key)
            if row:
                require(status==row["status"] and locator==row[channel+"_locator"],"contradicción con ficha "+key)
                spec=series_or_columns(frame,key)
                require(node.get("fields")==spec,"columnas o series de "+key)
            if status!="rendered":
                require(len(node.get("reason","").strip())>=12 and (not row or row.get("reason")==node["reason"]),
                        "falta explicar por qué no aplica "+key)
                require(node["reason"] in text,"motivo no visible "+key)
                if status=="owner_exception":
                    # No unreviewed exceptions. A new approved record requires a versioned change.
                    approved=frame.get("exceptions",{}).get(ticker,{}).get(key)
                    require(approved and approved.get("owner_approval") and node.get("approval")==approved["owner_approval"]
                            and approved.get("reason")==node["reason"] and approved.get("version")==frame["version"],
                            "falta autorización expresa "+key)
            else:
                refs=node.get("record_ids",[])
                require(refs and all(r in registry for r in refs),"trazabilidad de "+key)
                if key.startswith(("part:","main:")) and where in frame["calculations"]:
                    require(any(registry[r].get("kind")=="calculated" for r in refs),"fórmulas sin cálculo registrado "+where)
                values=node.get("values",[])
                actual=extract_numeric_tokens(text)
                require(len(actual)==node.get("number_count")==len(values)
                        and [item.get("raw") for item in values]==actual,"cobertura numérica de "+key)
                if row and not actual:
                    require(node.get("qualitative") and len(node.get("evidence","").strip())>12,
                            "faltan cifras o evidencia cualitativa "+key)
                for item in values:
                    ref=item.get("record_id")
                    require(ref in refs and item["value"]==registry[ref]["value"],"cifra sin reconciliar en "+key)
                    bound.add(ref)
                    value=item["value"]
                    # Formatted quantities require a recorded display value when
                    # the original is in a different unit or rounded.
                    renderings=registry[ref].get("display",[])
                    require(isinstance(renderings,list) and (str(value)==item["raw"] or item["raw"] in renderings),
                            "presentación numérica sin correspondencia "+key)
            signature.append({k:v for k,v in node.items() if k not in ("locator","page")})
        signatures.append(signature)
    require(signatures[0]==signatures[1],"web y PDF no coinciden")
    require(len(bound)>1,"evidencia numérica vacía o única para toda la tesis")


def verify_market_bridge(root, html):
    """Independently reconcile the reader's 12-row market verdict with its operands."""
    import statistics
    import subprocess
    js = """
import {series94,next94} from './src/thesis-cash.mjs';
import {actual943} from './src/thesis-economics.mjs';
const d=series94.HIMS,c=next94(d).paths[1];
console.log(JSON.stringify({series:d.rows,units:actual943.kpis,
 base:{price:c.price,shares:c.shares,funds:c.funds.at(-1),ev:c.ev,sales:c.sales,multiple:c.multiple}}));
"""
    data=json.loads(subprocess.run(["node","--input-type=module","-e",js],cwd=root,
                                   text=True,capture_output=True,check=True).stdout)
    history=[r for r in data["series"] if r["p"]!="REF"]
    ref=data["series"][-1]
    require(ref["p"]=="REF","fecha de mercado sin referencia")
    first=history[0]
    by_period={r["p"]:r for r in history}
    units={p[0]:p[1] for p in data["units"]}
    change=lambda a,b:100*(b/a-1)
    sales,price=[change(first[key],ref[key]) for key in ("sales","price")]
    c=data["base"]
    ev=lambda r:r["ev"]/r["sales"]
    ps=lambda r:r["price"]*r["shares"]/r["sales"]
    proxy=(c["price"]*c["shares"]+c["funds"]["debt"]-c["funds"]["end"])/c["sales"]
    expected=[[sales],[price],[sales-price],[change(units["2025Q3"],units["2026Q3"])],
              [change(by_period["2025Q3"]["price"],by_period["2026Q3"]["price"])],
              [statistics.median(map(ev,history)),ev(ref)],[statistics.median(map(ps,history)),ps(ref)],
              [ref["n"],ref["c"]],[],[proxy],[c["ev"]/c["sales"]],[c["multiple"]]]
    block=next(t for t in Tree(html).root.all("table") if t.id=="market94-verdict")
    values=[row.children[-1].text for row in list(block.all("tr"))[1:]]
    require(len(values)==len(expected) and ref["n"]<=0 and "N/M" in values[8],"elegibilidad del flujo")
    for i,(label,numbers_) in enumerate(zip(values,expected),1):
        found=[float(x.replace("−","-").replace(",",".")) for x in re.findall(r"[-−+]?\d+(?:,\d+)?",label)]
        require(len(found)==len(numbers_) and all(abs(x-y)<=((.05 if i<6 else .005)+1e-10)
            for x,y in zip(found,numbers_)),f"9.4.5 fila {i} no concilia")
    return values


def extraction_binding(ticker,frame,coverage,gate):
    """What the independent G05 readback must bind. Never store private binaries in Git."""
    return {"ticker":ticker, "gate":"G05", "reviewer":gate["reviewer"], "reviewed_at":gate["reviewed_at"],
            "version":frame["version"],"schema_sha256":schema_digest(frame),
            "documents":{kind:{"sha256":artifact["sha256"],
                               "inventory_sha256":schema_digest(artifact["elements"]),
                               "pages":artifact.get("pages") if kind=="pdf" else None}
                         for kind,artifact in coverage["rendered"].items()}}


def _print_text(value):
    """Match print typography without discarding signs, punctuation or numbers."""
    value = re.sub(r"\u2010[ \t]*\r?\n", "", value)
    return "".join(unicodedata.normalize("NFKC", value).split()).replace("\u00ad", "")


def _visible_text(node):
    if node.tag != "figure":
        return node.text
    # SVG accessible names and tooltips are metadata. Keep the actual h4,
    # text labels (even identical ones), footnotes, marks and figcaption.
    hidden = [n for n in node.all("title", "desc") if n.inside("svg")]
    if not hidden:
        return node.text
    raw = node.inner
    start = node.start + len(node.opening)
    for n in reversed(hidden):
        raw = raw[:n.start-start] + raw[n.end-start:]
    return compact(unescape(re.sub(r"<[^>]*>", " ", raw)))


def document_nodes(parsed, frame):
    nodes = [n for n in parsed.all() if "data-mc-key" in n.attrs]
    require([n.attrs["data-mc-key"] for n in nodes] == [k for k, _ in positions(frame)],
            "elementos HTML diferentes")
    tags = {"main": "h3", "part": "h4", "chart": "figure", "table": "table"}
    for n in nodes:
        kind = n.attrs["data-mc-key"].split(":", 1)[0]
        require(n.tag == tags.get(kind), "tipo de elemento incorrecto " + n.id)
    for n in parsed.all("figure", "table", "h3", "h4", "h5", "h6"):
        if "data-mc-key" in n.attrs:
            continue
        # Only the single leading label of a registered chart is non-structural.
        parent = n.parent
        label = (n.tag == "h4" and parent.tag == "figure" and parent.children[0] is n
                 and parent.attrs.get("data-mc-key", "").startswith("chart:")
                 and not n.id and "data-mc-part" not in n.attrs and n.text)
        require(label, "elemento no declarado en el HTML")
    return nodes


def _pdf_pages(raw, ticker):
    pages = raw.rstrip("\f").split("\f")
    bodies = []
    for i, leaf in enumerate(pages, 1):
        header = rf"^IDEA LAB MIDAS / {re.escape(ticker)}\s+MIDAS · {i} / {len(pages)} @IdeaLabES\s+"
        leaf = re.sub(header, "", leaf)
        leaf = re.sub(r"(?:\n@IdeaLabES){4}\s*$", "", leaf)
        bodies.append(_print_text(leaf))
    return bodies


def _table_end(node, pages, page, start):
    """Accept an exact repeated thead only at the top of a continuation page."""
    head = _print_text(next(node.all("thead")).text)
    require(head, "cabecera de tabla vacía")
    # Chromium can paint the wrapper caption after the last row on page one.
    parent = node.parent.parent if node.parent.has("table-wrap") else node.parent
    caption = next((_print_text(c.text) for c in parent.children if c.has("caption")), "")
    remaining = _print_text(node.text)
    pos = start
    while remaining:
        body = pages[page]
        if body.startswith(remaining, pos):
            return page, pos + len(remaining)
        tail = body[pos:]
        if caption and tail.endswith(caption) and not remaining.startswith(tail):
            tail = tail[:-len(caption)]
        require(tail and remaining.startswith(tail) and page + 1 < len(pages),
                "contenido de tabla distinto " + node.id)
        remaining = remaining[len(tail):]
        page += 1
        pos = len(head) if pages[page].startswith(head) else 0
    return page, len(pages[page])


def _read_positions(nodes, pages):
    """Locate every complete element in print order, including all table cells."""
    page = offset = 0
    for node in nodes:
        key = node.attrs["data-mc-key"]
        visible = _visible_text(node)
        text = _print_text(visible)
        header = next(node.all("thead"), None) if node.tag == "table" else None
        needle = _print_text(header.text) if header else text
        require(needle, "sin texto visible " + key)
        while page < len(pages):
            start = pages[page].find(needle, offset)
            if start >= 0:
                break
            page, offset = page + 1, 0
        require(page < len(pages), "texto ausente o dividido entre páginas " + key)
        first = page
        if header:
            page, offset = _table_end(node, pages, page, start)
        else:
            offset = start + len(text)
        yield node, visible, first + 1


def print_inventory(ticker, frame, html, pdf):
    """Read both files without a supplied manifest. Does not confer approval."""
    import subprocess
    nodes = document_nodes(Tree(html.read_text(encoding="utf-8")).root, frame)
    raw = subprocess.check_output(["pdftotext", "-raw", str(pdf), "-"], text=True)
    pages = _pdf_pages(raw, ticker)
    web, printed = [], []
    for node, text, first in _read_positions(nodes, pages):
        require(node.id, "elemento sin localizador")
        item = dict(key=node.attrs["data-mc-key"], text=text, content_sha256=digest(text))
        web.append(dict(item, locator="#" + node.id))
        printed.append(dict(item, locator=f"page-{first}-{node.id}", page=first))
    return {"web": dict(sha256=digest(html.read_bytes()), elements=web),
            "pdf": dict(sha256=digest(pdf.read_bytes()), pages=len(pages), elements=printed)}


def verified_extraction(ticker, frame, coverage, gate, html, pdf):
    """Verify the supplied evidence against both actual artifacts, never a partial PDF match."""
    verify = coverage["rendered"]
    require(digest(html.read_bytes()) == verify["web"]["sha256"] and
            digest(pdf.read_bytes()) == verify["pdf"]["sha256"], "artefactos no correspondientes")
    actual = print_inventory(ticker, frame, html, pdf)
    require(actual["pdf"]["pages"] == verify["pdf"]["pages"], "paginación del archivo")
    for kind in ("web", "pdf"):
        expected = verify[kind]["elements"]
        observed = actual[kind]["elements"]
        require(len(expected) == len(observed), "lectura incompleta")
        for a, b in zip(expected, observed):
            key = b["key"]
            require(a["key"] == key and _print_text(a["text"]) == _print_text(b["text"]),
                    "contenido distinto " + kind + " " + key)
            if kind == "web":
                require(a["locator"] == b["locator"], "lectura HTML " + key)
            else:
                require(type(a["page"]) is int and a["page"] == b["page"],
                        "texto o posición PDF " + key)
    return extraction_binding(ticker, frame, coverage, gate)


def math_projection(html):
    """The historical serializer joined adjacent mtext operands in four fractions.
    Recover the two text nodes only when the signed TeX proves the exact split."""
    def restore(match):
        equation=match.group()
        if not re.search(r'<mfrac><mtext>[^<]+</mtext></mfrac>',equation):
            return equation
        tex=next(Tree(equation).root.all("annotation")).text
        pairs=re.findall(r"\\frac\{\\text\{([^{}]+)\}\}\{\\text\{([^{}]+)\}\}",tex)
        for a,b in pairs:
            a,b=(escape(word).replace(" ","\u00a0") for word in (a,b))
            bad=f"<mfrac><mtext>{a}{b}</mtext></mfrac>"
            good=f"<mfrac><mrow><mtext>{a}</mtext></mrow><mrow><mtext>{b}</mtext></mrow></mfrac>"
            equation=equation.replace(bad,good)
        return equation
    return re.sub(r"<math\b[^>]*>.*?</math>",restore,html,flags=re.S)


def verify_equations(tree):
    for math in tree.all("math"):
        require(any(node.text and node.attrs.get("encoding")=="application/x-tex" for node in math.all("annotation")),
                "fórmula sin fuente LaTeX")
        for op in math.all("mfrac","msub","msup","mroot","munder","mover","msubsup","munderover"):
            arity=3 if op.tag in ("msubsup","munderover") else 2
            require(len(op.children)==arity,"operador incompleto "+op.tag)
