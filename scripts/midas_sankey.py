"""Common MIDAS Sankey template, derived from the HIMS published graphic language.
Values in millions of the declared currency (USD by default); every ribbon width is linearly proportional.
The visual language is fixed; categories and topology follow each issuer's disclosed economics.
"""
import json
import math
import re
from html import escape, unescape

NAVY='#0B2447'; BLUE='#28558C'; BLUES=('#849BC1','#538CB2','#7AA7BD','#A6B8D0')
GREY='#52677A'; INK='#253B52'; GOLD='#AA8544'
RED='#B42534'; REDFLOW='#D9949C'; GREEN='#167A50'; GREENFLOW='#83BC9C'
KEYS=('business_sankey','business_sankey_detail','income_sankey','income_sankey_annual','income_sankey_nature','income_sankey_nonop')
VERSION='HIMS-SANKEY-2026-12-16.3'

def require(cond,msg):
    if not cond: raise ValueError(msg)
def fmt(number,dec=1):
    return f'{number:,.{dec}f}'.replace(',','|').replace('.',',').replace('|','.')
def pct(n,d):return fmt(100*n/d)+' %'
def close(x,y):return abs(x-y)<0.00001
def valid_rows(rows,total):
    require(rows and all(isinstance(r[0],str) and math.isfinite(r[1]) and r[1]>=0 for r in rows),'Partidas no válidas')
    require(total>0 and close(sum(r[1] for r in rows),total),'Flujo sin conciliar')
def txt(x,y,s,size=19,weight=400,color=INK,anchor='start'):
    return f'<text x="{x:.3f}" y="{y:.3f}" font-size="{size}" font-weight="{weight}" fill="{color}" text-anchor="{anchor}">{escape(str(s))}</text>'
def rect(x,y,w,h,fill,rx=1):
    return f'<rect x="{x:.5f}" y="{y:.5f}" width="{w:.5f}" height="{h:.5f}" rx="{rx}" fill="{fill}"/>'
def line(x,y,x2,y2,c=GREY,dash=False):
    return f'<path d="M{x:.5f} {y:.5f}L{x2:.5f} {y2:.5f}" stroke="{c}" stroke-width="1.5"'+(' stroke-dasharray="4 4"' if dash else '')+'/>'
def currency(spec):
    unit=spec.get('currency','USD')
    require(unit in ('USD','JPY','EUR'),'Divisa de flujos no admitida')
    return unit

def ribbon(x1,y1,x2,y2,amount,scale,color,label,unit):
    h=amount*scale
    if not h:return ''
    m=(x1+x2)/2
    return (f'<path data-amount-m{unit.lower()}="{amount}" data-scale="{scale:.12f}" data-thickness="{h:.6f}" '
            f'd="M{x1:.6f} {y1:.6f} C{m:.6f} {y1:.6f},{m:.6f} {y2:.6f},{x2:.6f} {y2:.6f} '
            f'L{x2:.6f} {y2+h:.6f} C{m:.6f} {y2+h:.6f},{m:.6f} {y1+h:.6f},{x1:.6f} {y1+h:.6f} Z" '
            f'fill="{color}" fill-opacity=".66"><title>{escape(label)} · {fmt(amount)} M {unit}</title></path>')
def label(x,y,name,amount,total,anchor='start',yoy=None,color=NAVY):
    s=txt(x,y,name,19,700,color,anchor)+txt(x,y+24,fmt(amount)+' · '+pct(amount,total),19,700,color,anchor)
    if yoy is not None:s+=txt(x,y+47,('+' if yoy>0 else '')+fmt(yoy)+' % interanual',17,400,GREY,anchor)
    return s
def header(title,sub):
    return txt(24,43,title,35,700,NAVY)+txt(26,74,sub,18,400,GREY)+line(24,91,1176,91,GOLD)
def source(y,text):
    return line(24,y-25,1176,y-25,'#D8E1EA')+txt(24,y,text,17,400,GREY)
