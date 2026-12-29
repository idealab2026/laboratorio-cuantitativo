import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {parseInstitutionalLocalArchive} from "../src/private-theses.mjs";

const allowed=new Set(["ZZZ","YYY","XXX"]);
const headers=["Ticker","Empresa","Última revisión","Estado documental recuperado",
 "Horizonte","CAGR Bear (%)","CAGR Base (%)","CAGR Bull (%)",
 "Escenario Bear original","Escenario Base original","Escenario Bull original"];
const row=(ticker="ZZZ",date="2026-10-29")=>[
 ticker,"Empresa simulada",date,"COMPLETA CON RESERVAS","FY2031",
 "-12,25%","+7,50%","+24,80%",
 "modelo histórico","no confundir con precio spot","escenario condicionado"];
const csv=rows=>[headers,...rows].map(r=>r.map(v=>'"'+String(v).replace(/"/g,'""')+'"').join(",")).join("\r\n");

test("Institutional local archive can be inspected locally but never becomes public data",()=>{
 const rows=parseInstitutionalLocalArchive(csv([row(),row("YYY","2026-10-28")]),allowed);
 assert.equal(rows.size,2);
 assert.equal(rows.get("ZZZ").base,7.5);
 assert.equal(rows.get("ZZZ").bear,-12.25);
 assert.equal(rows.get("ZZZ").bull,24.8);
 assert.equal(rows.get("YYY").date,"2026-10-28");
 assert.equal(Object.keys(rows.get("ZZZ")).sort().join(","),
              "base,bear,bull,date,horizon,status,ticker");
 const reader=readFileSync(new URL("../src/private-theses.mjs",import.meta.url),"utf8");
 assert.ok(!/fetch\s*\(|localStorage|sessionStorage|indexedDB|XMLHttpRequest|navigator\.sendBeacon/.test(reader));
});

test("Only issuer-matched, nonduplicated, time-stamped percentages are accepted",()=>{
 assert.throws(()=>parseInstitutionalLocalArchive(csv([row("FAKE!")]),allowed));
 assert.throws(()=>parseInstitutionalLocalArchive(csv([row(),row()]),allowed));
 assert.throws(()=>parseInstitutionalLocalArchive(csv([row("ZZZ","2026-99-99")]),allowed));
 const bad=row();bad[6]="1.02e99%";
 assert.throws(()=>parseInstitutionalLocalArchive(csv([bad]),allowed));
 assert.throws(()=>parseInstitutionalLocalArchive(csv([]),allowed));
});

test("Semicolon separated exported European decimal percentages are readable",()=>{
 const lines=[headers,row()];
 const data=lines.map(r=>r.join(";")).join("\n");
 const out=parseInstitutionalLocalArchive(data,allowed);
 assert.equal(out.get("ZZZ").base,7.5);
 assert.equal(out.get("ZZZ").bull,24.8);
});

test("The local archive viewer never ships private records or sends uploads",()=>{
 const html=readFileSync(new URL("../private-theses.html",import.meta.url),"utf8");
 const js=readFileSync(new URL("../src/private-theses-view.mjs",import.meta.url),"utf8");
 assert.ok(html.includes('id="private-file"'));
 assert.ok(html.includes("private-theses-view.mjs"));
 assert.ok(js.includes("parseInstitutionalLocalArchive"));
 assert.ok(js.includes("file.text()"));
 assert.ok(js.includes("replaceChildren"));
 assert.ok(!/fetch\s*\(|localStorage|sessionStorage|indexedDB|XMLHttpRequest|navigator\.sendBeacon/.test(js));
});

test("CAGR2031 private Sheet export overlays only historical numeric scenarios",async()=>{
 const {parseLocalCagr2031}=await import("../src/private-theses.mjs");
 const h="ticker,empresa,fecha_estudio,cagr_bear_2031,cagr_base_2031,cagr_bull_2031,estado";
 const d=h+"\nEXA,Example A,2026-10-29,\"−12,25%\",\"+7,50%\",\"+24,80%\",VALORADA"+
 "\nEXB,Example B,2026-10-12,,, ,PENDIENTE";
 const map=parseLocalCagr2031(d,new Set(["EXA","EXB"]));
 assert.equal(map.get("EXA").base,7.5);
 assert.equal(map.get("EXA").bull,24.8);
 assert.equal(map.get("EXB").base,null);
 assert.throws(()=>parseLocalCagr2031(d,new Set(["EXA"])));
 assert.throws(()=>parseLocalCagr2031(h+"\nEXA,Example A,2026-10-29,10,15,25,A\nEXA,Example A,2026-10-29,10,15,25,B",new Set(["EXA"])));
});
test("Public site never hardcodes canonical private CAGR values",()=>{
 const code=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 assert.ok(!code.includes('id="cagr-file"'),"El comparador CSV está oculto de la vista pública");
 assert.ok(code.includes("parseLocalCagr2031"));
 assert.ok(!code.includes("−12,25%"));
});

test("Published issuer data and optional local override coexist",()=>{
 const source=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 assert.ok(source.includes("function issuerReadRows()"));
 assert.ok(source.includes("publicThesisTableRows"));
 assert.ok(source.includes("publicThesisCsv"));
});
test("Import surface excludes external telemetry and uses an origin-constrained CSP",()=>{
 const html=readFileSync(new URL("../index.html",import.meta.url),"utf8");
 assert.match(html,/script-src 'self'/);
 assert.match(html,/connect-src 'self'/);
 assert.ok(!html.includes("static.cloudflareinsights.com"));
 assert.ok(!html.includes("data-cf-beacon"));
});

test("Reviewed historical research is rendered without inventing absent values or accepting private links",async()=>{
 const {verifyPublicTheses,publicResearchRows,publicThesisCsv,publicThesisTableRows}=await import("../src/public-theses.mjs");
 const doc=JSON.parse(readFileSync(new URL("../data/public-theses.json",import.meta.url),"utf8"));
 assert.deepEqual(verifyPublicTheses(doc),{count:30,withCagr:12,withPrice:8});
 const records=new Map(doc.records.map(r=>[r.ticker,r])),rows=publicResearchRows([],records);
 assert.equal(rows.length,30);assert.equal(publicThesisCsv(rows,records,new Map()).length,31);
 const html=publicThesisTableRows(rows,records,new Map(),"MSFT");
 assert.equal((html.match(/<tr /g)||[]).length,30);
 const nautRow=html.match(/<tr [^>]+data-issuer-id="NAUT"[^>]*>.*?<\/tr>/)?.[0]||"";
 assert.match(nautRow,/<td class="number">-100,00 %<\/td><td class="number">-35,16 %<\/td><td class="number">-16,10 %<\/td><td class="number thesis-extraordinary"[^>]*>\+18,16 %.*?<\/td><td class="number">0,14 USD<\/td><td class="number">0,28 USD<\/td>/);
 assert.match(html.match(/<tr [^>]+data-issuer-id="NVEC"[^>]*>.*?<\/tr>/)?.[0]||"",/Histórica · objetivos aproximados/);
 assert.equal((html.match(/href="https:\/\/www\.tradingview\.com\/symbols\//g)||[]).length,30);
 assert.equal(publicResearchRows([],records,{query:"Caterpillar"})[0].issuer.ticker,"CAT");
 for(const edit of [r=>{r.summary="https://invalid.example"},r=>{r.account="secret"},r=>{r.editorial.drivers[0]="https://drive.google.com/private"},r=>{r.referenceDate="sin fecha"},r=>{r.targetBasis="inferred"}]){const bad=structuredClone(doc);edit(bad.records[0]);assert.throws(()=>verifyPublicTheses(bad));}
 assert.throws(()=>verifyPublicTheses({...doc,records:[...doc.records,doc.records[0]]}));
 const pending=doc.records.find(r=>r.baseCagr===null);const row=publicThesisCsv([{issuer:{ticker:pending.ticker},screen:{scenarios:{base:{cagrPct:99}}}}],records,new Map())[1];assert.equal(row[8],"N/D");
});


test("The public issuer table and CSV keep independently evaluated screens when the historic publication is empty",async()=>{
 const {publicIssuerReadModel}=await import("../src/metrics.mjs");
 const {publicThesisTableRows,publicThesisCsv,orderedThesisRows}=await import("../src/public-theses.mjs");
 const data=JSON.parse(readFileSync(new URL("../data/demo.json",import.meta.url),"utf8"));
 const rows=publicIssuerReadModel(data.issuerCatalog),s=rows.find(r=>r.screen).screen;
 const csv=publicThesisCsv(rows,new Map(),new Map());
 const valued=csv.find(row=>row[0]==="MSFT"),pending=csv.find(row=>row[0]==="RKLB");
 assert.equal(valued[3],s.quote.close);
 assert.equal(valued[4],s.quote.closeDate);
 assert.deepEqual(csv[0].slice(7,11),["bear_2031_cagr","central_2031_cagr","bull_2031_cagr","cagr_exito_extraordinario"]);
 assert.deepEqual(valued.slice(7,11),[s.scenarios.bear.cagrPct,s.scenarios.base.cagrPct,s.scenarios.bull.cagrPct,"N/D"]);
 assert.equal(valued[11],s.buyPrice15);
 assert.equal(valued[13],"Screening exploratorio");
 assert.equal(pending[3],"N/D");
 const html=publicThesisTableRows(rows,new Map(),new Map(),"MSFT");
 assert.ok(html.includes('href="https://www.tradingview.com/symbols/NASDAQ-MSFT/"'));
 assert.ok(html.includes("Screening exploratorio"));
 for(const ascending of [true,false]){
  assert.equal(orderedThesisRows([...rows],new Map(),new Map(),"base",ascending)[0].issuer.ticker,"MSFT");
 }
 const local=new Map([["MSFT",{bear:null,base:4,bull:6,date:"2020-01-01"}]]);
 const historical=publicThesisCsv(rows,new Map(),local).find(row=>row[0]==="MSFT");
 assert.equal(historical[8],4);
 assert.equal(historical[7],"N/D");
 assert.equal(historical[3],"N/D");
 assert.equal(historical[11],"N/D");
 assert.equal(historical[13],"Archivo local");
});


test("The served module URLs change with the exact issuer-rendering code",async()=>{
 const {createHash}=await import("node:crypto");
 const digest=path=>createHash("sha256").update(readFileSync(new URL(path,import.meta.url))).digest("hex").slice(0,12);
 const html=readFileSync(new URL("../index.html",import.meta.url),"utf8");
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 assert.ok(html.includes('src="./src/site.mjs?v='+digest("../src/site.mjs")+'"'));
 assert.ok(site.includes('"./public-theses.mjs?v='+digest("../src/public-theses.mjs")+'"'));
 assert.ok(site.includes('"./central-roster.mjs?v='+digest("../src/central-roster.mjs")+'"'));
});

test("Under-review valuations remain historical in the report and cannot appear as current dashboard, CSV or ranking results",async()=>{
 const {verifyPublicTheses,publicThesisTableRows,publicThesisCsv,orderedThesisRows,publicThesisDetail}=await import("../src/public-theses.mjs");
 const {renderThesisReport}=await import("../src/thesis-report.mjs");
 const doc=JSON.parse(readFileSync(new URL("../data/public-theses.json",import.meta.url),"utf8"));
 verifyPublicTheses(doc);
 const records=new Map(doc.records.map(r=>[r.ticker,r]));
 const adbe=records.get("ADBE"),hims=records.get("HIMS");
 assert.equal(adbe.valuationPresentation,"historical_under_review");
 assert.deepEqual([adbe.bullCagr,adbe.bearCagr,adbe.baseCagr,adbe.priceFor15,adbe.baseTarget],[29.15,9.92,17.26,265.67,534.36]);
 const rows=[adbe,hims].map(issuer=>({issuer,screen:null}));
 for(const local of [new Map(),new Map([["ADBE",{base:99,bear:98,bull:100,date:"2026-12-08"}]])]){
  const html=publicThesisTableRows([rows[0]],records,local,null);
  assert.equal((html.match(/>En revisión<\/span>/g)||[]).length,5);
  assert.match(html,/214,91 USD/);
  assert.doesNotMatch(html,/29,15 %|9,92 %|17,26 %|265,67 USD|534,36 USD|99,00 %/);
  assert.match(html,/Abrir análisis de ADBE/);
  const csv=publicThesisCsv([rows[0]],records,local);
  for(const key of ["bull_2031_cagr","bear_2031_cagr","central_2031_cagr","precio_15pct","objetivo_central_2031"])
   assert.equal(csv[1][csv[0].indexOf(key)],"N/D",key);
  assert.equal(csv[1][csv[0].indexOf("estado")],"Valoración bajo revisión");
  for(const sort of ["base","bear","bull","entry","target"])for(const ascending of [true,false])
   assert.deepEqual(orderedThesisRows([...rows],records,local,sort,ascending).map(row=>row.issuer.ticker),["HIMS","ADBE"]);
 }
 const detail=publicThesisDetail(adbe);
 assert.match(detail,/CAGR central 2031<\/span><strong>En revisión/);
 assert.match(detail,/Escenarios históricos a 2031 · bajo revisión/);
 assert.match(detail,/no son objetivos vigentes/);
 const fallback=renderThesisReport(adbe);
 assert.match(fallback,/Valoración histórica bajo revisión/);
 assert.match(fallback,/Escenarios históricos de octubre de 2026/);
 const invalid=structuredClone(doc);invalid.records.find(r=>r.ticker==="ADBE").valuationPresentation="current";
 assert.throws(()=>verifyPublicTheses(invalid));
});

test("Thesis tracking never embeds a company fiche and supports independent ticker navigation",async()=>{
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const from=site.indexOf("function theses(){"),to=site.indexOf("function thesisView(){",from);
 assert.ok(from>=0&&to>from);
 const tracking=site.slice(from,to);
 assert.ok(tracking.includes("issuerTableRows()"));
 assert.ok(!tracking.includes("issuerDetail("));
 assert.ok(!tracking.includes('id="issuer-ficha"'));
 assert.ok(!tracking.includes("Ficha de tesis / empresa"));
 const detail=site.slice(to,site.indexOf("function officialFxPanel(){",to));
 assert.ok(detail.includes("renderThesisReport(state.publicTheses.get(ticker),state.fullReports.get(ticker)||null,state.financialSankeys.get(ticker)||null,state.financialPeriodByTicker.get(ticker)||null,state.officialThesisDocuments.get(ticker)||[])"));
 assert.ok(detail.includes('new URLSearchParams(location.search).get("ticker")'));
 assert.ok(site.includes('window.open(url,"_blank","noopener,noreferrer")'));
 assert.ok(site.includes('thesis:thesisView'));
 const {publicThesisTableRows}=await import("../src/public-theses.mjs");
 const records=new Map([["MSFT",{ticker:"MSFT",company:"Microsoft",market:"NASDAQ",theme:"Software",currency:"USD",thesisStatus:"Revisada",valuationStatus:"Revisada",studyDate:"2026-10-13"}]]);
 const html=publicThesisTableRows([{issuer:{ticker:"MSFT",company:"Microsoft",market:"NASDAQ",currency:"USD",sector:"Software"},screen:null}],records,new Map(),null);
 assert.ok(html.includes('href="./index.html?view=thesis&amp;ticker=MSFT"'));
 assert.ok(html.includes('target="_blank" rel="noopener noreferrer"'));
 assert.ok(!html.includes('data-action="issuer-select"'));
});


test("Last-close feed refuses unlicensed or future stock quotes and preserves thesis historical prices",async()=>{
 const {verifyPublicCloseFeed,publicThesisTableRows}=await import("../src/public-theses.mjs");
 const allowed=new Set(["MSFT"]);
 const now=Date.parse("2026-11-05T16:00:00Z");
 const stub=JSON.parse(readFileSync(new URL("../data/public-closes.json",import.meta.url),"utf8"));
 const pending=verifyPublicCloseFeed(stub,allowed,now);
 assert.equal(pending.status,"not_configured");
 assert.equal(pending.quotes.size,0);
 const source={name:"Licensed provider",url:"https://example.org/reference",display_rights:"confirmed_public_redistribution"};
 const base={schema:"midas.public_closes.v1",status:"verified",source,collected_at:"2026-11-05T15:00:00Z",
  quotes:[{ticker:"MSFT",session:"2026-11-04",close:543.21,currency:"USD"}]};
 const accepted=verifyPublicCloseFeed(base,allowed,now);
 assert.equal(accepted.quotes.get("MSFT").close,543.21);
 for(const bad of [
  {...base,source:{...source,display_rights:"personal_only"}},
  {...base,quotes:[{ticker:"MSFT",session:"2026-11-06",close:543.21,currency:"USD"}]},
  {...base,quotes:[{ticker:"FAKE",session:"2026-11-04",close:543.21,currency:"USD"}]},
  {...base,quotes:[{ticker:"MSFT",session:"2026-11-04",close:0,currency:"USD"}]},
  {...stub,quotes:base.quotes}
 ])assert.throws(()=>verifyPublicCloseFeed(bad,allowed,now));
 const record={ticker:"MSFT",company:"Microsoft",market:"NASDAQ",currency:"USD",theme:"Software",
  recordedPrice:526.30,priceDate:"2026-10-07",referencePrice:526.30,baseCagr:-.9};
 const rows=[{issuer:{ticker:"MSFT",company:"Microsoft",market:"NASDAQ",currency:"USD",sector:"Software"},screen:null}];
 const records=new Map([["MSFT",record]]);
 const absent=publicThesisTableRows(rows,records,new Map(),null);
 assert.match(absent,/https:\/\/www\.tradingview\.com\/symbols\/NASDAQ-MSFT\//);
 assert.doesNotMatch(absent,/526,30/);
 const verified=publicThesisTableRows(rows,records,new Map(),null,accepted.quotes);
 assert.match(verified,/https:\/\/www\.tradingview\.com\/symbols\/NASDAQ-MSFT\//);
 assert.match(verified,/543,21/);
 assert.match(verified,/Cierre 2026-11-04/);
 assert.doesNotMatch(verified,/526,30/);
 const css=readFileSync(new URL("../styles.css",import.meta.url),"utf8");
 assert.match(css,/\.thesis-public-table table\{table-layout:fixed/);
 assert.match(css,/\.thesis-public-table td:last-child \.smallbtn\{display:inline-flex/);
 assert.match(css,/\.thesis-public-table \.thesis-earnings\{display:block;white-space:nowrap;overflow:hidden;text-overflow:ellipsis/);
});

test("Issuer links use the exchange-specific TradingView symbol",async()=>{
 const {tradingViewSymbol,publicThesisTableRows}=await import("../src/public-theses.mjs");
 for(const [ticker,market,expected] of [
  ["MSFT","NASDAQ","NASDAQ:MSFT"],["CAT","NYSE","NYSE:CAT"],
  ["NOVT","Nasdaq","NASDAQ:NOVT"],["MSFT"," nasdaq ","NASDAQ:MSFT"],["CAT","Nyse","NYSE:CAT"],
  ["6324","Tokyo Stock Exchange","TSE:6324"],["ACS.MC","BME","BME:ACS"],
  ["ZEG.L","London Stock Exchange","LSE:ZEG"],["XE","","NASDAQ:XE"],
  ["MOG.A","","NYSE:MOG.A"],["MP","","NYSE:MP"],["SYM","","NASDAQ:SYM"]
 ])assert.equal(tradingViewSymbol(ticker,market),expected);
 assert.equal(tradingViewSymbol("FROG",""),null);
 assert.equal(tradingViewSymbol("NOVT","unknown"),null);
 assert.equal(tradingViewSymbol("<script>","NASDAQ"),null);
 const row={issuer:{ticker:"FROG",company:"Example & Co.",market:"",currency:"USD"},screen:null};
 const sample=publicThesisTableRows([row],new Map(),new Map(),null);
 assert.match(sample,/<strong class="thesis-issuer-ticker">FROG<\/strong><span class="thesis-issuer-name">Example &amp; Co\.</);
 assert.doesNotMatch(sample,/tradingview\.com|<iframe/);
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 assert.match(site,/Pulsa el ticker o el nombre de la empresa para abrir su ficha en TradingView/);
 const html=readFileSync(new URL("../index.html",import.meta.url),"utf8");
 assert.match(html,/frame-src 'self'/);
 assert.doesNotMatch(html,/s\.tradingview\.com/);
 assert.ok(!html.includes("script-src 'self' https://"));
});


test("The published Novanta record links to NASDAQ and an exact symbol wins in the selected list",async()=>{
 const {publicResearchRows,publicThesisTableRows}=await import("../src/public-theses.mjs");
 const {record}=JSON.parse(readFileSync(new URL("../research/novt/2026-12-29/entrega.json",import.meta.url),"utf8"));
 const records=new Map([record,{ticker:"NET",company:"Cloudflare"},{ticker:"NFLX",company:"Netflix"}].map(r=>[r.ticker,r]));
 const studyList=[{ticker:"AZO",company:"AutoZone"},{ticker:"NFLX",company:"Netflix"}];
 const search=(query,options={onlyDossiers:true})=>publicResearchRows([],records,{query,studyList,...options});
 const tickers=rows=>rows.map(r=>r.issuer.ticker);
 assert.deepEqual(tickers(search("  novT ")),["NOVT"]);
 assert.deepEqual(tickers(search("Novan")),["NOVT"]);
 assert.deepEqual(tickers(search("net")),["NET"]);
 assert.deepEqual(tickers(search("net",{onlyStudy:true})),["NFLX"]);
 assert.deepEqual(tickers(search("novt",{onlyStudy:true})),[]);
 assert.deepEqual(tickers(search("azo")),[]);
 assert.deepEqual(tickers(search("az",{})),["AZO"]);
 assert.deepEqual(tickers(search("xyzxyz")),[]);
 assert.equal(search("  ").length,records.size);
 const html=publicThesisTableRows(search("novt"),records,new Map(),null);
 assert.ok(html.includes('href="https://www.tradingview.com/symbols/NASDAQ-NOVT/" target="_blank" rel="noopener noreferrer"'));
 assert.ok(html.includes('aria-label="NOVT Novanta en TradingView (nueva pestaña)"'));
});

test("The thesis watchlist links the ticker and company name in a single issuer cell",async()=>{
 const {publicThesisTableRows}=await import("../src/public-theses.mjs");
 const source=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const start=source.indexOf("function theses(){"),end=source.indexOf("function thesisView(){",start);
 assert.ok(start>=0&&end>start);
 const section=source.slice(start,end);
 const match=section.match(/const columns=\[([\s\S]*?)\];/);
 assert.ok(match);
 const names=[...match[1].matchAll(/\["([^"]+)","([^"]+)"\]/g)].map(x=>x[1]);
 assert.deepEqual(names,["company","market","price","nextEarnings","bear","base","bull","extraordinary","entry","target","classification","comment","earnings","documents","report"]);
 const rec={ticker:"MSFT",company:"Microsoft",market:"NASDAQ",currency:"USD",theme:"Software"};
 const row={issuer:{ticker:"MSFT",company:"Microsoft",market:"NASDAQ",currency:"USD",sector:"Software"},screen:null};
 const html=publicThesisTableRows([row],new Map([["MSFT",rec]]),new Map(),null);
 assert.equal((html.match(/<td(?:\s|>)/g)||[]).length,15);
 assert.match(html,/<td class="thesis-issuer-cell"><a class="thesis-issuer-identity" href="https:\/\/www\.tradingview\.com\/symbols\/NASDAQ-MSFT\/" target="_blank" rel="noopener noreferrer" aria-label="MSFT Microsoft en TradingView \(nueva pestaña\)"><strong class="thesis-issuer-ticker">MSFT<\/strong><span class="thesis-issuer-name">Microsoft<\/span><\/a><\/td>/);
 assert.doesNotMatch(html,/<iframe|embed-widget/);
 const css=readFileSync(new URL("../styles.css",import.meta.url),"utf8");
 assert.match(css,/\.thesis-public-table table\{table-layout:fixed;width:100%;min-width:0/);
 assert.match(css,/\.thesis-issuer-cell\{overflow:hidden;text-align:left/);
 const withClose=publicThesisTableRows([row],new Map([["MSFT",rec]]),new Map(),null,
   new Map([["MSFT",{close:512.8,currency:"USD",session:"2026-11-04"}]]));
 assert.equal((withClose.match(/<td(?:\s|>)/g)||[]).length,15);
 assert.match(withClose,/Cierre 2026-11-04/);
 assert.match(withClose,/Microsoft/);
});

test("MIDAS displays IDEA LAB identity beside the title in a responsive one-row header",()=>{
 const html=readFileSync(new URL("../index.html",import.meta.url),"utf8");
 const start=html.indexOf('<div class="midas-header-identity">');
 const end=html.indexOf('</div>',start);
 assert.ok(start>0&&end>start);
 const part=html.slice(start,end);
 assert.match(part,/midas-header-brand/);
 assert.match(part,/Un producto de/);
 assert.match(part,/href="https:\/\/idealab2026.github.io\/"/);
 assert.match(part,/<img src="\.\/logo.svg" alt="IDEA LAB" width="72" height="17"/);
 const css=readFileSync(new URL("../styles.css",import.meta.url),"utf8");
 assert.match(css,/\.midas-header-identity\{display:inline-flex;align-items:center/);
 assert.match(css,/@media\(max-width:650px\)\{\.midas-header-parent span\{display:none\}/);
 assert.doesNotMatch(part,/<button/);
});

test("Official document column matches the admitted issuers and builds individual restricted Drive links",async()=>{
 const {verifyOfficialThesisDocuments,publicThesisTableRows}=await import("../src/public-theses.mjs");
 const publication=JSON.parse(readFileSync(new URL("../data/public-theses.json",import.meta.url),"utf8"));
 const records=new Map(publication.records.map(r=>[r.ticker,r]));
 const allowed=new Set(records.keys());
 const types=publication.official_document_types;
 const documents=verifyOfficialThesisDocuments(publication.official_documents,allowed,types);
 assert.deepEqual(new Set(documents.keys()),allowed);
 assert.equal(documents.get("RKLB").length,100);
 assert.equal(documents.get("DUOL").length,92);
 const sample=records.get("NAUT");
 const row={issuer:sample,screen:null};
 const html=publicThesisTableRows([row],records,new Map(),null,new Map(),documents);
 assert.match(html,/class="thesis-document-cell"><details/);
 assert.equal((html.match(/https:\/\/drive\.google\.com\/file\/d\//g)||[]).length,documents.get("NAUT").length);
 assert.match(html,/Transcripción oficial de la presentación de la combinación ARYA/);
 const counts=entries=>Object.fromEntries([...new Set(entries.map(file=>file.type))].map(type=>[type,entries.filter(file=>file.type===type).length]));
 assert.deepEqual(counts(documents.get("NAUT")),{other:18,quarterly:20,annual:6,earnings:22,presentation:1,transcript:1});
 assert.deepEqual(counts(documents.get("ADBE")),{quarterly:12,annual:5,transcript:15,other:1,earnings:2});
 assert.match(html,/id="thesis-documents-NAUT-quarterly-tab" aria-controls="thesis-documents-NAUT-quarterly" aria-selected="true"/);
 assert.match(html,/id="thesis-documents-NAUT-annual" aria-labelledby="thesis-documents-NAUT-annual-tab" hidden/);
 assert.equal((html.match(/role="tab"/g)||[]).length,6);
 assert.doesNotMatch(html,/aria-label="Tipo de documento de NAUT"[^]*>Semestrales</);
 const anonymousDoc=publication.official_documents.records.NAUT[0];
 assert.equal(verifyOfficialThesisDocuments(publication.official_documents,allowed).get("NAUT")[0].type,"other");
 assert.throws(()=>verifyOfficialThesisDocuments(publication.official_documents,allowed,{...types,[anonymousDoc.drive_id]:"unknown"}),/Tipo documental/);
 assert.throws(()=>verifyOfficialThesisDocuments(publication.official_documents,allowed,{...types,unknown:"other"}),/ajenos al inventario/);
 const corrupted=structuredClone(publication.official_documents);
 corrupted.records.NAUT[0].drive_id+="?resourcekey=unexpected";
 assert.throws(()=>verifyOfficialThesisDocuments(corrupted,allowed),/enlace de Drive no autorizado/);
});


test("Watchlist shows classification and current-price column without using historical price as current",async()=>{
 const {verifyPublicTheses,publicThesisTableRows,publicThesisCsv}=await import("../src/public-theses.mjs");
 const doc=JSON.parse(readFileSync(new URL("../data/public-theses.json",import.meta.url),"utf8"));
 verifyPublicTheses(doc);
 const records=new Map(doc.records.map(r=>[r.ticker,r]));
 assert.ok(doc.records.every(r=>r.classification&&r.briefComment));
 const row={issuer:{ticker:"NAUT",company:"Nautilus",market:"NASDAQ",currency:"USD"},screen:null};
 const html=publicThesisTableRows([row],records,new Map(),null);
 assert.match(html,/PRECOMERCIAL · VALORACIÓN DE BAJA CONFIANZA · VIGILANCIA TECNOLÓGICA/);
 assert.match(html,/thesis-current-price[^>]*>.*2,49 USD/);
 assert.match(html,/Cierre 2026-12-04/);
 assert.match(html,/Revisión manual 06\/12\/2026/);
 assert.match(html,/thesis-extraordinary[^>]*>\+18,16 %/);
 assert.match(html,/Revisión 06\/12\/2026/);
 assert.equal(records.get("NAUT").nextEarningsStatus,"estimated");
 assert.equal(records.get("NAUT").nextEarningsDate,"2027-02-25");
 assert.equal(records.get("ADBE").nextEarningsDate,"2026-12-09");
 const csv=publicThesisCsv([row],records,new Map());
 assert.equal(csv[1][csv[0].indexOf("ultimo_cierre_verificado")],2.49);
 assert.equal(csv[1][csv[0].indexOf("cagr_exito_extraordinario")],18.16);
 assert.equal(csv[1][csv[0].indexOf("revision_precio")],"2026-12-06");
 assert.equal(csv[1][csv[0].indexOf("clasificacion")],records.get("NAUT").classification);
 const bad=structuredClone(doc);bad.records[0].nextEarningsDate="2027-02-31";assert.throws(()=>verifyPublicTheses(bad));
});


test("Watchlist keeps numeric values on one line while descriptive fields can wrap",()=>{
 const css=readFileSync(new URL("../styles.css",import.meta.url),"utf8");
 assert.match(css,/\.table-compact\.thesis-public-table td\.number,[\s\S]*?white-space:nowrap;overflow-wrap:normal;word-break:normal;hyphens:none/);
 assert.match(css,/thesis-public-table th:nth-child\(5\)\{width:4\.7%;min-width:0\}/);
 assert.match(css,/thesis-public-table th:nth-child\(12\)\{width:10\.5%;min-width:0\}/);
 assert.match(css,/\.thesis-public-table \.thesis-brief-comment,.*\{white-space:normal;overflow-wrap:break-word/);
 assert.doesNotMatch(css,/\.thesis-public-table\{[^}]*overflow:clip/);
});


test("Previously reviewed 26 companies retain independent market closes; HIMS carries dated conditional-continuity targets while NVDA valuation remains pending",async()=>{
 const {verifyPublicTheses,publicThesisTableRows,publicThesisCsv}=await import("../src/public-theses.mjs");
 const doc=JSON.parse(readFileSync(new URL("../data/public-theses.json",import.meta.url),"utf8"));
 verifyPublicTheses(doc);
 const records=new Map(doc.records.map(r=>[r.ticker,r]));
 assert.equal(records.size,30);
 assert.equal(doc.records.filter(r=>r.nextEarningsStatus==="confirmed").length,1);
 const hims=records.get("HIMS");
 assert.ok(hims);
 assert.equal(hims.market,"NYSE");
 assert.match(hims.thesisStatus,/QA12.*CERTIFICACIÓN PENDIENTE/);assert.match(hims.valuationStatus,/QA11/);assert.match(hims.classification,/ESPERAR/);
 const approvedHims={referencePrice:14.87,bearCagr:-36.06595228381334,baseCagr:-1.5098427081898236,bullCagr:25.16338513219025,bearTarget:1.5372492262158297,baseTarget:13.765475921153598,bullTarget:46.43403937520034,priceFor15:6.77417903921769};
 for(const [field,value] of Object.entries(approvedHims))assert.equal(hims[field],value,field);
 assert.equal(hims.referenceDate,"2026-12-04");
 assert.equal(hims.targetDate,"2031-12-31");
 assert.equal(hims.currentClose,14.49);
 assert.equal(hims.currentCloseDate,"2026-12-07");
 assert.equal(hims.currentCloseCurrency,"USD");
 assert.equal(hims.priceReviewedDate,"2026-12-08");
 assert.match(hims.currentCloseSource,/Yahoo Finance/);
 assert.equal(hims.nextEarningsDate,null);
 assert.equal(hims.nextEarningsReviewedDate,"2026-12-08");
 assert.ok(hims.nextEarningsSource);
 const himsHtml=publicThesisTableRows([{issuer:hims,screen:null}],records,new Map(),null);
 assert.match(himsHtml,/14,49 USD/);
 assert.match(himsHtml,/Cierre 2026-12-07/);
 assert.match(himsHtml,/Sin fecha confirmada/);
 assert.match(himsHtml,/thesis-extraordinary[^>]*>\+32,81 %<small [^>]+>62,72 USD<br><a [^>]+>Ver cálculo<\/a><\/small><\/td>/);
 const historic=structuredClone(hims);
 delete historic.extraordinaryNote;
 delete historic.extraordinaryTarget;
 delete historic.extraordinaryCagr;
 const historicHtml=publicThesisTableRows([{issuer:historic,screen:null}],new Map([["HIMS",historic]]),new Map(),null);
 assert.match(historicHtml,/thesis-extraordinary[^>]*>N\/D<\/td>/);
 assert.doesNotMatch(himsHtml,/ver ticker|Por verificar/);
 const unreviewed=structuredClone(hims);
 for(const field of ["currentClose","currentCloseDate","currentCloseCurrency","currentCloseSource","priceReviewedDate","nextEarningsReviewedDate","nextEarningsSource"])delete unreviewed[field];
 const unknownHtml=publicThesisTableRows([{issuer:unreviewed,screen:null}],new Map([["HIMS",unreviewed]]),new Map(),null);
 assert.match(unknownHtml,/Sin cierre verificado/);
 assert.match(unknownHtml,/Por verificar/);
 assert.doesNotMatch(unknownHtml,/class="thesis-close"|Sin fecha confirmada/);
 const staleCalendar={...hims,nextEarningsDate:"2026-12-06",nextEarningsStatus:"confirmed"};
 assert.match(publicThesisTableRows([{issuer:staleCalendar,screen:null}],new Map([["HIMS",staleCalendar]]),new Map(),null),/Por verificar/);
 const nvda=records.get("NVDA");
 assert.ok(nvda);
 assert.equal(nvda.market,"NASDAQ");
 assert.match(nvda.thesisStatus,/0\/5/);
 for(const field of ["referencePrice","bearCagr","baseCagr","bullCagr","bearTarget","baseTarget","bullTarget","priceFor15"])assert.equal(nvda[field],null,field);
 assert.equal(nvda.currentClose,undefined);
 assert.equal(nvda.nextEarningsDate,null);
 assert.equal(doc.official_documents.records.NVDA.length,200);
 assert.equal(doc.official_documents.records.NVDA.filter(x=>x.format==="html"&&doc.official_document_types[x.drive_id]==="annual").length,6);
 assert.equal(doc.official_documents.records.NVDA.filter(x=>x.pdf_drive_id&&doc.official_document_types[x.drive_id]==="annual").length,5);
 assert.equal(doc.official_documents.records.NVDA.filter(x=>x.format==="html"&&x.title.includes("Earnings Release oficial")).length,23);
 assert.equal(doc.official_documents.records.NVDA.filter(x=>x.title.includes("CFO Commentary")).length,23);
 assert.equal(doc.official_documents.records.NVDA.filter(x=>x.txt_drive_id).length,99);
 assert.equal(doc.official_documents.records.NVDA.filter(x=>x.pdf_kind==="ir").length,32);
 assert.equal(doc.official_documents.records.NVDA.filter(x=>x.format==="html"&&x.pdf_drive_id&&doc.official_document_types[x.drive_id]==="quarterly").length,17);
 assert.equal(doc.official_documents.records.NVDA.filter(x=>doc.official_document_types[x.drive_id]==="transcript").length,7);
 assert.equal(doc.official_documents.records.NVDA.filter(x=>doc.official_document_types[x.drive_id]==="presentation").length,46);
 for(const ticker of ["RKLB","DUOL"]){
  const pending=records.get(ticker);
  assert.equal(pending.baseCagr,null);
  assert.equal(pending.currentClose,undefined);
 }
 for(const row of doc.records.filter(r=>!["HIMS","NVDA","RKLB","DUOL"].includes(r.ticker))){
  assert.ok(row.currentClose>0,row.ticker);
  const closeDate=row.ticker==="ADBE"?"2026-12-07":"2026-12-04";
  const reviewDate=row.ticker==="ADBE"?"2026-12-08":"2026-12-06";
  assert.equal(row.currentCloseDate,closeDate);
  assert.equal(row.priceReviewedDate,reviewDate);
  assert.equal(row.nextEarningsReviewedDate,reviewDate);
  assert.ok(row.nextEarningsDate>=row.nextEarningsReviewedDate&&row.nextEarningsSource&&row.currentCloseSource,row.ticker);
  const html=publicThesisTableRows([{issuer:row,screen:null}],records,new Map(),null);
  assert.match(html,/class="thesis-close"/,row.ticker);
  assert.ok(html.includes("Cierre "+closeDate),row.ticker);
  assert.doesNotMatch(html,/N\/D · ver ticker/,row.ticker);
 }
 assert.equal(records.get("ADBE").currentClose,214.91);
 assert.match(records.get("ADBE").valuationStatus,/BAJO REVISIÓN/);
 assert.equal(records.get("ZEG.L").currentClose,17.98);
 assert.equal(records.get("ZEG.L").currentCloseCurrency,"GBP");
 const msft=records.get("MSFT"),rows=[{issuer:msft,screen:null}];
 const csv=publicThesisCsv(rows,records,new Map());
 assert.equal(csv[1][csv[0].indexOf("ultimo_cierre_verificado")],450);
 assert.equal(msft.currentClose,450);
 assert.equal(msft.referencePrice,526.3);
 const staleFeed=new Map([["MSFT",{close:123,currency:"USD",session:"2026-12-03"}]]);
 assert.match(publicThesisTableRows(rows,records,new Map(),null,staleFeed),/450,00 USD/);
 const newFeed=new Map([["MSFT",{close:451,currency:"USD",session:"2026-12-07"}]]);
 assert.match(publicThesisTableRows(rows,records,new Map(),null,newFeed),/451,00 USD/);
 for(const change of [r=>delete r.currentCloseSource,r=>r.currentClose=-1,r=>r.currentCloseDate="2026-12-07",r=>r.currentCloseDate="2026-02-31"]){const bad=structuredClone(doc);change(bad.records[0]);assert.throws(()=>verifyPublicTheses(bad));}
});


test("Watchlist fits desktop width, preserves all columns on narrow screens and shades odd rows",()=>{
 const css=readFileSync(new URL("../styles.css",import.meta.url),"utf8");
 const widths=[...css.matchAll(/\.thesis-public-table th:nth-child\(\d+\)\{width:([\d.]+)%;min-width:0\}/g)].map(m=>Number(m[1]));
 assert.equal(widths.length,15);
 for(const [i,label] of ["Bear 5a","Central 5a","Bull 5a","Éxito extraordinario · CAGR"].entries())
  assert.ok(css.includes('td:nth-child('+(5+i)+')::before{content:"'+label+'"}'));
 assert.ok(Math.abs(widths.reduce((a,b)=>a+b,0)-100)<1e-8);
 assert.match(css,/\.thesis-public-table tbody tr:nth-child\(odd\)>td\{background:#edf2f7\}/);
 assert.match(css,/\.thesis-public-table tbody tr:nth-child\(even\)>td\{background:#fff\}/);
 assert.match(css,/\.thesis-public-table\{max-height:none;overflow:visible\}/);
 assert.equal((css.match(/\.thesis-public-table td:nth-child\(\d+\)::before\{content:/g)||[]).length,15);
 assert.doesNotMatch(css,/min-width:2390px/);
});

test("Experimental MIDAS assistant is paused without loading an iframe or launcher module",()=>{
 const html=readFileSync(new URL("../index.html",import.meta.url),"utf8");
 const css=readFileSync(new URL("../styles.css",import.meta.url),"utf8");
 assert.match(html,/id="ai-launcher" hidden>/);
 assert.match(html,/id="ai-panel"[^>]*hidden>/);
 assert.doesNotMatch(html,/<script[^>]+src="\.\/src\/assistant-launcher\.mjs/);
 assert.doesNotMatch(html,/<iframe[^>]+\ssrc=/);
 assert.match(css,/\.ai-launcher\[hidden\],\.ai-panel\[hidden\]\{display:none!important\}/);
});

test("9.10.1 explains an unmodelled HIMS case without assigning Bull, the plan or zero",async()=>{
 const {verifyPublicTheses,publicThesisTableRows,publicThesisCsv,orderedThesisRows}=await import("../src/public-theses.mjs");
 const {reviseRecord94,renderThesisFramework}=await import("../src/thesis-report.mjs");
 const doc=JSON.parse(readFileSync(new URL("../data/public-theses.json",import.meta.url)));
 const hims=reviseRecord94(doc.records.find(r=>r.ticker==="HIMS"));
 delete hims.extraordinaryTarget;
 delete hims.extraordinaryCagr;
 hims.extraordinaryStatus="not_modelled";
 hims.extraordinaryNote="Falta justificar el margen frente al alcista y financiar el crecimiento.";
 const naut=doc.records.find(r=>r.ticker==="NAUT");
 const check=record=>verifyPublicTheses({...doc,records:doc.records.map(r=>r.ticker===record.ticker?record:r)});
 check(hims);
 assert.equal(hims.extraordinaryStatus,"not_modelled");
 assert.match(hims.extraordinaryNote,/alcista.*financiar/);
 assert.equal(hims.extraordinaryCagr,undefined);
 assert.equal(hims.extraordinaryTarget,undefined);
 const records=new Map([["HIMS",hims],["NAUT",naut]]),rows=[{issuer:hims},{issuer:naut}],local=new Map();
 const table=publicThesisTableRows([rows[0]],records,local);
 const cell=table.match(/<td class="number thesis-extraordinary".*?<\/td>/)[0];
 assert.match(cell,/>Sin estimar<.*panel=method#epigrafe-9-10-1.*Ver criterio/);
 assert.doesNotMatch(cell,/%|USD/);
 const [header,data]=publicThesisCsv(rows,records,local);
 for(const key of ["cagr_exito_extraordinario","objetivo_exito_extraordinario"])assert.equal(data[header.indexOf(key)],"N/D");
 assert.equal(data[header.indexOf("estado_exito_extraordinario")],"Sin estimar");
 assert.equal(data[header.indexOf("motivo_exito_extraordinario")],hims.extraordinaryNote);
 for(const asc of [false,true])assert.deepEqual(orderedThesisRows([...rows],records,local,"extraordinary",asc).map(r=>r.issuer.ticker),["NAUT","HIMS"]);
 const framework=renderThesisFramework();
 assert.match(framework,/id="epigrafe-9-10"[\s\S]*id="epigrafe-9-10-1"[^>]*><strong>9\.10\.1\. Éxito extraordinario<\/strong>[\s\S]*#sub-9-8[\s\S]*#table-sensitivity_grid[\s\S]*id="epigrafe-9-11"/);
 assert.equal((framework.match(/data-framework-subsection=/g)||[]).length,99);
 for(const f of ["RESEARCH_PROTOCOL","ARTIFACT_TEMPLATE","REPORT_STANDARD"])assert.match(readFileSync(new URL("../docs/THESIS_"+f+".md",import.meta.url),"utf8"),/9\.10\.1/);
 for(const patch of [{extraordinaryStatus:"otro"},{extraordinaryNote:""},{extraordinaryTarget:hims.bullTarget},{extraordinaryCagr:0},
  {extraordinaryCagr:hims.bullCagr,extraordinaryTarget:hims.bullTarget}])assert.throws(()=>check({...hims,...patch}));
 const sample={...hims,extraordinaryTarget:hims.bullTarget*1.1};
 delete sample.extraordinaryStatus;
 const years=(Date.parse(sample.targetDate)-Date.parse(sample.referenceDate))/(86400000*365.25);
 sample.extraordinaryCagr=100*((sample.extraordinaryTarget/sample.referencePrice)**(1/years)-1);
 check(sample);
 for(const patch of [{extraordinaryCagr:0},{extraordinaryTarget:0},{extraordinaryTarget:hims.bullTarget,extraordinaryCagr:hims.bullCagr},{targetDate:"2030-12-31"}])
  assert.throws(()=>check({...sample,...patch}));
});

test("Study list joins existing dossiers and identity-only candidates without importing valuations",async()=>{
 const {verifyPublicTheses,publicResearchRows,publicThesisTableRows,publicThesisCsv}=await import("../src/public-theses.mjs");
 const doc=JSON.parse(readFileSync(new URL("../data/public-theses.json",import.meta.url),"utf8"));
 verifyPublicTheses(doc);
 const records=new Map(doc.records.map(r=>[r.ticker,r]));
 const studyList=doc.study_list;
 const selected=publicResearchRows([],records,{studyList,onlyStudy:true});
 const dossiers=publicResearchRows([],records,{studyList,onlyDossiers:true});
 const all=publicResearchRows([],records,{studyList});
 assert.equal(dossiers.length,30);
 assert.deepEqual(new Set(dossiers.map(r=>r.issuer.ticker)),new Set(records.keys()));
 assert.equal(dossiers.filter(r=>r.pendingStudy).length,0);
 assert.equal(selected.length,38);
 assert.equal(selected.filter(r=>r.pendingStudy).length,33);
 assert.equal(all.length,63);
 assert.equal(new Set(all.map(r=>r.issuer.ticker)).size,all.length);
 assert.deepEqual(new Set(selected.map(r=>r.issuer.ticker)),new Set(studyList.map(r=>r.ticker)));
 const existing=selected.filter(r=>!r.pendingStudy);
 assert.deepEqual(existing.map(r=>r.issuer.ticker).sort(),["AMZN","META","MSFT","NFLX","NVDA"]);
 const candidate=selected.find(r=>r.issuer.ticker==="AZO");
 const local=new Map([["AZO",{base:99}]]);
 const html=publicThesisTableRows([candidate],records,local,null);
 assert.match(html,/Tesis pendiente/);
 assert.doesNotMatch(html,/view=thesis|99,00|undefined/);
 assert.equal(publicThesisCsv([candidate],records,local)[1][9],"N/D");
 const historical=publicThesisTableRows(selected.filter(r=>r.issuer.ticker==="ECIT"),records,new Map(),null);
 assert.match(historical,/Caso histórico/);
 assert.doesNotMatch(historical,/tradingview/);
 for(const invalid of [{ticker:"NEW",company:"Demo",market:"NYSE",baseCagr:23},{ticker:"MSFT",company:"Duplicate"},{ticker:"MSFT"},{ticker:"NEW",company:"https://example.invalid",market:"NYSE"}]){
  assert.throws(()=>verifyPublicTheses({...doc,study_list:[...studyList,invalid]}));
 }
});

test("HIMS 9.10.1 reproduces the separate price, CAGR, financing gap and counterfactuals",async()=>{
 const {himsExtraordinary,himsCommercialStress,reviseRecord94,renderHimsExtraordinary}=await import("../src/thesis-report.mjs");
 const {publicThesisTableRows,publicThesisCsv,verifyPublicTheses,orderedThesisRows}=await import("../src/public-theses.mjs");
 const doc=JSON.parse(readFileSync(new URL("../data/public-theses.json",import.meta.url)));
 const record=reviseRecord94(doc.records.find(r=>r.ticker==="HIMS"));
 const other=doc.records.find(r=>r.ticker==="NAUT");
 const {x,bull,plan,base,unit,breach,months,fixed,steady,capped,shocks,noVolume,noSavings,ref}=himsExtraordinary();
 const near=(a,b)=>assert.ok(Number.isFinite(a)&&Math.abs(a-b)<1e-8,a+" vs "+b);
 verifyPublicTheses({...doc,records:doc.records.map(r=>r.ticker===record.ticker?record:r)});
 for(const [p,v] of [[base,32.01323734050795],[plan,39.89176485471164],[bull,51.217068913893165]])near(p.price,v);
 near(record.baseTarget,base.price);near(record.priceFor15,base.entry);near(record.bullTarget,bull.price);
 assert.deepEqual(x.annual.map(y=>y.growth),[.19,.19,.19,.19,.13]);
 assert.deepEqual(bull.annual.map(y=>y.growth),[.19,.19,.17,.15,.13]);
 for(const [i,y] of x.annual.entries()){
  near(y.subs*12*y.arpu,y.sales);near(y.arpu,bull.annual[i].arpu);
  near(y.economic,y.nopat+y.da-y.investment-y.stock-y.working);
 }
 near(unit,381.174/(3*(2.891+2.788)/2));near(x.arpu*(1-x.gross),unit);
 near(x.flow*x.multiple,x.ev);near(x.price,(x.ev-x.net+x.paid)/x.titles);
 near(x.price,62.7217553502488);near(x.price,record.extraordinaryTarget);
 near(x.cagr*100,record.extraordinaryCagr);near(ref,record.referencePrice);
 const days=(Date.parse(record.targetDate)-Date.parse(record.referenceDate))/86400000;
 assert.equal(days,1853);near((x.price/ref)**(365.25/days)-1,x.cagr);
 near(x.grossRaised,298.9976606762633);near(x.titles,325.6163094897014);
 assert.equal(months.length,63);assert.ok(months.every(m=>Math.min(m.end,m.cash+.97*m.issue)>=199.999999));
 assert.equal(breach.date,"2027-06");near(breach.shortfall,72.58749121153863);
 assert.equal(breach.price,null);assert.equal(breach.cagr,null);
 near(fixed,59.53144221568497);near(steady,59.27450842952706);near(capped,61.314914496015895);
 near(noSavings.price,55.9638039625159);near(noVolume.price,57.4064455126824);near(shocks[2].price,bull.price);
 assert.ok(shocks.at(-1).price<bull.price&&shocks.at(-1).raised>x.grossRaised);
 const variants=himsCommercialStress(himsExtraordinary());
 near(variants.ticket.price,46.393494986613355);
 near(variants.ticket.arpu*(1-variants.ticket.gross),unit);
 near(variants.marketing.price,50.96701147926392);
 near(variants.marketing.marketing*variants.marketing.sales,x.marketing*x.sales);
 const html=renderHimsExtraordinary(true);
 assert.match(html,/id="sub-9-10-1" data-extraordinary-heading/);
 assert.equal((html.match(/<table[ >]/g)||[]).length,5);
 for(const v of ["62,72 USD","32,81 %","Sin fondos","39,28 MUSD","402,50 MUSD","Esto no genera caja","21,5108","J1110","J1131","fila 8","J123","J126","J134","9.079,70","729,84","61,31","59,27"])assert.ok(html.includes(v),v);
 const rows=[{issuer:record},{issuer:other}],map=new Map([["HIMS",record],["NAUT",other]]),local=new Map();
 for(const asc of [false,true])assert.deepEqual(orderedThesisRows([...rows],map,local,"extraordinary",asc).map(v=>v.issuer.ticker),asc?["NAUT","HIMS"]:["HIMS","NAUT"]);
 const table=publicThesisTableRows([rows[0]],map,local);
 assert.match(table,/thesis-extraordinary[^>]*>\+32,81 %<small[^>]*>62,72 USD<br><a [^>]+reports\/HIMS\/index\.html#sub-9-10-1[^>]*>Ver cálculo/);
 const [headers,values]=publicThesisCsv(rows,map,local);
 near(values[headers.indexOf("cagr_exito_extraordinario")],x.cagr*100);
 near(values[headers.indexOf("objetivo_exito_extraordinario")],x.price);
 assert.equal(values[headers.indexOf("estado_exito_extraordinario")],"Sensibilidad");
});
