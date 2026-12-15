#!/usr/bin/env python3
"""Build institutional MIDAS PDFs from the exact public, dated thesis catalog.

The report and the website consume the same editorial chapters, dated public
valuations and verified financial statement data.
"""
import argparse
from html import escape
import json
import math
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit
import re
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Table, TableStyle, Spacer, KeepTogether
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Circle

TICKER=re.compile(r'^[A-Z0-9]{1,8}(?:\.[A-Z]{1,3})?$')
BAD_SOURCE=re.compile(r'https?://|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|\bpersonal_[a-z0-9_]+', re.I)
NAVY=colors.HexColor("#102b4e")
GOLD=colors.HexColor("#a9884f")
EDGE=colors.HexColor("#d9e2ec")
MUTED=colors.HexColor("#657c92")
PALE=colors.HexColor("#f5f8fb")
FONT="Helvetica"
FONT_BOLD="Helvetica-Bold"

def init_fonts():
    global FONT,FONT_BOLD
    candidates=[
      ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
       "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
      ("/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf",
       "/usr/share/fonts/truetype/liberation2/LiberationSans-Bold.ttf"),
    ]
    for regular,bold in candidates:
        if Path(regular).exists() and Path(bold).exists():
            pdfmetrics.registerFont(TTFont("MidasRegular",regular))
            pdfmetrics.registerFont(TTFont("MidasBold",bold))
            FONT,FONT_BOLD="MidasRegular","MidasBold"
            return

def numeric(x): return isinstance(x,(int,float)) and not isinstance(x,bool) and math.isfinite(x)
def valuation_horizon_years(record):
    if not record.get("targetDate"):
        return 5
    days=(date.fromisoformat(record["targetDate"])-date.fromisoformat(record["referenceDate"])).days
    if not 0 < days / 365.25 <= 50:
        raise ValueError("Invalid dated valuation horizon")
    return days / 365.25
def amount(x,cc="USD",digits=None):
    if not numeric(x):return "N/D"
    if digits is None:digits=0 if cc=="JPY" else 2
    return f"{x:,.{digits}f}".replace(",","¤").replace(".",",").replace("¤",".")+" "+cc
def percent(x):
    if not numeric(x):return "N/D"
    return ("+" if x>0 else "")+f"{x:.2f}".replace(".",",")+" %"
def P(text,style):
    return Paragraph(escape(str(text if text is not None else "N/D")).replace("\n","<br/>"),style)
LEGACY_SECTION_IDS={"summary","business","competition","financial","management","drivers","valuation","calculations","risks","monitoring","conclusion"}
SECTION_IDS=LEGACY_SECTION_IDS|{"internal","strategy"}
SUMMARY_LABEL=re.compile(r"^(?:\d{1,2}[.)]\s*)?(?:resumen(?: ejecutivo(?: de inversión)?| para el comité)?|investment committee snapshot|investment conclusion|executive summary)$",re.I)
CONCLUSION_LABEL=re.compile(r"^(?:\d{1,2}[.)]\s*)?conclusión(?: de inversión| (?:del|para) comité(?: de inversión)?)?$",re.I)

def partition_thesis_research(report):
    """Assign every immutable source line to one chapter, using the same anchors as the web."""
    source=(report or {}).get("source_text","")
    if not source:
        return []
    layout=report.get("section_layout")
    if layout is None and report.get("publication_gate")=="pending":
        return [("business",0,source)]
    if not isinstance(layout,list) or not 1<=len(layout)<=100:
        raise ValueError("Missing or invalid thematic thesis layout")
    lines=source.split("\n")
    bounds=[("summary",0)]
    for item in layout:
        if not isinstance(item,list) or len(item)!=2 or item[0] not in SECTION_IDS or not isinstance(item[1],str) or not item[1].strip():
            raise ValueError("Invalid thematic thesis anchor")
        hits=[i for i,line in enumerate(lines) if line.strip()==item[1]]
        if len(hits)!=1 or hits[0]<=bounds[-1][1]:
            raise ValueError("Missing, duplicated or unordered thesis anchor: "+item[1])
        bounds.append((item[0],hits[0]))
    cover=report.get("source_cover_lines",0)
    if type(cover) is not int or not 0<=cover<=10 or cover>=bounds[1][1]:
        raise ValueError("Invalid source cover")
    notes=report.get("section_notes",{})
    if not isinstance(notes,dict) or any(key not in SECTION_IDS or not isinstance(values,list) or len(values)>10 or any(not isinstance(v,str) or not v.strip() or len(v)>1800 or BAD_SOURCE.search(v) for v in values) for key,values in notes.items()):
        raise ValueError("Invalid integration notes")
    return [(section,start,"\n".join(lines[start:bounds[i+1][1] if i+1<len(bounds) else len(lines)])) for i,(section,start) in enumerate(bounds)]

def integrated_source_parts(report,chunks,section):
    for group,start,text in chunks:
        if group!=section:
            continue
        lines=text.split("\n")
        if start==0:
            lines=lines[(report or {}).get("source_cover_lines",0):]
        # Omit only repeated presentation labels; preserve substantive text/tables.
        source="\n".join("" if SUMMARY_LABEL.fullmatch(line.strip()) or (section=="conclusion" and CONCLUSION_LABEL.fullmatch(line.strip())) else line for line in lines).strip()
        if source:
            yield source

def verify(theses,reports):
    records=theses.get("records",[])
    if len(records)!=30 or len({r.get("ticker") for r in records})!=30:
        raise ValueError("Public thesis catalog must contain 30 unique records")
    if reports.get("schema")!="midas_canonical_web_reports_v1" or not isinstance(reports.get("reports"),list):
        raise ValueError("Canonical report manifest invalid")
    tickers={r["ticker"] for r in records}
    by_ticker={}
    for item in reports["reports"]:
        t=item.get("ticker","")
        source=item.get("source_text","")
        if t not in tickers or not TICKER.fullmatch(t) or t in by_ticker or item.get("publication_gate")!="approved" or not isinstance(source,str) or len(source)<500 or len(source)>180000 or BAD_SOURCE.search(source):
            raise ValueError("Unreviewed or unsafe canonical report: "+t)
        partition_thesis_research(item)
        by_ticker[t]=item
    return records,by_ticker

def verify_provisional(doc,records,canonical):
    if doc.get("schema")!="midas_provisional_web_reports_v1" or not isinstance(doc.get("reports"),list) or len(doc["reports"])>25:
        raise ValueError("Invalid provisional report manifest")
    rows={r["ticker"]:r for r in records}; result={}
    for item in doc["reports"]:
        ticker=item.get("ticker",""); row=rows.get(ticker); source=item.get("source_text")
        fields=("bearTarget","baseTarget","bullTarget","bearCagr","baseCagr","bullCagr","priceFor15")
        if item.get("format") == "epigraph_progress_v1":
            from audit_thesis_standard import validate_epigraph_progress
            if not row or ticker in canonical or ticker in result: raise ValueError("Unsafe progressive identity")
            result[ticker]=validate_epigraph_progress(item,row)
            continue
        if not row or ticker in canonical or ticker in result or item.get("publication_gate")!="pending" or item.get("gate_status")!="2/5" or "PROVISIONAL" not in row.get("thesisStatus","") or any(row.get(k) is not None for k in fields) or not isinstance(source,str) or not 500<=len(source)<=20000 or BAD_SOURCE.search(json.dumps(item)):
            raise ValueError("Unsafe provisional report: "+ticker)
        result[ticker]=item
    return result

def chart(record):
    cases=[("BAJISTA","bearTarget","#a35a69"),("CENTRAL","baseTarget","#183c67"),("ALCISTA","bullTarget","#2b887e")]
    vals=[record.get(key) for _,key,_ in cases if numeric(record.get(key)) and record[key]>=0]
    if not vals:return None
    reference=record.get("referencePrice")
    currency=record.get("currency") or "USD"
    mx=max(vals+[reference if numeric(reference) else 0,1])*1.15
    guide=95+reference/mx*310 if numeric(reference) else None
    out=Drawing(485,188)
    for i,(label,key,color) in enumerate(cases):
        y=138-i*49
        out.add(String(4,y+6,label,fontName=FONT_BOLD,fontSize=9,fillColor=NAVY))
        value=record.get(key)
        if numeric(value) and value>=0:
            width=max(2, value/mx*310)
            out.add(Rect(95,y-2,width,23,fillColor=colors.HexColor(color),strokeColor=None,rx=4,ry=4))
            label=amount(value,currency)
            x=min(103+width,400)
            if guide is not None and x-3<=guide<=x+pdfmetrics.stringWidth(label,FONT,8)+3:
                x=guide+7
            out.add(String(x,y+5,label,fontName=FONT,fontSize=8,fillColor=NAVY))
        else:
            out.add(String(95,y+5,"N/D",fontName=FONT,fontSize=8,fillColor=NAVY))
    if guide is not None:
        out.add(Line(guide,23,guide,174,strokeColor=GOLD,strokeWidth=1,strokeDashArray=[4,3]))
        out.add(Line(95,6,113,6,strokeColor=GOLD,strokeWidth=1,strokeDashArray=[4,3]))
        out.add(String(118,3,"Referencia histórica: "+amount(reference,currency),fontName=FONT,fontSize=8,fillColor=GOLD))
    return out

