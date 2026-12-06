import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {renderThesisReport,verifyFullReports,verifyProvisionalReports,partitionThesisResearch} from "../src/thesis-report.mjs";

const theses=JSON.parse(readFileSync(new URL("../data/public-theses.json",import.meta.url),"utf8"));
const published=JSON.parse(readFileSync(new URL("../data/thesis-reports.json",import.meta.url),"utf8"));
const allowed=new Set(theses.records.map(r=>r.ticker));
const full=verifyFullReports(published,allowed);

test("Canonical website has 27 same-layout thesis routes with exactly 7 full research documents",()=>{
 assert.equal(theses.records.length,27);
 assert.deepEqual([...full.keys()].sort(),["ADBE","CAT","META","MSFT","NAUT","PLTR","SYM"]);
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 assert.match(site,/renderThesisReport\(state\.publicTheses\.get\(ticker\),state\.fullReports\.get\(ticker\)\|\|null,state\.financialSankeys\.get\(ticker\)\|\|null/);
 assert.match(site,/midas-thesis-mode/);
 assert.match(site,/verifyFullReports\(await full\.json\(\)/);
 for(const row of theses.records){
  const html=renderThesisReport(row,full.get(row.ticker)||null);
  assert.equal((html.match(/class="thesis-report-section"/g)||[]).length,9);
  assert.ok(row.businessActivity?.trim(),row.ticker);
  const cover=html.slice(0,html.indexOf("</header>"));
  assert.ok(!cover.includes(row.businessActivity),row.ticker);
  assert.match(cover,/Fecha de realización/);
  assert.doesNotMatch(cover,/CONTENIDO INTEGRADO|FICHA DOCUMENTAL|gates/i);
  assert.match(html,/<section class="thesis-report-section" id="report-summary"><h2>Resumen<\/h2>/);
  assert.doesNotMatch(html,/Resumen para el comité/i);
  assert.ok(html.indexOf('id="report-documents"')<html.indexOf('id="report-summary"'));
  assert.ok(html.includes(row.businessActivity),row.ticker);
  assert.ok(html.includes('href="./reports/'+row.ticker+'.pdf"'));
  assert.ok(html.includes('target="_blank" rel="noopener noreferrer"'));
  assert.ok(html.includes("Valoración y escenarios"));
  assert.ok(html.includes("IDEA LAB / MIDAS"));
  if(full.has(row.ticker)){
   assert.match(html,/CONTENIDO INTEGRADO/);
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
 assert.match(msft,/<caption>FY2031 · tabla del documento original<\/caption>/);
 assert.match(msft,/<td>213,61<\/td>/);
 assert.match(msft,/class="thesis-source-heading">1\. Resumen ejecutivo de inversión<\/h3>/);
 assert.doesNotMatch(msft,/<span class="thesis-line-break">/);
 const meta=renderCanonicalSource(records.get("META").source_text);
 assert.match(meta,/Ficha de parámetros del informe original/);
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
 const adbe=renderCanonicalSource(research.get("ADBE"));
 assert.match(adbe,/Escenarios canónicos FY2031/);
 assert.match(adbe,/386,86 USD/);
 assert.match(adbe,/17,87880995×/);
 assert.match(adbe,/Umbrales de entrada a cinco años/);
 assert.match(adbe,/<td>331,80 USD<\/td>/);
 assert.match(adbe,/Catalizadores/);
 assert.match(adbe,/<ul><li>workflows Creative\/Acrobat\/PDF/);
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
 assert.match(meta,/Ficha de parámetros del informe original/);
 for(const issuer of theses.records){
  const html=renderThesisReport(issuer,full.get(issuer.ticker)||null);
  assert.match(html,/Hipótesis y catalizadores/);
  assert.match(html,/Riesgos e invalidación/);
  if(issuer.editorial&&!full.has(issuer.ticker)) assert.match(html,/class="thesis-editorial-list"/);
  else if(!issuer.editorial&&issuer.drivers?.includes(";")) assert.match(html,/class="thesis-source-fact"/);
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
  assert.equal((html.match(/<h2>Resumen<\/h2>/g)||[]).length,1);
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


test("All 27 reports share the verified table document links and parallel categories",async()=>{
 const {verifyOfficialThesisDocuments,publicThesisTableRows}=await import("../src/public-theses.mjs");
 const docs=verifyOfficialThesisDocuments(theses.official_documents,allowed,theses.official_document_types);
 const links=html=>[...html.matchAll(/href="(https:\/\/drive\.google\.com\/file\/d\/[^"]+\/view)"/g)].map(x=>x[1]).sort();
 for(const row of theses.records){
  const files=docs.get(row.ticker)||[];
  const html=renderThesisReport(row,full.get(row.ticker),null,null,files);
  const archive=html.slice(html.indexOf('<details class="thesis-report-documents"'),html.indexOf('</details>')+10);
  const table=publicThesisTableRows([{issuer:row,screen:null}],new Map([[row.ticker,row]]),new Map(),null,new Map(),docs);
  assert.deepEqual(links(archive),links(table),row.ticker);
  assert.equal(links(archive).length,files.length+files.filter(x=>x.pdf_drive_id).length);
  if(files.some(x=>x.format)){
   const formats=["pdf","html","txt",undefined];
   const categories=formats.reduce((n,fmt)=>n+new Set(files.filter(f=>f.format===fmt||(fmt==="pdf"&&f.pdf_drive_id)).map(f=>f.type)).size,0);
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
 for(const row of theses.records.filter(row=>full.has(row.ticker))){
  const report=full.get(row.ticker),chunks=partitionThesisResearch(report);
  assert.equal(chunks.map(x=>x.text).join("\n"),report.source_text,row.ticker);
  assert.ok(chunks.some(x=>x.section==="management"),row.ticker);
  assert.ok(chunks.some(x=>x.section==="valuation"),row.ticker);
  const html=renderThesisReport(row,report);
  for(const table of tableList(renderCanonicalSource(report.source_text,row)))assert.ok(html.includes(table),row.ticker+" original table lost: "+table.slice(0,160));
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


test("NAUT summary and final conclusion retain the extraordinary sensitivity after research integration",()=>{
 const row=theses.records.find(r=>r.ticker==="NAUT"),html=renderThesisReport(row,full.get("NAUT"));
 const section=id=>{const start=html.indexOf('id="report-'+id+'">');const end=html.indexOf('<section class="thesis-report-section"',start+1);return html.slice(start,end<0?undefined:end);};
 for(const id of ["summary","conclusion"]){for(const term of ["5,807 USD","+18,16 %","500 MUSD","37,75 %"])assert.ok(section(id).includes(term),id+" missing "+term);}
 for(const term of ["SEEDS","Quantum-Si","Portal Biotech","29,322","2,858 USD","772,471","reórdenes","2028–2029","no previsiones estadísticas"])assert.ok(section("conclusion").includes(term),term);
 assert.deepEqual([row.bearTarget,row.baseTarget,row.bullTarget,row.extraordinaryTarget],[0,0.276,1.022,5.807]);
});


test("HIMS keeps both representations without counting PDF copies as new documents",async()=>{
 const {verifyOfficialThesisDocuments,renderThesisDocumentArchive}=await import("../src/public-theses.mjs");
 const docs=verifyOfficialThesisDocuments(theses.official_documents,allowed,theses.official_document_types);
 const files=docs.get("HIMS");
 assert.equal(files.length,247);
 assert.equal(files.filter(f=>f.format==="html").length,115);
 assert.equal(files.filter(f=>f.format==="pdf").length,63);
 assert.equal(files.filter(f=>f.format==="txt").length,69);
 assert.equal(files.filter(f=>f.pdf_drive_id).length,113);
 assert.equal(files.filter(f=>["annual","quarterly"].includes(f.type)&&f.format==="html"&&f.pdf_drive_id).length,23);
 const html=renderThesisDocumentArchive("HIMS",files);
 assert.match(html,/PDF · lectura/);
 assert.match(html,/HTML · originales/);
 assert.match(html,/2 HTML sin PDF validado/);
 for(const f of files){assert.ok(html.includes("/"+f.drive_id+"/view"));if(f.pdf_drive_id)assert.ok(html.includes("/"+f.pdf_drive_id+"/view"));}
 const invalid=structuredClone(theses.official_documents);const entry=invalid.records.HIMS.find(f=>f.pdf_drive_id);
 entry.pdf_drive_id=entry.drive_id;
 assert.throws(()=>verifyOfficialThesisDocuments(invalid,allowed,theses.official_document_types),/Variante PDF duplicada/);
});
