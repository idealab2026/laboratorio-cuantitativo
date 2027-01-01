import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {THESIS_DOWNLOADS,THESIS_IMPACT,valuationExample,renderThesisFramework,renderThesisReport,verifyFullReports,verifyProvisionalReports,partitionThesisResearch} from "../src/thesis-report.mjs";

const theses=JSON.parse(readFileSync(new URL("../data/public-theses.json",import.meta.url),"utf8"));
const published=JSON.parse(readFileSync(new URL("../data/thesis-reports.json",import.meta.url),"utf8"));
const allowed=new Set(theses.records.map(r=>r.ticker));
const full=verifyFullReports(published,allowed);

test("Full reports accept more than 25 approved issuers and retain one document per registered ticker",()=>{
 const template=full.get("MSFT");
 const reports=Array.from({length:26},(_,i)=>({...template,ticker:"TEST"+i}));
 const issuers=new Set(reports.map(r=>r.ticker));
 const verify=rows=>verifyFullReports({schema:published.schema,reports:rows},issuers);
 assert.deepEqual([...verify(reports).keys()],[...issuers]);
 const first25=reports.slice(0,25);
 assert.throws(()=>verify([...first25,reports[0]]),/Informe no aprobado/);
 assert.throws(()=>verify([...first25,{...reports[25],ticker:"UNKNOWN"}]),/Informe no aprobado/);
 assert.throws(()=>verify([...first25,{...reports[25],publication_gate:"pending"}]),/Informe no aprobado/);
 assert.throws(()=>verify([...reports,reports[0]]),/Catálogo de informes íntegros inválido/);
});

test("HIMS QA11 separates conditional continuity from total-loss stress and preserves dated economics",async()=>{
 const {verifyPublicTheses,valuationHorizonYears}=await import("../src/public-theses.mjs");
 const row=theses.records.find(r=>r.ticker==="HIMS"),report=full.get("HIMS");
 verifyPublicTheses(theses);
 assert.equal(report.publication_gate,"approved");
 assert.equal(row.targetDate,"2031-12-31");assert.equal(row.referenceDate,"2026-12-04");
 const years=1853/365.25;
 assert.equal(valuationHorizonYears(row),years);
 assert.equal(valuationHorizonYears(theses.records.find(r=>r.ticker==="MSFT")),5);
 assert.equal(row.bearTarget,1.5372492262158297);assert.equal(row.bearCagr,-36.06595228381334);
 assert.ok(row.bearTarget>0&&row.bearTarget<row.baseTarget);
 assert.ok(Math.abs((Math.pow(row.bearTarget/row.referencePrice,1/years)-1)*100-row.bearCagr)<1e-12);
 assert.equal(row.baseTarget,13.765475921153598);assert.equal(row.bullTarget,46.43403937520034);
 assert.ok(Math.abs((Math.pow(row.baseTarget/row.referencePrice,1/years)-1)*100-row.baseCagr)<1e-12);
 assert.ok(Math.abs((Math.pow(row.bullTarget/row.referencePrice,1/years)-1)*100-row.bullCagr)<1e-12);
 assert.equal(row.priceFor15,row.baseTarget/Math.pow(1.15,years));
 const html=renderThesisReport(row,report);
 assert.match(report.version,/QA11/);
 assert.match(report.source_text,/Bajista de continuidad condicionada/);
 assert.match(report.source_text,/Estrés separado: reestructuración sin financiación/);
 assert.match(report.source_text,/pérdida total \(-100%\)/);
 assert.match(report.source_text,/ruta sin financiación suficiente, no un precio automático de cero/);
 assert.match(report.source_text,/\[MODEL-QA11\]/);
 assert.doesNotMatch(report.source_text,/\| Bajista: sin nueva financiación y con reestructuración definida \|/);
 assert.ok((html.match(/thesis-source-semantic-table/g)||[]).length>=10);
 assert.equal((html.match(/class="thesis-restored-svg"/g)||[]).length,3);
 assert.equal((html.match(/class="thesis-restored-figure"/g)||[]).length,3);
 assert.doesNotMatch(html,/is-unavailable|NaN|Infinity|undefined/);
 for(const price of ["8,49 USD","7,75 USD","6,77 USD","5,46 USD"])assert.ok(html.includes(price),price);
 assert.match(html,/Umbrales de entrada hasta 31\/12\/2031/);
 assert.match(html,/5,0732 años, calculados como días naturales \/ 365,25/);
 assert.match(html,/6,84/); // The body and calculation appendix explain why an exact five-year convention differs from the dated horizon.
 for(const phrase of ["solo dos observaciones históricas positivas","no una estimación estadística robusta","no se estima de una regresión","no es una predicción de insolvencia","sin estimar valor temporal","No se promedian ambos valores","sin probabilidades asignadas"])
  assert.ok(report.source_text.includes(phrase),phrase);
 assert.match(html,/id="report-drivers"[\s\S]*no es crecimiento orgánico/);
 const followup=html.match(/<ol class="thesis-source-list">([\s\S]*?)<\/ol>/)?.[1];
 assert.ok(followup);assert.equal((followup.match(/<li>/g)||[]).length,6);
 assert.match(followup,/<li>Regulador y proveedores:/);
 assert.doesNotMatch(html,/<h[34][^>]*>Regulador y proveedores:/);
 for(const invalid of ["2031-02-29","2026-12-04","2026-12-03","not-a-date"]){
  const bad=structuredClone(theses);bad.records.find(r=>r.ticker==="HIMS").targetDate=invalid;
  assert.throws(()=>verifyPublicTheses(bad),/Horizonte/);
 }
});