def trajectory_chart(record):
    """Geometric interpolation, not a prediction for intermediate fiscal years."""
    ref=record.get("referencePrice")
    pairs=[("Bajista","bearTarget","#aa5465"),("Central","baseTarget","#1a4674"),("Alcista","bullTarget","#168c7b")]
    filtered=[(name,record.get(key),color) for name,key,color in pairs if numeric(record.get(key)) and record[key]>0]
    if not numeric(ref) or ref<=0 or not filtered:return None
    high=max([ref]+[value for _,value,_ in filtered])*1.14
    dr=Drawing(485,216)
    l,r,b,t=48,445,34,183
    for i in range(5):
        yy=b+(t-b)*i/4
        dr.add(Line(l,yy,r,yy,strokeColor=EDGE,strokeWidth=.6))
        dr.add(String(l-5,yy-2,amount(high*i/4,"").strip(),fontName=FONT,fontSize=6.7,fillColor=MUTED,textAnchor="end"))
    for yr in range(6):
        xx=l+(r-l)*yr/5
        label = (date.fromisoformat(record["referenceDate"])+(date.fromisoformat(record["targetDate"])-date.fromisoformat(record["referenceDate"]))*yr/5).strftime("%d/%m/%Y") if record.get("targetDate") else str(2026+yr)
        dr.add(String(xx,21,label,fontName=FONT,fontSize=7,fillColor=MUTED,textAnchor="middle"))
    for idx,(name,target,color) in enumerate(filtered):
        points=[]
        for yr in range(6):
            value=ref*((target/ref)**(yr/5))
            xx=l+(r-l)*yr/5
            yy=b+(value/high)*(t-b)
            points.append((xx,yy))
        for (x1,y1),(x2,y2) in zip(points,points[1:]):
            dr.add(Line(x1,y1,x2,y2,strokeColor=colors.HexColor(color),strokeWidth=2.3))
        for x,y in points:dr.add(Circle(x,y,2.7,fillColor=colors.HexColor(color),strokeColor=None))
        dr.add(Rect(15+idx*150,196,10,7,fillColor=colors.HexColor(color),strokeColor=None))
        dr.add(String(30+idx*150,195,name+" "+amount(target,record.get("currency") or "USD"),fontName=FONT,fontSize=7.1,fillColor=NAVY))
    return dr

def accumulated_chart(record):
    ref=record.get("referencePrice")
    if not numeric(ref) or ref<=0:return None
    pairs=[("Bajista","bearTarget","#aa5465"),("Central","baseTarget","#1a4674"),("Alcista","bullTarget","#168c7b")]
    vals=[(name,(record[key]/ref-1)*100,color) for name,key,color in pairs if numeric(record.get(key))]
    if not vals:return None
    lo=min(0,*[v for _,v,_ in vals]);hi=max(0,*[v for _,v,_ in vals])
    dr=Drawing(485,150)
    l,r=105,414
    zero=l+(-lo)/(hi-lo or 1)*(r-l)
    dr.add(Line(zero,10,zero,143,strokeColor=MUTED,strokeWidth=1))
    for i,(name,change,color) in enumerate(vals):
        y=110-i*47
        end=zero+change/(hi-lo or 1)*(r-l)
        dr.add(String(10,y+11,name,fontName=FONT_BOLD,fontSize=9,fillColor=NAVY))
        dr.add(Rect(min(zero,end),y,max(1,abs(end-zero)),22,fillColor=colors.HexColor(color),strokeColor=None,rx=3,ry=3))
        label=percent(change)
        dr.add(String(min(463,max(25,end+7 if change>=0 else end-7)),y+7,label,
                      fontName=FONT_BOLD,fontSize=8,fillColor=NAVY,textAnchor="start" if change>=0 else "end"))
    return dr

def entry_chart(record):
    ref,threshold=record.get("referencePrice"),record.get("priceFor15")
    if not numeric(ref) or ref<=0 or not numeric(threshold) or threshold<0:return None
    vals=[("Referencia histórica",ref,"#b28d4e"),("Umbral P15",threshold,"#1a4674")]
    base=record.get("baseTarget")
    if numeric(base) and base>=0:vals.append(("Base FY2031",base,"#168c7b"))
    mx=max(x for _,x,_ in vals)*1.15
    dr=Drawing(485,150)
    for i,(label,value,color) in enumerate(vals):
        y=109-i*45
        dr.add(String(9,y+8,label,fontName=FONT_BOLD,fontSize=7.8,fillColor=NAVY))
        right=125+270*value/mx
        if value>0:
            dr.add(Rect(125,y,270*value/mx,25,fillColor=colors.HexColor(color),strokeColor=None,rx=3,ry=3))
        dr.add(String(min(right+9,460),y+9,amount(value,record.get("currency") or "USD"),
                      fontName=FONT,fontSize=7.8,fillColor=NAVY))
    return dr

def editorial_items(text):
    """Respect original semicolon separation, or explicit three-item comma lists."""
    values=[x.strip() for x in text.strip().split(";") if x.strip()]
    if len(values)>1:return values
    commas=[x.strip() for x in text.strip().split(", ") if x.strip()]
    if len(commas)>=3 and all(len(x)>=8 for x in commas):return commas
    return [text.strip()]

def snapshot_inline_tokens(line):
    """Convert only unambiguous literal source matrices to printable tables."""
    t=line.strip()
    if re.match(r"^VALORACIÓN ECONÓMICA CANÓNICA FY2031\s*[—–-]",t,re.I):
        cases=list(re.finditer(r"\b(Bear|Base|Bull)\s+([\d.,]+)\s+USD\s*\(([−\-+]?\d[\d.,]*)%\s*CAGR\)",t,re.I))
        multiples=re.search(r"EV/FCF IDC implícito:\s*([\d.,]+)x\s*/\s*([\d.,]+)x\s*/\s*([\d.,]+)x",t,re.I)
        p15=re.search(r"\bP15:\s*([\d.,]+)\s*/\s*([\d.,]+)\s*/\s*([\d.,]+)\s*USD",t,re.I)
        if len(cases)==3 and multiples and p15:
            rows=[["Escenario","Objetivo FY2031","CAGR 5 años","EV/FCF IDC implícito","Umbral P15"]]
            for i,m in enumerate(cases):
                rows.append([m.group(1),m.group(2)+" USD",m.group(3)+" %",
                             multiples.group(i+1)+"×",p15.group(i+1)+" USD"])
            return [("heading","Valoración económica · tabla canónica"),("table",rows)]
    if t.startswith("Precios de entrada Bear/Base/Bull para retornos anuales"):
        matches=list(re.finditer(r"(?:del|para)\s+(\d{1,2})\s*%:\s*([\d.,]+)\s*/\s*([\d.,]+)\s*/\s*([\d.,]+)\s*USD",t,re.I))
        if len(matches)>=2:
            rows=[["Retorno anual","Bear","Base","Bull"]]+[[m.group(1)+" %",
                    m.group(2)+" USD",m.group(3)+" USD",m.group(4)+" USD"] for m in matches]
            detail=t[matches[-1].end():].strip(" .;")
            return [("heading","Precios de entrada · escenarios históricos"),("table",rows)]+([("paragraph",detail)] if detail else [])
    if re.match(r"^Razones que sustentan el seguimiento:",t,re.I):
        m=re.match(r"^Razones que sustentan el seguimiento:\s*(.*?)\.\s*Riesgos prioritarios:\s*(.+)$",t,re.I)
        if m:
            return [("heading","Motivos para el seguimiento"),("bullets",editorial_items(m.group(1))),
                    ("heading","Riesgos prioritarios"),("bullets",editorial_items(m.group(2)))]
    if re.match(r"^Próximo punto de control:",t,re.I):
        m=re.match(r"^Próximo punto de control:\s*(.*?)\.\s*Deben vigilarse\s+(.+)$",t,re.I)
        if m:
            return [("heading","Próximo punto de control"),("paragraph",m.group(1)+"."),
                    ("heading","Indicadores a vigilar"),("bullets",editorial_items(m.group(2)))]
    if re.match(r"^Precios de entrada por rentabilidad a cinco años:",t,re.I):
        matches=list(re.finditer(r"\b(Base|Bull|Bear)\s+P10\s+([\d.,]+)\s*\|\s*P12\s+([\d.,]+)\s*\|\s*P15\s+([\d.,]+)\s*\|\s*P20\s+([\d.,]+)\s*USD",t,re.I))
        if matches:
            rows=[["Escenario","P10","P12","P15","P20"]]
            for m in matches:rows.append([m.group(1)]+[x+" USD" for x in m.groups()[1:]])
            detail=t[matches[-1].end():].strip(" .;")
            return [("heading","Precios de entrada · retornos a cinco años"),("table",rows)]+([("paragraph",detail)] if detail else [])
    if re.match(r"^Métricas \(tesis canónica\)\s*[—–-]",t,re.I):
        ref=re.search(r"\bReferencia\s+([\d.,]+)\s*USD",t,re.I)
        cases=list(re.finditer(r"\b(Bear|Base underwriting|Bull)\s+([\d.,]+)\s*USD\s*/\s*([−\-+]?\d[\d.,]*)\s*%",t,re.I))
        if ref and len(cases)==3:
            return [("heading","Escenarios canónicos · precio histórico "+ref.group(1)+" USD"),
                    ("table",[["Escenario","Objetivo 2031","CAGR cinco años"]]+[[m.group(1),m.group(2)+" USD",m.group(3)+" %"] for m in cases])]
    if re.match(r"^Hurdles Base\s+[\d.,]+x\s*[—–-]",t,re.I):
        entries=list(re.finditer(r"\bP(10|12|15|20)\s+([\d.,]+)",t,re.I))
        if len(entries)>=3:
            return [("heading","Umbrales de entrada Base"),("table",[["Retorno anual","Precio de entrada"]]+[[m.group(1)+" %",m.group(2)+" USD"] for m in entries])]
    if re.match(r"^Sensibilidad de calidad\s*\(WACC",t,re.I):
        w=re.search(r"\bWACC\s+([\d.,]+)\s*%",t,re.I)
        cases=list(re.finditer(r"\bg\s+([\d.,]+)\s*%\s*→\s*([\d.,]+)x\s*/\s*([\d.,]+)\s*USD",t,re.I))
        if w and len(cases)>=2:
            rows=[["WACC","g terminal","Múltiplo","Precio"]]+[[w.group(1)+" %",
                     m.group(1)+" %",m.group(2)+"×",m.group(3)+" USD"] for m in cases]
            detail=t[cases[-1].end():].strip(" .;")
            return [("heading","Sensibilidad de valoración"),("table",rows)]+([("paragraph",detail)] if detail else [])
    label=re.match(r"^(Fortalezas|Riesgos(?: prioritarios| decisivos)?|Catalizadores|Invalidación|Razones para seguirla):\s*(.+)$",t,re.I)
    if label:
        parts=editorial_items(label.group(2))
        return [("heading",label.group(1)),("bullets",parts)] if len(parts)>1 else [("heading",label.group(1)),("paragraph",label.group(2))]
    return None

