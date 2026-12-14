import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {verifyFinancialSankeys,renderFinancialSankey} from "../src/financial-sankey.mjs";
import {renderThesisReport} from "../src/thesis-report.mjs";

const doc=JSON.parse(readFileSync(new URL("../data/financial-sankeys.json",import.meta.url),"utf8"));
const thesis=JSON.parse(readFileSync(new URL("../data/public-theses.json",import.meta.url),"utf8"));
const map=verifyFinancialSankeys(doc,new Set(thesis.records.map(x=>x.ticker)));

test("Every MIDAS company has a traceable audited/official Sankey slot",()=>{
 assert.equal(map.size,30);
 assert.equal(map.get("NVDA").status,"awaiting_official_statement");
 assert.deepEqual(map.get("NVDA").periods,[]);
 for(const ticker of ["RKLB","DUOL"]){
  assert.equal(map.get(ticker).status,"awaiting_official_statement");
  assert.deepEqual(map.get(ticker).periods,[]);
 }
 const verified=[...map.values()].filter(c=>c.periods.length).map(c=>c.ticker).sort();
 assert.deepEqual(verified,["ADBE","AMZN","CAT","META","MSFT","NFLX","NOVT","NVEC","PLTR","SYM"]);
 assert.equal([...map.values()].filter(c=>c.status==="awaiting_official_statement").length,20);
 for(const company of map.values()){
  const out=renderFinancialSankey(company);
  if(company.periods.length){
   assert.match(out,/<svg role="img"/);
   assert.match(out,/ORIGEN DE LOS INGRESOS/);
   assert.match(out,/Ingresos consolidados/);
   assert.match(out,/Conciliación de ingresos por/);
   assert.match(out,/Conciliación exacta del resultado operativo/);
   assert.match(out,/Documento oficial/);
   assert.doesNotMatch(out,/(?:NaN|Infinity|undefined|href="http:)/);
   for(const period of company.periods){
    const total=period.expenses.reduce((s,x)=>s+x.value,0)+period.operating_income;
    assert.ok(Math.abs(total-period.revenue)<=.006,company.ticker);
    assert.ok(period.source.url.startsWith("https://"));
    assert.equal(Math.round(period.revenue_sources.reduce((a,o)=>a+o.value,0)*1000),Math.round(period.revenue*1000));
    assert.ok(period.revenue_sources.length>=2);
   }
  }else{
   assert.match(out,/Desglose oficial pendiente de verificar/);
   assert.doesNotMatch(out,/<svg/);
  }
 }
});

test("Annual and quarterly periods stay separate, and no prices or estimates enter flows",()=>{
 const m=map.get("MSFT");
 const latest=renderFinancialSankey(m);
 assert.match(latest,/Q1 FY2027/);
 assert.match(latest,/92\.279 M USD/);
 assert.match(latest,/45\.915 M USD/);
 assert.match(latest,/financial-sankey-period/);
 const annual=renderFinancialSankey(m,"2026FY");
 assert.match(annual,/FY2026/);
 assert.match(annual,/331\.839 M USD/);
 assert.match(annual,/155\.237 M USD/);
 assert.match(annual,/No mezclar con flujos de caja ni con CAGR de las tesis/);
 const small=map.get("PLTR");
 assert.match(renderFinancialSankey(small),/1414,015 M USD/);
 assert.match(renderFinancialSankey(map.get("META")) ,/cargo judicial extraordinario/);
});

test("SYM renders the audited FY2026 income statement reconciled to its SEC filing",()=>{
 const sym=map.get("SYM");
 const [p]=sym.periods;
 assert.equal(p.period_end,"2026-09-26");
 assert.equal(p.kind,"annual_audited");
 assert.equal(p.revenue,2804.909);
 assert.equal(p.operating_income,100.226);
 assert.equal(p.net_income,132.788);
 assert.deepEqual(p.revenue_sources.map(x=>x.value),[2618.237,51.574,135.098]);
 assert.deepEqual(p.expenses.map(x=>x.value),[2184.875,175.813,343.995]);
 assert.match(p.source.url,/\b000183724026000049\/sym-20260926\.htm$/);
 const html=renderFinancialSankey(sym);
 assert.match(html,/<svg role="img"/);
 assert.match(html,/100,226 M USD/);
 assert.match(html,/Servicios operativos/);
 assert.match(html,/reestructuración/);
 const labels=[...html.matchAll(/class="financial-sankey-name" x="951" y="([0-9.]+)"/g)]
  .map(match=>Number(match[1]));
 assert.equal(labels.length,4);
 assert.ok(labels.slice(1).every((y,i)=>y-labels[i]>=34));
 assert.doesNotMatch(html,/Desglose oficial pendiente/);
 const compact=html.match(/<svg[^>]*class="financial-sankey-compact"[^>]*>([\s\S]*?)<\/svg>/)?.[1];
 assert.ok(compact,"SYM must render its mobile Sankey");
 const ribbons=[...compact.matchAll(/<g><title>(.*?)<\/title>[\s\S]*?<rect [^>]*width="([0-9.]+)"/g)];
 assert.equal(ribbons.length,p.revenue_sources.length+p.expenses.length+1);
 const inbound=ribbons.slice(0,p.revenue_sources.length);
 const outbound=ribbons.slice(p.revenue_sources.length);
 for(const side of [inbound,outbound]){
  assert.ok(Math.abs(side.reduce((sum,ribbon)=>sum+Number(ribbon[2]),0)-248)<.02);
 }
 assert.match(outbound.at(-1)[1],/Resultado operativo · 100,226 M USD/);
});

test("Wrong issuer, bad source, negative expense and nonreconciling figures fail closed",()=>{
 const copy=structuredClone(doc);copy.companies[0].periods[0].operating_income++;
 assert.throws(()=>verifyFinancialSankeys(copy,new Set(thesis.records.map(x=>x.ticker))),/Descuadre/);
 const badOrigin=structuredClone(doc);badOrigin.companies[0].periods[0].revenue_sources[0].value+=1;
 assert.throws(()=>verifyFinancialSankeys(badOrigin,new Set(thesis.records.map(x=>x.ticker))),/Descuadre de ingresos por origen/);
 const wrong=structuredClone(doc);wrong.companies[0].ticker="FAKE";
 assert.throws(()=>verifyFinancialSankeys(wrong,new Set(thesis.records.map(x=>x.ticker))));
 const bad=structuredClone(doc);bad.companies[0].periods[0].source.url="https://random.example.com/123";
 assert.throws(()=>verifyFinancialSankeys(bad,new Set(thesis.records.map(x=>x.ticker))));
 const badOther=structuredClone(doc);badOther.companies[0].periods[0].expenses[0].value=-1;
 assert.throws(()=>verifyFinancialSankeys(badOther,new Set(thesis.records.map(x=>x.ticker))));
});

test("All reports display the same finance chapter, and no missing issuer gets fake numbers",()=>{
 for(const record of thesis.records){
  const html=renderThesisReport(record,null,map.get(record.ticker));
  assert.equal((html.match(/class="thesis-report-section"/g)||[]).length,13);
  assert.equal((html.match(/data-canonical-epigraph="/g)||[]).length,99);
  assert.match(html,/id="report-competition"/);
  assert.match(html,/id="report-calculations"/);
  assert.match(html,/id="report-financial"/);
  if(!map.get(record.ticker).periods.length)assert.match(html,/Desglose oficial pendiente/);
  else assert.match(html,/financial-sankey-canvas/);
 }
 const page=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 assert.match(page,/state\.financialSankeys=verifyFinancialSankeys/);
 assert.match(page,/financial-sankey-period/);
 assert.match(page,/financialPeriodByTicker\.set/);
 const html=readFileSync(new URL("../index.html",import.meta.url),"utf8");
 assert.match(html,/financial-sankey\.css/);
 const workflow=readFileSync(new URL("../.github/workflows/pages.yml",import.meta.url),"utf8");
 assert.match(workflow,/data\/financial-sankeys\.json/);
 assert.match(workflow,/src\/financial-sankey\.mjs/);
});


test("NAUT retains the precommercial financial view after the central valuation",()=>{const record=thesis.records.find(x=>x.ticker==="NAUT");assert.ok(record);assert.equal(record.baseTarget,0.276);assert.equal(record.baseCagr,-35.16);assert.equal(map.get("NAUT").periods.length,0);assert.doesNotMatch(renderFinancialSankey(map.get("NAUT")),/<svg/);});

test("NVEC and NOVT reconcile official sources and keep the accounting period visible",()=>{
 const nvec=map.get("NVEC");
 const latest=nvec.periods.find(p=>p.id==="2027Q2");
 assert.deepEqual(latest.revenue_sources.map(x=>x.value),[5.575282,0.259420]);
 assert.equal(latest.revenue,5.834702);
 assert.equal(latest.operating_income,3.206238);
 assert.equal(latest.net_income,3.173159);
 assert.match(renderFinancialSankey(nvec),/nvec-20260930_10q/);
 const nvecAnnual=renderFinancialSankey(nvec,"2026FY");
 assert.match(nvecAnnual,/26,331 M USD/);
 assert.match(nvecAnnual,/nvec-20260331_10k/);
 assert.match(renderFinancialSankey(map.get("NOVT")),/980,6 M USD/);
 const cloudflare=renderFinancialSankey(map.get("NET"));
 assert.match(cloudflare,/cloud-20260930/);
 assert.doesNotMatch(cloudflare,/<svg/);
 const copy=structuredClone(doc);
 copy.companies.find(c=>c.ticker==="NET").context_source.url="https://drive.google.com/private";
 assert.throws(()=>verifyFinancialSankeys(copy,new Set(thesis.records.map(x=>x.ticker))),/Referencia financiera no válida/);
});
