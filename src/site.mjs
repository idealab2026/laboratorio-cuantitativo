import {MARKET_94_OUTLINE} from "./thesis-reader.mjs?v=5acc306e6d91";
import {renderThesisLatex} from "./thesis-latex.mjs?v=8409af78cfed";
import {LIVE_REFRESH_MS, readLiveAttempts, readOperationalClock, firstSessionActivity, debateHistoryTrack, buildIndividualTimelineRows, renderLiveSession, sessionToday} from "./live-session.mjs?v=3ef7aa33db6e";
import {reviseRecord94,fitTechnicalProse,renderThesisReport,verifyFullReports,verifyProvisionalReports,THESIS_FRAMEWORK,renderThesisFramework,mountThesisMethod,renderThesisDownloads,updateValuationSearch,valuationExample,renderValuationReadout} from "./thesis-report.mjs?v=b22d5837d5c5";
import {verifyFinancialSankeys} from "./financial-sankey.mjs?v=8703c77268d8";
import {verifyOriginalPaper} from "./original-paper.mjs?v=b3bc3e329391";
import {algorithmIntroduction,algorithmTheory,paperLeaderboard,economicRecordFor} from "./algorithm-detail.mjs?v=3e973668654b";
import {glossaryGroups,searchGlossary,verifyGlossary} from "./glossary.mjs";
import {verifyOperationsAudit,renderOperationsAudit,installAuditChartInteraction,renderGlobalOperationsTable,buildSessionActionColumns,renderSessionTickerList,renderSessionSales,gsExitHistory,gsHistoryTrack} from "./operations-audit.mjs?v=927e6d6b4b5b";
import {parseLocalPaperResults,parseLocalPaperCurves,summarizePrivatePaper} from "./private-paper.mjs?v=4baff08a2202";
import {signalResearchSummary,methodCatalog} from "./paper-methods.mjs";
import {parseLocalCagr2031} from "./private-theses.mjs";
import {verifyPublicTheses,verifyOfficialThesisDocuments,publicResearchRows,orderedThesisRows,publicThesisTableRows,publicThesisDetail,publicThesisCsv,verifyPublicCloseFeed} from "./public-theses.mjs?v=53cf9538d7ae";
import {artificialCampaignComparison} from "./paper-ledger.mjs";
import {loadRoster as loadCentralRoster} from "./central-roster.mjs?v=692576b4e962";
import {loadCandidates} from "./central-candidates.mjs?v=ed3586f03e4a";
import {verifyFullRoster,currentRoster,filterRoster,technicalStage,technicalCoverage,verifyStrategyCandidates,filterStrategyCandidates,gsCompetitionRows,gsSuspended,debatePaperRecord,debateCompetitionRow,globalCycleRecord,globalCycleRow,FULL_SORT_KEYS,sortFullCompetitionRows,COMPETITION_PHASES,strategyCompetitionPhase,partitionCompetitionRows} from "./competition-roster.mjs?v=e9e2341088a3";
import {verifyPaperFeed} from "./paper-feed.mjs";
import {verify,simulate,rank,valuation,thesisRank,formatPct,money,finite,verifyIssuerCatalog,filterIssuers,syntheticBarsFromDemo,nextOpenPaper,evaluateIssuerScreen,competitionReadModel,publicIssuerReadModel,verifyOfficialFx,summarizeFxForecastLedger,verifySecFilings,verifyOfficialYield} from "./metrics.mjs";
const $=id=>document.getElementById(id);
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const fmt=n=>finite(n)?new Intl.NumberFormat("es-ES",{maximumFractionDigits:2}).format(n):"N/D";
const state={cyclePaper:null,data:null,universe:null,fx:null,fxCheck:null,fxStatus:"pending",forecastLedger:null,forecastSummary:null,forecastStatus:"pending",secStatus:"pending",secRead:null,secCatalog:null,yieldDoc:null,yieldCheck:null,yieldStatus:"pending",view:"home",strategy:"P-01",group:"",sort:"returnPct",asc:false,detailOpen:false,thesis:"T-01",query:"",thesisSort:"central",issuerMode:"catalog",issuerQuery:"",issuerSort:"base",issuerAsc:false,issuerTicker:"MSFT",paperDetail:"M-10",originalPaper:null,originalPaperStatus:"pending",historicalPaper:null,historicalCurves:null,historicalPaperStatus:"pending",fullRoster:null,fullRosterStatus:"pending",strategyCandidates:null,strategyCandidatesStatus:"pending",strategyCandidatesSource:null,fullRosterGroup:"",fullRosterQuery:"",fullRosterSort:"return",fullRosterAsc:false,competitionPhase:"active",algorithmId:null,operationsAudit:null,operationsAuditStatus:"pending",auditTicker:null,auditTab:"sessions",auditSort:"recent",auditDesc:true,monitoringTab:"today",monitoringStrategy:"",monitoringSort:"date",monitoringDesc:false,executionHistory:null,executionHistoryStatus:"pending",institutionalFeedStatus:"pending",paperFeed:null,paperFeedRead:null,localCagr:new Map(),localCagrError:"",publicTheses:new Map(),publicThesesMetadata:null,officialThesisDocuments:new Map(),fullReports:new Map(),financialSankeys:new Map(),financialPeriodByTicker:new Map(),publicCloses:new Map(),closeFeedStatus:"not_configured",closeFeedSource:null,closeFeedUpdatedAt:null};
const viewNames=["home","competition","trading","algorithm","algorithms","theses","thesis","monitoring","method","glossary","ported","full","synthetic"];
const button=(label,action,value,cls="smallbtn")=>'<button type="button" class="'+cls+'" data-action="'+esc(action)+'" data-value="'+esc(value)+'">'+esc(label)+'</button>';
const head=(label,title,body)=>'<div class="section-heading"><div><span class="kicker">'+esc(label)+'</span><h2>'+esc(title)+'</h2><p class="section-context">'+esc(body)+'</p></div></div>';
const card=(html)=>'<article class="panel">'+html+'</article>';
const disclaimer=(body)=>'<div class="research-note">'+esc(body)+'</div>';
const all=()=>state.data.strategies;
const active=()=>simulate(state.data,state.strategy);
const groups=()=>[...new Set(all().map(s=>s.group))];
const causalLedger=()=>nextOpenPaper(syntheticBarsFromDemo(state.data),{rule:"trend",feeBps:10,slippageBps:5,lookback:4});
const tone=(n)=>finite(n)?n>0?"perf-positive":n<0?"perf-negative":"perf-flat":"perf-neutral";
const pctText=(n)=>'<span class="performance '+tone(n)+'">'+esc(formatPct(n))+'</span>';
function sparkline(nav,label="Evolución con precios artificiales"){
 if(!Array.isArray(nav)||nav.length<2||nav.some(n=>!finite(n)))return "N/D";
 const lo=Math.min(...nav),hi=Math.max(...nav),span=Math.max(hi-lo,.01);
 const points=nav.map((n,i)=>(3+i*110/(nav.length-1)).toFixed(1)+","+(27-(n-lo)*23/span).toFixed(1)).join(" ");
 return '<svg class="mini-chart '+tone(nav.at(-1)-nav[0])+'" viewBox="0 0 116 32" width="116" height="32" role="img" aria-label="'+esc(label)+'"><polyline points="'+points+'" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linejoin="round"/></svg>';
}
const metric=(label,value)=>'<div class="metric"><strong>'+esc(value)+'</strong><small>'+esc(label)+'</small></div>';
const family=(g)=>({"Clásicas":"Equiponderación, tendencia, reversión, menor variabilidad y control en efectivo.","Aprendizaje semanal":"Proxies de métodos supervisados; no se han entrenado modelos reales.","Predicción temporal":"Modelos temporales de referencia; no se ha ejecutado TimesFM.","Capital Cycle":"Ciclo de inversión y disciplina de valoración con supuestos observables.","Buy The Dip":"Escalonamiento de exposición tras caídas, con reserva de liquidez.","Modelos experimentales":"Multicriterio, parámetros fijos y filtro de estrés."})[g]||"Prototipo de estrategia paper.";
function syntheticCompetition(){
 const rows=competitionReadModel(state.data,{sort:state.sort,ascending:state.asc,group:state.group});
 const headers=[["name","Algoritmo"],["group","Bloque"],["activity","Actividad actual"],["assets","Activos"],["returnPct","Rent. acum."],["sessions","Sesiones"],["lastSession","Última sesión"],["drawdownPct","DD máx."]];
 const headcells=headers.map(([key,title])=>'<th scope="col" aria-sort="'+(state.sort===key?(state.asc?"ascending":"descending"):"none")+'"><button type="button" class="table-sort" data-action="rank-column" data-value="'+key+'" title="Ordenar por '+esc(title)+'">'+esc(title)+' <span aria-hidden="true">'+(state.sort===key?(state.asc?"↑":"↓"):"↕")+'</span></button></th>').join("");
 if(state.detailOpen){
  const selected=rows.find(r=>r.id===state.strategy)||competitionReadModel(state.data).find(r=>r.id===state.strategy);
  if(!selected){state.detailOpen=false;return syntheticCompetition();}
  return button("← Volver a la competición","close-detail","","outline-btn")+
   head("DETALLE · "+selected.id,selected.name,"Ficha ampliada con actividad, riesgo, exposición, retornos por período y evolución. Los datos siguen siendo ficticios.")+
   disclaimer("La rentabilidad es sintética. Las sesiones no representan fechas bursátiles y los fills heredados son ilustrativos; no corresponden a la contabilidad causal next-open.")+
   detail(selected);
 }
 const original=state.data.meta;
 return head("COMPETICIÓN PAPER","Comportamiento de los algoritmos","Una fila por método y una ficha accesible pulsando su nombre o la fila. Las estrategias comparten las mismas 48 sesiones ficticias; no existen campañas públicas prospectivas comparables.")+
 '<div class="source-health-strip" aria-label="Integridad y operación institucional">'+
 '<div><span class="label">Fuente OHLC</span><strong>Sin alimentación real</strong><small>3 activos sintéticos · sin capturas de mercado</small></div>'+
 '<div><span class="label">Estado de ejecución</span><strong>Solo navegador</strong><small>Sin diario persistido ni planificación paper institucional</small></div>'+
 '<div><span class="label">Cierre real verificado</span><strong>N/D</strong><small>Última sesión ficticia: '+esc(state.data.dates.at(-1))+' · generación '+esc(original.asof)+'</small></div>'+
 '</div>'+
 disclaimer("Estas 23 estrategias son prototipos: la clasificación es retrospectiva sobre datos inventados, no un resultado forward, un histórico validado ni una señal de compra.")+
 '<div class="filters"><label>Familia<select id="group-select"><option value="">Todas</option>'+groups().map(g=>'<option value="'+esc(g)+'" '+(state.group===g?"selected":"")+'>'+esc(g)+'</option>').join("")+'</select></label>'+
 '<label>Ordenar<select id="rank-select">'+headers.map(([k,n])=>'<option value="'+k+'" '+(state.sort===k?"selected":"")+'>'+esc(n)+'</option>').join("")+'</select></label>'+
 button(state.asc?"↑ Ascendente":"↓ Descendente","direction","","outline-btn")+button("Exportar CSV","export","ranking","outline-btn")+
 '</div><p class="table-note">'+rows.length+' métodos · Pulsa las cabeceras para ordenar. Valores ausentes siempre al final. Ficha por fila mediante ratón o teclado.</p>'+
 '<div class="table-scroll table-compact"><table class="competition-parity-table"><thead><tr>'+headcells+'<th scope="col">Curva</th></tr></thead><tbody>'+
 rows.map(r=>{
  const assets=r.activeAssets.length?'<span class="asset-chipset">'+r.activeAssets.map(x=>'<b>'+esc(x)+'</b>').join("")+'</span>':'<span class="perf-neutral">Efectivo</span>';
  return '<tr class="interactive-table-row '+(r.id===state.strategy?"is-selected":"")+'" data-competition-id="'+esc(r.id)+'" tabindex="0" aria-label="Abrir la ficha del algoritmo '+esc(r.name)+'">'+
   '<td><strong>'+esc(r.name)+'</strong><small class="smallline">'+esc(r.id)+' · Simulación sin validar</small></td>'+
   '<td>'+esc(r.group)+'</td><td><strong>'+esc(r.activity)+'</strong><small class="smallline">Sin operativa real</small></td>'+
   '<td>'+assets+'</td><td class="number">'+pctText(r.returnPct)+'</td><td class="number">'+r.sessions+'</td>'+
   '<td>'+esc(r.lastSession)+'<small class="smallline">No es fecha real</small></td>'+
   '<td class="number">'+esc(fmt(r.drawdownPct))+' %</td><td>'+sparkline(r.nav)+'</td></tr>';
 }).join("")+'</tbody></table></div>'+
 '<p class="table-note">Verde: positivo · rojo: negativo · gris: sin variación o sin datos. No se oculta ningún modelo por ausencia de órdenes, pero tampoco se interpretan las órdenes simuladas como compras ejecutadas.</p>'+
 button("Ver historial y versiones","navigate","archive","outline-btn")+
 button("Comprobar libro causal","navigate","monitoring","outline-btn");
}
function competition(){
 return '<section class="trading-room competition-shell" aria-labelledby="trading-title">'+
  '<header class="trading-mast"><div><h2 id="trading-title">Competición de algoritmos</h2>'+
  '<p>Clasificación, señales y seguimiento operativo de carteras simuladas. No envía órdenes reales.</p></div></header>'+
  '<div class="trading-workspace">'+tradingTabs()+full()+'</div></section>';
}

function detail(s){
 const proxy=["linear","direction","crossrank","perceptron","memory","ensemble","weekly","daily","genetic"].includes(s.mode);
 const r=s.periodReturns||{};
 const last=s.points.at(-1);
 const act=s.activeAssets||Object.keys(state.data.market).filter((k,i)=>s.weights[i]>0.005);
 const sourceState=proxy?"Modelo proxy no entrenado":"Regla de demostración";
 return '<div class="strategy-detail"><article class="panel">'+
 '<div class="panel-top"><div><span class="label">'+esc(s.group)+' · '+esc(s.id)+'</span><h3>'+esc(s.name)+'</h3></div><span class="chip">PAPER · SOLO SINTÉTICO</span></div>'+
 '<p>'+esc(s.rule)+'</p>'+
 '<div class="metric-strip">'+
 metric("Rentabilidad acumulada",formatPct(s.returnPct))+
 metric("Última sesión",formatPct(s.dayReturnPct))+
 metric("Máximo drawdown",fmt(s.drawdownPct)+" %")+
 metric("Volatilidad anualizada",fmt(s.volatilityPct)+" %")+
 metric("Sharpe (rf=0)",fmt(s.sharpe))+
 metric("Número de sesiones",String(s.sessions))+
 metric("Último cierre ficticio",esc(s.lastSession||state.data.dates.at(-1)))+
 metric("Patrimonio ficticio",money(last.equity))+
 '</div>'+
 '<h3 class="minor-heading">Retornos por ventana homogénea, solo sintéticos</h3>'+
 '<div class="metric-strip">'+metric("5 sesiones",formatPct(r.five))+metric("21 sesiones",formatPct(r.twentyOne))+metric("63 sesiones",formatPct(r.sixtyThree))+metric("Ejecución forward","Sin verificar")+'</div>'+
 '<div class="chart-hdr"><strong>Curva completa · NAV base 100</strong><small>'+esc(String(s.sessions))+' sesiones · no hay datos de mercado</small></div>'+
 '<svg id="nav-chart" viewBox="0 0 760 290" role="img" aria-label="Curva del patrimonio sintético"></svg>'+
 '<p class="small-note">'+esc(sourceState)+'. La cifra de la última sesión es una variación sintética entre dos marcas, no una rentabilidad bursátil diaria registrada.</p>'+
 (proxy?disclaimer("Este método usa una función proxy. Su nombre no demuestra que LightGBM, LSTM, TimesFM u otro modelo externo se haya entrenado o ejecutado."):"")+
 '</article><aside class="panel">'+
 '<span class="label">ACTIVIDAD Y POSICIONES · SINTÉTICAS</span><h3>'+esc(s.name)+'</h3>'+
 '<div class="metric-strip aside-metrics">'+metric("Actividad actual",s.orders.length+" órdenes")+metric("Activos expuestos",String(act.length))+metric("Efectivo",fmt(Math.max(0,s.cash)*100)+" %")+metric("Costes",money(s.fees))+'</div>'+
 '<h3 class="minor-heading">Posiciones al último cierre</h3>'+
 (act.length?Object.keys(state.data.market).map((k,i)=>'<div class="bar-label"><span>'+esc(k)+'</span><strong>'+esc(fmt(s.weights[i]*100))+' %</strong></div><div class="exposure-bar"><i style="width:'+Math.max(0,Math.min(100,s.weights[i]*100))+'%"></i></div>').join(""):'<p>Sin exposición a instrumentos; cartera ficticia en efectivo.</p>')+
 '<h3 class="minor-heading">Procedencia y ejecución</h3><p class="small-note">Versión: escenario inventado. Última sesión '+esc(state.data.dates.at(-1))+'. Sin hash de fuente bursátil, orden de broker, registro persistente ni ejecución programada. El motor anterior usa cierres previos como referencia de fill.</p>'+
 button("Abrir diario sintético","journal",s.id,"outline-btn")+
 button("Exportar NAV","export","nav","outline-btn")+
 button("Volver a la tabla","close-detail","","outline-btn")+'</aside></div>';
}
function algorithms(){
 return head("CATÁLOGO DE MÉTODOS","Algoritmos y familias","Reglas reconstruidas para la versión institucional, sin códigos, pesos entrenados ni configuraciones personales.")+
 '<div class="family-grid">'+groups().map(g=>card('<div class="panel-top"><h3>'+esc(g)+'</h3><span class="chip">'+all().filter(s=>s.group===g).length+' algoritmos</span></div><p>'+esc(family(g))+'</p><ul class="algorithm-list">'+all().filter(s=>s.group===g).map(s=>'<li><span>'+esc(s.name)+'</span>'+button("Ficha","select",s.id,"text-btn")+'</li>').join("")+'</ul>')).join("")+'</div>'+
 head("CREAR ESTRATEGIA","Prueba tu propia asignación","Puedes añadir una cartera hipotética en esta sesión. No se guarda en ninguna base de datos.")+
 '<form id="paper-form" class="panel local-form"><div class="form-grid"><label>Nombre<input name="name" maxlength="70" placeholder="Estrategia experimental" required></label>'+
 Object.keys(state.data.market).map(k=>'<label>'+esc(k)+' (%)<input name="'+esc(k)+'" type="number" min="0" max="100" step="1" value="25" required></label>').join("")+
 '<label>Coste en puntos básicos<input name="cost" type="number" min="0" max="100" value="10" required></label></div><p>Suma máxima: 100 % de exposición. El resto es efectivo ficticio.</p><button class="btn" type="submit">Simular cartera local</button><div id="paper-feedback" role="status"></div></form>'+
 disclaimer("Los proxies de regresión, ranking y series temporales no son modelos LightGBM, LSTM o TimesFM efectivamente entrenados. Su incorporación científica requiere nuevas fuentes y pruebas fuera de muestra.");
}
function thesisTableRows(){
 return thesisRank(state.data,state.thesisSort,"desc",state.query).map(t=>'<tr class="'+(state.thesis===t.id?"is-selected":"")+'"><td><strong>'+esc(t.company)+'</strong><small class="smallline">'+esc(t.sector)+'</small></td><td>'+esc(t.method)+'</td><td>'+esc(t.status)+'</td><td class="number">'+money(t.price)+'</td><td class="number">'+money(t.valuation.base.fair)+'</td><td class="number">'+formatPct(t.central)+'</td><td class="number">'+formatPct(t.discountPct)+'</td><td>'+button("Analizar","thesis",t.id)+'</td></tr>').join("");
}
function thesisDetail(t){
 return card('<div class="panel-top"><div><span class="label">'+esc(t.id)+' · '+esc(t.method)+'</span><h3>'+esc(t.company)+'</h3></div><span class="chip">'+esc(t.status)+'</span></div><p>'+esc(t.thesis)+'</p>'+
 '<div class="metric-strip">'+metric("Precio hipotético",money(t.price))+metric("Entrada ficticia",money(t.entry))+metric("CAGR base",formatPct(t.central))+metric("Rentabilidad requerida",fmt(t.requiredReturn)+" %")+'</div>'+
 '<h3 class="minor-heading">Escenarios a cinco periodos ficticios</h3><div class="scenario-grid">'+["bear","base","bull"].map((k,i)=>'<div class="scenario-tile"><span class="label">'+["Bajista","Central","Alcista"][i]+'</span><strong>'+money(t.valuation[k].fair)+'</strong><span>CAGR '+formatPct(t.valuation[k].compound)+'</span><p>Crecimiento '+fmt(t.growth[k])+' % · Múltiplo '+fmt(t.multiples[k])+'×</p></div>').join("")+'</div>'+
 '<div class="section-grid three"><div><h3>Refutación</h3><p>'+esc(t.counter)+'</p></div><div><h3>Catalizadores</h3><p>'+esc(t.catalysts)+'</p></div><div><h3>Origen de los supuestos</h3><p>'+esc(t.evidence)+'</p></div></div>');
}
function syntheticTheses(){
 const t=valuation(state.data.theses.find(x=>x.id===state.thesis)||state.data.theses[0]);
 return button("← Volver a las empresas","issuer-mode","catalog","outline-btn")+head("TESIS DEMOSTRATIVAS","Hipótesis, escenarios y valoraciones","Cada tesis cuenta con condiciones de refutación, escenarios, supuestos y método. Se trata de entidades y cifras inventadas.")+
 '<div class="filters"><label>Buscar<input id="thesis-query" type="search" placeholder="Entidad o sector" value="'+esc(state.query)+'"></label><label>Ordenar<select id="thesis-sort">'+[["central","CAGR base"],["discountPct","Descuento"],["company","Nombre"],["price","Precio"]].map(([k,v])=>'<option value="'+esc(k)+'" '+(k===state.thesisSort?"selected":"")+'>'+esc(v)+'</option>').join("")+'</select></label>'+button("Exportar CSV","export","theses","outline-btn")+'</div>'+
 '<div class="table-scroll"><table><thead><tr><th>Entidad</th><th>Método</th><th>Estado</th><th class="number">Precio</th><th class="number">Valor base</th><th class="number">CAGR</th><th class="number">Descuento</th><th>Ficha</th></tr></thead><tbody id="thesis-rows">'+thesisTableRows()+'</tbody></table></div>'+
 head("ANÁLISIS","Ficha de tesis","Comparación de supuestos y criterios falsables.")+thesisDetail(t)+
 disclaimer("Ninguna ficha procede de una watchlist personal, trabajo académico o firma de análisis externa.");
}

const independentScreen=(ticker)=>{
 const s=state.universe.publicScreens?.find(x=>x.ticker===ticker);
 return s?evaluateIssuerScreen(s):null;
};
function secSourcePanel(ticker){
 const issuer=state.universe.issuers.find(x=>x.ticker===ticker);
 if(!issuer?.secCik)return '<p class="small-note">No existe todavía una identidad SEC confirmada para esta entidad.</p>';
 const official='<a href="https://www.sec.gov/edgar/browse/?CIK='+esc(issuer.secCik)+'" target="_blank" rel="noopener noreferrer">Consultar EDGAR oficial</a>';
 const found=state.secRead?.byTicker.get(ticker);
 if(!found)return '<div class="research-note">El índice institucional de documentos SEC está '+(state.secStatus==="pending"?"cargando": "sin datos verificados")+'. En la prueba de GitHub Actions del 31/10/2026, la API de la SEC rechazó el colector con HTTP 403. Las consultas programadas permanecen suspendidas hasta disponer de un contacto institucional supervisado y acceso autorizado. '+official+'. No se inventan formularios ni fechas de presentación.</div>';
 return '<section class="sec-official-panel"><div class="panel-top"><h3>Documentación SEC · '+esc(ticker)+'</h3><span class="chip">Fuente oficial · '+esc(state.secRead.generatedAt.slice(0,10))+'</span></div>'+
 '<p>Registros EDGAR (10-K, 10-Q y 8-K) vinculados a sus documentos originales. No se han auditado automáticamente las cifras contables ni los supuestos de valoración. '+official+'.</p>'+
 '<div class="table-scroll table-compact"><table><thead><tr><th>Formulario</th><th>Presentado</th><th>Ejercicio / período</th><th>Documento SEC</th></tr></thead><tbody>'+
 found.filings.map(item=>'<tr><td><strong>'+esc(item.form)+'</strong></td><td>'+esc(item.filed)+'</td><td>'+esc(item.report_date||"N/D")+'</td>'+
 '<td><a href="'+esc(item.url)+'" target="_blank" rel="noopener noreferrer">Abrir '+esc(item.accession)+'</a></td></tr>').join("")+'</tbody></table></div>'+
 '<p class="small-note">Origen y comprobación: <a href="'+esc(found.source_url)+'" target="_blank" rel="noopener noreferrer">SEC submissions JSON</a> · SHA-256 <code>'+esc(found.source_sha256)+'</code>. Archivo <a href="./data/sec-filings.json" target="_blank" rel="noopener noreferrer">institucional de metadatos</a>.</p></section>';
}

function showingStudyList(){return new URLSearchParams(location.search).get("list")==="study";}
function showingExtendedList(){return new URLSearchParams(location.search).get("list")==="all";}
function issuerReadRows(){
 const rows=publicResearchRows(publicIssuerReadModel(state.universe),state.publicTheses,{query:state.issuerQuery,sort:state.issuerSort,ascending:state.issuerAsc,studyList:state.studyList,onlyStudy:showingStudyList(),onlyDossiers:!showingStudyList()&&!showingExtendedList()});
 return orderedThesisRows(rows,state.publicTheses,state.localCagr,state.issuerSort,state.issuerAsc,state.publicCloses);
}
function researchIssuerCount(){return new Set([...state.universe.issuers.map(x=>x.ticker),...state.publicTheses.keys(),...state.studyList.map(x=>x.ticker)]).size;}
function issuerTableRows(){
 return publicThesisTableRows(issuerReadRows(),state.publicTheses,state.localCagr,null,state.publicCloses,state.officialThesisDocuments,{standaloneArchives:true});
}

function issuerDetail(ticker){
 const publicRecord=state.publicTheses.get(ticker);
 if(publicRecord)return publicThesisDetail(publicRecord,state.localCagr.get(ticker));
 const i=state.universe.issuers.find(x=>x.ticker===ticker)||state.universe.issuers[0];
 const s=independentScreen(i.ticker);
 const local=state.localCagr.get(i.ticker);
 const source=i.secCik?'<p>Expediente regulatorio SEC: <a href="https://www.sec.gov/edgar/browse/?CIK='+esc(i.secCik)+'" target="_blank" rel="noopener noreferrer">10-K, 10-Q y 8-K oficiales</a>. Los enlaces no prueban por sí solos las hipótesis financieras.</p>':'<p>Identificador de expediente regulatorio pendiente de contrastar.</p>';
 const base=card('<div class="panel-top"><div><span class="label">'+esc(i.ticker)+' · '+esc(i.market)+'</span><h3>'+esc(i.company)+'</h3></div><span class="status-chip">'+(local?"CAGR histórico local":s?"Screening exploratorio":"Pendiente de validación")+'</span></div><p>'+esc(i.sector)+'</p>'+
 '<div class="metric-strip">'+metric("Precio documentado",local?"N/D · no sincronizado":s?fmt(s.quote.close)+" USD · "+s.quote.closeDate:"N/D")+metric("CAGR central",local?(local.base===null?"N/D":formatPct(local.base)):s?formatPct(s.scenarios.base.cagrPct):"N/D")+metric("Precio 15 % anual",local?"N/D":s?fmt(s.buyPrice15)+" USD":"N/D")+metric("Próximos resultados","N/D")+'</div>'+
 '<h3 class="minor-heading">Fuentes oficiales</h3>'+source+secSourcePanel(i.ticker)+
 '<h3 class="minor-heading">Control de publicación</h3><p>La identidad corporativa no constituye una tesis aprobada. Los valores disponibles son escenarios exploratorios, no precio objetivo recomendado ni recomendación de inversión. No se traslada ningún expediente privado.</p>');
 if(local)return base+card('<h3>CAGR históricos importados · no publicados</h3><div class="metric-strip">'+metric("Bear",local.bear===null?"N/D":formatPct(local.bear))+metric("Central",local.base===null?"N/D":formatPct(local.base))+metric("Bull",local.bull===null?"N/D":formatPct(local.bull))+'</div><p>Fecha de estudio: '+esc(local.date||"sin fecha")+' · Estado de archivo: '+esc(local.status)+'. Estas cifras no son rentabilidades realizadas ni cotizaciones vigentes. Datos cargados únicamente en este navegador.</p>');
 if(!s)return base;
 const scenarios=["bear","base","bull"].map((key,index)=>{
  const v=s.scenarios[key];
  return '<div class="scenario-tile"><span class="label">'+["Bajista","Central","Alcista"][index]+'</span><strong>'+esc(fmt(v.target))+' USD</strong><span class="performance '+tone(v.cagrPct)+'">CAGR '+esc(formatPct(v.cagrPct))+'</span><p>EPS +'+esc(fmt(v.growthPct))+' % anual · PER terminal '+esc(fmt(v.terminalPe))+'×</p></div>';
 }).join("");
 return base+
 head("MODELO INDEPENDIENTE · SCREENING","Sensibilidad EPS–PER a cinco años","Supuestos hipotéticos explícitos, no una valoración DCF completa ni una actualización del informe histórico.")+
 card('<div class="metric-strip">'+metric("EPS ajustado FY2026",fmt(s.metric.adjustedEpsFY2026)+" USD")+metric("Cierre 30/10/2026",fmt(s.quote.close)+" USD")+metric("Crecimiento Azure FY27 Q1",fmt(s.catalyst.azureGrowthYoyPct)+" % interanual")+metric("Ingresos FY27 Q1",fmt(s.catalyst.q1FY2027RevenueBillion)+" miles MUSD")+'</div>'+
 '<div class="scenario-grid">'+scenarios+'</div>'+
 '<p><strong>Fórmula:</strong> precio 2031 = EPS ajustado FY2026 × (1 + crecimiento anual supuesto)^5 × PER terminal supuesto. CAGR = (precio 2031 / cierre de referencia)^(1/5) − 1. Entrada para obtener 15 % anual = precio central 2031 / (1,15)^5.</p>'+
 '<p><strong>Limitaciones:</strong> '+esc(s.limitations)+'</p>'+
 '<p class="small-note">Documentos públicos: <a href="'+esc(s.metric.source)+'" target="_blank" rel="noopener noreferrer">informe anual FY2026</a> · <a href="'+esc(s.catalyst.source)+'" target="_blank" rel="noopener noreferrer">resultados FY27 Q1</a> · <a href="'+esc(s.quote.source)+'" target="_blank" rel="noopener noreferrer">cierre bursátil histórico de 30/10/2026</a>. No hay cotización en tiempo real ni sincronización automática.</p>');
}

function thesisSectionTabs(){
 return '<div class="terminal-mode thesis-section-tabs" role="group" aria-label="Apartados de seguimiento de tesis">'+
  [["theses","Investigación de empresas"],["method","Metodología"]].map(([key,label])=>
   '<button type="button" class="outline-btn" data-action="navigate" data-value="'+key+
   '" aria-pressed="'+(state.view===key)+'">'+label+'</button>').join("")+'</div>';
}
function theses(){
 if(state.issuerMode==="demo")return syntheticTheses();
 const columns=[["company","Empresa"],["market","Mercado"],["price","Precio actual (cierre)"],["nextEarnings","Próximos resultados"],
 ["bear","Bear 5a"],["base","Central 5a"],["bull","Bull 5a"],["extraordinary","Éxito extraordinario · CAGR"],["entry","Precio 15 %"],
 ["target","Objetivo 5a"],["classification","Clasificación"],["comment","Comentario breve"],["earnings","Resultados (registro)"],["documents","Documentación oficial"],["report","Ficha pública"]];
 const headers=columns.map(([key,label])=>key==="documents"?'<th scope="col">Documentación oficial</th>':
  '<th scope="col" aria-sort="'+(state.issuerSort===key?(state.issuerAsc?"ascending":"descending"):"none")+'"><button class="table-sort" type="button" data-action="issuer-column" data-value="'+key+'" aria-label="Ordenar por '+esc(label)+'">'+esc(label)+' <span aria-hidden="true">'+(state.issuerSort===key?(state.issuerAsc?"↑":"↓"):"↕")+'</span></button></th>').join("");
 const tableRows=issuerTableRows();
 const screens=state.universe.publicScreens?.length||0;
 const approvedReports=[...state.fullReports.values()].filter(report=>report.publication_gate==="approved").length;
 return head("TESIS · SEGUIMIENTO PÚBLICO","Investigación de empresas","Tesis, hipótesis y escenarios históricos de Idea Lab. Cada ficha conserva las fechas y cifras de su estudio; no son cotizaciones actuales ni rentabilidades obtenidas.")+
 '<div class="source-health-strip"><div><span class="label">Expedientes públicos</span><strong>'+state.publicTheses.size+' empresas</strong><small>'+approvedReports+' informes íntegros ratificados</small></div>'+
 '<div><span class="label">Modelos exploratorios</span><strong>'+screens+' modelos</strong><small>Escenarios independientes; no tesis aprobadas</small></div>'+
 '<div><span class="label">Corte documental</span><strong>'+esc(state.publicThesesMetadata?.published_as_of||"N/D")+'</strong><small>Los datos no se recalculan en tiempo real</small></div></div>'+
 '<p class="thesis-quotes-status" id="thesis-quotes-status" role="status">'+(state.closeFeedStatus==="verified"?
   'Cierres públicos verificados: '+state.publicCloses.size+' empresas · fuente: '+esc(state.closeFeedSource?.name||"no indicada")+' · última ingestión '+esc(state.closeFeedUpdatedAt||"N/D")+'. Actualización del feed público cada 24 horas, si está habilitado.':
   'Actualización automática de cierres no habilitada. Se muestran observaciones revisadas cuando existen, con fecha de sesión y revisión. Pulsa el ticker o el nombre de la empresa para abrir su ficha en TradingView.')+'</p>'+
 '<div class="thesis-list-tools">'+
 (state.studyList.length?'<nav class="terminal-mode thesis-section-tabs" aria-label="Empresas en seguimiento">'+
  '<a class="outline-btn" href="./index.html?view=theses" '+(!showingStudyList()&&!showingExtendedList()?'aria-current="page"':'')+'>Expedientes de tesis ('+state.publicTheses.size+')</a>'+
  '<a class="outline-btn" href="./index.html?view=theses&amp;list=study" '+(showingStudyList()?'aria-current="page"':'')+'>Lista de estudio ('+state.studyList.length+')</a>'+
  '<a class="outline-btn" href="./index.html?view=theses&amp;list=all" '+(showingExtendedList()?'aria-current="page"':'')+'>Universo ampliado ('+researchIssuerCount()+')</a></nav>':'')+
 '<div class="filters issuer-search">'+
 '<svg aria-hidden="true" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="10.5" cy="10.5" r="7"></circle><path d="m16 16 5 5"></path></svg>'+
 '<input id="issuer-query" type="search" aria-label="Buscar ticker o empresa" aria-controls="issuer-rows" placeholder="Buscar ticker o empresa" autocomplete="off" spellcheck="false" value="'+esc(state.issuerQuery)+'"></div></div>'+
 '<div class="table-scroll table-compact thesis-public-table" tabindex="0" role="region" aria-label="Tabla de seguimiento de tesis"><table><thead><tr>'+headers+'</tr></thead><tbody id="issuer-rows">'+tableRows+'</tbody></table></div>'+
 '<p id="issuer-empty" class="table-note" role="status" '+(tableRows?'hidden':'')+'>Sin coincidencias en esta lista. Prueba otro ticker o nombre.</p>';
}

function thesisView(){
 const ticker=(new URLSearchParams(location.search).get("ticker")||"").toUpperCase();
 if(!/^[A-Z0-9]{1,8}(?:\.[A-Z]{1,3})?$/.test(ticker)||!state.publicTheses.has(ticker))
  return head("TESIS · CONSULTA","Informe no disponible","No existe una tesis pública validada para el símbolo solicitado.")+'<p><a href="./index.html?view=theses">← Volver al seguimiento</a></p>';
 const record=state.publicTheses.get(ticker);
 if(ticker==="NET"&&state.fullReports.get(ticker)?.version==="NET · 2026-12-28 · 9.4.7"){
  const url=new URL("./reports/NET/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#sub-9-4":location.hash;
  location.replace(url);
  return '<p><a href="./reports/NET/index.html">Abrir la tesis de Cloudflare</a></p>';
 }
 if(ticker==="ZEG.L"&&state.fullReports.get(ticker)?.version==="ZEG.L · 2026-12-30 · 9.4.7"){
  const url=new URL("./reports/ZEG.L/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#sub-9-4":location.hash;
  location.replace(url);
  return '<p><a href="./reports/ZEG.L/index.html">Abrir la tesis de Zegona</a></p>';
 }
 if(ticker==="MP"&&state.fullReports.get(ticker)?.version==="MP · 2026-12-30 · 9.4.7"){
  const url=new URL("./reports/MP/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#sub-9-4":location.hash;
  location.replace(url);
  return '<p><a href="./reports/MP/index.html">Abrir la tesis de MP Materials</a></p>';
 }
 if(ticker==="AEP"&&state.fullReports.get(ticker)?.version==="AEP · 2026-12-31 · 9.4.7"){
  const url=new URL("./reports/AEP/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#sub-9-4":location.hash;
  location.replace(url);
  return '<p><a href="./reports/AEP/index.html">Abrir la tesis de AEP</a></p>';
 }
 if(ticker==="CMS"&&state.fullReports.get(ticker)?.version==="CMS · 2026-12-31 · 9.4.7"){
  const url=new URL("./reports/CMS/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#sub-9-4":location.hash;
  location.replace(url);
  return '<p><a href="./reports/CMS/index.html">Abrir la tesis de CMS Energy</a></p>';
 }
 if(ticker==="XE"&&state.fullReports.get(ticker)?.version==="XE · 2026-12-31 · 9.4.7"){
  const url=new URL("./reports/XE/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#sub-9-4":location.hash;
  location.replace(url);
  return '<p><a href="./reports/XE/index.html">Abrir la tesis de XE</a></p>';
 }
 if(ticker==="DTE"&&state.fullReports.get(ticker)?.version==="DTE · 2026-12-31 · 9.4.7"){
  const url=new URL("./reports/DTE/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#sub-9-4":location.hash;
  location.replace(url);
  return '<p><a href="./reports/DTE/index.html">Abrir la tesis de DTE</a></p>';
 }
 if(ticker==="MOG.A"&&state.fullReports.get(ticker)?.version==="MOG.A · 2026-12-31 · 9.4.7"){
  const url=new URL("./reports/MOG.A/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#sub-9-4":location.hash;
  location.replace(url);
  return '<p><a href="./reports/MOG.A/index.html">Abrir la tesis de Moog</a></p>';
 }
 if(ticker==="FE"&&state.fullReports.get(ticker)?.version==="FE · 2026-12-31 · 9.4.7"){
  const url=new URL("./reports/FE/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#sub-9-4":location.hash;
  location.replace(url);
  return '<p><a href="./reports/FE/index.html">Abrir la tesis de FE</a></p>';
 }
 if(ticker==="VST"&&state.fullReports.get(ticker)?.version==="VST · 2026-12-29 · 9.4.7"){
  const url=new URL("./reports/VST/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#sub-9-4":location.hash;
  location.replace(url);
  return '<p><a href="./reports/VST/index.html">Abrir la tesis de Vistra</a></p>';
 }
 if(ticker==="VIST"&&state.fullReports.get(ticker)?.version==="VIST · 2026-12-30 · 9.4.7"){
  const url=new URL("./reports/VIST/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#sub-9-4":location.hash;
  location.replace(url);
  return '<p><a href="./reports/VIST/index.html">Abrir la tesis de Vista Energy</a></p>';
 }
 if(ticker==="6268"&&state.fullReports.get(ticker)?.version==="6268 · 2026-12-29 · 9.4.7"){
  const url=new URL("./reports/6268/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#sub-9-4":location.hash;
  location.replace(url);
  return '<p><a href="./reports/6268/index.html">Abrir la tesis de Nabtesco</a></p>';
 }
 if(ticker==="6324"&&state.fullReports.get(ticker)?.version==="6324 · 2026-12-29 · 9.4.7"){
  const url=new URL("./reports/6324/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#sub-9-4":location.hash;
  location.replace(url);
  return '<p><a href="./reports/6324/index.html">Abrir la tesis de Harmonic Drive Systems</a></p>';
 }
 if(ticker==="ASTS"&&state.fullReports.get(ticker)?.version==="ASTS · 2026-12-29 · 9.4.7"){
  const url=new URL("./reports/ASTS/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#sub-9-4":location.hash;
  location.replace(url);
  return '<p><a href="./reports/ASTS/index.html">Abrir la tesis de AST SpaceMobile</a></p>';
 }
 if(ticker==="NOVT"&&state.fullReports.get(ticker)?.version==="NOVT · 2026-12-29 · 9.4.7"){
  const url=new URL("./reports/NOVT/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#sub-9-4":location.hash;
  location.replace(url);
  return '<p><a href="./reports/NOVT/index.html">Abrir la tesis de Novanta</a></p>';
 }
 if(ticker==="ACS.MC"&&state.fullReports.get(ticker)?.version==="ACS.MC · 2026-12-28 · 9.4.7"){
  const url=new URL("./reports/ACS.MC/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#sub-9-4":location.hash;
  location.replace(url);
  return '<p><a href="./reports/ACS.MC/index.html">Abrir la tesis de ACS</a></p>';
 }
 if(ticker==="CAT"&&state.fullReports.get(ticker)?.version==="CAT · 2026-12-28 · 9.4.7"){
  const url=new URL("./reports/CAT/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#sub-9-4":location.hash;
  location.replace(url);
  return '<p><a href="./reports/CAT/index.html">Abrir la tesis de Caterpillar</a></p>';
 }
 if(ticker==="SYM"&&state.fullReports.get(ticker)?.version==="SYM · 2026-12-29 · 9.4.7"){
  const url=new URL("./reports/SYM/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#sub-9-4":location.hash;
  location.replace(url);
  return '<p><a href="./reports/SYM/index.html">Abrir la tesis de Symbotic</a></p>';
 }
 if(ticker==="NVDA"&&state.fullReports.get(ticker)?.version==="NVDA · 2026-12-28 · 9.4.7"){
  const url=new URL("./reports/NVDA/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#sub-9-4":location.hash;
  location.replace(url);
  return '<p><a href="./reports/NVDA/index.html">Abrir la tesis de NVIDIA</a></p>';
 }
 if(ticker==="NFLX"&&state.fullReports.get(ticker)?.version==="NFLX · 2026-12-28 · 9.4.7"){
  const url=new URL("./reports/NFLX/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#sub-9-4":location.hash;
  location.replace(url);
  return '<p><a href="./reports/NFLX/index.html">Abrir la tesis de Netflix</a></p>';
 }
 if(ticker==="DUOL"&&state.fullReports.get(ticker)?.version==="DUOL · 2026-12-28 · 9.4.7"){
  const url=new URL("./reports/DUOL/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#sub-9-4":location.hash;
  location.replace(url);
  return '<p><a href="./reports/DUOL/index.html">Abrir la tesis de Duolingo</a></p>';
 }
 if(ticker==="AMZN"&&state.fullReports.get(ticker)?.version==="AMZN · 2026-12-21 · R8"){
  const url=new URL("./reports/AMZN/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#e9.4":location.hash.replace(/^#sub-(\d+(?:-\d+)*)$/,(_,key)=>"#e"+key.replaceAll("-","."));
  location.replace(url);
  return '<p><a href="./reports/AMZN/index.html">Abrir la tesis de Amazon</a></p>';
 }
 if(ticker==="META"&&state.fullReports.get(ticker)?.version==="META · 2026-12-20 · 9.4.6"){
  const url=new URL("./reports/META/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#e9.4":location.hash.replace(/^#sub-(\d+(?:-\d+)*)$/,(_,key)=>"#e"+key.replaceAll("-","."));
  location.replace(url);
  return '<p><a href="./reports/META/index.html">Abrir la tesis de Meta</a></p>';
 }
 if(ticker==="MSFT"&&state.fullReports.get(ticker)?.version==="MSFT · 2026-12-15 · 9.4.6"){
  const url=new URL("./reports/MSFT/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#e9.4":location.hash.replace(/^#sub-(\d+(?:-\d+)*)$/,(_,key)=>"#e"+key.replaceAll("-","."));
  location.replace(url);
  return '<p><a href="./reports/MSFT/index.html">Abrir la tesis de Microsoft</a></p>';
 }
 if(ticker==="ADBE"&&state.fullReports.get(ticker)?.version==="ADBE · 2026-12-15 · v2.1"){
  const url=new URL("./reports/ADBE/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#e9.4":location.hash.replace(/^#sub-(\d+(?:-\d+)*)$/,(_,key)=>"#e"+key.replaceAll("-","."));
  location.replace(url);
  return '<p><a href="./reports/ADBE/index.html">Abrir la tesis de Adobe</a></p>';
 }
 if(ticker==="RKLB"&&state.fullReports.get(ticker)?.reviewedRklbEdition==="2026-12-15.1"){
  const url=new URL("./reports/RKLB/index.html",location.href);
  url.hash=location.hash==="#cash-94"?"#sub-9-4":location.hash;
  location.replace(url);
  return '<p><a href="./reports/RKLB/index.html">Abrir la tesis de Rocket Lab</a></p>';
 }
 if(ticker==="PLTR"&&state.fullReports.get(ticker)?.version==="PLTR · 2026-12-15.2"){
  const url=new URL("./reports/PLTR/index.html",location.href);
  url.hash=location.hash.replace(/^#sub-(\d+(?:-\d+)*)$/,(_,key)=>"#e"+key.replaceAll("-","."));
  location.replace(url);
  return '<p><a href="./reports/PLTR/index.html">Abrir la tesis de Palantir</a></p>';
 }
 if(ticker==="HIMS"&&record.reviewedHimsEdition==="2026-12-12"){
  const documentUrl=new URL("./reports/HIMS/index.html",location.href);
  documentUrl.hash=location.hash;
  location.replace(documentUrl);
  return '<p><a href="./reports/HIMS/index.html">Abrir la tesis de HIMS</a> · '+renderThesisDownloads("HIMS")+'</p>';
 }
 return renderThesisReport(state.publicTheses.get(ticker),state.fullReports.get(ticker)||null,state.financialSankeys.get(ticker)||null,state.financialPeriodByTicker.get(ticker)||null,state.officialThesisDocuments.get(ticker)||[]);
}

function officialFxPanel(){
 const source="https://data-api.ecb.europa.eu/service/data/EXR/D.USD.EUR.SP00.A?lastNObservations=80&format=csvdata";
 const intro=head("FUENTE PRIMARIA · BCE","EUR/USD · referencia oficial diaria","Primera serie institucional adquirida mediante API del Banco Central Europeo. Un fixing informativo no es una cotización ejecutable, ni valida las estrategias con acciones.");
 if(state.fxStatus!=="ok"||!state.fx||!state.fxCheck)
  return intro+card('<div class="panel-top"><h3>Estado de la serie: '+esc(state.fxStatus==="pending"?"Comprobando fuente":"No disponible o no validada")+'</h3><span class="status-chip">Sin observaciones verificadas</span></div>'+
  '<p>El gráfico y la tabla de datos reales permanecen bloqueados hasta que exista una captura oficial publicada con fecha, dimensiones y hash correctos. No se sustituyen por números simulados.</p>')+
  '<p class="table-note">Origen esperado: <a href="'+source+'" target="_blank" rel="noopener noreferrer">BCE · serie D.USD.EUR.SP00.A</a>. Última publicación institucional no certificada en esta carga.</p>';
 const d=state.fx, v=state.fxCheck, history=d.observations;
 const latest=history.at(-1),previous=history.length>1?history.at(-2):null;
 const change=previous?100*(Number(latest.usd_per_eur)/Number(previous.usd_per_eur)-1):null;
 const stale=v.ageDays>4;
 return intro+
 '<div class="source-health-strip">'+
 '<div><span class="label">Última referencia oficial</span><strong>'+esc(latest.usd_per_eur)+' USD/EUR</strong><small>Fecha de referencia: '+esc(v.date)+'</small></div>'+
 '<div><span class="label">Cobertura aceptada</span><strong>'+v.count+' observaciones</strong><small>ECB EXR · clase referencia diaria</small></div>'+
 '<div><span class="label">Disponibilidad</span><strong class="'+(stale?"perf-negative":"perf-positive")+'">'+(stale?"Fuente desactualizada":"Origen validado")+'</strong><small>Recibida '+esc(v.receivedAt)+' · hace '+v.ageDays+' días</small></div>'+
 '</div>'+
 disclaimer("SOURCE: ECB statistics · Los tipos de cambio de referencia no son precios ejecutables ni implican la posibilidad de operar sin diferencial o comisiones. Esta serie NO alimenta todavía los 23 modelos paper de acciones.")+
 '<div class="metric-strip spaced">'+metric("Último cambio entre fixings",formatPct(change))+
 metric("Primera fecha de muestra",history[0].date)+
 metric("Instrumento", "EUR/USD · 1 EUR en USD")+
 metric("Trazabilidad","SHA-256 publicado")+'</div>'+
 '<div class="table-scroll table-compact"><table><thead><tr><th>Fecha BCE</th><th class="number">USD por 1 EUR</th><th>Clase</th></tr></thead><tbody>'+
 history.slice(-12).reverse().map(row=>'<tr><td>'+esc(row.date)+'</td><td class="number">'+esc(row.usd_per_eur)+'</td><td>Referencia oficial · no transable</td></tr>').join("")+'</tbody></table></div>'+
 '<p class="table-note">Huella SHA-256 de la respuesta oficial: <code>'+esc(d.source_sha256)+'</code>. <a href="'+source+'" target="_blank" rel="noopener noreferrer">Consultar fuente BCE</a> · <a href="./data/official-fx.json" target="_blank" rel="noopener noreferrer">Ver dataset publicado</a>. Reutilización de estadísticas públicas con atribución al BCE.</p>';
}
function officialYieldPanel(){
 const title=head("TIPOS DE INTERÉS · BCE","Curva AAA de deuda soberana a 10 años","Rentabilidad spot modelizada, nominal y compuesta continuamente para deuda soberana AAA de la zona euro. Referencia de investigación macroeconómica, no bono concreto ni tasa para valorar automáticamente acciones.");
 const uri="https://data-api.ecb.europa.eu/service/data/YC/B.U2.EUR.4F.G_N_A.SV_C_YM.SR_10Y?lastNObservations=60&format=csvdata";
 if(state.yieldStatus!=="ok"||!state.yieldCheck||!state.yieldDoc)
  return title+card('<h3>Serie no disponible o pendiente de validación</h3><p>No se muestra ninguna rentabilidad 10Y inventada. <a href="'+uri+'" target="_blank" rel="noopener noreferrer">Comprobar la fuente oficial del BCE</a>.</p>');
 const checked=state.yieldCheck,values=state.yieldDoc.observations,stale=checked.ageDays>4;
 return title+
 '<div class="source-health-strip"><div><span class="label">Tipo spot · AAA · 10 años</span><strong>'+esc(checked.ratePct.toFixed(3))+' % anual</strong><small>Fecha BCE: '+esc(checked.date)+'</small></div>'+
 '<div><span class="label">Número de observaciones</span><strong>'+checked.count+'</strong><small>Curva Svensson nominal</small></div>'+
 '<div><span class="label">Integridad</span><strong class="'+(stale?"perf-negative":"perf-positive")+'">'+(stale?"Desactualizada":"Origen comprobado")+'</strong><small>Recepción UTC: '+esc(checked.receivedAt)+'</small></div></div>'+
 disclaimer("La curva del BCE modeliza el rendimiento spot de emisores soberanos AAA. No equivale al rendimiento de un instrumento individual, no es tasa libre de riesgo garantizada y NO se introduce automáticamente en los descuentos de flujos, especialmente de empresas en USD.")+
 '<div class="table-scroll table-compact"><table><thead><tr><th>Fecha</th><th class="number">Tipo spot 10Y</th><th>Medición</th></tr></thead><tbody>'+
 values.slice(-10).reverse().map(x=>'<tr><td>'+esc(x.date)+'</td><td class="number">'+esc(x.yield_pct)+' %</td><td>Modelo AAA euro · BCE</td></tr>').join("")+'</tbody></table></div>'+
 '<p class="table-note">Source: ECB statistics · <a href="'+uri+'" target="_blank" rel="noopener noreferrer">Fuente original BCE</a> · <a href="./data/official-eur-yield.json" target="_blank" rel="noopener noreferrer">Datos y hash público</a> · SHA-256 <code>'+esc(checked.sourceSha)+'</code>.</p>';
}

function prospectiveForecastPanel(){
 const title=head("EXPERIMENTO PROSPECTIVO · REFERENCIAS BCE","Registro independiente de señales","Previsiones sobre el próximo fixing oficial EUR/USD, emitidas después de recibir el dato actual. Se evalúan cuando llega la siguiente referencia, sin reconstruir pronósticos a posteriori.");
 if(state.forecastStatus!=="ok"||!state.forecastSummary)
  return title+card('<h3>'+esc(state.forecastStatus==="pending"?"Comprobando el diario de investigación":"Registro no disponible o no verificable")+'</h3><p>Las previsiones y las puntuaciones permanecen ocultas sin un registro público validado. No se reconstruyen sesiones pasadas ni se crean rentabilidades de inversión ficticias.</p>');
 const summary=state.forecastSummary,rows=summary.rows;
 if(!rows.length)
  return title+card('<h3>Pendiente de primera emisión programada</h3><p>El libro ya está versionado y vacío deliberadamente. La primera ejecución institucional registrará solo una previsión pendiente; la exactitud no puede calcularse hasta observar un fixing posterior. No existen resultados prospectivos históricos previos.</p>'+
   '<p class="small-note">Proceso independiente de lunes a viernes: <a href="https://github.com/idealab2026/laboratorio-cuantitativo/actions/workflows/fx-ledger.yml" target="_blank" rel="noopener noreferrer">consultar ejecuciones del diario institucional</a>.</p>');
 const errors=summary.modelMAE;
 const measure=key=>errors[key]===null?"N/D":errors[key].toFixed(6)+" USD/EUR";
 return title+
 '<div class="source-health-strip">'+
 '<div><span class="label">Señales emitidas</span><strong>'+summary.issuedCount+'</strong><small>Tras adquirir una referencia oficial</small></div>'+
 '<div><span class="label">Señales resueltas</span><strong>'+summary.resolvedCount+'</strong><small>Confirmadas con fixing posterior</small></div>'+
 '<div><span class="label">Pendientes</span><strong>'+summary.unresolvedCount+'</strong><small>Nunca se contabilizan como aciertos</small></div></div>'+
 (summary.invalidatedCount?disclaimer("Control de calidad: "+summary.invalidatedCount+" señal(es) anulada(s) por invertir el orden de las observaciones al calcular el primer pronóstico. Se conserva la evidencia original y la invalidación; no se puntúa."):"")+
 disclaimer("Fuente: ECB statistics. Estadísticas de pronóstico en unidades USD/EUR; MAE no mide rentabilidad, riesgo, ejecución ni alfa. El hash de eventos se valida en CI y se ancla al historial institucional de Git.")+
 '<div class="metric-strip spaced">'+metric("MAE · Sin cambio",measure("unchanged"))+
 metric("MAE · Momentum 1",measure("momentum_1"))+metric("MAE · Reversión 1",measure("reversal_1"))+
 metric("Horizonte", "Siguiente fixing oficial")+metric("Anuladas",String(summary.invalidatedCount))+'</div>'+
 '<div class="table-scroll table-compact"><table><thead><tr><th>Emisión: fecha fixing</th><th>Registrado UTC</th><th class="number">Referencia inicial</th><th class="number">Sin cambio</th><th class="number">Momentum</th><th class="number">Reversión</th><th>Evaluación</th><th class="number">Referencia posterior</th></tr></thead><tbody>'+
 rows.slice(-20).reverse().map(row=>{
  const i=row.issued,o=row.settled,invalid=row.invalidated;
  return '<tr><td>'+esc(i.fixing_date)+'</td><td>'+esc(i.recorded_at_utc)+'</td><td class="number">'+esc(i.observed_rate)+'</td>'+
   '<td class="number">'+esc(i.predictions.unchanged)+'</td><td class="number">'+esc(i.predictions.momentum_1)+'</td><td class="number">'+esc(i.predictions.reversal_1)+'</td>'+
   '<td>'+esc(invalid?"ANULADA · error de fórmula":o?"Evaluado · "+o.realized_fixing_date:"Pendiente · sin resultado")+'</td><td class="number">'+esc(o?o.realized_rate:"N/D")+'</td></tr>';
 }).join("")+'</tbody></table></div>'+
 '<p class="table-note">Registro completo: <a href="./data/fx-forecast-ledger.json" target="_blank" rel="noopener noreferrer">JSON de eventos y hashes</a>. No son operaciones financieras y no se incorporan a la clasificación de las 23 estrategias.</p>';
}

/**
 * GitHub Actions session health, NOT the individual paper trading ledger.
 * A workflow shared by 9 slots can report 9 affected algorithms, while the
 * source badge discloses that all share one execution event.
 */
const monitoringTabs=[["today","Sesión de hoy"],["history","Histórico"]];
const liveJobCache=new Map();
let liveSessionData=null, liveSessionRequest=null, liveLastRequest=0;
const operationHistoryActive=()=>state.view==="monitoring"&&state.monitoringTab==="operations";
const liveSessionActive=()=>state.view==="monitoring"&&state.monitoringTab==="today";
const dailyHistoryActive=()=>state.view==="monitoring"&&state.monitoringTab==="daily";
const currentSession=()=>sessionToday(state.executionHistory?.live_plan);
const SIGNAL_REFRESH_MS=60_000;
const signalNames={buy:"Comprar",sell:"Vender",hold:"Mantener",rebalance:"Rebalancear"};
let signalFeed=null,signalFeedError=false,signalRequest=null,signalChecked=0,signalSlot="IL-038",signalPlanDate=null;
// A fetch check is not a market-data publication. Keep separate source and check clocks.
const signalRefresh={state:"idle",at:null};


const signalDate=d=>typeof d==="string"&&/^\d{4}-\d{2}-\d{2}$/.test(d);
function verifyLiveSignals(doc){
 const validDate=d=>d===null||signalDate(d);
 const validPrice=p=>p===null||typeof p==="number"&&Number.isFinite(p)&&p>0;
 const validFunding=o=>(o.funding===undefined||["cash_reserved","conditional_on_sales","rebalance_cash","available_at_execution"].includes(o.funding))&&
   (o.estimated_budget===undefined||Number.isFinite(o.estimated_budget)&&o.estimated_budget>0);
 const validCash=v=>typeof v==="number"&&Number.isFinite(v)&&v>=0&&v<1e8;
 if(doc?.schema!=="midas_execution_signals_v1"||!Number.isFinite(Date.parse(doc.published_at_utc))||
    !doc.tracks||Object.keys(doc.tracks).length!==37||!doc.tracks["IL-057"]||!doc.tracks["IL-068"])throw Error("Registro de señales incompleto");
 for(const [id,track] of Object.entries(doc.tracks)){
  // The transport still includes the nine archived books for historical
  // compatibility. They are never exposed to the current trading workspace.
  if((strategyCompetitionPhase(id)!=="active"&&!/^IL-0(?:2[89]|3[0-6])$/.test(id))||typeof track.label!=="string"||track.label.length>160||
     !["recorded","paused","unavailable"].includes(track.status)||![null,"USD","EUR"].includes(track.currency)||
     !validDate(track.session)||!validDate(track.decision_session)||
     !Array.isArray(track.signals)||!Array.isArray(track.executions))throw Error("Cartera de señales no verificable");
  for(const signal of track.signals){
   if(!/^[A-Z0-9.-]{1,14}$/.test(signal.ticker)||!Object.hasOwn(signalNames,signal.action)||
      !validDate(signal.decision_session)||!validDate(signal.target_session)||!validPrice(signal.limit_price)||!validFunding(signal)||
      !(signal.target_weight===null||Number.isFinite(signal.target_weight)&&signal.target_weight>=0&&signal.target_weight<=1))
    throw Error("Señal no verificable");
  }
  if(track.cash_decisions!==undefined&&(!Array.isArray(track.cash_decisions)||track.cash_decisions.length>512||
     track.cash_decisions.some(r=>!r||!signalDate(r.date)||!validSignalTicker(r.ticker)||
       !["execution","preflight"].includes(r.stage)||!["insufficient_cash","below_minimum_notional",
       "insufficient_cash_preflight","below_minimum_notional_preflight","no_verified_sale_to_free_slot_preflight"].includes(r.reason)||
       !validCash(r.required_cash)||!validCash(r.available_cash)||
       r.estimated_sale_proceeds!==undefined&&!validCash(r.estimated_sale_proceeds))))
   throw Error("Diagnóstico de efectivo no verificable");
  if((track.pause_date!==undefined&&!validDate(track.pause_date))||
     (track.pause_reason!==undefined&&![null,"missing_ohlc","unreconciled_session","expired_open"].includes(track.pause_reason)))
   throw Error("Pausa de la cartera no verificable");
  const coverage=track.analysis_coverage;
  if(coverage!=null&&(!signalDate(coverage.date)||!["eligible","features","evaluated","scored"].includes(coverage.stage)||
     !Number.isInteger(coverage.eligible)||!Number.isInteger(coverage.total)||coverage.eligible<0||
     coverage.eligible>coverage.total||coverage.total>1000))
   throw Error("Cobertura de análisis no verificable");
  const monitor=track.monitor;
  if(monitor!==undefined&&monitor!==null){
   if(id!=="IL-039"||monitor.mode!=="monthly_signal_daily_mark"||
      monitor.source!=="buy_the_dip_state/ledger.json"||
      !signalDate(monitor.asof)||monitor.asof!==track.session||
      !Number.isFinite(monitor.nav)||monitor.nav<=0||
      !Number.isFinite(monitor.cash)||monitor.cash<0||monitor.cash>monitor.nav||
      !Array.isArray(monitor.held_tickers)||monitor.held_tickers.length>10||
      monitor.held_tickers.some(t=>!validSignalTicker(t))||
      monitor.held_tickers.join("|")!==[...new Set(monitor.held_tickers)].sort().join("|")||
      !validDate(monitor.last_signal_session)||!validDate(monitor.last_fill_session)||
      !Number.isInteger(monitor.pending_count)||monitor.pending_count<0||monitor.pending_count>10)
    throw Error("Estado paper de Buy The Dip no verificable");
   const run=monitor.last_run;
   if(run!==null&&(typeof run!=="object"||!Number.isSafeInteger(run.run_id)||run.run_id<=0||
      !["success","failure","skipped"].includes(run.outcome)||
      !Number.isFinite(Date.parse(run.recorded_at_utc))))
    throw Error("Ejecución de Buy The Dip no verificable");
   const replay=monitor.verified_replay;
   if(replay!=null&&(!run||run.outcome!=="failure"||replay.status!=="verified_noop"||
      replay.session!==monitor.asof||!Number.isSafeInteger(replay.run_id)||replay.run_id<=0||
      !Number.isFinite(Date.parse(replay.recorded_at_utc))||
      Date.parse(replay.recorded_at_utc)<=Date.parse(run.recorded_at_utc)))
    throw Error("Reconciliación de Buy The Dip no verificable");
  }

  const universe=track.universe_review;
  if(universe!==undefined&&universe!==null){
   if(id!=="IL-039"||universe.schema!=="btd_monthly_universe_v1"||
      !["complete","historical_partial"].includes(universe.mode)||
      !signalDate(universe.decision_session)||universe.decision_session!==track.analysis?.date||
      !["contemporaneous_review","archived_selected_only"].includes(universe.source)||
      !universe.coverage||universe.coverage.universe!==503||
      ![universe.coverage.price_usable,universe.coverage.scored,
        universe.coverage.eligible,universe.coverage.selected].every(x=>Number.isInteger(x)&&x>=0&&x<=503)||
      universe.coverage.eligible>universe.coverage.scored||
      universe.coverage.scored>universe.coverage.price_usable||
      !Array.isArray(universe.rows)||universe.rows.length!==503)throw Error("Universo mensual de Buy The Dip no verificable");
   const tickers=new Set();
   const allowed=new Set(["selected","eligible_not_selected","rules_rejected",
      "missing_price","missing_fundamentals","missing_features","historical_detail_missing"]);
   const validScore=x=>x===null||typeof x==="number"&&Number.isFinite(x)&&x>=0&&x<=100;
   const validWeight=x=>x===null||typeof x==="number"&&Number.isFinite(x)&&x>=0&&x<=1;
   const validReason=new Set(["survival","valuation","quality","catalysts",
      "opportunity","composite","other_entry_rule"]);
   let selected=0,known=0,eligible=0;
   for(const row of universe.rows){
    if(!validSignalTicker(row.ticker)||tickers.has(row.ticker)||
       typeof row.name!=="string"||row.name.length>130||
       typeof row.sector!=="string"||row.sector.length>90||
       !allowed.has(row.status)||!["selected","historical_detail_missing"].includes(row.status)&&universe.mode==="historical_partial"||
       ![row.score,row.valuation,row.quality,row.allocation,row.dislocation].every(validScore)||
       !validWeight(row.weight)||!(row.catalysts===null||Number.isInteger(row.catalysts)&&row.catalysts>=0&&row.catalysts<=5)||
       !(row.eligible===null||typeof row.eligible==="boolean")||
       !Array.isArray(row.reasons)||row.reasons.length>8||
       row.reasons.some(code=>!validReason.has(code))||
       row.status==="selected"&&row.weight===null||
       row.status!=="selected"&&row.weight!==null)throw Error("Fila del universo Buy The Dip no verificable");
    tickers.add(row.ticker);
    if(row.status==="selected")selected++;
    if(["selected","eligible_not_selected","rules_rejected"].includes(row.status))known++;
    if(row.eligible===true)eligible++;
   }
   if(selected!==universe.coverage.selected||(
      universe.mode==="complete"&&(known!==universe.coverage.scored||eligible!==universe.coverage.eligible))||
      (universe.mode==="historical_partial"&&
        (known!==selected||universe.source!=="archived_selected_only")))throw Error("Cobertura individual incoherente con el libro mensual");
  }

  const trace=track.analysis;
  if(trace!=null&&(!signalDate(trace.date)||!["classic","ahp","monthly"].includes(trace.method)||
    !(trace.excluded===null||Number.isSafeInteger(trace.excluded)&&trace.excluded>=0)||
    !Array.isArray(trace.rows)||trace.rows.length>600||trace.rows.some(row=>!Array.isArray(row)||row.length!==3||
      !validSignalTicker(row[0])||!Object.hasOwn(terminalLabels,row[1])||!Array.isArray(row[2])||
      row[2].some(check=>!Object.hasOwn(terminalRules,check)))))
   throw Error("Registro de análisis no verificable");
  if(trace?.ratios!==undefined&&(!trace.ratios||typeof trace.ratios!=="object"||
     Array.isArray(trace.ratios)||Object.entries(trace.ratios).some(([ticker,values])=>
      !validSignalTicker(ticker)||!values||typeof values!=="object"||Array.isArray(values)||
      Object.entries(values).some(([key,value])=>!Object.hasOwn(terminalRules,key)||
       !Number.isFinite(value)||value<0||value>1))))
   throw Error("Indicadores del análisis no verificables");
  if(track.order_incidents!==undefined){
   const amount=n=>n===null||Number.isFinite(n)&&n>=0&&n<1e8;
   if(!Array.isArray(track.order_incidents)||track.order_incidents.length>2000||
      track.order_incidents.some(o=>!o||!signalDate(o.date)||!validSignalTicker(o.ticker)||
       !["buy","sell"].includes(o.side)||!["insufficient_cash","below_minimum_notional","unavailable_observed_quote"].includes(o.reason)||
       !Number.isFinite(Date.parse(o.recorded_at_utc))||
       ![o.required_cash,o.available_cash,o.minimum_notional].every(amount)||
       o.reason==="insufficient_cash"&&(o.required_cash===null||o.available_cash===null||o.required_cash<=o.available_cash)||
       o.reason==="below_minimum_notional"&&(o.required_cash===null||o.minimum_notional===null||o.required_cash>=o.minimum_notional)))
    throw Error("Incidencias de apertura no verificables");
  }
  for(const fill of track.executions){
   if(!/^[A-Z0-9.-]{1,14}$/.test(fill.ticker)||!["buy","sell"].includes(fill.action)||
      !validPrice(fill.price)||!validDate(fill.decision_session))throw Error("Operación no verificable");
   if(fill.contingency!==undefined){
    const c=fill.contingency;
    if(!/^IL-0(?:19|2[0-7])$/.test(id)||fill.action!=="sell"||!c||
       c.policy!=="weekly_exit_contingency_v1"||c.scheduled_session!==track.session||
       !signalDate(c.scheduled_session)||!Number.isFinite(Date.parse(c.recorded_at_utc))||
       !["verified_common_raw_close","independent_exact_raw_close"].includes(c.source)||
       !/^[a-f0-9]{64}$/.test(c.bar_sha256)||!validPrice(c.raw_close)||c.raw_close===null||
       !Number.isFinite(fill.quantity)||fill.quantity<=0||!Number.isFinite(fill.fee)||fill.fee<0||
       fill.price===null||fill.price>c.raw_close)throw Error("Contingencia semanal no verificable");
   }
  }
 }
 for(const [day,plan] of Object.entries(doc.opening_plans||{})){
  if(!signalDate(day)||!signalDate(plan.previous_session)||plan.previous_session>=day||
     !Number.isFinite(Date.parse(plan.opens_at))||!/^([a-f0-9]{40})$/.test(plan.source_commit))
   throw Error("Fecha del plan no verificable");
  for(const [id,track] of Object.entries(plan.tracks)){
   if(!doc.tracks[id]||!["recorded","paused","stale","archived","unavailable"].includes(track.status)||
      !validDate(track.session)||!Array.isArray(track.orders)||!Array.isArray(track.holdings)||
      !Number.isSafeInteger(track.undated)||track.undated<0||
      track.holdings.some(t=>!validSignalTicker(t))||track.orders.some(o=>!validSignalTicker(o.ticker)||
       !["buy","sell","rebalance"].includes(o.action)||!signalDate(o.decision_session)||
       o.decision_session>=day||o.target_session!==day||!validPrice(o.limit_price)||!validFunding(o)||
       !(o.target_weight===null||Number.isFinite(o.target_weight)&&o.target_weight>=0&&o.target_weight<=1)))
    throw Error("Plan de apertura no verificable");
  }
 }
 return doc;
}
function activeSignalsOnly(doc){
 const active=([id])=>strategyCompetitionPhase(id)==="active";
 return {...doc,tracks:Object.fromEntries(Object.entries(doc.tracks).filter(active)),
  opening_plans:Object.fromEntries(Object.entries(doc.opening_plans||{}).map(([day,plan])=>
   [day,{...plan,tracks:Object.fromEntries(Object.entries(plan.tracks).filter(active))}]))};
}
const validSignalTicker=t=>typeof t==="string"&&/^[A-Z0-9.-]{1,14}$/.test(t);
function renderSignalRows(rows,currency,executed){
 const money=value=>value===null||!currency?"N/D":
  new Intl.NumberFormat("es-ES",{style:"currency",currency,currencyDisplay:"code"}).format(value);
 const percent=new Intl.NumberFormat("es-ES",{style:"percent",maximumFractionDigits:2});
 return '<table class="midas-signal-table"><thead><tr><th scope="col">Activo</th><th scope="col">Decisión</th><th scope="col">'+
  (executed?'Precio simulado':'Precio o peso objetivo')+'</th></tr></thead><tbody>'+
  rows.map(row=>{
   const label=executed?(row.contingency?"Venta de contingencia · OHLC":row.action==="buy"?"Compra registrada":"Venta registrada"):signalNames[row.action];
   const timing=executed?(row.decision_session?"Señal del "+shortPaperDate(row.decision_session):"Operación del diario paper"):
    row.action==="hold"?"Posición abierta sin orden pendiente":
    (row.decision_session?"Señal del "+shortPaperDate(row.decision_session)+" · ":"")+
    (row.target_session?"Apertura prevista del "+shortPaperDate(row.target_session):"Orden pendiente en el diario");
   const funding=executed?"":({
    cash_reserved:"Efectivo reservado al cierre",
    conditional_on_sales:"Condicionada a ventas o liquidez efectiva",
    rebalance_cash:"Objetivo de rebalanceo · dimensionado tras ventas",
    available_at_execution:"Dimensionado con efectivo disponible al ejecutar"
   })[row.funding]||"";
   const value=executed?money(row.price):row.limit_price!==null?money(row.limit_price):
    Number.isFinite(row.estimated_budget)?money(row.estimated_budget):
    row.target_weight!==null?percent.format(row.target_weight):
    row.action==="hold"?"—":"Por determinar";
   return '<tr><th scope="row">'+esc(row.ticker)+'</th><td><strong class="audit-'+esc(row.action)+'">'+esc(label)+'</strong><small>'+
    esc(timing)+(funding?' · '+esc(funding):'')+'</small></td><td>'+esc(value)+'</td></tr>';
  }).join("")+'</tbody></table>';
}
function openingPlanDay(){
 const days=Object.keys(signalFeed?.opening_plans||{}).sort();
 if(days.includes(signalPlanDate))return signalPlanDate;
 const nyDate=new Intl.DateTimeFormat("sv-SE",{timeZone:"America/New_York",dateStyle:"short"}).format(new Date());
 return days.filter(day=>day<=nyDate).at(-1)||days[0];
}
function openingPlanOptions(){
 const selected=openingPlanDay();
 return Object.keys(signalFeed?.opening_plans||{}).sort().reverse().map(day=>
  '<option value="'+esc(day)+'"'+(day===selected?' selected':'')+'>'+esc(shortPaperDate(day))+'</option>').join("");
}
function cashDecisionsHTML(track,day,previous){
 const rows=(track.cash_decisions||[]).filter(r=>r.stage==="execution"?r.date===day:r.date===previous);
 if(!rows.length)return "";
 const money=n=>new Intl.NumberFormat("es-ES",{style:"currency",currency:track.currency||"USD",currencyDisplay:"code"}).format(n);
 const label={insufficient_cash:"Efectivo insuficiente al ejecutar",
  insufficient_cash_preflight:"Efectivo insuficiente antes de ordenar",
  below_minimum_notional:"Importe inferior al mínimo",
  below_minimum_notional_preflight:"Importe inferior al mínimo antes de ordenar",
  no_verified_sale_to_free_slot_preflight:"Sin venta verificable para liberar posición"};
 return '<h4>Señales descartadas y órdenes no ejecutadas</h4><table class="midas-signal-table"><thead><tr><th>Activo</th><th>Motivo</th><th>Necesario</th><th>Efectivo disponible</th></tr></thead><tbody>'+
  rows.map(r=>'<tr><th scope="row">'+esc(r.ticker)+'</th><td>'+esc(r.stage==="preflight"?"Señal descartada":"Orden rechazada")+'<small>'+esc(label[r.reason]||r.reason)+
    (r.estimated_sale_proceeds>0?' · Ventas estimadas: '+esc(money(r.estimated_sale_proceeds)):'')+
    '</small></td><td>'+esc(money(r.required_cash))+'</td><td>'+esc(money(r.available_cash))+'</td></tr>').join("")+'</tbody></table>';
}
function openingPlanContent(track){
 const day=openingPlanDay(), plan=signalFeed.opening_plans[day];
 const entry=plan.tracks[signalSlot];
 const marketTime=new Intl.DateTimeFormat("es-ES",{timeStyle:"short",timeZone:"Europe/Madrid"})
  .format(new Date(plan.opens_at));
 const before=Date.parse(signalFeed.published_at_utc)<Date.parse(plan.opens_at);
 const notes={
  archived:"El libro está archivado. No hay un plan operativo para esta sesión.",
  unavailable:"No hay un diario verificable para esta estrategia y sesión.",
  stale:"El diario no incorpora la sesión anterior. El plan puede estar incompleto.",
  paused:"El diario estaba pausado. El plan puede estar incompleto."
 };
 const note=entry?notes[entry.status]:notes.unavailable;
 return '<h4>Plan para la apertura del '+esc(shortPaperDate(day))+'</h4>'+
  '<p class="midas-signal-meta">Apertura a las '+esc(marketTime)+' (Madrid) · '+
  (before?'Último plan publicado antes de abrir. Puede actualizarse.':'Reconstruido del diario guardado antes de abrir.')+
  (entry?.session?' Diario hasta el '+esc(shortPaperDate(entry.session))+'.':"")+'</p>'+
  (note?'<p class="monitoring-explanation">'+esc(note)+'</p>':"")+
  (entry?.orders.length?renderSignalRows(entry.orders,track.currency,false):
   !note&&!entry?.undated?'<p class="monitoring-explanation">Sin órdenes previstas para esta apertura.</p>':"")+
  (signalSlot==="IL-042"&&entry?.orders.length?'<p class="monitoring-explanation">TimesFM diario prevé cerrar al final de la sesión las posiciones que consiga abrir.</p>':"")+
  (entry?.undated?'<p class="monitoring-explanation">Hay órdenes pendientes sin una fecha de ejecución verificable para esta apertura.</p>':"")+
  cashDecisionsHTML(track,day,plan.previous_session)+
  (entry?.holdings.length&&!["archived","unavailable"].includes(entry.status)?
   '<details class="midas-signal-holdings"><summary>Posiciones del diario sin orden pendiente · '+entry.holdings.length+'</summary>'+
   renderSignalRows(entry.holdings.map(ticker=>({ticker,action:"hold",limit_price:null,target_weight:null})),
    track.currency,false)+'</details>':"");
}
function liveSignalsContent(){
 const track=signalFeed?.tracks[signalSlot];
 if(!track)return '<p class="monitoring-explanation" role="status">'+
  (signalFeedError?"El registro de señales no está disponible. Usa «Actualizar» para volver a consultarlo.":"Consultando el diario de señales…")+'</p>';
 const published=new Intl.DateTimeFormat("es-ES",{dateStyle:"short",timeStyle:"short",timeZone:"Europe/Madrid"})
  .format(new Date(signalFeed.published_at_utc));
 const pending=track.signals.filter(row=>row.action!=="hold");
 const holdings=track.signals.filter(row=>row.action==="hold");
 const plan=openingPlanDay();
 return '<p class="midas-signal-meta" role="status">Publicado '+esc(published)+' (Madrid)'+
  (signalFeedError?' · Se muestra la última copia disponible':"")+'</p>'+
  (plan?openingPlanContent(track):'<h4>Órdenes pendientes del último diario</h4>'+
   (pending.length?renderSignalRows(pending,track.currency,false):'<p class="monitoring-explanation">El diario no muestra órdenes pendientes.</p>')+
   (holdings.length?'<details class="midas-signal-holdings"><summary>Posiciones del diario sin orden pendiente · '+holdings.length+'</summary>'+
    renderSignalRows(holdings,track.currency,false)+'</details>':""))+
  '<h4>Operaciones registradas'+(track.session?' el '+esc(shortPaperDate(track.session)):"")+'</h4>'+
  (track.executions.length?renderSignalRows(track.executions,track.currency,true):
   '<p class="monitoring-explanation">No hay compras ni ventas individuales documentadas para esa sesión.</p>');
}
function liveSignalOptions(){
 return Object.entries(signalFeed?.tracks||{}).map(([id,track])=>
  '<option value="'+esc(id)+'"'+(signalSlot===id?' selected':'')+'>'+esc(id+' · '+track.label)+'</option>').join("");
}
function liveSignalsPanel(){
 const options=liveSignalOptions();
 return '<section class="midas-live-signals" aria-labelledby="midas-signal-title">'+
  '<div class="daily-ledger-header"><h3 id="midas-signal-title">Señales de los algoritmos</h3>'+
  '<button type="button" class="outline-btn" data-action="live-signals-refresh">Actualizar señales</button></div>'+
  '<p class="monitoring-explanation">Consulta qué tenía previsto cada estrategia para una apertura y qué operaciones simuladas se registraron después. El diario se consulta cada minuto con esta vista abierta. La vista cubre 26 carteras activas del catálogo con diario; las demás estrategias del catálogo no tienen plan disponible aquí.</p>'+
  '<div id="midas-opening-date-control" class="monitoring-operation-controls"'+(openingPlanDay()?"":' hidden')+'>'+
  '<label for="midas-opening-date">Sesión prevista</label><select id="midas-opening-date">'+openingPlanOptions()+'</select></div>'+
  '<div class="monitoring-operation-controls"><label for="live-signal-algorithm">Algoritmo</label>'+
  '<select id="live-signal-algorithm"'+(options?"":' disabled')+'>'+
  (options||'<option>Consultando algoritmos…</option>')+'</select></div>'+
  '<div id="midas-signal-content">'+liveSignalsContent()+'</div></section>';
}
async function refreshLiveSignals(force=false){
 const room=tradingRoomActive();
 const interval=room?TRADING_REFRESH_MS:SIGNAL_REFRESH_MS;
 if((!liveSessionActive()&&!room)||document.hidden||(!force&&Date.now()-signalChecked<interval))return;
 if(signalRequest){
  // A manual click during automatic polling still receives visible feedback;
  // the in-flight request will complete and report the result.
  if(force&&room){signalRefresh.state="checking";paintTradingRefresh();}
  return;
 }
 signalChecked=Date.now();
 const previous=signalFeed,failed=signalFeedError;
 if(force&&room){signalRefresh.state="checking";paintTradingRefresh();}
 try{
  signalRequest=fetch("./data/execution-signals.json",{cache:"no-store"});
  const response=await signalRequest;
  if(!response.ok)throw Error("Registro no publicado");
  const next=activeSignalsOnly(verifyLiveSignals(await response.json()));
  const newer=!previous||Date.parse(next.published_at_utc)>Date.parse(previous.published_at_utc);
  if(newer)signalFeed=next;
  signalFeedError=false;
  signalRefresh.state=!previous?"loaded":newer?"updated":"unchanged";
 }catch{
  signalFeedError=true;
  signalRefresh.state="error";
 }finally{
  signalRequest=null;
  signalRefresh.at=Date.now();
  void refreshOperationalClock(force);
  if(room)void loadGSQuantPaper();
  if(liveSessionActive())paintLiveSession();
  if(previous!==signalFeed||failed!==signalFeedError||$("trading-date")?.value!==tradingDay())paintTradingRoom();
  paintTradingRefresh();
  const picker=$("live-signal-algorithm"),content=$("midas-signal-content");
  if(picker&&signalFeed&&(!previous||picker.disabled)){
   picker.innerHTML=liveSignalOptions();
   picker.disabled=false;
  }
  if(content&&(previous?.published_at_utc!==signalFeed?.published_at_utc||failed!==signalFeedError)){
   const dateControl=$("midas-opening-date-control"),datePicker=$("midas-opening-date");
   if(dateControl&&datePicker){
    dateControl.hidden=!openingPlanDay();
    datePicker.innerHTML=openingPlanOptions();
   }
   const open=content.querySelector(".midas-signal-holdings")?.open;
   content.innerHTML=liveSignalsContent();
   const details=content.querySelector(".midas-signal-holdings");
   if(details&&open)details.open=true;
  }
 }
}
const TRADING_REFRESH_MS=30_000;
let operationClock=null,operationClockChecked=0,operationClockError=false,operationClockRequest=null;
async function refreshOperationalClock(force=false){
 if((!tradingRoomActive()&&!liveSessionActive()&&!operationHistoryActive())||document.hidden||operationClockRequest||
    !force&&Date.now()-operationClockChecked<TRADING_REFRESH_MS)return;
 operationClockChecked=Date.now();
 const previous=operationClock;
 try{
  operationClockRequest=readOperationalClock(fetch,operationClock);
  operationClock=await operationClockRequest;operationClockError=false;
 }catch{operationClockError=true;}
 finally{
  operationClockRequest=null;
  if(tradingRoomActive()&&(tradingDesk.phase==="fills"||terminalState.mode==="terminal"))paintTradingRoom();
  else if(operationHistoryActive()&&state.data){
   if(previous?.session!==operationClock?.session||
      JSON.stringify(previous?.debate)!==JSON.stringify(operationClock?.debate)||
      JSON.stringify(previous?.gs_lanes)!==JSON.stringify(operationClock?.gs_lanes)){
    render();
    if(previous)void loadGSQuantPaper();
   }
  }
  else paintOperationalClock();
  if(liveSessionActive())paintLiveSession();
 }
}
function operationalClockStatus(doc, session, now, fetchFailed=false){
 const stamp=Date.parse(doc.checked_at_utc);
 const valid=Number.isFinite(stamp)&&stamp<=now;
 const age=valid?Math.floor((now-stamp)/60000):null;
 if(doc.session!==session.date)return {label:"Sin actividad acreditada hoy",age};
 if(!valid)return {label:"Hora del control no acreditada",age};
 if(fetchFailed)return {label:"No se pudo actualizar el control",age};
 if(session.phase==="open"&&age>=30)return {label:"Control intradía retrasado",age};
 if(doc.quote_budget?.provider_status==="rate_limited")
  return {label:"Control degradado · límite de Yahoo",age};
 if(session.phase==="before")return {label:"Preapertura",age};
 if(session.phase==="open"&&stamp<session.open)return {label:"Pendiente del primer control intradía",age};
 if(session.phase==="unavailable")return {label:"Control registrado · calendario sin verificar",age};
 return {label:"Último control registrado",age};
}
function paintOperationalClock(day=tradingDay()){
 const node=$("trading-operational-clock");
 if(!node)return;
 const html=operationalClockHTML(day);
 if(node.dataset.content===html)return;
 node.innerHTML=html;
 node.dataset.content=html;
}
function operationalClockHTML(day){
 const doc=operationClock;
 if(!day)return "";
 const clockTitle='<h3>Reloj operativo de MIDAS · '+esc(shortPaperDate(day))+'</h3>';
 if(!doc||doc.session!==day)return '<section class="midas-clock">'+clockTitle+'<p>'+
  (operationClockError?"No se pudo consultar el control operativo.":
   !doc?"Consultando el control operativo…":"Aún no hay un control publicado para esta sesión.")+
  (doc?.session?' Último control disponible: '+esc(shortPaperDate(doc.session))+'.':'')+
  '</p></section>';
 const session=currentSession();
 const isToday=session.date===day;
 const health=operationalClockStatus(doc,isToday?session:{date:day,phase:"closed"},
  Date.now(),operationClockError);
 const labels={before_open:"Apertura pendiente",source_stale_or_unavailable:"Sin libro vigente",
  exit_only_waiting_preclose:"Posiciones abiertas · salida pendiente",
  active_no_orders:"Operativo · sin operaciones previstas",partial_data:"Esperando cotizaciones",
  prices_observed_not_settled:"Señales con precios observados (sin liquidar)",
  native_forward_settled:"Compra/venta paper liquidada en cartera oficial",
  opening_window_missed:"Apertura vencida · orden paper no ejecutada"};
 const clock=doc.checked_at_utc&&Number.isFinite(Date.parse(doc.checked_at_utc))?
  madridDateTime.format(new Date(doc.checked_at_utc))+" Madrid":"Sin ejecución acreditada";
 const entries=Object.entries(doc.slots).sort(([a],[b])=>a.localeCompare(b));
 const observations=entries.reduce((total,[,x])=>total+(x.observed||0),0);
 const planned=entries.reduce((total,[,x])=>total+(x.planned||0),0);
 const fresh=entries.filter(([,x])=>x.status!=="source_stale_or_unavailable").length;
 const budget=doc.quote_budget;
 const hasCoverage=Number.isSafeInteger(budget?.requested_symbols)&&Number.isSafeInteger(budget?.observed_symbols)&&
  budget.requested_symbols>=0&&budget.observed_symbols>=0&&budget.observed_symbols<=budget.requested_symbols;
 const missing=Array.isArray(budget?.missing_symbols)?budget.missing_symbols.filter(t=>typeof t==="string"&&/^[A-Z0-9.=-]{1,14}$/.test(t)):[];
 const coverage=hasCoverage?'<p>Cotizaciones válidas en el último control: <strong>'+
  esc(budget.observed_symbols+'/'+budget.requested_symbols)+'</strong>'+
  (missing.length?' · Ausentes: '+esc(missing.join(", ")):'')+
  (budget.provider_status==="rate_limited"?' · Proveedor limitado; consultas restantes interrumpidas':'')+'</p>':"";
 const tables=entries.map(([slot,lane])=>{
  const label=signalFeed?.tracks?.[slot]?.label||slot;
  const verifiedFills=Array.isArray(lane.fills)?lane.fills:[];
  const completed=lane.status==="native_forward_settled";
  const exitOnlyWaiting=lane.status==="exit_only_waiting_preclose"&&lane.exit_only_ready===true;
  const openingMissed=lane.status==="opening_window_missed";
  const weeklyExit=lane.weekly_exit_diagnostic;
  const exitAwaiting=lane.native_settlement==="awaiting_verified_weekly_exit_quotes"&&
   weeklyExit?.price_scope==="observed_preclose_paper_only";
  const exitMissing=Array.isArray(weeklyExit?.missing_tickers)?
   weeklyExit.missing_tickers.filter(t=>typeof t==="string"):[];
  const weeklyProgress=lane.weekly_exit_progress;
  const weeklyClosed=Array.isArray(weeklyProgress?.closed_tickers)?
   weeklyProgress.closed_tickers.filter(x=>typeof x==="string"):[];
  const weeklyRemaining=Array.isArray(weeklyProgress?.remaining_tickers)?
   weeklyProgress.remaining_tickers.filter(x=>typeof x==="string"):[];
  const weeklyProgressNotice=weeklyClosed.length?
   '<p role="status">Ventas semanales paper verificadas: '+weeklyClosed.map(esc).join(", ")+'. '+
   (weeklyRemaining.length?'Continúan abiertas por falta de salida verificada: '+
   weeklyRemaining.map(esc).join(", ")+'.':'Todas las posiciones de este ciclo están cerradas.')+
   ' Las operaciones pendientes no se simulan retroactivamente.</p>':"";
  const openingIsolation=lane.opening_quote_isolation;
  const unfilledOpens=Array.isArray(openingIsolation?.unfilled_tickers)?
   openingIsolation.unfilled_tickers.filter(x=>typeof x==="string"):[];
  const heldMissing=Array.isArray(openingIsolation?.missing_held_quotes)?
   openingIsolation.missing_held_quotes.filter(x=>typeof x==="string"):[];
  const isolatedNotice=(unfilledOpens.length||heldMissing.length)?
   '<p role="status">Apertura por acción: '+
   (unfilledOpens.length?'Órdenes sin ejecutar por falta de cotización: '+
   unfilledOpens.map(esc).join(", ")+'. ':'')+
   (heldMissing.length?'Posiciones sin precio actual para valoración: '+
   heldMissing.map(esc).join(", ")+'. ':'')+
   (["previous_verified_close_nav", "verified_previous_close_nav"].includes(openingIsolation?.sizing_reference)?
   'Las compras independientes usan el NAV verificado del cierre anterior solo como presupuesto; no es una valoración actual.':'')+
   '</p>':"";
  const exitNotice=exitAwaiting?'<p role="status">Salida semanal paper sin liquidar: '+
   esc(String(weeklyExit.valid_count))+'/'+esc(String(weeklyExit.required_count))+
   ' cotizaciones verificadas en la ventana de cierre.'+
   (exitMissing.length?' Sin precio válido: '+exitMissing.map(esc).join(", ")+'.':'')+
   ' Se mantienen las posiciones; no se simulan ventas a precios históricos.</p>':"";
  const missingQuotes=Array.isArray(lane.opening_quote_diagnostic?.missing_tickers_at_last_attempt)?
   lane.opening_quote_diagnostic.missing_tickers_at_last_attempt.filter(x=>typeof x==="string"):[];
  const exitOnlyNotice=exitOnlyWaiting?
   '<p role="status">Hay '+esc(String(lane.holdings_count??0))+
   ' posiciones paper todavía abiertas. Las entradas de esta estrategia están suspendidas; solo se permiten ventas con cotización contemporánea en la ventana de cierre. No son posiciones liquidables al precio de ayer.</p>':"";
  const missedNotice=openingMissed?'<p role="status">Apertura vencida: ninguna de las órdenes de apertura de esta cartera se ha liquidado.'+
   (missingQuotes.length?' Faltaron cotizaciones válidas: '+missingQuotes.map(esc).join(", ")+'.':"")+
   ' No se han generado operaciones retroactivas.</p>':"";
  const fillDetails=completed?'<div class="midas-native-fills"><strong>Liquidaciones reales de la cartera paper ('+
   (lane.fills_count??verifiedFills.length)+')</strong>'+
   (verifiedFills.length?'<table><thead><tr><th>Ticker</th><th>Operación</th><th>Acciones</th>'+
     '<th>Precio paper</th><th>Comisión</th><th>Observada a las</th></tr></thead><tbody>'+
     verifiedFills.map(fill=>'<tr><td>'+esc(fill.ticker)+'</td><td>'+esc(fill.side)+
     '</td><td>'+esc(fmt(fill.quantity))+'</td><td>'+esc(fmt(fill.price))+
     ' USD</td><td>'+esc(fmt(fill.fee))+' USD</td><td>'+
     esc(fill.observed_at_utc&&Number.isFinite(Date.parse(fill.observed_at_utc))?
       madridDateTime.format(new Date(fill.observed_at_utc))+" Madrid":"Sin marca verificable")+
     '</td></tr>').join("")+'</tbody></table>':'<p>Liquidación acreditada en el libro; no hay operaciones nuevas para este plan.</p>')+
    '</div>':"";
  const orderRows=(lane.orders||[]).map(o=>'<tr><td>'+esc(o.ticker)+'</td><td>'+
   esc(o.action==="buy"?"Compra":o.action==="sell"?"Venta":"Rebalanceo")+
   '</td><td>'+esc(o.signal_session||"N/D")+'</td><td>'+
   (o.scheduled_at_utc&&Number.isFinite(Date.parse(o.scheduled_at_utc))?
    esc(madridDateTime.format(new Date(o.scheduled_at_utc))+" Madrid"):"Sin horario acreditado")+
   '</td><td>'+
   (o.observed_price==null?"Sin cotización reciente":esc(fmt(o.observed_price))+" USD")+
   '</td><td>'+esc(o.observed_at_utc&&Number.isFinite(Date.parse(o.observed_at_utc))?
   madridDateTime.format(new Date(o.observed_at_utc))+" Madrid":"No observada")+
   '</td><td>'+esc(openingMissed?"Apertura vencida · no ejecutada":
      o.status==="price_observed"?"Cotización observada, no ejecutada":
      o.status==="limit_observed"?"Precio límite observado, no ejecutado":
      o.status==="limit_not_met"?"Límite sin cumplir":"Pendiente de precio")+
   '</td></tr>').join("");
  return '<details class="midas-clock-lane"'+(tradingFilter.slot===slot?' open':'')+'>'+
   '<summary><strong>'+esc(slot)+' · '+esc(label)+'</strong><span>'+
   esc(weeklyClosed.length?(weeklyRemaining.length?
    "Ventas semanales parciales · quedan posiciones abiertas":"Ventas semanales completadas"):
    exitAwaiting?"Salida semanal paper pendiente · no liquidada":
    firstSessionActivity(slot,doc,state.originalPaper)?.state||labels[lane.status]||lane.status)+
   '</span><small>'+(weeklyClosed.length?
    weeklyClosed.length+' ventas · '+weeklyRemaining.length+' pendientes':
    exitAwaiting?esc(String(weeklyExit.required_count))+' posiciones por cerrar':
    lane.observed+'/'+lane.planned+' señales con precio')+'</small></summary>'+
   missedNotice+exitOnlyNotice+exitNotice+weeklyProgressNotice+isolatedNotice+(orderRows?'<div class="midas-clock-tablewrap"><table><thead><tr><th>Ticker</th><th>Acción</th>'+
    '<th>Decisión</th><th>Momento objetivo</th><th>Precio observado</th><th>Hora de observación</th><th>Estado</th>'+
    '</tr></thead><tbody>'+orderRows+'</tbody></table></div>':
    (exitAwaiting||weeklyClosed.length||exitOnlyWaiting?"":'<p>Sin órdenes ejecutables registradas para esta apertura. '+
    esc(lane.source_session||"Libro de origen no acreditado")+'.</p>'))+fillDetails+'</details>';
 }).join("");
 return '<section class="midas-clock" aria-label="Reloj operativo para todos los algoritmos">'+
  '<div class="midas-clock-title">'+clockTitle+
  '<span>'+esc(health.label)+'</span></div>'+
  '<p>Última comprobación: '+esc(clock)+(isToday&&health.age!==null?' · Hace '+health.age+' min':'')+' · <strong>'+fresh+'</strong> motores con libro válido · '+
  '<strong>'+observations+'/'+planned+'</strong> señales con cotización observada.</p>'+
  coverage+
  '<p>Las decisiones se congelan antes de abrir. Cada algoritmo actúa solo cuando sus reglas generan órdenes. '+
  'Un precio observado no es una compra contabilizada: la liquidación sigue siendo responsabilidad del motor '+
  'y solo las operaciones verificadas entran en rentabilidad.</p>'+
  (tables||'<p>No se ha registrado todavía una sesión con ejecución forward verificada.</p>')+
  '<p class="midas-clock-note">Las cotizaciones gratuitas pueden ser tardías y GitHub Actions no garantiza '+
  'activación puntual. No hay bróker real ni ejecución retroactiva válida para el modo forward. '+
  '<a href="https://github.com/idealab2026/laboratorio-cuantitativo/actions/workflows/operational-clock.yml"'+
  ' target="_blank" rel="noopener noreferrer">Auditar ejecuciones del reloj</a>.</p></section>';
}
const tradingRoomActive=()=>state.view==="trading";
const tradingSides={all:"Todas",buy:"Compras",sell:"Ventas",rebalance:"Rebalanceos"};
const tradingFilter={date:null,slot:"",ticker:"",side:"all"};
const madridTime=new Intl.DateTimeFormat("es-ES",{timeStyle:"short",timeZone:"Europe/Madrid"});
const madridDateTime=new Intl.DateTimeFormat("es-ES",{dateStyle:"short",timeStyle:"short",timeZone:"Europe/Madrid"});

function tradingDay(){
 const days=Object.keys(signalFeed?.opening_plans||{}).sort();
 if(days.includes(tradingFilter.date))return tradingFilter.date;
 const today=new Intl.DateTimeFormat("sv-SE",{timeZone:"America/New_York",dateStyle:"short"}).format(new Date());
 return days.filter(day=>day<=today).at(-1)||days[0];
}
function tradingOptions(values,selected){
 return values.map(([value,label])=>'<option value="'+esc(value)+'"'+
  (value===selected?' selected':'')+'>'+esc(label)+'</option>').join("");
}
function tradingDates(){
 return tradingOptions(Object.keys(signalFeed?.opening_plans||{}).sort().reverse().map(day=>[day,shortPaperDate(day)]),tradingDay());
}
const gsSlot=id=>/^GS-(0[1-5]|SPY)$/.test(id||"");
// Presentation adapter only. The original verified feed and its certified
// execution policy are not changed. A signed target is not a broker order.
function gsTradingFeed(feed,doc,day){
 if(!feed||!doc)return feed;
 const tracks={...feed.tracks},plans=Object.fromEntries(Object.entries(feed.opening_plans||{}).map(([d,p])=>[d,{...p,tracks:{...p.tracks}}]));
 for(const [id,b] of Object.entries(doc.books)){
  const signals=[],executions=b.trades.filter(t=>t.date===day).map(t=>({
   ticker:t.ticker,action:t.shares>0?"buy":"sell",price:t.price,quantity:Math.abs(t.shares),
   target_weight:null,limit_price:null,gs_paper:true,gs_execution:t.execution,fee:t.fee
  }));
  tracks[id]={label:b.name,currency:"USD",session:b.history.some(p=>p.date===day)?day:b.last_session,
   status:b.status==="blocked"?"paused":"recorded",signals,executions,gs_paper:true};
  for(const signal of b.signals){
   const plan=plans[signal.target_session];
   const issued=Date.parse(signal.issued_at_utc),opens=Date.parse(plan?.opens_at);
   if(!plan||plan.previous_session!==signal.signal_session||
      !Number.isFinite(issued)||!Number.isFinite(opens)||issued>=opens)continue;
   const excluded=b.forward_executions?.[signal.target_session]?.excluded_targets||[];
   const targets=Object.entries(signal.weights).filter(([t])=>!gsSuspended(signal,t)&&!excluded.includes(t)).map(([ticker,weight])=>({
    ticker,action:"rebalance",target_weight:weight,limit_price:null,
    decision_session:signal.signal_session,target_session:signal.target_session,gs_paper:true
   }));
   if(!targets.length)continue;
   signals.push(...targets);
   plan.tracks[id]={status:"recorded",session:signal.signal_session,orders:targets,holdings:[],undated:0,gs_paper:true};
  }
 }
 return {...feed,tracks,opening_plans:plans};
}
// A fill can be settled before the closing NAV advances. Use the same
// receipt-backed timeline as the live session, without changing book dates.
function intradayTradingFeed(feed,clock,gs,session,now=Date.now()){
 if(!feed||!clock||!session||clock.session!==session.date||
    !Number.isFinite(session.open)||!Number.isFinite(session.close)||
    !/^[a-f0-9]{64}$/.test(clock.lock_sha256||"")||!/^[a-f0-9]{40}$/.test(clock.source_commit||""))return feed;
 const bySlot={};
 for(const row of buildIndividualTimelineRows(session,[],{clock,gs,signals:feed},now)){
  const track=feed.tracks[row.id];
  if(!track||track.session===session.date||!row.fills.length||
     row.fills.length!==row.confirmedCount)continue;
  const isGS=gsSlot(row.id);
  const marker=isGS?gs?.books?.[row.id]?.forward_executions?.[session.date]:
   clock.slots[row.id]?.native_marker;
  if(marker?.lock_sha256!==clock.lock_sha256||marker.source_commit!==clock.source_commit||
     (!isGS&&marker.session!==session.date))continue;
  if(!row.fills.every(f=>Number.isFinite(f.quantity)&&f.quantity>0&&
     Number.isFinite(f.price)&&f.price>0&&f.time<=Date.parse(clock.checked_at_utc)))continue;
  bySlot[row.id]=row.fills.map(f=>({
   ticker:f.ticker,action:f.side,price:f.price,quantity:f.quantity,fee:f.fee,
   observed_at_utc:new Date(f.time).toISOString(),
   ...(isGS?{gs_paper:true,gs_execution:"forward_observed_paper"}:{})
  }));
 }
 return {...feed,intraday:{date:session.date,bySlot}};
}
function tradingFeed(){
 const feed=gsTradingFeed(signalFeed,state.gsQuantPaper,tradingDay());
 return intradayTradingFeed(feed,operationClock,state.gsQuantPaper,currentSession());
}
function tradingAlgorithms(){
 return tradingOptions([["","Todos los algoritmos"],...Object.entries(tradingFeed()?.tracks||{}).map(([slot,track])=>
  [slot,slot+" · "+track.label])],tradingFilter.slot);
}
function tradingReadModel(feed,day,{slot="",ticker="",side="all",slots=null}={}){
 const plan=feed?.opening_plans?.[day];
 const ids=slot?[slot]:Object.keys(feed?.tracks||{}).filter(id=>!slots?.size||slots.has(id));
 const text=ticker.trim().toUpperCase();
 const base=ids.flatMap(id=>(plan?.tracks[id]?.orders||[]).filter(order=>order.ticker.includes(text)).map(order=>({
  ...order,id,label:feed.tracks[id].label,currency:feed.tracks[id].currency,
  book_status:plan?.tracks[id]?.status||"unavailable",
  book_session:plan?.tracks[id]?.session??null,source:"opening_plan"
 })));
 const counts={all:base.length,buy:0,sell:0,rebalance:0};
 for(const order of base)counts[order.action]++;
 const orders=base.filter(order=>side==="all"||order.action===side)
  .sort((a,b)=>a.action.localeCompare(b.action)||a.ticker.localeCompare(b.ticker)||a.id.localeCompare(b.id));
 const live=day&&feed?.intraday?.date===day?feed.intraday.bySlot:{};
 const journals=day?ids.filter(id=>feed?.tracks[id]?.session===day||live[id]):[];
 const fills=journals.flatMap(id=>{
  const track=feed.tracks[id],closed=track.session===day;
  // A published closing journal replaces the live rows, never adds to them.
  return (closed?track.executions:live[id]).filter(fill=>fill.ticker.includes(text)).map(fill=>({
   ...fill,id,label:track.label,currency:track.currency,book_status:track.status,
   book_session:day,source:closed?"paper_fill":"native_intraday_fill"
  }));
 });
 return {plan,orders,counts,fills,journals:journals.length};
}
function tradingStatus(){
 if(!signalFeed)return signalFeedError?"Diario no disponible":"Conectando con el diario";
 const published=madridDateTime.format(new Date(signalFeed.published_at_utc));
 return (signalFeedError?"Copia guardada del ":"Última publicación · ")+published+" (Madrid)";
}
// This feedback describes the last *check*, never changes the publisher timestamp.
function tradingRefreshFeedback(){
 if(signalRefresh.state==="checking")return "Comprobando el diario…";
 if(!signalRefresh.at)return "Aún no se ha comprobado en esta visita";
 const at=madridTime.format(new Date(signalRefresh.at));
 if(signalRefresh.state==="error")return "Error de consulta · "+at+" · se conserva el último diario";
 if(signalRefresh.state==="updated")return "Comprobado a las "+at+" · nueva publicación disponible";
 if(signalRefresh.state==="loaded")return "Comprobado a las "+at+" · diario recibido";
 return "Comprobado a las "+at+" · sin nuevas publicaciones";
}
function paintTradingRefresh(){
 const message=$("trading-refresh-result"),button=$("trading-refresh-button");
 if(message){message.textContent=tradingRefreshFeedback();message.dataset.refreshState=signalRefresh.state;}
 if(button){
  const checking=signalRefresh.state==="checking"||!!signalRequest;
  button.disabled=checking;
  button.textContent=checking?"Comprobando…":"Actualizar";
 }
}
function tradingOrderPrice(order){
 if(order.limit_price!==null&&order.currency)
  return ["Precio límite",fmt(order.limit_price)+" "+order.currency];
 if(order.target_weight!==null)
  return ["Peso objetivo",new Intl.NumberFormat("es-ES",{style:"percent",maximumFractionDigits:2}).format(order.target_weight)];
 return ["Precio","Por determinar"];
}
function tradingCoverage(plan,slot="",slots=null){
 const entry=plan.tracks[slot];
 if(slot){
  if(!entry||entry.status==="unavailable")return "Esta cartera no tiene un diario verificable para la sesión.";
  if(entry.status==="archived")return "Este diario está archivado.";
  const notes=[];
  if(entry.status==="stale")notes.push("Diario atrasado hasta el "+shortPaperDate(entry.session)+".");
  if(entry.status==="paused")notes.push("El diario estaba pausado antes de abrir.");
  if(entry.undated)notes.push("Hay órdenes pendientes sin fecha de ejecución verificable.");
  return notes.join(" ");
 }
 const entries=Object.entries(plan.tracks).filter(([id,track])=>(!slots?.size||slots.has(id))&&track.status!=="archived").map(([,track])=>track);
 const incomplete=entries.filter(track=>track.status!=="recorded"||track.undated).length;
 return incomplete?incomplete+" de "+entries.length+" carteras con diario vigente tienen información incompleta para esta sesión.":"";
}
const tradingDesk={slots:new Set(),phase:"opening"};
const deskPhases={signals:"Señales del cierre",opening:"Órdenes previstas",next:"Siguiente apertura",fills:"Ejecuciones simuladas"};

function deskActivity(feed,day,filter,phase,slots){
 const plan=feed?.opening_plans?.[day];
 if(phase==="signals"){
  // A selected opening always refers to the previous verified market close.
  const decisionDay=plan?.previous_session||day;
  const ids=Object.keys(feed?.tracks||{}).filter(id=>!slots?.size||slots.has(id));
  const q=(filter.ticker||"").trim().toUpperCase();
  const all=ids.flatMap(id=>(feed.tracks[id]?.signals||[]).filter(item=>
   item.action!=="hold"&&item.decision_session===decisionDay&&item.ticker.includes(q))
   .map(item=>({...item,id,label:feed.tracks[id].label,currency:feed.tracks[id].currency,
    book_status:feed.tracks[id].status,book_session:feed.tracks[id].session,source:"decision_signal"})));
  const counts={all:all.length,buy:0,sell:0,rebalance:0};
  for(const item of all)counts[item.action]++;
  return {plan,orders:all.filter(item=>filter.side==="all"||item.action===filter.side)
   .sort((a,b)=>a.ticker.localeCompare(b.ticker)||a.id.localeCompare(b.id)),
   counts,fills:[],journals:0,target:decisionDay};
 }
 const nextDay=Object.keys(feed?.opening_plans||{}).sort().find(key=>feed.opening_plans[key].previous_session===day);
 const target=phase==="next"?nextDay:day;
 const model=tradingReadModel(feed,target,{...filter,slot:"",slots});
 if(phase==="fills"){
  const fills=tradingReadModel(feed,day,{...filter,slot:"",slots}).fills;
  model.orders=fills.filter(order=>filter.side==="all"||filter.side===order.action);
  model.counts={all:fills.length,buy:0,sell:0,rebalance:0};
  for(const fill of fills)model.counts[fill.action]++;
  model.plan=feed?.opening_plans?.[day];
 }else if(phase==="next"){
  const relevant=tradingReadModel(feed,target,{...filter,slot:"",slots,side:"all"}).orders.filter(order=>order.decision_session===day);
  model.orders=relevant.filter(order=>filter.side==="all"||filter.side===order.action);
  model.counts={all:relevant.length,buy:0,sell:0,rebalance:0};
  for(const order of relevant)model.counts[order.action]++;
 }
 return {...model,target};
}
function deskAlgorithmFilters(){
 const entries=Object.entries(tradingFeed()?.tracks||{});
 return '<details class="desk-algorithms" id="desk-algorithms"><summary>'+
  esc(tradingDesk.slots.size?tradingDesk.slots.size+" seleccionados":"Todos los algoritmos")+'</summary>'+
  '<div class="desk-filter-popover"><button type="button" class="outline-btn" data-action="desk-reset">Ver todos</button>'+
  (state.gsQuantError?'<p class="desk-note">GS Quant: '+(state.gsQuantPaper?"se conserva el último diario válido":"diario no disponible")+'</p>':"")+
  entries.map(([slot,track])=>'<label><input type="checkbox" data-desk-algorithm="'+esc(slot)+'"'+
   (tradingDesk.slots.has(slot)?' checked':"")+'><span>'+esc(slot+" · "+track.label)+'</span></label>').join("")+'</div></details>';
}
let deskPriceSource=null,deskPrices=new Map();
function deskChartSeries(symbol,day){
 const audit=state.operationsAudit;
 if(audit!==deskPriceSource){
  deskPriceSource=audit;
  deskPrices=new Map();
  for(const track of Object.values(audit?.tracks||{})){
   for(const [ticker,series] of Object.entries(track.prices||{})){
    if(!deskPrices.has(ticker))deskPrices.set(ticker,new Map());
    const byDay=deskPrices.get(ticker);
    for(const row of series){
     if(!Number.isFinite(row.price)||row.price<=0)continue;
     if(!byDay.has(row.date))byDay.set(row.date,row.price);
     else if(byDay.get(row.date)!==row.price)byDay.set(row.date,null);
    }
   }
  }
 }
 return [...(deskPrices.get(symbol)||[])].filter(([date,price])=>date<=day&&price!==null)
  .sort(([a],[b])=>a.localeCompare(b)).slice(-18);
}
function deskRowChart(symbol,cutoff){
 // Audit-only prices. Never infer missing closes or display market data later
 // than the decision cut-off for a planned opening.
 const series=deskChartSeries(symbol,cutoff);
 if(series.length<2){
  return '<div class="desk-row-chart desk-row-chart-empty"><span>'+
   esc(state.operationsAuditStatus==="pending"?"Cargando cierres…":"Sin histórico auditado suficiente")+
   '</span></div>';
 }
 const first=series[0],last=series.at(-1);
 const label="Cierres auditados de "+symbol+" entre "+
  shortPaperDate(first[0])+" y "+shortPaperDate(last[0]);
 return '<div class="desk-row-chart">'+sparkline(series.map(row=>row[1]),label)+
  '<small class="desk-row-chart-price">'+esc(fmt(last[1]))+' USD</small>'+
  '<small class="desk-row-chart-period">'+esc(shortPaperDate(first[0]))+
  ' – '+esc(shortPaperDate(last[0]))+' · '+series.length+' cierres</small></div>';
}
function deskAuditedFill(item,day){
 // Execution prices by themselves do NOT disclose quantity or investment size.
 // Reconcile against exactly one dated audited paper action, never market close.
 if((item.gs_paper||item.source==="native_intraday_fill"&&item.book_session===day)&&Number.isFinite(item.quantity)&&item.quantity>0&&Number.isFinite(item.price)&&item.price>0)
  return {quantity:item.quantity,price:item.price};
 const sessions=state.operationsAudit?.tracks?.[item.id]?.sessions;
 const record=Array.isArray(sessions)?sessions.find(row=>row.date===day):null;
 if(!record||!Array.isArray(record.actions)||!Number.isFinite(item.price))return null;
 const matches=record.actions.filter(action=>action.ticker===item.ticker&&
  action.side===item.action&&Number.isFinite(action.price)&&
  Math.abs(action.price-item.price)<=Math.max(1,Math.abs(item.price))*1e-8);
 return matches.length===1?matches[0]:null;
}
function deskRowState(item,phase){
 if(item.gs_paper)return phase==="fills"?
  (item.gs_execution==="forward_observed_paper"?
   {label:"Ejecutada en paper",tone:"recorded",detail:"Cotización observada durante la ventana de apertura; no es una operación de bróker"}:
   {label:"Apertura OHLC simulada",tone:"recorded",detail:"Registrada al cierre; no fill observado ni operación de bróker"}):
  {label:"Peso objetivo GS Quant",tone:"info",detail:"Objetivo firmado; no cantidad, precio ni orden ejecutada"};
 if(phase==="fills"&&item.contingency)return {label:"Venta de contingencia · OHLC",tone:"warning",detail:"Salida obligatoria simulada al cierre de la sesión prevista; no observada en tiempo real"};
 if(phase==="fills")return {label:"Ejecutada en paper",tone:"recorded",detail:"No es una operación en un bróker"};
 if(phase==="signals")return {label:"Señal registrada",tone:"info",
  detail:item.book_status==="paused"?"Cartera pausada; no confirma orden":
   "No equivale a una orden de compra"};
 const statuses={
  recorded:["Orden prevista","recorded","Plan guardado antes de la apertura; ejecución no confirmada"],
  stale:["Diario atrasado","warning","No confirma ejecución para la sesión"],
  paused:["Cartera pausada","warning","No confirma ejecución para la sesión"],
  archived:["Diario archivado","warning","No hay orden operativa vigente"],
  unavailable:["Sin verificar","warning","Falta un diario utilizable para esa apertura"]
 };
 const [label,tone,detail]=statuses[item.book_status]||statuses.unavailable;
 return {label,tone,detail};
}
function deskRowReason(item,phase,day,audit){
 if(phase==="fills"){
  if(audit?.reason_basis==="recorded"&&audit.reason)return "Motivo registrado: "+audit.reason;
  if(audit?.reason_basis==="engine_rule"&&audit.reason)return "Regla general del motor: "+audit.reason;
  return "Motivo individual no acreditado";
 }
 const trace=signalFeed?.tracks?.[item.id]?.analysis;
 if(trace?.date===item.decision_session&&Array.isArray(trace.rows)){
  const evidence=trace.rows.find(row=>row[0]===item.ticker);
  if(evidence&&Object.hasOwn(terminalLabels,evidence[1]))
   return "Evaluación documentada: "+terminalLabels[evidence[1]]+
    (Array.isArray(evidence[2])&&evidence[2].length?" · Indicadores: "+evidence[2].join(", "):"");
 }
 return "Motivo individual no publicado";
}
function deskSignalTable(orders,phase,plan,day,chartCutoff){
 const percentage=new Intl.NumberFormat("es-ES",{style:"percent",maximumFractionDigits:2});
 const monetary=(amount,currency)=>Number.isFinite(amount)&&currency?
  fmt(amount)+" "+currency:null;
 return '<div class="desk-table-scroll" tabindex="0" aria-label="Registro de señales y operaciones simuladas">'+
  '<table class="desk-table"><thead><tr><th scope="col">Empresa</th>'+
  '<th scope="col">Decisión y estado</th><th scope="col">Algoritmo y evidencia</th>'+
  '<th scope="col">Capital</th><th scope="col">Precio</th><th scope="col">Evolución auditada</th></tr></thead><tbody>'+
  orders.map(item=>{
   const stage=deskRowState(item,phase);
   const audited=phase==="fills"?deskAuditedFill(item,day):null;
   const gross=audited&&Number.isFinite(audited.quantity)&&audited.quantity>0&&
    Number.isFinite(audited.price)&&audited.price>0?
    monetary(audited.quantity*audited.price,item.currency):null;
   const weight=Number.isFinite(item.target_weight)&&(item.target_weight>=0||item.gs_paper)?
    percentage.format(item.target_weight):null;
   const capital=phase==="fills"?(gross?"Bruto paper · "+gross:"Importe sin acreditar"):
    weight!==null?"Peso objetivo · "+weight:
    item.action==="sell"?"Importe pendiente de la venta":"Importe pendiente de cálculo";
   const capitalNote=phase==="fills"?
    (gross?"Cantidad × precio auditados, antes de comisiones":"Faltan precio y cantidad auditados de forma única"):
    weight!==null?"El importe depende de la valoración de la cartera":
    "El plan registra la señal sin fijar un importe";
   const price=phase==="fills"?monetary(item.price,item.currency):
    monetary(item.limit_price,item.currency);
   const moment=phase==="fills"?"Operación paper · "+(day?shortPaperDate(day):"fecha no disponible")+
    (item.source==="native_intraday_fill"?" · "+madridTime.format(new Date(item.observed_at_utc))+" Madrid":""):
    "Decisión · "+(item.decision_session?shortPaperDate(item.decision_session):"N/D")+
    " · Apertura · "+(item.target_session?shortPaperDate(item.target_session):"sin fecha verificada");
   const reason=deskRowReason(item,phase,day,audited);
   return '<tr><th scope="row"><span class="desk-ticker">'+esc(item.ticker)+'</span></th>'+
    '<td><strong class="desk-action" data-side="'+esc(item.action)+'">'+esc(item.gs_paper&&phase!=="fills"?(item.target_weight<0?"Objetivo corto":"Objetivo largo"):signalNames[item.action])+'</strong>'+
    '<span class="desk-evidence" data-evidence="'+esc(stage.tone)+'">'+esc(stage.label)+'</span>'+
    '<small class="desk-cell-note">'+esc(stage.detail)+'</small>'+
    '<small class="desk-cell-note">'+esc(moment)+'</small></td>'+
    '<td><strong class="desk-algorithm-name">'+esc(item.label)+'</strong>'+
    '<small class="desk-cell-note">Identificador: '+esc(item.id)+'</small>'+
    '<small class="desk-cell-note">'+esc(reason)+'</small></td>'+
    '<td><strong>'+esc(capital)+'</strong>'+
    '<small class="desk-cell-note">'+esc(capitalNote)+'</small></td>'+
    '<td>'+esc(price||(phase==="fills"?"Precio sin acreditar":"Pendiente de ejecución"))+
    '<small class="desk-cell-note">'+esc(phase==="fills"?"Precio de ejecución paper":
      price?"Precio límite registrado":"Sin precio límite fijado en el plan")+'</small></td>'+
    '<td class="desk-chart-cell">'+deskRowChart(item.ticker,chartCutoff)+'</td></tr>';
  }).join("")+'</tbody></table></div>';
}
function buyDipHealthHTML(){
 // The journal and last attested workflow are independently dated evidence.
 const track=signalFeed?.tracks?.["IL-039"];
 const monitor=track?.monitor;
 const runUrl="https://github.com/idealab2026/laboratorio-cuantitativo/actions/workflows/buy_the_dip_strategy.yml";
 if(!monitor)return '<section class="btd-health" aria-label="Estado de Buy The Dip">'+
  '<h3>Buy The Dip · control operativo</h3><p>Sin resumen validado de cartera. '+
  '<a href="'+runUrl+'" target="_blank" rel="noopener noreferrer">Consultar ejecuciones en GitHub Actions</a>.</p></section>';
 const nf=new Intl.NumberFormat("es-ES",{minimumFractionDigits:2,maximumFractionDigits:2});
 const run=monitor.last_run;
 const runStatus=run?.outcome==="success"?"Completado correctamente":
  run?.outcome==="failure"?"Falló":run?"Sin ejecución paper acreditada":"Sin evidencia de ejecución programada";
 const recorded=run?.recorded_at_utc?madridDateTime.format(new Date(run.recorded_at_utc))+" Madrid":"Sin fecha acreditada";
 const lastRun=run?'<a href="https://github.com/idealab2026/laboratorio-cuantitativo/actions/runs/'+run.run_id+
  '" target="_blank" rel="noopener noreferrer">Ver ejecución #'+run.run_id+'</a>':'';
 const replay=monitor.verified_replay;
 const recovery=replay?'<p><strong>Reejecución verificada sin cambios:</strong> '+esc(shortPaperDate(replay.session))+
  ' · <a href="https://github.com/idealab2026/laboratorio-cuantitativo/actions/runs/'+replay.run_id+
  '" target="_blank" rel="noopener noreferrer">Ver comprobación #'+replay.run_id+'</a>. Se conserva el fallo histórico.</p>':'';
 const lanes=state.executionHistory?.live_plan?.days?.[tradingDay()]?.lanes||[];
 const due=lanes.filter(lane=>lane.slots.includes("IL-039")&&lane.workflow==="buy_the_dip_strategy.yml")
  .flatMap(lane=>lane.due||[]).map(date=>Date.parse(date))
  .filter(Number.isFinite).sort((a,b)=>a-b);
 const next=due.find(time=>time>Date.now());
 const schedule=next?"Próxima revisión programada: "+madridDateTime.format(new Date(next))+" Madrid":
  due.length?"Horario programado del día: "+due.map(t=>madridDateTime.format(new Date(t))).join(" / ")+" Madrid":
  "No hay horario de ejecución verificable para esta fecha";
 const holding=monitor.held_tickers.length?
  monitor.held_tickers.map(t=>'<span class="btd-symbol">'+esc(t)+'</span>').join(" "):
  "Ninguna posición en el cierre registrado";
 return '<section class="btd-health" aria-label="Estado operativo de Buy The Dip">'+
  '<h3>Buy The Dip · estado de la cartera simulada</h3>'+
  '<p class="btd-health-summary">Valoración auditada al <strong>'+esc(shortPaperDate(monitor.asof))+
  '</strong>. No son precios en tiempo real ni órdenes de bróker.</p>'+
  '<div class="btd-kpis"><div><small>Patrimonio paper</small><strong>'+nf.format(monitor.nav)+' USD</strong></div>'+
  '<div><small>Efectivo</small><strong>'+nf.format(monitor.cash)+' USD</strong></div>'+
  '<div><small>Posiciones abiertas</small><strong>'+monitor.held_tickers.length+'</strong></div>'+
  '<div><small>Órdenes pendientes en el libro</small><strong>'+monitor.pending_count+'</strong></div></div>'+
  '<p><strong>Última decisión mensual:</strong> '+esc(monitor.last_signal_session?shortPaperDate(monitor.last_signal_session):"No consta")+
  ' · <strong>Último movimiento paper:</strong> '+esc(monitor.last_fill_session?shortPaperDate(monitor.last_fill_session):"No consta")+'</p>'+
  '<div class="btd-holdings" aria-label="Posiciones paper mantenidas"><strong>Posiciones mantenidas:</strong> '+holding+'</div>'+
  '<p class="btd-health-summary"><strong>Última ejecución programada acreditada:</strong> '+esc(runStatus)+
  ' · '+esc(recorded)+' '+lastRun+'</p>'+recovery+
  '<p class="btd-health-summary"><strong>Calendario:</strong> '+esc(schedule)+'. El motor actualiza la valoración diaria tras cerrar Wall Street y rebalancea según sus reglas mensuales.</p>'+
  '<p><a href="'+runUrl+'" target="_blank" rel="noopener noreferrer">Ver historial y ejecución de GitHub Actions</a></p>'+
  '</section>';
}
function deskResults(model){
 if(!signalFeed)return '<p class="trading-empty">'+(signalFeedError?"Usa «Actualizar» para consultar el diario.":"Cargando las señales publicadas…")+'</p>';
 const phase=tradingDesk.phase,day=tradingDay();
 const dateLabel=model.target?shortPaperDate(model.target):"Pendiente";
 const open=phase!=="fills"&&model.plan?.opens_at?
  " · "+madridTime.format(new Date(model.plan.opens_at))+" Madrid":"";
 const coverage=model.plan&&phase!=="signals"?tradingCoverage(model.plan,"",tradingDesk.slots):"";
 // For unexecuted intents use the close strictly before the target opening;
 // filled trades may include the documented execution session's close.
 const chartCutoff=phase==="fills"?(model.target||day):
  (model.plan?.previous_session||model.target||day);
 return (tradingDesk.slots.size===1&&tradingDesk.slots.has("IL-039")?buyDipHealthHTML():"")+
  '<div class="desk-layout"><section class="desk-tape" aria-labelledby="desk-tape-title">'+
  '<div class="desk-heading"><h3 id="desk-tape-title">'+esc(deskPhases[phase])+' <small>'+esc(dateLabel+open)+'</small></h3>'+
  '<span>'+model.orders.length+' registros</span></div>'+
  (model.orders.length?deskSignalTable(model.orders,phase,model.plan,model.target||day,chartCutoff):'<p class="trading-empty">'+
   (phase==="fills"&&!model.journals?"Sin diario de ejecuciones para esta selección.":"Sin registros publicados para esta selección.")+'</p>')+
  (coverage&&phase!=="fills"?'<p class="desk-coverage">'+esc(coverage)+'</p>':"")+
  (phase!=="fills"&&(!tradingDesk.slots.size||tradingDesk.slots.has("GS-01"))&&
   state.gsQuantPaper?.books?.["GS-01"]?.signals?.some(s=>s.target_session===day&&gsSuspended(s))?
   '<p class="desk-coverage">GS-01 excluye MKTX por la fusión. Las demás acciones conservan el peso previsto.</p>':"")+
  (phase!=="fills"&&model.orders.some(o=>o.gs_paper)?'<p class="desk-note">GS Quant: los pesos objetivo son rebalanceos previstos, no operaciones. Desde el 4 de diciembre las aperturas sin ejecución observada se cancelan.</p>':"")+
  '<p class="desk-interpretation">'+esc(phase==="signals"?
   "Señales del último cierre acreditado para esta apertura: no son órdenes ni operaciones ejecutadas.":
   phase==="fills"?
   "Solo compras y ventas registradas en los libros paper. No hay órdenes enviadas a un bróker real.":
   "Órdenes previstas en los diarios anteriores a la apertura, sujetas a datos, reglas y ejecución. No equivalen a compras realizadas.")+'</p>'+
  (phase!=="fills"&&model.orders.some(order=>order.id==="IL-042")?
   '<p class="desk-note">TimesFM diario prevé cerrar al final de la sesión las posiciones que llegue a abrir.</p>':"")+
  '</section></div>';
}

const terminalState={mode:"signals",useLatest:false,count:0,stage:0,timer:null,activity:new Map(),pending:new Set()};
const btdTableView={status:"all",sort:"score",limit:50,selectedTicker:null};
const terminalLabels={
 buy:"Regla de compra activada",sell:"Regla de venta activada",no_trigger:"Sin activación de regla",
 selected:"Seleccionada",passed:"Superó el filtro técnico",filtered:"Descartada en el filtro técnico",
 recorded_buy:"Compra simulada",recorded_sell:"Venta simulada",
 next_buy:"Compra prevista",next_sell:"Venta prevista",next_rebalance:"Rebalanceo previsto"
};
const terminalRunLabels={running:"En curso",queued:"En cola",success:"Completado",failure:"Con incidencias",unknown:"Sin confirmar"};
const terminalRules={rsi:"RSI",macd:"MACD",bollinger:"Bollinger",stochastic:"Estocástico"};

function terminalSessionEvidence(feed,day,slot){
 const track=feed?.tracks[slot];
 const plans=feed?.opening_plans||{};
 const nextDay=Object.keys(plans).sort().find(candidate=>plans[candidate].previous_session===day);
 const next=(plans[nextDay]?.tracks[slot]?.orders||[]).filter(order=>order.decision_session===day);
 return {track,plan:plans[day]?.tracks[slot],nextDay,next,
  fills:track&&track.session===day?track.executions:[]};
}
function terminalBookNote(evidence){
 const {track,plan}=evidence;
 const day=tradingDay();
 if(track?.status==="paused"&&(track.pause_date===day||plan?.status==="paused")){
  const explanations={unreconciled_session:"Falta conciliar una sesión anterior.",
   missing_ohlc:"Faltan precios requeridos para la valoración.",
   expired_open:"La apertura prevista pasó sin una ejecución conciliada."};
  return "Cartera pausada. Última valoración del "+shortPaperDate(track.session)+". "+
   (explanations[track.pause_reason]||"Consulta el estado del motor.");
 }
 if(plan?.status==="archived")
  return "Campaña separada. Sus ejecuciones simuladas se consultan aparte del plan de la cartera vigente.";
 if(plan?.status==="stale")
  return "Antes de abrir, el diario solo llegaba al "+shortPaperDate(plan.session)+".";
 return "";
}
function terminalRows(){
 const track=signalFeed?.tracks[tradingFilter.slot];
 const trace=track?.analysis;
 const day=tradingDay();
 const search=tradingFilter.ticker.trim().toUpperCase();
 if(trace&&(trace.date===day||terminalState.useLatest))return {trace,rows:trace.rows.filter(([ticker])=>ticker.includes(search))};
 const {plan,nextDay,next,fills}=terminalSessionEvidence(signalFeed,day,tradingFilter.slot);
 const rows=(plan?.orders||[]).filter(order=>order.ticker.includes(search)).map(order=>
  [order.ticker,signalNames[order.action],["Señal del "+shortPaperDate(order.decision_session)]]);
 for(const fill of fills.filter(fill=>fill.ticker.includes(search))){
  const price=fill.price!=null&&track.currency?" · "+fmt(fill.price)+" "+track.currency:"";
  rows.push([fill.ticker,"recorded_"+fill.action,[(fill.contingency?"Venta de contingencia (OHLC) del ":"Ejecución simulada del ")+shortPaperDate(day)+price]]);
 }
 for(const order of next.filter(order=>order.ticker.includes(search)))
  rows.push([order.ticker,"next_"+order.action,["Decisión del "+shortPaperDate(day)+" · apertura del "+shortPaperDate(nextDay)]]);
 if(plan?.status==="recorded"){
  const changed=new Set([...fills,...next].map(record=>record.ticker));
  for(const ticker of plan.holdings.filter(ticker=>ticker.includes(search)&&!changed.has(ticker)))
   rows.push([ticker,"Mantener",["Posición abierta sin orden prevista en el plan de apertura"]]);
 }
 return {trace:null,rows};
}
function terminalActivityHTML(){
 const day=tradingDay();
 const activity=terminalState.activity.get(day);
 const lanes=state.executionHistory?.live_plan?.days?.[day]?.lanes||[];
 const workflows=new Set(lanes.filter(lane=>lane.slots.includes(tradingFilter.slot)).map(lane=>lane.workflow));
 const matches=(activity?.attempts||[]).filter(attempt=>workflows.has(attempt.workflow));
 const due=lanes.filter(lane=>workflows.has(lane.workflow)).flatMap(lane=>lane.due||[])
  .map(time=>Date.parse(time)).filter(Number.isFinite).sort((a,b)=>a-b);
 const next=due.find(time=>time>Date.now());
 const status=activity?.error?"No se pudo comprobar el estado de los motores.":
  terminalState.pending.has(day)?"Consultando el estado del motor…":
  !workflows.size?"El calendario no acredita una ejecución programada para esta selección.":
  next?"Ejecución pendiente según calendario. Próximo intento: "+
   madridDateTime.format(new Date(next))+" (Madrid).":
  due.length?"No se ha observado una ejecución programada para esta sesión después del horario previsto.":
  "No hay horario publicado para esta sesión.";
 return '<div class="terminal-activity"><h4>Actividad del motor · '+esc(shortPaperDate(day))+'</h4>'+
  (matches.length?'<ul>'+matches.slice(-3).reverse().map(attempt=>'<li><time datetime="'+
   esc(new Date(attempt.time).toISOString())+'">'+esc(madridDateTime.format(attempt.time))+
   ' Madrid</time><span class="terminal-run-state" data-status="'+esc(attempt.status)+'">'+
   esc(terminalRunLabels[attempt.status])+'</span><a href="'+esc(attempt.url)+
   '" target="_blank" rel="noopener noreferrer">Abrir ejecución</a></li>').join("")+'</ul>':
   '<p>'+esc(status)+'</p>')+'</div>';
}
function paintTerminalActivity(){
 const node=$("terminal-activity");
 if(node&&terminalState.mode==="terminal"){
  const content=terminalActivityHTML();
  if(node.dataset.content!==content){node.innerHTML=content;node.dataset.content=content;}
 }
}
async function refreshTerminalActivity(force=false){
 if(!tradingRoomActive()||terminalState.mode!=="terminal"||document.hidden||!tradingFilter.slot)return;
 const day=tradingDay(), plan=state.executionHistory?.live_plan;
 if(!day||!plan?.days?.[day]||terminalState.pending.has(day))return;
 const session=sessionToday(plan,Date.parse(day+"T17:00:00Z"));
 if(!session.lanes||Date.now()<session.close)return;
 const prior=terminalState.activity.get(day);
 if(prior&&Date.now()-prior.checked<(force?30_000:LIVE_REFRESH_MS))return;
 terminalState.pending.add(day);
 paintTerminalActivity();
 try{
  const result=await readLiveAttempts(session,fetch,liveJobCache);
  terminalState.activity.set(day,{...result,checked:Date.now()});
 }catch{
  terminalState.activity.set(day,{...prior,error:true,checked:Date.now()});
 }finally{
  terminalState.pending.delete(day);
  paintTerminalActivity();
 }
}
const btdStatuses={
 selected:"Seleccionada",eligible_not_selected:"Elegible · fuera de cartera",
 rules_rejected:"No superó los filtros",missing_price:"Sin histórico de precios",
 missing_fundamentals:"Sin fundamentales válidos",missing_features:"Sin variables suficientes",
 historical_detail_missing:"Sin desglose individual conservado",
};
const btdReasons={
 survival:"Viabilidad/solvencia",valuation:"Valoración mínima",quality:"Calidad mínima",
 catalysts:"Catalizadores insuficientes",opportunity:"Sin dislocación u oportunidad",
 composite:"Puntuación global insuficiente",other_entry_rule:"Otro criterio de entrada",
};
function btdUniverseRows(review,query="",status="all",sort="score"){
 const q=query.trim().toLocaleUpperCase("es-ES");
 const rows=(review?.rows||[]).filter(row=>
  (status==="all"||status==="unscored"&&["missing_price","missing_fundamentals","missing_features",
  "historical_detail_missing"].includes(row.status)||row.status===status)&&
  (!q||row.ticker.includes(q)||row.name.toLocaleUpperCase("es-ES").includes(q)));
 return rows.sort((a,b)=>{
  if(sort==="ticker")return a.ticker.localeCompare(b.ticker);
  if(sort==="sector")return a.sector.localeCompare(b.sector)||a.ticker.localeCompare(b.ticker);
  const x=a.score,y=b.score;
  // Verified scores first, missing historical scores last.
  // A null value is not a score of zero and must never lead a descending list.
  return Number(x===null)-Number(y===null)||((y??0)-(x??0))||a.ticker.localeCompare(b.ticker);
 });
}

const btdColumnHelp={
 ticker:"Símbolo bursátil de la empresa en el universo congelado de 503 valores.",
 name:"Razón social de la empresa, procedente del universo original del modelo.",
 status:"Resultado de las reglas de selección, o falta de evidencia histórica individual.",
 score:"Puntuación global de 0 a 100: valoración 30 %, calidad 20 %, asignación de capital 15 %, dislocación 20 % y catalizadores 15 %. Los componentes disponibles se ponderan según la configuración congelada.",
 valuation:"Valoración relativa de 0 a 100 dentro de su sector: FCF o beneficios, caja neta y valor contable según disponibilidad.",
 quality:"Calidad de 0 a 100: rentabilidad, generación de caja y resiliencia financiera. Para bancos y aseguradoras se aplican métricas sectoriales.",
 allocation:"Asignación de capital de 0 a 100: recompras frente a emisiones y posición de caja.",
 dislocation:"Dislocación de 0 a 100: comportamiento relativo y caída desde máximos. Mayor valor implica mayor posible oportunidad contraria.",
 catalysts:"Número de señales positivas de 0 a 5 (tres de precio y dos fundamentales). No significa que existan cinco noticias empresariales.",
 weight:"Porcentaje objetivo de la cartera paper en la selección mensual. No es una orden nueva ni el peso de mercado de hoy.",
 reason:"Razón documentada para seleccionar, excluir o mantener; cuando falta la traza histórica no se infiere.",
 trace:"Abre el recorrido de decisión registrado para esta empresa. Las fases sin evidencia aparecen como no documentadas.",
};
function btdColumnHeader(key,label){
 const help=btdColumnHelp[key];
 return '<th scope="col"><span class="btd-header-help" tabindex="0" title="'+esc(help)+
  '" aria-label="'+esc(label+': '+help)+'">'+esc(label)+
  '<span class="btd-info-mark" aria-hidden="true">ⓘ</span>'+
  '<span class="btd-header-tooltip" role="tooltip">'+esc(help)+'</span></span></th>';
}
function btdDecisionTrace(row,review){
 const fmt=n=>typeof n==="number"?new Intl.NumberFormat("es-ES",{maximumFractionDigits:1}).format(n):"No archivado";
 const incomplete=review.mode==="historical_partial"&&row.status==="historical_detail_missing";
 const selection=row.status==="selected";
 const dataKnown=["selected","eligible_not_selected","rules_rejected"].includes(row.status);
 const eligible=row.eligible===true;
 const rejection=row.status==="rules_rejected"?row.reasons.map(x=>btdReasons[x]||x).join(", "):"";
 const stages=[
  ["01","Universo","documented","Incluida entre las 503 empresas del universo congelado."],
  ["02","Datos",incomplete?"unknown":dataKnown?"documented":"rejected",
   incomplete?"No consta el estado individual de precios y fundamentales de esa fecha.":
   dataKnown?"Disponibilidad suficiente para entrar en la puntuación.":
   btdStatuses[row.status]||"Datos insuficientes"],
  ["03","Puntuación",row.score===null?"unknown":"documented",
   row.score===null?"No se conservaron sus puntuaciones individuales para esta decisión.":
   "Puntuación global archivada: "+fmt(row.score)+" de 100."],
  ["04","Filtros",row.eligible===null?"unknown":eligible?"documented":"rejected",
   row.eligible===null?"El cumplimiento específico de cada umbral no está archivado.":
   eligible?"Superó los filtros de entrada en la fecha de decisión.":
   rejection||"No superó al menos un requisito de entrada."],
  ["05","Cartera",selection?"documented":incomplete?"unknown":"rejected",
   selection?"Seleccionada; peso objetivo "+new Intl.NumberFormat("es-ES",{style:"percent",maximumFractionDigits:1}).format(row.weight)+".":
   incomplete?"No consta la decisión individual original; no figuró entre las diez seleccionadas.":
   row.status==="eligible_not_selected"?"Elegible, pero fuera de las posiciones finales por ranking y límites.":
   "No seleccionada para la cartera."],
 ];
 const bars=[
  ["Valoración",row.valuation,"30 %"],
  ["Calidad",row.quality,"20 %"],
  ["Asignación de capital",row.allocation,"15 %"],
  ["Dislocación",row.dislocation,"20 %"],
  ["Catalizadores",row.catalysts===null?null:20*row.catalysts,"15 %"],
 ].map(([label,value,weight])=>'<div class="btd-factor"><span>'+esc(label)+
  ' <small>('+weight+')</small></span>'+
  (value===null?'<span class="btd-factor-empty">Sin registro</span>':
   '<span class="btd-factor-rail"><span style="width:'+Math.max(0,Math.min(100,value))+'%"></span></span>'+
   '<strong>'+fmt(value)+'/100</strong>')+'</div>').join("");
 const graph=stages.map(([number,title,tone,detail])=>'<div class="btd-trace-step" data-tone="'+tone+'">'+
  '<span class="btd-trace-num">'+number+'</span><strong>'+esc(title)+'</strong>'+
  '<p>'+esc(detail)+'</p></div>').join('<span class="btd-trace-arrow" aria-hidden="true">→</span>');
 return '<div class="btd-trace" aria-label="Recorrido de '+esc(row.ticker)+' en la decisión del '+
  esc(shortPaperDate(review.decision_session))+'">'+
  '<div class="btd-trace-intro"><strong>'+esc(row.ticker)+' · '+esc(row.name)+'</strong>'+
  '<span>Análisis mensual: '+esc(shortPaperDate(review.decision_session))+'</span></div>'+
  '<div class="btd-trace-steps">'+graph+'</div>'+
  '<div class="btd-trace-factors"><strong>Factores documentados en la decisión</strong>'+
  bars+'</div>'+
  '<p class="btd-trace-disclaimer">Leyenda: verde = evidencia registrada; ámbar = filtro o exclusión; '+
  'gris = detalle histórico no conservado. La visualización explica decisiones ya archivadas; '+
  'no es una ejecución intradía ni una simulación de pasos que no se guardaron.</p></div>';
}
function btdTodaySummary(review){
 const monitor=signalFeed?.tracks?.["IL-039"]?.monitor;
 if(!monitor)return "";
 const series=[
  ["Última evaluación mensual",shortPaperDate(review.decision_session),
   review.coverage.scored+" puntuadas · "+review.coverage.selected+" elegidas"],
  ["Cartera paper después del rebalanceo",monitor.held_tickers.length+" posiciones",
   monitor.pending_count+" órdenes pendientes en el libro"],
  ["Última valoración registrada",shortPaperDate(monitor.asof),
   "NAV "+new Intl.NumberFormat("es-ES",{maximumFractionDigits:2}).format(monitor.nav)+" USD"],
 ];
 return '<div class="btd-today"><div><strong>Qué hace el algoritmo en la sesión consultada</strong>'+
  '<p>Buy The Dip no recorre 503 empresas cada día. Evalúa el universo cuando corresponde el rebalanceo mensual; '+
  'el resto de sesiones registra la valoración de las posiciones mantenidas, si la ejecución programada se completa.</p></div>'+
  '<div class="btd-today-steps">'+series.map(([title,value,detail])=>
   '<div><small>'+esc(title)+'</small><strong>'+esc(String(value))+'</strong><span>'+esc(detail)+'</span></div>').join("")+'</div>'+
  '<p>Para comprobar el intento de hoy, consulta «Actividad del motor» y el historial de GitHub Actions. '+
  'La reproducción no equivale a una ejecución en directo.</p></div>';
}

function btdUniverseHTML(){
 const review=signalFeed?.tracks?.["IL-039"]?.universe_review;
 if(!review)return '<section class="btd-universe"><div id="terminal-activity"></div>'+
  '<p>No existe un registro verificable del universo mensual.</p></section>';
 const count=review.coverage;
 const rows=btdUniverseRows(review,tradingFilter.ticker,btdTableView.status,btdTableView.sort);
 const shown=rows.slice(0,btdTableView.limit);
 const number=new Intl.NumberFormat("es-ES",{maximumFractionDigits:1});
 const pct=new Intl.NumberFormat("es-ES",{style:"percent",maximumFractionDigits:1});
 const fmt=n=>n===null?"—":number.format(n);
 const options=Object.entries({all:"Todas las empresas",selected:"Seleccionadas",
   eligible_not_selected:"Elegibles no seleccionadas",rules_rejected:"No superaron filtros",
   unscored:"Sin puntuación o detalle histórico"}).map(([key,label])=>'<option value="'+key+'"'+
   (key===btdTableView.status?' selected':'')+'>'+esc(label)+'</option>').join("");
 const sorts=Object.entries({score:"Puntuación descendente",ticker:"Ticker A–Z",sector:"Por sector"})
  .map(([key,label])=>'<option value="'+key+'"'+(key===btdTableView.sort?' selected':'')+'>'+esc(label)+'</option>').join("");
 const body=shown.map(row=>{
  const note=row.status==="historical_detail_missing"?
   "—":
   row.status==="eligible_not_selected"?
   "Superó filtros; no entró tras ranking y restricciones de cartera":
   row.status==="selected"?"Asignación documentada en el rebalanceo":
   row.status==="rules_rejected"?
   (row.reasons.length?row.reasons.map(x=>btdReasons[x]).join(" · "):"Descartada por filtros"):
   btdStatuses[row.status];
  const opened=btdTableView.selectedTicker===row.ticker;
  return '<tr data-stage="'+esc(row.status)+'">'+
   '<th scope="row">'+esc(row.ticker)+'</th><td>'+esc(row.name)+'</td>'+
   '<td><span class="btd-row-state">'+esc(btdStatuses[row.status])+'</span></td>'+
   '<td class="btd-number"><strong>'+fmt(row.score)+'</strong></td>'+
   '<td class="btd-number">'+fmt(row.valuation)+'</td>'+
   '<td class="btd-number">'+fmt(row.quality)+'</td>'+
   '<td class="btd-number">'+fmt(row.allocation)+'</td>'+
   '<td class="btd-number">'+fmt(row.dislocation)+'</td>'+
   '<td class="btd-number">'+(row.catalysts===null?"—":row.catalysts+"/5")+'</td>'+
   '<td class="btd-number">'+(row.weight===null?"—":pct.format(row.weight))+'</td>'+
   '<td class="btd-reason">'+esc(note)+'</td>'+
   '<td><button type="button" class="btd-inspect" data-action="btd-inspect" data-value="'+
   esc(row.ticker)+'" aria-expanded="'+opened+'">'+(opened?'Cerrar':'Ver recorrido')+'</button></td></tr>'+
   (opened?'<tr class="btd-detail-row"><td colspan="12">'+btdDecisionTrace(row,review)+'</td></tr>':'');
 }).join("");
 return '<section class="btd-universe" aria-label="Evaluación de las 503 empresas">'+
  '<div id="terminal-activity"></div>'+
  '<div class="btd-universe-top"><div><h3>Evaluación del universo · '+esc(shortPaperDate(review.decision_session))+
  '</h3><p>Recorrido de las empresas del universo congelado. Se analiza la cartera al cierre mensual; entre rebalanceos solo se valora diariamente.</p></div>'+
  '<a href="./index.html?view=algorithm&amp;algorithm=IL-039">Reglas del modelo</a></div>'+
  btdTodaySummary(review)+
  '<div class="btd-funnel"><span><strong>'+count.universe+'</strong> empresas</span>'+
  '<span><strong>'+count.price_usable+'</strong> con precios</span>'+
  '<span><strong>'+count.scored+'</strong> puntuadas</span>'+
  '<span><strong>'+count.eligible+'</strong> elegibles</span>'+
  '<span><strong>'+count.selected+'</strong> en cartera</span></div>'+
  (review.mode==="historical_partial"?
   '<p class="btd-warning">Archivo histórico incompleto: '+review.rows.filter(row=>row.score===null).length+
   ' de '+count.universe+' empresas no tienen puntuación individual conservada. '+
   'El detalle de las otras empresas no puede reconstruirse sin introducir información posterior. '+
   'Los próximos análisis mensuales registrarán cada empresa, sus filtros y sus puntuaciones.</p>':
   '<p class="btd-note">Desglose de decisión grabado en la evaluación original, con valores derivados y motivos de exclusión.</p>')+
  '<div class="btd-toolbar"><label>Estado<select id="btd-status">'+options+'</select></label>'+
  '<label>Ordenar<select id="btd-sort">'+sorts+'</select></label>'+
  '<span>'+rows.length+' empresas · '+shown.length+' visibles</span></div>'+
  '<div class="btd-table-wrap"><table class="btd-table"><thead><tr>'+
  btdColumnHeader("ticker","Ticker")+btdColumnHeader("name","Empresa")+
  btdColumnHeader("status","Resultado")+btdColumnHeader("score","Total")+
  btdColumnHeader("valuation","Valor.")+btdColumnHeader("quality","Calidad")+
  btdColumnHeader("allocation","Asign.")+btdColumnHeader("dislocation","Disloc.")+
  btdColumnHeader("catalysts","Catal.")+btdColumnHeader("weight","Peso")+
  btdColumnHeader("reason","Justificación")+btdColumnHeader("trace","Análisis")+
  '</tr></thead><tbody>'+body+'</tbody></table></div>'+
  (shown.length<rows.length?'<button type="button" class="btd-more outline-btn" data-action="btd-more">'+
   'Mostrar 50 más ('+(rows.length-shown.length)+' restantes)</button>':'')+
  '</section>';
}

function gsExitJournal(book){
 const exits=gsExitHistory(book);
 return '<section class="algorithm-section"><h3>Salidas de cartera</h3>'+
  (exits===null?'<p>La posición final y los movimientos conservados no permiten conciliar el historial de salidas.</p>':
   !exits.length?'<p>El diario no registra cierres completos de posición en esta campaña.</p>':
   '<div class="table-scroll"><table class="table-compact"><thead><tr><th>Sesión</th><th>Acción</th><th>Registro</th><th>Motivo</th></tr></thead><tbody>'+
    exits.map(exit=>'<tr><td>'+esc(shortPaperDate(exit.date))+'</td><td>'+esc(exit.ticker)+
     '</td><td>'+esc(exit.kind)+'</td><td>'+esc(exit.reason)+'</td></tr>').join("")+'</tbody></table></div>')+'</section>';
}

function gsTerminalHTML(){
 const feed=tradingFeed(),day=tradingDay(),id=tradingFilter.slot;
 const book=state.gsQuantPaper?.books?.[id];
 if(!book)return '<p class="trading-empty">Diario GS Quant no disponible.</p>';
 const summary='<section class="btd-health"><h3>'+esc(id+" · "+book.name)+'</h3>'+
  renderAlgorithmIntroduction(id)+
  '<p>Señales y movimientos del diario GS Quant. Las operaciones históricas OHLC son simuladas; las nuevas ejecuciones paper requieren una cotización observada.</p>'+
  '<p>'+esc(gsOpeningOutcome(book))+'</p>'+
  '<p>Última valoración: '+esc(book.last_session||"N/D")+' · '+esc(book.history.at(-1)?.nav??"N/D")+' USD · '+Object.keys(book.positions).length+' posiciones.</p></section>';
 const exits=gsSuspensionNotice(book)+gsExitJournal(book);
 if(!feed)return summary+exits+'<p class="trading-empty">El detalle de señales no está disponible en este momento.</p>';
 const slots=new Set([id]),plan=feed.opening_plans?.[day];
 const filter={...tradingFilter,side:"all"};
 const targets=deskActivity(feed,day,filter,"opening",slots);
 const fills=deskActivity(feed,day,filter,"fills",slots);
 const next=deskActivity(feed,day,filter,"next",slots);
 return summary+
  '<h3>Objetivos de apertura · '+esc(shortPaperDate(day))+'</h3>'+
  (targets.orders.length?deskSignalTable(targets.orders,"opening",plan,day,plan?.previous_session||day):'<p>Sin objetivos publicados.</p>')+
  '<h3>Operaciones paper de la sesión</h3>'+
  (fills.orders.length?deskSignalTable(fills.orders,"fills",plan,day,day):'<p>Sin movimientos registrados para esta sesión.</p>')+
  '<h3>Objetivos de la siguiente apertura</h3>'+
  (next.orders.length?deskSignalTable(next.orders,"next",next.plan,next.target,day):'<p>Sin próxima señal publicada.</p>')+exits;
}
function terminalHTML(){
 if(gsSlot(tradingFilter.slot))return gsTerminalHTML();
 const track=signalFeed?.tracks[tradingFilter.slot];
 if(!track)return '<p class="trading-empty">Selecciona un algoritmo para ver su actividad y recorrer las empresas registradas.</p>';
 if(tradingFilter.slot==="IL-039")return buyDipHealthHTML()+btdUniverseHTML();
 const {trace,rows}=terminalRows();
 const notes={
  classic:"Resultados de la regla por empresa, antes de aplicar los límites de la cartera.",
  ahp:"Filtros técnicos superados y selección final del método multicriterio.",
  monthly:"El diario conserva las empresas seleccionadas en este rebalanceo."
 };
 const otherDate=!trace&&track.analysis?.date;
 const description=trace?notes[trace.method]:
  "Plan de apertura, ejecuciones simuladas de la sesión y órdenes que quedaron previstas para la siguiente apertura.";
 const bookNote=terminalBookNote(terminalSessionEvidence(signalFeed,tradingDay(),tradingFilter.slot));
 const coverage=track.analysis_coverage;
 const stages={eligible:"elegibles",features:"con variables disponibles",evaluated:"evaluados",scored:"con puntuación"};
 const scope=coverage?coverage.eligible+" / "+coverage.total+" valores "+stages[coverage.stage]+
  " · "+shortPaperDate(coverage.date):"Cobertura del motor no publicada para esta cartera.";
 const more=terminalState.useLatest&&trace?.date!==tradingDay()?
  button("Volver al registro de la sesión","terminal-latest","selected","outline-btn"):
  otherDate?button("Ver análisis del "+shortPaperDate(otherDate),"terminal-latest","latest","outline-btn"):"";
 return (tradingFilter.slot==="IL-039"?buyDipHealthHTML():"")+
  '<div class="terminal-shell"><div id="terminal-activity"></div>'+
  '<div class="terminal-heading"><div><h4>Reproducción del registro · '+esc(shortPaperDate(trace?.date||tradingDay()))+
  '</h4><p>'+esc(description)+'</p>'+more+
  '<p><a href="./index.html?view=algorithm&amp;algorithm='+esc(tradingFilter.slot)+'">Consultar reglas del algoritmo</a></p></div>'+
  '<div class="terminal-buttons">'+(rows.length?
   '<button type="button" id="terminal-play" data-action="terminal-play">Reproducir</button>'+
   '<button type="button" data-action="terminal-next">Siguiente empresa</button>'+
   '<button type="button" data-action="terminal-all">Ver todo</button>':"")+'</div></div>'+
  '<p class="terminal-note terminal-scope"><strong>Cobertura del motor:</strong> '+esc(scope)+
  ' <strong>Reproducción:</strong> '+rows.length+' registros con este filtro.</p>'+
  (bookNote?'<p class="trading-coverage terminal-note">'+esc(bookNote)+'</p>':"")+
  (trace?.excluded?'<p class="terminal-note">'+esc(trace.excluded)+' incidencias de datos registradas.</p>':"")+
  (rows.length?'<div class="terminal-screen"><div class="terminal-progress">'+
   '<progress aria-label="Registros mostrados" max="'+rows.length+'" value="0"></progress><span id="terminal-count"></span></div>'+
   '<div id="terminal-visual" class="terminal-visual"></div>'+
   '<details class="terminal-ledger"><summary>Registro de empresas</summary>'+
   '<ol id="terminal-rows" aria-label="Resultados registrados por empresa"></ol></details></div>':
   '<p class="terminal-note">No hay resultados publicados para esta fecha y filtro.</p>')+
  '<p class="terminal-note">La reproducción recorre datos ya publicados. El estado del motor se consulta cada tres minutos.</p></div>';
}
const terminalPercent=new Intl.NumberFormat("es-ES",{style:"percent",maximumFractionDigits:1});

function terminalOutcome(ticker,result,trace){
 if(["buy","sell"].includes(result))return [signalNames[result],"Regla activada antes de aplicar los límites de cartera",result];
 if(result==="no_trigger"){
  const date=trace?.date;
  const day=Object.keys(signalFeed?.opening_plans||{}).find(day=>signalFeed.opening_plans[day].previous_session===date);
  const plan=signalFeed?.opening_plans?.[day]?.tracks[tradingFilter.slot];
  if(plan?.status==="recorded"&&plan.holdings.includes(ticker))
   return ["Mantener","Posición abierta sin orden prevista para la siguiente apertura","hold"];
  return ["Sin señal","La regla no activó una orden","neutral"];
 }
 if(result.startsWith("recorded_"))return [terminalLabels[result],"Ejecución registrada en el diario simulado",result.slice(9)];
 if(result.startsWith("next_")){
  const side=result.slice(5);
  return [terminalLabels[result],"Orden prevista para la siguiente apertura",side==="rebalance"?"neutral":side];
 }
 if(result==="Mantener")return [result,"Posición abierta sin orden prevista para la apertura","hold"];
 if(result==="selected")return ["Seleccionada","El algoritmo incluyó la empresa en su selección","buy"];
 if(result==="passed")return ["Pasa el filtro","Superó el filtro técnico y quedó fuera de la selección final","neutral"];
 if(result==="filtered")return ["Descartada","Quedó fuera en el filtro técnico","sell"];
 return [result,"Señal prevista para la apertura",result==="Comprar"?"buy":result==="Vender"?"sell":"neutral"];
}
function terminalCriteria(ticker,checks,trace){
 if(trace?.method==="ahp"){
  const ratios=trace.ratios?.[ticker]||{};
  return '<small class="terminal-metrics-label">% de sesiones con la condición</small>'+
   '<ul class="terminal-metrics">'+Object.entries(terminalRules).map(([key,label])=>{
    const value=ratios[key];
    const passed=checks.includes(key);
    return '<li data-pass="'+passed+'"><span>'+esc(label)+'</span>'+
     (value===undefined?'<span>Sin valor</span>':
      '<div class="terminal-meter" aria-hidden="true"><i style="--level:'+100*value+'%"></i></div>'+
      '<strong>'+esc(terminalPercent.format(value))+'</strong>')+
     '<small>'+(passed?"Cumple":"No cumple")+'</small></li>';
   }).join("")+'</ul>';
 }
 const text=trace?.method==="classic"?"Regla técnica evaluada":
  trace?.method==="monthly"?"Selección del rebalanceo":checks.join(" · ");
 return '<p class="terminal-evidence">'+esc(text)+'</p>';
}
function terminalConnector(direction,branched){
 const outgoing=["M0 50 C25 50 37 14 64 14","M0 50 C26 50 38 38 64 38",
  "M0 50 C26 50 38 62 64 62","M0 50 C25 50 37 86 64 86"];
 const incoming=["M0 14 C27 14 39 50 64 50","M0 38 C26 38 38 50 64 50",
  "M0 62 C26 62 38 50 64 50","M0 86 C27 86 39 50 64 50"];
 const paths=branched?(direction==="out"?outgoing:incoming):["M0 50 H64"];
 return '<div class="terminal-wire" data-wire="'+direction+'" aria-hidden="true">'+
  '<svg viewBox="0 0 64 100" preserveAspectRatio="none" focusable="false">'+paths.map(path=>
   '<path d="'+path+'"></path><path class="terminal-packet" pathLength="100" d="'+path+'"></path>').join("")+'</svg></div>';
}
function paintTerminalVisual(rows,trace){
 const node=$("terminal-visual");
 if(!node||!rows.length)return;
 const {stage,count}=terminalState;
 const index=Math.max(0,Math.min(rows.length-1,stage===2?count-1:count));
 const [ticker,result,checks]=rows[index];
 const [outcome,detail,tone]=terminalOutcome(ticker,result,trace);
 const steps=["Empresa","Evidencia","Resultado"];
 const html='<ol class="terminal-steps" aria-label="Pasos de la reproducción">'+steps.map((label,step)=>
  '<li'+(step===stage?' aria-current="step"':"")+'><span>0'+(step+1)+'</span>'+label+'</li>').join("")+'</ol>'+
  '<div class="terminal-board" data-stage="'+stage+'">'+
  '<div class="terminal-company"><span>REGISTRO '+(index+1)+' / '+rows.length+'</span><strong>'+esc(ticker)+'</strong></div>'+terminalConnector("out",trace?.method==="ahp")+
  '<div class="terminal-evaluation">'+(stage>=1?terminalCriteria(ticker,checks,trace):
   '<p class="terminal-evidence">'+(terminalState.timer?"Abriendo el registro…":"Lista para reproducir")+'</p>')+'</div>'+terminalConnector("in",trace?.method==="ahp")+
  '<div class="terminal-outcome" data-tone="'+(stage===2?tone:"neutral")+'"><span>Resultado registrado</span>'+
  (stage===2?'<strong>'+esc(outcome)+'</strong><small>'+esc(detail)+'</small>':
   '<strong class="terminal-awaiting">—</strong>')+'</div></div>';
 if(node.dataset.frame!==html){node.innerHTML=html;node.dataset.frame=html;}
}
function paintTerminalRows(){
 const list=$("terminal-rows");
 if(!list){paintTerminalMapFrame();return;}
 const {rows,trace}=terminalRows();
 const visible=Math.min(terminalState.count,rows.length);
 const progress=list.closest(".terminal-screen").querySelector("progress");
 progress.value=visible;
 $("terminal-count").textContent=visible+" / "+rows.length;
 const play=$("terminal-play");
 play.textContent=terminalState.timer?"Pausar":visible&&visible<rows.length?"Continuar":"Reproducir";
 const ledger=list.closest("details");
 const html=rows.slice(0,visible).map(([ticker,result,checks])=>
  '<li><strong>'+esc(ticker)+'</strong><span>'+esc(Object.hasOwn(terminalLabels,result)?terminalLabels[result]:result)+
  '</span><small>'+esc(checks.map(check=>Object.hasOwn(terminalRules,check)?terminalRules[check]:check).join(" · "))+'</small></li>').join("");
 if(list.dataset.rows!==html){list.innerHTML=html;list.dataset.rows=html;}
 if(ledger.open&&terminalState.timer)list.scrollTop=list.scrollHeight;
 paintTerminalVisual(rows,trace);
 paintTerminalMapFrame(rows,trace);
}
function stopTerminal(){
 clearInterval(terminalState.timer);
 terminalState.timer=null;
}
function resetTerminal(){
 stopTerminal();
 terminalState.count=0;
 terminalState.stage=0;
}
function runTerminalPlayback(action){
 const {rows}=terminalRows();
 if(!rows.length)return;
 const reduced=matchMedia("(prefers-reduced-motion: reduce)").matches;
 if(action==="terminal-play"&&terminalState.timer){stopTerminal();paintTerminalRows();return;}
 const single=action==="terminal-next";
 stopTerminal();
 if(action==="terminal-all"||reduced){
  terminalState.count=action==="terminal-all"||!single?rows.length:Math.min(terminalState.count+1,rows.length);
  terminalState.stage=2;
  if(action==="terminal-all")$("terminal-rows").closest("details").open=true;
  paintTerminalRows();
  return;
 }
 if(terminalState.count>=rows.length)resetTerminal();
 if(terminalState.stage===2)terminalState.stage=0;
 terminalState.timer=setInterval(()=>{
  if(!tradingRoomActive()||terminalState.mode!=="terminal"){stopTerminal();return;}
  const total=terminalRows().rows.length;
  if(terminalState.stage===2)terminalState.stage=0;
  else{
   terminalState.stage++;
   if(terminalState.stage===2){
    terminalState.count=Math.min(total,terminalState.count+1);
    if(single||terminalState.count>=total)stopTerminal();
   }
  }
  paintTerminalRows();
 },430);
 paintTerminalRows();
}

const terminalFamilies=[
 {id:"classic",label:"Clásicos S&P 500",note:"Indicadores técnicos",first:10,last:18},
 {id:"weekly",label:"Machine learning",note:"Selección semanal · ejecución observada",first:19,last:27},
 {id:"ahp",label:"Multicriterio",note:"Filtros técnicos y selección",first:37,last:37},
 {id:"fundamental",label:"Fundamental",note:"Capital Cycle y Buy The Dip",first:38,last:39},
 {id:"timesfm",label:"TimesFM",note:"Modelos de series temporales",first:40,last:43},
 {id:"genetic",label:"Genético",note:"Estrategia de referencia",first:44,last:44}
];
const mapFamily=slot=>["IL-057","IL-068"].includes(slot)?terminalFamilies[0]:terminalFamilies.find(family=>Number(slot.slice(3))>=family.first&&Number(slot.slice(3))<=family.last);
let expandedFamily=null;

function terminalMapHTML(){
 if(!signalFeed)return "";
 const day=tradingDay();
 const plan=signalFeed.opening_plans?.[day];
 const entries=Object.entries(signalFeed.tracks);
 const active=mapFamily(tradingFilter.slot)?.id;
 const selected=expandedFamily||active;
 const count=plan?Object.values(plan.tracks).reduce((total,track)=>total+track.orders.length,0):null;
 const branches=terminalFamilies.map((family,index)=>{
  const destination=18+32*Math.floor(index/2)+(index%2?4:-4);
  const d="M0 50 C35 50 40 "+destination+" 80 "+destination;
  return '<g data-family="'+family.id+'"><path d="'+d+'"></path><path class="terminal-map-packet" pathLength="100" d="'+d+'"></path></g>';
 }).join("");
 const groups=terminalFamilies.map(family=>{
  const members=entries.filter(([slot])=>mapFamily(slot)===family);
  const orders=plan?members.reduce((total,[slot])=>total+(plan.tracks[slot]?.orders.length||0),0):null;
  const incomplete=plan&&members.some(([slot])=>["stale","paused","unavailable"].includes(plan.tracks[slot]?.status));
  const countLabel=!orders&&incomplete?"plan incompleto":"órdenes";
  return '<button type="button" class="terminal-map-family" data-action="terminal-family" data-value="'+family.id+
   '" data-family="'+family.id+'" aria-expanded="'+(selected===family.id)+'" aria-controls="terminal-map-algorithms">'+
   '<span class="terminal-map-dot" aria-hidden="true"></span><span><strong>'+esc(family.label)+'</strong><small>'+
   esc(family.note)+'</small></span><span class="terminal-map-order-count">'+(orders??"—")+'<small>'+countLabel+'</small></span></button>';
 }).join("");
 const family=terminalFamilies.find(item=>item.id===selected);
 const algorithms=family?entries.filter(([slot])=>mapFamily(slot)===family).map(([slot,track])=>{
  const entry=plan?.tracks[slot];
  const status=entry?.status==="archived"?" · Archivo":
   track.status==="paused"&&(track.pause_date===day||entry?.status==="paused")?" · Pausada":"";
  return '<button type="button" data-action="terminal-map-algorithm" data-value="'+esc(slot)+
   '" aria-pressed="'+(tradingFilter.slot===slot)+'"><small>'+esc(slot+status)+'</small>'+esc(track.label)+'</button>';
 }).join(""):"";
 const totals=[[terminalFamilies.length,"Familias"],[entries.length,"Carteras con diario"],[count??"—","Órdenes previstas"]];
 const canPlay=terminalRows().rows.length>0;
 return '<div class="terminal-map-head"><div><h3 id="terminal-map-title">Mapa de motores</h3>'+
  '<p>Sesión '+esc(shortPaperDate(day))+' · Elige una familia y un algoritmo.</p></div>'+
  '<dl class="terminal-map-totals">'+totals.map(([value,label])=>'<div><dt>'+esc(label)+'</dt><dd>'+esc(value)+'</dd></div>').join("")+
  '</dl></div><div class="terminal-map-diagram">'+
  '<div class="terminal-map-origin"><div class="terminal-map-hub"><span>MIDAS</span><small id="terminal-map-progress">Selección de motor</small></div></div>'+
  '<svg class="terminal-map-links" viewBox="0 0 80 100" preserveAspectRatio="none" aria-hidden="true" focusable="false">'+branches+'</svg>'+
  '<div class="terminal-map-families">'+groups+'</div></div>'+
  '<div id="terminal-map-algorithms"'+(algorithms?"":' hidden')+'>'+
  (algorithms?'<h4>'+esc(family.label)+'</h4><div class="terminal-map-choices">'+algorithms+'</div>':"")+'</div>'+
  '<div class="terminal-map-log"><div><h4>Registro de reproducción</h4>'+
  (canPlay?'<button type="button" class="outline-btn" id="terminal-map-play" data-action="terminal-play">Reproducir</button>':"")+
  '</div><div id="terminal-map-events"></div></div>';
}
function paintTerminalMap(){
 const map=$("terminal-map");
 if(!map)return;
 const html=terminalMapHTML();
 if(map.dataset.content!==html){
  const focused=map.contains(document.activeElement)?document.activeElement:null;
  map.innerHTML=html;
  map.dataset.content=html;
  if(focused?.id)$(focused.id)?.focus({preventScroll:true});
  else if(focused?.dataset.action){
   [...map.querySelectorAll("button")].find(button=>button.dataset.action===focused.dataset.action&&
    button.dataset.value===focused.dataset.value)?.focus({preventScroll:true});
  }
 }
}
function paintTerminalMapFrame(rows=[],trace=null){
 const map=$("terminal-map"),events=$("terminal-map-events");
 if(!map||!events)return;
 const active=expandedFamily||mapFamily(tradingFilter.slot)?.id;
 for(const branch of map.querySelectorAll("[data-family]"))
  branch.classList.toggle("is-active",branch.dataset.family===active);
 map.dataset.playing=String(Boolean(terminalState.timer));
 const visible=Math.min(terminalState.count,rows.length);
 const play=$("terminal-map-play");
 if(play)play.textContent=$("terminal-play")?.textContent||"Reproducir";
 const progress=$("terminal-map-progress");
 progress.textContent=rows.length?visible+" / "+rows.length+" registros":"Selección de motor";
 const note=terminalBookNote(terminalSessionEvidence(signalFeed,tradingDay(),tradingFilter.slot));
 const empty=rows.length?"Pulsa Reproducir para recorrer el registro.":note||
  (tradingFilter.slot?"Sin registros para esta sesión y filtro.":"Selecciona un algoritmo.");
 const html=visible?'<ul>'+rows.slice(Math.max(0,visible-3),visible).map(([ticker,result])=>{
  const [label,,tone]=terminalOutcome(ticker,result,trace);
  return '<li data-tone="'+esc(tone)+'"><strong>'+esc(ticker)+'</strong><span>'+esc(label)+'</span></li>';
 }).join("")+'</ul>':
  '<p>'+esc(empty)+'</p>';
 if(events.dataset.content!==html){events.innerHTML=html;events.dataset.content=html;}
}

function tradingTabs(){
 const health=state.view==="monitoring";
 return '<div class="terminal-mode competition-section-tabs" role="group" aria-label="Apartados de la competición de algoritmos">'+
  '<button type="button" class="outline-btn" data-action="navigate" data-value="competition" aria-pressed="'+(state.view==="competition")+'">Clasificación</button>'+
  monitoringTabs.map(([key,label])=>
   '<button type="button" class="outline-btn" data-action="monitoring-tab" data-value="'+key+
   '" aria-pressed="'+(health&&(state.monitoringTab===key||key==="history"&&["operations","daily"].includes(state.monitoringTab)))+'">'+label+'</button>').join("")+'</div>';
}
function tradingRoom(){
 const health=state.view==="monitoring";
 const header='<section class="trading-room" aria-labelledby="trading-title">'+
  '<header class="trading-mast"><div><h2 id="trading-title">Competición de algoritmos</h2>'+
  '<p>Clasificación, señales y seguimiento operativo de carteras simuladas. No envía órdenes reales.</p></div>'+
  (health?"":'<div class="trading-feed"><div class="trading-feed-status"><span id="trading-published">'+esc(tradingStatus())+'</span>'+
  '<small id="trading-refresh-result" role="status" aria-live="polite" data-refresh-state="'+esc(signalRefresh.state)+'">'+
  esc(tradingRefreshFeedback())+'</small></div>'+
  '<button id="trading-refresh-button" type="button" data-action="live-signals-refresh"'+
  (signalRequest?' disabled':'')+'>'+(signalRequest?'Comprobando…':'Actualizar')+'</button></div>')+'</header>'+
  '<div class="trading-workspace">'+tradingTabs();
 if(health)return header+monitoring()+'</div></section>';
 return header+'<p class="trading-cadence">El diario se consulta cada 30 segundos. Los gráficos muestran cierres auditados.</p>'+
  '<div class="trading-controls"><div><label for="trading-date">Sesión</label><select id="trading-date"'+
   (tradingDay()?"":" disabled")+'>'+tradingDates()+'</select></div>'+
  '<div id="desk-algorithm-picker"><span class="desk-control-label">Algoritmos</span><div id="desk-algorithm-filters"></div></div>'+
  '<div id="terminal-algorithm-picker" hidden><label for="trading-algorithm">Algoritmo</label><select id="trading-algorithm"'+
   (signalFeed?"":" disabled")+'>'+tradingAlgorithms()+'</select></div>'+
  '<div id="desk-phase-picker"><label for="desk-phase">Vista de señales</label><select id="desk-phase">'+
   tradingOptions(Object.entries(deskPhases),tradingDesk.phase)+'</select></div>'+
  '<div><label for="trading-ticker">Ticker</label><input id="trading-ticker" type="search" maxlength="14" placeholder="Ej. AAPL" value="'+esc(tradingFilter.ticker)+'"></div></div>'+
  '<div class="trading-filters" role="group" aria-label="Tipo de señal">'+
  Object.entries(tradingSides).map(([key,label])=>'<button type="button" data-action="trading-side" data-value="'+key+
   '" aria-pressed="'+(tradingFilter.side===key)+'">'+label+' <span>—</span></button>').join("")+'</div>'+
  '<section id="terminal-map" class="terminal-map" aria-labelledby="terminal-map-title" hidden></section>'+
  '<div id="trading-results"></div><div id="trading-operational-clock"></div></div></section>';
}
function paintTradingRoom(){
 if(!tradingRoomActive())return;
 const results=$("trading-results");
 if(!results)return;
 const model=deskActivity(tradingFeed(),tradingDay(),tradingFilter,tradingDesk.phase,tradingDesk.slots);
 const date=$("trading-date"),algorithm=$("trading-algorithm");
 const dates=tradingDates(),algorithms=tradingAlgorithms();
 if(date.dataset.options!==dates){date.innerHTML=dates;date.dataset.options=dates;}
 if(algorithm.dataset.options!==algorithms){algorithm.innerHTML=algorithms;algorithm.dataset.options=algorithms;}
 date.disabled=!tradingDay();
 algorithm.disabled=!signalFeed;
 const terminal=terminalState.mode==="terminal";
 const searchLabel=document.querySelector('label[for="trading-ticker"]');
 if(searchLabel)searchLabel.textContent=terminal&&tradingFilter.slot==="IL-039"?"Ticker o empresa":"Ticker";
 $("terminal-algorithm-picker").hidden=!terminal;
 $("desk-algorithm-picker").hidden=terminal;
 $("desk-phase-picker").hidden=terminal;
 const filters=$("desk-algorithm-filters"),filterHTML=deskAlgorithmFilters();
 if(filters.dataset.content!==filterHTML){
  const open=$("desk-algorithms")?.open;
  const active=document.activeElement;
  const slot=filters.contains(active)?active.dataset.deskAlgorithm:null;
  filters.innerHTML=filterHTML;
  filters.dataset.content=filterHTML;
  if(open)$("desk-algorithms").open=true;
  if(slot)filters.querySelector('[data-desk-algorithm="'+slot+'"]')?.focus({preventScroll:true});
 }
 const published=$("trading-published"),status=tradingStatus();
 if(published.textContent!==status)published.textContent=status;
 paintTradingRefresh();
 for(const chip of document.querySelectorAll("[data-action='trading-side']")){
  chip.setAttribute("aria-pressed",String(chip.dataset.value===tradingFilter.side));
  chip.querySelector("span").textContent=model.plan?model.counts[chip.dataset.value]:"—";
 }
 for(const tab of document.querySelectorAll("[data-action='trading-mode']")){
  tab.setAttribute("aria-pressed",String(tab.dataset.value===terminalState.mode));
 }
 document.querySelector(".trading-filters").hidden=terminal;
 paintOperationalClock();
 const hideOriginalMap=tradingFilter.slot==="IL-039";
 $("terminal-map").hidden=!terminal||!signalFeed||hideOriginalMap||gsSlot(tradingFilter.slot);
 if(terminal){
  if(tradingFilter.slot!=="IL-039"&&!gsSlot(tradingFilter.slot))paintTerminalMap();
  const content=terminalHTML();
  if(results.dataset.terminal!==content){
   const priorScroll=results.querySelector(".btd-table-wrap")?.scrollTop??0;
   results.innerHTML=content;
   results.dataset.terminal=content;
   if(tradingFilter.slot==="IL-039"){
    const view=results.querySelector(".btd-table-wrap");
    if(view)view.scrollTop=priorScroll;
   }
  }
  if(!gsSlot(tradingFilter.slot)){
   paintTerminalRows();
   paintTerminalActivity();
   void refreshTerminalActivity();
  }
  return;
 }
 delete results.dataset.terminal;
 const focus=results.contains(document.activeElement)?document.activeElement:null;
 results.innerHTML=deskResults(model);
 if(focus?.dataset.action)
  [...results.querySelectorAll("button")].find(button=>button.dataset.action===focus.dataset.action&&
   button.dataset.value===focus.dataset.value)?.focus({preventScroll:true});
}

// Header filters are a presentation layer over the two verified registers.
// Exact displayed values define the facets; underlying journals stay unchanged.
// Independent view state survives automatic refreshes and navigation.
const registerViews={
 today:{filters:new Map(),sort:null,binding:null},
 operations:{filters:new Map(),sort:{index:1,descending:false},binding:null}
};
const registerColumns={
 today:["text","text","time","text","number","text","text","number","number","number","number","text"],
 operations:["text","date","text","number","text","text","number","number","number","number","number","text"]
};
const registerCollator=new Intl.Collator("es",{numeric:true,sensitivity:"base"});
let registerPopup=null;
function registerCellValue(value){
 return String(value??"").replace(/\s+/g," ").trim()||"—";
}
function registerSortValue(value,type){
 const v=registerCellValue(value);
 if(v==="—"||v==="N/D")return {missing:true};
 if(type==="number"){
  const m=v.match(/^([+\-−]?\d[\d.]*(?:,\d+)?)(?:\s*(USD|EUR|%))?\*?$/);
  if(!m)return {missing:true};
  const n=Number(m[1].replaceAll(".","").replace(",",".").replace("−","-"));
  return Number.isFinite(n)?{number:n,unit:m[2]||""}:{missing:true};
 }
 if(type==="time"){
  const m=v.match(/^(\d{1,2}):(\d{2})(?:\s*\(\+1\))?$/);
  if(m)return {number:Number(m[1])*60+Number(m[2])+(v.includes("(+1)")?1440:0),unit:""};
 }
 return {text:v};
}
function registerCompare(a,b,type,descending=false){
 const x=registerSortValue(a,type),y=registerSortValue(b,type);
 if(x.missing||y.missing)return x.missing===y.missing?0:x.missing?1:-1;
 // Currency is not converted or treated as a comparable monetary amount.
 // Group by displayed unit, then sort numeric values inside each unit.
 if(x.number!==undefined&&y.number!==undefined){
  const u=registerCollator.compare(x.unit,y.unit);
  return u||((descending?-1:1)*(x.number-y.number));
 }
 const n=registerCollator.compare(x.text??String(a),y.text??String(b));
 return descending?-n:n;
}
function registerMatches(values,filters,except=-1){
 for(const [index,allowed] of filters)if(index!==except&&!allowed.has(values[index]))return false;
 return true;
}
function registerFacet(rows,filters,index){
 const counts=new Map();
 for(const row of rows)if(registerMatches(row.values,filters,index)){
  const value=row.values[index];
  counts.set(value,(counts.get(value)||0)+1);
 }
 // Keep active values accessible even when another filter or a new live
 // snapshot removes all their matching rows.
 for(const value of filters.get(index)||[])if(!counts.has(value))counts.set(value,0);
 return counts;
}
function registerElement(tag,cls,text){
 const node=document.createElement(tag);
 if(cls)node.className=cls;
 if(text!==undefined)node.textContent=text;
 return node;
}
function registerButton(label,cls,fn){
 const b=registerElement("button",cls,label);b.type="button";b.addEventListener("click",fn);return b;
}
function closeRegisterPopup(restore=false){
 if(!registerPopup)return;
 const p=registerPopup;registerPopup=null;
 p.anchor?.setAttribute("aria-expanded","false");
 p.root.remove();
 if(restore&&p.anchor?.isConnected)p.anchor.focus({preventScroll:true});
}
function placeRegisterPopup(){
 const p=registerPopup;
 if(!p)return;
 if(!p.anchor?.isConnected){closeRegisterPopup();return;}
 const rect=p.anchor.getBoundingClientRect(),width=Math.min(340,window.innerWidth-16);
 p.root.style.width=width+"px";
 p.root.style.left=Math.max(8,Math.min(rect.right-width,window.innerWidth-width-8))+"px";
 const height=p.root.offsetHeight;
 const top=rect.bottom+5+height<=window.innerHeight-8?rect.bottom+5:
  Math.max(8,Math.min(rect.top-height-5,window.innerHeight-height-8));
 p.root.style.top=top+"px";
}
function registerUpdate(binding,reorder=false){
 const {view,table,rows,kind}=binding,sort=view.sort;
 if(reorder){
  const ordered=[...rows];
  if(sort)ordered.sort((a,b)=>registerCompare(a.values[sort.index],b.values[sort.index],
    registerColumns[kind][sort.index],sort.descending)||a.ordinal-b.ordinal);
  const fragment=document.createDocumentFragment();
  for(const row of ordered)fragment.append(row.node);
  table.tBodies[0].append(fragment);
 }
 let visible=0;
 for(const row of rows){
  const show=registerMatches(row.values,view.filters);
  row.node.hidden=!show;if(show)visible++;
 }
 binding.counter.textContent=new Intl.NumberFormat("es-ES").format(visible)+" de "+
  new Intl.NumberFormat("es-ES").format(rows.length)+" registros";
 binding.reset.disabled=!view.filters.size&&!(kind==="operations"&&state.monitoringStrategy);
 for(const [index,head] of binding.headers.entries()){
  const active=view.filters.has(index),sorted=sort?.index===index;
  head.filter.classList.toggle("is-filtered",active);
  head.filter.setAttribute("aria-label",(active?"Filtro activo: ":"Filtrar ")+head.label);
  head.filter.title=(active?"Filtro activo: ":"Filtrar ")+head.label;
  head.th.setAttribute("aria-sort",sorted?(sort.descending?"descending":"ascending"):"none");
  head.sortMark.textContent=sorted?(sort.descending?"↓":"↑"):"";
 }
}
function registerSetSort(binding,index,descending){
 binding.view.sort={index,descending};
 registerUpdate(binding,true);
}
function registerPopupValues(p){
 const binding=p.binding,view=binding.view;
 const values=registerFacet(binding.rows,view.filters,p.index);
 if(p.draft)for(const value of p.draft)if(!values.has(value))values.set(value,0);
 const type=registerColumns[binding.kind][p.index];
 return [...values].sort((a,b)=>registerCompare(a[0],b[0],type));
}
function registerPaintOptions(p){
 if(registerPopup!==p)return;
 const query=p.search.value.trim().toLocaleLowerCase("es");
 const all=registerPopupValues(p);
 const options=all.filter(([value])=>value.toLocaleLowerCase("es").includes(query));
 p.matches=options.map(([value])=>value);
 p.list.replaceChildren();
 const fragment=document.createDocumentFragment();
 for(const [value,count] of options.slice(0,p.limit)){
  const line=registerElement("label","register-filter-option");
  const check=registerElement("input");check.type="checkbox";
  check.checked=p.draft===null||p.draft.has(value);
  check.addEventListener("change",()=>{
   if(p.draft===null)p.draft=new Set(all.map(([v])=>v));
   if(check.checked)p.draft.add(value);else p.draft.delete(value);
   registerPopupSelection(p);
  });
  const caption=registerElement("span","",value);caption.title=value;
  line.append(check,caption,registerElement("small","",String(count)));fragment.append(line);
 }
 p.list.append(fragment);
 if(!options.length)p.list.append(registerElement("p","register-filter-empty","Sin valores que coincidan."));
 p.more.hidden=options.length<=p.limit;
 p.more.textContent="Mostrar más ("+Math.max(0,options.length-p.limit)+")";
 p.count.textContent=options.length+" valores"+(query?" encontrados":" disponibles");
 registerPopupSelection(p);
 placeRegisterPopup();
}
function registerPopupSelection(p){
 p.selection.textContent=p.draft===null?"Todos los valores (incluidas nuevas filas)":p.draft.size+" valores seleccionados";
}
function openRegisterPopup(binding,index){
 const current=registerPopup;
 if(current?.kind===binding.kind&&current.index===index){closeRegisterPopup(true);return;}
 closeRegisterPopup();
 const head=binding.headers[index],root=registerElement("div","register-filter-popup");
 root.setAttribute("role","dialog");root.setAttribute("aria-label","Ordenar y filtrar "+head.label);
 const title=registerElement("div","register-filter-title",head.label);
 const close=registerButton("×","register-filter-close",()=>closeRegisterPopup(true));
 close.setAttribute("aria-label","Cerrar filtro");title.append(close);root.append(title);
 const p={kind:binding.kind,index,binding,anchor:head.filter,root,
  draft:binding.view.filters.has(index)?new Set(binding.view.filters.get(index)):null,limit:160};
 registerPopup=p;
 const sort=registerElement("div","register-filter-actions");
 sort.append(registerButton("↑ Ascendente","",()=>{registerSetSort(p.binding,index,false);closeRegisterPopup(true);}),
  registerButton("↓ Descendente","",()=>{registerSetSort(p.binding,index,true);closeRegisterPopup(true);}));
 root.append(sort);
 p.search=registerElement("input","register-filter-search");p.search.type="search";
 p.search.placeholder="Buscar valores…";p.search.setAttribute("aria-label","Buscar valores de "+head.label);
 p.search.addEventListener("input",()=>{p.limit=160;registerPaintOptions(p);});root.append(p.search);
 const choose=registerElement("div","register-filter-actions");
 choose.append(registerButton("Todos","",()=>{p.draft=null;registerPaintOptions(p);}),
  registerButton("Ninguno","",()=>{p.draft=new Set();registerPaintOptions(p);}),
  registerButton("Seleccionar coincidencias","",()=>{
   if(p.draft!==null)for(const value of p.matches)p.draft.add(value);
   registerPaintOptions(p);
  }),registerButton("Quitar coincidencias","",()=>{
   if(p.draft===null)p.draft=new Set(registerPopupValues(p).map(([v])=>v));
   for(const value of p.matches)p.draft.delete(value);
   registerPaintOptions(p);
  }));
 root.append(choose);
 p.count=registerElement("small","register-filter-caption");
 p.list=registerElement("div","register-filter-values");
 p.more=registerButton("Mostrar más","register-filter-more",()=>{p.limit+=160;registerPaintOptions(p);});
 p.selection=registerElement("small","register-filter-caption");
 root.append(p.count,p.list,p.more,p.selection);
 const footer=registerElement("div","register-filter-actions register-filter-footer");
 footer.append(registerButton("Borrar filtro","",()=>{
  p.binding.view.filters.delete(index);registerUpdate(p.binding);closeRegisterPopup(true);
 }),registerButton("Aplicar","register-filter-apply",()=>{
  if(p.draft===null)p.binding.view.filters.delete(index);
  else p.binding.view.filters.set(index,new Set(p.draft));
  registerUpdate(p.binding);closeRegisterPopup(true);
 }));
 root.append(footer);document.body.append(root);
 head.filter.setAttribute("aria-expanded","true");
 registerPaintOptions(p);
 p.search.focus({preventScroll:true});
}
function mountRegisterTables(){
 const kind=liveSessionActive()?"today":state.view==="monitoring"&&state.monitoringTab==="operations"?"operations":null;
 for(const [key,view] of Object.entries(registerViews))if(key!==kind)view.binding=null;
 const root=kind==="today"?$("monitoring-live-status"):kind==="operations"?$("monitoring-trade-table"):null;
 const table=root?.querySelector("table.session-flat-table");
 if(!kind||!table||!table.tBodies.length){
  if(registerPopup)closeRegisterPopup();
  if(kind)registerViews[kind].binding=null;
  return;
 }
 const view=registerViews[kind];
 if(view.binding?.table===table)return;
 const headers=[...table.tHead.rows[0].cells];
 if(headers.length!==registerColumns[kind].length)return;
 const rows=[...table.tBodies[0].rows].map((node,ordinal)=>({
  node,ordinal,values:[...node.cells].map(cell=>registerCellValue(cell.textContent))
 }));
 const bar=registerElement("div","register-filter-bar");
 const counter=registerElement("span","register-filter-count");
 counter.setAttribute("role","status");counter.setAttribute("aria-live","polite");
 const binding={kind,view,table,rows,headers:[],counter,reset:null};
 const reset=registerButton("Limpiar filtros","register-filter-reset",()=>{
  view.filters.clear();closeRegisterPopup();
  if(kind==="operations"&&state.monitoringStrategy){state.monitoringStrategy="";render();return;}
  registerUpdate(binding);
 });
 binding.reset=reset;
 bar.append(counter,reset);table.parentElement.before(bar);
 for(const [index,th] of headers.entries()){
  const label=registerCellValue(th.querySelector("button")?.textContent||th.textContent).replace(/\s*[↑↓↕]$/,"");
  const group=registerElement("div","register-filter-header");
  const sort=registerButton(label,"register-column-sort",()=>{
   const old=view.sort;
   registerSetSort(binding,index,old?.index===index?!old.descending:false);
  });
  sort.title="Ordenar por "+label;
  const sortMark=registerElement("span","register-sort-mark");sort.append(sortMark);
  const filter=registerButton("▾","register-column-filter",()=>openRegisterPopup(binding,index));
  filter.setAttribute("aria-haspopup","dialog");filter.setAttribute("aria-expanded","false");
  group.append(sort,filter);th.replaceChildren(group);
  binding.headers.push({th,label,sortMark,filter});
 }
 view.binding=binding;
 registerUpdate(binding,Boolean(view.sort));
 if(registerPopup){
  if(registerPopup.kind!==kind){closeRegisterPopup();return;}
  registerPopup.binding=binding;registerPopup.anchor=binding.headers[registerPopup.index].filter;
  registerPopup.anchor.setAttribute("aria-expanded","true");registerPaintOptions(registerPopup);
 }
}
function installRegisterInteraction(){
 document.addEventListener("pointerdown",e=>{
  if(registerPopup&&!registerPopup.root.contains(e.target)&&!registerPopup.anchor.contains(e.target)&&
     !e.target.closest?.(".register-column-filter"))closeRegisterPopup();
 });
 document.addEventListener("keydown",e=>{
  if(e.key==="Escape"&&registerPopup){e.preventDefault();closeRegisterPopup(true);}
 });
 window.addEventListener("resize",placeRegisterPopup,{passive:true});
 window.addEventListener("scroll",placeRegisterPopup,{passive:true});
}

function liveSessionHTML(){
 // Verified public lifecycle roster, not the daily workflow denominator.
 const roster=Array.isArray(state.fullRoster?.entries)?
  state.fullRoster.entries.filter(entry=>strategyCompetitionPhase(entry.slot)==="active")
   .map(entry=>({slot:entry.slot,name:originalStrategyName(entry),group:entry.group})):null;
 return renderLiveSession(currentSession(),liveSessionData,Date.now(),
  state.executionHistoryStatus==="pending",roster?.length??null,
  {clock:operationClock,clockError:operationClockError,roster,originalPaper:state.originalPaper,debate:state.debatePaper,cycle:state.cyclePaper,gs:state.gsQuantPaper,signals:signalFeed,audit:state.operationsAudit});
}
function paintLiveSession(){
 const panel=$("monitoring-live-status");
 if(!panel||!liveSessionActive())return;
 const focused=panel.contains(document.activeElement)?document.activeElement:null;
 const refresh=focused?.dataset.action==="live-session-refresh",href=focused?.closest("a")?.href;
 panel.innerHTML=liveSessionHTML();
 mountRegisterTables();
 if(refresh)panel.querySelector("[data-action='live-session-refresh']")?.focus({preventScroll:true});
 else if(href)[...panel.querySelectorAll("a")].find(link=>link.href===href)?.focus({preventScroll:true});
}
async function refreshLiveSession(force=false){
 if(!liveSessionActive()||document.hidden)return;
 void refreshOperationalClock(force);
 if(liveSessionRequest)return;
 const session=currentSession();
 if(!session.lanes){paintLiveSession();return;}
 const now=Date.now();
 if(liveSessionData?.date===session.date&&now-liveLastRequest<(force?30_000:LIVE_REFRESH_MS))return;
 liveLastRequest=now;
 void loadDebatePaper();void loadCyclePaper();
 void loadGSQuantPaper();
 void refreshLiveSignals(force);
 liveSessionRequest=readLiveAttempts(session,fetch,liveJobCache);
 try{
  const result=await liveSessionRequest;
  liveSessionData={date:session.date,status:"ok",checked:Date.now(),...result};
 }catch{
  const previous=liveSessionData?.date===session.date?liveSessionData:null;
  liveSessionData={date:session.date,status:"error",checked:previous?.checked,attempts:previous?.attempts??[]};
 }finally{
  liveSessionRequest=null;
  paintLiveSession();
 }
}
function refreshActiveMonitoring(){
 if(document.hidden)return;
 if(dailyHistoryActive())void loadExecutionHistory();
 else void refreshLiveSession();
}
document.addEventListener("visibilitychange",()=>{
 refreshActiveMonitoring();
 void refreshTerminalActivity();
 void refreshLiveSignals();
});
setInterval(refreshActiveMonitoring,LIVE_REFRESH_MS);
setInterval(()=>{void refreshTerminalActivity();},LIVE_REFRESH_MS);
setInterval(()=>{void refreshLiveSignals();},TRADING_REFRESH_MS);
setInterval(()=>{void refreshOperationalClock();},TRADING_REFRESH_MS);

function verifyExecutionHistory(doc){
 if(!doc||doc.schema!=="midas_daily_execution_health_v1"||
    !["verified_github_actions","unavailable"].includes(doc.status))throw Error("Registro diario inválido");
 if(!Array.isArray(doc.days))throw Error("Sin filas comprobables");
 if(doc.status==="unavailable"){
  if(doc.days.length)throw Error("Fuente caída con recuentos ficticios");
  return doc;
 }
 if(doc.slot_count!==65||doc.automated_slots!==28||doc.days.length>500)
  throw Error("Inventario diario inesperado");
 let previous="9999-99-99";
 for(const d of doc.days){
  if(!/^\d{4}-\d{2}-\d{2}$/.test(d.date)||d.date>=previous)
   throw Error("Fecha diaria inválida");
  previous=d.date;
  const total=d.date>="2026-12-30"?65:64;
  const validId=id=>/^IL-\d{3}$/.test(id)&&((Number(id.slice(3))>=1&&Number(id.slice(3))<=64)||(id==="IL-068"&&total===65));
  if(!Array.isArray(d.journals)||d.journals.length>128)throw Error("Sin evidencia contable válida");
  const journalKeys=new Set(), recovered=new Set(), journalSlots=new Set();
  for(const j of d.journals){
   const key=j.slot+"/"+j.cohort;
   if(!validId(j.slot)||journalKeys.has(key)||
      !Number.isFinite(j.nav)||j.nav<0||!/^[A-Z]{3}$/.test(j.currency)||
      typeof j.cohort!=="string"||typeof j.inactive!=="boolean"||typeof j.recovered!=="boolean"||
      !/^[a-f0-9]{64}$/.test(j.source_sha256)||
      !/^https:\/\/github\.com\/idealab2026\/laboratorio-cuantitativo\/blob\/(?:main|[a-f0-9]{40})\/[A-Za-z0-9_./-]+$/.test(j.source_url)||
      j.source_url.includes("/../"))throw Error("Diario sin trazabilidad institucional");
   journalKeys.add(key);journalSlots.add(j.slot);if(j.recovered)recovered.add(j.slot);
  }
  if(d.journal_count!==journalSlots.size||d.recovered_count!==recovered.size||
     d.recovered_failures!==d.details.filter(x=>x.status==="failure"&&recovered.has(x.slot)).length)
   throw Error("Recuperaciones y diarios no conciliados");
  if(d.data_status==="archived_observations"){
   const keys=["success","failure","unverified"];
   if(keys.some(k=>!Number.isInteger(d[k])||d[k]<0)||
      keys.reduce((n,k)=>n+d[k],0)!==d.expected||d.details.length!==d.expected||
      keys.some(k=>d[k]!==d.details.filter(x=>x.status===k).length)||
      ["not_run","pending","not_scheduled","complete"].some(k=>d[k]!==null))
    throw Error("Archivo histórico con programación inventada");
   const ids=new Set();
   for(const item of d.details){
    if(!validId(item.slot)||ids.has(item.slot)||
       !["success","failure","unverified"].includes(item.status)||!Array.isArray(item.workflows)||!item.workflows.length)
     throw Error("Resultado archivado inválido");
    ids.add(item.slot);
    for(const w of item.workflows){
     if(w.source_kind!=="reviewed_archive"||w.run_url!==null||w.run_id!==null||
        !/^[a-z0-9_-]+\.yml$/.test(w.workflow)||!/^ARCH-\d{4}$/.test(w.evidence_id)||
        !Number.isInteger(w.attempts)||w.attempts<1||!keys.includes(w.status)||
        !/^[a-f0-9]{64}$/.test(w.evidence_sha256)||
        !/^https:\/\/github\.com\/idealab2026\/laboratorio-cuantitativo\/blob\/(?:main|[a-f0-9]{40})\/data\/execution-history-archive\.json$/.test(w.evidence_url))
      throw Error("Evidencia archivada sin revisión institucional");
    }
   }
   continue;
  }
  if(d.data_status==="not_verifiable"){
   if(d.details.length!==0||d.complete!==null||
      ["expected","success","failure","not_run","pending","unverified","not_scheduled"].some(k=>d[k]!==null))
    throw Error("Sin histórico pero con resultados inventados");
   continue;
  }
  if(!["verified","partially_verified"].includes(d.data_status))
   throw Error("Cobertura diaria desconocida");
  if(!Number.isInteger(d.expected)||!Number.isInteger(d.not_scheduled)||
     d.expected+d.not_scheduled!==total||!Array.isArray(d.details)||d.details.length!==d.expected)
   throw Error("Inventario diario no conciliado");
  let sum=0;const ids=new Set();
  for(const key of ["success","failure","not_run","pending","unverified"]){
   if(!Number.isInteger(d[key])||d[key]<0)throw Error("Recuento diario incorrecto");
   sum+=d[key];
  }
  if(sum!==d.expected)throw Error("Resultados de ejecución no conciliados");
  for(const item of d.details){
   if(!validId(item.slot)||ids.has(item.slot)||
      !["success","failure","not_run","pending","unverified"].includes(item.status)||
      !Array.isArray(item.workflows)||!item.workflows.length)
    throw Error("Algoritmo duplicado o sin trazabilidad");
   ids.add(item.slot);
   for(const workflow of item.workflows){
    if(!/^[a-z0-9_-]+\.yml$/.test(workflow.workflow)||
       (workflow.run_url&&!/^https:\/\/github\.com\/idealab2026\/laboratorio-cuantitativo\/actions\/runs\/\d+$/.test(workflow.run_url)))
      throw Error("Enlace de ejecución no autorizado");
   }
  }
 }
 return doc;
}
function renderDailyExecutionTable(doc,status,roster){
 if(status==="pending")return '<p class="audit-method-note">Consultando diarios conservados y ejecuciones programadas…</p>';
 if(!["verified","stale"].includes(status)||!doc||doc.status!=="verified_github_actions")
  return '<p class="audit-method-note">No se ha podido verificar el histórico de sesiones. No se muestran ceros ni fallos inventados.</p>';
 const num=v=>v===null?"N/D":new Intl.NumberFormat("es-ES").format(v);
 const names=new Map((roster?.entries||[]).map(e=>[e.slot,e.name]));
 const captions={success:"Correcto",failure:"Falló originalmente",not_run:"Sin ejecución",pending:"Pendiente",unverified:"Sin evidencia histórica"};
 const rows=doc.days.map(day=>{
  const label=day.date.split("-").reverse().join("/");
  const bySlot=new Map(day.details.map(d=>[d.slot,d]));
  const journals=new Map();
  for(const j of day.journals){if(!journals.has(j.slot))journals.set(j.slot,[]);journals.get(j.slot).push(j);}
  const ids=[...new Set([...bySlot.keys(),...journals.keys()])].sort((a,b)=>{
   const rank={failure:0,not_run:1,unverified:2,pending:3,success:4};
   return (rank[bySlot.get(a)?.status]??5)-(rank[bySlot.get(b)?.status]??5)||a.localeCompare(b);
  });
  const expanded=ids.length?'<details class="daily-execution-details"><summary>Ver '+ids.length+(ids.length===1?' algoritmo':' algoritmos')+'</summary>'+
   '<div class="daily-execution-subtable"><table><thead><tr><th>Algoritmo</th><th>Diario conservado</th><th>Automatización</th><th>Evidencia</th></tr></thead><tbody>'+
   ids.map(sid=>{
    const d=bySlot.get(sid), records=journals.get(sid)||[];
    const journalText=records.length?records.map(j=>{
     const label=j.inactive?"Recuperada · sin operaciones":j.recovered?"Valoración recuperada":"Valoración registrada";
     const nav=new Intl.NumberFormat("es-ES",{minimumFractionDigits:2,maximumFractionDigits:2}).format(j.nav);
     return '<strong>'+esc(label)+'</strong><small>'+esc(j.cohort)+' · NAV '+esc(nav)+' '+esc(j.currency)+
      (j.recorded_at_utc?' · registrada '+esc(j.recorded_at_utc.replace("T"," ").slice(0,16))+' UTC':"")+
      (j.first_trading_session?' · reanudación habilitada '+esc(j.first_trading_session):"")+'</small>';
    }).join(""):'Sin valoración registrada para esta fecha';
    const links=(d?.workflows||[]).map(w=>{
     const textLabel=esc(w.workflow.replace(/\.yml$/,"").replaceAll("_"," "));
     if(w.source_kind==="reviewed_archive")return '<a href="'+esc(w.evidence_url)+'" target="_blank" rel="noopener noreferrer">Archivo técnico · '+textLabel+'</a><small>'+esc(w.evidence_id)+' · '+num(w.attempts)+' intentos · SHA-256 '+esc(w.evidence_sha256)+'</small>';
     return w.run_url?'<a href="'+esc(w.run_url)+'" target="_blank" rel="noopener noreferrer">'+textLabel+'</a>':
      '<span>'+textLabel+' · sin ejecución registrada</span>';
    });
    for(const j of records)links.push('<a href="'+esc(j.source_url)+'" target="_blank" rel="noopener noreferrer">Diario · '+esc(j.cohort)+'</a><small>SHA-256 '+esc(j.source_sha256)+'</small>');
    const recovered=records.some(j=>j.recovered);
    const runLabel=d?captions[d.status]:day.data_status==="not_verifiable"?"Sin verificar":"Sin automatización acreditada";
    return '<tr><td><strong>'+esc(sid)+'</strong><small>'+esc(names.get(sid)||"")+'</small></td>'+
     '<td>'+journalText+'</td><td><span class="daily-run-state '+esc(d?.status||"unverified")+'">'+esc(runLabel)+'</span>'+
     (d?.status==="failure"&&recovered?'<small class="daily-recovery-note">Recuperación posterior documentada; se conserva el fallo original.</small>':"")+
     (d?.reason?'<small>'+esc(d.reason)+'</small>':"")+'</td><td>'+links.join("<br>")+'</td></tr>';
   }).join("")+'</tbody></table></div></details>':'Sin registros disponibles';
  const technical=day.technical_as_of_utc?"Último registro técnico disponible · "+day.technical_as_of_utc.replace("T"," ").slice(0,16)+" UTC":
   day.data_status==="archived_observations"?"Archivo técnico recuperado":
   day.data_status==="not_verifiable"?"Automatización sin verificar":
   day.complete?"Registro técnico completo":
   day.success||day.failure||day.not_run?"Registro técnico parcial":"Registro técnico pendiente";
  const outcomeCount=value=>num(value===0&&!day.complete&&day.data_status!=="archived_observations"?null:value);
  return '<tr'+(day.data_status==="not_verifiable"?' class="daily-unverifiable"':"")+'><td><strong>'+esc(label)+'</strong><small>'+esc(technical)+'</small></td>'+
   '<td class="daily-count">'+num(day.journal_count)+'</td>'+
   '<td class="daily-count daily-ok">'+num(day.recovered_count)+'</td>'+
   (day.data_status==="not_verifiable"?'<td colspan="6">Sin registro técnico acreditado para esta fecha</td>':
   '<td class="daily-count daily-ok">'+outcomeCount(day.success)+'</td>'+
   '<td class="daily-count daily-fail">'+outcomeCount(day.failure)+(day.recovered_failures?'<small class="daily-recovery-note">'+num(day.recovered_failures)+' recuperados</small>':"")+'</td>'+
   (day.data_status==="archived_observations"?'<td colspan="4">Archivo de ejecuciones; programación histórica no reconstruida'+
    (day.unverified?' · '+num(day.unverified)+' resultados sin verificar':"")+'</td>':
   '<td class="daily-count daily-absent">'+outcomeCount(day.not_run)+'</td>'+
   '<td class="daily-count">'+num(day.pending)+'</td>'+
   '<td class="daily-count daily-unverified">'+num(day.unverified)+'</td>'+
   '<td class="daily-count daily-neutral">'+num(day.not_scheduled)+'</td>'))+
   '<td>'+expanded+'</td></tr>';
 }).join("");
 return '<div class="daily-ledger-header"><strong>Histórico de sesiones y automatización</strong>'+
   '<span>Diarios conservados + GitHub Actions · actualizado '+esc(doc.as_of_utc.replace("T"," ").slice(0,16))+' UTC</span></div>'+
  (status==="stale"?'<p class="audit-method-note">No se pudo actualizar el histórico. Se muestra la última información disponible.</p>':"")+
  '<p class="audit-method-note">Registros conservados desde '+esc(doc.first_tracked_session.split("-").reverse().join("/"))+
   '. «Diarios» cuenta algoritmos con valoración registrada; «Recuperadas» identifica valoraciones añadidas después de una interrupción. '+
   'Las cohortes archivadas conservan su identidad y no se unen a la campaña activa. '+
   (doc.reviewed_archive?'Archivo técnico recuperado: '+esc(doc.reviewed_archive.first_session)+' a '+esc(doc.reviewed_archive.last_session)+'. ':"")+
   (doc.actions_available===false?'La consulta actual de GitHub Actions no está disponible. Se muestran los diarios y la última evidencia técnica publicada.':
    'Automatización institucional verificable desde '+esc(doc.oldest_retained_run_session||"fecha aún no acreditada")+'. Las fechas sin registro técnico conservan sus valoraciones.')+'</p>'+
  '<div class="table-scroll daily-execution-scroll"><table class="daily-execution-table"><thead><tr>'+
   '<th>Fecha / sesión</th><th>Diarios</th><th>Recuperadas</th><th>Correctos</th><th>Fallos originales</th><th>No ejecutados</th>'+
   '<th>Pendientes</th><th>Sin verificar</th><th>Sin programación</th><th>Detalle</th></tr></thead><tbody>'+
   rows+'</tbody></table></div>'+
  '<p class="monitoring-caveat">Los diarios acreditan valoraciones conservadas, no una ejecución automática puntual ni compraventas. '+
   'Una sesión recuperada sin operaciones mantiene las posiciones y no inventa órdenes pasadas. Los fallos originales siguen visibles junto a su recuperación. '+
   'El archivo recuperado acredita los resultados observados; no permite inferir ejecuciones ausentes ni reconstruir toda la programación histórica. '+
   'Los recuentos de automatización institucional cubren 28 de las 65 fichas del catálogo. IL-057 e IL-068 se incorporan al recuento desde el 30/12/2026. '+
   'Un workflow compartido cuenta por cada algoritmo asociado, pero su éxito no acredita independientemente todos los libros. '+
   'Los reintentos de madrugada corresponden a la sesión estadounidense anterior. «No ejecutados» solo cuenta ejecuciones vencidas sin registro; las futuras permanecen pendientes. '+
   '«Sin programación» incluye archivos, propuestas y algoritmos no previstos ese día. Las fechas históricas se conservan tal como constan en sus diarios.</p>';
}
function monitoring(){
 const roster=state.fullRoster;
 let audit=state.operationsAudit;
 const selectedTab=["operations","daily"].includes(state.monitoringTab)?state.monitoringTab:"today";
 let gsNotice="";
 if(selectedTab==="operations"&&audit){
  const tracks={...audit.tracks};
  if(!state.gsQuantPaper||state.gsQuantError)gsNotice="El registro de GS Quant está pendiente de verificación.";
  else for(const [id,book] of Object.entries(state.gsQuantPaper.books)){
   const through=[audit.asof,book.last_session,operationClock?.session].filter(Boolean).sort().at(-1);
   const track=gsHistoryTrack(book,through,operationClock,id);
   if(track)tracks[id]=track;
   else{
    const closed=gsHistoryTrack(book,book.last_session);
    if(closed)tracks[id]=closed;
    gsNotice+=" "+id+(closed?" pendiente de conciliación desde el último cierre.":" sin conciliar. Sus operaciones quedan fuera de la tabla.");
   }
  }
  const debate=debateHistoryTrack(state.debatePaper,operationClock);
  if(debate)tracks["IL-R002"]=debate;
  else gsNotice+=" Debate Alpha pendiente de conciliación.";
  audit={...audit,tracks};
 }
 const optionsById=new Map((roster?.entries||[]).map(x=>[x.slot,{id:x.slot,name:originalStrategyName(x)}]));
 for(const [id,track] of Object.entries(audit?.tracks||{})){
  if(!optionsById.has(id))optionsById.set(id,{id,name:track.label||track.name||id});
 }
 const options=[...optionsById.values()].sort((a,b)=>a.id.localeCompare(b.id));
 const chosen=optionsById.has(state.monitoringStrategy)?state.monitoringStrategy:"";
 const picker='<div class="monitoring-operation-controls"><label for="monitoring-algorithm">Algoritmo</label>'+
  '<select id="monitoring-algorithm" aria-label="Filtrar el registro general por algoritmo"'+(options.length?'':' disabled')+'>'+
  '<option value=""'+(!chosen?' selected':'')+'>Todos los algoritmos</option>'+
  options.map(x=>{
   const count=audit?.tracks?.[x.id]?.coverage?.executions;
   return '<option value="'+esc(x.id)+'"'+(x.id===chosen?' selected':'')+'>'+esc(x.id+' · '+x.name)+
     (Number.isInteger(count)?' · '+count+' ejecuciones':'')+'</option>';
  }).join("")+'</select></div>';
 const table=selectedTab==="operations"&&audit?
  renderGlobalOperationsTable(audit.tracks,options,chosen,state.monitoringSort,state.monitoringDesc):
  '<p class="audit-method-note">'+
   (state.operationsAuditStatus==="pending"?"Comprobando el registro auditado de compras y ventas…":
    "No hay un libro de ejecuciones verificable para mostrar la tabla.")+'</p>';
 const operationPanel='<div id="monitoring-panel-operations" role="tabpanel"'+(selectedTab!=="operations"?' hidden':'')+'>'+
  '<p class="monitoring-explanation">Registro general de compras, ventas y conversiones documentadas, ordenado inicialmente por fecha de operación ascendente. Rentabilidad realizada por venta y divisa del diario original.</p>'+
  (gsNotice?'<p role="status" class="audit-method-note">'+esc(gsNotice)+'</p>':'')+
  picker+'<div id="monitoring-trade-table">'+table+'</div></div>';
 const dailyPanel='<div id="monitoring-panel-daily" role="tabpanel"'+(selectedTab!=="daily"?' hidden':'')+'>'+
  renderDailyExecutionTable(state.executionHistory,state.executionHistoryStatus,roster)+'</div>';
 if(["operations","daily"].includes(selectedTab)){
  const tabs='<div class="terminal-mode history-subtabs" role="group" aria-label="Vistas del histórico">'+
   [["operations","Operaciones"],["daily","Sesiones"]].map(([key,label])=>
    '<button type="button" class="outline-btn" data-action="monitoring-tab" data-value="'+key+
    '" aria-pressed="'+(selectedTab===key)+'">'+label+'</button>').join("")+'</div>';
  return tabs+(selectedTab==="operations"?operationPanel:dailyPanel);
 }
 return '<div id="monitoring-panel-today" role="tabpanel">'+
  '<div id="monitoring-live-status">'+liveSessionHTML()+'</div></div>';
}
function syntheticMonitoring(){
 const s=active(),audit=causalLedger();
 return officialYieldPanel()+officialFxPanel()+prospectiveForecastPanel()+head("SALUD OPERATIVA · DIARIO","Procedencia, ejecución y operaciones","Diferencia entre disponibilidad de fuentes, ejecución del motor y estado de cada diario. Sin fuente y persistencia institucional no se declara funcionamiento autónomo.")+
 '<div class="source-health-strip">'+
 '<div><span class="label">OHLC diario externo</span><strong>Yahoo / yfinance · workflow preparado</strong><small>Fuente original, 503 + SPY, captura y paper con código público. Ingesta condicionada a derechos de uso.</small></div>'+
 '<div><span class="label">Cobertura del universo real</span><strong>N/D</strong><small>Instrumentos del experimento: 3 activos ficticios; cotizaciones de mercado ausentes</small></div>'+
 '<div><span class="label">Salud de automatismos</span><strong>Paper bursátil no activado</strong><small>GitHub Actions verifica el runner. Sin autorización de la fuente no crea sesiones ni rentabilidades; las 23 estrategias siguen sintéticas.</small></div>'+
 '</div>'+
 disclaimer("Fuente original identificada: Yahoo Finance mediante yfinance, con universo congelado de 503 acciones y SPY aparte. El contrato está preparado para validación offline, pero la colección institucional, la publicación de cotizaciones, los snapshots diarios y el productor paper NO están habilitados. No existe todavía un registro de cotizaciones reales en IDEA LAB.")+
 '<div class="section-grid three">'+
 card('<span class="label">UNIVERSO DEMO</span><h3>3 activos artificiales</h3><p>La serie '+esc(state.data.dates[0])+'–'+esc(state.data.dates.at(-1))+' no equivale a un calendario de cotización. Origen: generador matemático.</p>')+
 card('<span class="label">ÓRDENES PAPER</span><h3>Sin persistencia</h3><p>Los libros se generan al abrir la página y no son prueba de una sesión automática ni de operaciones en mercado.</p>')+
 card('<span class="label">ÚLTIMA EVIDENCIA VERIFICADA</span><h3>No disponible</h3><p>No se informa de runs, cierres bursátiles ni actualización de carteras sin confirmar ambos registros.</p>')+'</div>'+
 head("OPERACIONES","Diario de órdenes simuladas","El libro de órdenes documenta compra o venta, unidades, referencia y coste por sesión.")+
 '<div class="filters"><label>Algoritmo<select id="journal-select">'+all().map(x=>'<option value="'+esc(x.id)+'" '+(x.id===state.strategy?"selected":"")+'>'+esc(x.name)+'</option>').join("")+'</select></label>'+button("Exportar diario CSV","export","journal","outline-btn")+'</div>'+
 '<div class="metric-strip spaced">'+metric("Órdenes",String(s.orders.length))+metric("Valor final",money(s.points.at(-1).equity))+metric("Costes",money(s.fees))+metric("Cobertura","100 %")+'</div>'+
 '<div class="table-scroll"><table><thead><tr><th>Sesión</th><th>Activo</th><th>Acción</th><th class="number">Referencia</th><th class="number">Unidades</th><th class="number">Nocional</th><th class="number">Coste</th><th>Tipo</th></tr></thead><tbody>'+s.orders.slice(-30).reverse().map(x=>'<tr><td>'+esc(x.session)+'</td><td>'+esc(x.symbol)+'</td><td>'+esc(x.action)+'</td><td class="number">'+money(x.referencePrice)+'</td><td class="number">'+fmt(x.units)+'</td><td class="number">'+money(x.notional)+'</td><td class="number">'+money(x.cost)+'</td><td>PAPER</td></tr>').join("")+'</tbody></table></div>'+
 disclaimer("Las órdenes del catálogo anterior valoran la ejecución al cierre previo: son ilustrativas y no deben utilizarse como backtest ejecutable.")+
 head("PROTOCOLO CAUSAL","Ejecución paper en apertura siguiente","Motor alternativo independiente: regla de tendencia con cierres anteriores, apertura posterior, posiciones, comisiones y deslizamiento. No reemplaza aún la competición.")+
 '<div class="metric-strip spaced">'+metric("Rendimiento sintético",formatPct(audit.returnPct))+metric("Órdenes next-open",String(audit.orders.length))+metric("Comisiones ficticias",money(audit.fees))+metric("Deslizamiento teórico",money(audit.slippage))+'</div>'+
 '<p class="table-note">Señal al cierre de la sesión previa; transacción a la apertura de la siguiente. Aperturas, máximos y mínimos DERIVADOS ARTIFICIALMENTE de datos ficticios. Sin datos de bolsa ni inferencia estadística.</p>'+
 '<div class="filters">'+button("Exportar libro causal CSV","export","next-open","outline-btn")+'</div>'+
 '<div class="table-scroll table-compact"><table><thead><tr><th>Señal al cierre</th><th>Fill en apertura</th><th>Activo</th><th>Acción</th><th class="number">Apertura sintética</th><th class="number">Precio paper</th><th class="number">Unidades</th><th class="number">Comisión</th></tr></thead><tbody>'+audit.orders.slice(-15).reverse().map(o=>
 '<tr><td>'+esc(o.signalAt)+'</td><td>'+esc(o.fillAt)+'</td><td>'+esc(o.symbol)+'</td><td>'+esc(o.side)+'</td><td class="number">'+esc(fmt(o.openPrice))+'</td><td class="number">'+esc(fmt(o.fillPrice))+'</td><td class="number">'+esc(fmt(o.units))+'</td><td class="number">'+esc(fmt(o.fee))+'</td></tr>'
 ).join("")+'</tbody></table></div>'+
 disclaimer("Prototipo analítico next-open. No acredita precisión predictiva ni rentabilidad real; no hay broker, cotizaciones externas, motor de persistencia ni ejecución programada.");
}
let replayCache=null;
const replay=()=>replayCache||(replayCache=artificialCampaignComparison());
function paperAccountingView(){
 const run=replay(),rows=[...run.ranking].sort((a,b)=>b.returnPct-a.returnPct);
 const chosen=run.config.strategies.find(x=>x.id===state.paperDetail)||run.config.strategies[0];
 const book=run.state.portfolios[chosen.id];
 return head("CONTABILIDAD · EXPERIMENTO ARTIFICIAL","Nueve carteras paper aisladas","Señales al cierre y ejecución modelizada en la apertura posterior, con efectivo, comisiones, stops, objetivos y apuntes. Los datos han sido generados matemáticamente; la curva NO es una rentabilidad bursátil ni un diario prospectivo.")+
 '<div class="source-health-strip"><div><span class="label">Carteras independientes</span><strong>'+rows.length+'</strong><small>Capital inicial: 100.000 USD artificiales por cartera · 8 activos y un índice ficticios</small></div>'+
 '<div><span class="label">Sesiones de cálculo</span><strong>'+run.measuredSessions+'</strong><small>Las primeras 79 velas se usan exclusivamente como precalentamiento</small></div>'+
 '<div><span class="label">Capital real invertido</span><strong>0 USD</strong><small>Sin broker, sin órdenes bursátiles y sin registro externo</small></div></div>'+
 '<div class="table-scroll table-compact"><table><thead><tr><th>Regla</th><th class="number">Capital simulado</th><th class="number">Rendimiento</th><th class="number">Drawdown</th><th class="number">Comisiones</th><th class="number">Fills</th><th class="number">Omisiones</th><th>Actividad</th><th>Ficha</th><th>Curva</th></tr></thead><tbody>'+
 rows.map(r=>'<tr><td><strong>'+esc(methodCatalog.find(x=>x.id===r.method)?.name||r.id)+'</strong></td>'+
 '<td class="number">'+esc(fmt(r.equity))+' USD</td><td class="number">'+pctText(r.returnPct)+'</td>'+
 '<td class="number">'+pctText(r.drawdownPct)+'</td><td class="number">'+esc(fmt(r.fees))+'</td><td class="number">'+r.fills+'</td><td class="number">'+r.missedDecisions+'</td>'+
 '<td>'+esc(r.active.join(", ")||"Sin posición")+(r.pending.length?" · Orden pendiente":"")+'</td><td>'+
 button("Ver diario","paper-select",r.id)+'</td><td>'+sparkline(run.state.portfolios[r.id].equity.map(x=>x.nav))+'</td></tr>').join("")+'</tbody></table></div>'+
 card('<h3>Diario artificial · '+esc(chosen.method)+'</h3>'+
 '<p>Órdenes contabilizadas: '+book.events.filter(x=>x.type==="FILL").length+'. Posiciones: '+Object.keys(book.holdings).length+
 '. Comisiones acumuladas: '+esc(fmt(book.feeTotal))+' USD. Los eventos se muestran para comprobar la causalidad, no como transacciones de bolsa.</p>'+
 '<div class="table-scroll table-compact"><table><thead><tr><th>Sesión</th><th>Tipo</th><th>Activo</th><th>Origen señal</th><th class="number">Precio de fill</th><th class="number">Comisión</th></tr></thead><tbody>'+
 book.events.slice(-12).reverse().map(e=>'<tr><td>'+esc(e.date)+'</td><td>'+esc(e.type+(e.side?" · "+e.side:""))+'</td>'+
 '<td>'+esc(e.symbol)+'</td><td>'+esc(e.signalAt||"—")+'</td><td class="number">'+(e.price===undefined?"—":esc(fmt(e.price)))+
 '</td><td class="number">'+(e.fee===undefined?"—":esc(fmt(e.fee)))+'</td></tr>').join("")+'</tbody></table></div>')+
 disclaimer("ESTADO: reproducción artificial retroactiva para comprobar funcionamiento. No se importan ni sustituyen las posiciones, las estrategias de la clasificación principal ni el histórico privado.");
}
function ported(){
 const report=signalResearchSummary();
 return head("MOTOR DE SEÑALES · AISLADO","Nueve reglas reproducibles","Implementación institucional independiente de políticas técnicas observadas en el catálogo. Esta vista calcula señales con 130 velas enteramente artificiales. No representa operaciones, rendimiento prospectivo ni equivalencia certificada del motor anterior.")+
 '<div class="source-health-strip"><div><span class="label">Reglas verificables</span><strong>'+report.methods.length+'</strong><small>Al cierre, sin datos posteriores</small></div>'+
 '<div><span class="label">Sesiones artificiales</span><strong>'+report.sessions+'</strong><small>'+esc(report.first)+' a '+esc(report.last)+' · calendario generado</small></div>'+
 '<div><span class="label">Carteras en replay artificial</span><strong>9</strong><small>Contabilidad simulada; sin fuente real ni broker</small></div></div>'+
 disclaimer("La codificación de estas reglas técnicas ya puede revisarse y probarse en IDEA LAB. Aún NO se ha transferido el motor privado de ejecución, su historial, modelo entrenado ni cotización real; las 23 filas de la competición son otra simulación independiente.")+
 '<div class="table-scroll table-compact"><table><thead><tr><th>Regla</th><th>Familia</th><th>Parámetros fijos</th><th>Última señal sintética</th><th class="number">Compras / 30</th><th class="number">Ventas / 30</th><th class="number">Mantener / 30</th><th>Operativa</th></tr></thead><tbody>'+
 report.methods.map(m=>'<tr><td><strong>'+esc(m.name)+'</strong><small class="smallline">'+esc(m.id)+'</small></td>'+
 '<td>'+esc(m.family)+'</td><td>'+esc(m.parameters)+'</td><td><strong>'+esc(m.currentSignal)+'</strong><small class="smallline">Simulación: '+esc(report.last)+'</small></td>'+
 '<td class="number">'+m.recentBuy+'</td><td class="number">'+m.recentSell+'</td><td class="number">'+m.recentHold+'</td>'+
 '<td>Solo regla · sin órdenes</td></tr>').join("")+'</tbody></table></div>'+
 card('<h3>Contratos necesarios para la ejecución de las carteras</h3>'+
 '<p>Una fuente independiente de OHLC completos y autorizados, fecha de disponibilidad verificable, campañas por divisa/calendario, costes y corporate actions conciliados, configuración inmutable por estrategia, señales grabadas antes de la siguiente apertura, diario persistente y control de sesiones omitidas.</p>'+
 '<p>Hasta comprobar esas condiciones, este módulo expone exclusivamente lógica técnica; no calcula resultados bursátiles ficticios con nombres reales.</p>')+
 paperAccountingView()+
  button("Revisar simulador next-open existente","navigate","monitoring","outline-btn")+
 button("Ver competición sintética","navigate","competition","outline-btn");
}

function economicPaperRecord(slot){
 const record=economicRecordFor(slot,{feed:state.paperFeedRead,original:state.originalPaper,historical:state.historicalPaper,curves:state.historicalCurves});
 if(record&&/^IL-0(?:2[89]|3[0-6])$/.test(slot)){
  return {...record,activity:"Archivo · liquidación diferida retirada",pending_orders:0,
   sourceNote:"Histórico conservado hasta el último cierre registrado. Desde el 08/12/2026 no se ejecutan las instrucciones archivadas; las carteras IL-019 a IL-027 mantienen el motor semanal con ejecución paper observada.",
   comparison:{...record.comparison,eligible:false,universe_id:null}};
 }
 return record;
}
function originalStrategyName(item){
 return state.originalPaper?.labels?.get(item.slot)||item.name;
}
function compactGroup(group){
 return ({
  "US · Cartera original 8 activos":"8 activos","S&P 500 · cartera ampliada":"S&P 500",
  "ML semanal · vigente":"ML semanal","ML semanal · legado":"ML legado",
  "Selección multicriterio · riesgo":"Multicriterio","Ciclo de capital":"Ciclo capital",
  "Compra en caídas":"Buy The Dip","TimesFM · semanal":"TimesFM sem.",
  "TimesFM · diario":"TimesFM día","Genético · histórico":"Genético",
  "Predicción cuantitativa · cuatro enfoques":"Predicción",
  "Investigación histórica":"Histórico"
 })[group]||group;
}
function shortPaperDate(raw){
 return typeof raw==="string"&&/^\d{4}-\d{2}-\d{2}$/.test(raw)
  ?raw.slice(8)+"/"+raw.slice(5,7)+"/"+raw.slice(2,4):"N/D";
}
function compactCell(label,html,cls="",tooltip=""){
 // Display absence explicitly; never convert missing economic data to zero.
 const display=html==="N/D"?'<span class="unverified-text">No verificable</span>':html;
 return '<td data-label="'+esc(label)+'"'+(cls?' class="'+esc(cls)+'"':"")+
  (tooltip?' title="'+esc(tooltip)+'"':"")+'>'+display+'</td>';
}
const GENERAL_BENCHMARKS=new Set(["IL-018","IL-019","IL-020","IL-041","IL-043","GS-SPY"]);
function sortedFullRosterRows(){
 if(!state.fullRoster)return [];
 const q=state.fullRosterQuery.trim().toLocaleLowerCase("es");
 const selected=COMPETITION_PHASES.includes(state.competitionPhase)?state.competitionPhase:"active";
 const existing=filterRoster(state.fullRoster,{group:state.fullRosterGroup}).filter(item=>
  strategyCompetitionPhase(item.slot)===selected&&
  (!q||[item.slot,item.group,item.name,originalStrategyName(item)].some(x=>x.toLocaleLowerCase("es").includes(q)))
 ).map(item=>({id:item.slot,name:originalStrategyName(item),group:item.group,
  item,record:economicPaperRecord(item.slot),candidate:null}));
 const proposals=selected==="development"&&state.strategyCandidates?
  filterStrategyCandidates(state.strategyCandidates,{group:state.fullRosterGroup,query:state.fullRosterQuery})
   .filter(candidate=>(candidate.id!=="IL-R002"||!state.debatePaper?.forward)&&(candidate.id!=="IL-R003"||!state.cyclePaper)).map(candidate=>({
   id:candidate.id,name:candidate.name,group:candidate.group,item:null,record:null,candidate
  })):[];
 const gs=selected==="active"?gsCompetitionRows(state.gsQuantPaper).filter(item=>
  (!state.fullRosterGroup||item.group===state.fullRosterGroup)&&
  (!q||[item.id,item.group,item.name].some(x=>x.toLocaleLowerCase("es").includes(q)))):[];
 const debate=selected==="active"?debateCompetitionRow(state.strategyCandidates?.candidates.find(c=>c.id==="IL-R002"),state.debatePaper):null;
 const debateRows=debate&&(!state.fullRosterGroup||debate.group===state.fullRosterGroup)&&
  (!q||[debate.id,debate.group,debate.name].some(x=>x.toLocaleLowerCase("es").includes(q)))?[debate]:[];
 const cycle=selected==="active"?globalCycleRow(state.strategyCandidates?.candidates.find(c=>c.id==="IL-R003"),state.cyclePaper):null;
 const cycleRows=cycle&&(!state.fullRosterGroup||cycle.group===state.fullRosterGroup)&&
  (!q||[cycle.id,cycle.group,cycle.name,"Capital Cycle global"].some(x=>x.toLocaleLowerCase("es").includes(q)))?[cycle]:[];
 return sortFullCompetitionRows([...existing,...gs,...debateRows,...cycleRows,...proposals],{key:state.fullRosterSort,ascending:state.fullRosterAsc});
}
const FULL_COMPETITION_COLUMNS=[
 ["name","Estrategia / ID"],["group","Familia"],["activity","Actividad"],
 ["start","Inicio"],["sessions","Sesiones"],["date","Último cierre"],
 ["currency","Divisa"],["return","Rent. acumulada"],["day","Rent. día"],
 ["drawdown","Drawdown"],["comparison","Comparabilidad"],["detail","Detalle"]
];
const COMPARABILITY_EXPLANATION=[
 "La comparabilidad indica si dos rentabilidades paper cuentan con una base metodológica homogénea acreditada.",
 "Para compararlas se deben contrastar fechas de inicio, universo invertible, divisa, reglas de valoración, costes y grupo de comparación.",
 "«Mismo grupo de comparación»: el registro declara elegibilidad; no garantiza por sí solo equivalencia de todos los supuestos.",
 "«No comparable»: falta evidencia suficiente para compararlas directamente.",
 "«Archivo»: campaña histórica separada. «Investigación»: todavía sin operaciones ni valor liquidativo."
].join(" ");
function comparabilityHelp(id){
 return '<span class="comparison-help-wrap">'+
 '<button type="button" class="comparison-help-icon" aria-label="¿Qué significa comparabilidad?" '+
 'aria-describedby="'+id+'">ⓘ</button>'+
 '<span class="comparison-help-popup" id="'+id+'" role="tooltip">'+esc(COMPARABILITY_EXPLANATION)+'</span></span>';
}
function fullRosterHeaders(){
 return FULL_COMPETITION_COLUMNS.map(([key,label])=>{
  if(key==="detail")return '<th scope="col">Detalle</th>';
  const selected=key===state.fullRosterSort;
  const arrow=selected?(state.fullRosterAsc?" ↑":" ↓"):" ↕";
  const numeric=["return","day","sessions","drawdown"].includes(key);
  const aria=selected?(state.fullRosterAsc?"ascending":"descending"):"none";
  return '<th scope="col" aria-sort="'+aria+'"'+(key==="comparison"?' class="comparison-header"':numeric?' class="number"':'')+
   '><button type="button" class="table-sort" data-action="full-column" data-value="'+key+
   '" aria-label="Ordenar '+label+'" title="Ordenar '+label+'">'+label+
   '<span class="sort-indicator" aria-hidden="true">'+arrow+'</span></button>'+
   (key==="comparison"?comparabilityHelp("competition-comparability-tip"):"")+'</th>';
 }).join("");
}
function fullMobileSortControls(){
 return '<div class="competition-mobile-sort"><label>Ordenar por <select id="full-mobile-sort" aria-label="Columna de ordenación">'+
  FULL_COMPETITION_COLUMNS.filter(([key])=>key!=="detail").map(([key,label])=>'<option value="'+key+'"'+
   (key===state.fullRosterSort?' selected':'')+'>'+label+'</option>').join("")+
  '</select></label>'+button(state.fullRosterAsc?"Ascendente ↑":"Descendente ↓","full-sort-direction","toggle","outline-btn")+
  comparabilityHelp("competition-comparability-tip-mobile")+'</div>';
}
function fullRosterRows(){
 return sortedFullRosterRows().map(({id,name,group,record,candidate,gs,benchmark,provisional})=>{
  const identity=compactCell("Estrategia",
   '<strong class="full-strategy-name" title="'+esc(name)+'">'+esc(name)+'</strong>'+
   '<small class="smallline">'+esc(id)+(candidate?' · Investigación':provisional?' · Paper provisional':'')+'</small>');
  const familyCell=compactCell("Familia",
   '<span class="clamped-cell">'+esc(id==="IL-R003"?"Capital Cycle global":compactGroup(group))+'</span>',"family-cell",group);
  const more=compactCell("Detalle",gs?button("Ver detalle","gs-detail",id,"outline-btn"):
   button("Ver detalle","full-detail",id,"outline-btn"),"detail-cell");
  if(candidate)return '<tr class="competition-row">'+identity+familyCell+
   compactCell("Actividad",'<span class="clamped-cell">En investigación</span>',"activity-cell",candidate.status)+
   compactCell("Inicio","N/D","date-cell")+compactCell("Sesiones","N/D","number")+
   compactCell("Último cierre","N/D","date-cell")+
   compactCell("Divisa","N/D","currency-cell")+
   compactCell("Rent. acumulada","N/D","number")+
   compactCell("Rent. día","N/D","number")+
   compactCell("Drawdown","N/D","number")+
   compactCell("Comparabilidad","Investigación","comparison-cell","Sin operaciones ni NAV; no comparable")+
   more+'</tr>';
  const activity=record?.activity??(["IL-057","IL-068"].includes(id)?"Pendiente de primer cierre":"Sin diario institucional");
  const risk=record?.risk||{},last=record?.last_session||"";
  const compare=benchmark||GENERAL_BENCHMARKS.has(id)?"Referencia":record?.historical?"Archivo":record?.comparison?.eligible?"Mismo grupo":"No comparable";
  const compareExplanation=record?.historical?"Corte histórico · grupos de comparación separados":
   record?.comparison_note|| (record?.comparison?.eligible?"Solo comparable dentro del grupo de comparación verificado":"Sin evidencia comparable");
  const start=record?.first_session||null;
  const sessions=record?.session_count;
  const activityHTML='<span class="clamped-cell">'+esc(activity.replace(/^Paper\s*·\s*/,""))+'</span>'+
   (gs&&state.gsQuantPaper?.books?.[id]?'<small class="smallline">'+esc(gsOpeningOutcome(state.gsQuantPaper.books[id]))+'</small>':"");
  return '<tr class="competition-row">'+identity+familyCell+
   compactCell("Actividad",activityHTML,"activity-cell",activity)+
   compactCell("Inicio",esc(shortPaperDate(start)),"date-cell",start||"Sin fecha acreditada")+
   compactCell("Sesiones",Number.isInteger(sessions)&&sessions>0?esc(sessions):"N/D","number")+
   compactCell("Último cierre",esc(shortPaperDate(last)),"date-cell",last)+
   compactCell("Divisa",esc(record?.currency||"N/D"),"currency-cell")+
   compactCell("Rent. acumulada",record&&finite(record.return_pct)?pctText(record.return_pct):"N/D","number")+
   compactCell("Rent. día",record&&finite(record.day_return_pct)?pctText(record.day_return_pct):"N/D","number")+
   compactCell("Drawdown",record&&finite(risk.max_drawdown_pct)?pctText(risk.max_drawdown_pct):"N/D","number")+
   compactCell("Comparabilidad",esc(compare),"comparison-cell",compareExplanation)+
   more+'</tr>';
 }).join("");
}

function gsOpeningOutcome(book){
 const last=book.history.at(-1),o=last?.opening_execution;
 const observed=Object.entries(book.forward_executions||{}).sort(([a],[b])=>b.localeCompare(a))[0];
 if(observed&&(!last||observed[0]>last.date))
  return "Apertura observada en paper · "+observed[1].fills_count+" movimientos · "+observed[0];
 if(!o)return "Sin resultado de apertura acreditado";
 if(o.status==="cancelled"){
  if(o.reason==="listing_suspended_corporate_action"&&o.missing_symbols?.includes("MKTX"))
   return "Rebalanceo cancelado · "+last.date+" · suspensión de MKTX por fusión";
  const missing=o.missing_symbols||[],splits=o.split_symbols||[];
  const reason=[o.reason==="no_observed_open_execution"?"sin ejecución observada":"",o.reason==="expired_window_mark_only"?"ventana de apertura vencida":"",missing.length?"sin cotización: "+missing.join(", "):"",splits.length?"split: "+splits.join(", "):""].filter(Boolean).join(" · ");
  return "Apertura cancelada · "+last.date+(reason?" · "+reason:"");
 }
 if(o.status==="simulated")return "Apertura simulada · "+o.fills+" movimientos · "+last.date;
 if(o.status==="observed")return "Apertura observada en paper · "+o.fills+" movimientos · "+last.date;
 if(o.status==="no_change")return "Apertura sin cambios · "+last.date;
 if(o.status==="no_pending_order")return "Sin orden de apertura · "+last.date;
 return "Resultado de apertura no verificable";
}
function gsQuantCohort(){
 const doc=state.gsQuantPaper;
 if(!doc)return '<section class="competition-phase-notice"><strong>Nueva cohorte GS Quant inspirada</strong><span>Diario pendiente de verificación.</span></section>';
 const rows=Object.entries(doc.books).map(([id,b])=>{
  const h=b.history,last=h.at(-1),prev=h.at(-2);
  const perf=last?100*(last.nav/doc.initial_capital-1):null;
  const daily=last&&prev?100*(last.nav/prev.nav-1):null;
  const activity=b.status==="awaiting_first_signal"?"Pendiente de primer cierre":
   b.status==="blocked"?"Bloqueado: "+(b.diagnostic||"sin evidencia"):
   gsSuspended(b.pending)?Object.keys(b.pending.weights).filter(t=>!gsSuspended(b.pending,t)).length+" objetivos · MKTX excluida por fusión · "+b.pending.target_session:
   b.pending?"Señal fijada · "+Object.keys(b.pending.weights).length+" objetivos · "+b.pending.target_session:"Sin nueva señal";
  const opening=gsOpeningOutcome(b);
  return '<tr><td><strong>'+esc(id)+' · '+esc(b.name)+'</strong></td><td>'+esc(activity)+'<br><small>'+esc(opening)+'</small></td>'+
   '<td>'+esc(last?.date||"N/D")+'</td><td>'+esc(Object.keys(b.positions).length)+'</td><td>'+
   esc(b.trades.length)+'</td><td>'+ (perf===null?"N/D":pctText(perf))+'</td><td>'+
   (daily===null?"N/D":pctText(daily))+'</td></tr>';
 }).join("");
 return '<section class="competition-phase-notice"><strong>GS Quant · nueva cohorte prospectiva</strong>'+
  '<span>5 estrategias independientes + SPY. Capital virtual de 100.000 USD cada una; inicio 25/11/2026. Las aperturas históricas OHLC son simuladas. Las nuevas operaciones paper requieren cotizaciones observadas; si faltan, se cancela la apertura. Comparación separada por fecha y política de ejecución.</span></section>'+
  '<div class="table-scroll table-compact"><table><thead><tr><th>Estrategia</th><th>Actividad</th><th>Último cierre</th><th>Posiciones</th><th>Operaciones</th><th>Rent. acumulada</th><th>Rent. día</th></tr></thead><tbody>'+rows+'</tbody></table></div>';
}
function validGSOpening(o){
 if(!o||!["cancelled","simulated","observed","no_change","no_pending_order"].includes(o.status)||
    !Number.isInteger(o.fills)||o.fills<0||!Number.isInteger(o.target_count)||o.target_count<0)return false;
 if(o.status==="simulated"&&o.fills===0)return false;
 if(!["simulated","observed"].includes(o.status)&&o.fills!==0)return false;
 if(o.status==="observed"&&(!/^[a-f0-9]{64}$/.test(o.lock_sha256||"")||
                            !/^[a-f0-9]{64}$/.test(o.signal_sha256||"")))return false;
 if(o.status==="cancelled"){
  const missing=o.missing_symbols??[],splits=o.split_symbols??[];
  if(!Array.isArray(missing)||!Array.isArray(splits)||
     ![...missing,...splits].every(t=>typeof t==="string"))return false;
  if(!missing.length&&!splits.length&&
     !["no_observed_open_execution","expired_window_mark_only"].includes(o.reason))return false;
 }
 return true;
}
let gsQuantRequest=null;
async function loadGSQuantPaper(){
 if(gsQuantRequest)return gsQuantRequest;
 gsQuantRequest=(async()=>{
 try{
  const r=await fetch("https://raw.githubusercontent.com/idealab2026/laboratorio-cuantitativo/main/data/gs-quant-paper.json",{cache:"no-store",credentials:"omit"});
  if(!r.ok)throw Error("Unavailable GS Quant cohort");
  const doc=await r.json(),ids=["GS-01","GS-02","GS-03","GS-04","GS-05","GS-SPY"];
  if(doc.schema!=="midas.gs_quant_research.v1"||doc.initial_capital!==100000||
     doc.currency!=="USD"||doc.campaign_start!=="2026-11-25"||
     Object.keys(doc.books||{}).sort().join("|")!==ids.join("|"))throw Error("Invalid cohort");
  for(const b of Object.values(doc.books)){
   if(typeof b.name!=="string"||!Array.isArray(b.history)||!Array.isArray(b.trades)||
      !b.positions||!Number.isFinite(b.cash)||b.cash<0||
      b.history.some((p,i)=>!Number.isFinite(p.nav)||p.nav<=0||p.date<doc.campaign_start||
       (i&&p.date<=b.history[i-1].date))||
      (b.history.at(-1)?.date||null)!==b.last_session)throw Error("Invalid cohort journal");
   for(const p of b.history){
    const o=p.opening_execution;
    // The inaugural NAV predates the new field; never invent its outcome.
    if(o===undefined&&p.date===doc.campaign_start)continue;
    if(!validGSOpening(o))throw Error("Invalid opening outcome");
    if(o.status==="observed"){
     const marker=b.forward_executions?.[p.date];
     if(!marker||marker.lock_sha256!==o.lock_sha256||marker.signal_sha256!==o.signal_sha256||
        marker.fills_count!==o.fills)throw Error("Opening observation lacks journal evidence");
    }
   }
  }
  state.gsQuantPaper=doc;
  state.gsQuantError=false;
 }catch(_error){state.gsQuantError=true;}
 finally{gsQuantRequest=null;}
 if(tradingRoomActive())paintTradingRoom();
 else if(liveSessionActive())paintLiveSession();
 else if(state.data&&(["full","competition"].includes(state.view)||(state.view==="algorithm"&&gsSlot(state.algorithmId))||
    (state.view==="monitoring"&&state.monitoringTab==="operations")))render();
 })();
 return gsQuantRequest;
}
function rosterSourceNotice(){
 const source=state.fullRosterSource;
 if(!source)return "";
 const messages={central_verified:"Catálogo central verificado frente al archivo publicado por MIDAS.",
  origin_only:"Catálogo central no disponible; se usa el archivo publicado por el proyecto.",
  source_differs:"El catálogo central difiere del archivo publicado por el proyecto; se usa este último.",
  central_unconfirmed:"Archivo del proyecto no disponible; se usa una instantánea central verificada, sin contraste de actualidad.",
  offline_cache:"Fuentes no disponibles: se utiliza una copia previamente verificada en este navegador."};
 const saved=source.status==="offline_cache"&&Number.isFinite(source.savedAt)?
  " Copia guardada localmente: "+new Date(source.savedAt).toLocaleString("es-ES")+"; fecha del dato original no verificada.":"";
 const proposal=state.strategyCandidatesSource==="central_verified"?" Propuestas: catálogo central contrastado con MIDAS.":
  state.strategyCandidatesSource?" Propuestas: se utiliza el archivo del proyecto.":"";
 return '<p class="competition-phase-context" role="status">'+esc((messages[source.status]||"")+saved+proposal)+'</p>';
}
function full(){
 const d=state.fullRoster;
 if(!d)return '<div class="competition-heading"><h2>Clasificación de algoritmos</h2></div>'+
  card('<p>Inventario institucional no verificable. No se muestran rentabilidades inventadas.</p>');
 const meta=verifyFullRoster(d);
 const phase=COMPETITION_PHASES.includes(state.competitionPhase)?state.competitionPhase:"active";
 const phases=partitionCompetitionRows(d.entries);
 const allResearch=state.strategyCandidates?.candidates||[];
 const debateRow=debateCompetitionRow(allResearch.find(c=>c.id==="IL-R002"),state.debatePaper);
 const cycleRow=globalCycleRow(allResearch.find(c=>c.id==="IL-R003"),state.cyclePaper);
 const research=allResearch.filter(c=>(!debateRow||c.id!=="IL-R002")&&(!cycleRow||c.id!=="IL-R003"));
 const gsRows=gsCompetitionRows(state.gsQuantPaper);
 const counts={
  active:phases.active.length+gsRows.length+(debateRow?1:0)+(cycleRow?1:0),
  obsolete:phases.obsolete.length,
  development:phases.development.length+research.length
 };
 // Current campaigns share a visual ranking; retain their own dates and provenance.
 const leader=phase==="active"?paperLeaderboard(phases.active.map(item=>({
  id:item.slot,name:originalStrategyName(item),record:economicPaperRecord(item.slot)
 })).concat(gsRows,debateRow?[debateRow]:[],cycleRow?[cycleRow]:[]).filter(row=>!GENERAL_BENCHMARKS.has(row.id))):null;
 const tabs='<div class="competition-lifecycle-tabs" role="tablist" aria-label="Fase de las estrategias">'+
  [["active","Activos"],["obsolete","Obsoletos"],["development","En desarrollo"]].map(([key,label])=>
   '<button type="button" role="tab" data-action="competition-phase" data-value="'+key+
   '" aria-selected="'+(phase===key)+'" aria-controls="competition-lifecycle-panel">'+
   esc(label)+' <span class="competition-phase-count">'+counts[key]+'</span></button>').join("")+
  '</div>';
 const leaderBlock=leader?'<div class="paper-leader" role="status" aria-label="Líder de la cohorte paper activa">'+
  '<div><span class="paper-leader-label">LÍDER GENERAL PROVISIONAL · DATOS DISPONIBLES</span>'+
  '<strong>'+esc(leader.name)+'</strong>'+
  '<small>'+esc(leader.id)+' · inicio '+esc(shortPaperDate(leader.record.first_session))+
  ' · '+esc(leader.record.session_count)+' sesiones · último cierre '+esc(shortPaperDate(leader.record.last_session))+'</small></div>'+
  '<div class="paper-leader-return">'+pctText(leader.record.return_pct)+'</div>'+
  button("Ver ficha",leader.gs?"gs-detail":"full-detail",leader.id,"outline-btn")+'</div>':
  '<div class="paper-leader"><strong>Sin líder verificable</strong><small>No hay resultados actuales con trazabilidad suficiente para una clasificación de rentabilidad.</small></div>';
 const context=phase==="active"?
   '<p class="competition-phase-context">La rentabilidad se calcula sobre capital simulado y precios de mercado registrados en el diario. '+
   'Todas las estrategias paper aparecen juntas, ordenadas por rentabilidad acumulada. Debate Alpha participa de forma provisional desde su primer cierre posterior a la señal; antes figura sin rentabilidad. Las referencias SPY y RSP se muestran para contexto, pero no pueden liderar. Las fechas, divisas y métodos pueden diferir; el liderazgo es provisional.</p>':
  phase==="obsolete"?
   '<div class="competition-phase-notice"><strong>Campañas históricas retiradas</strong><span>Sus sesiones y resultados se conservan para consulta. No participan en la clasificación ni en el liderazgo de la competición vigente.</span></div>':
   '<div class="competition-phase-notice"><strong>Investigación y desarrollo</strong><span>'+
   phases.development.length+' estrategias sin operativa comparable acreditada'+
   (state.strategyCandidates?'; '+research.length+' propuesta de investigación adicional.':'; las propuestas adicionales aún no se han podido verificar.')+
   ' No se asigna rentabilidad ni líder a proyectos sin operaciones documentadas.</span></div>';
 const summary=phase==="active"?counts.active+' estrategias con seguimiento vigente':
  phase==="obsolete"?counts.obsolete+' campañas históricas retiradas':
  phases.development.length+' estrategias en desarrollo'+(state.strategyCandidates?' · '+research.length+' propuesta adicional':" · propuestas sin verificar");
 const gsNotice=phase==="active"&&state.gsQuantError?
  '<p class="competition-phase-context" role="status">'+(state.gsQuantPaper?
  'No se pudo actualizar GS Quant; se conserva el último diario cargado.':
  'No se pudo cargar GS Quant: la clasificación está incompleta.')+'</p>':"";
 return '<div class="competition-heading"><h2>Clasificación de algoritmos</h2>'+
  '<span>'+esc(summary)+' · '+meta.count+' fichas catalogadas</span></div>'+
  rosterSourceNotice()+tabs+'<section id="competition-lifecycle-panel" role="tabpanel" aria-label="'+
   esc(phase==="active"?"Activos":phase==="obsolete"?"Obsoletos":"En desarrollo")+'">'+
  (phase==="active"?leaderBlock:context)+
  (phase==="active"?context:"")+gsNotice+
  fullMobileSortControls()+
  '<div class="table-scroll table-compact full-competition-table"><table><thead><tr>'+
  fullRosterHeaders()+'</tr></thead><tbody id="full-rows">'+fullRosterRows()+
  '</tbody></table></div></section>';
}
function fullHistoryChart(points){
 if(!Array.isArray(points)||points.length<2)return "";
 const values=points.map(p=>p.nav);
 if(values.some(x=>!finite(x)))return "";
 const low=Math.min(...values),high=Math.max(...values),range=Math.max(high-low,1);
 const coords=values.map((v,i)=>[
  (30+830*i/(values.length-1)).toFixed(1),
  (190-145*(v-low)/range).toFixed(1)]);
 return '<svg class="paper-history-chart" viewBox="0 0 900 225" role="img" aria-label="Evolución del capital paper por sesión">'+
  '<line x1="30" y1="190" x2="870" y2="190" stroke="#cedae4" stroke-width="1"/>'+
  '<polyline points="'+coords.map(p=>p.join(",")).join(" ")+
  '" fill="none" stroke="#205c87" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'+
  '<text x="32" y="214" class="chart-label">'+esc(points[0].date)+'</text>'+
  '<text x="870" y="214" text-anchor="end" class="chart-label">'+esc(points.at(-1).date)+'</text>'+
  '</svg>';
}
function renderAlgorithmIntroduction(id){
 return algorithmIntroduction(id).map(paragraph=>'<p class="algorithm-intro">'+esc(paragraph)+'</p>').join("");
}

// GS detail used to open the removed terminal. Keep its verified book
// available as an ordinary individual algorithm fiche instead.
function gsAlgorithmFiche(id){
 const doc=state.gsQuantPaper,book=doc?.books?.[id];
 const back='<div class="algorithm-breadcrumb">'+button("← Volver a la tabla","navigate","competition","outline-btn")+'<span>'+esc(id)+' · GS Quant</span></div>';
 if(!book)return '<div class="algorithm-profile">'+back+'<h2>'+esc(id)+'</h2><p>Diario GS Quant no disponible en esta lectura.</p></div>';
 const last=book.history.at(-1),capital=doc.initial_capital;
 const cash=n=>finite(n)?fmt(n)+" "+esc(doc.currency||""):"N/D";
 const stats='<div class="algorithm-stat-grid">'+[
  ["Rentabilidad acumulada",last&&capital>0?pctText(100*(last.nav/capital-1)):"N/D"],
  ["Primera sesión",esc(shortPaperDate(book.history[0]?.date))],
  ["Sesiones registradas",String(book.history.length)],
  ["Último cierre",esc(shortPaperDate(book.last_session))],
  ["Capital inicial",cash(capital)],
  ["NAV final",cash(last?.nav)]
 ].map(([label,value])=>'<div><small>'+label+'</small><strong>'+value+'</strong></div>').join("")+'</div>';
 const positions=Object.entries(book.positions).sort(([a],[b])=>a.localeCompare(b));
 const positionTable='<section class="algorithm-section"><h3>Posiciones del diario</h3>'+
  (positions.length?'<div class="table-scroll"><table class="table-compact"><thead><tr><th>Activo</th><th>Posición</th><th>Unidades</th></tr></thead><tbody>'+
  positions.map(([ticker,shares])=>'<tr><td>'+esc(ticker)+'</td><td>'+(shares<0?"Corta":shares>0?"Larga":"Sin posición")+'</td><td>'+esc(fmt(shares))+'</td></tr>').join("")+'</tbody></table></div>':'<p>Sin posiciones registradas.</p>')+'</section>';
 const trades='<section class="algorithm-section"><h3>Operaciones del diario GS Quant</h3>'+
  '<p>Se distinguen los movimientos paper observados y los simulados con datos históricos. Una venta puede abrir una posición corta.</p>'+
  (book.trades.length?'<div class="session-flat-scroll"><table class="session-flat-table" style="min-width:780px"><thead><tr><th>Sesión</th><th>Activo</th><th>Registro</th><th>Cantidad</th><th>Precio</th><th>Comisión</th><th>Evidencia</th></tr></thead><tbody>'+
   [...book.trades].sort((a,b)=>a.date.localeCompare(b.date)).map(t=>'<tr><td>'+esc(t.date)+'</td><td>'+esc(t.ticker)+'</td><td class="session-flat-record '+(t.shares>0?"buy":"sell")+'">'+(t.shares>0?"Compra":"Venta")+'</td><td>'+esc(new Intl.NumberFormat("es-ES",{maximumFractionDigits:6}).format(Math.abs(t.shares)))+'</td><td>'+cash(t.price)+'</td><td>'+cash(t.fee)+'</td><td>'+esc(t.execution==="forward_observed_paper"?"Paper observado":t.execution==="next_open_ohlc_paper_not_observed"?"OHLC simulado":"Registro histórico")+'</td></tr>').join("")+'</tbody></table></div>':'<p>Sin movimientos registrados.</p>')+'</section>';
 return '<div class="algorithm-profile">'+back+'<header class="algorithm-profile-header"><h2>'+esc(id+" · "+book.name)+'</h2>'+renderAlgorithmIntroduction(id)+
  '<p>'+esc(gsOpeningOutcome(book))+' · Cohorte paper independiente.</p>'+gsSuspensionNotice(book)+'</header>'+stats+
  '<section class="algorithm-section"><h3>Evolución del capital paper</h3>'+(fullHistoryChart(book.history)||'<p>Sin suficientes valoraciones para el gráfico.</p>')+'</section>'+
  positionTable+trades+gsExitJournal(book)+'</div>';
}
function gsSuspensionNotice(book){
 if(!gsSuspended(book.pending))return "";
 const count=Object.keys(book.pending.weights).filter(t=>!gsSuspended(book.pending,t)).length;
 const plan=count?"El ajuste del "+esc(shortPaperDate(book.pending.target_session))+" mantiene el peso previsto de "+count+(count===1?" acción. ":" acciones. "):"Solo se excluye la acción suspendida. ";
 return '<p>'+plan+'<a href="https://www.nasdaqtrader.com/TraderNews.aspx?id=ECA2026-940">MKTX ha dejado de cotizar</a>. '+
  'Por la <a href="https://www.sec.gov/Archives/edgar/data/1278021/000119312526502190/d192178d8k.htm">fusión de MarketAxess</a>, cada acción da derecho a cobrar 167 USD. '+
  'Hasta que se confirme el pago, ese dinero no está disponible para comprar otras acciones.</p>';
}
function algorithmFiche(){
 const id=state.algorithmId;
 if(gsSlot(id))return gsAlgorithmFiche(id);
 const item=state.fullRoster?.entries.find(s=>s.slot===id);
 const candidate=state.strategyCandidates?.candidates.find(c=>c.id===id);
 if(!item&&!candidate)return '<div class="competition-heading"><h2>Ficha no disponible</h2></div>'+
  button("Volver a la competición","navigate","competition","outline-btn");
 const name=candidate?.name||originalStrategyName(item);
 const group=candidate?.group||item.group;
 const record=item?economicPaperRecord(id):id==="IL-R002"?state.debatePaper:id==="IL-R003"?state.cyclePaper:null;
 const sourceId=record?.sourceId||state.originalPaper?.bySlot.get(id)?.sourceId||(id==="IL-057"?"classic_sp500_ichimoku_9_26_52":id==="IL-068"?"classic_sp500_ichimoku_weekly_9_26_52":"");
 const method=algorithmTheory(sourceId,group);
 const history=record?.history||[];
 const sessions=record?.session_count??(history.length||null);
 const fmtMoney=n=>finite(n)?fmt(n)+" "+esc(record?.currency||""):"N/D";
 const globalCycle=candidate?.id==="IL-R003";
 const stats='<div class="algorithm-stat-grid">'+(globalCycle?[
  ["Estado",esc(record?.activity||"Diario sin verificar")],["Revisión","Mensual"],["Capital virtual",fmtMoney(record?.initial_capital)],
  ["Cotizaciones",record?esc(record.check.quotes)+" de 8":"N/D"],["Empresas puntuables",record?esc(record.check.ranked)+" de 8":"N/D"],
  ["Operaciones",esc(record?.fills??"N/D")],["Posiciones",esc(record?.positions??"N/D")],
  ["Rentabilidad",finite(record?.return_pct)?pctText(record.return_pct):"Sin historial"],["Alta",esc(shortPaperDate(record?.admission.slice(0,10))) ]
 ]:[
  ["Rentabilidad acumulada",record?pctText(record.return_pct):"N/D"],
  ["Primera sesión",esc(shortPaperDate(record?.first_session))],
  ["Sesiones registradas",Number.isInteger(sessions)&&sessions>0?esc(sessions):"N/D"],
  ["Último cierre",esc(shortPaperDate(record?.last_session))],
  ["Capital inicial",fmtMoney(record?.initial_capital)],
  ["NAV final",fmtMoney(record?.last_equity)]
 ]).map(([label,value])=>'<div><small>'+label+'</small><strong>'+value+'</strong></div>').join("")+'</div>';
 // NAV observations and audited actions are different sources; align ONLY by date.
 // A NAV observation never implies that a buy, sale or hold took place.
 const auditTrack=state.operationsAudit?.tracks?.[id]||null;
 const navActions=new Map(buildSessionActionColumns(auditTrack).map(row=>[row.date,row]));
 const navActionCell=(day,key)=>{
  if(!auditTrack)return '<span class="audit-no-data">'+
    (state.operationsAuditStatus==="pending"?"Cargando…":"N/D")+'</span>';
  const row=navActions.get(day);
  if(!row)return '<span class="audit-no-data" title="Sin registro individual acreditado para esta fecha">N/D</span>';
  return key==="sells"?renderSessionSales(row,true):renderSessionTickerList(row[key]);
 };
 const navDates=new Map(history.map(p=>[p.date,p]));
 for(const [date,row] of navActions){
  if(row.exits.length&&!navDates.has(date))navDates.set(date,{date,nav:null});
 }
 const navRows=[...navDates.values()].sort((a,b)=>a.date.localeCompare(b.date));
 const measured=history.length?
  '<section class="algorithm-section"><h3>Evolución de capital y sesiones</h3>'+
  '<p>Diario paper procedente del archivo de la estrategia; no es dinero real ni prueba de ejecución diaria actual.</p>'+
  (candidate?.id==="IL-R002"?'<p>La competición provisional comienza con el primer cierre prospectivo posterior a la señal; los cierres anteriores permanecen en el diario pero no cuentan como resultado competitivo. </p><p>'+(record.post_close_opening?"Se registraron operaciones después del último cierre; la valoración sigue siendo la de ese cierre. ":"")+esc(record.fills)+' operaciones observadas; '+esc(record.recovered_sessions)+' cierres recuperados solo como valoración, sin operaciones retrospectivas. La participación no certifica comparabilidad ni ventaja estadística.</p>'+
   (record.benchmark?'<p><strong>Referencia SPY en las mismas sesiones: '+pctText(record.benchmark.return_pct)+'.</strong> Diferencia frente a SPY: '+pctText(record.return_pct-record.benchmark.return_pct)+'. Referencia calculada desde el primer cierre, con dividendos en efectivo y sin costes ni compra ejecutada; no certifica comparabilidad.</p>':
   '<p>Referencia SPY de las mismas sesiones no disponible; no se estima con fuentes distintas.</p>'):'')+
  fullHistoryChart(history)+
  '<details><summary>Consultar las '+history.length+' observaciones del NAV</summary>'+
  '<p class="audit-method-note"><strong>MANTENER</strong> indica que la posición seguía abierta según el diario. '+
  '<strong>Motivos de salida</strong> reúne el motivo disponible en el diario o la regla que produjo la salida. '+
  'El asterisco (*) marca una venta parcial. — indica que el diario no tiene una acción de ese tipo y N/D que falta el desglose de la sesión.</p>'+
  '<div class="table-scroll nav-session-table-wrap"><table class="table-compact nav-session-table"><thead><tr>'+
  '<th scope="col">Sesión</th><th scope="col">NAV</th>'+
  '<th scope="col">Rentabilidad desde el inicio</th>'+
  '<th scope="col">COMPRAS</th><th scope="col">VENTAS</th><th scope="col">MANTENER</th>'+
  '</tr></thead><tbody>'+
  navRows.map(p=>'<tr><td>'+esc(p.date)+'</td><td>'+fmtMoney(p.nav)+'</td><td>'+
   (finite(p.nav)&&finite(record?.initial_capital)&&record.initial_capital>0?pctText(100*(p.nav/record.initial_capital-1)):"N/D")+
   '</td><td>'+navActionCell(p.date,"buys")+'</td>'+
   '<td>'+navActionCell(p.date,"sells")+'</td>'+
   '<td>'+navActionCell(p.date,"holds")+'</td></tr>').join("")+
  '</tbody></table></div>'+
  '</details></section>':
  (candidate?.id==="IL-R002"?
   '<section class="algorithm-section"><h3>Evolución y sesiones</h3><p>El resumen del diario paper no está disponible o no supera sus comprobaciones. No se muestran resultados sin evidencia.</p></section>':
   '<section class="algorithm-section"><h3>Evolución y sesiones</h3><p>Sin diario verificable: no existen rentabilidades ni operaciones acreditadas para esta línea.</p></section>');
 const theory=candidate?
  '<section class="algorithm-section"><h3>Teoría e hipótesis</h3><p>'+esc(candidate.subject)+'</p>'+
  '<h4>Diseño metodológico</h4><p>'+esc(candidate.method)+'</p>'+
  '<h4>Regla de investigación</h4><p>'+esc(candidate.rule)+'</p>'+
  (globalCycle?
   '<h4>Cómo puntúa las candidatas</h4><p>La empresa aporta el 80 % de la nota y el ciclo industrial, el 20 %. Dentro de la parte empresarial, la valoración pesa un 30 %, la solvencia un 20 %, el uso del capital un 15 %, la caída desde máximos un 20 % y las señales de mejora un 15 %.</p>'+
   '<p>La entrada requiere al menos 65 puntos sobre 100 y superar los filtros financieros. Por debajo de 45 puntos se plantea la salida. Estos umbrales son hipótesis de MIDAS pendientes de validación.</p>':
   '<h4>Matemática</h4><p>La propuesta no dispone todavía de una formulación estimada ni de parámetros contrastados. No se sustituirán por fórmulas ilustrativas.</p>')+'</section>':
  '<section class="algorithm-section"><h3>Teoría y fundamento</h3><p>'+esc(method.theory)+'</p>'+
  '<h4>Formulación matemática de referencia</h4><div class="algorithm-formula">'+esc(method.equation)+'</div>'+
  '<p class="algorithm-caveat">'+esc(method.scope)+'</p>'+
  '<h4>Reglas y señales</h4><p>'+esc(method.signal)+'</p></section>';
 const progress=id==="IL-068"?
  '<p>Cartera semanal independiente desde el 30/12/2026. Se valora cada día y necesita dos cierres propios para medir rentabilidad. El historial comienza en efectivo, sin incorporar operaciones de IL-057 ni del ensayo histórico.</p>'+
  '<p>'+esc(record?.activity||"En espera de datos del diario")+'</p>'+
  '<p>'+esc(method.validation)+'</p><p><a href="https://github.com/idealab2026/laboratorio-cuantitativo/blob/main/classic_sp500/ichimoku.py" target="_blank" rel="noopener noreferrer">Código de IL-068</a></p>':
  id==="IL-057"?
  '<p>La cartera de Ichimoku tiene su propio diario a partir del primer cierre válido desde el 30/12/2026. La antigua prueba con Apple se conserva como antecedente. La rentabilidad se calcula tras dos cierres propios.</p>'+
  '<p>'+esc(record?.activity||"En espera de datos del diario")+'</p>'+
  '<p>'+esc(method.validation)+'</p><p><a href="https://github.com/idealab2026/laboratorio-cuantitativo/blob/main/classic_sp500/ichimoku.py" target="_blank" rel="noopener noreferrer">Código de IL-057</a></p>':
  globalCycle?
  '<p>'+esc(candidate.status)+'</p>'+
  (record?'<h4>Último control</h4><p>'+esc(record.check.at.replace("T"," ").replace("Z"," UTC"))+' · '+
    esc(record.check.quotes)+' cotizaciones verificadas de 8 y '+esc(record.check.statements)+' fichas financieras completas. '+
    (record.check.full==="abstain"?"Cobertura insuficiente para decidir. ":"Cobertura disponible para evaluar la selección. ")+
    'Cierres de control registrados en el diario: '+esc(record.controls)+'. Los controles previos a la primera operación no generan rentabilidad en la clasificación.</p>':
    '<p>Se necesita un diario verificable para mostrar la cartera en Activos.</p>')+
  '<p>La muestra inicial incluye PBF, DK y PARR junto con CVI en Estados Unidos, Cosmo Energy e Idemitsu en Japón y Ampol y Viva Energy en Australia. DINO y ENEOS superaban el límite de capitalización.</p>'+
  '<h4>Qué se ha probado</h4><p>'+esc(candidate.validation)+'</p>'+
  '<h4>Datos necesarios para invertir</h4><p>'+esc(candidate.research_requirements)+'</p>'+
  '<p>'+esc(candidate.limitations)+'</p>'+
  '<p><a href="'+esc(candidate.source)+'" target="_blank" rel="noopener noreferrer">Pódcast Buy The Dip</a> · '+
  '<a href="'+esc(candidate.data_reference)+'" target="_blank" rel="noopener noreferrer">Método anterior de IL-039</a> · '+
  '<a href="https://www.eia.gov/outlooks/steo/outlook.php" target="_blank" rel="noopener noreferrer">EIA · Archivo mensual</a> · '+
  '<a href="https://github.com/idealab2026/laboratorio-cuantitativo/blob/main/buy_the_dip_global_cycle_v1/VALIDACION.md" target="_blank" rel="noopener noreferrer">Informe de validación</a> · '+
  '<a href="./data/il-r003-paper.json" target="_blank" rel="noopener noreferrer">Diario de la campaña</a></p>':
  candidate?
  '<p><strong>Fase:</strong> '+esc(candidate.status)+'</p>'+
  '<p><strong>Datos necesarios:</strong> '+esc(candidate.research_requirements)+'</p>'+
  '<p><strong>Validación:</strong> '+esc(candidate.validation)+'</p>'+
  '<p><strong>Limitaciones:</strong> '+esc(candidate.limitations)+'</p>'+
  '<p><a href="'+esc(candidate.source)+'" target="_blank" rel="noopener noreferrer">Fuente académica</a> · '+
  '<a href="'+esc(candidate.data_reference)+'" target="_blank" rel="noopener noreferrer">Datos exploratorios</a></p>':
  '<p><strong>Campaña / evolución:</strong> '+esc(record?.provenance||
   "Documentación de la campaña disponible parcialmente; no se reconstruye la historia de versiones sin pruebas.")+'</p>'+
  '<p><strong>Estado histórico:</strong> '+esc(record?.activity||"Sin diario institucional")+'</p>'+
  '<p><strong>Notas del registro:</strong> '+esc(record?.sourceNote||"No constan notas de desarrollo versionadas para este expediente.")+'</p>'+
  '<p><strong>Motor institucional nuevo:</strong> '+esc(technicalStage(id).label)+
  '. El histórico del motor anterior no acredita que este motor ya esté ejecutándose.</p>'+
  '<p><strong>Control científico:</strong> '+esc(method.validation)+'</p>';
 return '<div class="algorithm-profile">'+
  '<div class="algorithm-breadcrumb">'+button("← Volver a la tabla","navigate","competition","outline-btn")+
  '<span>'+esc(id)+' · '+esc(compactGroup(group))+'</span></div>'+
  '<header class="algorithm-profile-header"><h2>'+esc(name)+'</h2>'+
  renderAlgorithmIntroduction(id)+
  '<p>'+esc(globalCycle&&record?"Competición simulada · seguimiento prospectivo":candidate?(id==="IL-R002"&&record?"Diario paper en evaluación · "+record.fills+" operaciones observadas":"Propuesta de investigación · sin operaciones"):
   "Campaña de capital virtual · "+(record?.awaiting?"pendiente del primer cierre":!record?"sin cierres acreditados":record.historical?"corte histórico":"diario paper registrado"))+
  ' · información disponible, no rentabilidad futura garantizada</p></header>'+
  stats+theory+
  '<section class="algorithm-section"><h3>Desarrollo, cambios y validación</h3>'+progress+
  (globalCycle?'</section>'+(history.length?measured:'')+
   (record?.trades.length?'<section class="algorithm-section"><h3>Operaciones simuladas</h3>'+
    record.trades.slice().reverse().map(t=>'<p>'+esc(t.at)+' · '+esc(t.id)+' · '+esc(t.units)+' títulos a '+fmtMoney(t.price_usd)+' · gastos '+fmtMoney(t.cost_usd)+'</p>').join("")+'</section>':''):
  '<p class="algorithm-caveat">Las fechas indicadas corresponden a las sesiones NAV, no necesariamente a la fecha de creación del algoritmo. Una cronología técnica completa exige commits y versiones acreditados.</p></section>'+
  measured+(state.operationsAudit?renderOperationsAudit(state.operationsAudit,id,state.auditTicker,{tab:state.auditTab,sort:state.auditSort,desc:state.auditDesc}):
   '<section class="algorithm-section"><h3>Operaciones por sesión y motivos</h3><p>'+
   (state.operationsAuditStatus==="pending"?"Comprobando el registro de órdenes…":"Libro de operaciones individuales no disponible; no se reconstruyen operaciones sin evidencia.")+
   '</p></section>'))+'</div>';
}

function glossaryRows(query=""){
 const rows=searchGlossary(query);
 if(!rows.length)return '<p class="glossary-empty">No hay conceptos que coincidan con la búsqueda. Prueba otro término.</p>';
 return glossaryGroups.map(group=>{
  const terms=rows.filter(x=>x.group===group);
  if(!terms.length)return "";
  return '<section class="glossary-group"><h3>'+esc(group)+'</h3><dl class="glossary-grid">'+
   terms.map(x=>'<div class="glossary-entry"><dt>'+esc(x.term)+'</dt><dd>'+esc(x.description)+'</dd></div>').join("")+
   '</dl></section>';
 }).join("");
}
function glossary(){
 const stats=verifyGlossary();
 return head("CONCEPTOS DE MIDAS","Glosario financiero y cuantitativo",
  "Explicaciones breves de los términos especializados que aparecen en la competición, las tesis de inversión y la auditoría de datos.")+
  '<div class="glossary-tools"><label for="glossary-query">Buscar un término</label>'+
  '<input id="glossary-query" type="search" placeholder="Ej.: grupo de comparación, CAGR, drawdown, NAV…" autocomplete="off" aria-label="Buscar un concepto en el glosario">'+
  '<span id="glossary-count" role="status">'+stats.entries+' conceptos explicados</span></div>'+
  '<div id="glossary-results" class="glossary-results">'+glossaryRows()+'</div>';
}
// Operational G01 tracking breakdown; mirrored in THESIS_RESEARCH_PROTOCOL.md.
const METHOD_G01_PARTS=[
  [
    "G01.01",
    "Identificación y perímetro",
    "Fijar emisor, ticker, mercado, clase de acción, moneda, cierre fiscal, fecha de corte, último período, año base, horizonte y referencia bursátil fechada o su laguna explícita."
  ],
  [
    "G01.02",
    "Recuperación de tesis anteriores",
    "Inventariar tesis, modelos y originales previos; registrar afirmaciones conservadas, corregidas, invalidadas o pendientes de verificar. No heredar automáticamente conclusiones."
  ],
  [
    "G01.03",
    "Informes anuales (10-K)",
    "Localizar, archivar y revisar los informes anuales y sus enmiendas materiales; cubrir hasta cinco ejercicios cuando estén disponibles y justificar las lagunas."
  ],
  [
    "G01.04",
    "Informes trimestrales (10-Q)",
    "Localizar, archivar y revisar los trimestres pertinentes, incluido el último publicado; conciliar períodos, definiciones y posibles reexpresiones."
  ],
  [
    "G01.05",
    "Comunicados de resultados (8-K)",
    "Recuperar comunicaciones de resultados y anexos materiales; contrastar estados, cifras, fechas y previsiones con los informes oficiales."
  ],
  [
    "G01.06",
    "Presentaciones a inversores",
    "Recopilar presentaciones de resultados, estrategia y acontecimientos materiales; identificar su fecha, versión, diapositivas y afirmaciones relevantes."
  ],
  [
    "G01.07",
    "Transcripciones de resultados y Q&A",
    "Recuperar llamadas relevantes, incluidas preguntas y respuestas; identificar procedencia y contrastar con el audio oficial cuando sea necesario. Registrar ausencias y alcance."
  ],
  [
    "G01.08",
    "Guidance y cumplimiento histórico",
    "Registrar metas iniciales, revisadas, vigentes y vencidas, y resultados comparables por período, unidad y perímetro; cuantificar desviaciones y dejar constancia de las limitaciones."
  ],
  [
    "G01.09",
    "Gobierno corporativo y directivos",
    "Recopilar proxies, información de cargos, trayectoria, propiedad, derechos de voto, remuneración e incentivos. La evaluación cualitativa se desarrolla en G02."
  ],
  [
    "G01.10",
    "Estructura de capital y financiación",
    "Reunir documentación de caja, deuda, vencimientos, ampliaciones, recompras, preferentes, convertibles, opciones y otros derechos; conciliar sus fechas y perímetros."
  ],
  [
    "G01.11",
    "Adquisiciones, contratos y hechos relevantes",
    "Recuperar acuerdos, documentación regulatoria, contratos y acontecimientos materiales, incluidas novedades hasta la fecha de corte; distinguir anuncios, condiciones y hechos consumados. Reunir también series históricas y previsiones externas por mercado, con fecha de disponibilidad, unidad, cobertura y evidencia contraria."
  ],
  [
    "G01.12",
    "Auditoría documental independiente",
    "Verificar suficiencia, materialidad, cobertura y trazabilidad del corpus; resolver omisiones críticas y registrar reservas delimitadas y dictamen independiente vinculado a la versión exacta."
  ]
];
// Operational subdivisions of the existing institutional gate criteria.
const METHOD_OTHER_GATES=[
  [
    "G02",
    "Análisis cualitativo",
    "Negocio, equipo directivo y competencia",
    [
      [
        "G02.01",
        "Modelo de negocio y clientes",
        "Describir productos, clientes, precios, volúmenes, recurrencia, segmentos, geografías y motores causales; incluir Canvas y Sankey de actividad."
      ],
      [
        "G02.02",
        "Mercado y análisis externo",
        "Identificar la fase del sector, los cambios tecnológicos o regulatorios y su efecto en volumen, precios y márgenes. Separar demanda total, accesible y capturable por negocio y documentar rivales, concentración, PESTEL y Porter. Proyectar hasta la salida o acotar la laguna. Estimar antes de valorar tres múltiplos sectoriales al horizonte por mercado y explicar su diferencia frente a la historia y al nivel actual."
      ],
      [
        "G02.03",
        "Competidores y sustitutos",
        "Construir la matriz por vertical, cliente y canal; comparar capacidades, precio, escala, márgenes y equipos directivos cuando sean comparables."
      ],
      [
        "G02.04",
        "Ventajas competitivas y análisis interno",
        "Evaluar MOAT y VRIO, activos, escala, intangibles, costes de cambio, efecto red y posibilidad de sustitución o réplica."
      ],
      [
        "G02.05",
        "Economía histórica y fortaleza financiera",
        "Explicar ingresos orgánicos y adquiridos, precios y volúmenes, márgenes, caja, ROIC, deuda, vencimientos y necesidades de capital."
      ],
      [
        "G02.06",
        "Equipo directivo, gobierno e incentivos",
        "Evaluar trayectoria, responsabilidades, propiedad y voto, remuneración, sucesión, antecedentes verificables, conflictos y decisiones de los responsables."
      ],
      [
        "G02.07",
        "Ejecución del plan y asignación de capital",
        "Contrastar el guidance anual y plurianual, inversión y adquisiciones con resultados; cerrar 6.6 con direction_verdict y vincular cada conclusión a 9.1."
      ],
      [
        "G02.08",
        "Síntesis estratégica, drivers y riesgos",
        "Integrar DAFO y CAME; conectar evidencia, limitaciones, catalizadores y riesgos materiales con las variables de la valoración."
      ],
      [
        "G02.09",
        "Revisión cualitativa independiente",
        "Comprobar el mapa causal, matriz competitiva, evaluación directiva, asignación de capital y cobertura material; registrar dictamen, argumentos contrarios y reservas."
      ]
    ]
  ],
  [
    "G03",
    "Valoración cuantitativa",
    "Valoración, financiación y trazabilidad numérica",
    [
      [
        "G03.01",
        "Base económica y supuestos",
        "Fijar sector, método, año base, horizonte, unidades y fuente de cada input. Justificar rango, valor elegido y sensibilidad; no partir de un precio deseado."
      ],
      [
        "G03.02",
        "Proyecciones de actividad y resultados",
        "Proyectar volumen, precios, ingresos, EBIT, impuestos, costes y amortización; enlazar el plan vigente y sus desviaciones justificadas. Conciliar cada año y negocio con 3.7, 3.8 y 3.15. Separar el efecto del mercado a cuota constante de la captura adicional y contrastar capacidad, precios, mezcla e inversión."
      ],
      [
        "G03.03",
        "Flujos de caja y reinversión",
        "Conciliar FCF normalizado MIDAS, CFO menos CapEx y FCFF económico; separar mantenimiento, crecimiento, circulante y retorno del capital."
      ],
      [
        "G03.04",
        "Financiación, continuidad y derechos",
        "Proyectar liquidez, vencimientos, restricciones, nueva deuda y emisiones por fecha; conciliar SBC, recompras, convertibles, dilución y derechos sin doble conteo."
      ],
      [
        "G03.05",
        "Historia de mercado y divergencia",
        "Construir series y gráficos de ventas LTM, precio, múltiplos y caja de 9.4 con fechas y denominadores homogéneos; medir divergencia y dispersión sin anticipar información."
      ],
      [
        "G03.06",
        "Método económico y múltiplo de salida",
        "Seleccionar la ruta económica con evidencia previa al resultado; justificar comparables, anclas, ajustes, reinversión y duración. Adaptar el método al sector. Separar la ejecución de la prima de salida. Identificar qué ventaja puede persistir y evitar computarla dos veces. Derivar el múltiplo del emisor desde cada referencia sectorial futura y justificar también una prima nula o un descuento."
      ],
      [
        "G03.07",
        "Escenarios y efecto de la dirección",
        "Construir Bear, Base y Bull operativos, financiables o con estrés explícito. Calcular direction_effect y direction_path con un contrafactual controlado. En 9.10.1, distinguir el éxito extraordinario del Bull y del plan, y documentar sus condiciones o el motivo para dejarlo sin cifra."
      ],
      [
        "G03.08",
        "Contraste independiente de valoración",
        "Aplicar DCF u otro contraste adecuado; conciliar fechas, flujos, caja, deuda y derechos, manteniendo visibles discrepancias materiales."
      ],
      [
        "G03.09",
        "Precio por acción, CAGR y entrada",
        "Conciliar EV/equity y derechos; calcular precio objetivo, retorno por fechas, lectura a cinco años y entrada al 15 %; distinguir dividendos cuando correspondan."
      ],
      [
        "G03.10",
        "Trazabilidad y revisión cuantitativa independiente",
        "Publicar datos, hipótesis, fórmulas, cálculos intermedios y unidades de todas las cifras; reproducirlos y registrar el dictamen independiente."
      ]
    ]
  ],
  [
    "G04",
    "Red Team y omisiones",
    "Revisión adversarial y omisiones",
    [
      [
        "G04.01",
        "Omisiones y evidencia contraria",
        "Buscar riesgos, catalizadores, productos, contratos, competidores y directivos omitidos; contrastar afirmaciones históricas, fuentes y reservas."
      ],
      [
        "G04.02",
        "Coherencia de datos y cálculos",
        "Comprobar períodos, monedas, unidades, derechos, doble conteo y puente EV/equity; reproducir identidades económicas y cifras materiales."
      ],
      [
        "G04.03",
        "Hipótesis, mercado y múltiplos",
        "Refutar crecimiento, márgenes, comparables, divergencias, duración y selección de múltiplos; detectar sesgos retrospectivos y supuestos orientados al precio. Cuestionar tanto la aceleración como el frenazo. Probar pérdida de cuota en un mercado alcista, nueva demanda accesible y múltiplo distinto a ventas constantes. Comprobar si se perdió evidencia entre revisiones. Recalcular sin prima propia y sin cambio de múltiplo sectorial. Contrastar la selección de pares y la persistencia."
      ],
      [
        "G04.04",
        "Estrés operativo y financiero",
        "Perturbar ingresos, costes, margen y tasa en ambos sentidos. Probar continuidad, liquidez, financiación y derechos. En 9.10.1, retirar la mejora decisiva, contrastar sus límites y repetir el cálculo sin financiación adicional."
      ],
      [
        "G04.05",
        "Pruebas de límites y elegibilidad",
        "Probar datos ausentes, denominadores o flujos nulos y negativos, pérdida de financiación y cambios independientes del contraste; bloquear salidas sin continuidad."
      ],
      [
        "G04.06",
        "Reproducción en motor y hoja nativa",
        "Repetir pruebas en ambos, restaurar inputs y fórmulas y verificar que se reproduce el resultado inicial; contrastar dirección y valoración."
      ],
      [
        "G04.07",
        "Resolución de hallazgos",
        "Clasificar material pendiente, limitación explícita, no material justificado o cubierto; corregir y volver a comprobar omisiones críticas."
      ],
      [
        "G04.08",
        "Dictamen adversarial independiente",
        "Registrar alcance, versión, pruebas, hallazgos y reservas. Ninguna omisión material sin resolver permite certificar completitud."
      ]
    ]
  ],
  [
    "G05",
    "Editorial y publicación",
    "Informe, ratificación y publicación",
    [
      [
        "G05.01",
        "Estructura y cobertura de la tesis",
        "Cotejar en ambos sentidos el orden y la jerarquía del contrato con la web y el PDF. Verificar columnas, series, fórmulas, fuentes, localizadores, motivos de no aplicación y autorizaciones. Bloquear toda diferencia sin resolver."
      ],
      [
        "G05.02",
        "Trazabilidad de cifras y referencias",
        "Auditar todas las apariciones numéricas, incluidos destacados y gráficas, frente a datos, hipótesis, fórmulas, fuentes y registro reproducible público."
      ],
      [
        "G05.03",
        "Modelo nativo y paridad de resultados",
        "Verificar recálculo y restauración en Google Sheets. Comparar motor, official_exit, price_reconciliation, fechas, unidades y derechos con la ficha y los informes. Comprobar el epígrafe 9.10.1 entre 9.10 y 9.11 en la web y el PDF, su cálculo en la hoja oficial y el enlace directo desde la tabla. Conciliar la fila y el CSV, incluido el motivo si falta una cifra. Cotejar la previsión de mercado y las ventas de cada negocio con 9.1, 9.4, la ficha y los modelos. Una laguna material sin acotar impide publicar. Verificar el sector futuro de 3.8, el ajuste propio de 9.4.6 y su efecto aislado por acción."
      ],
      [
        "G05.04",
        "Edición, identidad y legibilidad",
        "Bloquear toda tesis nueva o revisada que se aparte de la plantilla de HIMS. Comprobar la portada de una página, sus cinco accesos, el índice, las dos columnas justificadas en los trece capítulos, el medianil de 6 mm en A4, las cabeceras, las marcas y la paginación. Verificar tablas y fórmulas, gráficos, escalas, advertencias y fuentes. Probar escritorio, móvil e impresión. Vincular el dictamen independiente a los archivos exactos y comprobar de nuevo el paquete final. Cotejar cada componente con HIMS. Los seis paneles de 2.1 y 5.1 usan la identidad visual de HIMS, no sus categorías: elegir el desglose económico verificable más granular de cada emisor y período; documentar cobertura y residuales. Representar el flujo integral hasta neto con resultados no operativos e impuestos, cuando los signos lo permitan, y mantener naturaleza y puente firmado como vistas complementarias. Flujos proporcionales y conciliados, sin duplicar dimensiones. El validador rechaza SVG alternativos o etiquetas cortadas; el resto de familias requiere cotejo visual independiente."
      ],
      [
        "G05.05",
        "Privacidad y archivo de entregas",
        "Comprobar la cuenta propietaria institucional, formato nativo, permisos, denegación anónima y enlaces privados correctos; conservar versiones anteriores."
      ],
      [
        "G05.06",
        "Dictamen independiente y autorización",
        "Identificar versión exacta, reservas y aprobación de puertas secuenciales; publicar solo tras autorización aplicable. No convertir revisión editorial en aprobación analítica."
      ],
      [
        "G05.07",
        "Verificación en producción",
        "Contrastar los datos y archivos realmente servidos, enlaces, rutas, navegación y equivalencia de ficha, web, PDF y hoja; un despliegue verde no basta."
      ],
      [
        "G05.08",
        "Registro de cambios y seguimiento",
        "Conservar historial, evidencias de publicación, límites y próxima revisión; reabrir puertas afectadas por resultados nuevos o errores materiales."
      ]
    ]
  ]
];
const METHOD_GATE_DETAILS=[["G01","Documentación","Documentación y validación de fuentes",METHOD_G01_PARTS],...METHOD_OTHER_GATES];

// One canonical relationship register: the inverse view is derived, never maintained independently.
// Column order: step, creates, completes, supplies evidence, reviews. The most direct role wins
// when a broad review overlaps a more specific responsibility in the same step.
const METHOD_EPIGRAPH_PLAN = Object.freeze([
 ["G01.01","10.1","","1.1 1.2 9.1 9.4 9.11",""],
 ["G01.02","13.4","","2.2 10.1 10.3",""],
 ["G01.03","12.1","10.1","1.1 1.2 2.2-4 4.1-4 5.* 6.6 8.2 9.4 11.1",""],
 ["G01.04","","12.1 10.1","1.2 2.4 5.* 6.6 9.4 9.4.1-4 11.1",""],
 ["G01.05","","12.1 10.1","1.2 5.2-4 6.6 9.4 9.4.1-4 12.5",""],
 ["G01.06","12.3","10.1","2.* 4.2-3 6.6 7.7 8.* 9.1",""],
 ["G01.07","12.2","10.1","2.3 6.6 7.7-8 8.5 9.1 11.1",""],
 ["G01.08","","","6.6 7.7-8 8.5 9.1 9.7",""],
 ["G01.09","","12.1","4.4 6.1 6.3-5 11.1",""],
 ["G01.10","","10.1","5.5 5.8 6.7 9.3 9.4.3 11.1",""],
 ["G01.11","12.5","12.1 10.1","3.7-8 12.4 2.2 6.7 7.7 8.2-5 9.3 11.1",""],
 ["G01.12","","","","10.1 12.1-3 12.5 13.4"],
 ["G02.01","1.1 2.*","","4.1-2 4.6 8.1-3 11.1",""],
 ["G02.02","3.1-13 12.4","","9.1 9.4.6 3.14-15 4.5 7.2 7.4 8.1 8.3 11.1",""],
 ["G02.03","3.14-15 6.2","3.9-13 12.4","4.5-6 7.2 7.4 9.4.4 9.12",""],
 ["G02.04","4.*","","7.1 7.3 8.1 9.12 11.3",""],
 ["G02.05","1.2 5.* 8.2","2.4 4.6","6.7 9.1-4 9.4.3 11.1",""],
 ["G02.06","6.1 6.3-5","6.2 4.4","6.6-7 7.8 11.1",""],
 ["G02.07","6.6-7 7.7-8","5.6 8.2","9.1 9.3 9.7 10.3",""],
 ["G02.08","1.4 7.1-6 8.1 8.3-5 9.12 11.1 11.3-4 13.1","7.7-8 8.2 12.5","9.1 9.7 9.10 11.2",""],
 ["G02.09","","","","1.1-2 1.4 2.* 3.* 4.* 5.* 6.* 7.* 8.* 9.12 11.1 11.3-4 12.4 13.1"],
 ["G03.01","9.1 10.3","1.2 10.1","9.2-3 9.7",""],
 ["G03.02","9.2","3.7-8 3.15 9.1 10.3","9.3 9.5-7",""],
 ["G03.03","","5.4 5.6-7 9.2","9.3 9.4.3 9.5-6",""],
 ["G03.04","9.3","5.5 5.8 9.2","9.4.3 9.5-8",""],
 ["G03.05","9.4 9.4.1-5 9.11","1.2 3.14 10.1","9.4.6 9.5 9.12",""],
 ["G03.06","9.4.6 9.5","9.4.5 9.12","9.6-7 9.4.7",""],
 ["G03.07","9.7 9.10 9.4.7","9.1-3 9.4.6 10.3 11.4","9.8-9 13.2",""],
 ["G03.08","9.6","9.4.6 9.10","9.7-8",""],
 ["G03.09","1.3 9.8-9 13.2","1.2 1.4 9.4.7 9.5-7 9.10 9.12","13.3",""],
 ["G03.10","10.2 10.4","10.1 10.3","","1.2-3 5.* 9.* 10.* 13.2"],
 ["G04.01","11.2","11.1 11.3","","2.* 3.* 4.* 5.* 6.* 7.* 8.* 9.12"],
 ["G04.02","","","","1.2-3 5.* 9.* 10.* 13.2"],
 ["G04.03","","","","3.* 7.7-8 8.* 9.* 10.3 11.2"],
 ["G04.04","","9.4.7 9.10 11.4","","9.2-3 9.7 11.3"],
 ["G04.05","","","","9.4-10 9.4.7 10.4 11.4"],
 ["G04.06","","","","9.* 10.2-4"],
 ["G04.07","","","","*"],
 ["G04.08","","","","*"],
 ["G05.01","","","","*"],
 ["G05.02","","","","*"],
 ["G05.03","","","","1.2-3 3.7-8 3.15 9.* 10.* 13.2"],
 ["G05.04","","","","*"],
 ["G05.05","","12.1-4","","*"],
 ["G05.06","13.3","1.4 13.1-2","","*"],
 ["G05.07","","","","*"],
 ["G05.08","","12.5 13.4","","12.1-4"]
]);
const METHOD_RELATION_ROLES=["create","complete","evidence","review"];
const METHOD_EPIGRAPH_TITLES=new Map(THESIS_FRAMEWORK.sections.flatMap(([id],i)=>THESIS_FRAMEWORK.subsections[id].flatMap((title,j)=>{
 const number=(i+1)+"."+(j+1);
 return [[number,title],...Object.entries(THESIS_FRAMEWORK.parts).filter(([id])=>id.startsWith(number+"."))];
})));
const METHOD_STEP_TITLES=new Map(METHOD_GATE_DETAILS.flatMap(([, , ,parts])=>parts.map(([id,title])=>[id,title])));
function expandMethodEpigraphs(spec){
 const numbers=[...METHOD_EPIGRAPH_TITLES.keys()];
 const selected=spec.split(/\s+/).filter(Boolean).flatMap(token=>{
  if(token==="*")return numbers;
  if(token.endsWith(".*")){
   const matches=numbers.filter(n=>n.startsWith(token.slice(0,-1)));
   if(!matches.length)throw Error("Capítulo desconocido en el mapa: "+token);
   return matches;
  }
  const range=token.match(/^(\d+(?:\.\d+)*)\.(\d+)-(\d+)$/);
  if(range){
   const count=Number(range[3])-Number(range[2])+1;
   if(count<1)throw Error("Rango inválido: "+token);
   return Array.from({length:count},(_,i)=>range[1]+"."+(Number(range[2])+i));
  }
  return [token];
 });
 if(selected.some(n=>!METHOD_EPIGRAPH_TITLES.has(n)))throw Error("Epígrafe desconocido en el mapa");
 // Child steps inherit the mandate of the parent. Market analysis has its
 // own explicit allocation between G03.05, G03.06 and G03.07.
 return numbers.filter(n=>selected.includes(n)||(!n.startsWith("9.4.")&&selected.includes(n.split(".").slice(0,2).join("."))));
}
function buildMethodEpigraphMap(){
 const byStep=new Map(),byEpigraph=new Map([...METHOD_EPIGRAPH_TITLES.keys()].map(n=>[n,Object.fromEntries(METHOD_RELATION_ROLES.map(role=>[role,[]]))]));
 for(const [step,...specs] of METHOD_EPIGRAPH_PLAN){
  if(byStep.has(step)||!METHOD_STEP_TITLES.has(step)||specs.length!==METHOD_RELATION_ROLES.length)throw Error("Paso inválido en el mapa: "+step);
  const used=new Set();
  const links=Object.fromEntries(METHOD_RELATION_ROLES.map((role,i)=>{
   const ids=expandMethodEpigraphs(specs[i]).filter(n=>!used.has(n));
   for(const n of ids){used.add(n);byEpigraph.get(n)[role].push(step)}
   return [role,ids];
  }));
  byStep.set(step,links);
 }
 if(byStep.size!==METHOD_STEP_TITLES.size)throw Error("Faltan pasos en el mapa de epígrafes");
 for(const [n,links] of byEpigraph){
  if(links.create.length!==1)throw Error("El epígrafe "+n+" necesita exactamente un paso de creación");
  if(links.complete.some(step=>step<links.create[0]))throw Error("Un paso completa "+n+" antes de su creación");
 }
 return {byStep,byEpigraph};
}
const METHOD_EPIGRAPH_MAP=buildMethodEpigraphMap();
const methodStepAnchor=step=>"method-"+step.toLowerCase().replace(".","-");
const methodEpigraphAnchor=number=>"epigrafe-"+number.replaceAll(".","-");
function methodRelationLinks(ids,toSteps,role,showNames=false){
 const titles=toSteps?METHOD_STEP_TITLES:METHOD_EPIGRAPH_TITLES;
 const anchor=toSteps?methodStepAnchor:methodEpigraphAnchor;
 return ids.map(id=>{
  const label=id+" · "+titles.get(id);
  return '<a data-method-relation="'+role+'" href="#'+anchor(id)+'" title="'+esc(label)+'" aria-label="'+esc(label)+'">'+esc(showNames?label:id)+'</a>';
 }).join("");
}
function renderMethodRelations(id,toSteps){
 const relation=(toSteps?METHOD_EPIGRAPH_MAP.byEpigraph:METHOD_EPIGRAPH_MAP.byStep).get(id);
 const labels=toSteps?["Se crea en","Se completa en","Evidencia de","Revisión en"]:["Rellena","Completa o actualiza","Aporta evidencia a","Revisa"];
 const line=(role,label,showNames)=>relation[role].length?'<div class="method-relation-line"><strong>'+label+'</strong><div class="method-relation-links">'+methodRelationLinks(relation[role],toSteps,role,showNames)+'</div></div>':"";
 const secondary=relation.evidence.length+relation.review.length;
 return '<div class="method-relations" data-method-relations="'+esc(id)+'">'+
  (line("create",labels[0],true)||'<div class="method-relation-note">No crea epígrafes nuevos.</div>')+
  line("complete",labels[1],toSteps)+
  (secondary?'<details class="method-relation-details"><summary>'+(toSteps?"Evidencia y revisión":"Evidencia y revisión de epígrafes")+' ('+secondary+')</summary>'+
   line("evidence",labels[2],false)+line("review",labels[3],false)+'</details>':"")+'</div>';
}
const methodGateRelations=step=>renderMethodRelations(step,false);
const methodEpigraphRelations=number=>renderMethodRelations(number,true);
function decorateMethodEpigraphs(framework){
 for(const number of METHOD_EPIGRAPH_TITLES.keys()){
  const target=framework.querySelector("#"+methodEpigraphAnchor(number));
  if(!target)throw Error("No se encuentra el epígrafe "+number);
  target.querySelector(":scope > [data-method-relations]")?.remove();
  const subtitle=target.querySelector(":scope > .framework-subtitle");
  if(subtitle)subtitle.insertAdjacentHTML("afterend",methodEpigraphRelations(number));
  else target.insertAdjacentHTML("beforeend",methodEpigraphRelations(number));
 }
}

function methodology(){
 const gates=[
  ["01","Documental","Recopilar los originales financieros, resultados, llamadas con analistas y presentaciones; contrastar fuentes, fechas y estudios previos.","Condición: corpus suficiente, fuentes trazables y ausencia de documentos materiales sin revisar."],
  ["02","Cualitativa","Analizar el negocio, comparar competidores por vertical y evaluar a los responsables de ejecutarlo: trayectoria, incentivos, propiedad, gobierno, decisiones y resultados.","Condición: análisis directivo y matriz competitiva concretos, con fuentes, argumentos contrarios y lagunas explícitas."],
  ["03","Cuantitativa","Documentar cada cifra como dato, hipótesis o cálculo. Publicar inputs, fórmulas, resultados intermedios, unidades, fechas y un modelo reproducible; reconciliar flujos, financiación, acciones y valoración.","Condición: ninguna cifra económica sin fuente o justificación; cálculos reproducibles y supuestos diferenciados de hechos."],
  ["04","Red Team y omisiones","Intentar refutar la conclusión: buscar riesgos subestimados, catalizadores omitidos, errores, inconsistencias y contaminación entre empresas.","Condición: ninguna omisión material abierta y controles de coherencia superados."],
  ["05","Editorial y publicación","Convertir el análisis en un informe ejecutivo legible, reconciliado con sus cálculos y registros, con fecha y límites explícitos.","Condición: versión final coherente, verificable y apta para revisión profesional."]
 ];
 const process=[
  ["Definir el expediente","Identificar empresa, ticker, mercado, moneda, cierre fiscal, precio y fecha de referencia. Recuperar tesis anteriores sin heredar automáticamente sus conclusiones."],
  ["Constituir el corpus","Priorizar informes oficiales anuales y trimestrales, comunicaciones de resultados, transcripciones y documentación sectorial. Como referencia, revisar hasta cinco ejercicios y los trimestres recientes cuando estén disponibles."],
  ["Analizar el negocio","Descomponer ingresos por segmentos y geografías, crecimiento orgánico, recurrencia, márgenes, deuda, dilución, ROIC, riesgos y asignación de capital. Contrastar promesas históricas de la dirección con resultados."],
  ["Modelar los motores económicos","Proyectar ingresos, márgenes, impuestos, reinversión, CapEx de mantenimiento, flujo de caja, caja o deuda neta y acciones diluidas para cada uno de los próximos cinco años. Comparar tasas y aumentos en unidades e identificar cómo afectan al beneficio por acción."],
  ["Valorar con escenarios","Construir escenarios bajista, central y alcista. Antes de calcular, elegir el método que mejor refleje cómo genera caja el negocio. Contrastar las previsiones externas y explicar las diferencias entre flujos, múltiplos y otros métodos aplicables. La rentabilidad resultante no decide la elección."],
  ["Traducir valor en rentabilidad","Calcular el precio objetivo a cinco años de cada escenario, su CAGR bursátil implícito y el precio de entrada compatible con una rentabilidad anual exigida. El retorno del precio no incluye dividendos ni impuestos."],
  ["Auditar, publicar y actualizar","Verificar aritmética, fechas, moneda, número de acciones y supuestos; someter la tesis a revisión crítica. Tras aprobar las cinco puertas, publicar el informe y revisarlo ante resultados o hechos materiales."]
 ];
 return head("MÉTODO Y LÍMITES","Metodología de MIDAS","Análisis fundamental de empresas y evaluación de estrategias con capital ficticio.")+
  '<section id="method-gates" class="midas-method-section" aria-labelledby="method-gates-heading">'+
  '<div class="midas-method-intro"><span class="kicker">CONTROL DE CALIDAD</span><h2 id="method-gates-heading">La metodología de las cinco puertas</h2><p>Una tesis no se considera completa por tener una valoración o un informe extenso. Debe superar cinco controles independientes y secuenciales, cada uno con evidencia y condiciones de aprobación.</p></div>'+
  '<ol class="midas-gates-list">'+gates.map(([number,title,body,criterion])=>
   '<li class="midas-gate"><span class="midas-gate-number" aria-hidden="true">'+esc(number)+'</span><div><h3>'+esc(title)+'</h3><p>'+esc(body)+'</p><p class="midas-gate-criterion">'+esc(criterion)+'</p>'+'<p><a href="#method-g'+esc(number)+'">Ver los '+METHOD_GATE_DETAILS.find(([id])=>id==="G"+number)[3].length+' apartados de G'+esc(number)+'</a></p>'+'</div></li>'
  ).join("")+'</ol>'+
  '<p class="midas-method-status"><strong>G05.04 · Archivo documental obligatorio</strong> Toda tesis nueva o revisada debe incluir las fuentes de la valoración, el archivo por tipo y formato y el buscador de HIMS. Un segundo revisor coteja el índice, los permisos, la navegación en móvil y escritorio y el anexo completo del PDF. Si falta una prueba o falla un criterio, se bloquea la publicación. Las ediciones históricas conservan el alcance de su última revisión.</p>'+
  '<p class="midas-method-status"><strong>G02.02 · Del mercado a las ventas</strong> ¿Cuánto crecería cada negocio si mantuviera su cuota? Separamos el efecto de la demanda, los precios y la cuota que tendría que ganar o perder. Si el mercado accesible es incierto, acotamos las ventas con pedidos, capacidad y tarifas. Probamos qué cambia por la ejecución y qué depende del múltiplo que pagaría un comprador. Toda tesis nueva o revisada debe conciliar los capítulos 3 y 9. Las ediciones anteriores conservan su dictamen original y quedan pendientes de este contraste.</p>'+
  '<p class="midas-method-status"><strong>3.8 y 9.4.6 · Múltiplo futuro del sector</strong> ¿Cuánto podría pagar el mercado por el sector al terminar los cinco años? Comparamos la historia y el nivel actual con tres estimaciones. Después explicamos qué prima o descuento merece la empresa. Mostramos cuánto valdría la acción si la prima fuese cero y si el sector conservase su múltiplo actual, manteniendo el negocio y la financiación constantes.</p>'+
  '<p class="midas-method-status"><strong>Después del horizonte · G02.02/2026-12-29.1</strong> Toda tesis nueva o revisada debe justificar por igual la aceleración, la persistencia y el descenso del crecimiento. Comparamos empresa y sector con la misma regla y duración. Si al recalcular la prima se anula la influencia del sector o del negocio, se bloquea la publicación. El revisor comprueba ambos sentidos, la hoja, la ficha y los documentos.</p>'+
  '<p class="midas-method-status"><strong>Elección del método · G02.02/2026-12-30.2</strong> Antes de calcular, justificamos qué método representa mejor el negocio y qué evidencia lo invalidaría. Contrastamos las previsiones de analistas con nuestras cifras y comparamos flujos, múltiplos y sensibilidades a la misma fecha. Sin este contraste, la justificación y la revisión independiente se bloquea la publicación.</p>' +
  '<p class="midas-method-status"><strong>Madurez y reinversión · G02.02/2026-12-30.1</strong> Contrastamos la demanda de cada negocio, las estimaciones externas, el cumplimiento de las guías y los múltiplos de empresas comparables. Seguimos el capital y la caja año a año hasta la madurez. Se bloquea la publicación si faltan pruebas, si se duplica un coste o si las hipótesis visibles difieren del cálculo revisado.</p>'+
  '<p class="midas-method-status"><strong>9.4.7 · Simetría del crecimiento</strong> En cada tesis nueva o revisada exigimos la misma evidencia para acelerar, desacelerar o mantener el ritmo. Comparamos qué pasaría si se repitiera la tasa y si se repitiera el incremento en unidades. Antes de valorar, explicamos la causa, magnitud, duración y señal que invalidaría cada cambio. Probamos variaciones en ambos sentidos, también al pasar a la fase estable. Cuando solo se justifican escenarios, presentamos las condiciones y suspendemos el pronóstico puntual.</p>'+
  '<p class="midas-method-status"><strong>Correspondencia bidireccional:</strong> cada epígrafe tiene un paso responsable de crearlo. En cada paso se indican los epígrafes que rellena, completa, alimenta o revisa; en cada epígrafe aparecen los enlaces inversos. La relación define responsabilidades, no acredita que una tesis concreta esté completa.</p>'+
  '<p class="midas-method-status"><strong>Estados de una tesis:</strong> investigada → valorada → completa → actualizada. «Valorada» no implica «completa»: la aprobación de las cinco puertas es imprescindible para publicar una tesis como completa. Las auditorías pueden exigir correcciones o bloquear su aprobación.</p>'+
  '</section>'+
  '<section id="method-g01" class="midas-method-section" aria-labelledby="method-g01-heading">'+
  '<div class="midas-method-intro"><span class="kicker">PUERTA 01 · CONTROL DOCUMENTAL</span><h2 id="method-g01-heading">G01 · Documentación y validación de fuentes</h2><p>Doce apartados operativos comunes a todas las tesis. Su objetivo es acreditar la suficiencia de la evidencia antes de ratificar el análisis.</p></div>'+
  '<ol class="midas-process-list">'+METHOD_G01_PARTS.map(([id,title,body])=>'<li id="'+methodStepAnchor(id)+'"><h3>'+esc(id+' · '+title)+'</h3><p>'+esc(body)+'</p>'+methodGateRelations(id)+'</li>').join("")+'</ol>'+
  '<p class="midas-method-status"><strong>Seguimiento:</strong> distinguir documentación localizada, archivada, revisada y ratificada. La cobertura se mide por períodos y relevancia, no por el número de archivos ni de apartados avanzados. Toda fuente material debe quedar identificada (URL, fecha, período, unidad y localizador; hash de la copia cuando proceda). G01 no se cierra con omisiones críticas ni sin dictamen independiente.</p>'+
  '</section>'+
  METHOD_OTHER_GATES.map(([id,label,title,parts])=>{
   const anchor="method-"+id.toLowerCase(),criterion=gates.find(([number])=>"G"+number===id)[3];
   return '<section id="'+anchor+'" class="midas-method-section" aria-labelledby="'+anchor+'-heading">'+
    '<div class="midas-method-intro"><span class="kicker">PUERTA '+esc(id.slice(1))+' · CONTROL DE CALIDAD</span><h2 id="'+anchor+'-heading">'+esc(id+' · '+title)+'</h2><p>'+parts.length+' apartados operativos derivados del protocolo institucional, comunes a todas las tesis.</p></div>'+
    '<ol class="midas-process-list">'+parts.map(([part,t,b])=>'<li id="'+methodStepAnchor(part)+'"><h3>'+esc(part+' · '+t)+'</h3><p>'+esc(b)+'</p>'+methodGateRelations(part)+'</li>').join("")+'</ol>'+
    '<p class="midas-method-status"><strong>'+esc(criterion)+'</strong> El desglose facilita el seguimiento; no sustituye la revisión independiente de la puerta ni convierte una lista completada en aprobación automática.</p></section>';
  }).join("")+
  '<section id="method-standard" class="midas-method-section" aria-labelledby="method-standard-heading"><h2 id="method-standard-heading">Guía institucional</h2><p>El método vigente está versionado en IDEA LAB: <a href="https://github.com/idealab2026/laboratorio-cuantitativo/blob/main/docs/THESIS_RESEARCH_PROTOCOL.md" target="_blank" rel="noopener noreferrer">protocolo de análisis y cinco puertas</a>, <a href="https://github.com/idealab2026/laboratorio-cuantitativo/blob/main/docs/THESIS_REPORT_STANDARD.md" target="_blank" rel="noopener noreferrer">estructura fija de la tesis</a> y <a href="https://github.com/idealab2026/laboratorio-cuantitativo/blob/main/docs/THESIS_ARTIFACT_TEMPLATE.md" target="_blank" rel="noopener noreferrer">plantilla de evidencia y cálculos</a>.</p><p>Un dato lleva fuente pública, localizador, período y unidad. Una hipótesis lleva criterio, rango o limitación y sensibilidad. Un resultado lleva fórmula y valores de todos sus inputs. Esto se aplica también a tablas, gráficas y destacados. La reproducción aritmética no demuestra que una hipótesis vaya a cumplirse.</p><p>Las ediciones anteriores conservan sus aprobaciones históricas y muestran las lagunas pendientes. Una plantilla uniforme o un test automático no equivale a una nueva revisión independiente del contenido.</p></section>'+
  renderThesisFramework()+
  '<section id="method-valuation" class="midas-method-section" aria-labelledby="method-valuation-heading">'+
  '<div class="midas-method-intro"><span class="kicker">ANÁLISIS FUNDAMENTAL</span><h2 id="method-valuation-heading">Cómo desarrollamos una tesis de valoración</h2><p>Partimos de documentos verificables y del funcionamiento económico del negocio. No fijamos un precio objetivo y después buscamos supuestos que lo justifiquen: construimos las estimaciones desde sus motores fundamentales.</p></div>'+
  '<ol class="midas-process-list">'+process.map(([title,body])=>'<li><h3>'+esc(title)+'</h3><p>'+esc(body)+'</p></li>').join("")+'</ol>'+
  '<div class="midas-formula-grid">'+
   '<div class="panel"><span class="label">Rentabilidad anualizada implícita</span><strong>CAGR a cinco años</strong><div class="midas-rate-formula">'+renderThesisLatex("r=\\left(\\frac{P_T}{P_0}\\right)^{1/5}-1",true)+'</div><p>P₀ es el precio de referencia y Pₜ el de salida. El ejemplo usa cinco años exactos. Para cada empresa se aplica el plazo de su tesis.</p></div>'+
   '<div class="panel"><span class="label">Disciplina de precio de entrada</span><strong>Precio para aspirar al 15 % anual</strong><div class="midas-rate-formula">'+renderThesisLatex("P_{15}=\\frac{P_{T,\\,central}}{(1+0{,}15)^5}",true)+'</div><p>Es un umbral condicionado al caso central y a cinco años exactos. El retorno real puede ser distinto.</p></div>'+
  '</div>'+
  '<p class="midas-method-status"><strong>Control de caja:</strong> contrastamos el FCF normalizado de valoración (que distingue CapEx de mantenimiento y crecimiento) con el FCF de caja observado, calculado como flujo de caja operativo menos CapEx total. La diferencia se explica, nunca se oculta. Bancos, aseguradoras y REIT requieren metodología específica.</p>'+
  '</section>'+
  '<section id="method-paper" class="midas-method-section" aria-labelledby="method-paper-heading">'+
  '<div class="midas-method-intro"><span class="kicker">COMPETICIÓN DE ALGORITMOS</span><h2 id="method-paper-heading">Reglas de evaluación cuantitativa</h2><p>Las estrategias paper se someten a controles distintos de los de una tesis fundamental. La ejecución de código no prueba por sí sola la calidad predictiva ni la rentabilidad prospectiva.</p></div>'+
  '<div class="method-grid">'+[
   ["Reloj causal","Cada motor conserva su contrato temporal y sus controles de disponibilidad. Una operación paper debe respetar la fecha de señal y la siguiente apertura; no se reconstruyen decisiones con información posterior."],
   ["Contabilidad paper","El dinero es virtual. Los diarios de mercado registran posiciones, órdenes y valoración; costes, divisa y reglas dependen de cada campaña. La demo didáctica usa precios artificiales y se muestra aparte."],
   ["Comparaciones","Comparar sólo campañas con fechas, universo, referencia y reglas compatibles. No mezclar distintos grupos de comparación históricos ni presentar una simulación como rentabilidad con dinero real."],
   ["Estado de los modelos","El código migrado incluye motores clásicos, aprendizaje semanal, series temporales y evolución paramétrica. Cada estrategia conserva su estado; los modelos o datos ausentes no se sustituyen por resultados inventados."],
   ["Auditoría pública","Datos licenciados, fuentes temporales, validación fuera de muestra, trazabilidad y monitorización antes de atribuir capacidad predictiva."],
   ["Robustez del backtest","El protocolo combina ventanas sucesivas fuera de muestra, Monte Carlo por bloques de retornos y cambios pequeños en cada parámetro congelado. Las pruebas usan costes y una referencia comparable. Un resultado alto por sí solo no acredita la estrategia."]
  ].map(([a,b])=>card('<h3>'+esc(a)+'</h3><p>'+esc(b)+'</p>')).join("")+'</div>'+
  '</section>'+
  disclaimer("Los expedientes y los cálculos internos no se publican automáticamente. Los activos visibles del sitio se seleccionan mediante una lista blanca; la ausencia de datos personales en archivos nuevos no asegura anonimato absoluto frente a materiales anteriores.");
}
/* Methodology reader: the index is derived from the canonical rendered epigraphs.
   Presentation only; no changes to the valuation engine or report data. */
function mountMethodIndex(root){
 const framework=root.querySelector("#method-thesis-framework");
 if(!framework)return;
 const frameworkHeading=framework.querySelector("#method-framework-heading");
 if(frameworkHeading)frameworkHeading.textContent="Estructura de las tesis";
 const ctrl=new AbortController(),on=(el,event,fn)=>el.addEventListener(event,fn,{signal:ctrl.signal});
 const main=document.createElement("div");main.className="method-reader-main";
 // The section switcher spans both columns; the index only indexes the method.
 const sectionTabs=root.querySelector(":scope > .thesis-section-tabs");
 sectionTabs?.remove();
 while(root.firstChild)main.append(root.firstChild);
 const nav=document.createElement("aside");nav.className="method-reader-index";
 nav.id="method-reader-index";nav.setAttribute("role","navigation");nav.setAttribute("aria-label","Índice de metodología");
 nav.innerHTML='<div class="method-reader-head"><strong>Índice</strong><button type="button" class="method-reader-collapse">Contraer todo</button></div><input type="search" aria-label="Buscar epígrafe de metodología" placeholder="Buscar epígrafe…" autocomplete="off"><div class="method-reader-list"></div><p class="method-reader-empty" hidden>Sin coincidencias</p>';
 const list=nav.querySelector(".method-reader-list"),search=nav.querySelector("input"),empty=nav.querySelector(".method-reader-empty");
 const toggle=document.createElement("button");toggle.type="button";toggle.className="method-reader-toggle";
 toggle.setAttribute("aria-controls",nav.id);toggle.setAttribute("aria-expanded","false");toggle.textContent="☰ Índice de metodología";
 const groups=[],entries=[],topGroups=[];
 const normalize=s=>s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().trim();
 function link(target,label,parent,group){
  const a=document.createElement("a");a.href="#"+target.id;a.textContent=label.trim();parent.append(a);
  entries.push({target,a,group,text:normalize(label)});return a;
 }
 function group(title,target,children=[],parent=list,parentGroup=null){
  const box=document.createElement("div");box.className="method-reader-group";box.parentGroup=parentGroup;
  const row=document.createElement("div");row.className="method-reader-row";
  const fold=document.createElement("button");fold.type="button";fold.textContent="›";
  fold.setAttribute("aria-label","Desplegar o contraer "+title);
  const items=document.createElement("div");items.className="method-reader-children";items.id="method-reader-items-"+target.id;
  fold.setAttribute("aria-controls",items.id);fold.disabled=!children.length;
  row.append(fold);const a=link(target,title,row,box);
  const node={box,a,items,leaves:[],children:[]};
  groups.push(node);if(!parentGroup)topGroups.push(node);
  for(const [child,label,desc] of children){
   if(Array.isArray(desc)&&desc.length)node.children.push(group(label,child,desc,items,box));
   else node.leaves.push(link(child,label,items,box));
  }
  box.append(row,items);parent.append(box);
  box.open=open=>{items.hidden=!open;fold.setAttribute("aria-expanded",String(open));};
  box.open(false);on(fold,"click",()=>box.open(items.hidden));
  return node;
 }
 function reveal(box){for(let ancestor=box;ancestor;ancestor=ancestor.parentGroup)ancestor.open(true)}
 const heading=(id,label)=>{const target=main.querySelector("#"+id);if(target)group(label,target)};
 heading("method-gates","Proceso global · cinco puertas");
 for(const [id,label,,parts] of METHOD_GATE_DETAILS){
  const gate=main.querySelector("#method-"+id.toLowerCase());
  if(gate)group(id+" · "+label,gate,parts.map(([part,title])=>[main.querySelector("#method-"+part.toLowerCase().replace(".","-")),part+" · "+title]).filter(([target])=>target));
 }
 heading("method-standard","Guía institucional");
 const valuation=main.querySelector("#valoracion");
 if(valuation){
  const children=[["algoritmo","Diagrama interactivo de valoración"],["example-title","Sensibilidad del caso central"],["excel-valoracion","Cómo leer Google Sheets"]].map(([id,label])=>[main.querySelector("#"+id),label]).filter(([target])=>target);
  group("Algoritmo de valoración",valuation,children);
 }
 const chapters=[...framework.querySelectorAll("[data-framework-section]")].map((chapter,i)=>{
  chapter.id="method-chapter-"+(i+1);
  const children=[...chapter.querySelectorAll("[data-framework-subsection]")].map(item=>[item,item.querySelector(".framework-subtitle").textContent,[...item.querySelectorAll("[data-market94-epigraph],[data-method-subpoint]")].map(sub=>[sub,sub.dataset.methodSubpoint||sub.textContent])]);
  return [chapter,chapter.querySelector("h3").textContent,children];
 });
 group("Estructura de las tesis",framework,chapters);
 decorateMethodEpigraphs(framework);
 heading("method-valuation","Cómo desarrollamos una tesis");
 heading("method-paper","Evaluación cuantitativa");
 root.classList.add("method-reader");
 if(sectionTabs)root.append(sectionTabs);
 root.append(toggle,nav,main);
 const small=matchMedia("(max-width: 1039px)");
 function show(open){root.classList.toggle("method-reader-open",open);toggle.setAttribute("aria-expanded",String(open))}
 function reset(){show(!small.matches)}
 reset();on(small,"change",reset);
 let current,frame=0;
 function track(){
  frame=0;let next=entries[0];
  const offset=(document.querySelector(".midas-topbar")?.getBoundingClientRect().bottom||68)+32;
  for(const row of entries){if(row.target.hidden||row.target.closest("[hidden]"))continue;if(row.target.getBoundingClientRect().top<=offset)next=row;else break}
  const hashEntry=entries.find(x=>"#"+x.target.id===location.hash);
  if(hashEntry&&Math.abs(hashEntry.target.getBoundingClientRect().top-offset)<100)next=hashEntry;
  if(!next||next===current)return;
  current?.a.removeAttribute("aria-current");current=next;current.a.setAttribute("aria-current","location");
  if(!search.value){reveal(current.group);if(!list.matches(":hover")&&!list.contains(document.activeElement)){const r=current.a.getBoundingClientRect(),b=list.getBoundingClientRect();if(r.top<b.top||r.bottom>b.bottom)list.scrollTop+=r.top-b.top-b.height*.25}}
 }
 function schedule(){if(!frame)frame=requestAnimationFrame(track)}
 function filter(){
  const q=normalize(search.value);
  function visit(node,inherited=false){
   const matches=inherited||normalize(node.a.textContent).includes(q);
   let hit=matches;
   for(const a of node.leaves){a.hidden=!!q&&!matches&&!normalize(a.textContent).includes(q);if(!a.hidden)hit=true}
   for(const child of node.children)if(visit(child,matches))hit=true;
   node.box.hidden=!!q&&!hit;if(q)node.box.open(!node.box.hidden);
   return !node.box.hidden;
  }
  const visible=topGroups.filter(node=>visit(node)).length;
  empty.hidden=visible>0;
 }
 on(search,"input",filter);
 on(search,"keydown",e=>{if(e.key==="Enter"&&search.value){const first=entries.find(x=>!x.a.closest("[hidden]")&&x.text.includes(normalize(search.value)));if(first){e.preventDefault();first.a.click()}}});
 on(nav.querySelector(".method-reader-collapse"),"click",()=>{search.value="";filter();for(const {box} of groups)box.open(false)});
 on(toggle,"click",()=>{const open=!root.classList.contains("method-reader-open");show(open);if(open)search.focus({preventScroll:true})});
 function followMethodLink(e){
  const a=e.target.closest("a");if(!a||e.metaKey||e.ctrlKey||e.shiftKey||e.altKey||e.button!==0)return;
  const entry=entries.find(x=>x.a===a||(a.hasAttribute("data-method-relation")&&a.hash==="#"+x.target.id));if(!entry)return;
  // Reveal a chapter even if the existing framework filter had hidden it.
  const q=main.querySelector("#valuation-query"),t=main.querySelector("#valuation-type");
  if(entry.target.closest("[data-framework-section]")&&(q?.value||t?.value)){q.value="";t.value="";updateValuationSearch(main)}
  if(small.matches)show(false);
  if(search.value){search.value="";filter()}
  if(entry.target.tagName==="DETAILS")entry.target.open=true;
  reveal(entry.group);entry.target.tabIndex=-1;entry.target.focus({preventScroll:true});
  // Same-page navigation must not remount the valuation graph or reset its scenario.
  e.preventDefault();if(location.hash!==a.hash)history.pushState(history.state,"",a.hash);
  entry.target.scrollIntoView({block:"start"});schedule();
 }
 on(nav,"click",followMethodLink);
 on(main,"click",followMethodLink);
 on(document,"keydown",e=>{if(e.key==="Escape"&&small.matches&&root.classList.contains("method-reader-open")){show(false);toggle.focus({preventScroll:true})}});
 on(window,"scroll",schedule);on(window,"resize",schedule);on(window,"hashchange",schedule);schedule();
 return ()=>{ctrl.abort();cancelAnimationFrame(frame);root.classList.remove("method-reader","method-reader-open");nav.remove();toggle.remove();while(main.firstChild)root.append(main.firstChild);main.remove()};
}

function svgEl(name,props={},value){const el=document.createElementNS("http://www.w3.org/2000/svg",name);Object.entries(props).forEach(([k,v])=>el.setAttribute(k,String(v)));if(value!==undefined)el.textContent=String(value);return el;}
function chart(){
 const svg=$("nav-chart");if(!svg)return;
 const n=active().nav,low=Math.min(...n)-2,high=Math.max(...n)+2;
 svg.replaceChildren();
 const x=i=>55+i*675/(n.length-1),y=v=>231-(v-low)*180/(high-low);
 for(let j=0;j<5;j++){const v=low+(high-low)*j/4,yy=y(v);svg.append(svgEl("line",{x1:55,x2:730,y1:yy,y2:yy,stroke:"#dbe3ea"}),svgEl("text",{x:5,y:yy+4,fill:"#60758b","font-size":11},v.toFixed(1)));}
 svg.append(svgEl("polyline",{points:n.map((v,i)=>x(i)+","+y(v)).join(" "),fill:"none",stroke:"#143b67","stroke-width":3,"stroke-linejoin":"round"}));
 n.forEach((v,i)=>{if(i%7===0||i===n.length-1)svg.append(svgEl("circle",{cx:x(i),cy:y(v),r:3,fill:"#1b708b"}),svgEl("text",{x:x(i),y:266,"text-anchor":"middle","font-size":11,fill:"#61758b"},state.data.dates[i]));});
}
// Standalone editions handle their own layout. Only reflow the current framework.
let thesisWidth=0;
function layoutThesisProse(){
 if(state.view!=="thesis")return;
 const article=$("app").querySelector(".thesis-report[data-thesis-framework]");
 if(!article || article.clientWidth===thesisWidth)return;
 thesisWidth=article.clientWidth;
 fitTechnicalProse(article);
}
window.addEventListener("resize",layoutThesisProse,{passive:true});
import {mountThesisReader} from "./thesis-reader.mjs?v=5acc306e6d91";
let stopThesisMethod,stopThesisReader;
function render(){
 stopThesisReader?.();
 stopThesisReader=undefined;
 stopThesisMethod?.();
 stopThesisMethod=undefined;
 const home=state.view==="home";
 $("midas-home").hidden=!home;
 $("app").hidden=home;
 document.body.classList.toggle("midas-thesis-mode",state.view==="thesis");
 document.body.classList.toggle("midas-trading-mode",tradingRoomActive()||state.view==="monitoring");
 document.body.classList.toggle("midas-today-mode",liveSessionActive());
 document.body.classList.toggle("midas-history-mode",state.view==="monitoring"&&["operations","daily"].includes(state.monitoringTab));
 const pages={competition,algorithm:algorithmFiche,synthetic:syntheticCompetition,algorithms,theses,thesis:thesisView,monitoring:tradingRoom,ported,full,method:methodology,glossary,trading:tradingRoom};
 document.querySelectorAll(".product-tabs [data-view]").forEach(b=>{const active=b.dataset.view===state.view||(["algorithm","trading","monitoring"].includes(state.view)&&b.dataset.view==="competition")||(["thesis","method"].includes(state.view)&&b.dataset.view==="theses");b.classList.toggle("active",active);b.setAttribute("aria-pressed",String(active));});
 if(home||!state.data){closeRegisterPopup();return;}
 // A cached reader can meet a newer thesis catalogue during a Pages rollout.
 // Only the two views that consume that catalogue wait for its validation.
 if(needsThesisCatalog()&&thesisCatalogStatus!=="verified"){
  closeRegisterPopup();
  if(thesisCatalogStatus==="idle")void loadThesisCatalog();
  if(thesisCatalogStatus==="unavailable"){
   const retry=new URL(location.href);
   retry.searchParams.set("reload",String(Date.now()));
   $("app").innerHTML='<p role="alert">No se han podido verificar las tesis. Puedes seguir consultando la competición.</p>'+
    '<a class="outline-btn" href="'+esc(retry.href)+'">Volver a cargar las tesis</a>';
  }else $("app").innerHTML='<p role="status">Comprobando las tesis…</p>';
  return;
 }
 // Preserve focus on the refresh button or evidence link across full renders.
 const oldLive=liveSessionActive()?$("monitoring-live-status"):null;
 const focusedLive=oldLive?.contains(document.activeElement)?document.activeElement:null;
 const savedLive=focusedLive?{refresh:focusedLive.dataset.action==="live-session-refresh",href:focusedLive.closest("a")?.href}:null;
 $("app").innerHTML=(pages[state.view]||competition)();
 mountRegisterTables();
 if(["theses","method"].includes(state.view))
  $("app").insertAdjacentHTML("afterbegin",thesisSectionTabs());
 if(state.view==="method"){
  const stopIndex=mountMethodIndex($("app"));
  const stopAlgorithm=mountThesisMethod($("app"));
  stopThesisMethod=()=>{stopAlgorithm?.();stopIndex?.()};
  const target=location.hash.slice(1);
  if(/^(?:valoracion|algoritmo|ta-history|epigrafe-\d+-\d+(?:-\d+){0,2}|method-(?:gates|g0[1-5](?:-\d{2})?|standard|thesis-framework|valuation|paper|chapter-\d+)|example-title|excel-valoracion)$/.test(target))requestAnimationFrame(()=>{const el=$(target);if(el?.tagName==="DETAILS")el.open=true;el?.scrollIntoView()});
 }
 if(state.view==="thesis"){
  stopThesisReader=mountThesisReader($("app").querySelector(".thesis-report"));
  thesisWidth=0;
  layoutThesisProse();
  // These two destinations are outside the chapter index and appear after fetch.
  const hash=location.hash;
  if(hash==="#cash-94"||hash==="#report-documents"){
   const target=$(hash.slice(1));
   if(target){
    if(hash==="#report-documents")target.open=true;
    requestAnimationFrame(()=>{
     if(target.isConnected&&location.hash===hash)target.scrollIntoView({block:"start",behavior:"instant"});
    });
   }
  }
 }
 if(savedLive){
  const nextLive=$("monitoring-live-status");
  if(savedLive.refresh)nextLive?.querySelector("[data-action='live-session-refresh']")?.focus({preventScroll:true});
  else if(savedLive.href)[...nextLive?.querySelectorAll("a")||[]].find(link=>link.href===savedLive.href)?.focus({preventScroll:true});
 }
 const financialPicker=document.getElementById("financial-sankey-period");
 if(financialPicker)financialPicker.addEventListener("change",()=>{
  const ticker=(new URLSearchParams(location.search).get("ticker")||"").toUpperCase();
  if(state.financialSankeys.has(ticker)){
   state.financialPeriodByTicker.set(ticker,financialPicker.value);render();
  }
 });
 chart();
 if(liveSessionActive()){void refreshLiveSession();void refreshLiveSignals();}
 if(operationHistoryActive())void refreshOperationalClock();
 if(tradingRoomActive()){paintTradingRoom();void refreshLiveSignals();}
}
function resolveMidasView(){
 const u=new URL(location.href),requested=u.searchParams.get("view"),panel=u.searchParams.get("panel");
 // Metodología is a thesis subview. Preserve legacy deep links and hashes.
 if(requested==="method"||requested==="theses"&&panel==="method"){
  if(requested!=="theses"){
   u.searchParams.set("view","theses");u.searchParams.set("panel","method");
   history.replaceState({view:"theses",panel:"method"},"",u);
  }
  return "method";
 }
 // Old links remain valid; trading and monitoring are only internal render
 // modes of the competition, never separate public navigation sections.
 if(requested==="overview"||requested==="archive"){
  u.searchParams.set("view","competition");u.searchParams.delete("panel");
  history.replaceState({view:"competition"},"",u);
  return "competition";
 }
 if(["competition","trading","monitoring"].includes(requested)){
  const monitor=monitoringTabs.some(([key])=>key===panel)||["operations","daily","summary"].includes(panel);
  let mode="competition",canonicalPanel=null;
  if(monitor||requested==="monitoring"){
   mode="monitoring";
   state.monitoringTab=panel==="history"?"operations":panel==="summary"?"today":monitor?panel:"today";
   canonicalPanel=state.monitoringTab;
  }
  if(requested!=="competition"||panel!==canonicalPanel){
   u.searchParams.set("view","competition");
   if(canonicalPanel)u.searchParams.set("panel",canonicalPanel);
   else {u.searchParams.delete("panel");u.searchParams.delete("algorithm");}
   history.replaceState({view:"competition",panel:canonicalPanel},"",u);
  }
  return mode;
 }
 return viewNames.includes(requested)?requested:"home";
}
function go(view){
 if(!viewNames.includes(view))return;
 if(view==="trading")view="competition";
 const previousView=state.view;
 state.view=view;
 const u=new URL(location.href);
 u.searchParams.set("view",view==="monitoring"?"competition":view==="method"?"theses":view);
 if(view==="monitoring"){state.monitoringTab="today";u.searchParams.set("panel","today");resetTerminal();}
 else if(view==="method")u.searchParams.set("panel","method");
 else u.searchParams.delete("panel");
 if(view!==previousView&&["method","theses"].includes(view))u.hash="";
 if(view==="algorithm"&&state.algorithmId)u.searchParams.set("algorithm",state.algorithmId);
 else u.searchParams.delete("algorithm");
 if(view!=="thesis")u.searchParams.delete("ticker");
 history.pushState({view:u.searchParams.get("view"),panel:u.searchParams.get("panel"),algorithm:state.algorithmId},"",u);
 render();window.scrollTo({top:0,behavior:"auto"});
}
const asCSV=rows=>rows.map(row=>row.map(x=>'"'+String(x??"").replaceAll('"','""')+'"').join(",")).join("\n");
function download(name,rows){const u=URL.createObjectURL(new Blob(["\ufeff"+asCSV(rows)],{type:"text/csv;charset=utf-8"}));const a=document.createElement("a");a.href=u;a.download=name;document.body.append(a);a.click();a.remove();URL.revokeObjectURL(u);}
function exportData(what){
 if(what==="ranking"){download("midas-ranking-sintetico.csv",[["algoritmo","familia","retorno_pct","drawdown_pct","volatilidad_pct","sharpe","coste"],...competitionReadModel(state.data,{sort:state.sort,ascending:state.asc,group:state.group}).map(x=>[x.name,x.group,x.returnPct,x.drawdownPct,x.volatilityPct,x.sharpe,x.fees])]);}
 if(what==="nav"){download("midas-curva-paper-sintetica.csv",[["sesion","nav_base_100","capital_ficticio"],...active().points.map(p=>[p.session,p.nav,p.equity])]);}
 if(what==="next-open"){const a=causalLedger();download("midas-ordenes-next-open-sinteticas.csv",[["senal_al_cierre","fill_apertura_siguiente","activo","lado","apertura_sintetica","precio_paper","unidades","notional","comision","deslizamiento"],...a.orders.map(o=>[o.signalAt,o.fillAt,o.symbol,o.side,o.openPrice,o.fillPrice,o.units,o.notional,o.fee,o.slippage])]);}
 if(what==="journal"){download("midas-diario-sintetico.csv",[["sesion","activo","accion","precio","unidades","nocional","coste"],...active().orders.map(x=>[x.session,x.symbol,x.action,x.referencePrice,x.units,x.notional,x.cost])]);}
 if(what==="issuers"){
  download(state.localCagr.size?"midas-tesis-publicas-comparacion-local.csv":"midas-tesis-publicas-historicas.csv",
   publicThesisCsv(issuerReadRows(),state.publicTheses,state.localCagr,state.publicCloses));
 }
 if(what==="theses"){download("midas-tesis-sinteticas.csv",[["entidad","sector","metodo","estado","cagr_central","valor_bajista","valor_central","valor_alcista"],...thesisRank(state.data).map(x=>[x.company,x.sector,x.method,x.status,x.central,x.valuation.bear.fair,x.valuation.base.fair,x.valuation.bull.fair])]);}
}
function openCompetitionRow(id){
 if(!all().some(s=>s.id===id))return;
 state.strategy=id;
 state.detailOpen=true;
 if(state.view==="synthetic")render();
 else go("synthetic");
 window.scrollTo({top:0,behavior:"auto"});
}
function openIssuerRow(id){
 if(!/^[A-Z0-9]{1,8}(?:\.[A-Z]{1,3})?$/.test(id))return;
 if(!state.publicTheses.has(id)&&!state.universe.issuers.some(i=>i.ticker===id))return;
 const url="./index.html?view=thesis&ticker="+encodeURIComponent(id);
 window.open(url,"_blank","noopener,noreferrer");
}
function selectThesisDocumentTab(tab){
 const list=tab.closest(".thesis-document-list");
 for(const option of list.querySelectorAll('[role="tab"]')){
  option.setAttribute("aria-selected",String(option===tab));
  option.tabIndex=option===tab?0:-1;
 }
 const selectedPanel=tab.getAttribute("aria-controls");
 for(const panel of list.querySelectorAll('[role="tabpanel"]'))panel.hidden=panel.id!==selectedPanel;
}
installAuditChartInteraction($("app"));
installRegisterInteraction();
$("app").addEventListener("click",e=>{
 const b=e.target.closest("button[data-action]");
 if(!b){
  const row=e.target.closest("tr[data-competition-id]");
  if(row){openCompetitionRow(row.dataset.competitionId);return;}
  if(e.target.closest("a[href],.thesis-document-cell"))return;
  const issuer=e.target.closest("tr[data-issuer-id]");
  if(issuer)openIssuerRow(issuer.dataset.issuerId);
  return;
 }
 const {action,value}=b.dataset;
 if(action==="thesis-document-tab")selectThesisDocumentTab(b);
 else if(action==="navigate"){state.detailOpen=false;go(value);}
 else if(action==="full-detail"){
  if(!state.fullRoster?.entries.some(x=>x.slot===value)&&
     !state.strategyCandidates?.candidates.some(c=>c.id===value))return;
  state.auditTab="sessions";state.auditSort="recent";state.auditDesc=true;
  state.algorithmId=value;go("algorithm");
 }
 else if(action==="gs-detail"){
  if(!gsSlot(value)||!state.gsQuantPaper?.books?.[value])return;
  state.algorithmId=value;go("algorithm");
 }
 else if(action==="select")openCompetitionRow(value);
 else if(action==="journal"){state.strategy=value;state.detailOpen=false;go("monitoring");}
 else if(action==="group"){state.group=value;state.detailOpen=false;go("synthetic");}
 else if(action==="close-detail"){state.detailOpen=false;render();}
 else if(action==="rank-column"){
  if(state.sort===value)state.asc=!state.asc;
  else{state.sort=value;state.asc=["name","group"].includes(value);}
  state.detailOpen=false;render();
 }
 else if(action==="paper-select"){state.paperDetail=value;render();}
 else if(action==="full-focus"){
  if(!["IL-038","IL-039"].includes(value))return;
  state.competitionPhase="active";state.fullRosterGroup="";state.fullRosterQuery=value;render();
 }
 else if(action==="competition-phase"){
  if(!COMPETITION_PHASES.includes(value))return;
  const previous=document.querySelector(".competition-lifecycle-tabs")?.getBoundingClientRect().top;
  state.competitionPhase=value;
  state.fullRosterGroup="";state.fullRosterQuery="";
  render();
  if(Number.isFinite(previous)){
   const after=document.querySelector(".competition-lifecycle-tabs")?.getBoundingClientRect().top;
   if(Number.isFinite(after))window.scrollBy({top:after-previous,behavior:"auto"});
  }
 }
 else if(action==="full-sort-direction"){state.fullRosterAsc=!state.fullRosterAsc;render();}
 else if(action==="full-column"){
  if(!FULL_SORT_KEYS.includes(value))return;
  if(state.fullRosterSort===value)state.fullRosterAsc=!state.fullRosterAsc;
  else{
   state.fullRosterSort=value;
   state.fullRosterAsc=["name","group","activity","currency"].includes(value);
  }
  // Preserve horizontal table position when sorting on a small screen.
  const left=document.querySelector("#full-rows")?.closest(".table-scroll")?.scrollLeft||0;
  render();
  const scroller=document.querySelector("#full-rows")?.closest(".table-scroll");
  if(scroller)scroller.scrollLeft=left;
 }
 else if(action==="full-export"){
  if(state.fullRoster){
   download("midas-competicion-65-y-propuestas.csv",[
    ["ID","Nombre","Familia","Fase técnica","Estado económico","Actividad","Rentabilidad","Riesgo","Comparabilidad"],
    ...sortedFullRosterRows().map(({id,name,group,record,candidate,gs})=>candidate?
     [candidate.id,candidate.name,candidate.group,"Investigación","No iniciado",candidate.status,"N/D","N/D","no comparable"]:
     [id,name,group,gs?"Diario paper GS":id.startsWith("IL-R")?"Diario paper independiente":technicalStage(id).label,record?.historical?"archivo_historico":record?"diario_paper":"sin_diario",record?.activity||"N/D",record?.return_pct??"N/D",record?.risk?.max_drawdown_pct??"N/D",record?.comparison?.eligible?"misma referencia":"no comparable"])
   ]);
  }
 }
 else if(action==="live-session-refresh"){void refreshLiveSession(true);}
 else if(action==="live-signals-refresh"){void refreshLiveSignals(true);void refreshTerminalActivity(true);}
 else if(action==="terminal-family"&&terminalFamilies.some(family=>family.id===value)){
  if(mapFamily(tradingFilter.slot)?.id!==value)selectTerminalAlgorithm("");
  expandedFamily=value;
  paintTradingRoom();
 }
 else if(action==="terminal-map-algorithm"&&signalFeed?.tracks[value]){
  selectTerminalAlgorithm(value);
  paintTradingRoom();
 }
 else if(action==="terminal-latest"){
  resetTerminal();terminalState.useLatest=value==="latest";paintTradingRoom();
 }
 else if(["terminal-play","terminal-all","terminal-next"].includes(action)){runTerminalPlayback(action);}
 else if(action==="btd-inspect"&&validSignalTicker(value)){
  const review=signalFeed?.tracks?.["IL-039"]?.universe_review;
  if(!review?.rows?.some(row=>row.ticker===value))return;
  btdTableView.selectedTicker=btdTableView.selectedTicker===value?null:value;
  paintTradingRoom();
  document.querySelector('[data-action="btd-inspect"][data-value="'+value+'"]')?.focus({preventScroll:true});
 }
 else if(action==="btd-more"){btdTableView.limit+=50;paintTradingRoom();}
 else if(action==="desk-reset"){tradingDesk.slots.clear();paintTradingRoom();}
 else if(action==="trading-side"&&Object.hasOwn(tradingSides,value)){
  tradingFilter.side=value;paintTradingRoom();
 }
 else if(action==="monitoring-tab"&&(monitoringTabs.some(([key])=>key===value)||["operations","daily"].includes(value))){
  const panel=value==="history"?(["operations","daily"].includes(state.monitoringTab)?state.monitoringTab:"operations"):value;
  resetTerminal();state.view="monitoring";state.monitoringTab=panel;
  const url=new URL(location.href);url.searchParams.set("view","competition");url.searchParams.set("panel",panel);
  history.pushState({view:"competition",panel},"",url);
  render();
  window.scrollTo({top:0,behavior:"auto"});
  document.querySelector('[data-action="monitoring-tab"][data-value="'+value+'"]')?.focus({preventScroll:true});
  if(dailyHistoryActive())void loadExecutionHistory();
 }
 else if(action==="audit-tab"){
  state.auditTab=value==="operations"?"operations":"sessions";
  const current=document.querySelector("#audit-tab-strip");
  const region=document.querySelector(".audit-section");
  if(current&&region){
   for(const b of current.querySelectorAll("[data-action='audit-tab']"))
    b.setAttribute("aria-selected",String(b.dataset.value===state.auditTab));
   for(const panel of ["sessions","operations"]){
    const el=region.querySelector("#audit-panel-"+panel);
    if(el)el.hidden=panel!==state.auditTab;
   }
  }
 }
 else if(action==="audit-sort"){
  const inHealth=state.view==="monitoring"&&state.monitoringTab==="operations";
  if(!["ticker","action","buyPrice","salePrice","realizedReturnPct","returnPct","pnl","invested","shares",...(inHealth?["algorithm","date","price","quantity","amount","fee"]:[])].includes(value))return;
  if(inHealth){
   if(state.monitoringSort===value)state.monitoringDesc=!state.monitoringDesc;
   else{state.monitoringSort=value;state.monitoringDesc=!["algorithm","date","ticker","action"].includes(value);}
  }else{
   if(state.auditSort===value)state.auditDesc=!state.auditDesc;
   else{state.auditSort=value;state.auditDesc=true;}
  }
  const region=inHealth?"#monitoring-panel-operations":"#audit-tab-strip";
  const top=document.querySelector(region)?.getBoundingClientRect().top;
  render();
  if(Number.isFinite(top)){
   const next=document.querySelector(region)?.getBoundingClientRect().top;
   if(Number.isFinite(next))window.scrollBy({top:next-top,behavior:"auto"});
  }
 }
 else if(action==="issuer-column"){
  if(state.issuerSort===value)state.issuerAsc=!state.issuerAsc;
  else{state.issuerSort=value;state.issuerAsc=["ticker","company","market","classification","comment","nextEarnings"].includes(value);}
  render();
 }
 else if(action==="thesis"){state.thesis=value;state.issuerMode="demo";go("theses");}
 else if(action==="issuer-mode"){state.issuerMode=value==="demo"?"demo":"catalog";render();}
 else if(action==="issuer-select")openIssuerRow(value);
 else if(action==="issuer-local-clear"){state.localCagr=new Map();state.localCagrError="";render();}
 else if(action==="direction"){state.asc=!state.asc;render();}
 else if(action==="issuer-direction"){state.issuerAsc=!state.issuerAsc;render();}
 else if(action==="export")exportData(value);
});
$("app").addEventListener("keydown",e=>{
 const documentTab=e.target.closest('.thesis-document-tabs [role="tab"]');
 if(documentTab&&["ArrowRight","ArrowLeft","Home","End"].includes(e.key)){
  e.preventDefault();
  const tabs=[...documentTab.parentElement.querySelectorAll('[role="tab"]')];
  const index=tabs.indexOf(documentTab);
  const targetIndex={ArrowRight:(index+1)%tabs.length,ArrowLeft:(index-1+tabs.length)%tabs.length,Home:0,End:tabs.length-1};
  const next=tabs[targetIndex[e.key]];
  selectThesisDocumentTab(next);
  next.focus();
  return;
 }
 if(e.key!=="Enter"&&e.key!==" ")return;
 if(e.target.closest("button,select,input,a,textarea,.thesis-document-cell"))return;
 const row=e.target.closest("tr[data-competition-id]");
 if(row){e.preventDefault();openCompetitionRow(row.dataset.competitionId);return;}
 const issuer=e.target.closest("tr[data-issuer-id]");
 if(issuer){e.preventDefault();openIssuerRow(issuer.dataset.issuerId);}
});
$("app").addEventListener("change",e=>{
 const el=e.target;
 if(el.id==="cagr-file"){
  const file=el.files?.[0];
  if(!file)return;
  void (async()=>{
   try{
    if(file.size>1000000)throw Error("CSV demasiado grande");
    const allowed=new Set(state.universe.issuers.map(x=>x.ticker));
    const map=parseLocalCagr2031(await file.text(),allowed);
    state.localCagr=map;state.localCagrError="";
   }catch(error){state.localCagr=new Map();state.localCagrError="Archivo rechazado: "+error.message;}
   render();
  })();
  return;
 }
 if(el.id==="group-select"){state.group=el.value;state.detailOpen=false;render();}
 if(el.id==="full-group-select"){state.fullRosterGroup=el.value;render();}
 if(el.id==="full-mobile-sort"){if(FULL_SORT_KEYS.includes(el.value)){state.fullRosterSort=el.value;state.fullRosterAsc=["name","group","activity","currency"].includes(el.value);render();}}
 if(el.id==="rank-select"){state.sort=el.value;state.asc=["name","group"].includes(el.value);state.detailOpen=false;render();}
 if(el.id==="thesis-sort"){state.thesisSort=el.value;render();}
 if(el.id==="issuer-sort"){state.issuerSort=el.value;state.issuerAsc=["ticker","company","market"].includes(el.value);render();}
 if(el.id==="journal-select"){state.strategy=el.value;render();}
 if(el.id==="audit-ticker"){state.auditTicker=el.value;render();}
 if(el.id==="trading-date"&&signalFeed?.opening_plans?.[el.value]){
  resetTerminal();terminalState.useLatest=false;tradingFilter.date=el.value;paintTradingRoom();
 }
 if(el.id==="trading-algorithm"){selectTerminalAlgorithm(el.value);paintTradingRoom();}
 if(el.id==="btd-status"&&["all","selected","eligible_not_selected","rules_rejected","unscored"].includes(el.value)){
  btdTableView.status=el.value;btdTableView.limit=50;paintTradingRoom();
 }
 if(el.id==="btd-sort"&&["score","ticker","sector"].includes(el.value)){
  btdTableView.sort=el.value;btdTableView.limit=50;paintTradingRoom();
 }
 if(el.id==="desk-phase"&&Object.hasOwn(deskPhases,el.value)){tradingDesk.phase=el.value;paintTradingRoom();}
 if(el.dataset.deskAlgorithm&&tradingFeed()?.tracks[el.dataset.deskAlgorithm]){
  if(el.checked)tradingDesk.slots.add(el.dataset.deskAlgorithm);
  else tradingDesk.slots.delete(el.dataset.deskAlgorithm);
  paintTradingRoom();
 }
 if(el.id==="midas-opening-date"&&signalFeed?.opening_plans?.[el.value]){
  signalPlanDate=el.value;
  const content=$("midas-signal-content");
  if(content)content.innerHTML=liveSignalsContent();
 }
 if(el.id==="live-signal-algorithm"&&signalFeed?.tracks[el.value]){
  signalSlot=el.value;
  const content=$("midas-signal-content");
  if(content)content.innerHTML=liveSignalsContent();
 }
 if(el.id==="monitoring-algorithm"){
  if(el.value&&!Array.from(el.options).some(option=>option.value===el.value))return;
  state.monitoringStrategy=el.value;
  render();
 }
});
$("app").addEventListener("input",e=>{
 if(["valuation-query","valuation-type"].includes(e.target.id))updateValuationSearch($("app"));
 if(["val-flow","val-multiple","val-rate"].includes(e.target.id)){
  const model=valuationExample(Number($("val-flow").value),Number($("val-multiple").value),Number($("val-rate").value));
  $("val-results").innerHTML=renderValuationReadout(model);
 }
 if(e.target.id==="trading-ticker"){
  stopTerminal();terminalState.count=Number.MAX_SAFE_INTEGER;terminalState.stage=2;
  tradingFilter.ticker=e.target.value;paintTradingRoom();
  if(terminalState.mode==="terminal")paintTerminalRows();
 }
 if(e.target.id==="glossary-query"){
  const query=e.target.value;
  const results=$("glossary-results");if(results)results.innerHTML=glossaryRows(query);
  const counter=$("glossary-count");if(counter)counter.textContent=searchGlossary(query).length+" conceptos encontrados";
 }
 if(e.target.id==="full-query"){state.fullRosterQuery=e.target.value;const tbody=$("full-rows");if(tbody)tbody.innerHTML=fullRosterRows();const n=$("full-count");if(n&&state.fullRoster)n.textContent=sortedFullRosterRows().length;}
 if(e.target.id==="thesis-query"){state.query=e.target.value;const tbody=$("thesis-rows");if(tbody)tbody.innerHTML=thesisTableRows();}
 if(e.target.id==="issuer-query"){
  state.issuerQuery=e.target.value;
  const tbody=$("issuer-rows");
  tbody.innerHTML=issuerTableRows();
  $("issuer-empty").hidden=tbody.rows.length>0;
  tbody.closest(".thesis-public-table").scrollTo(0,0);
 }
});
$("app").addEventListener("submit",e=>{
 if(e.target.id!=="paper-form")return;e.preventDefault();
 const form=new FormData(e.target),weights=Object.keys(state.data.market).map(k=>Number(form.get(k))/100);
 const cost=Number(form.get("cost")),name=String(form.get("name")||"").trim();
 if(!name||name.length>70||weights.some(w=>!finite(w)||w<0)||weights.reduce((a,b)=>a+b,0)>1.000001||!finite(cost)||cost<0||cost>100){
  const el=$("paper-feedback");if(el)el.textContent="Pesos inválidos: máximo 100 % y costes de 0 a 100 puntos básicos.";return;
 }
 const id="P-"+String(Math.max(...all().map(x=>Number(x.id.slice(2))))+1).padStart(2,"0");
 state.data.strategies.push({id,name,group:"Carteras locales",mode:"manual",manualWeights:weights,rule:"Pesos elegidos en este navegador. Sin persistencia.",cost_bps:cost,status:"Local · sintético",coverage:100,initialCapital:100000});
 state.strategy=id;state.group="";state.sort="returnPct";state.detailOpen=true;go("competition");
});
document.querySelectorAll(".product-tabs [data-view]").forEach(b=>b.addEventListener("click",()=>{state.detailOpen=false;go(b.dataset.view);}));
function selectTerminalAlgorithm(slot){
 resetTerminal();btdTableView.limit=50;btdTableView.status="all";btdTableView.selectedTicker=null;terminalState.useLatest=false;tradingFilter.slot=slot;
 expandedFamily=mapFamily(slot)?.id||null;
 const url=new URL(location.href);
 if(slot)url.searchParams.set("algorithm",slot);
 else url.searchParams.delete("algorithm");
 history.replaceState(history.state,"",url);
}
function readViewFromURL(){
 resetTerminal();
 state.view=resolveMidasView();
 state.algorithmId=new URLSearchParams(location.search).get("algorithm");
 if(tradingRoomActive()){
  const id=state.algorithmId||"";
  terminalState.mode=new URLSearchParams(location.search).get("panel")==="terminal"?"terminal":"signals";
  resetTerminal();terminalState.useLatest=false;expandedFamily=null;
  const slot=Number(id.slice(3));
  tradingFilter.slot=(/^IL-\d{3}$/.test(id)&&slot>=10&&(slot<=64||slot===68)&&strategyCompetitionPhase(id)==="active")||gsSlot(id)?id:"";
  tradingDesk.slots=new Set(tradingFilter.slot&&terminalState.mode!=="terminal"?[tradingFilter.slot]:[]);
 }
}
window.addEventListener("popstate",()=>{readViewFromURL();state.detailOpen=false;render();});
let thesisCatalogStatus="idle";
const needsThesisCatalog=()=>state.view==="theses"||state.view==="thesis";
async function loadThesisCatalog(){
 thesisCatalogStatus="pending";
 try{
  const [p,full,financial,provisional]=await Promise.all([fetch("./data/public-theses.json",{cache:"no-store"}),fetch("./data/thesis-reports.json",{cache:"no-store"}),fetch("./data/financial-sankeys.json",{cache:"no-store"}),fetch("./data/provisional-thesis-reports.json",{cache:"no-store"})]);
  if(!p.ok||!full.ok||!financial.ok||!provisional.ok)throw Error("Public datasets or official financial Sankey catalog missing");
  const publication=await p.json();
  const stats=verifyPublicTheses(publication);
  const tickers=new Set(publication.records.map(x=>x.ticker));
  const himsEdition=publication.records.find(row=>row.ticker==="HIMS")?.reviewedHimsEdition;
  const fullReports=verifyFullReports(await full.json(),tickers,himsEdition);
  for(const [ticker,report] of verifyProvisionalReports(await provisional.json(),publication.records,fullReports))fullReports.set(ticker,report);
  const publicTheses=new Map(publication.records.map(x=>[x.ticker,x.ticker==="HIMS"?reviseRecord94(x):x]));
  const officialThesisDocuments=verifyOfficialThesisDocuments(publication.official_documents,tickers,publication.official_document_types);
  // Publish the catalogue atomically, after all four files pass their checks.
  state.financialSankeys=verifyFinancialSankeys(await financial.json(),tickers);
  Object.assign(state,{fullReports,publicTheses,officialThesisDocuments,
   studyList:publication.study_list||[],publicThesesMetadata:{...stats,published_as_of:publication.published_as_of}});
  thesisCatalogStatus="verified";
 }catch{
  thesisCatalogStatus="unavailable";
 }
 if(needsThesisCatalog())render();
 if(thesisCatalogStatus==="verified")void loadPublicCloses();
}
async function init(){
 try{
  const r=await fetch("./data/demo.json",{cache:"no-store"});
  if(!r.ok)throw Error("Missing issuer catalogue");
  const data=await r.json(),universe=data.issuerCatalog;
  verify(data);verifyIssuerCatalog(universe);
  state.data=data;state.universe=universe;
 }catch{
  $("app").textContent="No se ha podido verificar el catálogo de emisores o el laboratorio sintético.";
  return;
 }
 render();
 void loadOfficialFx();void loadForecastLedger();void loadSecFilings();void loadOfficialYield();
 void loadOriginalPaper();void loadGSQuantPaper();void loadHistoricalPaper();void loadFullRoster();void loadStrategyCandidates();
 void loadDebatePaper();void loadCyclePaper();void loadInstitutionalPaperFeed();void loadOperationsAudit();void loadExecutionHistory().then(()=>{if(tradingRoomActive())paintTradingRoom();});
}
async function loadCyclePaper(){
 try{
  const response=await fetch("./data/il-r003-paper.json",{cache:"no-store",credentials:"omit"});
  if(!response.ok)throw Error("Global cycle report unavailable");
  state.cyclePaper=globalCycleRecord(await response.json());
 }catch(_error){state.cyclePaper=null;}
 if(liveSessionActive())paintLiveSession();
 else if(state.data&&((state.view==="algorithm"&&state.algorithmId==="IL-R003")||["full","competition"].includes(state.view)))render();
}
async function loadDebatePaper(){
 try{
  const response=await fetch("./data/debate-alpha-paper.json",{cache:"no-store",credentials:"omit"});
  if(!response.ok)throw Error("Paper report unavailable");
  state.debatePaper=debatePaperRecord(await response.json());
 }catch(_error){state.debatePaper=null;}
 if(liveSessionActive())paintLiveSession();
 else if(state.data&&((state.view==="algorithm"&&state.algorithmId==="IL-R002")||operationHistoryActive()||["full","competition"].includes(state.view)))render();
}
/* The public snapshot is refreshed in-browser; it never queries a market vendor.
   An authorised EOD publisher must update the canonical JSON independently. */
let publicCloseLoadInProgress=false;
async function loadPublicCloses(){
 if(thesisCatalogStatus!=="verified"||!state.universe||publicCloseLoadInProgress||document.visibilityState==="hidden")return;
 publicCloseLoadInProgress=true;
 const previous=JSON.stringify([...state.publicCloses]);
 const previousStatus=state.closeFeedStatus;
 try{
  const response=await fetch("./data/public-closes.json",{cache:"no-store"});
  if(!response.ok)throw Error("Public price feed missing");
  const allowed=new Set([...state.universe.issuers.map(x=>x.ticker),...state.publicTheses.keys()]);
  const checked=verifyPublicCloseFeed(await response.json(),allowed);
  state.publicCloses=checked.quotes;
  state.closeFeedStatus=checked.status;
  state.closeFeedSource=checked.source;
  state.closeFeedUpdatedAt=checked.updatedAt||null;
 }catch(_error){
  state.publicCloses=new Map();
  state.closeFeedStatus="unavailable";
  state.closeFeedSource=null;
  state.closeFeedUpdatedAt=null;
 }finally{publicCloseLoadInProgress=false;}
 if(state.view==="theses"&&(previous!==JSON.stringify([...state.publicCloses])||previousStatus!==state.closeFeedStatus)){
  const scroll=document.querySelector(".thesis-public-table")?.scrollLeft||0;
  render();
  const element=document.querySelector(".thesis-public-table");
  if(element)element.scrollLeft=scroll;
 }
}
window.setInterval(()=>{if(state.view==="theses")void loadPublicCloses();},86400000);
window.addEventListener("focus",()=>{if(state.view==="theses")void loadPublicCloses();});
document.addEventListener("visibilitychange",()=>{if(!document.hidden&&state.view==="theses")void loadPublicCloses();});

async function loadOfficialFx(){
 try{
  const res=await fetch("./data/official-fx.json",{cache:"no-store"});
  if(!res.ok)throw Error("Official dataset absent");
  const doc=await res.json(),verified=verifyOfficialFx(doc);
  state.fx=doc;state.fxCheck=verified;state.fxStatus="ok";
 }catch(_error){state.fx=null;state.fxCheck=null;state.fxStatus="unavailable";}
 if(state.view==="monitoring"&&state.data)render();
}
async function loadForecastLedger(){
 try{
  const response=await fetch("./data/fx-forecast-ledger.json",{cache:"no-store"});
  if(!response.ok)throw Error("Prospective ledger absent");
  const doc=await response.json(),stats=summarizeFxForecastLedger(doc);
  state.forecastLedger=doc;state.forecastSummary=stats;state.forecastStatus="ok";
 }catch(_error){state.forecastLedger=null;state.forecastSummary=null;state.forecastStatus="unavailable";}
 if(state.view==="monitoring"&&state.data)render();
}
async function loadSecFilings(){
 try{
  const response=await fetch("./data/sec-filings.json",{cache:"no-store"});
  if(!response.ok)throw Error("No SEC metadata dataset");
  const doc=await response.json();
  const read=verifySecFilings(doc,state.universe);
  state.secRead=read;state.secCatalog=doc;state.secStatus=read.status==="verified_filings"?"ok":"not_collected";
 }catch(_error){state.secRead=null;state.secCatalog=null;state.secStatus="unavailable";}
 // Only the catalogue renders secSourcePanel. Replacing the standalone
 // article here discarded open disclosures, keyboard focus and reading position.
 if(state.view==="theses"&&state.data)render();
}
async function loadOfficialYield(){
 try{
  const response=await fetch("./data/official-eur-yield.json",{cache:"no-store"});
  if(!response.ok)throw Error("No verified euro yield curve");
  const doc=await response.json(),check=verifyOfficialYield(doc);
  state.yieldDoc=doc;state.yieldCheck=check;state.yieldStatus="ok";
 }catch(_error){state.yieldDoc=null;state.yieldCheck=null;state.yieldStatus="unavailable";}
 if(state.view==="monitoring"&&state.data)render();
}
async function loadStrategyCandidates(){
 try{
  const selected=await loadCandidates();
  const doc=selected.doc;
  verifyStrategyCandidates(doc);
  state.strategyCandidates=doc;state.strategyCandidatesStatus="ok";state.strategyCandidatesSource=selected.status;
 }catch(_error){state.strategyCandidates=null;state.strategyCandidatesStatus="unavailable";state.strategyCandidatesSource=null;}
 if(["full","competition","algorithm","monitoring"].includes(state.view)&&state.data)render();
}
async function loadOriginalPaper(){
 try{
  const [r,m]=await Promise.all([fetch("https://raw.githubusercontent.com/idealab2026/laboratorio-cuantitativo/main/strategy_state/dashboard.json",{cache:"no-store",credentials:"omit"}),fetch("./data/original-track-map.json",{cache:"no-store"})]);
  if(!r.ok||!m.ok)throw Error("Diarios no disponibles");
  state.originalPaper=verifyOriginalPaper(await r.json(),await m.json());state.originalPaperStatus="ok";
 }catch(_error){state.originalPaper=null;state.originalPaperStatus="unavailable";}
 if(["full","competition","algorithm","monitoring"].includes(state.view)&&state.data)render();
}
async function loadHistoricalPaper(){
 try{
  const res=await Promise.all([fetch("./data/historical-paper-results.csv",{cache:"no-store"}),fetch("./data/historical-paper-curves.csv",{cache:"no-store"})]);
  if(res.some(r=>!r.ok))throw Error("Archivo histórico no disponible");
  const [results,nav]=await Promise.all(res.map(r=>r.text()));
  const rows=parseLocalPaperResults(results),curves=parseLocalPaperCurves(nav,rows);
  state.historicalPaper=rows;state.historicalCurves=curves;state.historicalPaperStatus="ok";
 }catch(_error){state.historicalPaper=null;state.historicalCurves=null;state.historicalPaperStatus="unavailable";}
 if(["full","competition","algorithm","monitoring"].includes(state.view)&&state.data)render();
}
let fullRosterRequest=null;
async function loadFullRoster(){
 if(fullRosterRequest)return fullRosterRequest;
 fullRosterRequest=(async()=>{
 try{
  let storage=null;try{storage=window.localStorage}catch{}
  const result=await loadCentralRoster({storage});
  state.fullRoster=currentRoster(result.doc);state.fullRosterStatus="ok";
  state.fullRosterSource={status:result.status,savedAt:result.savedAt??null,sourceRetrievedAt:result.sourceRetrievedAt??null};
 }catch(_error){state.fullRoster=null;state.fullRosterStatus="unavailable";state.fullRosterSource=null;}
 if(["full","competition","algorithm","monitoring"].includes(state.view)&&state.data)render();
 })();
 try{return await fullRosterRequest}finally{fullRosterRequest=null}
}
async function loadInstitutionalPaperFeed(){
 try{
  const res=await fetch("./data/institutional-paper-feed.json",{cache:"no-store"});
  if(!res.ok)throw Error("Institutional publication absent");
  const doc=await res.json();
  if(!state.fullRoster){
   await loadFullRoster();
   if(!state.fullRoster)throw Error("No verified institutional strategy roster");
  }
  const verified=verifyPaperFeed(doc,state.fullRoster);
  state.paperFeed=doc;state.paperFeedRead=verified;
  state.institutionalFeedStatus=verified.status;
 }catch(_error){state.paperFeed=null;state.paperFeedRead=null;state.institutionalFeedStatus="unavailable";}
 if(["full","competition","algorithm","monitoring"].includes(state.view)&&state.data)render();
}
let executionHistoryLoading=false;
async function loadExecutionHistory(){
 if(executionHistoryLoading)return;
 executionHistoryLoading=true;
 const previous=state.executionHistory;
 const previousStatus=state.executionHistoryStatus;
 try{
  const response=await fetch("./data/execution-history.json",{cache:"no-store"});
  if(!response.ok)throw Error("No daily execution ledger");
  const doc=verifyExecutionHistory(await response.json());
  if(doc.status!=="verified_github_actions"||
     (previous&&Date.parse(doc.as_of_utc)<Date.parse(previous.as_of_utc)))
   throw Error("No current execution evidence");
  if(doc.as_of_utc!==previous?.as_of_utc)state.executionHistory=doc;
  state.executionHistoryStatus="verified";
 }catch(_error){
  state.executionHistoryStatus=previous?"stale":"unavailable";
 }finally{
  executionHistoryLoading=false;
 }
 if(state.view==="monitoring"&&state.data&&
    (previous!==state.executionHistory||previousStatus!==state.executionHistoryStatus))render();
}
async function loadOperationsAudit(){
 try{
  const response=await fetch("./data/operations-audit.json",{cache:"no-store"});
  if(!response.ok)throw Error("Libro de operaciones no publicado");
  const document=await response.json();
  verifyOperationsAudit(document);
  state.operationsAudit=document;
  state.operationsAuditStatus="verified";
 }catch(_error){
  state.operationsAudit=null;
  state.operationsAuditStatus="unavailable";
 }
 if(["algorithm","monitoring"].includes(state.view)&&state.data)render();
 if(tradingRoomActive()&&terminalState.mode!=="terminal")paintTradingRoom();
}

readViewFromURL();
render();
init();