def snapshot_run_tokens(lines,i):
    adobe=re.compile(r"^(Bear|Base|Bull)\s+FY2031\b[^:]*:\s*[\d.,]+\s*USD\s*\|",re.I)
    if i+2<len(lines) and all(adobe.match(x) for x in lines[i:i+3]):
        pattern=re.compile(r"^(Bear|Base|Bull)\s+FY2031[^:]*:\s*([\d.,]+)\s*USD\s*\|\s*([−\-+]?\d[\d.,]*)%\s*CAGR\s*\|\s*([\d.,]+)×\s*(.*)$",re.I)
        matches=[pattern.match(x) for x in lines[i:i+3]]
        if all(matches):
            matrix=[["Escenario","Objetivo","CAGR","EV/FCF","Reservas"]]
            matrix.extend([[m.group(1),m.group(2)+" USD",m.group(3)+" %",m.group(4)+"×",m.group(5)] for m in matches])
            return i+3,[("heading","Escenarios FY2031 · hipótesis con reservas"),("table",matrix)]
    if i+3<len(lines) and re.fullmatch(r"Escenario\s+Objetivo 2031 USD\s+CAGR precio\s+Múltiplo IDC",lines[i],re.I):
        pattern=re.compile(r"^(Bear|Base|Bull)\s+([\d.,]+)\s+([−\-+]?\d[\d.,]*)\s*%\s+([\d.,]+)x$",re.I)
        matches=[pattern.match(x) for x in lines[i+1:i+4]]
        if all(matches):
            matrix=[["Escenario","Objetivo 2031","CAGR precio","Múltiplo IDC"]]
            matrix.extend([[m.group(1),m.group(2)+" USD",m.group(3)+" %",m.group(4)+"×"] for m in matches])
            return i+4,[("heading","Escenarios Caterpillar · FY2031"),("table",matrix)]
    if i+1<len(lines) and re.fullmatch(r"Hurdle anual\s+10\s*%\s+12\s*%\s+15\s*%\s+20\s*%",lines[i],re.I) and re.match(r"^Entrada USD",lines[i+1],re.I):
        vals=re.findall(r"[\d.,]+",lines[i+1])
        if len(vals)==4:
            rows=[["Hurdle anual","Entrada histórica"]]
            rows.extend([[str(rate)+" %",vals[j]+" USD"] for j,rate in enumerate([10,12,15,20])])
            return i+2,[("heading","Precios de entrada Caterpillar"),("table",rows)]
    return None

def pipe_table_tokens(lines, start):
    rows = []
    end = start
    while end < len(lines) and len(rows) < 30:
        line = lines[end]
        if not (line.startswith("|") and line.endswith("|")):
            break
        cells = [cell.strip() for cell in line[1:-1].split("|")]
        if not 2 <= len(cells) <= 6 or not all(cells) or (rows and len(cells) != len(rows[0])):
            break
        if not (len(rows) == 1 and all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells)):
            rows.append(cells)
        end += 1
    return (end, [("table", rows)]) if len(rows) >= 2 else None

def canonical_source_blocks(text):
    """Preserve source order and meaning while repairing flattened text layout."""
    lines=[x.strip().replace("\t"," ") for x in text.replace("\r","").split("\n")]
    heading=re.compile(r"^\d{1,2}(?:\.\d+)?[.)]\s+\D")
    is_figure=re.compile(r"^(?:Figura|Gráfico|Figure|Chart)\s*\d+[.:]",re.I)
    scenario_header=re.compile(r"^(?:FY2031|Indicador|Escenario|Métrica)$",re.I)
    separator=re.compile(r"^[_━─═\-\s]{7,}$")
    bullet=re.compile(r"^(?:[•▪◦]|[-*]\s)\s*")
    tokens=[];i=0;cat_front=(lines[0].startswith("MIDAS | CAT |") if lines else False)
    def is_heading(t):
        return bool(heading.match(t) or re.fullmatch(r"(?:Investment Committee Snapshot|Investment conclusion|Executive summary|Resumen ejecutivo|Conclusión|Riesgos|Catalizadores|Por qué invertir)",t,re.I) or
                (11<len(t)<115 and re.fullmatch(r"[A-ZÁÉÍÓÚÑ0-9\s·:—–/\-()]+",t) and "USD" not in t and len(t.split())<=12))
    while i<len(lines):
        line=lines[i]
        if not line or separator.fullmatch(line):i+=1;continue
        if cat_front and i<5:tokens.append(("frontmatter",line));i+=1;continue
        structured=pipe_table_tokens(lines,i) or snapshot_run_tokens(lines,i)
        if structured:
            i,blocks=structured
            tokens.extend(blocks)
            continue
        if (scenario_header.fullmatch(line) and i+3<len(lines) and re.search("Bear|Bajista",lines[i+1],re.I)
            and re.search("Base|Central",lines[i+2],re.I) and re.search("Bull|Alcista",lines[i+3],re.I)):
            data=[["Indicador"]+lines[i+1:i+4]];j=i+4
            while j+3<len(lines) and len(data)<17:
                row=lines[j:j+4]
                if not all(row) or len(row[0])>83 or any(len(x)>80 for x in row[1:]) or is_heading(row[0]) or separator.fullmatch(row[0]):break
                data.append(row);j+=4
            if len(data)>=3:tokens.append(("table",data));i=j;continue
        if line=="Parámetro" and i+1<len(lines) and lines[i+1]=="Referencia del informe":
            data=[["Parámetro","Referencia del informe"]];j=i+2
            while j+1<len(lines) and len(data)<25:
                k,v=lines[j:j+2]
                if not k or not v or len(k)>88 or len(v)>180 or is_heading(k) or separator.fullmatch(k):break
                data.append([k,v]);j+=2
            if len(data)>=4:tokens.append(("table",data));i=j;continue
        if is_figure.match(line):tokens.append(("figure",line));i+=1;continue
        if is_heading(line):tokens.append(("heading",line));i+=1;continue
        if bullet.match(line):
            group=[]
            while i<len(lines) and bullet.match(lines[i]):
                group.append(bullet.sub("",lines[i]));i+=1
            tokens.append(("bullets",group));continue
        paragraph=line
        last_line=line
        while i+1<len(lines):
            next_line=lines[i+1]
            if (not next_line or is_heading(next_line) or separator.fullmatch(next_line) or is_figure.match(next_line)
                or bullet.match(next_line) or scenario_header.fullmatch(next_line) or next_line=="Parámetro"
                or re.match(r"^(?:Hurdle anual|Entrada USD)\b",next_line,re.I)):break
            if len(last_line)>150 or last_line.endswith((".","!","?",":",";","”",'"')):break
            paragraph+=" "+next_line
            last_line=next_line;i+=1
        blocks=snapshot_inline_tokens(paragraph)
        if blocks:tokens.extend(blocks)
        else:tokens.append(("paragraph",paragraph))
        i+=1
    return tokens

def styles():
    base=getSampleStyleSheet()
    return {
      "brand":ParagraphStyle("MidasBrand",parent=base["Normal"],fontName=FONT_BOLD,fontSize=9,leading=13,textColor=GOLD,spaceAfter=15),
      "title":ParagraphStyle("MidasTitle",parent=base["Title"],fontName=FONT_BOLD,fontSize=22,leading=28,textColor=NAVY,alignment=TA_LEFT,spaceAfter=8),
      "subtitle":ParagraphStyle("MidasSub",parent=base["Normal"],fontName=FONT,fontSize=8,leading=13,textColor=MUTED,spaceAfter=15),
      "heading":ParagraphStyle("MidasHeading",parent=base["Heading2"],fontName=FONT_BOLD,fontSize=14,leading=19,textColor=NAVY,spaceBefore=16,spaceAfter=10,keepWithNext=True),
      "minor":ParagraphStyle("MidasMinor",parent=base["Heading3"],fontName=FONT_BOLD,fontSize=10,leading=15,textColor=NAVY,spaceBefore=14,spaceAfter=6,keepWithNext=True),
      "text":ParagraphStyle("MidasText",parent=base["BodyText"],fontName=FONT,fontSize=9.2,leading=15.3,textColor=NAVY,spaceAfter=10,splitLongWords=True,alignment=TA_JUSTIFY),
      "cell":ParagraphStyle("MidasCell",parent=base["Normal"],fontName=FONT,fontSize=9.2,leading=13,textColor=NAVY,splitLongWords=True),
      "small":ParagraphStyle("MidasSmall",parent=base["Normal"],fontName=FONT,fontSize=7.3,leading=11,textColor=MUTED,spaceAfter=8,splitLongWords=True),
      "meta":ParagraphStyle("MidasMeta",parent=base["Normal"],fontName=FONT_BOLD,fontSize=7.1,leading=10,textColor=MUTED),
      "metric":ParagraphStyle("MidasMetric",parent=base["Normal"],fontName=FONT_BOLD,fontSize=10,leading=15,textColor=NAVY,splitLongWords=True),
    }

def report_table(columns, rows, s, widths=None, *, split_rows=True):
    widths = widths or [171/len(columns)]*len(columns)
    data = [[P(value,s["meta"]) for value in columns]]
    data.extend([P(value,s["cell"]) for value in row] for row in rows)
    table = Table(data, colWidths=[w*mm for w in widths], repeatRows=1, hAlign="LEFT", splitByRow=split_rows)
    table.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),PALE),
        ("LINEBELOW",(0,0),(-1,-1),.5,EDGE),
        ("VALIGN",(0,0),(-1,-1),"TOP"),
        ("TOPPADDING",(0,0),(-1,-1),7),
        ("BOTTOMPADDING",(0,0),(-1,-1),6),
    ]))
    return table

