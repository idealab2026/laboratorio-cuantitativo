#!/usr/bin/env python3
"""Check exact HTML chart geometry and produce occurrence-level partial coverage.

No automatic approval. A matched occurrence binds to a checked field selector;
remaining tokens are explicitly listed, not presumed to be economic facts.
"""
from pathlib import Path
import json, hashlib, re, sys, math
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[3]
PACKAGE=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/"scripts"))
from audit_thesis_standard import NUMBER_RE, LEXICAL_MASKS, structural_line_allowed
OUT=ROOT/"thesis-preview"
report=next(r for r in json.loads((ROOT/"data/thesis-reports.json").read_text())["reports"] if r["ticker"]=="HIMS")
source=report["source_text"]
lines=source.splitlines()
partial=json.loads((OUT/"numeric_review_partial.json").read_text())
assert hashlib.sha256(source.encode()).hexdigest()==partial["source_sha256"]
by_line={}
for i,r in enumerate(partial["records"]):
    if r["status"]=="reconciled_to_model":
        r=dict(r);r["id"]=f"C{i+1}"
        by_line.setdefault(r["line"],[]).append(r)
def spans(line):
    masked=line
    for rx in LEXICAL_MASKS:masked=rx.sub(lambda m:" "*len(m.group()),masked)
    return list(NUMBER_RE.finditer(masked))
# Preserve fiscal/calendar and source-locator occurrences separately from
# economic quantities. Match only explicit syntactic context, never a naked
# number by magnitude. These classifications are NOT factual date verification.
META_CONTEXTS=[
    ("fiscal_year_with_explicit_context",re.compile(r"(?<![\d.,])(?:FY|EBITDA|NOPAT|EBITA|FCFF|EBIT|TV|EV|Precio|precio|ventas|amortización|octubre|diciembre|desde|año|en|de|entre|hasta|septiembre|junio|marzo|enero|por|Proxy|proxy|durante|\bQ[1-4]\s+)(?:\s*|\s+de\s+)20(?:2[0-9]|3[0-9])(?![\d.,%])",re.I)),
    ("figure_heading",re.compile(r"^Figura\s+\d+\.")),
    ("chapter_heading",re.compile(r"^\d+[A-Z]?\.\s+")), 
    ("regulatory_identifier",re.compile(r"\b2026-24421\b|\b340B\b|\bX260029\b|\b3:26-cv-07871-VC\b")), 
    ("document_reference",re.compile(r"\b(?:anexo|Anexo|Deed|Exhibit)\s+\d+(?:\.\d+)?\b|\b(?:páginas físicas|pp?\.)\s+\d+[-–]\d+\b")),
    ("short_dated_announcement",re.compile(r"(?:\bdel\s+|\bel\s+|publicadas\s+)\d{1,2}/\d{1,2}(?![/\d])",re.I)),
    ("calendar_date",re.compile(r"(?<!\d)(?:\d{1,2}/\d{1,2}/20\d{2}|20\d{2}-\d{2}-\d{2})(?!\d)")),
    ("calendar_date",re.compile(r"(?<!\d)\d{1,2}\s+de\s+(?:enero|febrero|marzo|abril|mayo|junio|julio|agosto|septiembre|octubre|noviembre|diciembre)(?:\s+de\s+20\d{2})?",re.I)),
    ("fiscal_period",re.compile(r"\b(?:FY\s*20\d{2}|Q[1-4](?:\s*(?:de\s+)?20\d{2})?|[369]M\s*20\d{2}|20\d{2}Q[1-4])\b",re.I)),
    ("source_page",re.compile(r"\b(?:pp?\.|pág(?:ina)?s?\.?)\s*\d+(?:[–-]\d+)?(?:\s+y\s+\d+(?:[–-]\d+)?)*",re.I)),
    ("source_item",re.compile(r"\b(?:Item|nota|notas|tabla|Table)\s*\d+(?:\.\d+)?(?:\s*,\s*\d+)*(?:\s+y\s+\d+)?\b",re.I)),
    ("source_identifier",re.compile(r"(?<![A-Za-z0-9])(?:MC\d{2}|H\d{2}|T\d{2})(?![A-Za-z0-9])")),
    ("sec_accession",re.compile(r"\b\d{10}-\d{2}-\d{6}\b")),
    ("form_rule_identifier",re.compile(r"\b10b5-1\b",re.I)),
    ("time_horizon",re.compile(r"\b(?:en|hasta|desde|de|durante|para|cierre de|corte de|mayo de|junio de|septiembre de|diciembre de)\s+20\d{2}(?![\d.,%])",re.I)),
]
def contextual_metadata(line,token):
    for reason,rx in META_CONTEXTS:
        for span in rx.finditer(line):
            if span.start()<=token.start() and token.end()<=span.end():
                return {"kind":reason,"context":span.group(),"status":"context_classified_not_source_verified"}
    return None