def wrap(spec,body,height):
    encoded=escape(json.dumps(spec,ensure_ascii=False,separators=(',',':'),sort_keys=True),quote=True)
    label=escape(spec['title'],quote=True)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{height}" viewBox="0 0 1200 {height}" role="img" aria-label="{label}" font-family="Arial, Helvetica, sans-serif" data-midas-sankey="{VERSION}" data-sankey-spec="{encoded}">'
            f'<title>{label}</title>'+rect(0,0,1200,height,'#FFFFFF',0)+header(spec['title'],spec['subtitle'])+body+
            source(height-18,spec['source'])+f'<text data-midas-mark="panel" x="684" y="{height*.49:.2f}" text-anchor="middle" transform="rotate(-16 684 {height*.49:.2f})" style="fill:#173f60;opacity:.145;pointer-events:none;font:700 46.8px Arial,sans-serif">@IdeaLabES</text></svg>')
def band(rows,total,y,caption,reverse=False,span=140,min_gap=54,*,unit):
    """HIMS left/right ribbons with a common central total. Equal widths at both ends.
    Separate scales for separately labelled dimensions and periods."""
    valid_rows(rows,total)
    scale=span/total
    h=span+min_gap*(len(rows)-1)
    start=y+52;cursor=start
    left=300 if not reverse else 355
    right=770 if not reverse else 710
    path=[];labels=[];bars=[]
    off=start
    for i,(name,val,*tail) in enumerate(rows):
        yy=off+val*scale/2-13
        col=BLUES[i%len(BLUES)] if not reverse else REDFLOW
        if not reverse:
            path.append(ribbon(left,off,right,cursor,val,scale,col,name,unit))
            bars.append(rect(left-18,off,18,val*scale,BLUE if i%2==0 else BLUES[1]))
            labels.append(label(left-28,yy,name,val,total,'end',tail[0] if tail else None))
        else:
            path.append(ribbon(left+18,cursor,right,off,val,scale,col,name,unit))
            bars.append(rect(right,off,18,val*scale,RED))
            labels.append(label(right+31,yy,name,val,total,'start'))
        cursor+=val*scale
        off+=val*scale+min_gap
    cx=right if not reverse else left
    textx=cx+36 if not reverse else cx-17
    anchor='start' if not reverse else 'end'
    bars.append(rect(cx,start,18,span,NAVY))
    labels.append(txt(textx,start+span/2-8,'Total',21,700,NAVY,anchor)+txt(textx,start+span/2+21,fmt(total)+' M '+unit,20,700,NAVY,anchor))
    return txt(24,y+18,caption,21,700,NAVY)+''.join(path+bars+labels),start+h+50

def business(spec):
    boxes=spec['activity'];require(len(boxes)==4,'cuatro etapas cualitativas')
    s=txt(24,125,'CÓMO SE GENERAN LOS INGRESOS',17,700,GREY)
    for i,(title,lines) in enumerate(boxes):
        x=24+i*293
        s+=rect(x,147,273,188,'#F1F5F9',10)+rect(x,147,273,6,BLUE,2)+txt(x+15,182,title,21,700,NAVY)
        for j,t in enumerate(lines):s+=txt(x+15,215+29*j,t,18)
        if i<3:s+=f'<path d="M{x+275} 241h16l-6 -6m6 6l-6 6" fill="none" stroke="{GOLD}" stroke-width="2"/>'
    s+=txt(24,363,spec.get('note','Conexiones cualitativas: no representan importes ni número de clientes.'),17,400,GREY)
    b,end=band(spec['segments'],spec['total'],393,'DE DÓNDE PROCEDEN LOS INGRESOS PUBLICADOS',unit=currency(spec))
    return wrap(spec,s+b,end+50)