def reference_link(source, s):
    href = source["url"]
    url = urlsplit(href)
    hosts = {"www.sec.gov","microsoft.com","www.microsoft.com","adobe.com","www.adobe.com",
             "investor.atmeta.com","investors.palantir.com","investors.caterpillar.com",
             "ir.netflix.net","ir.aboutamazon.com","www.hds.co.jp","pressroom.grupoacs.com"}
    if url.scheme != "https" or url.netloc not in hosts:
        raise ValueError("Fuente financiera no autorizada para PDF")
    label = source.get("label","Abrir el documento oficial")
    return Paragraph('<link href="'+escape(href,quote=True)+'" color="#18466b"><u>'+escape(label)+'</u></link>',s["small"])

def financial_summary(period, source, s):
    if not period:
        content = [P("Desglose oficial pendiente de verificar para el Sankey.",s["small"])]
        if source:
            content.append(reference_link(source,s))
        return content
    revenue = period["revenue"]
    expenses = period["expenses"]
    sources = period["revenue_sources"]
    operating = period["operating_income"]
    if (revenue <= 0 or operating < 0 or
            abs(sum(row["value"] for row in sources)-revenue) > .006 or
            abs(sum(row["value"] for row in expenses)+operating-revenue) > .006):
        raise ValueError("Descuadre financiero en PDF: "+period["id"])
    rows = [("Origen · "+row["label"],row["value"]) for row in sources]
    rows.append(("Ingresos consolidados",revenue))
    rows.extend((row["label"],row["value"]) for row in expenses)
    rows.append(("Resultado operativo",operating))
    return [
        P(period["label"]+" · cierre "+period["period_end"],s["minor"]),
        report_table(["PARTIDA PUBLICADA","MILLONES USD"],
                     [(name,amount(value,"",3).strip()) for name,value in rows],s,[121,50]),
        Spacer(1,8),
        reference_link(period["source"],s),
        P("El resultado operativo descuenta los costes del negocio, antes de intereses e impuestos.",s["small"]),
    ]


DOCUMENT_CATEGORIES = (("contract","Contratos y anexos"),("quarterly","Trimestrales"),("annual","Anuales"),("half-year","Semestrales"),("transcript","Transcripciones"),("earnings","Resultados"),("presentation","Presentaciones"),("market","Mercado y cotización"),("peer","Comparables"),("other","Otros"))
DOCUMENT_FORMATS = (("pdf","PDF · lectura"),("html","HTML · originales"),("txt","TXT · anexos y envíos completos"),("json","JSON · datos oficiales"),("csv","CSV · tablas de consulta"),("zip","ZIP · paquete oficial"),(None,"Formato no identificado"))
DOCUMENT_VARIANTS = (("pdf_drive_id","html","pdf"),("txt_drive_id","html","txt"),("csv_drive_id","json","csv"),("zip_drive_id","html","zip"))

def official_document_groups(theses,ticker):
    """Use the same approved documents and representations as the web renderer."""
    if "official_documents" not in theses:
        return []
    archive=theses["official_documents"]
    if not isinstance(archive,dict) or set(archive)!={"as_of","records"} or not isinstance(archive["as_of"],str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}",archive["as_of"]) or not isinstance(archive["records"],dict):
        raise ValueError("Invalid document inventory")
    inventory=archive["records"]
    types=theses.get("official_document_types")
    if "official_document_types" in theses and not isinstance(types,dict):
        raise ValueError("Invalid document categories")
    grouped={key:[] for key,_ in DOCUMENT_CATEGORIES}
    by_format={fmt:{key:[] for key,_ in DOCUMENT_CATEGORIES} for fmt,_ in DOCUMENT_FORMATS}
    original_ids=set()
    variants={}
    allowed_fields={"title","drive_id","format","pdf_drive_id","txt_drive_id","csv_drive_id","zip_drive_id","pdf_kind"}
    allowed_tickers={row["ticker"] for row in theses.get("records",[])}
    # Validate the whole inventory so another issuer cannot reuse a variant or
    # disguise it as an original. Originals may be referenced by several issuers.
    for owner,documents in inventory.items():
        if (allowed_tickers and owner not in allowed_tickers) or not isinstance(documents,list) or len(documents)>500:
            raise ValueError("Invalid document inventory")
        seen=set()
        for item in documents:
            if not isinstance(item,dict) or not {"title","drive_id"}<=set(item) or set(item)-allowed_fields:
                raise ValueError("Unsafe document inventory")
            title=item["title"]
            file_id=item["drive_id"]
            if not isinstance(title,str) or not title.strip() or len(title)>180 or BAD_SOURCE.search(title) or re.search(r"[@<>\x00-\x1f]",title) or not isinstance(file_id,str) or not re.fullmatch(r"[A-Za-z0-9_-]{20,100}",file_id) or file_id in seen:
                raise ValueError("Unsafe document inventory")
            fmt=item.get("format")
            if "format" in item and fmt not in ("pdf","html","txt","json","csv","zip"):
                raise ValueError("Unsafe document format")
            category=types.get(file_id) if types is not None else "other"
            if category not in grouped:
                raise ValueError("Invalid document categories")
            for field,base_format,variant_format in DOCUMENT_VARIANTS:
                if field not in item:
                    continue
                variant=item[field]
                if fmt!=base_format or not isinstance(variant,str) or not re.fullmatch(r"[A-Za-z0-9_-]{20,100}",variant) or variant in variants:
                    raise ValueError("Unsafe "+variant_format.upper()+" representation")
                variants[variant]=variant_format
            if "pdf_kind" in item and (item["pdf_kind"] not in ("extract","ir") or "pdf_drive_id" not in item):
                raise ValueError("Unsafe PDF provenance")
            seen.add(file_id)
            original_ids.add(file_id)
    for variant,fmt in variants.items():
        if variant in original_ids:
            raise ValueError("Unsafe "+fmt.upper()+" representation")
    if types is not None and set(types)!=original_ids:
        raise ValueError("Invalid document categories")
    entries=inventory.get(ticker,[])
    for item in entries:
        fmt=item.get("format")
        category=types[item["drive_id"]] if types is not None else "other"
        grouped[category].append(item)
        by_format[fmt][category].append(item)
        for field,_,variant_format in DOCUMENT_VARIANTS:
            if field not in item:
                continue
            suffix={"txt":" · envío SEC completo","csv":" · tabla derivada del JSON oficial","zip":" · paquete original completo"}.get(variant_format,"")
            if variant_format=="pdf":
                suffix=" · extracto del PDF oficial" if item.get("pdf_kind")=="extract" else " · PDF publicado por Investor Relations" if item.get("pdf_kind")=="ir" else " · completo con anexos" if "txt_drive_id" in item else ""
            by_format[variant_format][category].append({**item,"drive_id":item[field],"format":variant_format,"title":item["title"]+suffix,"source_drive_id":item["drive_id"]})
    if any("format" in item for item in entries):
        return [(label+" / "+category_label,by_format[fmt][key]) for fmt,label in DOCUMENT_FORMATS
                for key,category_label in DOCUMENT_CATEGORIES if by_format[fmt][key]]
    return [(label,grouped[key]) for key,label in DOCUMENT_CATEGORIES if grouped[key]]