EXPLICIT_META={"9":[8],"69":[1],"122":[6],"138":[1],"159":[1],"161":[6],"210":[2],"229":[13],"231":[2,9,10],"237":[31,32,33,34],"243":[4],"249":[2],"266":[1],"305":[3],"321":[1],"339":[9],"349":[4,5],"351":[8,21],"375":[1],"390":[3],"396":[1,2,4],"416":[1],"426":[3,7],"428":[5,6],"472":[1],"473":[1],"474":[1],"475":[1],"476":[1],"505":[1],"506":[1],"507":[1],"508":[1],"509":[1],"538":[1],"539":[1],"540":[1],"541":[1],"542":[1],"569":[7],"571":[3],"666":[15,24,29,30,34,35],"693":[1,2],"695":[4,5],"708":[1],"741":[4,6],"743":[6],"771":[1,2,3],"773":[1,4,7,8,9,10,14,19],"775":[1,3,4,6],"902":[4],"907":[2],"920":[2,3],"1025":[1],"1045":[1],"1049":[3],"1089":[1],"1098":[1]}
blocks=[];bound=0;pending=0;metadata=0
for n,line in enumerate(lines,1):
    tokens=spans(line)
    if not tokens:continue
    checked=by_line.get(n,[])
    ranges=[]
    if line.startswith("|"):
        bars=[m.start() for m in re.finditer(r"\|",line)]
        ranges=list(zip(bars[:-1],bars[1:]))
    nums=[]
    for j,m in enumerate(tokens,1):
        raw=m.group().strip()
        match=[]
        for r in checked:
            if isinstance(r.get("selector"),dict) and r["selector"].get("source_column") is not None and r["selector"]["source_column"]!=m.start()+1:
                continue
            c=r["cell"]
            if c>=0 and c<len(ranges):
                left,right=ranges[c];left+=1
            elif c==-1:
                left,right=0,len(line)
            else:continue
            # Explicit selected cell (or uniquely named prose literal), not a
            # whole-document numeric-equality lookup. Dates may have multiple tokens.
            if not (left<=m.start() and m.end()<=right):continue
            literal=str(r["displayed"])
            for hit in re.finditer(re.escape(literal),line[left:right]):
                a,b=left+hit.start(),left+hit.end()
                if a<=m.start() and m.end()<=b:
                    if isinstance(r.get("selector"),dict) and r["selector"].get("anchor"):
                        anchor=r["selector"]["anchor"]
                        if not any(z.start()<=a and b<=z.end() for z in re.finditer(re.escape(anchor),line)):
                            continue
                    lt=spans(literal)
                    single=(len(lt)==1 and a+lt[0].start()==m.start() and a+lt[0].end()==m.end())
                    if single or r["kind"]=="structural_metadata":
                        match.append(r["id"])
                        break
        # Fiscal years in the leading cell can be matched to an explicit row key
        # already selected by the numerical auditor, without treating years as money.
        year_key=None
        if not match and ranges and ranges[0][0]<m.start()<ranges[0][1] and re.fullmatch(r"20\d{2}",raw):
            for r in checked:
                sel=r.get("selector")
                if isinstance(sel,dict) and str(sel.get("year"))==raw:
                    year_key=r["id"];break
        meta=contextual_metadata(line,m) if not match and not year_key else None
        if not match and not year_key and not meta and j in EXPLICIT_META.get(str(n),[]):
            meta={"kind":"explicit_period_or_locator","context":line,"status":"context_classified_not_source_verified"}
        state="checked_field_binding" if match else "verified_fiscal_row_key" if year_key else "structural_metadata" if structural_line_allowed(line) else "contextual_metadata" if meta else "semantic_review_pending"
        if match:bound+=1
        elif year_key or state in ("structural_metadata","contextual_metadata"):metadata+=1
        else:pending+=1
        nums.append({"id":f"N{n}.{j}","raw":raw,"column":m.start()+1,"status":state,"checked_record_ids":sorted(set(match+([year_key] if year_key else []))),"metadata_context":meta})
    blocks.append({"line":n,"numbers":nums})
