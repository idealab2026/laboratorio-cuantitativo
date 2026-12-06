import {renderThesisDocumentArchive} from "./public-theses.mjs?v=4b723e9113be";
import {renderCanonicalSource,renderExplanatoryCharts,renderFocusList} from "./thesis-insights.mjs?v=7184e91073c5";
import {renderFinancialSankey} from "./financial-sankey.mjs?v=8703c77268d8";
/* IDEA LAB / MIDAS — one editorial renderer for every public investment thesis.
   Immutable source: data/public-theses.json. Canonical prose is only shown when
   data/thesis-reports.json passed its public redaction/approval contract. */
const h=x=>String(x??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const valid=x=>typeof x==="number"&&Number.isFinite(x);
const fmt=(n,d=2)=>valid(n)?new Intl.NumberFormat("es-ES",{minimumFractionDigits:d,maximumFractionDigits:d}).format(n):"N/D";
const money=(n,c)=>valid(n)?fmt(n,c==="JPY"?0:2)+" "+h(c||"USD"):"N/D";
const pct=n=>valid(n)?(n>0?"+":"")+fmt(n)+" %":"N/D";
const tickerPattern=/^[A-Z0-9]{1,8}(?:\.[A-Z]{1,3})?$/;
const SECTIONS=[["summary","Resumen"],["business","Negocio y ventajas competitivas"],["financial","Mapa financiero oficial · Sankey"],["drivers","Hipótesis y catalizadores"],["valuation","Valoración y escenarios"],["risks","Riesgos e invalidación"],["monitoring","Seguimiento documental"],["conclusion","Conclusión de inversión"],["original","Investigación íntegra"]];
const sec=(id,title,body)=>'<section class="thesis-report-section" id="report-'+id+'"><h2>'+h(title)+'</h2>'+body+'</section>';
function paragraphs(value){
 const text=String(value??"").trim();
 if(!text)return '<p class="thesis-report-muted">Aún no documentado en el expediente publicado.</p>';
 return text.split(/\n\s*\n/).filter(Boolean).map(p=>'<p>'+h(p).replace(/\n/g,'<span class="thesis-line-break"></span>')+'</p>').join("");
}
const reportCopy=value=>'<div class="thesis-report-copy">'+paragraphs(value)+'</div>';
function sourceBody(source,record,provisional=false){const html=renderCanonicalSource(source,record);return provisional?html.replace("Texto canónico editado para lectura en la web","Texto provisional editado para lectura en la web"):html;}
function stat(title,value,detail){
 return '<div class="thesis-stat"><span>'+h(title)+'</span><strong>'+value+'</strong>'+(detail?'<small>'+h(detail)+'</small>':'')+'</div>';
}
function scenarioPlot(record){
 const points=[["Bajista",record.bearTarget,record.bearCagr,"#a35a69"],["Central",record.baseTarget,record.baseCagr,"#183c67"],["Alcista",record.bullTarget,record.bullCagr,"#2b887e"]];
 const amounts=points.filter(p=>valid(p[1])&&p[1]>=0).map(p=>p[1]);
 if(!amounts.length)return '<p class="thesis-report-muted">No existen objetivos verificables.</p>';
 const max=Math.max(...amounts,valid(record.referencePrice)?record.referencePrice:0,1)*1.13;
 const origin=120,width=680;
 let out='<svg class="thesis-scenarios-chart" viewBox="0 0 990 295" role="img" aria-label="Comparación de escenarios de precio objetivo y CAGR en cinco años">';
 points.forEach(([name,price,cagr,color],index)=>{
  const y=30+index*78;
  out+='<text x="12" y="'+(y+22)+'" class="chart-label">'+name+'</text>';
  if(valid(price)&&price>=0){
   const length=Math.max(2,Math.round(price/max*width));
   out+='<rect x="'+origin+'" y="'+y+'" width="'+length+'" height="28" rx="5" fill="'+color+'"></rect>';
   out+='<text class="chart-value" x="'+Math.min(origin+length+9,820)+'" y="'+(y+21)+'">'+h(fmt(price,record.currency==="JPY"?0:2))+' · '+h(pct(cagr))+'</text>';
  }else out+='<text class="chart-value" x="'+origin+'" y="'+(y+22)+'">N/D</text>';
 });
 if(valid(record.referencePrice)&&record.referencePrice>=0){
  const x=origin+Math.round(record.referencePrice/max*width);
  out+='<line x1="'+x+'" x2="'+x+'" y1="16" y2="253" stroke="#bd9146" stroke-dasharray="6 5" stroke-width="2"></line>';
  out+='<text class="chart-reference" x="'+Math.min(x+6,550)+'" y="278">Referencia histórica: '+h(money(record.referencePrice,record.currency))+'</text>';
 }
 return out+'</svg>';
}
function entries(record){
 if(!valid(record.baseTarget))return '<p class="thesis-report-muted">Sin objetivo central publicado.</p>';
 const rates=[.10,.12,.15,.20];
 return '<table class="thesis-report-table"><thead><tr><th>Rentabilidad anual</th><th>Precio máximo teórico</th><th>Naturaleza</th></tr></thead><tbody>'+
 rates.map(r=>{
 const fromRecord=r===.15&&valid(record.priceFor15);
 const value=fromRecord?record.priceFor15:record.baseTarget/Math.pow(1+r,5);
 return '<tr><td>'+fmt(r*100,0)+' %</td><td>'+money(value,record.currency)+'</td><td>'+(fromRecord?'Umbral documentado':'Derivado matemático; no estimación aprobada')+'</td></tr>';
 }).join("")+'</tbody></table>';
}
export function verifyFullReports(doc,allowed){
 if(!doc||doc.schema!=="midas_canonical_web_reports_v1"||!Array.isArray(doc.reports)||doc.reports.length>25)throw Error("Catálogo de informes íntegros inválido");
 const out=new Map();
 for(const r of doc.reports){
  if(!r||!tickerPattern.test(r.ticker||"")||out.has(r.ticker)||!allowed.has(r.ticker)||r.publication_gate!=="approved"||
     typeof r.source_text!=="string"||r.source_text.length<500||r.source_text.length>180000||
     /https?:\/\/|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|\bpersonal_[a-z0-9_]+/i.test(r.source_text))throw Error("Informe no aprobado o no redactado: "+(r?.ticker||"?"));
  out.set(r.ticker,r);
 }
 return out;
}
export function verifyProvisionalReports(doc,records,canonical){
 if(!doc||doc.schema!=="midas_provisional_web_reports_v1"||!Array.isArray(doc.reports)||doc.reports.length>25)throw Error("Catálogo provisional inválido");
 const out=new Map(),rows=new Map(records.map(r=>[r.ticker,r]));
 for(const r of doc.reports){
  const row=rows.get(r?.ticker),fields=["bearTarget","baseTarget","bullTarget","bearCagr","baseCagr","bullCagr","priceFor15"];
  if(!row||out.has(r.ticker)||canonical.has(r.ticker)||r.publication_gate!=="pending"||r.gate_status!=="2/5"||!row.thesisStatus.includes("PROVISIONAL")||fields.some(k=>row[k]!==null)||typeof r.source_text!=="string"||r.source_text.length<500||r.source_text.length>20000||/https?:\/\/|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|\bpersonal_[a-z0-9_]+/i.test(JSON.stringify(r)))throw Error("Informe provisional inseguro: "+(r?.ticker||"?"));
  out.set(r.ticker,r);
 }
 return out;
}
function formatDate(value){
 if(!value)return "";
 return /^\d{4}-\d{2}-\d{2}$/.test(value)?value.split("-").reverse().join("/"):value;
}
function documentDate(label,date){
 return date?' · '+label+' <time datetime="'+h(date)+'">'+h(formatDate(date))+'</time>':"";
}
function scenarioRows(record){
 const rows=[["Bajista",record.bearTarget,record.bearCagr],["Central",record.baseTarget,record.baseCagr],["Alcista",record.bullTarget,record.bullCagr]];
 return rows.some(([,target])=>valid(target))?rows:rows.filter(([,target,rate])=>valid(target)||valid(rate));
}
function valuationBody(record,editorial){
 const cases=scenarioRows(record);
 const hasTargets=cases.some(([,target])=>valid(target));
 const implied=record.targetBasis==="implied_from_cagr";
 const explanation=editorial?.valuation?reportCopy(editorial.valuation):"";
 if(!cases.length)return explanation+'<p class="thesis-report-muted">El expediente público carece de precios objetivo y tasas anuales acreditadas para 2031.</p>';
 const table='<table class="thesis-report-table"><thead><tr><th scope="col">Escenario</th>'+
  (hasTargets?'<th scope="col">'+(implied?'Precio implícito':'Objetivo')+' por acción · ejercicio 2031</th>':'')+
  '<th scope="col">Tasa anual del escenario</th></tr></thead><tbody>'+
  cases.map(([name,target,rate])=>'<tr><th scope="row">'+name+'</th>'+
   (hasTargets?'<td>'+money(target,record.currency)+'</td>':'')+'<td>'+pct(rate)+'</td></tr>').join("")+'</tbody></table>';
 if(!hasTargets)return explanation+'<h3>Tasas recuperadas del estudio histórico</h3>'+table;
 return explanation+'<p>La tasa anual compuesta (CAGR) expresa el cambio del precio como un ritmo anual equivalente entre la referencia histórica y el objetivo. Los escenarios representan hipótesis del estudio.</p>'+
  '<h3>'+(implied?'Precios implícitos para 2031':'Comparación de objetivos a 2031')+'</h3>'+
  '<div class="thesis-report-scenario-grid">'+table+'<div class="thesis-report-chartbox" tabindex="0" role="region" aria-label="Gráfico de precios objetivo">'+scenarioPlot(record)+'</div></div>'+
  (cases.every(([,target])=>valid(target))?'<h3>Lectura visual de la valoración</h3>'+renderExplanatoryCharts(record):"")+
  (valid(record.baseTarget)?'<h3>Umbrales de entrada a cinco años</h3>'+entries(record)+
   '<p class="thesis-report-muted">El umbral indica qué precio de partida daría la tasa anual indicada si se alcanza el objetivo central. El umbral del 15 % procede del expediente cuando está documentado. Los demás son cálculos ilustrativos.</p>':'');
}
function editorialList(items,source,title){
 return items?'<ul class="thesis-editorial-list">'+items.map(item=>'<li>'+h(item)+'</li>').join("")+'</ul>':renderFocusList(source,title);
}
export function renderThesisReport(record,full=null,financial=null,financialPeriod=null,officialDocuments=[]){
 if(!record||!tickerPattern.test(record.ticker||""))return '<p class="thesis-report-muted">No existe informe para el ticker solicitado.</p>';
 const approved=full?.publication_gate==="approved"&&typeof full?.source_text==="string"&&full.source_text.length>500;
 const provisional=full?.publication_gate==="pending"&&full?.gate_status==="2/5"&&typeof full?.source_text==="string";
 const editorial=record.editorial;
 const status=approved?"INFORME EJECUTIVO · EDICIÓN WEB ÍNTEGRA":provisional?"INFORME PROVISIONAL · 2/5 VALIDACIONES CON RESERVAS":editorial?"FICHA DOCUMENTAL · ESTUDIO HISTÓRICO":"FICHA DOCUMENTAL · INVESTIGACIÓN ABIERTA";
 const origLabel=approved?"Investigación íntegra":provisional?"Investigación provisional":"Estado de documentación";
 const nav=SECTIONS.map(([id,name])=>{
  const label=id==="original"?origLabel:id==="financial"&&!financial?.periods?.length?"Lectura financiera":name;
  return '<a href="#report-'+id+'">'+h(label)+'</a>';
 }).join("");
 const studyDate=record.studyDate;
 const dates=studyDate?'Fecha de realización: <time datetime="'+h(studyDate)+'">'+h(formatDate(studyDate))+'</time>':"Fecha de realización no documentada";
 const cover='<header class="thesis-report-cover"><div class="thesis-report-topline"><span class="thesis-report-brand">IDEA LAB / MIDAS</span><div class="thesis-report-actions"><a class="thesis-report-back" href="./index.html?view=theses">← Seguimiento</a><a class="thesis-report-pdf" href="./reports/'+encodeURIComponent(record.ticker)+'.pdf" target="_blank" rel="noopener noreferrer">Ver PDF ↗</a></div></div>'+
 '<p class="thesis-report-kicker">'+h([record.market,record.theme].filter(Boolean).join(" · "))+'</p>'+
 '<h1>'+h(record.company||record.ticker)+' <em>'+h(record.ticker)+'</em></h1>'+
 '<p class="thesis-report-subhead">'+dates+'</p></header>';
 const metrics=[
  [full?.verdict,"Dictamen",h(full?.verdict)],
  [valid(record.referencePrice),"Precio de referencia",money(record.referencePrice,record.currency),formatDate(record.referenceDate||record.priceDate)],
  [valid(record.baseTarget),record.targetBasis==="implied_from_cagr"?"Precio central implícito · ejercicio 2031":"Objetivo central · ejercicio 2031",money(record.baseTarget,record.currency)],
  [valid(record.baseTarget)&&valid(record.baseCagr),"Tasa anual central",pct(record.baseCagr)],
  [valid(record.priceFor15),"Entrada teórica para 15 % anual",money(record.priceFor15,record.currency)]
 ].filter(([available])=>available).map(([,label,value,detail])=>stat(label,value,detail)).join("");
 const summaryText=editorial?.opening||record.summary||record.businessActivity;
 const snapshot='<div class="thesis-report-lead">'+paragraphs(summaryText)+'</div>'+
  (metrics?'<div class="thesis-report-kpis">'+metrics+'</div>':'');
 const monitoring=(editorial?.monitoring?reportCopy(editorial.monitoring):paragraphs(record.earningsRecord||"Resultados pendientes"))+
  (editorial?.monitoring&&record.earningsRecord?'<p class="thesis-report-muted">Registro del expediente · '+h(record.earningsRecord)+'</p>':'')+
  '<p class="thesis-report-muted">Estado documental · '+h([status,full?.version].filter(Boolean).join(" · "))+'</p>';
 const original=approved||provisional?'<details class="thesis-report-source-toggle"><summary>'+h(approved?"Leer informe original completo":"Leer informe provisional")+'</summary>'+
  '<p class="thesis-source-intro">'+(approved?'Texto del expediente canónico con sus supuestos, tablas y reservas.':'Informe con dos de cinco validaciones ratificadas con reservas. La valoración sigue pendiente.')+'</p>'+
  sourceBody(full.source_text.replace(/Resumen para el comité/gi,"Resumen"),record,provisional)+'</details>':
  '<p class="thesis-report-muted">El informe íntegro no está disponible en la edición pública. La ficha recoge la evidencia publicada y las preguntas que siguen abiertas.</p>';
 const conclusion=editorial?.conclusion?'<div class="thesis-report-decision">'+reportCopy(editorial.conclusion)+'</div>':
  '<p>La investigación sigue abierta. El archivo público no aporta una conclusión definitiva para este emisor.</p>'+
  '<p class="thesis-report-muted">Estado registrado · '+h(record.thesisStatus||"Pendiente")+'</p>';
 const businessText=[record.businessActivity!==summaryText?record.businessActivity:null,editorial?.business].filter(Boolean).join("\n\n");
 return '<article class="thesis-report" data-thesis="'+h(record.ticker)+'">'+cover+renderThesisDocumentArchive(record.ticker,officialDocuments)+'<nav class="thesis-report-nav" aria-label="Apartados del informe">'+nav+'</nav>'+
 sec("summary","Resumen",snapshot)+
 sec("business","Negocio y ventajas competitivas",businessText?reportCopy(businessText):'<p class="thesis-report-muted">El desarrollo del negocio y su posición competitiva sigue pendiente en el expediente público.</p>')+
 sec("financial",financial?.periods?.length?"Mapa financiero oficial · Sankey":"Lectura financiera",(editorial?.financial?reportCopy(editorial.financial):"")+
  renderFinancialSankey(financial,financialPeriod))+
 sec("drivers","Hipótesis y catalizadores",editorialList(editorial?.drivers,full?.drivers||record.drivers,"Catalizadores documentados"))+
 sec("valuation","Valoración y escenarios",valuationBody(record,editorial))+
 sec("risks","Riesgos e invalidación",editorialList(editorial?.risks,full?.risks||record.risks,"Riesgos documentados"))+
 sec("monitoring","Seguimiento documental",monitoring)+
 sec("conclusion","Conclusión de inversión",conclusion)+
 sec("original",origLabel,original)+
 '<footer class="thesis-report-footer">IDEA LAB · MIDAS · Investigación histórica · Edición pública · No es asesoramiento financiero</footer></article>';
}