def report_pdf(record, extra, target, financial=None, document_groups=None):
    init_fonts()
    s=styles()
    cc=record.get("currency") or "USD"
    def footer(c,doc):
        c.saveState()
        c.setStrokeColor(EDGE);c.line(18*mm,16*mm,A4[0]-18*mm,16*mm)
        c.setFont(FONT,7);c.setFillColor(MUTED)
        c.drawString(18*mm,12*mm,"IDEA LAB / MIDAS · Estudio histórico · No constituye asesoramiento financiero")
        c.drawRightString(A4[0]-18*mm,12*mm,str(doc.page))
        c.restoreState()
    doc=SimpleDocTemplate(str(target),pagesize=A4,
        leftMargin=18*mm,rightMargin=18*mm,topMargin=20*mm,bottomMargin=19*mm,
        title="MIDAS · "+record["ticker"]+" · Informe de inversión",
        author="IDEA LAB · MIDAS")
    story=[]
    def para(text,sty="text"):
        for paragraph in text.split("\n\n"):
            story.append(P(paragraph,s[sty]))
    def heading(text):para(text,"heading")
    editorial = record.get("editorial",{})
    approved = (extra or {}).get("publication_gate")=="approved"
    provisional = (extra or {}).get("publication_gate")=="pending"
    status = "Tesis de inversión · Contenido integrado" if approved else "Informe provisional" if provisional else (
        "Ficha documental · Estudio histórico" if editorial else "Ficha documental · Investigación abierta"
    )
    chunks=partition_thesis_research(extra) if (approved or provisional) else []
    def emit_integrated(section):
        parts=list(integrated_source_parts(extra,chunks,section))
        notes=(extra or {}).get("section_notes",{}).get(section,[])
        for part in parts:
            for kind,value in canonical_source_blocks(part):
                if kind=="heading":
                    para(re.sub(r"^\d{1,2}[A-Z]?(?:\.\d+)?[.)]\s+","",value,flags=re.I),"minor")
                elif kind=="frontmatter":
                    para(value,"small")
                elif kind=="figure":
                    story.append(KeepTogether([
                        P("Referencia de ilustración del documento original: "+value,s["small"]),
                        P("Serie original no reconstruida al no disponer de la tabla fuente.",s["small"]),
                    ]))
                elif kind=="table":
                    ncol=len(value[0])
                    widths=[(171/ncol)*mm]*ncol
                    matrix=[[P(str(v),s["meta" if i==0 else "small"]) for i,v in enumerate(row)] for row in value]
                    scenario_prices=value[0][0]=="Escenario" and value[0][1].startswith("Objetivo")
                    table=Table(matrix,colWidths=widths,repeatRows=1,hAlign="LEFT",splitByRow=not scenario_prices)
                    table.setStyle(TableStyle([
                        ("BACKGROUND",(0,0),(-1,0),PALE),
                        ("LINEBELOW",(0,0),(-1,-1),.45,EDGE),
                        ("VALIGN",(0,0),(-1,-1),"TOP"),
                        ("LEFTPADDING",(0,0),(-1,-1),9),
                        ("RIGHTPADDING",(0,0),(-1,-1),9),
                        ("TOPPADDING",(0,0),(-1,-1),7),
                        ("BOTTOMPADDING",(0,0),(-1,-1),7),
                    ]))
                    # A preceding heading already keeps with the table; untitled tables need their own group.
                    story.append(table if story[-1].getKeepWithNext() else KeepTogether([table]))
                    story.append(Spacer(1,8))
                elif kind=="bullets":
                    for item in value:
                        para("• "+item)
                elif kind=="paragraph":
                    para(value)
        for note in notes:
            para(note)
        return bool(parts or notes)
    para("IDEA LAB   /   MIDAS","brand")
    para(record.get("company",record["ticker"])+"  ·  "+record["ticker"],"title")
    version = (extra or {}).get("version")
    study_date = record.get("studyDate")
    edition_date = (extra or {}).get("document_date")
    date_label="/".join(reversed(study_date.split("-"))) if study_date and re.fullmatch(r"\d{4}-\d{2}-\d{2}",study_date) else study_date
    para("Fecha de realización: "+date_label if date_label else "Fecha de realización no documentada","subtitle")
    heading("Resumen")
    summary_text=editorial.get("opening") or record.get("summary") or record.get("businessActivity") or "El resumen está pendiente en el expediente público."
    has_summary=any(integrated_source_parts(extra,chunks,"summary"))
    if not has_summary:
        para(summary_text)
    reference = record.get("referencePrice")
    reference_date = record.get("referenceDate") or record.get("priceDate")
    reference_label = "Referencia del estudio"
    if reference_date:
        reference_label += " · " + reference_date
    implied = record.get("targetBasis")=="implied_from_cagr"
    kpis = [
        ("Dictamen",(extra or {}).get("verdict")),
        (reference_label,amount(reference,cc) if numeric(reference) else None),
        ("Precio central implícito · ejercicio 2031" if implied else "Objetivo central · ejercicio 2031",amount(record["baseTarget"],cc) if numeric(record.get("baseTarget")) else None),
        ("Tasa anual central",percent(record["baseCagr"]) if numeric(record.get("baseTarget")) and numeric(record.get("baseCagr")) else None),
        ("Entrada teórica para 15 %",amount(record["priceFor15"],cc) if numeric(record.get("priceFor15")) else None),
    ]
    available = [(label,value) for label,value in kpis if value]
    if available:
        story.append(report_table(["INDICADOR","DATO DEL ESTUDIO"],available,s,[109,62]))
    if has_summary:
        emit_integrated("summary")
    heading("Negocio y ventajas competitivas")
    business_activity=record.get("businessActivity")
    has_business=any(integrated_source_parts(extra,chunks,"business"))
    business_intro=business_activity if business_activity and business_activity!=summary_text and business_activity not in (extra or {}).get("source_text","") else None
    if business_intro:
        para(business_intro)
    if not emit_integrated("business"):
        if editorial.get("business"):
            para(editorial["business"])
        elif not business_intro:
            para("El desarrollo del negocio y su posición competitiva sigue pendiente en el expediente público.")
    heading("Mercado y competidores")
    if not emit_integrated("competition"):
        para("Comparación nominal de competidores pendiente de revisión en esta edición.","small")
    period = max((financial or {}).get("periods",[]),key=lambda item:item["period_end"],default=None)
    financial_items = financial_summary(period,(financial or {}).get("context_source"),s)
    heading("Lectura financiera")
    if period:
        # Keep the section heading and the period label adjacent to the table.
        story.extend(financial_items)
    if not emit_integrated("financial") and editorial.get("financial"):
        para(editorial["financial"])
    official_filings = (extra or {}).get("official_filings", [])
    if official_filings:
        para("Documentación oficial", "minor")
        story.extend(reference_link(source, s) for source in official_filings)
    elif not period:
        story.extend(financial_items)
    heading("Equipo directivo, gobierno y asignación de capital")
    if not emit_integrated("management"):
        para("Aún no documentado en el expediente publicado.","small")
    heading("Hipótesis y catalizadores")
    if not emit_integrated("drivers"):
        for item in editorial.get("drivers") or editorial_items((extra or {}).get("drivers") or record.get("drivers") or "Pendiente de documentar"):
            para("• "+item)
    cases = [(label,record.get(target),record.get(rate)) for label,target,rate in
             [("Bajista","bearTarget","bearCagr"),("Central","baseTarget","baseCagr"),("Alcista","bullTarget","bullCagr")]]
    has_targets = any(numeric(target) for _,target,_ in cases)
    complete_targets = all(numeric(target) for _,target,_ in cases)
    if not has_targets:
        cases = [case for case in cases if numeric(case[2])]
    # The heading's keepWithNext holds it with the complete table that follows.
    heading("Valoración y escenarios")
    if has_targets:
        story.append(report_table(["ESCENARIO","PRECIO IMPLÍCITO POR ACCIÓN" if implied else "OBJETIVO POR ACCIÓN","TASA ANUAL"],
                                  [(label,amount(target,cc),percent(rate)) for label,target,rate in cases],s,split_rows=False))
    elif cases:
        para("Tasas recuperadas del estudio histórico","minor")
        story.append(report_table(["ESCENARIO","TASA ANUAL"],
                                  [(label,percent(rate)) for label,_,rate in cases],s,split_rows=False))
    if not any(integrated_source_parts(extra,chunks,"valuation")) and editorial.get("valuation"):
        para(editorial["valuation"])
    if has_targets:
        para("La tasa anual compuesta (CAGR) es el cambio medio anual equivalente entre la referencia histórica y el objetivo. Los escenarios representan hipótesis del estudio.")
        entry_note = "El umbral indica qué precio de partida daría ese retorno si se alcanza el objetivo."
        if record.get("priceFor15") == 0:
            entry_note = "Si el objetivo central es cero, ningún precio positivo permite alcanzar el 15 % anual."
        figures = [
            ("Precios por escenario para 2031",chart,None),
            ("Trayectorias matemáticas 2026–2031",trajectory_chart,"La interpolación ilustra un camino constante entre los dos extremos."),
            ("Retorno acumulado del precio "+("hasta "+record["targetDate"] if record.get("targetDate") else "en cinco años"),accumulated_chart,"Compara el objetivo con el precio histórico y excluye dividendos."),
            ("Referencia, umbral del 15 % y escenario central",entry_chart,entry_note),
        ]
        for label,figure_fn,footnote in figures if complete_targets else figures[:1]:
            graph=figure_fn(record)
            if graph is not None:
                figure=[P(label,s["minor"]),graph]
                if footnote:
                    figure.append(P(footnote,s["small"]))
                story.append(KeepTogether(figure))
        if numeric(record.get("baseTarget")):
            heading("Umbrales de entrada "+("hasta "+record["targetDate"] if record.get("targetDate") else "a cinco años"))
            thresholds = []
            for rate in (.10,.12,.15,.20):
                documented = rate==.15 and numeric(record.get("priceFor15"))
                value = record["priceFor15"] if documented else record["baseTarget"]/((1+rate)**valuation_horizon_years(record))
                thresholds.append((str(int(rate*100))+" %",amount(value,cc),
                                   "Límite matemático" if value == 0 else
                                   "Umbral del estudio" if documented else "Cálculo ilustrativo"))
            story.append(report_table(["TASA ANUAL","PRECIO TEÓRICO","ORIGEN"],thresholds,s))
    elif not cases:
        para("El expediente público carece de precios objetivo y tasas anuales acreditadas para 2031.","small")
    emit_integrated("valuation")
    heading("Cálculos y trazabilidad numérica")
    if not emit_integrated("calculations"):
        para("Trazabilidad numérica completa pendiente de revisión en esta edición; se conservan los cálculos históricos disponibles.","small")
    heading("Riesgos e invalidación")
    if not emit_integrated("risks"):
        for item in editorial.get("risks") or editorial_items((extra or {}).get("risks") or record.get("risks") or "Pendiente de documentar"):
            para("• "+item)
    heading("Fuentes y seguimiento documental")
    if not emit_integrated("monitoring") and editorial.get("monitoring"):
        para(editorial["monitoring"])
    if record.get("earningsRecord"):
        para("Registro del expediente · "+record["earningsRecord"],"small")
    elif not editorial:
        para("Sin fechas documentales verificadas.","small")
    para("Estado documental · "+" · ".join(filter(None,[status,version])),"small")
    if not approved and not provisional:
        para("El informe íntegro no está disponible en la edición pública. Esta tesis recoge únicamente la evidencia publicada y las preguntas abiertas.","small")
    heading("Conclusión de inversión")
    if not emit_integrated("conclusion"):
        para(editorial.get("conclusion") or "La investigación sigue abierta. El archivo público no aporta una conclusión definitiva para este emisor.")
    para("Estado registrado · "+str(record.get("thesisStatus") or "Pendiente"),"small")
    if document_groups is not None:
        para("Documentación oficial archivada","minor")
        para("Los enlaces corresponden al inventario de la tabla de seguimiento. El acceso depende de tus permisos de Drive.","small")
        if not document_groups:
            para("No hay documentos oficiales enlazados en el inventario.","small")
        else:
            record_count=len({item.get("source_drive_id",item["drive_id"]) for _,documents in document_groups for item in documents})
            para(str(record_count)+(" registro documental." if record_count==1 else " registros documentales.")+" Los formatos agrupados se muestran bajo el mismo registro. Los extractos PDF y las tablas derivadas se identifican en sus enlaces.","small")
        for label,documents in document_groups:
            para(label+" · "+str(len(documents)),"minor")
            for item in documents:
                href="https://drive.google.com/file/d/"+item["drive_id"]+"/view"
                story.append(Paragraph('<link href="'+escape(href,quote=True)+'" color="#18466b"><u>'+escape(item["title"])+'</u></link>',s["small"]))
    target.parent.mkdir(parents=True,exist_ok=True)
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    if target.stat().st_size<2000:raise RuntimeError("PDF vacío o inválido: "+str(target))