def detail(spec):
    s='';y=108
    for dimension in spec['dimensions']:
        b,y=band(dimension['rows'],spec['total'],y,dimension['label'],span=146,min_gap=57,unit=currency(spec))
        s+=b+line(24,y-8,1176,y-8,'#D8E1EA')
    s+=txt(24,y+17,spec.get('note','Los desgloses son vistas alternativas de los mismos ingresos; no se suman.'),17,400,GREY)
    y+=35
    if spec.get('commercial'):
        s+=txt(24,y+20,'EVIDENCIA COMERCIAL PUBLICADA',17,700,GREY)
        for i,(name,amount) in enumerate(spec['commercial']):
            x=24+i*292
            s+=rect(x,y+36,273,78,'#F1F5F9',8)+txt(x+12,y+62,name,18,700,NAVY)+txt(x+12,y+90,amount,21,700,INK)
        y+=122
    return wrap(spec,s,y+50)

def waterfall(period,y,heading):
    rows=period['bridge']; state=0; positions=[]
    require(rows[0][2]=='total' and rows[-1][2]=='total','puente sin subtotales')
    for i,(name,v,kind) in enumerate(rows):
        require(math.isfinite(v),'importe puente')
        if kind=='total':
            if i:require(close(v,state),'puente EBIT/neto descuadrado')
            state=v;positions.append((0,v,v))
        else:
            require(kind=='delta','signo puente')
            positions.append((state,state+v,v));state+=v
    hi=max([0]+[max(a,b) for a,b,_ in positions]);lo=min([0]+[min(a,b) for a,b,_ in positions])
    sc=152/max(1e-8,hi-lo);base=y+78+hi*sc
    s=txt(24,y+20,heading,22,700,NAVY)+txt(1176,y+20,'Margen neto '+pct(rows[-1][1],period['total']),19,400,GREY,'end')
    s+=line(40,base,1160,base,GREY,True)
    step=1120/len(rows);bw=min(110,step*.60)
    for i,((name,v,kind),(a,b,value)) in enumerate(zip(rows,positions)):
        x=40+step*(i+.5)-bw/2;top=base-max(a,b)*sc
        s+=rect(x,top,bw,abs(b-a)*sc,GREEN if v>=0 else RED)
        if i<len(rows)-1:s+=line(x+bw,base-b*sc,x+step,base-b*sc,GREY,True)
        s+=txt(x+bw/2,y+265,('+' if kind=='delta' and v>0 else '')+fmt(v),23,700,GREEN if v>=0 else RED,'middle')
        for j,word in enumerate(name.split('|')):s+=txt(x+bw/2,y+291+22*j,word,18,400,INK,'middle')
    return s,y+338