result={"status":"PARTIAL_NOT_GATE_APPROVAL","source_sha256":partial["source_sha256"],"occurrences":bound+metadata+pending,"checked_field_occurrences":bound,"structural_occurrences":metadata,"unresolved_occurrences":pending,"blocks":blocks,"scope":"Checked cell/literal positions plus explicitly contextual calendar, fiscal and citation classifications. Metadata classification does not verify dates or source truth. Fact source locators, formula operands and reviewer ratification still require semantic completion. Not the final thesis-standard registry."}
(OUT/"report_numeric_coverage.partial.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n")
print(json.dumps({k:v for k,v in result.items() if k!="blocks"},ensure_ascii=False,indent=2))
# Exact rendered SVGs, including price labels and geometry. Recomputed from
# the already reconciled catalogue, not from observed coordinates.
html=(OUT/"HIMS.html").read_text()
# Assert the new executive compensation and FCF/share matrices are rendered
# as true tables, preserving every header and source cell, not raw pipe prose.
from html.parser import HTMLParser
class TableReader(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True); self.tables=[];self.table=None;self.row=None;self.cell=None
    def handle_starttag(self,tag,attrs):
        if tag=="table":self.table=[]
        elif self.table is not None and tag=="tr":self.row=[]
        elif self.row is not None and tag in ("td","th"):self.cell=[]
    def handle_data(self,data):
        if self.cell is not None:self.cell.append(data)
    def handle_endtag(self,tag):
        if tag in ("td","th") and self.cell is not None:self.row.append("".join(self.cell).strip());self.cell=None
        elif tag=="tr" and self.row is not None:self.table.append(self.row);self.row=None
        elif tag=="table" and self.table is not None:self.tables.append(self.table);self.table=None
reader=TableReader();reader.feed(html)
management_matrices=0
for prefix in ("| Ejecutivo | Salario USD |","| Período | CFO MUSD |"):
    starts=[i for i,line in enumerate(lines) if line.startswith(prefix)]
    assert len(starts)==1,("missing matrix source",prefix)
    expected=[]
    for line in lines[starts[0]:]:
        if not line.startswith("|"):break
        expected.append([v.strip() for v in line.strip("|").split("|")])
    matches=[table for table in reader.tables if table and table[0]==expected[0]]
    assert matches==[expected],("management matrix did not retain all exact rows",prefix)
    management_matrices+=1
print(json.dumps({"management_matrices_rendered_exactly":management_matrices},ensure_ascii=False))

watch=next(x for x in json.loads((ROOT/"data/public-theses.json").read_text())["records"] if x["ticker"]=="HIMS")
ref=watch["referencePrice"];prices=[watch[s+"Target"] for s in ("bear","base","bull")]
returns=[100*(v/ref-1) for v in prices];p15=watch["priceFor15"]
svgs=[]
for match in re.finditer(r"<svg\b[^>]*>.*?</svg>",html,re.S):
    s=match.group()
    if 'class="thesis-explainer-svg"' in s or 'class="thesis-scenarios-chart"' in s:
        svgs.append(ET.fromstring(s))