def standalone_parts(root):
    """Reuse the public catalogue and delta without editing the sealed article."""
    import subprocess
    js = r"""
import {readFileSync} from "node:fs";
import {verifyOfficialThesisDocuments} from "./src/public-theses.mjs";
import {currentEdition} from "./scripts/hims_current.mjs";
import {renderHimsExtraordinary} from "./src/thesis-report.mjs";
import {himsWebArchive} from "./scripts/hims_sources.mjs";
import {renderCashReview,notice94,himsDecisions94,series94,next94} from "./src/thesis-cash.mjs";
import {actual943} from "./src/thesis-economics.mjs";
import {market94Facts} from "./src/thesis-reader.mjs";
const cat=JSON.parse(readFileSync("data/public-theses.json","utf8"));
const all=verifyOfficialThesisDocuments(cat.official_documents,new Set(cat.records.map(r=>r.ticker)),cat.official_document_types);
const files=all.get("HIMS");
// Web and print have identical publisher destinations. Print opens all groups.
const appendix=himsWebArchive(files).replace(/<style>[\s\S]*?<\/style>|<script>[\s\S]*?<\/script>|<input [^>]+>|<output [^>]+><\/output>/g,"").replace("Busca un trimestre, una empresa o un formulario.","Consulta los documentos por tipo.");
const facts=market94Facts(series94.HIMS,next94(series94.HIMS).paths[1],actual943.kpis);
console.log(JSON.stringify([appendix,renderCashReview("HIMS",true),himsWebArchive(files),notice94("HIMS"),currentEdition(himsDecisions94()),facts,renderHimsExtraordinary(true)]));
"""
    docs, delta, screen, notice, decisions, facts, extraordinary = json.loads(subprocess.run(["node","--input-type=module","-e",js],cwd=root,
                                           capture_output=True,text=True,check=True).stdout)
    if not docs or not delta:
        raise ValueError("Missing HIMS archive or cash analysis")
    return docs, delta, screen, notice, decisions, facts, extraordinary


def standalone_html(root, markup, printing=False):
    docs, delta, screen, notice, decisions, facts, extraordinary = standalone_parts(root)
    # Both deliveries render the exact same 9.10.1 inside 9.10. Keep the signed input unchanged.
    style = (root/"styles.css").read_text().split("/* Sensibilidad por acción del apartado 9.10.1 */",1)[1].split("/* End 9.10.1 */",1)[0]
    base = "https://idealab2026.github.io/laboratorio-cuantitativo/" if printing else "../../"
    extraordinary = extraordinary.replace('href="./reports/HIMS/index.html#', 'href="#').replace('href="./src/', 'href="'+base+'src/')
    if extraordinary.count('id="sub-9-10-1"') != 1 or extraordinary.count('<table>') != 5:
        raise ValueError("Incomplete 9.10.1")
    decisions["9-10"] += "<style>"+style+"</style>"+extraordinary
    anchor = '<section id="sub-9-4"><h3>9.4. Análisis histórico de múltiplos</h3>'
    end = '</section></section><script>'
    if any(markup.count(tag)!=1 for tag in [anchor,'</header>',end]):
        raise ValueError("Sealed HIMS insertion point changed")
    # Preserve the signed source separately. Both channels receive one current set of projections.
    signed = markup
    amendments = []
    def place(match):
        heading, key, body = match.groups()
        active = decisions.get(key, "")
        if key == "1-1":
            old = "La postura analítica es esperar: el escenario central no acredita margen de seguridad a la referencia de 14,87 USD."
            new = "La Base parte de los dos mínimos de 2030. A 14,87 USD el retorno central supera el 15 % anual por poco y depende de conseguir capital. La tesis exige confirmar los costes antes de actuar."
            if body.count(old)!=1:
                raise ValueError("Unexpected executive decision")
            amendments.append((new,old))
            return heading+body.replace(old,new,1)+"</section>"
        if key == "1-2":
            sentence = re.search(r"El múltiplo de salida de aproximadamente 17 veces[^<]*?robusta\.", body)
            if not sentence:
                raise ValueError("Unexpected prior summary")
            replacement = ("El múltiplo refleja el capital que exige crecer después de 2031. "
                           "Los dos ejercicios positivos no acreditan una prima de crecimiento a cinco años. "
                           "Los apartados 9.4 y 9.5 cuantifican la diferencia con los cálculos anteriores.")
            for before, after in (("El central exige recuperar un margen EBIT del 8\u00a0%","El central exige recuperar un margen EBIT del 12,57 %"),("Las ventas Base están próximas al consenso provisional","El contraste con el consenso requiere actualizar el perímetro")):
                if body.count(before)!=1:
                    raise ValueError("Unexpected executive summary")
                body = body.replace(before,after)
                amendments.append((after,before))
            amendments.append((replacement, sentence[0]))
            return heading+body.replace(sentence[0], replacement, 1)+"</section>"
        if key == "9-4":
            # Keep sales series and both original figures visible before the old pricing work.
            pivot = body.index("Traslación a los escenarios existentes")
            offset = body.rindex("<h4",0,pivot)
            history = body.index('<h4 id="table-multiples_history">',offset)
            stop = body.rindex("<h4", history, body.index("Comparabilidad del EV/ventas y exigenc", history))
            new = body[:offset]+body[history:stop]
        elif key in ("5-3", "5-5"):
            start = body.index("G&amp;A es la principal" if key=="5-3" else "Liquidez:")
            stop = body.index("Costes y márgenes históricos" if key=="5-3" else "Compromisos, arrendamientos")
            left, right = body.rindex("<h4",0,start),body.rindex("<h4",0,stop)
            new = body[:left]+active+body[right:]
        elif key == "10-1":
            stop = body.rindex("<p",0,body.index("7A. Cálculos completos"))
            new = active+body[:stop]
        elif key == "12-1":
            previous = '<h4 class="subsection-heading">Reproducción</h4>'
            if body.count(previous)!=1:
                raise ValueError("Unexpected archived reproduction guide")
            new = body.replace(previous,
                '<h4 class="subsection-heading">Reproducción de la valoración vigente</h4>'
                '<p>La hoja 9.4 Operaciones y el motor de 10.4 permiten recorrer la previsión, los pagos y la valoración. '
                'Los datos históricos y sus documentos conservan sus identificadores originales. El expediente QA11 sirve para reproducir los antecedentes.</p>'
                '<h4 class="subsection-heading">Reproducción de la edición archivada</h4>')
        elif key == "13-4":
            row = ('<tr><td>2026-12-13</td><td>Revisión 9.4.3</td>'
                   '<td>Guía, abonados, costes y capital disponible</td>'
                   '<td>Cuatro escenarios con transición y financiación condicionada</td></tr>'
                   '<tr><td>2026-12-14</td><td>Revisión 9.4.4</td>'
                   '<td>Objetivos vigentes y coste por abonado equivalente</td>'
                   '<td>La Base parte del plan y recoge una diferencia de coste cuantificada</td></tr>'
                   '<tr><td>2026-12-14</td><td>Revisión 9.4.5</td>'
                   '<td>Dictamen anual y estratégico, contrafactual y conciliación</td>'
                   '<td>Se mantienen las hipótesis. La hoja oficial se calcula en Google Sheets.</td></tr>')
            if body.count("</tbody>")!=1:
                raise ValueError("Unexpected revision log")
            new = active+body.replace("</tbody>",row+"</tbody>")
        elif key == "6-6":
            new = body+active
        elif key in ("8-1","8-2","8-5","12-5"):
            new = active+body
        elif active:
            new = active
        else:
            return match[0]
        amendments.append((new,body))
        return heading+new+"</section>"
    markup = re.sub(r'(<section id="sub-([0-9]+-[0-9]+)"><h3>[^<]+</h3>)(.*?)</section>',place,markup,flags=re.S)
    markup = re.sub(r'(<section id="(?:summary|valuation|calculations|conclusion)"><h2>[^<]+</h2>)', lambda m:m[0]+notice,markup)
    unwrapped = markup.replace(notice,'')
    for new,old in reversed(amendments):
        unwrapped = unwrapped.replace(new,old,1)
    if markup.count(notice)!=4 or unwrapped!=signed or not all(v in markup for v in decisions.values()):
        raise ValueError("Invalid 9.4 decision layer")
    markup = markup.replace("Marco 2026-12-11.1.", "Marco 2026-12-14.2. Revisión 9.4.5 del 14/12/2026.")
    if printing:
        appendix = '<div class="m94-appendix"><h2>Fuentes · Archivo documental del apartado 12</h2>'+docs+'</div>'
        result = markup.replace(end, end.replace('<script>',appendix+'<script>'))
        result = result.replace(anchor,anchor+delta)
        return re.sub(r'<details(?=[ >])','<details open',result)
    # The cover opens the live catalogue. Its original 12.1 destination remains inside the panel.
    legacy = '<a href="#sub-12-1">Documentación oficial</a>'
    live = '<a href="#report-documents">Documentación oficial</a>'
    if markup.count(legacy) != 1:
        raise ValueError("Unexpected HIMS cover link")
    # Separate screen reading outline. The existing private PDF and its signed receipt remain immutable.
    market_data = '<div id="market94-data" hidden data-facts="'+escape(json.dumps(facts, ensure_ascii=False, allow_nan=False), quote=True)+'"></div>'
    result = markup.replace(legacy, live).replace('</header>','</header>'+screen).replace(anchor,anchor+market_data+delta)
    if result.replace(screen,'',1).replace(market_data,'',1).replace(delta,'',1).replace(live,legacy,1)!=markup:
        raise ValueError("Analytical supplement changed the sealed HIMS article")
    return result