def income_signed(spec):
    p=spec['period'];total=p['total']; gross=p['gross'];cogs=p['cogs'];ebit=p['ebit']
    valid_rows(p['origins'],total);opex=sum(row[1] for row in p['expenses'])
    require(close(total,cogs+gross) and close(gross,opex+ebit),'Cuenta de resultados descuadrada')
    require(cogs>=0 and gross>=0 and all(r[1]>=0 for r in p['expenses']),'partidas funcionales negativas')
    scale=270/total; top=158; path=[];bars=[];labels=[]
    # Origin → consolidated sales → gross and cost of revenue → operating costs and EBIT → functional expenses.
    cur=top
    for i,(n,v,*tail) in enumerate(p['origins']):
        yy=cur+i*47
        path.append(ribbon(222,yy,352,cur,v,scale,BLUES[i%4],n,currency(spec)))
        bars.append(rect(204,yy,18,v*scale,BLUE))
        labels.append(label(193,yy+v*scale/2-20,n,v,total,'end',tail[0] if tail else None))
        cur+=v*scale
    bars.append(rect(352,top,18,270,NAVY));labels.append(txt(361,128,'Ingresos',21,700,NAVY,'middle')+txt(361,149,fmt(total),19,700,NAVY,'middle'))
    gY=177;cY=445;opY=170;eY=375
    path.extend([ribbon(370,top,535,gY,gross,scale,GREENFLOW,'Beneficio bruto',currency(spec)),ribbon(370,top+gross*scale,535,cY,cogs,scale,REDFLOW,'Coste de ventas',currency(spec))])
    bars.extend([rect(535,gY,18,gross*scale,GREEN),rect(535,cY,18,cogs*scale,RED)])
    labels.extend([label(544,132,'Beneficio bruto',gross,total,'middle'),label(544,cY+cogs*scale+25,'Coste de ventas',cogs,total,'middle')])
    applied=min(gross,opex)
    path.append(ribbon(553,gY,746,opY,applied,scale,REDFLOW,'Gastos operativos',currency(spec)))
    if ebit>=0:
        path.append(ribbon(553,gY+opex*scale,746,eY,ebit,scale,GREENFLOW,'Beneficio operativo',currency(spec)))
        bars.append(rect(746,eY,18,ebit*scale,GREEN))
        labels.append(label(755,eY+ebit*scale+26,'Beneficio operativo',ebit,total,'middle',color=GREEN))
    else:
        defY=gY+gross*scale+26
        path.append(ribbon(553,defY,746,opY+gross*scale,-ebit,scale,REDFLOW,'Exceso contable de gastos (no financiación)',currency(spec)))
        bars.append(rect(535,defY,18,-ebit*scale,RED))
        labels.append(label(544,defY-32,'Exceso de gastos',ebit,total,'middle',color=RED))
    bars.append(rect(746,opY,18,opex*scale,RED));labels.append(label(755,125,'Gastos operativos',opex,total,'middle'))
    cur=opY;off=opY
    for n,v in p['expenses']:
        path.append(ribbon(764,cur,945,off,v,scale,REDFLOW,n,currency(spec)))
        bars.append(rect(945,off,18,v*scale,RED));labels.append(label(977,off+v*scale/2-12,n,v,total,color=RED))
        cur+=v*scale;off+=v*scale+56
    bottom=max(cY+cogs*scale+65,eY+max(0,ebit)*scale+68,off+10)
    s=txt(24,125,'ORIGEN DE INGRESOS',17,700,GREY)+txt(945,125,'GASTOS FUNCIONALES',17,700,GREY)+''.join(path+bars+labels)
    s+=line(24,bottom,1176,bottom,'#D8E1EA')
    w,end=waterfall(p,bottom+16,'DEL EBIT AL RESULTADO NETO · PUENTE FIRMADO')
    return wrap(spec,s+w,end+44)