def select(view):
    found=[s for s in svgs if s.get("viewBox")==view]
    assert found, "Required rendered SVG missing: "+view
    return found
checks=[]
def verify(label,actual,expected,tol=.051):
    actual=float(actual);expected=float(expected)
    assert abs(actual-expected)<=tol,(label,actual,expected)
    checks.append({"label":label,"actual":actual,"expected":expected,"tolerance":tol})
def local(root,tag):return [e for e in root.iter() if e.tag.split("}")[-1]==tag]
def num(s):
    m=re.search(r"[-+−]?\d+(?:[.,]\d+)*",s)
    assert m,s
    return float(m.group().replace("−","-").replace(".","").replace(",","."))
mx=max(ref,*prices)*1.13
for s in select("0 0 950 340"):
    paths=local(s,"polyline")
    assert len(paths)==3
    for i,poly in enumerate(paths):
        pts=[tuple(map(float,p.split(","))) for p in poly.get("points").split()]
        assert len(pts)==6
        for j,(x,y) in enumerate(pts):
            frac=j/5;v=ref*(prices[i]/ref)**frac
            verify(f"trajectory/{i}/{j}/x",x,75+835*frac)
            verify(f"trajectory/{i}/{j}/y",y,295-v/mx*257)
for s in select("0 0 960 255"):
    rects=local(s,"rect"); assert len(rects)==3
    neg=min(0,*returns);pos=max(0,*returns);zero=220+(-neg)/(pos-neg)*640
    for i,(r,v) in enumerate(zip(rects,returns)):
        end=zero+v/(pos-neg)*640
        verify(f"cumulative/{i}/x",r.get("x"),min(zero,end))
        verify(f"cumulative/{i}/width",r.get("width"),max(2,abs(end-zero)))
    labels=[t for t in local(s,"text") if t.get("class")=="insight-value"]
    assert len(labels)==3
    for i,t in enumerate(labels):verify(f"cumulative/{i}/label",num("".join(t.itertext())),returns[i],.00501)
for s in select("0 0 980 235"):
    rects=local(s,"rect");values=[ref,p15,prices[1]];assert len(rects)==3
    mx2=max(values)*1.15
    for i,(r,v) in enumerate(zip(rects,values)):
        verify(f"entry/{i}/x",r.get("x"),210)
        verify(f"entry/{i}/width",r.get("width"),580*v/mx2)
    labels=[t for t in local(s,"text") if t.get("class")=="insight-value"]
    assert len(labels)==3
    for i,t in enumerate(labels):verify(f"entry/{i}/label",num("".join(t.itertext())),values[i],.00501)
for s in select("0 0 990 295"):
    rects=local(s,"rect");assert len(rects)==3
    for i,(r,v) in enumerate(zip(rects,prices)):
        verify(f"scenario/{i}/width",r.get("width"),max(2,math.floor(v/mx*680+.5)),0)
    for i,t in enumerate([t for t in local(s,"text") if t.get("class")=="chart-value"]):
        label="".join(t.itertext()).split("·")
        verify(f"scenario/{i}/price",num(label[0]),prices[i],.00501)
        verify(f"scenario/{i}/cagr",num(label[1]),watch[("bear","base","bull")[i]+"Cagr"],.00501)
    line=next(e for e in local(s,"line") if e.get("stroke-dasharray"))
    verify("scenario/reference",line.get("x1"),120+math.floor(ref/mx*680+.5),0)
receipt={"status":"RENDERED_CHART_ARITHMETIC_PASS_NOT_GATE_APPROVAL","html_sha256":hashlib.sha256(html.encode()).hexdigest(),"checked":len(checks),"checks":checks,"scope":"Four computed chart types in exact HTML; original figures checked separately. PDF visual review and independent gates still pending."}
(OUT/"rendered_chart_review.json").write_text(json.dumps(receipt,indent=2)+"\n")
print(json.dumps({k:v for k,v in receipt.items() if k!="checks"},indent=2))