def reader_print_html(root, markup):
    """Inline the reader used on the site, without the screen-only navigation.

    The CLI prints a local document, where loading ES modules by URL is
    unreliable. Inline the exact local module. Its print path prepares only
    the reading layout and, for the standalone edition, the same six notes.
    """
    css = (root / "src/thesis-reader.css").read_text(encoding="utf-8")
    reader = (root / "src/thesis-reader.mjs").read_text(encoding="utf-8")
    if "</script" in reader.lower() or "</style" in css.lower():
        raise ValueError("Unsafe closing tag in the inline thesis reader")
    if markup.count('<html lang="es"') != 1 or markup.count("</html>") != 1:
        raise ValueError("Unexpected thesis print root")
    if '<header class="review-cover">' in markup:
        # HIMS 9.4.5: reproduce the exact independently reviewed print reader.
        # The live reader has a new screen-only outline; its code must not
        # change the signed print source. reviewed_print checks the full hash.
        reader = (root / "scripts/hims_print_reader_945.mjs").read_text(encoding="utf-8")
        if "</script" in reader.lower():
            raise ValueError("Unsafe closing tag in archived HIMS print reader")
        css = css.partition("/* Screen only · touch navigation */")[0]
        from thesis_identity import apply_thesis_identity
        markup = apply_thesis_identity(root, "HIMS", standalone_html(root, markup, printing=True), printing=True)
    markup = markup.replace('<html lang="es"', '<html lang="es" data-midas-print', 1)
    # The generic article already bundles the website styles. Append the
    # reader last so the same rules take precedence in either print path.
    tail = '</body>' if '</body>' in markup else '</html>'
    return markup.replace(tail, '<style>' + css + '</style><script type="module">' + reader + '</script>' + tail, 1)


def print_standalone_thesis(root, edition, target):
    """Render a temporary proof or private PDF directly from the reviewed master."""
    import os
    import shutil
    import subprocess
    import tempfile
    browser = os.environ.get("MIDAS_PDF_BROWSER") or next(
        (shutil.which(name) for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser")
         if shutil.which(name)), None)
    if not browser:
        raise RuntimeError("The standalone print edition needs a Chromium browser")
    target = Path(target).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    master = Path(edition).read_text(encoding="utf-8")
    with tempfile.TemporaryDirectory(prefix="midas-edition-") as directory:
        work = Path(directory)
        html = work / "article.html"
        html.write_text(reader_print_html(root, master), encoding="utf-8")
        tmp = work / "article.pdf"
        subprocess.run([browser, "--headless", "--no-sandbox", "--disable-gpu",
                        "--disable-dev-shm-usage", "--disable-background-networking",
                        "--no-pdf-header-footer", "--print-to-pdf-no-header",
                        "--disable-pdf-tagging", "--user-data-dir=" + str(work / "profile"),
                        "--print-to-pdf=" + str(tmp),
                        html.resolve().as_uri()], check=True, capture_output=True, timeout=180)
        if not tmp.is_file() or tmp.stat().st_size < 8000 or not tmp.read_bytes().startswith(b"%PDF"):
            raise RuntimeError("No complete standalone PDF was rendered")
        shutil.copyfile(tmp, target)
    return target


def render_web_report_html(ticker, theses_path, reports_path, provisional_path, financial_path):
    """Print the exact public article generated by the web renderer.

    Use the same validated inputs, HTML, SVG figures, tables and document links.
    Only print layout changes: expand the document archive and notes, suppress
    navigation controls, and allow page breaks within long sections.
    """
    import subprocess
    root = Path(__file__).resolve().parents[1]
    js = r"""
import {readFileSync} from "node:fs";
import {pathToFileURL} from "node:url";
import {join,resolve,relative,isAbsolute} from "node:path";
const [root,ticker,thesesPath,reportsPath,provisionalPath,financialPath] = process.argv.slice(1);
const load = p => JSON.parse(readFileSync(p,"utf8"));
const mod = name => import(pathToFileURL(join(root,"src",name)).href);
const {renderThesisReport,verifyFullReports,verifyProvisionalReports} = await mod("thesis-report.mjs");
const {verifyPublicTheses,verifyOfficialThesisDocuments} = await mod("public-theses.mjs");
const {verifyFinancialSankeys} = await mod("financial-sankey.mjs");
const catalog = load(thesesPath);
verifyPublicTheses(catalog);
const keys = new Set(catalog.records.map(r=>r.ticker));
const reports = verifyFullReports(load(reportsPath),keys);
for (const [t,v] of verifyProvisionalReports(load(provisionalPath),catalog.records,reports)) reports.set(t,v);
const financial = verifyFinancialSankeys(load(financialPath),keys);
const docs = verifyOfficialThesisDocuments(catalog.official_documents,keys,catalog.official_document_types);
const record = catalog.records.find(r=>r.ticker===ticker);
if (!record || !reports.get(ticker)) throw Error("No validated web report");
const article = renderThesisReport(record,reports.get(ticker),financial.get(ticker)||null,null,docs.get(ticker)||[],true);
if (!article.includes('data-thesis="'+ticker+'"')) throw Error("Wrong web article");
for (const section of ["summary","business","competition","financial","management","drivers","valuation","calculations","risks","monitoring","conclusion"])
  if (!article.includes('id="report-'+section+'"')) throw Error("Incomplete web article: "+section);
// Read the page's actual stylesheet order; the printed article must not use a
// second, manually maintained CSS cascade.
const index = readFileSync(join(root,"index.html"),"utf8");
const sheetTags = [...index.matchAll(/<link\b[^>]*>/gi)].map(m=>m[0]).filter(tag=>/\brel=["']stylesheet["']/i.test(tag));
if (!sheetTags.length) throw Error("No website stylesheets");
const css = sheetTags.map(tag=>{
  const href = tag.match(/\bhref=["']([^"']+)["']/i)?.[1];
  if (!href || /^(?:[a-z]+:)?\/\//i.test(href)) throw Error("PDF mirror needs local website CSS");
  const path = resolve(root,href.split(/[?#]/)[0]);
  const rel = relative(root,path);
  if (rel.startsWith("..") || isAbsolute(rel) || !path.endsWith(".css")) throw Error("Invalid website stylesheet");
  return readFileSync(path,"utf8");
}).join("\n");
const printCss = "@page {size:A4;margin:16mm 13mm 16mm} @media print {"+
"html,body{background:#fff!important;margin:0!important;padding:0!important;}"+
"body.midas-thesis-mode main.shell,body.midas-thesis-mode #app{max-width:none!important;margin:0!important;padding:0!important;width:100%!important;}"+
".thesis-report{width:100%!important;max-width:none!important;print-color-adjust:exact;-webkit-print-color-adjust:exact;}"+
".thesis-report-section{break-inside:auto!important;page-break-inside:auto!important;padding:14px 0!important;border:none!important;}"+
".thesis-report-cover{break-inside:avoid;page-break-inside:avoid;}"+
".thesis-report h2,.thesis-report h3,.thesis-report h4{break-after:avoid;page-break-after:avoid;break-inside:avoid!important;page-break-inside:avoid!important;}"+
".thesis-report p{orphans:3;widows:3;} .thesis-report p,.thesis-report li{hyphens:none!important;}"+
".thesis-report .thesis-source-body .thesis-source-paragraph{font-size:10.5pt;line-height:1.55;}"+
".thesis-report table{max-width:100%!important;min-width:0!important;}"+
".thesis-report thead{display:table-header-group;break-after:avoid;page-break-after:avoid;}"+
".thesis-report caption{break-after:avoid;page-break-after:avoid;}"+
".thesis-report tr{break-inside:avoid;page-break-inside:avoid;}"+
".thesis-source-table-wrap,.thesis-source-semantic-table,.financial-breakdown,.thesis-report-chartbox,.thesis-insight-graphic,.thesis-restored-chart-box{overflow:visible!important;min-width:0!important;break-inside:auto!important;page-break-inside:auto!important;}"+
".thesis-report .thesis-source-table-wrap,.thesis-report .thesis-source-semantic-table,.thesis-report .thesis-report-table{break-inside:avoid!important;page-break-inside:avoid!important;}"+
".thesis-report svg{max-width:100%!important;min-width:0!important;height:auto!important;}"+
".thesis-report .financial-sankey-panel,.thesis-report .thesis-report-document-grid,.thesis-report .thesis-report-scenario-grid{display:block!important;}"+
".thesis-report .financial-sankey-canvas,.thesis-report .thesis-restored-figure,.thesis-report .thesis-insight-card{break-inside:avoid;page-break-inside:avoid;}"+
".thesis-report .financial-sankey-wide{display:block!important;} .thesis-report .financial-sankey-compact{display:none!important;}"+
".thesis-report .thesis-report-document-group ul{max-height:none!important;overflow:visible!important;}"+
".thesis-report .thesis-report-document-group{break-inside:auto!important;page-break-inside:auto!important;margin-bottom:12px;}"+
".thesis-report .thesis-report-documents{break-inside:auto!important;page-break-inside:auto!important;}"+
".thesis-report .thesis-report-nav,.thesis-report .thesis-report-actions{display:none!important;}"+
".thesis-report .thesis-report-kpis{grid-template-columns:repeat(2,minmax(0,1fr));}"+
".thesis-report .m94#cash-94>figure.m94-fig#cash_price_divergence{break-before:auto;}"+
".thesis-report[data-thesis='HIMS'] #report-summary{break-before:page;page-break-before:always;}"+
".thesis-report[data-thesis='HIMS'] .thesis-report-kpis,.thesis-report[data-thesis='HIMS'] .thesis-stat,.thesis-report[data-thesis='HIMS'] .thesis-report-table{break-inside:avoid!important;page-break-inside:avoid!important;}.thesis-report[data-thesis='HIMS'] .thesis-source-table-wrap,.thesis-report[data-thesis='HIMS'] .thesis-source-semantic-table,.thesis-report[data-thesis='HIMS'] .thesis-source-table{break-inside:auto!important;page-break-inside:auto!important;}"+
".thesis-report[data-thesis='HIMS'] thead{break-after:avoid;page-break-after:avoid;}"+
"}";
const archive = article.match(/<details class="thesis-report-documents"[\s\S]*?<\/details>/)?.[0];
if(!archive)throw Error("Missing source archive");
const printArticle=article.replace(archive,"").replace(/<\/article>$/,'<div class="m94-appendix"><h2>Fuentes · Archivo documental del apartado 12</h2>'+archive+'</div></article>');
const expanded = printArticle.replace(/<details\b([^>]*)>/g,(tag,attrs)=>/\bopen(?:\s|=|$)/.test(attrs)?tag:"<details open"+attrs+">");
process.stdout.write('<!doctype html><html lang="es"><head><meta charset="utf-8"><title>MIDAS - '+ticker+'</title><style>'+css+"\n"+printCss+'</style></head><body class="midas-thesis-mode"><main class="shell" id="app">'+expanded+'</main></body></html>');
"""
    args = [str(root), ticker, str(Path(theses_path).resolve()), str(Path(reports_path).resolve()),
            str(Path(provisional_path).resolve()), str(Path(financial_path).resolve())]
    rendered = subprocess.run(["node", "--input-type=module", "-e", js, *args],
                              check=True, capture_output=True, timeout=60)
    markup = rendered.stdout.decode("utf8")
    if 'data-thesis-framework=' in markup:
        return reader_print_html(root, markup)
    return markup