def income(spec):
    """Use the richest reconciled economic origins, not another issuer's categories.
    A single linear scale from revenue through net income when signs permit.
    Negative subtotals or tax credits use a separately labelled signed reconciliation.
    """
    p=spec['period'];total=p['total'];gross=p['gross'];cogs=p['cogs'];ebit=p['ebit']
    valid_rows(p['origins'],total)
    require(p.get('basis') and p.get('basis_reason'),'documentar el origen elegido y su cobertura')
    expenses=p['expenses'];opex=sum(r[1] for r in expenses)
    require(close(total,cogs+gross) and close(gross,opex+ebit),'Cuenta de resultados descuadrada')
    require(all(v>=0 for _,v in expenses) and cogs>=0,'Gasto operativo negativo')
    bridge=p['bridge']
    waterfall(p,0,p['label']) # check signed reconciliation
    require(len(bridge)==5 and [r[2] for r in bridge]==['total','delta','total','delta','total']
            and close(bridge[0][1],ebit),'Conciliación EBIT a neto no válida')
    other,pretax,tax,net=(bridge[i][1] for i in range(1,5))
    if gross < 0:
        # A negative gross result cannot be represented by a positive ribbon.
        # Keep the economic mix on its own scale and preserve every signed subtotal.
        parts = [('Ingresos',total,'total'),('Directos',-cogs,'delta'),('Bruto',gross,'total')]
        parts.extend((name,-amount,'delta') for name,amount in expenses)
        parts.extend(bridge)
        head,end=band(p['origins'],total,114,'INGRESOS Y AYUDAS',span=110,unit=currency(spec))
        detail,end=waterfall(dict(p,bridge=parts),end,'COSTES Y RESULTADOS CON SIGNO')
        return wrap(spec,head+detail,end+48)
    if min(gross,ebit,pretax,net,-tax)<0:
        return income_signed(spec)
    scale=270/total
    height=max(770,230+len(p['origins'])*67,480+len(expenses)*75)
    x=[230,366,525,687,849,1000];w=16
    # Node coordinates and links. The small non-operating flow is never inflated.
    origin_y=[];center=168;last=0
    # Reserve the header and the two lines under the positive other-income node.
    # Previously archived specs keep their original coordinates and text.
    functional = p.get("layout") == "functional-2026-12-30"
    if functional:
        center=max(center,148+p['origins'][0][1]*scale/2)
    for i,(name,v,*rest) in enumerate(p['origins']):
        h=v*scale
        if i:center+=max(66,(last+h)/2+20)
        origin_y.append(center-h/2);last=h
    revY=266;gY=190;ebitY=155;preY=155;netY=142
    cY=height-160;opexY=435;taxY=max(345,netY+net*scale+54)
    if functional and other >= 0:
        opexY=max(opexY, max(ebitY+ebit*scale+42,335)+other*scale+109)
    links=[];bars=[];labels=[]
    def flow(a,ay,b,by,v,col,label):
        links.append(ribbon(a+w,ay,b,by,v,scale,col,label,currency(spec)))
    def node(a,y,v,col):
        if v>0:bars.append(rect(a,y,w,v*scale,col))
    def two(a,y,name,v,col=NAVY,anchor='middle',signed=False):
        labels.extend([txt(a,y,name,18,700,col,anchor),
                       txt(a,y+21,('+' if signed and v>0 else '')+fmt(v,0)+' · '+(fmt(100*v/total,2)+' %' if 0<abs(v/total)<.001 else pct(v,total)),17,700,col,anchor)])
    cur=revY
    for i,((n,v,*tail),y) in enumerate(zip(p['origins'],origin_y)):
        flow(x[0],y,x[1],cur,v,BLUES[i%len(BLUES)],n)
        node(x[0],y,v,BLUE)
        cy=y+v*scale/2
        # Company-specific product names and the most granular verified figures.
        words=n.split();lines=['']
        for word in words:
            if len(lines[-1]+' '+word)>24 and lines[-1]:lines.append(word)
            else:lines[-1]=(lines[-1]+' '+word).strip()
        for j,l in enumerate(lines):labels.append(txt(x[0]-12,cy-19-19*(len(lines)-1-j),l,17,700,NAVY,'end'))
        labels.append(txt(x[0]-12,cy+1,fmt(v,0)+' · '+pct(v,total),17,700,NAVY,'end'))
        if tail:labels.append(txt(x[0]-12,cy+22,('+' if tail[0]>0 else '')+fmt(tail[0])+' % interanual',15,400,GREY,'end'))
        cur+=v*scale
    node(x[1],revY,total,NAVY)
    two(x[1]+w/2,revY-32,'Ingresos',total)
    flow(x[1],revY,x[2],gY,gross,GREENFLOW,'Beneficio bruto')
    flow(x[1],revY+gross*scale,x[2],cY,cogs,REDFLOW,'Coste de ventas')
    node(x[2],gY,gross,GREEN);node(x[2],cY,cogs,RED)
    two(x[2]+w/2,gY-32,'Beneficio bruto',gross,GREEN)
    two(x[2]+w/2,cY+cogs*scale+25,'Coste de ventas',-cogs,RED)
    flow(x[2],gY,x[3],ebitY,ebit,GREENFLOW,'Beneficio operativo')
    flow(x[2],gY+ebit*scale,x[3],opexY,opex,REDFLOW,'Gastos operativos')
    node(x[3],ebitY,ebit,GREEN);node(x[3],opexY,opex,RED)
    two(x[3]+w/2,ebitY-32,'EBIT funcional' if functional else 'EBIT',ebit,GREEN)
    two(x[3]+w/2,opexY-32,'Gastos operativos',-opex,RED)
    if other>=0:
        flow(x[3],ebitY,x[4],preY,ebit,GREENFLOW,'EBIT')
        otherY=max(ebitY+ebit*scale+42,335)
        flow(x[3],otherY,x[4],preY+ebit*scale,other,GREENFLOW,'Otros resultados netos')
        node(x[3],otherY,other,GREEN)
        two(x[3]+w/2,otherY+other*scale+22,'Otros resultados',other,GREEN,signed=True)
    else:
        flow(x[3],ebitY,x[4],preY,pretax,GREENFLOW,'Resultado antes de impuestos')
        otherY=max(ebitY+ebit*scale+42,335)
        flow(x[3],ebitY+pretax*scale,x[4],otherY,-other,REDFLOW,'Pérdida no operativa')
        node(x[4],otherY,-other,RED)
        two(x[4]+w/2,otherY+(-other)*scale+22,'Otros resultados',other,RED)
    node(x[4],preY,pretax,GREEN);two(x[4]+w/2,preY-32,'Antes de impuestos',pretax,GREEN)
    flow(x[4],preY,x[5],netY,net,GREENFLOW,'Beneficio neto')
    flow(x[4],preY+net*scale,x[5],taxY,-tax,REDFLOW,'Impuestos')
    node(x[5],netY,net,GREEN);node(x[5],taxY,-tax,RED)
    two(x[5]+w+12,netY+net*scale/2-9,'Beneficio neto',net,GREEN,'start')
    two(x[5]+w+12,taxY-tax*scale/2-9,'Impuestos',tax,RED,'start')
    off=435;cur=opexY
    for n,v in expenses:
        flow(x[3],cur,x[5],off,v,REDFLOW,n)
        node(x[5],off,v,RED);two(x[5]+w+12,off+v*scale/2-8,n,-v,RED,'start')
        cur+=v*scale;off+=max(74,v*scale+27)
    # Calculate space from all endpoints; use actual proportional bands and labels.
    height=max(height,int(origin_y[-1]+p['origins'][-1][1]*scale+100),int(cY+cogs*scale+110),int(off+50))
    body=txt(24,125,'ORIGEN DE INGRESOS',17,700,GREY)+''.join(links+bars+labels)
    return wrap(spec,body,height)