test("Canonical website has 30 same-layout thesis routes with exactly 8 full research documents",()=>{
 assert.equal(theses.records.length,30);
 assert.deepEqual([...full.keys()].sort(),["ADBE","CAT","HIMS","META","MSFT","NAUT","PLTR","SYM"]);
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 assert.match(site,/renderThesisReport\(state\.publicTheses\.get\(ticker\),state\.fullReports\.get\(ticker\)\|\|null,state\.financialSankeys\.get\(ticker\)\|\|null/);
 assert.match(site,/midas-thesis-mode/);
 assert.match(site,/verifyFullReports\(await full\.json\(\)/);
 for(const row of theses.records){
  const html=renderThesisReport(row,full.get(row.ticker)||null);
  assert.equal((html.match(/class="thesis-report-section"/g)||[]).length,13);
  assert.equal((html.match(/data-canonical-epigraph="/g)||[]).length,99);
  assert.equal((html.match(/data-midas94-heading/g)||[]).length,7);
  assert.ok(row.businessActivity?.trim(),row.ticker);
  const cover=html.slice(0,html.indexOf("</header>"));
  assert.ok(!cover.includes(row.businessActivity),row.ticker);
  assert.match(cover,/Fecha de realización/);
  assert.doesNotMatch(cover,/CONTENIDO INTEGRADO|FICHA DOCUMENTAL|gates/i);
  assert.match(html,/<section class="thesis-report-section" id="report-summary"><h2>1\. Resumen ejecutivo<\/h2>/);
  assert.doesNotMatch(html,/Resumen para el comité/i);
  assert.ok(html.indexOf('id="report-documents"')<html.indexOf('id="report-summary"'));
  assert.ok(html.includes(row.businessActivity),row.ticker);
  const downloads=THESIS_DOWNLOADS[row.ticker];
  if(["RKLB","DUOL"].includes(row.ticker))assert.equal(downloads,undefined,row.ticker);
  else assert.ok(downloads?.pdf,row.ticker);
  assert.equal(!!downloads?.xlsx,full.has(row.ticker)&&row.ticker!=="HIMS",row.ticker);
  assert.equal(!!downloads?.sheets,row.ticker==="HIMS");
  assert.doesNotMatch(html,/href="[^"]*reports\/[^"]*\.(?:pdf|xlsx)/i);
  for(const [kind,file] of Object.entries(downloads||{})){
   if(kind==="sheets"){
    assert.equal(file.mime,"application/vnd.google-apps.spreadsheet");
    assert.match(file.id,/^[A-Za-z0-9_-]{20,}$/);
    assert.ok(cover.includes('data-private-file="sheets" href="https://docs.google.com/spreadsheets/d/'+file.id+'/edit#gid='+file.gid+'"'));
    continue;
   }
   assert.ok(cover.includes('data-private-file="'+kind+'" href="https://drive.google.com/file/d/'+file.id+'/view"'));
   assert.match(file.id,/^[A-Za-z0-9_-]{20,}$/);
   assert.match(file.sha256,/^[a-f0-9]{64}$/);
   assert.ok(file.bytes>1000);
  }
  assert.ok(html.includes('target="_blank" rel="noopener noreferrer"'));
  assert.ok(html.includes("Proyecciones financieras y valoración"));
  assert.ok(html.includes("IDEA LAB / MIDAS"));
  if(full.has(row.ticker)){
   if(row.ticker==="HIMS")assert.match(html,/PUBLICACIÓN AUTORIZADA POR REVISOR HUMANO · CERTIFICACIÓN PENDIENTE/);
   else assert.match(html,/CONTENIDO INTEGRADO/);
   assert.ok(html.length>7000);
  }else{
   assert.match(html,/FICHA DOCUMENTAL/);
   assert.match(html,/no está disponible en la edición pública/);
  }
 }
});

test("Canonical report content contains no private URLs or emails",()=>{
 for(const [ticker,doc] of full){
  assert.match(ticker,/^[A-Z0-9.]+$/);
  assert.equal(doc.publication_gate,"approved");
  assert.ok(doc.source_text.length>8000);
  assert.doesNotMatch(doc.source_text,/https?:\/\/|personal_[a-z0-9_]+|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}/i);
 }
 assert.throws(()=>verifyFullReports({schema:published.schema,reports:[{
  ticker:"MSFT",publication_gate:"approved",source_text:"A".repeat(600)+" https://docs.google.com"
 }]},allowed));
});

test("Thesis charts and prices are derived only from historical public records",()=>{
 const r=theses.records.find(x=>x.ticker==="MSFT");
 const html=renderThesisReport(r,full.get("MSFT"));
 assert.match(html,/503,14/);
 assert.match(html,/250,15/);
 assert.match(html,/213,61/);
 assert.match(html,/1.001,88/);
 assert.match(html,/thesis-scenarios-chart/);
 assert.match(html,/2026-10-13/);
 assert.match(html,/Umbrales de entrada/);
});

test("View styling and Pages build always publish both web and PDF reports",()=>{
 const css=readFileSync(new URL("../src/thesis-report.css",import.meta.url),"utf8");
 assert.ok(css.includes("body.midas-thesis-mode .research-hero{display:none}"));
 assert.ok(css.includes("@media print"));
 const html=readFileSync(new URL("../index.html",import.meta.url),"utf8");
 assert.ok(html.includes('href="./src/thesis-report.css'));
 const build=readFileSync(new URL("../.github/workflows/pages.yml",import.meta.url),"utf8");
 assert.ok(build.includes("build_thesis_pdfs.py"));
 assert.ok(build.includes("src/thesis-report.mjs"));
 assert.ok(build.includes("data/thesis-reports.json"));
 assert.ok(build.includes("data/financial-sankeys.json"));
 assert.ok(build.includes("src/financial-sankey.mjs"));
 assert.ok(build.includes("dist/reports"));
});


test("Canonical research documents restore typographic hierarchy, tables and bullet lists",async()=>{
 const {renderCanonicalSource}=await import("../src/thesis-insights.mjs");
 const records=new Map(published.reports.map(x=>[x.ticker,x]));
 const msft=renderCanonicalSource(records.get("MSFT").source_text);
 assert.ok(msft.includes('class="thesis-source-body"'));
 assert.match(msft,/<table class="thesis-source-table">/);
 assert.match(msft,/<caption>FY2031 · escenarios<\/caption>/);
 assert.match(msft,/<td>213,61<\/td>/);
 assert.match(msft,/class="thesis-source-heading">1\. Resumen ejecutivo de inversión<\/h3>/);
 assert.doesNotMatch(msft,/<span class="thesis-line-break">/);
 const meta=renderCanonicalSource(records.get("META").source_text);
 assert.match(meta,/Parámetros de valoración/);
 assert.match(meta,/META \| FY2031 \| ESCENARIOS ECONÓMICOS/);
 assert.match(meta,/<td>724,29 USD/);
 const pltr=renderCanonicalSource(records.get("PLTR").source_text);
 assert.match(pltr,/<ul class="thesis-source-list">/);
 assert.match(pltr,/<li>U\.S\. Commercial/);
 const cat=renderCanonicalSource(records.get("CAT").source_text);
 assert.match(cat,/negocio industrial de calidad/);
 const escaped=renderCanonicalSource("1. CABECERA\n<script>alert('x')</script>");
 assert.ok(!escaped.includes("<script>"));
 assert.match(escaped,/&lt;script&gt;/);
});
test("Explainers use only dated thesis data and clearly label interpolation, not live markets",async()=>{
 const {renderExplanatoryCharts}=await import("../src/thesis-insights.mjs");
 const msft=theses.records.find(x=>x.ticker==="MSFT");
 const graphic=renderExplanatoryCharts(msft);
 assert.equal((graphic.match(/class="thesis-insight-card/g)||[]).length,3);
 assert.equal((graphic.match(/class="thesis-explainer-svg"/g)||[]).length,3);
 assert.match(graphic,/2026–2031/);
 assert.match(graphic,/Evolución ilustrativa/);
 assert.match(graphic,/Rentabilidad total del periodo/);
 assert.match(graphic,/Disciplina de entrada/);
 assert.match(graphic,/526,30/);
 assert.match(graphic,/250,15/);
 assert.match(graphic,/52,47 %/);
 assert.match(graphic,/No es una cotización actual/);
 assert.doesNotMatch(graphic,/NaN|Infinity|undefined/);
 const full=renderThesisReport(msft,new Map(published.reports.map(x=>[x.ticker,x])).get("MSFT"));
 assert.ok(full.includes("render")===false||full.includes("thesis-source-body"));
 assert.equal((full.match(/class="thesis-explainer-svg"/g)||[]).length,3);
 const lacking=renderExplanatoryCharts({ticker:"TEST",referencePrice:null,bearTarget:null,baseTarget:null,bullTarget:null});
 assert.match(lacking,/No hay escenarios fechados/);
});


test("Executive investment snapshots promote documented scenarios, hurdle prices and risk lists to tables",async()=>{
 const {renderCanonicalSource,renderFocusList}=await import("../src/thesis-insights.mjs");
 const research=new Map(published.reports.map(r=>[r.ticker,r.source_text]));
 const msft=renderCanonicalSource(research.get("MSFT"));
 assert.match(msft,/Escenarios FY2031 · datos del informe canónico/);
 assert.match(msft,/<th scope="col">EV\/FCF IDC implícito<\/th>/);
 assert.match(msft,/<td>11,98×<\/td>/);
 assert.match(msft,/<td>106,20 USD<\/td>/);
 assert.match(msft,/Precios de entrada por retorno exigido/);
 assert.match(msft,/<td>132,63 USD<\/td>/);
 assert.match(msft,/<td>568,50 USD<\/td>/);
 assert.match(msft,/<div class="thesis-source-fact-grid">/);
 assert.match(msft,/Motivos para el seguimiento/);
 assert.match(msft,/Riesgos prioritarios/);
 assert.match(msft,/Indicadores a vigilar/);
 assert.match(msft,/paid Copilot seats y RPO excluyendo OpenAI/);
 const adbe=renderCanonicalSource(research.get("ADBE"),{ticker:"ADBE"});
 assert.match(adbe,/OBJETIVOS DE OCTUBRE: ARCHIVO COMPARABLE/);
 assert.match(adbe,/386,86 USD/);
 assert.match(adbe,/17,87880995×/);
 assert.match(adbe,/Rentabilidad exigida durante cinco años/);
 assert.match(adbe,/<td>331,80<\/td>/);
 assert.match(adbe,/MOTORES DE CRECIMIENTO Y CONDICIONES NECESARIAS/);
 assert.match(adbe,/MAPA COMPETITIVO POR TRABAJO Y EFECTO ECONÓMICO/);
 const pltr=renderCanonicalSource(research.get("PLTR"));
 assert.match(pltr,/Valoración canónica de Palantir/);
 assert.match(pltr,/Sensibilidad de valoración/);
 assert.match(pltr,/Precios máximos de entrada/);
 assert.match(pltr,/107,59 USD/);
 const cat=renderCanonicalSource(research.get("CAT"));
 assert.match(cat,/Escenarios industriales FY2031/);
 assert.match(cat,/Entrada condicionada al caso Base/);
 assert.match(cat,/Riesgos decisivos/);
 const meta=renderCanonicalSource(research.get("META"));
 assert.match(meta,/Parámetros de valoración/);
 for(const issuer of theses.records){
  const html=renderThesisReport(issuer,full.get(issuer.ticker)||null);
  assert.match(html,/Hipótesis, crecimiento y catalizadores/);
  assert.match(html,/Riesgos e invalidación/);
  if(issuer.editorial&&!full.has(issuer.ticker)) assert.match(html,/class="thesis-editorial-list"/);
  else if(!full.has(issuer.ticker)&&!issuer.editorial&&issuer.drivers?.includes(";")) assert.match(html,/class="thesis-source-fact"/);
 }
 const list=renderFocusList("Azure; Copilot; GitHub","Catalizadores");
 assert.match(list,/<li>Azure<\/li><li>Copilot<\/li><li>GitHub<\/li>/);
 const ambiguous=renderCanonicalSource("Investment Committee Snapshot\nCAGR 5a: +4,00 % sin precio o escenario.\nPrecio ficticio: 100 USD");
 assert.doesNotMatch(ambiguous,/thesis-source-recovered/);
 assert.match(ambiguous,/Precio ficticio: 100 USD/);
});


test("SYM uses the approved report and dated DCF figures after the gates pass",()=>{
 const doc=JSON.parse(readFileSync(new URL("../data/provisional-thesis-reports.json",import.meta.url),"utf8"));
 assert.equal(verifyProvisionalReports(doc,theses.records,full).has("SYM"),false);
 const row=theses.records.find(r=>r.ticker==="SYM");
 const report=full.get("SYM");
 const html=renderThesisReport(row,report);
 assert.match(html,/TESIS DE INVERSIÓN · CONTENIDO INTEGRADO/);
 assert.match(html,/5\/5 gates/);
 assert.match(html,/Exol y el calendario de caja/);
 assert.match(html,/10,29/);
 assert.match(html,/5,12/);
 assert.doesNotMatch(html,/INFORME PROVISIONAL/);
 assert.equal(row.recordedPrice,null);
 assert.equal(row.priceDate,"2026-12-04");
 assert.deepEqual([row.bearTarget,row.baseTarget,row.bullTarget],[.59,10.29,29.44]);
});

test("The provisional contract still rejects unratified values and unsafe disclosure",()=>{
 const fields=["bearTarget","baseTarget","bullTarget","bearCagr","baseCagr","bullCagr","priceFor15"];
 const rows=theses.records.map(r=>r.ticker==="SYM"?{...r,thesisStatus:"INVESTIGACIÓN PROVISIONAL",
  ...Object.fromEntries(fields.map(k=>[k,null]))}:r);
 const otherApproved=new Map([...full].filter(([ticker])=>ticker!=="SYM"));
 const source={schema:"midas_provisional_web_reports_v1",reports:[{ticker:"SYM",publication_gate:"pending",
  gate_status:"2/5",source_text:"Texto de prueba para validar el catálogo provisional. ".repeat(12)}]};
 assert.deepEqual([...verifyProvisionalReports(source,rows,otherApproved).keys()],["SYM"]);
 assert.throws(()=>verifyProvisionalReports(source,rows,full));
 const clone=()=>structuredClone(source);
 let bad=clone();bad.reports[0].publication_gate="approved";assert.throws(()=>verifyProvisionalReports(bad,rows,otherApproved));
 bad=clone();bad.reports[0].source_text+=" https://example.com/private";assert.throws(()=>verifyProvisionalReports(bad,rows,otherApproved));
 assert.throws(()=>verifyProvisionalReports(source,rows.map(r=>r.ticker==="SYM"?{...r,baseTarget:100}:r),otherApproved));
});

test("Every thesis is a single continuous report with a final conclusion",()=>{
 const edited=theses.records.filter(r=>r.editorial);
 assert.deepEqual(edited.map(r=>r.ticker).sort(),["6324","ACS.MC","ADBE","ASTS","CAT","META","MSFT","NAUT","NET","NFLX","NOVT","NVEC","PLTR","SYM"]);
 for(const row of edited){
  const html=renderThesisReport(row,full.get(row.ticker));
  if(!full.has(row.ticker)){
   assert.ok(html.includes(row.editorial.opening));
   assert.ok(html.includes(row.editorial.conclusion));
  }
  assert.ok(html.indexOf('id="report-monitoring"')<html.indexOf('id="report-conclusion"'));
  assert.doesNotMatch(html,/id="report-original"|href="#report-original"|thesis-report-source-toggle|Leer informe original completo|Anexo · Investigación íntegra/);
  assert.equal((html.match(/<h2>1\. Resumen ejecutivo<\/h2>/g)||[]).length,1);
 }
 const nflx=renderThesisReport(edited.find(r=>r.ticker==="NFLX"));
 assert.match(nflx,/2026–2030 de 4–7 %/);
 assert.doesNotMatch(nflx,/thesis-scenarios-chart|Umbrales de entrada/);
});

test("Historical market observations and study references remain distinct",()=>{
 const nvec=theses.records.find(r=>r.ticker==="NVEC");
 assert.deepEqual([nvec.bearTarget,nvec.baseTarget,nvec.bullTarget,nvec.priceFor15],[68,178,427,88.71]);
 assert.equal(nvec.referencePrice,97.62);
 assert.equal(nvec.referenceDate,"2026-09-10");
 const html=renderThesisReport(nvec);
 assert.match(html,/97,62 USD<\/strong><small>10\/09\/2026/);
 assert.match(html,/redondeados al dólar/);
 for(const rate of ["-6,90","+12,80","+34,30"])assert.ok(html.includes(rate));
 const pltr=theses.records.find(r=>r.ticker==="PLTR");
 assert.deepEqual([pltr.priceDate,pltr.recordedPrice],["2026-10-08",198.78]);
 const pltrHtml=renderThesisReport(pltr,full.get("PLTR"));
 assert.match(pltrHtml,/192,07 USD<\/strong><small>06\/10\/2026/);
 assert.doesNotMatch(pltrHtml,/192,07 USD<\/strong><small>08\/10\/2026/);
});

test("Actuator studies show approximate implied prices in the original currency",()=>{
 const examples=[
  ["NOVT","10/09/2026","USD",[81.72,208.53,374.81],103.69,.005],
  ["6324","11/09/2026","JPY",[1726,6712,16974],3336,.5]
 ];
 for(const [ticker,date,currency,targets,entry,tolerance] of examples){
  const row=theses.records.find(r=>r.ticker===ticker);
  assert.deepEqual([row.bearTarget,row.baseTarget,row.bullTarget],targets);
  [row.bearCagr,row.baseCagr,row.bullCagr].forEach((rate,index)=>{
   assert.ok(Math.abs(row.referencePrice*(1+rate/100)**5-targets[index])<tolerance);
  });
  assert.equal(row.priceFor15,entry);
  const html=renderThesisReport(row);
  assert.ok(html.includes(date));
  assert.ok(html.includes(currency));
  assert.match(html,/Precios implícitos para 2031/);
  assert.match(html,/tasas anuales redondeadas/);
  if(currency==="JPY")assert.doesNotMatch(html,/5\.790,00 JPY| USD/);
 }
});

test("Audited reference dates preserve the original valuation anchors",()=>{
 const expected={
  ADBE:[241.05,"2026-10-08"],CAT:[730.76,"2026-10-16"],META:[724.29,"2026-10-07"],
  MSFT:[526.3,"2026-10-07"],NET:[355.01,"2026-10-06"],SYM:[39.3,"2026-12-04"]
 };
 for(const [ticker,values] of Object.entries(expected)){
  const row=theses.records.find(r=>r.ticker===ticker);
  assert.deepEqual([row.referencePrice,row.referenceDate],values);
 }
 const cloudflare=theses.records.find(r=>r.ticker==="NET");
 assert.equal(cloudflare.priceDate,"2026-10-06");
 assert.match(renderThesisReport(cloudflare),/342,97 USD/);
 const microsoft=theses.records.find(r=>r.ticker==="MSFT");
 assert.match(renderThesisReport(microsoft,full.get("MSFT")),/cierre de mercado de ese día fue 529,76 USD/);
});

test("Cloudflare distinguishes study valuations from prices implied by its five-year returns",()=>{
 const row=theses.records.find(r=>r.ticker==="NET");
 assert.deepEqual([row.bearTarget,row.baseTarget,row.bullTarget],[54.33,173.91,442.41]);
 for(const [target,rate] of [[row.bearTarget,row.bearCagr],[row.baseTarget,row.baseCagr],[row.bullTarget,row.bullCagr]]){
  assert.equal(Number((row.referencePrice*(1+rate/100)**5).toFixed(2)),target);
 }
 const html=renderThesisReport(row);
 assert.match(html,/valoraciones aproximadas por acción de 45 USD .* 140 USD .* 336 USD/);
 assert.match(html,/estimación ponderada inicial fue de unos 170 USD/);
 assert.match(html,/Precios implícitos para 2031/);
 assert.match(html,/173,91 USD/);
});

test("Nautilus shows a numeric central scenario and an approved full report",()=>{
 const record=theses.records.find(row=>row.ticker==="NAUT");
 assert.match(record.thesisStatus,/5\/5 GATES APROBADAS CON RESERVAS/);
 assert.equal(record.bearTarget,0);
 assert.equal(record.baseTarget,0.276);
 assert.equal(record.baseCagr,-35.16);
 assert.equal(record.priceFor15,0.136);
 assert.equal(record.bullTarget,1.022);
 assert.equal(full.get("NAUT").gate_status,"5/5");
 assert.equal(theses.official_documents.records.NAUT.length,68);
 const html=renderThesisReport(record,full.get("NAUT"));
 assert.match(html,/TESIS DE INVERSIÓN · CONTENIDO INTEGRADO/);
 assert.match(html,/P10, P12, P15 y P20 del central son 0,170, 0,156, 0,136 y 0,110 USD/);
 assert.match(html,/<th scope="row">Central<\/th><td>0,28 USD<\/td><td>-35,16 %<\/td>/);
 assert.match(html,/Umbrales de entrada/);
 assert.equal(full.get("NAUT").official_filings.length,3);
 assert.match(html,/<th scope="col">Salida FY2031, USD por acción<\/th>/);
});


test("Shared thesis typography uses full-width justified prose and preserves explicit grids",()=>{
 const css=readFileSync(new URL("../src/thesis-report.css",import.meta.url),"utf8");
 assert.doesNotMatch(css,/max-width:\s*\d+(?:ch|950px)\b/);
 assert.doesNotMatch(css,/\bcolumns:\s*2\b/);
 assert.match(css,/\.thesis-report p,[\s\S]*?max-width:none;text-align:justify;text-align-last:left;hyphens:auto/);
 assert.match(css,/\.thesis-report \.thesis-source-body\{columns:auto;max-width:none;min-width:0\}/);
 assert.match(css,/\.thesis-report-scenario-grid\{display:grid;grid-template-columns:minmax\(0,5fr\) minmax\(0,6fr\)/);
 assert.match(css,/\.thesis-source-risk-cards>:last-child:nth-child\(odd\)\{grid-column:1\/-1\}/);
});


test("NAUT distinguishes instrument development, current analysis services and planned recurring consumables",()=>{
 const record=theses.records.find(row=>row.ticker==="NAUT");
 const report=full.get("NAUT");
 for(const source of [record.businessActivity,report.source_text]){
  assert.match(source,/desarrolla instrumentos y reactivos/);
  assert.match(source,/en fase precomercial, realiza análisis para terceros/);
  assert.match(source,/venta de instrumentos Voyager con ingresos recurrentes/);
 }
 assert.match(record.editorial.business,/Actividad actual:/);
 assert.match(record.editorial.business,/Modelo comercial previsto:/);
 const html=renderThesisReport(record,report);
 assert.match(html,/En la fase precomercial, su primer canal es Early Access/);
 assert.match(html,/Con Voyager, Nautilus aspira a ofrecer el instrumento y los consumibles/);
});


test("NAUT competitive and AI appendix preserves audited cases and reproduces exceptional sensitivity",()=>{
 const record=theses.records.find(row=>row.ticker==="NAUT");
 const report=full.get("NAUT"),html=renderThesisReport(record,report);
 for(const term of ["130 grupos de proteoformas","Quantum-Si","Portal Biotech","Glyphic","SEEDS","Perceptive","LR-21210","5,807","18,16 %","772,471","29,322","Validación económica"])assert.ok(html.includes(term),term);
 assert.equal(record.extraordinaryTarget,5.807);
 assert.equal(record.extraordinaryCagr,18.16);
 const t=(Date.UTC(2031,11,31)-Date.UTC(2026,11,4))/(86400000*365.2425);
 const price=(1093.3436611753787-170.26664641912308)/158.9665319264069;
 assert.equal(Number(price.toFixed(3)),record.extraordinaryTarget);
 assert.equal(Number(((price/record.referencePrice)**(1/t)*100-100).toFixed(2)),record.extraordinaryCagr);
 assert.deepEqual([record.bearTarget,record.baseTarget,record.bullTarget],[0,0.276,1.022]);
 assert.match(report.source_text,/no ha pasado una nueva auditoría independiente/);
});


test("All 30 reports share the verified table document links and parallel categories",async()=>{
 const {verifyOfficialThesisDocuments,publicThesisTableRows}=await import("../src/public-theses.mjs");
 const docs=verifyOfficialThesisDocuments(theses.official_documents,allowed,theses.official_document_types);
 assert.equal(docs.get("RKLB").length,100);
 assert.equal(docs.get("DUOL").length,92);
 const links=html=>[...html.matchAll(/href="(https:\/\/drive\.google\.com\/file\/d\/[^"]+\/view)"/g)].map(x=>x[1]).sort();
 for(const row of theses.records){
  const files=docs.get(row.ticker)||[];
  const html=renderThesisReport(row,full.get(row.ticker),null,null,files);
  const archive=html.slice(html.indexOf('<details class="thesis-report-documents"'),html.indexOf('</details>')+10);
  const table=publicThesisTableRows([{issuer:row,screen:null}],new Map([[row.ticker,row]]),new Map(),null,new Map(),docs);
  assert.deepEqual(links(archive),links(table),row.ticker);
  assert.equal(links(archive).length,files.length+["pdf_drive_id","txt_drive_id","csv_drive_id","zip_drive_id"].reduce((n,key)=>n+files.filter(x=>x[key]).length,0));
  if(files.some(x=>x.format)){
   const formats=["pdf","html","txt","json","csv","zip",undefined];
   const categories=formats.reduce((n,fmt)=>n+new Set(files.filter(f=>f.format===fmt||(["pdf","txt","csv","zip"].includes(fmt)&&f[fmt+"_drive_id"])).map(f=>f.type)).size,0);
   assert.equal((archive.match(/class="thesis-report-document-group"/g)||[]).length,categories);
  }else assert.equal((archive.match(/class="thesis-report-document-group"/g)||[]).length,new Set(files.map(x=>x.type)).size);
  assert.match(archive,/^<details class="thesis-report-documents" id="report-documents">/);
  const cover=html.slice(0,html.indexOf("</header>"));
  assert.match(cover,/class="thesis-report-subhead">Fecha de realización/);
 }
});


test("All complete reports distribute every source line and preserve every original research table in the integrated document",async()=>{
 const {renderCanonicalSource}=await import("../src/thesis-insights.mjs");
 const tableList=html=>[...html.matchAll(/<table(?:\s[^>]*)?>[\s\S]*?<\/table>/g)].map(m=>m[0]);
 const citationText=html=>html.replace(/<a class="thesis-source-citation" href="#[^"]+">(\[[A-Z][A-Z0-9_-]{1,39}\])<\/a>/g,"$1");
 for(const row of theses.records.filter(row=>full.has(row.ticker))){
  const report=full.get(row.ticker),chunks=partitionThesisResearch(report);
  assert.equal(chunks.map(x=>x.text).join("\n"),report.source_text,row.ticker);
  assert.ok(chunks.some(x=>x.section==="management"),row.ticker);
  assert.ok(chunks.some(x=>x.section==="valuation"),row.ticker);
  const html=renderThesisReport(row,report);
  for(const table of tableList(renderCanonicalSource(report.source_text,row)))assert.ok(citationText(html).includes(table),row.ticker+" original table lost: "+table.slice(0,160));
  assert.doesNotMatch(html,/id="report-original"|thesis-report-source-toggle/);
 }
 const row=theses.records.find(r=>r.ticker==="NAUT"),html=renderThesisReport(row,full.get("NAUT"));
 const section=id=>{const start=html.indexOf('id="report-'+id+'">');const end=html.indexOf('<section class="thesis-report-section"',start+1);return html.slice(start,end<0?undefined:end);};
 assert.match(section("business"),/Quantum-Si/);
 assert.match(section("management"),/Perceptive/);
 assert.match(section("valuation"),/5,807/);
 assert.match(section("valuation"),/772,471/);
 assert.match(section("monitoring"),/Validación económica/);
 assert.throws(()=>partitionThesisResearch({...full.get("NAUT"),section_layout:[["business","nonexistent"]]}));
});

test("Adobe critical review separates historical targets from the current decision and links each source",()=>{
 const row=theses.records.find(r=>r.ticker==="ADBE"),report=full.get("ADBE");
 const html=renderThesisReport(row,report);
 const summary=html.slice(html.indexOf('id="report-summary"'),html.indexOf('id="report-business"'));
 assert.match(summary,/Estado de la valoración/);
 assert.match(summary,/Bajo revisión/);
 assert.match(summary,/214,91 USD/);
 assert.doesNotMatch(summary,/Objetivo central · ejercicio 2031|Entrada teórica para 15/);
 assert.match(html,/Escenarios históricos de octubre de 2026/);
 assert.doesNotMatch(html,/Lectura visual de la valoración/);
 const ids=new Set(report.evidence_sources.map(s=>s.id));
 for(const [,id] of report.source_text.matchAll(/\[([A-Z]\d{1,2})\]/g))assert.ok(ids.has(id),"unresolved citation "+id);
 for(const id of ids){
  assert.equal((html.match(new RegExp('id="report-source-'+id+'"','g'))||[]).length,1,id);
  assert.ok(html.includes('href="#report-source-'+id+'"'),"unused source "+id);
 }
 assert.match(html,/href="https:\/\/github.com\/idealab2026\/laboratorio-cuantitativo\/blob\/main\/scripts\/adbe_review_math.py"/);
});

test("Evidence links reject unsafe protocols, private repository paths and duplicate identifiers",()=>{
 const report=full.get("ADBE");
 const document=sources=>({schema:published.schema,reports:[{...report,evidence_sources:sources}]});
 const one=report.evidence_sources[0];
 for(const url of ["javascript:alert(1)","https://evil.example/filing","https://github.com/private-owner/private-research/a","https://user:password@www.sec.gov/a"]){
  assert.throws(()=>verifyFullReports(document([{...one,url}]),allowed));
 }
 assert.throws(()=>verifyFullReports(document([one,one]),allowed));
 assert.throws(()=>verifyFullReports({...document([one]),reports:[{...report,valuation_presentation:"approved_new_target"}]},allowed));
});


test("NAUT summary and final conclusion retain the extraordinary sensitivity after research integration",()=>{
 const row=theses.records.find(r=>r.ticker==="NAUT"),html=renderThesisReport(row,full.get("NAUT"));
 const section=id=>{const start=html.indexOf('id="report-'+id+'">');const end=html.indexOf('<section class="thesis-report-section"',start+1);return html.slice(start,end<0?undefined:end);};
 for(const id of ["summary","conclusion"]){for(const term of ["5,807 USD","+18,16 %","500 MUSD","37,75 %"])assert.ok(section(id).includes(term),id+" missing "+term);}
 for(const term of ["SEEDS","Quantum-Si","Portal Biotech","29,322","2,858 USD","772,471","reórdenes","2028–2029","no previsiones estadísticas"])assert.ok(section("conclusion").includes(term),term);
 assert.deepEqual([row.bearTarget,row.baseTarget,row.bullTarget,row.extraordinaryTarget],[0,0.276,1.022,5.807]);
});


test("HIMS exposes 277 inventory records and the newly grouped source variants",async()=>{
 const {verifyOfficialThesisDocuments,renderThesisDocumentArchive,publicThesisTableRows}=await import("../src/public-theses.mjs");
 const docs=verifyOfficialThesisDocuments(theses.official_documents,allowed,theses.official_document_types);
 const files=docs.get("HIMS");
 assert.equal(files.length,277);
 assert.equal(files.filter(f=>f.format==="html").length,130);
 assert.equal(files.filter(f=>f.format==="pdf").length,69);
 assert.equal(files.filter(f=>f.format==="txt").length,69);
 assert.equal(files.filter(f=>f.format==="json").length,9);
 assert.equal(files.filter(f=>f.pdf_drive_id).length,128);
 assert.equal(files.filter(f=>f.txt_drive_id).length,2);
 assert.equal(files.filter(f=>f.csv_drive_id).length,1);
 assert.equal(files.filter(f=>f.pdf_kind==="extract").length,3);
 assert.equal(files.filter(f=>["annual","quarterly"].includes(f.type)&&f.format==="html"&&f.pdf_drive_id).length,23);
 for(const [type,count] of [["contract",3],["market",10],["peer",8]])assert.equal(files.filter(f=>f.type===type).length,count,type);
 const row=theses.records.find(r=>r.ticker==="HIMS");
 const archive=renderThesisDocumentArchive("HIMS",files);
 const table=publicThesisTableRows([{issuer:row,screen:null}],new Map([["HIMS",row]]),new Map(),null,new Map(),docs);
 const ids=html=>[...html.matchAll(/href="https:\/\/drive\.google\.com\/file\/d\/([^"/]+)\/view"/g)].map(m=>m[1]);
 const allIds=files.flatMap(f=>[f.drive_id,f.pdf_drive_id,f.txt_drive_id,f.csv_drive_id].filter(Boolean));
 assert.equal(allIds.length,408);
 assert.equal(new Set(allIds).size,408);
 assert.match(archive,/<summary>Documentación oficial <small>277 registros documentales<\/small>/);
 assert.match(table,/Ver 277 registros/);
 assert.match(archive,/Los formatos agrupados se muestran bajo el mismo registro/);
 // IDs from the 48 successful archive receipts (including four reading derivatives), including the
 // complete Q2/Q3 PDFs that replace the old consultation PDFs on existing rows.
 const additions=[
  ["12oakWfTLytwzVHOKNyUjFDby763VnO92","contract"],
  ["1h__Wggn6nS0hVs_pPTnEgwOIritTcnpK","contract"],
  ["16rDgty2dNVfsNjVxsRfiUcI61L0rKXIn","quarterly"],
  ["1KZsFLmaJPmmkGK97uA0TnnVtlvmVbN5Q","contract"],
  ["1EBtIoWuaEGWePJO3QEb2xJoSQavp6eZC","quarterly"],
  ["1RU-Q05Iuo87yOp4jysPdHrTEI7Fqykik","market"],
  ["1kMkhDDiiCcotHV8OQOkpE9OKW6-b7PVB","market"],
  ["1zV_pgyOODEoTUvphQTCa0VtXe2YFgc_I","market"],
  ["1OlQGQjmr4fDiwmzV1VO0dyYXTMyMr1WP","market"],
  ["1eOOKWYnu1FSXoUfCpNVE3Qd3oTYJDhIs","peer"],
  ["1dz6JSLvy8FFEaWRsimculRKjohHCtQFw","peer"],
  ["1Sq2brE5dC3VXr9CXxLRN2p68-bdmxEOU","peer"],
  ["1tPqaJODryv21rc7Twiek2GNlxL-P0hbC","peer"],
  ["1ya0USIDplU75ujnYVwzS7UkkhZaHEi31","market"],
  ["11abwI-Y7tqp3SSwhGmKYTgpUyPcc0eFQ","market"],
  ["1zBn76koC64glI75emsPgYU9GTPq--4SV","peer"],
  ["1YnjSHeflNoQsiia5GBV4AZtY8khtHxwM","market"],
  ["1ee1B0wKrz32qE1HvMs4ObeuMHvbb4uiA","peer"],
  ["1Ch8FF5i_C40R0fs2FKRDXUSlQ_DXvM2s","peer"],
  ["1UfhYc51cDx9THG8qEuE3ViktqCkYiC6a","quarterly"],
  ["1iqax6-JtmFsdpgeWWv2cLDLcyq-TS4IA","quarterly"],
  ["1b8soKOUAPTcNmhwuy4JS-Wi-gIY3gMbg","contract"],
  ["17igj5jWde2TEcyCjQO-0_iiMhE1t7mad","contract"],
  ["1XD-llXfum5ItR3eOQJETe4qOKHzh0X1w","contract"],
  ["1uYliIR_Tzb3UzmB5-Eq8YDkD1R_U_Lna", "peer"],
  ["1pbTTpQCdfiyzSo9rIIoU4uLDX22xd0G8", "peer"],
  ["1qCJMmzlTmr03AHOZV3TieOo_2vYZxD6K", "peer"],
  ["1rIMcbiy5B1JAPXsA37eNwZ3Bd_UfBdZ0", "peer"],
  ["1wAcL1HbhyybSU_ujl-1RFp8KbS78Vfo6", "peer"],
  ["1sdgMelIj2hk5aVJGTlrQ1vVBXBNymwM2", "peer"],
  ["1c_HJVZucUb29nJilpO2oV_5lKjeZqdsN", "peer"],
  ["1QZ9Ma8XDkH2vTe1E8q12Z2b59gHpUJ3A", "peer"],
  ["1VxhjcUmOQXj-nrllLcxoGBFM5g_QkXR0", "market"],
  ["1G6NkDADk1PjHk0gvOIXwc-zwYTI2wWRT", "market"],
  ["17TDxSEVE00SoYEGS39P83156qGqHwGLV", "market"],
  ["1J1c9VHcgW4Zbj9_R4-w66xn98ER91Q7_", "market"],
  ["1psVHYXGg4XRZqp8MHlRCcC8bI8AaE8GK", "other"],
  ["1fc6J-VCmIOK0qWfdMkSFSiFCQrMmCnyt", "other"],
  ["1ObV-gODg3IK5eqrpDKmPMozK5I81BMd-", "other"],
  ["1BVK24XaTa2HVyV552G7OGmwnqOhwgZTU","other"],
  ["1_rerA0Plq3pKH4ofYiXJ8V12X7jt7qQU","other"],
  ["1iAYDJJ5ETwBpDf29ntGTnykOjeKS2aW8","other"],
  ["1s3SeNEEwSdxgUuMq_uknTVnebie96-Ed","other"],
  ["1K5DjdR4OyYXZGuYBehXjbfbfwjOYNudH","other"],
  ["1ZSRrqcbVHVazZpEEduN0U7OhucdISiQo","other"],
  ["1Xs0cy4K1FtbwcBG9oAb7qJuSfsEBo1Jf","other"],
  ["1W55OyaWusn1U_RtgrfK0mGKj35oygWvU","other"],
  ["13NKeT-gjrVIoUuzd5p_lWumWgOxkGxk2","other"]
 ];
 assert.equal(additions.length,48);
 for(const [id,type] of additions){
  const owners=files.filter(f=>[f.drive_id,f.pdf_drive_id,f.txt_drive_id,f.csv_drive_id].includes(id));
  assert.equal(owners.length,1,id+" must belong to one inventory record");
  assert.equal(owners[0].type,type,id);
 }
 for(const html of [archive,table]){
  assert.deepEqual(ids(html).sort(),[...allIds].sort());
  for(const label of ["PDF · lectura","HTML · originales","JSON ·","CSV ·","Contratos y anexos","Mercado y cotización","Comparables"])assert.ok(html.includes(label),label);
  assert.match(html,/extracto/i);
 }
 assert.match(archive,/2 HTML sin PDF validado/);
 const expectedVariants=[
  ["12oakWfTLytwzVHOKNyUjFDby763VnO92",{pdf_drive_id:"17igj5jWde2TEcyCjQO-0_iiMhE1t7mad",pdf_kind:"extract"}],
  ["1h__Wggn6nS0hVs_pPTnEgwOIritTcnpK",{pdf_drive_id:"1XD-llXfum5ItR3eOQJETe4qOKHzh0X1w",pdf_kind:"extract"}],
  ["1KZsFLmaJPmmkGK97uA0TnnVtlvmVbN5Q",{pdf_drive_id:"1b8soKOUAPTcNmhwuy4JS-Wi-gIY3gMbg",pdf_kind:"extract"}],
  ["1V5Xx60hT4E12OomYsmiB3wyJx2BUcL8A",{pdf_drive_id:"1UfhYc51cDx9THG8qEuE3ViktqCkYiC6a",txt_drive_id:"1EBtIoWuaEGWePJO3QEb2xJoSQavp6eZC"}],
  ["13rJKYcQQu3CeDLudx_yL2Y7aAsp9z_Xq",{pdf_drive_id:"1iqax6-JtmFsdpgeWWv2cLDLcyq-TS4IA",txt_drive_id:"16rDgty2dNVfsNjVxsRfiUcI61L0rKXIn"}],
  ["1eOOKWYnu1FSXoUfCpNVE3Qd3oTYJDhIs",{pdf_drive_id:"1Ch8FF5i_C40R0fs2FKRDXUSlQ_DXvM2s"}],
  ["1dz6JSLvy8FFEaWRsimculRKjohHCtQFw",{pdf_drive_id:"1ee1B0wKrz32qE1HvMs4ObeuMHvbb4uiA"}],
  ["1Sq2brE5dC3VXr9CXxLRN2p68-bdmxEOU",{pdf_drive_id:"1zBn76koC64glI75emsPgYU9GTPq--4SV"}],
  ["1RU-Q05Iuo87yOp4jysPdHrTEI7Fqykik",{csv_drive_id:"1YnjSHeflNoQsiia5GBV4AZtY8khtHxwM"}]
 ];
 for(const [primary,variants] of expectedVariants){
  const source=files.find(f=>f.drive_id===primary);
  assert.ok(source,primary);
  for(const [key,value] of Object.entries(variants)){
   assert.equal(source[key],value,primary+" "+key);
   if(key.endsWith("_drive_id"))assert.ok(!files.some(f=>f.drive_id===value),value+" must remain a variant");
  }
 }
 const invalid=structuredClone(theses.official_documents);const entry=invalid.records.HIMS.find(f=>f.pdf_drive_id);
 entry.pdf_drive_id=entry.drive_id;
 assert.throws(()=>verifyOfficialThesisDocuments(invalid,allowed,theses.official_document_types));
});

test("Official source schema accepts native formats and binds TXT, CSV and extracted PDF variants to their source",async()=>{
 const {verifyOfficialThesisDocuments,renderThesisDocumentArchive}=await import("../src/public-theses.mjs");
 const id=n=>"source_"+String(n).padStart(24,"0");
 const records=[
  {title:"Quarterly filing",drive_id:id(1),format:"html",pdf_drive_id:id(6),txt_drive_id:id(7),pdf_kind:"extract"},
  {title:"Historical market data",drive_id:id(2),format:"json",csv_drive_id:id(8)},
  {title:"Official PDF",drive_id:id(3),format:"pdf"},
  {title:"Official submission",drive_id:id(4),format:"txt"},
  {title:"Official table",drive_id:id(5),format:"csv"}
 ];
 const doc={as_of:"2026-12-07",records:{HIMS:records}};
 const verified=verifyOfficialThesisDocuments(doc,new Set(["HIMS"])).get("HIMS");
 assert.equal(verified.length,5);
 assert.deepEqual(verified.map(f=>f.format),["html","json","pdf","txt","csv"]);
 assert.equal(verified[0].txt_drive_id,id(7));
 assert.equal(verified[0].pdf_kind,"extract");
 assert.equal(verified[1].csv_drive_id,id(8));
 const html=renderThesisDocumentArchive("HIMS",verified);
 const links=[...html.matchAll(/href="https:\/\/drive\.google\.com\/file\/d\/([^"/]+)\/view"/g)].map(m=>m[1]);
 assert.deepEqual(links.sort(),Array.from({length:8},(_,i)=>id(i+1)).sort());
 assert.match(html,/<small>5 registros documentales<\/small>/);
 assert.match(html,/extracto/i);
});

test("Official source schema rejects incompatible variants, unsafe IDs and duplicated representations",async()=>{
 const {verifyOfficialThesisDocuments}=await import("../src/public-theses.mjs");
 const id=n=>"source_"+String(n).padStart(24,"0");
 const check=files=>verifyOfficialThesisDocuments({as_of:"2026-12-07",records:{HIMS:files}},new Set(["HIMS"]));
 for(const [key,format] of [["pdf_drive_id","html"],["txt_drive_id","html"],["csv_drive_id","json"],["zip_drive_id","html"]]){
  const source={title:"Official source",drive_id:id(1),format,[key]:id(2)};
  assert.doesNotThrow(()=>check([source]),key);
  for(const wrong of [undefined,"pdf","html","txt","json","csv","zip"].filter(f=>f!==format)){
   const invalid={...source};if(wrong===undefined)delete invalid.format;else invalid.format=wrong;
   assert.throws(()=>check([invalid]),key+" on "+wrong);
  }
  for(const badId of [null,"","https://drive.google.com/file/d/"+id(2),id(2)+"?resourcekey=unexpected","A".repeat(101)]){
   assert.throws(()=>check([{...source,[key]:badId}]),key+" invalid ID");
  }
  assert.throws(()=>check([{...source,[key]:source.drive_id}]),key+" repeats primary");
  assert.throws(()=>check([source,{...source,drive_id:id(3)}]),key+" shared by two sources");
  assert.throws(()=>check([source,{title:"Separate source",drive_id:id(2),format}]),key+" also listed as primary");
 }
 assert.throws(()=>check([{title:"Source",drive_id:id(1),format:"html",pdf_drive_id:id(2),txt_drive_id:id(2)}]),"PDF and TXT share an ID");
 for(const source of [
  {title:"Source",drive_id:id(1),format:"html",pdf_kind:"extract"},
  {title:"Source",drive_id:id(1),format:"html",pdf_drive_id:id(2),pdf_kind:"full"},
  {title:"Source",drive_id:id(1),format:"html",pdf_drive_id:id(2),pdf_kind:null},
  {title:"Source",drive_id:id(1),format:"xml"},
  {title:"Source",drive_id:id(1),format:"json",url:"https://example.org/unreviewed"}
 ])assert.throws(()=>check([source]));
});

test("Official source inventory admits 500 records per issuer and rejects 501",async()=>{
 const {verifyOfficialThesisDocuments}=await import("../src/public-theses.mjs");
 const files=Array.from({length:501},(_,i)=>({title:"Official source "+i,drive_id:"source_"+String(i).padStart(24,"0"),format:"pdf"}));
 const check=entries=>verifyOfficialThesisDocuments({as_of:"2026-12-07",records:{HIMS:entries}},new Set(["HIMS"]));
 assert.equal(check(files.slice(0,500)).get("HIMS").length,500);
 assert.throws(()=>check(files),/inventario documental/);
});



test("HIMS QA12 owner approval is visibly distinguished from complete independent certification",()=>{
 const report=full.get("HIMS"),record=theses.records.find(r=>r.ticker==="HIMS");
 assert.equal(report.research_standard.status,"owner_authorized_uncertified");
 assert.match(record.thesisStatus,/CERTIFICACIÓN PENDIENTE/);
 const html=renderThesisReport(record,report);
 assert.match(html,/Publicación autorizada por el revisor humano propietario/);
 assert.match(html,/registro formal de operandos pendientes/);
 assert.match(html,/HIMS-approval\.json/);
});


test("HIMS publishes one current investment report with editorial history only at the end",()=>{
 const report=full.get("HIMS"),record=theses.records.find(r=>r.ticker==="HIMS");
 const html=renderThesisReport(record,report);
 const history=html.indexOf("<h3>Historial de actualizaciones</h3>");
 assert.ok(history>html.indexOf('id="report-conclusion"'));
 assert.equal(html.match(/<h3>Historial de actualizaciones<\/h3>/g)?.length,1);
 assert.match(html,/Cumplimiento histórico del guidance de EBITDA ajustado/);
 assert.doesNotMatch(html,/Tabla del informe original|Ficha de parámetros del informe original|tabla del documento original|El informe conserva el contraste sin cobertura frente al anterior resultado|Se mantiene la valoración QA11/);
 assert.doesNotMatch(html.slice(0,history),/El corte documental original|bajista revisado|estrés legado de QA10|texto anterior decía/);
 assert.match(html,/certificación íntegra del estándar de las cinco puertas y registro formal de operandos pendientes/i);
 assert.match(html,/Historial de actualizaciones[\s\S]*escenario bajista de continuidad condicionada/);
 assert.match(report.source_text,/La tabla recupera el contraste empírico del historial/);
 assert.match(report.source_text,/La revisión del 8 de diciembre reconstruye el bajista/);
});


test("Metodología displays the canonical common thesis framework and ordered chart catalogue",async()=>{
 const {THESIS_FRAMEWORK,THESIS_SECTIONS,LEGACY_THESIS_SECTIONS,renderThesisFramework}=await import("../src/thesis-report.mjs");
 const html=renderThesisFramework();
 assert.match(html,/Marco común de las tesis/);
 assert.match(html,/id="thesis-editorial-standard".+Portada ejecutiva.+logotipo de IDEA LAB en la cabecera.+cuatro marcas de agua.+@IdeaLabES.+en el pie.+Cada gráfica/);
 assert.equal(THESIS_SECTIONS,THESIS_FRAMEWORK.sections);
 assert.deepEqual([...html.matchAll(/data-framework-section="([^"]+)"/g)].map(m=>m[1]),THESIS_SECTIONS.map(s=>s[0]));
 assert.deepEqual([...html.matchAll(/data-framework-chart="([^"]+)"/g)].map(m=>m[1]),THESIS_FRAMEWORK.charts.map(c=>c[0]));
 assert.equal(new Set(THESIS_FRAMEWORK.charts.map(c=>c[0])).size,THESIS_FRAMEWORK.charts.length);
 assert.ok(THESIS_FRAMEWORK.charts.every(c=>THESIS_SECTIONS.some(s=>s[0]===c[1])));
 assert.match(html,/Historial de actualizaciones/);
 assert.equal(THESIS_SECTIONS.length,13);
 assert.equal(THESIS_FRAMEWORK.charts.length,48);
 assert.equal(THESIS_FRAMEWORK.tables.length,154);
 assert.deepEqual([...html.matchAll(/data-framework-table="([^"]+)"/g)].map(m=>m[1]),THESIS_FRAMEWORK.tables.map(t=>t[0]));
 assert.equal(THESIS_FRAMEWORK.subsections.business[0],"Diagrama Sankey del modelo de negocio");
 assert.equal(THESIS_FRAMEWORK.subsections.business.filter(s=>s.startsWith("Canvas — ")).length,9);
 assert.ok(["business_sankey","income_sankey","business_canvas","pestel","porter","vrio","swot","came","moat_map","relative_total_return","rolling_alpha_beta"].every(id=>THESIS_FRAMEWORK.charts.some(c=>c[0]===id)));
 const expectedLocations=[
  ["tables","direction_verdict","management",6],
  ["tables","direction_effect","valuation",1],
  ["charts","direction_path","valuation",1],
  ["tables","official_exit","valuation",5],
  ["tables","price_reconciliation","valuation",5],
  ["charts","business_sankey","business",1],
  ["charts","income_sankey","financial",1],
  ["tables","moat_evidence","internal",5],
  ["charts","moat_map","internal",5],
  ["tables","management_individual","management",1],
  ["tables","management_peers","management",2],
  ["charts","sales_price_indexed","valuation",4],
  ["charts","sales_multiple_overlay","valuation",4],
  ["tables","sales_market_history","valuation",4],
  ["tables","alpha_history","valuation",11],
  ["tables","alpha_thesis","valuation",12]
 ];
 for(const [kind,id,section,n] of expectedLocations){
  const item=THESIS_FRAMEWORK[kind].find(t=>t[0]===id);
  assert.deepEqual([item[1],item[3]],[section,THESIS_FRAMEWORK.subsections[section][n-1]],id);
  const marker='data-framework-subsection="'+section+'-'+n+'"';
  const at=html.indexOf(marker);
  const next=html.indexOf("data-framework-subsection=",at+marker.length);
  assert.ok(at>=0);
  assert.ok(html.slice(at,next<0?undefined:next).includes('data-framework-'+(kind==="tables"?"table":"chart")+'="'+id+'"'),id);
 }
 assert.match(html,/2\.1\. Diagrama Sankey del modelo de negocio/);
 assert.match(html,/5\.1\. Diagrama Sankey de la cuenta de resultados/);
 assert.match(html,/6\.2\. Comparación de equipos directivos con competidores/);
 assert.match(html,/autorización expresa/);
 const source=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 assert.match(source,/renderThesisFramework\(\)\+/);
 for(const row of theses.records){
  const report=renderThesisReport(row,full.get(row.ticker));
  assert.deepEqual([...report.matchAll(/<section class="thesis-report-section" id="report-([^"]+)"><h2>([^<]+)<\/h2>/g)].map(m=>[m[1],m[2]]),THESIS_SECTIONS.map(([id,title],i)=>[id,(i+1)+". "+title]),row.ticker);
 }
});


test("A migrated thesis renders the 13 current chapters and explicit subsections without touching legacy data",async()=>{
 const {THESIS_FRAMEWORK,THESIS_SECTIONS}=await import("../src/thesis-report.mjs");
 const record=theses.records.find(row=>row.ticker==="HIMS");
 const source=THESIS_SECTIONS.map(([id,title])=>title+"\n\n"+THESIS_FRAMEWORK.subsections[id].map(s=>"### "+s+"\nContenido de prueba, sin afirmaciones económicas.\n").join("\n")).join("\n\n");
 const migrated={ticker:"HIMS",publication_gate:"approved",source_text:source,framework_version:THESIS_FRAMEWORK.version,section_layout:THESIS_SECTIONS.slice(1)};
 const html=renderThesisReport(record,migrated);
 assert.deepEqual([...html.matchAll(/<section class="thesis-report-section" id="report-([^"]+)"><h2>([^<]+)<\/h2>/g)].map(m=>[m[1],m[2]]),THESIS_SECTIONS);
 for(const label of ["Diagrama Sankey del modelo de negocio","Análisis VRIO","Matriz DAFO","Historial de actualizaciones"]){
  assert.ok(html.includes('<h3 class="thesis-source-subheading">'+label+'</h3>'),label);
 }
 assert.throws(()=>renderThesisReport(record,{...migrated,framework_version:"unknown"}),/Versión de marco/);
 const historical=renderThesisReport(record,{...migrated,framework_version:"2026-12-08.3"});
 assert.deepEqual([...historical.matchAll(/<section class="thesis-report-section" id="report-([^"]+)"><h2>([^<]+)<\/h2>/g)].map(m=>[m[1],m[2]]),THESIS_SECTIONS);
 assert.ok(!html.includes("6–7 de diciembre de 2026."),"do not append the old HIMS history to a migrated source");
});

test("The current thesis template preserves source labels, equation notation and wide table data in print",async()=>{
 const {THESIS_FRAMEWORK,THESIS_SECTIONS}=await import("../src/thesis-report.mjs");
 const record=theses.records.find(row=>row.ticker==="HIMS");
 const details=[
  "#### Contraste de valoración",
  "Texto de **prueba** para comprobar la jerarquía y las referencias.",
  "Fuentes — [Estados financieros][ESTADOS]",
  "```calculo",
  "EV_{2031} = −162,712345678 MUSD / (1 + WACC)^{6} [ESTADOS]",
  "```",
  "Tabla — Flujo de caja en millones de USD",
  "| Ejercicio | Ventas | EBIT | NOPAT | CapEx | ΔWC | NFCF | Notas |",
  "| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
  ...Array.from({length:34},(_,i)=>'| Fila '+(i+1)+' | 2.341,456789 | −12,35 | N/D | 100,02 | 20 | 170,54 | Caja \\| deuda |'),
 ].join("\n\n").replace(/\n\n(?=\|)/g,"\n");
 const source=THESIS_SECTIONS.map(([id,title])=>title+"\n\n"+THESIS_FRAMEWORK.subsections[id].map((s,i)=>
  "### "+s+"\n\n"+(id==="calculations"&&i===0?details:"Contenido de prueba sin afirmaciones económicas.")
 ).join("\n\n")).join("\n\n");
 const report={ticker:"HIMS",publication_gate:"approved",source_text:source,framework_version:THESIS_FRAMEWORK.version,
  section_layout:THESIS_SECTIONS.slice(1),evidence_sources:[
   {id:"ESTADOS",title:"Estados financieros",url:"https://www.sec.gov/",locator:"Presentación de prueba"},
  ]};
 const html=renderThesisReport(record,report);
 assert.match(html,/data-thesis-framework="2026-12-15.1" lang="es"/);
 assert.ok(html.includes('<h4 class="thesis-source-subheading">Contraste de valoración</h4>'));
 assert.ok(html.includes('<p class="thesis-source-links"><a class="thesis-source-citation" href="#report-source-ESTADOS">Estados financieros [ESTADOS]</a>'));
 assert.ok(html.includes('<ul class="thesis-equations"><li>EV<sub>2031</sub> = <span class="thesis-source-number">−162,712345678 MUSD</span>'));
 assert.ok(html.includes('<sup>6</sup> <a class="thesis-source-citation" href="#report-source-ESTADOS">[ESTADOS]</a>'));
 assert.equal((html.match(/<th scope="row">Fila 34<\/th>/g)||[]).length,3);
 assert.equal((html.match(/<td>Caja \| deuda<\/td>/g)||[]).length,68);
 assert.equal((html.match(/class="thesis-table-print-title"/g)||[]).length,3);
 assert.ok(!html.includes("<td>---:"));
});

test("The current thesis template typesets LaTeX in prose, calculation blocks and table cells",async()=>{
 const {renderCanonicalSource}=await import("../src/thesis-insights.mjs");
 const fence=String.fromCharCode(96).repeat(3);
 const source=[
  String.raw`La \( \frac{2}{3} \) del total se considera **\(g=2\%\)**.`,
  fence+"latex",
  String.raw`\sigma_{\text{muestral}}=\sqrt{\frac{\sum (M-\mu)^2}{n-1}}=4{,}288228`,
  String.raw`\text{amortización de prueba} + x^{2}=15`,
  fence,
  "Tabla — Fracciones en tablas","| Ejercicio | Dato |","| --- | --- |",
  String.raw`| 2031 | \(\frac{326{,}18}{2}=163{,}09\) |`,
 ].join("\n");
 const html=renderCanonicalSource(source,{ticker:"HIMS"},{editorial:true});
 assert.equal((html.match(/<math\b/g)||[]).length,5);
 assert.equal((html.match(/<annotation encoding="application\/x-tex">/g)||[]).length,5);
 assert.ok(html.includes("<msqrt><mfrac>"));
 assert.ok(html.includes("<mtext>amortización"));
 assert.match(html,/<td>.*<mfrac>/);
 assert.throws(()=>renderCanonicalSource(fence+"latex\n\\frac{2}{3}",{ticker:"HIMS"},{editorial:true}),/Falta el cierre/);
});

test("HIMS and the current framework use the same local spacing adjustment", async () => {
 const {fitTechnicalProse} = await import("../src/thesis-report.mjs");
 const edition=readFileSync(new URL("../research/hims/framework-2026-12-08.3/edition/index.html",import.meta.url),"utf8");
 assert.ok(edition.includes(fitTechnicalProse.toString()));
});

test("Valuation map binds every heading, and changing the required return only changes entry",()=>{
 const all=Object.values(THESIS_DOWNLOADS).flatMap(r=>Object.values(r));
 assert.equal(new Set(all.map(f=>f.id)).size,all.length);
 assert.equal(Object.keys(THESIS_IMPACT).length,99);
 const framework=renderThesisFramework();
 assert.equal((framework.match(/class="framework-impact"/g)||[]).length,99);
 const formulas=framework.split('<dl class="valuation-math">')[1].split('</dl>')[0];
 assert.equal((formulas.match(/<math[ >]/g)||[]).length,13);
 assert.match(framework,/<div class="ta-math">.*<math[ >]/s);
 const x=valuationExample(), high=valuationExample(0,undefined,20);
 assert.ok(Math.abs(x.exit-32.01323734050795)<1e-8);
 assert.ok(Math.abs(x.entry-15.754152098461994)<1e-8);
 assert.ok(high.entry<x.entry&&high.exit===x.exit&&high.cagr===x.cagr);
 assert.ok(valuationExample(-10).exit<x.exit);
});

test("Five-period worksheet comparison uses the thesis price and leaves dated returns intact",()=>{
 const markup=renderThesisFramework();
 for(const label of ["CAGR a 5 años · K39","CAGR por fechas","7.TIKR_IS, celda E67","F32 y K32","F39 y K39","K31 a K35"]) assert.ok(markup.includes(label),label);
 for(const delta of [-20,0,20]){
  const m=valuationExample(delta);
  assert.ok(Math.abs((m.exit/14.87)**(1/5)-1-m.cagr5/100)<1e-12);
  assert.ok(Math.abs((m.exit/14.87)**(365.25/1853)-1-m.cagr/100)<1e-12);
  assert.equal(valuationExample(delta,undefined,10).cagr5,m.cagr5);
 }
 assert.ok(Math.abs(valuationExample().cagr5-16.574543963001155)<1e-9);
});

test("HIMS · enlaces de origen por identidad, sin reactivar las copias históricas de Drive",async()=>{
 const {verifyOfficialThesisDocuments,publicThesisTableRows}=await import("../src/public-theses.mjs");
 const {himsWebArchive,himsDestinations}=await import("../scripts/hims_sources.mjs");
 const docs=verifyOfficialThesisDocuments(theses.official_documents,allowed,theses.official_document_types);
 const files=docs.get("HIMS"),html=himsWebArchive(files);
 const urls=JSON.parse(readFileSync(new URL("../scripts/hims_originals.json",import.meta.url),"utf8"));
 const destinations=himsDestinations([...files].reverse());
 assert.equal(destinations.length,277);
 assert.equal((html.match(/<li>/g)||[]).length,files.length);
 assert.equal(new Set(destinations.map(r=>r.href)).size,files.length);
 assert.equal(destinations.filter(r=>r.submission).length,2);
 assert.equal(destinations.filter(r=>r.group==="presentation"&&r.kind==="PDF").length,22);
 assert.equal(destinations.filter(r=>r.group==="earnings"&&r.kind==="PDF").length,17);
 const calls=destinations.filter(r=>r.group==="transcript");
 assert.equal(calls.length,24);
 assert.ok(calls.every(r=>r.kind==="PDF"&&html.includes('href="'+r.href+'"')));
 const name="FY2026 Q3 EARNINGS CALL TRANSCRIPT";
 const official="https://s27.q4cdn.com/787306631/files/doc_financials/2026/q3/2026_Q3_Earnings_Transcript-docx.pdf";
 assert.equal(calls.find(r=>r.title===name).href,official);
 assert.equal(html.split('href="'+official+'"').length-1,2);
 assert.doesNotMatch(html,/drive\.google\.com|1FhC1saHu-GwboAKWsPvXvhOfmZCEUbDc/);
 assert.match(html,/Fuentes de la valoración[\s\S]+Archivo por tipo de documento[\s\S]+id="hims-transcript"/);
 for(const bad of ["https://drive.google.com/path","https://www.sec.gov.example.org/x","https://s27.q4cdn.com/787306631/foo.html",calls[1].href]){
  assert.throws(()=>himsDestinations(files,{...urls,[name]:bad}));
 }
 const missing={...urls};delete missing[name];
 assert.throws(()=>himsDestinations(files,missing));
 const record=new Map(theses.records.map(r=>[r.ticker,r]));
 for(const [ticker,issuer] of record){
  const args=[[{issuer,screen:null}],record,new Map(),null,new Map(),docs];
  const table=publicThesisTableRows(...args,{standaloneArchives:true});
  if(ticker==="HIMS"){
   assert.match(table,/reports\/HIMS\/index.html#report-documents/);
   assert.doesNotMatch(table,/1FhC1saHu-GwboAKWsPvXvhOfmZCEUbDc/);
  }else if(ticker==="MSFT"||ticker==="META"){
   assert.ok(table.includes("reports/"+ticker+"/index.html#report-documents"));
   assert.doesNotMatch(table,/thesis-document-list/);
  }else assert.equal(table,publicThesisTableRows(...args),ticker);
 }
});


test("The documentary shell is independent of approved research and covers all canonical epigraphs",async()=>{
 const {THESIS_FRAMEWORK}=await import("../src/thesis-report.mjs");
 const {MARKET_94_OUTLINE}=await import("../src/thesis-reader.mjs");
 for(const ticker of ["DUOL","RKLB"]){
  const r=theses.records.find(x=>x.ticker===ticker),html=renderThesisReport(r,null);
  assert.match(html,/data-thesis-skeleton=/);assert.doesNotMatch(html,/data-thesis-framework=/);
  assert.equal((html.match(/data-canonical-epigraph="/g)||[]).length,99);
  assert.ok(html.includes(r.businessActivity));assert.ok(html.includes(r.thesisStatus));
  for(const [i,title] of MARKET_94_OUTLINE.entries())assert.ok(html.includes("9.4."+(i+1)+". "+title));
  assert.doesNotMatch(html,/id="cash-94"/);
 }
 assert.equal(Object.values(THESIS_FRAMEWORK.subsections).flat().length,99);
});
test("9.4 reading facts reconcile to the unchanged HIMS model and the historical financial proxy",async()=>{
 const {market94Facts,market94Group,MARKET_94_OUTLINE}=await import("../src/thesis-reader.mjs");
 const {series94,next94}=await import("../src/thesis-cash.mjs");
 const {actual943}=await import("../src/thesis-economics.mjs");
 const d=series94.HIMS,b=next94(d).paths[1],f=market94Facts(d,b,actual943.kpis);
 const close=(a,z)=>assert.ok(Math.abs(a-z)<1e-8);
 close(f.multiple,b.multiple);close(f.ev,f.multiple*f.flow);close(f.proxyEVSales,(b.price*b.shares+f.debt-f.cash)/b.sales);
 close(f.gap,f.sales-f.price);close(f.exit,b.price);assert.ok(f.cashNorm<0);
 assert.equal(MARKET_94_OUTLINE.length,7);
 assert.equal(market94Group("chart-sales_price_indexed","",3,true),0);
 assert.equal(market94Group("sales_cash_ltm","",0),1);
 assert.equal(market94Group("cash_multiple_ltm","",0),2);
 assert.equal(market94Group("peer_context","",5),3);
 assert.equal(market94Group("","G03 · Elección del múltiplo",3),5);
 assert.equal(market94Group("cash_exit_sensitivity","",5),6);
});


test("Web-only progressive thesis populates canonical epigraphs without valuation or final artifacts",()=>{
 const doc=JSON.parse(readFileSync(new URL("../data/provisional-thesis-reports.json",import.meta.url),"utf8"));
 const progress=verifyProvisionalReports(doc,theses.records,full).get("RKLB");
 assert.equal(progress.format,"epigraph_progress_v1");assert.equal(progress.gate_status,"4/5");
 const row=theses.records.find(r=>r.ticker==="RKLB");
 const markup=renderThesisReport(row,progress);
 assert.match(markup,/TESIS EN CONSTRUCCIÓN/);
 assert.equal((markup.match(/data-canonical-epigraph="/g)||[]).length,99);
 assert.ok(progress.epigraphs.length>=50);
 for(const e of progress.epigraphs.filter(e=>e.id.split(".").length===2))
  assert.ok(markup.includes('data-epigraph-progress="'+e.status+'"><h3 id="sub-'+e.id.replaceAll(".","-")+'"'),e.id);
 assert.doesNotMatch(markup,/data-private-file=|thesis-scenarios-chart|Umbrales de entrada/);
 assert.throws(()=>renderThesisReport(row,progress,null,null,[],true));
 const clone=()=>structuredClone(doc),reject=d=>assert.throws(()=>verifyProvisionalReports(d,theses.records,full));
 let bad=clone();bad.reports.find(r=>r.ticker==="RKLB").evidence_sources[0].url="https://drive.google.com/private";reject(bad);
 bad=clone();bad.reports.find(r=>r.ticker==="RKLB").epigraphs[0].id="99.99";reject(bad);
 bad=clone();let rec=bad.reports.find(r=>r.ticker==="RKLB");rec.epigraphs.push(rec.epigraphs[0]);reject(bad);
 bad=clone();bad.reports.find(r=>r.ticker==="RKLB").epigraphs[0].refs=["MISSING"];reject(bad);
 assert.throws(()=>verifyProvisionalReports(doc,theses.records.map(r=>r.ticker==="RKLB"?{...r,baseTarget:100}:r),full));
});

test("RKLB · la edición progresiva reconcilia ingresos, resultado, series y adjudicaciones",()=>{
 const doc=JSON.parse(readFileSync(new URL("../data/provisional-thesis-reports.json",import.meta.url),"utf8"));
 const progress=verifyProvisionalReports(doc,theses.records,full).get("RKLB");
 const row=theses.records.find(r=>r.ticker==="RKLB");
 const render=r=>renderThesisReport(row,r),markup=render(progress);
 const get=(r,id)=>r.epigraphs.find(e=>e.id===id);
 const num=x=>Number(x.replace("−","-").replace(",","."));
 const charts=["business_sankey","income_sankey","industry_trend","market_share"];
 for(const id of charts){
  const tag='data-rklb-figure="'+id+'"';
  assert.equal(markup.split(tag).length,2,id);
  const svg=markup.split(tag)[1].split("</svg>")[0];
  assert.ok(svg.includes("@IdeaLabES"));
  assert.doesNotMatch(svg,/NaN|Infinity|undefined|<script/);
 }
 for(const [id,index,chart] of [["2.1",2,charts[0]],["5.1",5,charts[1]],["3.15",1,charts[3]]]){
  const altered=structuredClone(progress);
  get(altered,id).tables[0].rows[index][id==="2.1"?2:id==="3.15"?4:1]="0,001";
  const updated=render(altered);
  assert.ok(!updated.includes('data-rklb-figure="'+chart+'"'));
  assert.ok(updated.includes(get(altered,id).tables[0].title));
 }
 const result=get(progress,"5.1").tables[1].rows;
 for(const [,fy,y,base,ltm] of result)assert.ok(Math.abs(num(fy)+num(y)-num(base)-num(ltm))<1e-6);
 const cash=get(progress,"5.4").tables[1].rows,seg=get(progress,"2.4").tables[2].rows,pl=get(progress,"5.2").tables[1].rows;
 assert.equal(cash.length,8);
 cash.forEach(([q,,,cfo,invest,fcf],i)=>{
  assert.equal(q,pl[i][0]);
  assert.equal(q,seg[i][0]);
  assert.ok(Math.abs(num(cfo)-num(invest)-num(fcf))<1e-6);
  assert.ok(Math.abs(num(seg[i][1])+num(seg[i][3])-num(pl[i][1]))<1e-6);
  assert.ok(Math.abs(num(seg[i][6])+num(seg[i][7])-num(pl[i][1]))<1e-6);
 });
 const [,operating,capital,prices,values]=get(progress,"3.14").tables;
 assert.equal(operating.rows.length,6);
 for(const [i,[id,,last,sales,,,,cfo,invest,fcf]] of operating.rows.entries()){
  const [issuer,n1,v1,,n2,v2,,px,fx]=prices.rows[i], [group,,fy,ltm,shares,market,debt,ev,,multiple]=values.rows[i];
  assert.equal(id,issuer); assert.equal(id,group);assert.equal(id,capital.rows[i][0]);
  for(const [n,v] of [[n1,v1],[n2,v2]])assert.equal(Math.round(num(v)/num(n)*100),Math.round(num(px)*100));
  assert.ok(Math.abs(num(cfo)-num(invest)-num(fcf))<1e-6);
  assert.ok(Math.abs(num(fy)+num(sales)-num(last)-num(ltm))<1e-6);
  assert.ok(Math.abs(num(px)*num(fx)*num(shares)-num(market))<0.00051);
  assert.ok(Math.abs(num(market)+num(debt)-num(ev))<1e-6);
  assert.ok(Math.abs(num(ev)/num(ltm)-num(multiple.slice(0,-1)))<0.00501);
 }
});

test("RKLB · el expediente cualitativo respeta la estructura y mantiene separada la decisión del revisor",()=>{
 const doc=JSON.parse(readFileSync(new URL("../data/provisional-thesis-reports.json",import.meta.url),"utf8"));
 const progress=verifyProvisionalReports(doc,theses.records,full).get("RKLB"),row=theses.records.find(r=>r.ticker==="RKLB");
 const get=id=>progress.epigraphs.find(e=>e.id===id);
 const html=renderThesisReport(row,progress);
 const protocol=readFileSync(new URL("../docs/THESIS_RESEARCH_PROTOCOL.md",import.meta.url),"utf8");
 const assigned=new Set(protocol.split("\n").filter(l=>/^\| \*\*G02\.0[1-8]\*\*/.test(l))
  .flatMap(l=>l.split("|")[2].split(",").map(n=>n.trim())));
 assert.equal([...assigned].filter(id=>id.split(".").length===2).length,75);
 for(const id of assigned){
  const e=get(id);
  assert.equal(e?.status,"developed",id);
  assert.ok(html.includes('id="sub-'+id.replaceAll(".","-")+'"'),id);
 }
 assert.equal(progress.gate_status,"4/5");
 assert.equal(row.baseTarget,null);
 assert.equal(get("6.6").tables.at(-1).rows.length,7);
 const dafo=get("7.5").tables[0].rows,came=get("7.6").tables[0].rows;
 assert.deepEqual(came.map(r=>r[1]),dafo.map(r=>r[1]));
 for(const id of ["business_canvas","pestel","porter","moat_map","vrio","swot","came","operating_kpis"]){
  const sign='data-rklb-figure="'+id+'"';
  assert.equal(html.split(sign).length,2,id);
  assert.ok(html.split(sign)[1].slice(0,2000).includes("@IdeaLabES"));
  if(id!=="operating_kpis")assert.match(html.split(sign)[1].split("</figcaption>")[0],/<strong style="color:#163550!important">/,id);
 }
 const rows=get("8.5.6").tables.at(-1).rows,pl=get("5.2").tables[1].rows,cf=get("5.4").tables[1].rows;
 const num=x=>Number(x.replace("−","-").replace(",","."));
 assert.equal(rows.length,7);
 rows.forEach(([q,book,sales,gross,margin,cfo,capex,fcf,ref],i)=>{
  assert.deepEqual([q,sales,gross],[pl[i+1][0],pl[i+1][1],pl[i+1][3]]);
  assert.deepEqual([q,cfo,capex,fcf,ref],[cf[i+1][0],...cf[i+1].slice(3,6),cf[i+1].at(-1)]);
  assert.ok(num(book)>0&&Math.abs(num(margin)-100*num(gross)/num(sales))<.00501);
 });
 const tampered=structuredClone(progress);
 tampered.epigraphs.find(e=>e.id==="8.5.6").tables.at(-1).rows[6][7]="0,000";
 assert.doesNotMatch(renderThesisReport(row,tampered),/data-rklb-figure="operating_kpis"/);
});

test("RKLB · la fase adversarial preserva la separación de resultados y la historia tras cada publicación",()=>{
 const doc=JSON.parse(readFileSync(new URL("../data/provisional-thesis-reports.json",import.meta.url),"utf8"));
 const progress=verifyProvisionalReports(doc,theses.records,full).get("RKLB"),row=theses.records.find(r=>r.ticker==="RKLB");
 const entry=(id,r=progress)=>r.epigraphs.find(e=>e.id===id);
 assert.equal(progress.gate_status,"4/5");
 assert.equal(progress.publication_gate,"pending");
 assert.match(entry("13.4").body,/5901135/);
 assert.match(entry("13.4").body,/1\.1 de G03/);
 const render=r=>renderThesisReport(row,r),html=render(progress);
 const charts=["sales_price_indexed","sales_multiple_overlay","operating_scale","operating_market","operating_conversion","sales_cash_ltm"];
 for(const id of charts)assert.equal(html.split('data-rklb-figure="'+id+'"').length,2,id);
 for(const source of ["EQUATYS","GDCNASA","GDCRK"]){
  assert.ok(entry("2.3").refs.includes(source));
  assert.ok(entry("11.2").refs.includes(source));
 }
 assert.match(entry("9.1.2").body,/opciones no ejercidas/);
 assert.equal(entry("8.5.6").tables.at(-1).rows.at(-1)[1],"3572,965");
 const monthly=entry("9.11").tables[1].rows;
 assert.equal(monthly.length,60);
 assert.equal(monthly[0][0],"2021-11-30");
 assert.equal(monthly.at(-1)[1],"2026-11-30");
 for(const [i,t] of monthly.entries())if(i)assert.equal(t[0],monthly[i-1][1]);
 for(const name of ["bearTarget","baseTarget","bullTarget","bearCagr","baseCagr","bullCagr","priceFor15"])assert.equal(row[name],null);
 for(const [id,col] of [["9.4",8],["9.4.1",4],["9.4.2",10]]){
  const mod=structuredClone(progress);
  entry(id,mod).tables[0].rows[0][col]="0,00";
  assert.ok(!render(mod).includes('data-rklb-figure="sales_price_indexed"'));
 }
 const bad=structuredClone(doc);
 bad.reports.find(r=>r.ticker==="RKLB").evidence_sources.find(s=>s.id==="PRKLB").url="https://finance.yahoo.com/other/";
 assert.throws(()=>verifyProvisionalReports(bad,theses.records,full));
});