def mirror_text_blocks(html):
    """Return visible semantic blocks from the exact article supplied to Chrome.

    Compare prose, headings, individual table cells and SVG labels, rather than a
    few fixed phrases that silently become obsolete when the research changes.
    Omit only controls hidden for printing and the duplicate compact Sankey.
    """
    from html.parser import HTMLParser

    class Blocks(HTMLParser):
        tags = {"p", "li", "h1", "h2", "h3", "h4", "h5", "h6", "th", "td",
                "dt", "dd", "caption", "figcaption", "summary", "small", "strong", "text"}
        hidden_classes = {"thesis-report-nav", "thesis-report-actions",
                          "financial-sankey-compact", "financial-sankey-toolbar"}
        void_tags = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.stack, self.blocks = [], []

        def handle_starttag(self, tag, attrs):
            attrs = dict(attrs)
            hidden = (any(item[1] for item in self.stack) or tag in {"head", "script", "style", "nav", "annotation", "annotation-xml"}
                      or bool(set(attrs.get("class", "").split()) & self.hidden_classes))
            if tag not in self.void_tags:
                self.stack.append([tag, hidden, [] if tag in self.tags and not hidden else None])
                if tag == "msqrt" and not hidden:
                    self.handle_data("√")

        def handle_startendtag(self, tag, attrs):
            self.handle_starttag(tag, attrs)
            if tag not in self.void_tags:
                self.handle_endtag(tag)

        def handle_data(self, data):
            if any(item[1] for item in self.stack):
                return
            for _, _, parts in self.stack:
                if parts is not None:
                    parts.append(data)

        def handle_endtag(self, tag):
            if tag in self.void_tags:
                return
            index = next((i for i in range(len(self.stack)-1, -1, -1) if self.stack[i][0] == tag), None)
            if index is None:
                return
            for _, _, parts in self.stack[index:]:
                if parts is not None:
                    value = "".join(parts).strip()
                    if value:
                        self.blocks.append(value)
            del self.stack[index:]

    parser = Blocks()
    parser.feed(html)
    parser.close()
    return list(dict.fromkeys(parser.blocks))


def normalize_mirror_text(value):
    import unicodedata
    normalized = unicodedata.normalize("NFKC", value).casefold()
    normalized = normalized.translate(str.maketrans({ch: "-" for ch in "‐‑‒–—−"}))
    return re.sub(r"\s+", "", normalized.replace("\u00ad", "").replace("\ufe0f", ""))


def verify_mirror_text(html, extracted):
    """Fail if any semantic article block disappears in the printed PDF."""
    # Chromium emits the running page number at the start of each physical
    # page. Ignore only that footer so a page break inside a block still
    # tests the full, continuous paragraph.
    content = re.sub(r"(^|\f)MIDAS[ \t]*·[ \t]*\d+[ \t]*/[ \t]*\d+[ \t]*\r?\n", r"\1", extracted)
    printed = normalize_mirror_text(content)
    continuous = normalize_mirror_text(re.sub(r"(?<=\w)\u2010\r?\n(?=\w)", "", content))
    expected = mirror_text_blocks(html)
    if not expected:
        raise RuntimeError("Web mirror has no printable article blocks")
    missing = [block for block in expected if normalize_mirror_text(block) not in printed and normalize_mirror_text(block) not in continuous]
    if missing:
        preview = "; ".join(block[:120] for block in missing[:5])
        raise RuntimeError(f"Web mirror PDF is missing {len(missing)} of {len(expected)} article blocks: {preview}")
    return len(expected)


def mirror_web_report(ticker, theses_path, reports_path, provisional_path, financial_path, target):
    """Print and verify the same article used on the public web page."""
    import os
    import shutil
    import subprocess
    import tempfile
    candidates = [os.environ.get("MIDAS_PDF_BROWSER")]
    candidates += [shutil.which(name) for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser")]
    chrome = None
    for candidate in filter(None, candidates):
        try:
            probe = subprocess.run([candidate, "--version"], capture_output=True, timeout=10)
            if probe.returncode == 0:
                chrome = candidate
                break
        except (OSError, subprocess.TimeoutExpired):
            pass
    if not chrome:
        raise RuntimeError("Browser PDF mirror requires a working Chromium/Chrome (or MIDAS_PDF_BROWSER)")
    pdftotext = shutil.which("pdftotext")
    if not pdftotext:
        raise RuntimeError("Browser PDF mirror requires pdftotext to verify complete article content")
    html_content = render_web_report_html(ticker, theses_path, reports_path, provisional_path, financial_path)
    target = Path(target).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="midas-web-print-") as directory:
        work = Path(directory)
        html = work / "report.html"
        html.write_text(html_content, encoding="utf8")
        tmp = work / "report.pdf"
        subprocess.run([chrome, "--headless", "--no-sandbox", "--disable-gpu",
                        "--disable-dev-shm-usage", "--disable-background-networking",
                        "--no-pdf-header-footer", "--print-to-pdf-no-header",
                        "--user-data-dir="+str(work/"profile"), "--print-to-pdf="+str(tmp),
                        html.as_uri()], check=True, capture_output=True, timeout=120)
        if not tmp.is_file() or tmp.stat().st_size < 8000 or not tmp.read_bytes().startswith(b"%PDF"):
            raise RuntimeError("Web mirror PDF is absent or invalid: "+ticker)
        extracted = subprocess.run([pdftotext, "-raw", str(tmp), "-"], check=True,
                                   capture_output=True, timeout=60).stdout.decode("utf8")
        count = verify_mirror_text(html_content, extracted)
        shutil.copyfile(tmp, target)
    print("OK: browser mirror generated from renderThesisReport:", ticker, "-", count, "article blocks verified")


def uses_web_mirror(ticker, report=None):
    """Existing mirrored reports and migrated current-framework reports share the web renderer."""
    return ticker in {"ADBE", "HIMS", "MSFT", "META", "CAT", "PLTR", "SYM", "NAUT"} or (report or {}).get("framework_version") is not None


def main():
    arg=argparse.ArgumentParser()
    arg.add_argument("--theses",required=True)
    arg.add_argument("--reports",required=True)
    arg.add_argument("--provisional",required=True)
    arg.add_argument("--financial")
    arg.add_argument("--output",required=True)
    arg.add_argument("--historical-hims-preview", action="store_true",
                     help="Only for the historical HTML/figure audit preceding the sealed HIMS release")
    arg.add_argument("--only", help="Limit the proof to one named ticker. Private downloads are not generated by Pages.")
    opt=arg.parse_args()
    thesis_catalog=json.loads(Path(opt.theses).read_text("utf8"))
    records,reports=verify(thesis_catalog,json.loads(Path(opt.reports).read_text("utf8")))
    reports.update(verify_provisional(json.loads(Path(opt.provisional).read_text("utf8")),records,reports))
    financial_path = Path(opt.financial) if opt.financial else Path(opt.theses).with_name("financial-sankeys.json")
    financial = {entry["ticker"]:entry for entry in json.loads(financial_path.read_text("utf8"))["companies"]}
    output=Path(opt.output);output.mkdir(parents=True,exist_ok=True)
    if opt.only:
        records=[item for item in records if item["ticker"] == opt.only]
        if len(records)!=1: raise ValueError("Missing or duplicate thesis for requested proof")
    for record in records:
        ticker = record["ticker"]
        if (reports.get(ticker) or {}).get("format") == "epigraph_progress_v1":
            if opt.only: raise ValueError("Web-only research: final PDF not authorized")
            continue
        if ticker == "HIMS" and not opt.historical_hims_preview:
            # HIMS has a separately sealed master, newer than the catalogue snapshot.
            from audit_hims_complete_release import EDITION, verify_pestel
            root = Path(__file__).resolve().parents[1]
            pdf = print_standalone_thesis(root, root / EDITION / "index.html", output / "HIMS.pdf")
            verify_pestel(root, pdf)
        elif uses_web_mirror(ticker, reports.get(ticker)):
            mirror_web_report(ticker,opt.theses,opt.reports,opt.provisional,financial_path,output/(ticker+".pdf"))
        else:
            report_pdf(record,reports.get(ticker),output/(ticker+".pdf"),financial.get(ticker),official_document_groups(thesis_catalog,ticker))
    pdfs=list(output.glob("*.pdf"))
    if {p.stem for p in pdfs}!={r["ticker"] for r in records} or len(pdfs)!=(1 if opt.only else 28):
        raise RuntimeError("Selección de pruebas de impresión incorrecta")
    print("OK:",len(pdfs),"PDFs reproducibles desde el catálogo MIDAS")

if __name__=="__main__":main()