def nature(spec):
    s='';y=112
    for p in spec['periods']:
        b,y=band(p['rows'],p['costs'],y,p['label']+' · '+pct(p['costs'],p['total'])+' de ingresos',True,span=145,min_gap=51,unit=currency(spec))
        s+=b+line(24,y-8,1176,y-8,'#D8E1EA')
    s+=txt(24,y+20,spec.get('note','Desglose alternativo del coste total, no adicional. Otros = residual; D&A estimada.'),17,400,GREY)
    return wrap(spec,s,y+66)

def nonop(spec):
    s='';y=110
    for p in spec['periods']:
        b,y=waterfall(p,y,p['label']);s+=b
    return wrap(spec,s,y+40)

def render(spec):
    key=spec['key'];require(key in KEYS,'familia no admitida')
    return (business if key==KEYS[0] else detail if key==KEYS[1] else income if key in KEYS[2:4] else nature if key==KEYS[4] else nonop)(spec)

def verify(source):
    """Reject custom or truncated Sankeys even when position, watermark and hashes match.
    Compare the actual SVG (including scales, labels, paths, palette) to deterministic output."""
    blocks=re.findall(r'(<figure\b[^>]*data-mc-key="chart:([^"]+)"[^>]*>.*?</figure>)',source,re.S)
    found={}
    for fig,key in blocks:
        if key not in KEYS:continue
        require(key not in found,'Sankey duplicado')
        items=re.findall(r'<svg\b.*?</svg>',fig,re.S)
        require(len(items)==1,'falta panel común '+key)
        svg=items[0]
        m=re.search(r'data-sankey-spec="([^"]+)"',svg)
        require(m is not None,'Sankey no generado por plantilla HIMS '+key)
        spec=json.loads(unescape(m[1]))
        require(spec['key']==key and render(spec)==svg,'Sankey distinto del renderer común '+key)
        found[key]=spec
    require(set(found)==set(KEYS),'seis paneles Sankey obligatorios')
    return found
