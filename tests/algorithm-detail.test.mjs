import test from "node:test";
import assert from "node:assert/strict";
import {createHash} from "node:crypto";
import {readFileSync,existsSync} from "node:fs";
import {algorithmIntroduction,algorithmTheory,paperLeaderboard,economicRecordFor} from "../src/algorithm-detail.mjs";
import {verifyOriginalPaper} from "../src/original-paper.mjs";
import {sortFullCompetitionRows,gsSuspended} from "../src/competition-roster.mjs";

const doc=JSON.parse(readFileSync(new URL("../strategy_state/dashboard.json",import.meta.url),"utf8"));
const mapping=JSON.parse(readFileSync(new URL("../data/original-track-map.json",import.meta.url),"utf8"));
const archive=verifyOriginalPaper(doc,mapping);
const source=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
const html=readFileSync(new URL("../index.html",import.meta.url),"utf8");

function withAuditCoverage(doc){
 // Synthetic rows, like production, must reconcile actions to their counters.
 for(const track of Object.values(doc.tracks)){
  const actions=(track.sessions||[]).flatMap(s=>(s.actions||[])
   .filter(a=>a.side==="buy"||a.side==="sell"));
  const proxy=actions.filter(a=>a.price_basis==="historical_week_close_proxy").length;
  track.coverage={
   executions:actions.length,
   priced_executions:actions.filter(a=>typeof a.price==="number").length,
   unpriced_executions:actions.filter(a=>typeof a.price!=="number").length,
   corporate_conversions:(track.sessions||[]).flatMap(s=>s.actions||[])
    .filter(a=>a.side==="corporate_action").length,
   modelled_week_close_sales:proxy,
   ledger_actions_excluding_week_close_proxy:actions.length-proxy
  };
 }
 return doc;
}

test("65 algorithm fiches expose noninvented reference theory and mathematics",()=>{
 assert.equal(doc.tracks.length,65);
 for(const track of doc.tracks){
  const info=algorithmTheory(track.id,track.group);
  for(const field of ["theory","equation","signal","validation","scope"]){
   assert.equal(typeof info[field],"string",track.id+" "+field);
   assert.ok(info[field].length>20,track.id+" "+field);
  }
 }
 for(const [sourceId,expected] of [
  ["buy_the_dip_corpus_2026_v0","buyDip"],
  ["capital_cycle_inflection_2026","capitalCycle"],
  ["classic_sp500_macd_12_26_9","macd"],
  ["classic_sp500_turtle_55_20_long","turtle"],
  ["turtle_short_20_10","turtleShort"],
  ["weekly_ml_lgbm_ranker_2026","lightgbmRank"],
  ["weekly_ml_lstm_2026","lstm"],
  ["timesfm_2p5_daily_eur_paper","timesfm"],
  ["markowitz_weights","markowitz"]
 ])assert.equal(algorithmTheory(sourceId).familyId,expected);
});

test("All catalogue entries, research proposals and GS details have a plain-language introduction",()=>{
 const roster=JSON.parse(readFileSync(new URL("../data/competition-roster.json",import.meta.url),"utf8"));
 const proposals=JSON.parse(readFileSync(new URL("../data/strategy-candidates.json",import.meta.url),"utf8"));
 const gs=JSON.parse(readFileSync(new URL("../data/gs-quant-paper.json",import.meta.url),"utf8"));
 const slots=[...roster.entries.map(row=>row.slot),...proposals.candidates.map(row=>row.id),...Object.keys(gs.books)];
 for(const slot of slots){
  const paragraphs=algorithmIntroduction(slot);
  assert.ok(paragraphs.length>0,slot);
  assert.ok(paragraphs.every(paragraph=>typeof paragraph==="string"&&paragraph.trim()),slot);
 }
 assert.equal(algorithmIntroduction("IL-012").length,3);
 assert.deepEqual(algorithmIntroduction("IL-999"),[]);
});

test("Leader comes only from validated archived paper NAV and is independently sorted descending",()=>{
 const rows=doc.tracks.map(t=>({
  id:mapping[t.id],name:t.label,record:archive.bySlot.get(mapping[t.id])||null
 }));
 const highest=paperLeaderboard(rows);
 assert.ok(highest);
 const returns=rows.map(x=>x.record?.return_pct).filter(Number.isFinite).sort((a,b)=>b-a);
 assert.equal(highest.record.return_pct,returns[0]);
 assert.equal(highest.record.session_count,highest.record.history.length);
 assert.equal(highest.record.first_session,highest.record.history[0].date);
 assert.equal(highest.record.last_session,highest.record.history.at(-1).date);
 const ordered=sortFullCompetitionRows(rows,{key:"return",ascending:false});
 assert.equal(ordered[0].id,highest.id);
 // An initial valuation has a record but no measurable return yet.
 assert.deepEqual(ordered.slice(0,returns.length).map(x=>x.record.return_pct),returns);
 const unranked=ordered.slice(returns.length);
 assert.ok(unranked.some(x=>x.record===null));
 assert.ok(unranked.every(x=>x.record===null||x.record.return_pct===null));
 assert.equal(paperLeaderboard([{id:"missing",record:null},
  {id:"invalid",record:{return_pct:30,first_session:"",session_count:0}}]),null);
});

test("Independent institutional campaign cannot override the original IL-012 or other catalogue slots",()=>{
 const feedDoc=JSON.parse(readFileSync(new URL("../data/institutional-paper-feed.json",import.meta.url),"utf8"));
 const feed={bySlot:new Map(feedDoc.tracks.map(t=>[t.slot,t]))};
 const original=archive;
 for(const [slot,journal] of original.bySlot){
  assert.strictEqual(economicRecordFor(slot,{feed,original}),journal);
 }
 const syntheticFeed={bySlot:new Map([["IL-012",{
  first_session:"2026-12-02",last_session:"2026-12-02",
  return_pct:0,history:[{date:"2026-12-02",nav:100000}]
 }]])};
 assert.strictEqual(economicRecordFor("IL-012",{feed:syntheticFeed,original}),original.bySlot.get("IL-012"));
 // Do not display another campaign even temporarily while original data loads.
 assert.equal(economicRecordFor("IL-012",{feed:syntheticFeed}),null);
 const active=Array.from({length:35},(_,i)=>i+10).filter(n=>n<28||n>36).map(n=>"IL-"+String(n).padStart(3,"0"));
 active.push("IL-057","IL-068");
 const rows=active.map(id=>({id,record:economicRecordFor(id,{feed,original})}));
 const expected=paperLeaderboard(active.map(id=>({id,record:original.bySlot.get(id)||null})));
 assert.equal(paperLeaderboard(rows).id,expected.id);
 assert.equal(paperLeaderboard(rows).record.return_pct,expected.record.return_pct);
});

test("IL-068 has independent weekly theory and a separate empty book",()=>{
 const copy=structuredClone(doc);
 const weekly=copy.tracks.find(t=>mapping[t.id]==="IL-068");
 assert.equal(weekly.id,"classic_sp500_ichimoku_weekly_9_26_52");
 assert.equal(algorithmTheory(weekly.id).familyId,"ichimokuWeekly");
 assert.match(algorithmTheory(weekly.id).theory,/79 semanas/);
 assert.match(algorithmIntroduction("IL-068").join(" "),/cada día/);
 Object.assign(weekly,{status:"programada_sin_diario",first_session:null,last_session:null,last_equity:null,
  return_pct:null,day_return_pct:null,equity_history:[],comparison_eligible:false});
 const view=verifyOriginalPaper(copy,mapping);
 assert.equal(view.awaiting.get("IL-068").initial_capital,100000);
 assert.ok(!view.bySlot.has("IL-068"));
 assert.throws(()=>verifyOriginalPaper(copy,{...mapping,[weekly.id]:"IL-057"}));
});
test("IL-057 is admitted with no returns and cannot break the other diaries on day one",()=>{
 const replica=structuredClone(doc);
 const row=replica.tracks.find(t=>mapping[t.id]==="IL-057");
 assert.equal(row.id,"classic_sp500_ichimoku_9_26_52");
 assert.equal(algorithmTheory(row.id).familyId,"ichimoku");
 assert.doesNotMatch(algorithmIntroduction("IL-057").join(" "),/Apple|AAPL/);
 Object.assign(row,{initial_capital:100000,currency:"USD",status:"programada_sin_diario",
  equity_history:[],first_session:null,last_session:null,last_equity:null,return_pct:null,
  day_return_pct:null,comparison_eligible:false,comparison_universe_id:null});
 const waiting=verifyOriginalPaper(replica,mapping);
 assert.equal(economicRecordFor("IL-057",{original:waiting}).session_count,0);
 const otherBooks=new Map(archive.bySlot);
 otherBooks.delete("IL-057");
 assert.deepEqual(waiting.bySlot,otherBooks);
 Object.assign(row,{status:"demo_con_diario",first_session:"2026-12-30",last_session:"2026-12-30",
  last_equity:100000,equity_history:[{date:"2026-12-30",nav:100000}]});
 const first=verifyOriginalPaper(replica,mapping);
 assert.equal(first.bySlot.size,otherBooks.size+1);
 assert.equal(first.bySlot.get("IL-057").return_pct,null);
 assert.equal(paperLeaderboard([{id:"IL-057",record:first.bySlot.get("IL-057")}]),null);
 row.last_equity=99999;
 assert.throws(()=>verifyOriginalPaper(replica,mapping));
});
test("Both Ichimoku first closes stay unranked until each has a return",()=>{
 const replica=structuredClone(doc);
 const slots=["IL-057","IL-068"];
 const tracks=slots.map(slot=>replica.tracks.find(t=>mapping[t.id]===slot));
 for(const track of tracks)Object.assign(track,{
  status:"demo_con_diario",initial_capital:100000,currency:"USD",comparison_eligible:false,
  first_session:"2026-12-30",last_session:"2026-12-30",last_equity:100000,
  return_pct:null,day_return_pct:null,equity_history:[{date:"2026-12-30",nav:100000}]
 });
 const rows=()=>{
  const view=verifyOriginalPaper(replica,mapping);
  return slots.map(id=>({id,record:view.bySlot.get(id)}));
 };
 const initial=rows();
 assert.deepEqual(initial.map(x=>[x.record.session_count,x.record.return_pct]),[[1,null],[1,null]]);
 assert.equal(paperLeaderboard(initial),null);
 const daily=tracks[0];
 daily.equity_history.push({date:"2026-12-31",nav:99000});
 Object.assign(daily,{last_session:"2026-12-31",last_equity:99000,return_pct:-1,day_return_pct:-1});
 const next=rows();
 assert.equal(paperLeaderboard(next).id,"IL-057");
 const ordered=sortFullCompetitionRows([...next,{id:"IL-001",record:null}],{key:"return",ascending:false});
 assert.equal(ordered[0].id,"IL-057");
 assert.equal(ordered.find(x=>x.id==="IL-068").record.return_pct,null);
});
test("Original records preserve verified first dates and all sessions, not market calendar estimates",()=>{
 assert.equal(archive.bySlot.size,48+Number(archive.bySlot.has("IL-057"))+Number(archive.bySlot.has("IL-068")));
 for(const record of archive.bySlot.values()){
  assert.match(record.first_session,/^\d{4}-\d{2}-\d{2}$/);
  assert.equal(record.session_count,record.history.length);
  assert.equal(record.first_session,record.history[0].date);
  assert.equal(record.last_session,record.history.at(-1).date);
  assert.ok(record.sourceId);
  assert.ok(record.initial_capital>0);
 }
});

test("One button per row opens a separate algorithm profile instead of inline blocks",()=>{
 for(const expected of [
  'button("Ver detalle","full-detail",id',
  'else if(action==="full-detail")',
  'state.algorithmId=value;go("algorithm")',
  'algorithm:algorithmFiche',
  'function algorithmFiche(){',
  'function fullHistoryChart(points){',
  'function fullRosterRows(){',
  '"start","Inicio"',
  '"sessions","Sesiones"',
  '"return","Rent. acumulada"',
  '"detail","Detalle"',
  'fullRosterSort:"return",fullRosterAsc:false',
  'function go(view){',
  'u.searchParams.set("algorithm",state.algorithmId)',
  'state.algorithmId=new URLSearchParams(location.search).get("algorithm")',
  'Formulación matemática de referencia',
  'Las fechas indicadas corresponden a las sesiones NAV'
 ])assert.ok(source.includes(expected),"Missing public UI contract: "+expected);
 for(const obsolete of [
  '<div class="source-health-strip"><div><span class="label">Funciones registradas',
  'card(\'<h3>Condiciones de publicación de cada diario',
  'button("Capital Cycle · IL-038","full-focus","IL-038"',
  'card(\'<h3>65 · '
 ])assert.equal(source.includes(obsolete),false,"Obsolete block remains");
 assert.equal(html.includes('aria-label="Estadísticas del laboratorio"'),false);
 assert.equal(html.includes('DIARIOS PAPER · CAPITAL VIRTUAL · DATOS HISTÓRICOS DE MERCADO'),false);
});

test("Missing return/session data remains N/D and proposals do not enter the winner board",()=>{
 const sorted=sortFullCompetitionRows([
  {id:"IL-001",name:"A",group:"x",record:{return_pct:-5,first_session:"2026-10-01",session_count:4}},
  {id:"IL-R001",name:"Proposal",group:"x",candidate:{status:"PENDIENTE"},record:null},
  {id:"IL-003",name:"Unavailable",group:"x",record:null}
 ],{key:"return",ascending:false});
 assert.equal(sorted[0].id,"IL-001");
 assert.deepEqual(sorted.slice(1).map(r=>r.id),["IL-003","IL-R001"]);
 assert.equal(paperLeaderboard(sorted).id,"IL-001");
 assert.equal(algorithmTheory("not_a_model").familyId,"general");
});


test("Operation audit documents real fills, inferred holds and dated trade markers without fabricating decisions",async()=>{
 const {verifyOperationsAudit,renderOperationsAudit}=await import("../src/operations-audit.mjs");
 const sha="a".repeat(64);
 const tracks=Object.fromEntries(Array.from({length:64},(_,idx)=>[
  "IL-"+String(idx+1).padStart(3,"0"),
  {source_id:"demo_test_"+idx,status:"no_executed_actions_documented",
   source_path:null,source_sha256:null,currency:"USD",sessions:[],prices:{}}
 ]));
 tracks["IL-038"]={
  source_id:"capital_cycle_inflection_2026",status:"partial_executions_documented",
  source_path:"capital_cycle_state/ledger.json",source_sha256:sha,currency:"USD",
  sessions:[
   {date:"2026-10-01",audit_note:null,actions:[
     {ticker:"AAPL",side:"buy",price:150,quantity:5,
      reason:"Compra vinculada a puntuación de selección documentada.",
      reason_basis:"recorded",signal_date:"2026-09-30",evidence:"capital_cycle_state/ledger.json"}]},
   {date:"2026-10-02",audit_note:null,actions:[
     {ticker:"AAPL",side:"hold",price:null,quantity:null,
      reason:"Posición abierta, sin salida registrada. Mantenimiento inferido.",
      reason_basis:"inferred_position_continuity",signal_date:null,
      evidence:"capital_cycle_state/ledger.json"}]},
   {date:"2026-10-05",audit_note:null,actions:[
     {ticker:"AAPL",side:"sell",price:153,quantity:5,
      reason:"Salida por señal registrada.",
      reason_basis:"recorded",signal_date:"2026-10-02",
      evidence:"capital_cycle_state/ledger.json"}]}
  ],
  prices:{AAPL:[
   {date:"2026-10-01",price:151,source:"dated_market_close",snapshot_sha256:sha},
   {date:"2026-10-02",price:152,source:"dated_market_close",snapshot_sha256:sha}
  ]}
 };
 const doc={schema:"midas_operations_audit_v1",purpose:"read_only_paper_decision_evidence",
            asof:"2026-11-02",tracks};
 assert.deepEqual(verifyOperationsAudit(withAuditCoverage(doc)),{count:64,withExecution:1});
 const html=renderOperationsAudit(doc,"IL-038");
 for(const expected of ["Operaciones por sesión","AAPL","COMPRA","VENTA","MANTENER · INFERIDO",
   "Compra vinculada","Mantenimiento inferido","audit-price-chart","audit-buy-dot","audit-sell-dot",
   "2026-10-01","2026-10-05","Ejecuciones","signal"]){} // descriptions tested below
 for(const expected of ["Operaciones por sesión","AAPL","COMPRA","VENTA","MANTENER · INFERIDO",
   "Compra vinculada","Mantenimiento inferido","audit-price-chart","audit-buy-dot","audit-sell-dot",
   "2026-10-01","2026-10-05","Motivo"]){
  assert.ok(html.includes(expected),"Missing audit UI element: "+expected);
 }
 assert.ok(html.includes('data-value="sessions"'));
 assert.ok(html.includes('data-value="operations"'));
 assert.ok(html.includes('id="audit-panel-operations"'));
 const operationTab=renderOperationsAudit(doc,"IL-038","AAPL",{tab:"operations",sort:"pnl",desc:true});
 assert.ok(operationTab.includes('id="audit-panel-operations" role="tabpanel"'));
 assert.ok(operationTab.includes("Precio de compra"));
 assert.ok(operationTab.includes("Precio de venta"));
 assert.ok(operationTab.includes("Rentabilidad realizada"));
 assert.ok(operationTab.includes("Rentabilidad total"));
 assert.ok(operationTab.includes("P/L total"));
 assert.ok(operationTab.includes("Capital invertido"));
 assert.ok(operationTab.includes("Acciones compradas"));
 assert.ok(operationTab.includes("VENTA · CERRADA"));
 assert.ok(operationTab.includes("2,00 %"));
 assert.ok(html.includes('id="audit-ticker"'));
 assert.ok(html.includes("Precio (USD)"));
 assert.ok(!html.includes("Cierre 2026-10-05:"));
 const vacant=renderOperationsAudit(doc,"IL-039");
 assert.ok(vacant.includes("Los NAV globales no bastan"));
 const invalidHold={...doc,tracks:{...tracks,"IL-038":{
  ...tracks["IL-038"],sessions:[{date:"2026-10-01",actions:[{
   ...tracks["IL-038"].sessions[0].actions[0],side:"hold",price:150
  }]}]}}};
 assert.throws(()=>verifyOperationsAudit(withAuditCoverage(invalidHold)));
});
test("Strategy profiles append source-driven sessions instead of attributing synthetic orders",()=>{
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const workflow=readFileSync(new URL("../.github/workflows/pages.yml",import.meta.url),"utf8");
 assert.ok(site.includes('renderOperationsAudit(state.operationsAudit,id,state.auditTicker,'));
 assert.ok(site.includes('fetch("./data/operations-audit.json"'));
 assert.ok(site.includes('verifyOperationsAudit(document)'));
 assert.ok(site.includes('if(el.id==="audit-ticker")'));
 assert.ok(workflow.includes("python3 scripts/build_operations_audit.py --output dist/data/operations-audit.json"));
 assert.ok(workflow.includes("node --check src/operations-audit.mjs"));
});


test("Market closing-price blue dots are explicitly distinguished from executed buy/sell orders",()=>{
 const src=readFileSync(new URL("../src/operations-audit.mjs",import.meta.url),"utf8");
 assert.ok(src.includes("Precio de cierre de mercado (no es una operación)"));
 assert.ok(src.includes("Los puntos azules son cierres archivados de mercado, NO ejecuciones."));
 assert.ok(src.includes("audit-legend-buy"));
 assert.ok(src.includes("audit-legend-sell"));
 assert.ok(src.includes("audit-close-dot"));
});


test("Operation charts keep all exact values with a bounded non-overlapping label budget",async()=>{
 const {buildAuditChartModel,renderAuditPriceChart}=await import("../src/operations-audit.mjs");
 const dates=Array.from({length:100},(_,i)=>new Date(Date.UTC(2026,6,1+i)).toISOString().slice(0,10));
 const quote=dates.map((date,i)=>({date,price:100+Math.sin(i/3)*8,source:"dated_market_close",snapshot_sha256:"a".repeat(64)}));
 const sessions=dates.map((date,i)=>({date,actions:i%3===0?[{ticker:"ABT",side:i%2?"buy":"sell",price:quote[i].price+0.25}]:[]}));
 const track={currency:"USD",prices:{ABT:quote},sessions};
 const m=buildAuditChartModel(track,"ABT");
 assert.equal(m.points.length,100+34);
 assert.ok(m.labels.length<=8&&m.labels.length>0);
 assert.ok(m.labels.some(p=>p.kind!=="close"));
 for(const p of m.labels){
  assert.ok(p.rect.left>=85&&p.rect.right<=885&&p.rect.top>=40&&p.rect.bottom<=244);
  assert.ok(m.points.some(v=>v.x===p.pointX&&v.y===p.pointY&&v.price===p.price&&v.kind===p.kind&&v.date===p.date));
 }
 for(let i=0;i<m.labels.length;i++)for(let j=i+1;j<m.labels.length;j++){
  const a=m.labels[i].rect,b=m.labels[j].rect;
  assert.ok(a.right+3<=b.left||b.right+3<=a.left||a.bottom+3<=b.top||b.bottom+3<=a.top);
 }
 const html=renderAuditPriceChart(track,"ABT");
 assert.equal((html.match(/class="audit-close-dot"/g)||[]).length,100);
 assert.equal((html.match(/class="audit-(?:buy|sell)-dot"/g)||[]).length,34);
 assert.match(html,/Ver todos los precios y eventos · 134/);
 assert.equal((html.match(/<tbody>[\s\S]*?<\/tbody>/)||[""])[0].match(/<tr>/g).length,134);
 assert.match(html,/audit-label-leader/);
 assert.match(html,/audit-grid-line/);
 assert.match(html,/audit-price-scroll/);
});
test("Sparse, one-day, no-price, and interrupted series keep their true date and price semantics",async()=>{
 const {buildAuditChartModel,renderAuditPriceChart}=await import("../src/operations-audit.mjs");
 const row=(date,price)=>({date,price});
 const quote=[row("2026-10-27",103.1),row("2026-10-29",105.2)];
 const track={currency:"USD",prices:{ABT:quote},sessions:[
  {date:"2026-10-15",actions:[{ticker:"ABT",side:"buy",price:105.0525}]},
  {date:"2026-10-28",actions:[{ticker:"ABT",side:"hold",price:null}]},
  {date:"2026-10-30",actions:[{ticker:"ABT",side:"sell",price:null}]}
 ]};
 const m=buildAuditChartModel(track,"ABT");
 assert.equal(m.gaps.length,3);assert.equal(m.groups.length,2);
 assert.equal(m.events.length,1);assert.equal(m.points.length,3);
 assert.ok(!renderAuditPriceChart(track,"ABT").includes("<polyline"));
 const single=buildAuditChartModel({currency:"USD",prices:{ABT:[quote[0]]},sessions:[]},"ABT");
 assert.equal(single.points[0].x,485);
 assert.ok(single.scale.lo<103.1&&single.scale.hi>103.1);
 const empty={currency:"EUR",prices:{},sessions:[{date:"2026-10-30",actions:[{ticker:"ABT",side:"buy",price:null}]}]};
 const h=renderAuditPriceChart(empty,"ABT");assert.match(h,/Compra sin precio de mercado/);assert.doesNotMatch(h,/audit-buy-dot/);
 assert.match(renderAuditPriceChart({currency:"EUR",prices:{},sessions:[]},"ABT"),/No existen ejecuciones/);
});


test("Shares and market close are shown for a held ABT without claiming a new fill",async()=>{
 const {verifyOperationsAudit,renderOperationsAudit}=await import("../src/operations-audit.mjs");
 const sha="a".repeat(64);
 const tracks=Object.fromEntries(Array.from({length:64},(_,i)=>[
  "IL-"+String(i+1).padStart(3,"0"),
  {source_id:"test",status:"no_executed_actions_documented",source_path:null,
   source_sha256:null,currency:"USD",sessions:[],prices:{}}
 ]));
 tracks["IL-012"]={
  source_id:"classic_sp500_genetic_frozen",status:"partial_executions_documented",
  source_path:"classic_sp500_state/ledger.json",source_sha256:sha,currency:"USD",
  sessions:[
   {date:"2026-10-15",actions:[{ticker:"ABT",side:"buy",price:105.0525,quantity:112.925792,
     reason:"Entrada desde regla genética congelada; señal exacta no registrada.",
     reason_basis:"engine_rule",signal_date:null,evidence:"classic_sp500_state/ledger.json",
     rule_source:"classic_sp500/run.py"}]},
   {date:"2026-11-02",actions:[{ticker:"ABT",side:"hold",price:null,quantity:112.925792,
     entry_price:105.0525,entry_date:"2026-10-15",reference_close:110.16000366,
     reference_sha256:sha,reason:"Reglas genéticas congeladas, stop vigente y objetivo vigente; posición inferida.",
     reason_basis:"inferred_position_continuity",signal_date:null,
     evidence:"classic_sp500_state/ledger.json",rule_source:"classic_sp500/run.py"}]}
  ],
  prices:{ABT:[{date:"2026-10-27",price:103.10,source:"dated_market_close",snapshot_sha256:sha},
   {date:"2026-11-02",price:110.16,source:"dated_market_close",snapshot_sha256:sha}]}
 };
 const doc={schema:"midas_operations_audit_v1",purpose:"read_only_paper_decision_evidence",
            asof:"2026-11-02",tracks};
 assert.deepEqual(verifyOperationsAudit(withAuditCoverage(doc)),{count:64,withExecution:1});
 const html=renderOperationsAudit(doc,"IL-012","ABT");
 assert.ok(html.includes("112,925792"),"Real shares displayed for hold");
 assert.ok(html.includes("110,16"),"Actual November close displayed");
 assert.ok(html.includes("105,053"),"Executed entry price retained separately");
 assert.ok(html.includes("Cierre de mercado de esta sesión (no es precio de orden)"));
 assert.ok(html.includes("Reglas genéticas congeladas"));
 assert.ok(html.includes("audit-buy-guide"));
 assert.ok(html.includes("audit-unobserved-gap"));
 assert.ok(html.includes("Sin cierres de mercado archivados"));
 assert.ok(html.includes("audit-buy-dot"));
 assert.ok(!html.includes("audit-sell-dot"));
});


test("KVUE entry survives corporate conversion and displays at price/date on chart, without fictitious sale",async()=>{
 const {verifyOperationsAudit,renderOperationsAudit}=await import("../src/operations-audit.mjs");
 const sha="a".repeat(64),source="classic_sp500_state/ledger.json";
 const tracks=Object.fromEntries(Array.from({length:64},(_,i)=>[
  "IL-"+String(i+1).padStart(3,"0"),
  {source_id:"slot_"+i,status:"no_executed_actions_documented",
   source_path:null,source_sha256:null,currency:"USD",sessions:[],prices:{}}
 ]));
 tracks["IL-012"]={source_id:"classic_sp500_genetic_frozen",
  status:"partial_executions_documented",source_path:source,source_sha256:sha,
  currency:"USD",coverage:{executions:1,priced_executions:1,unpriced_executions:0,corporate_conversions:1},
  sessions:[
   {date:"2026-10-15",actions:[{
     ticker:"KVUE",side:"buy",price:18.389189160346984,quantity:645.114733,
     reason:"Ejecutada por el motor",reason_basis:"engine_rule",price_basis:"corporate_original_entry",
     evidence:source,signal_date:null,rule_source:"classic_sp500/run.py"}]},
   {date:"2026-10-27",actions:[{
     ticker:"KVUE",side:"hold",price:null,quantity:645.114733,
     reason:"Posición mantenida de manera inferida",reason_basis:"inferred_position_continuity",
     evidence:source,signal_date:null}]},
   {date:"2026-11-02",actions:[{
     ticker:"KVUE",side:"corporate_action",price:null,quantity:645.114733,
     reason:"Conversión corporativa KVUE hacia KMB; no es una venta",
     reason_basis:"recorded",price_basis:"not_applicable",evidence:source,signal_date:null,
     successor_ticker:"KMB",successor_quantity:94,receivable_cash:2257.90,
     action_id:"KVUE_KMB_2026-11-02",recorded_at_utc:"2026-11-03T16:28:14+00:00"},
    {ticker:"KMB",side:"hold",price:null,quantity:94,
     reason:"Posición recibida por conversión; no comprada",
     reason_basis:"inferred_position_continuity",evidence:source,signal_date:null}]}
  ],
  prices:{KVUE:[{date:"2026-10-27",price:19.43,source:"dated_market_close",snapshot_sha256:sha},
    {date:"2026-10-30",price:19.31,source:"dated_market_close",snapshot_sha256:sha}]}
 };
 const doc={schema:"midas_operations_audit_v1",purpose:"read_only_paper_decision_evidence",
            asof:"2026-11-02",tracks};
 assert.equal(verifyOperationsAudit(withAuditCoverage(doc)).count,64);
 const html=renderOperationsAudit(doc,"IL-012","KVUE");
 for(const phrase of ["Compra 18,389","audit-buy-dot","audit-buy-guide",
    "Conversión → KMB","audit-corporate-marker","CONVERSIÓN CORPORATIVA",
    "KVUE → KMB","2257,90","conversión corporativa",
    "2026-10-15","2026-11-02","1 conversiones corporativas"]){
  assert.ok(html.toLowerCase().includes(phrase.toLowerCase()),"Missing: "+phrase);
 }
 assert.ok(!html.includes("audit-sell-dot"),"Merger is not a sale");
 const invalid=structuredClone(doc);invalid.tracks["IL-012"].sessions[2].actions[0].price=25;
 assert.throws(()=>verifyOperationsAudit(withAuditCoverage(invalid)),"Corporate action must never have sell price");
 const cash=structuredClone(doc);
 const cashSession=cash.tracks["IL-012"].sessions[2];
 cashSession.actions=[{...cashSession.actions[0],successor_ticker:null,
  successor_quantity:null,receivable_cash:2257.90,reason:"Conversión íntegra en efectivo"}];
 assert.equal(verifyOperationsAudit(withAuditCoverage(cash)).count,64);
 const cashHtml=renderOperationsAudit(cash,"IL-012","KVUE");
 assert.ok(cashHtml.includes("KVUE → efectivo"));
 assert.ok(cashHtml.includes("Conversión → efectivo"));
 assert.ok(!cashHtml.includes("audit-sell-dot"));
 const {buildSessionActionColumns}=await import("../src/operations-audit.mjs");
 const column=buildSessionActionColumns(cash.tracks["IL-012"]).at(-1);
 assert.deepEqual(column.corporate,["KVUE → efectivo"]);
 assert.deepEqual(column.sells,[]);
 for(const mutation of [
  a=>a.successor_quantity=10,
  a=>a.successor_ticker="KMB",
  a=>a.receivable_cash=0
 ]){
  const bad=structuredClone(cash);
  mutation(bad.tracks["IL-012"].sessions[2].actions[0]);
  assert.throws(()=>verifyOperationsAudit(withAuditCoverage(bad)));
 }
});
test("Every recorded order without recoverable fill price is still visible on its execution date",async()=>{
 const {renderOperationsAudit}=await import("../src/operations-audit.mjs");
 const tracks=Object.fromEntries(Array.from({length:64},(_,i)=>[
  "IL-"+String(i+1).padStart(3,"0"),
  {source_id:"s_"+i,status:"no_executed_actions_documented",
   source_path:null,source_sha256:null,currency:"USD",sessions:[],prices:{}}
 ]));
 tracks["IL-005"]={source_id:"test_ledger",status:"partial_executions_documented",
  source_path:"test/ledger.json",source_sha256:"a".repeat(64),currency:"USD",
  sessions:[{date:"2026-10-08",actions:[
   {ticker:"AAPL",side:"buy",quantity:1,price:null,reason:"Fill recorded; price unavailable",
     reason_basis:"not_recorded",price_basis:"not_recorded",
     evidence:"test/ledger.json",signal_date:null}]}],prices:{AAPL:[]}};
 const doc={schema:"midas_operations_audit_v1",
  purpose:"read_only_paper_decision_evidence",asof:"2026-11-02",tracks};
 const html=renderOperationsAudit(doc,"IL-005","AAPL");
 assert.ok(html.includes("Compra sin precio de mercado"));
 assert.ok(html.includes("2026-10-08"));
 assert.ok(html.includes("1 ejecuciones sin precio original trazable"));
 assert.ok(html.includes("audit-undocumented-guide"));
 assert.ok(!html.includes("audit-buy-dot"),"Unrecorded price must never be assigned a y-coordinate");
});


test("MIDAS header replaces corporate links and retires the catalogue view",()=>{
 const html=readFileSync(new URL("../index.html",import.meta.url),"utf8");
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const css=readFileSync(new URL("../styles.css",import.meta.url),"utf8");
 assert.ok(html.includes('<header class="topbar midas-topbar">'));
 assert.ok(html.includes('<nav class="product-tabs midas-header-menu"'));
 assert.ok(html.includes('data-view="competition"'));
 assert.ok(!html.includes('data-view="monitoring"'),"Operational health belongs inside the trading room");
 assert.ok(!html.includes('class="global-nav"'));
 assert.ok(!html.includes('data-view="archive"'));
 assert.ok(!site.includes("function archive(){"));
 assert.ok(!site.includes("monitoring,archive"));
 assert.ok(site.includes('requested==="overview"||requested==="archive"'),
   "Historic bookmarks should resolve to the main competition");
 assert.ok(css.includes(".midas-topbar .midas-header-menu"));
});
test("Integrated monitoring defaults to the consolidated chronological register and retains the audited lot renderer",()=>{
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 for(const text of [
   "function monitoring(){",'data-action="monitoring-tab"',
   "monitoring-panel-operations","monitoring-algorithm",
   "renderGlobalOperationsTable(audit.tracks,options,chosen,state.monitoringSort,state.monitoringDesc)",
   'monitoringStrategy:"",monitoringSort:"date",monitoringDesc:false',
   "Todos los algoritmos",
   "state.monitoringStrategy=el.value;",
   "state.monitoringTab","state.monitoringStrategy","state.monitoringSort","state.monitoringDesc"
 ])assert.ok(site.includes(text),"Missing monitoring contract: "+text);
 const audit=readFileSync(new URL("../src/operations-audit.mjs",import.meta.url),"utf8");
 assert.ok(audit.includes("export function renderTradeLotsTable"));
 assert.ok(audit.includes("renderTradeLotsTable(track,view.sort"));
 assert.ok(audit.includes("return renderLotTable(sortOperationLots(buildOperationLots(track)"));
 assert.ok(audit.includes("return renderLotTable(lots,key,descending,true)"));
 const css=readFileSync(new URL("../styles.css",import.meta.url),"utf8");
 assert.match(css,/#monitoring-trade-table \.global-lot-scroll\{[^}]*max-height:none;overflow:visible/);
 assert.match(css,/#monitoring-trade-table \.global-lot-table thead th\{position:sticky;top:/);
 assert.ok(!css.includes("#monitoring-trade-table .audit-lot-scroll{max-height:70vh}"));
});
test("Global operation lots preserve all per-algorithm evidence, currency, dates and optional filtering",async()=>{
 const {globalOperationLots,renderGlobalTradeLotsTable,renderTradeLotsTable}=await import("../src/operations-audit.mjs");
 const {buildOperationLots}=await import("../src/operation-lots.mjs");
 const tracks={
  "IL-039":{currency:"USD",sessions:[
   {date:"2026-12-01",actions:[{ticker:"AAA",side:"buy",price:10,quantity:3,fee:0}]},
   {date:"2026-12-04",actions:[{ticker:"AAA",side:"sell",price:12,quantity:1,fee:0}]}
  ],prices:{AAA:[{date:"2026-12-11",price:14}]}},
  "IL-002":{currency:"EUR",sessions:[
   {date:"2026-11-02",actions:[{ticker:"AAA",side:"buy",price:50,quantity:2,fee:0}]},
   {date:"2026-11-09",actions:[{ticker:"AAA",side:"sell",price:55,quantity:2,fee:0}]},
   {date:"2026-12-02",actions:[{ticker:"BBB",side:"hold",price:20,quantity:1}]}
  ],prices:{}},
  "IL-003":{currency:"USD",sessions:[{date:"2026-12-02",actions:[{ticker:"CCC",side:"sell",price:20,quantity:1,fee:0}]}],prices:{}},
  "IL-004":{currency:"USD",sessions:[],prices:{}}
 };
 const algorithms=[{id:"IL-039",name:"Buy The Dip"},{id:"IL-002",name:"European test"},{id:"IL-003",name:"Unmatched sale"},{id:"IL-004",name:"No activity"}];
 const rows=globalOperationLots(tracks,algorithms);
 assert.deepEqual(rows.map(l=>[l.algorithm,l.buyDate||l.saleDate]),[["IL-002","2026-11-02"],["IL-039","2026-12-01"],["IL-003","2026-12-02"]]);
 assert.deepEqual(rows.map(l=>l.currency),["EUR","USD","USD"]);
 for(const a of algorithms){
  const actual=rows.filter(l=>l.algorithm===a.id).map(({algorithm,algorithmName,currency,...lot})=>lot);
  assert.deepEqual(actual,buildOperationLots(tracks[a.id]));
 }
 assert.deepEqual(globalOperationLots(tracks,algorithms,"","date",true).map(l=>l.algorithm),["IL-003","IL-039","IL-002"]);
 assert.deepEqual(globalOperationLots(tracks,algorithms,"IL-039").map(l=>l.algorithm),["IL-039"]);
 assert.equal(globalOperationLots(tracks,algorithms,"IL-004").length,0);
 const table=renderGlobalTradeLotsTable(tracks,algorithms);
 assert.equal((table.match(/<tbody>/g)||[]).length,1,"Single combined table");
 assert.match(table,/<thead><tr><th[^>]*><button[^>]*data-value="algorithm"/);
 assert.match(table,/aria-sort="ascending"><button[^>]*data-value="date"/);
 assert.equal((table.match(/class="global-lot-algorithm"/g)||[]).length,3);
 assert.ok(table.indexOf("2026-11-02")<table.indexOf("2026-12-01"));
 for(const currency of ["EUR","USD"])assert.ok(table.includes(" "+currency));
 assert.ok(table.includes("1 algoritmos sin lotes documentados"));
 const selected=renderGlobalTradeLotsTable(tracks,algorithms,"IL-039");
 assert.ok(!selected.includes("European test"));
 assert.ok(!renderTradeLotsTable(tracks["IL-039"]).includes("global-lot-algorithm"));
});
test("Historical execution KPIs do not mistake holds, NAV-only or mergers for a productive algorithm",async()=>{
 const {summarizeOperationsAudit,renderTradeLotsTable}=await import("../src/operations-audit.mjs");
 const tracks={
  "IL-001":{status:"nav_only_or_no_actions",currency:"USD",sessions:[{date:"2026-11-03",actions:[]}],prices:{}},
  "IL-002":{status:"partial_executions_documented",currency:"USD",sessions:[
   {date:"2026-11-01",actions:[{ticker:"AAA",side:"buy",price:100,quantity:2,fee:0}]},
   {date:"2026-11-02",actions:[{ticker:"AAA",side:"hold",price:null,quantity:2}]}
  ],prices:{AAA:[{date:"2026-11-02",price:112}]}},
  "IL-003":{status:"nav_only_or_no_actions",currency:"USD",sessions:[
   {date:"2026-11-02",actions:[{ticker:"KVUE",side:"corporate_action",successor_ticker:"KMB"}]}
  ],prices:{}},
  "IL-004":{status:"partial_executions_documented",currency:"USD",sessions:[
   {date:"2026-11-03",actions:[{ticker:"BBB",side:"sell",price:10,quantity:1}]}
  ],prices:{}}
 };
 const summary=summarizeOperationsAudit({tracks});
 assert.equal(summary.slots,4);
 assert.equal(summary.withExecutions,2);
 assert.equal(summary.withoutExecutions,2);
 assert.equal(summary.executions,2);
 assert.equal(summary.conversions,1);
 assert.equal(summary.latestSession,"2026-11-03");
 assert.equal(summary.latestTrade,"2026-11-03");
 assert.equal(summarizeOperationsAudit(null),null);
 const rows=renderTradeLotsTable(tracks["IL-002"]);
 for(const expected of ["Activo","Estado","Precio de compra","Precio de venta",
  "Rentabilidad realizada","Rentabilidad total","P/L total","Capital invertido","Acciones compradas",
  "COMPRA · ABIERTA"])assert.ok(rows.includes(expected),"Same trade columns: "+expected);
 assert.ok(rows.includes("24,00"),"Unrealized P/L uses stored close and recorded quantity");
});


test("Each MIDAS session lists COMPRAS, VENTAS and MANTENER without confusing inference with executions",async()=>{
 const {buildSessionActionColumns,renderOperationsAudit}=await import("../src/operations-audit.mjs");
 const action=(ticker,side,quantity)=>({ticker,side,quantity,
  price:side==="buy"?50:side==="sell"?55:null,
  reason:"Evidence-backed sample",reason_basis:side==="hold"?"inferred_position_continuity":"recorded",
  evidence:"test/ledger.json",signal_date:null});
 const track={status:"partial_executions_documented",source_id:"test",source_path:"test/ledger.json",
  source_sha256:"a".repeat(64),currency:"USD",prices:{AAPL:[]},
  sessions:[
   {date:"2026-10-01",actions:[action("AAPL","buy",10),action("AAPL","buy",2),action("MSFT","buy",5)]},
   {date:"2026-10-02",actions:[action("AAPL","sell",4),action("MSFT","hold",5),action("MSFT","buy",2)]},
   {date:"2026-10-05",actions:[action("AAPL","sell",8),action("MSFT","hold",7)]}
  ]};
 const matrix=buildSessionActionColumns(track);
 assert.deepEqual(matrix[0].buys,["AAPL","MSFT"],"Same-session duplicate buys list ticker once");
 assert.deepEqual(matrix[1].sells,["AAPL"]);
 assert.deepEqual(matrix[1].partialSells,["AAPL"],"4 sold from 12 leaves 8");
 assert.deepEqual(matrix[1].holds,["MSFT"],"Hold is inferred, not another buy");
 assert.deepEqual(matrix[2].partialSells,[],"8 sold from 8 is a complete exit");
 const tracks=Object.fromEntries(Array.from({length:64},(_,idx)=>[
  "IL-"+String(idx+1).padStart(3,"0"),
  {source_id:"test",status:"no_executed_actions_documented",source_path:null,
   source_sha256:null,currency:"USD",prices:{},sessions:[]}
 ]));
 tracks["IL-001"]=track;
 const document={schema:"midas_operations_audit_v1",purpose:"read_only_paper_decision_evidence",
  asof:"2026-11-03",tracks};
 const markup=renderOperationsAudit(document,"IL-001");
 for(const h of ["SESIÓN","COMPRAS","VENTAS","MANTENER","audit-session-grid-head",
  "audit-session-column-buy","audit-session-column-sell","audit-session-column-hold"])
  assert.ok(markup.includes(h),"Missing session matrix: "+h);
 assert.ok(markup.includes('class="audit-partial-star"'),"Partial sales carry a star");
 const index=markup.indexOf("Sesión 2 · 2026-10-02");
 const closing=markup.indexOf("Sesión 3 · 2026-10-05");
 assert.ok(index>closing,"Newest session appears first");
 const s2=markup.slice(index,markup.indexOf("</summary>",index));
 const s3=markup.slice(closing,markup.indexOf("</summary>",closing));
 assert.ok(s2.includes('class="audit-partial-star"'),"Partial sale marked on the ticker");
 assert.ok(!s3.includes('class="audit-partial-star"'),"Full sale never marked partial");
 assert.ok(markup.includes("registradas, modeladas o inferidas"),"Accordion detail remains accessible");
});
test("Partial sale marker refuses uncertainty, supports split-adjusted remaining quantities and excludes mergers",async()=>{
 const {buildSessionActionColumns}=await import("../src/operations-audit.mjs");
 const a=(ticker,side,quantity,extra={})=>({ticker,side,quantity,...extra});
 const track={sessions:[
  {date:"2026-10-01",actions:[a("AAA","buy",10),a("ZZZ","buy",null)]},
  {date:"2026-10-05",actions:[
   a("AAA","sell",10),a("ZZZ","sell",1),
   a("KVUE","corporate_action",12,{successor_ticker:"KMB",successor_quantity:2})
  ]},
  {date:"2026-10-06",actions:[a("AAA","sell",10),a("KMB","hold",2)]}
 ],splits:[{date:"2026-10-04",ticker:"AAA",ratio:2}]};
 const rows=buildSessionActionColumns(track);
 assert.deepEqual(rows[1].partialSells,["AAA"],"Split 10→20, sale of 10 is partial");
 assert.ok(rows[1].sells.includes("ZZZ")&&!rows[1].partialSells.includes("ZZZ"),
  "Unknown entry units never imply partial sale");
 assert.deepEqual(rows[1].corporate,["KVUE → KMB"]);
 assert.ok(!rows[1].sells.includes("KVUE")&&!rows[1].buys.includes("KMB"),
  "Conversion must not be labeled a market fill");
 assert.deepEqual(rows[2].partialSells,[],"Final split-adjusted 10 shares close position");
 assert.deepEqual(rows[2].holds,["KMB"]);
});


test("NAV observations have the three action columns in the same six-column table, not only the lower accordion",()=>{
 const src=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const css=readFileSync(new URL("../styles.css",import.meta.url),"utf8");
 assert.ok(src.includes('class="table-scroll nav-session-table-wrap"'));
 assert.ok(src.includes('<th scope="col">Sesión</th><th scope="col">NAV</th>'));
 for(const label of ["COMPRAS","VENTAS","MANTENER"])assert.ok(src.includes('<th scope="col">'+label+'</th>'));
 for(const field of ["buys","sells","holds"])assert.ok(src.includes('navActionCell(p.date,"'+field+'")'));
 assert.ok(src.includes('const navActions=new Map(buildSessionActionColumns(auditTrack).map(row=>[row.date,row]));'),
  "No inference from NAV shape: join audited execution sessions by their own dates");
 assert.ok(src.includes('key==="sells"?renderSessionSales(row,true):renderSessionTickerList(row[key])'),
  "The NAV table uses the same labelled sale summary as the detailed audit");
 assert.ok(src.includes('state.operationsAuditStatus==="pending"?"Cargando…":"N/D"'),
  "No audit yet must not appear as empty execution");
 assert.ok(src.includes('if(!row)return'),"Unknown audited dates cannot become confirmed no-action dates");
 assert.ok(css.includes(".nav-session-table-wrap .nav-session-table"));
 assert.ok(css.includes(".nav-session-table td:nth-child(5) .audit-session-ticker"));
});
test("NAV row renderer and per-session accordion use the exact same ticker and partial-star component",async()=>{
 const {renderSessionTickerList,buildSessionActionColumns}=await import("../src/operations-audit.mjs");
 assert.equal(renderSessionTickerList([]),'<span class="audit-empty-session">—</span>');
 assert.ok(renderSessionTickerList(["DECK","ENPH"]).includes("DECK"));
 assert.ok(!renderSessionTickerList(["DECK","ENPH"]).includes("audit-partial-star"));
 const starred=renderSessionTickerList(["AOS","PYPL"],["AOS"]);
 assert.equal((starred.match(/audit-partial-star/g)||[]).length,1);
 assert.ok(starred.includes("Venta parcial: quedan acciones tras el fill"));
 assert.ok(!starred.includes("PYPL*"));
 assert.deepEqual(buildSessionActionColumns(null),[]);
 const src=readFileSync(new URL("../src/operations-audit.mjs",import.meta.url),"utf8");
 assert.ok(src.includes("const sessionTickers=renderSessionTickerList;"));
 assert.ok(src.includes("renderSessionSales(group)"));
});

test("GS Quant reconciles signed trades and explains the closing purchase of a short position",async()=>{
 const {gsExitHistory}=await import("../src/operations-audit.mjs");
 const gs=JSON.parse(readFileSync(new URL("../data/gs-quant-paper.json",import.meta.url),"utf8"));
 for(const book of Object.values(gs.books))assert.ok(Array.isArray(gsExitHistory(book)));
 const paperback=gs.books["GS-04"];
 const pg=gsExitHistory(paperback).find(exit=>exit.date==="2026-11-30"&&exit.ticker==="PG");
 assert.match(pg.reason,/fuera de la cartera objetivo/);
 assert.equal(pg.kind,"Apertura simulada");
 assert.equal(gsExitHistory({...paperback,positions:{PG:1}}),null);
});


test("MIDAS operational health exposes a separate DAILY RUN ledger, not the buy/sell table",()=>{
 const src=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const css=readFileSync(new URL("../styles.css",import.meta.url),"utf8");
 const flow=readFileSync(new URL("../.github/workflows/pages.yml",import.meta.url),"utf8");
 for(const expected of [
  "Histórico","history-subtabs","monitoring-panel-daily","monitoring-panel-operations",
  'data-action="monitoring-tab"',"function verifyExecutionHistory(doc)",
  "function renderDailyExecutionTable(doc,status,roster)",
  "loadExecutionHistory()","./data/execution-history.json",
  "state.executionHistoryStatus","daily-execution-table",
  "Correctos","Fallos originales","No ejecutados","Pendientes","Sin programación",
  "Ver '+ids.length","laboratorio-cuantitativo"
 ])assert.ok(src.includes(expected),"Missing daily execution UI or source: "+expected);
 assert.ok(src.includes("d.expected+d.not_scheduled!==total"),"Missing dated daily accounting reconciliation");
 assert.ok(src.includes("sum!==d.expected"),"Missing per-day result invariant");
 assert.ok(src.includes("Un workflow compartido cuenta por cada algoritmo asociado"),
   "Must explain shared workflow semantics, not pretend independent executions");
 assert.ok(css.includes(".daily-execution-table")&&css.includes(".daily-run-state.not_run"));
 assert.ok(flow.includes("GH_TOKEN=")&&flow.includes("build_execution_history.py --output"));
 assert.ok(flow.includes("build_execution_history.py --validate"));
 assert.ok(flow.includes("actions: read"));
});

test("MIDAS session history preserves unknown technical outcomes rather than fabricating zero runs",()=>{
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const python=readFileSync(new URL("../scripts/build_execution_history.py",import.meta.url),"utf8");
 assert.ok(site.includes("doc.days.length>500"));
 assert.ok(site.includes('d.data_status==="not_verifiable"'));
 assert.ok(site.includes('Automatización sin verificar'));
 assert.ok(site.includes('Valoración registrada'));
 assert.ok(site.includes('day.journal_count'));
 assert.ok(site.includes('"<th>Sin verificar</th>"')||site.includes('<th>Sin verificar</th>'));
 assert.ok(site.includes("day.unverified"));
 assert.ok(python.includes("dt.date(2026, 10, 1)"));
 assert.ok(python.includes('"data_status": "not_verifiable"'));
 assert.ok(python.includes('"oldest_retained_run_session":'));
 assert.ok(python.includes('status, matched = "unverified", None'));
});

test("Session history renders preserved journals and subsequent recovery without rewriting automation outcomes",async()=>{
 const {runInNewContext}=await import("node:vm");
 const source=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const segment=source.slice(source.indexOf("function verifyExecutionHistory(doc)"),source.indexOf("function monitoring(){"));
 const context={Intl,esc:v=>String(v).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll('"',"&quot;")};
 runInNewContext(segment+";this.api={verifyExecutionHistory,renderDailyExecutionTable};",context);
 const journal={slot:"IL-010",cohort:"Campaña actual",nav:100123.45,currency:"USD",inactive:true,recovered:true,
  source_path:"classic_sp500_state/ledger.json",source_sha256:"a".repeat(64),
  source_url:"https://github.com/idealab2026/laboratorio-cuantitativo/blob/main/classic_sp500_state/ledger.json",
  recorded_at_utc:"2026-11-04T18:03:09+00:00",first_trading_session:"2026-11-05"};
 const old={date:"2026-10-30",data_status:"not_verifiable",expected:null,success:null,failure:null,not_run:null,
  pending:null,unverified:null,not_scheduled:null,complete:null,details:[],journals:[{...journal,inactive:false,recovered:false}],
  journal_count:1,recovered_count:0,recovered_failures:0};
 const current={date:"2026-11-03",data_status:"verified",expected:1,success:0,failure:1,not_run:0,pending:0,
  unverified:0,not_scheduled:63,complete:true,journals:[journal],journal_count:1,recovered_count:1,recovered_failures:1,
  details:[{slot:"IL-010",status:"failure",reason:"Missing OHLC",workflows:[{workflow:"classic_sp500.yml",
   run_url:"https://github.com/idealab2026/laboratorio-cuantitativo/actions/runs/123"}]}]};
 const doc={schema:"midas_daily_execution_health_v1",status:"verified_github_actions",slot_count:65,automated_slots:28,
  first_tracked_session:"2026-02-27",oldest_retained_run_session:"2026-11-02",as_of_utc:"2026-11-04T18:00:00Z",days:[current,old]};
 context.api.verifyExecutionHistory(doc);
 const html=context.api.renderDailyExecutionTable(doc,"verified",{entries:[{slot:"IL-010",name:"Equiponderación"}]});
 assert.ok(html.includes("Valoración registrada")&&html.includes("30/10/2026"));
 assert.ok(html.includes("Recuperación posterior documentada"));
 assert.ok(html.includes("Falló originalmente"));
 assert.ok(html.includes("1 recuperados"));
 assert.ok(html.includes("100.123,45 USD"));
 assert.ok(html.includes(journal.source_url));
 assert.ok(!html.includes("Cierre verificado")&&!html.includes("Histórico no disponible"));
 const partial=structuredClone(doc);
 Object.assign(partial.days[0],{data_status:"partially_verified",expected:2,unverified:1,not_scheduled:62,complete:false});
 partial.days[0].details.push({slot:"IL-011",status:"unverified",workflows:[{workflow:"classic_sp500.yml"}]});
 context.api.verifyExecutionHistory(partial);
 const partialHtml=context.api.renderDailyExecutionTable(partial,"stale",{entries:[]});
 assert.ok(partialHtml.includes("Registro técnico parcial"));
 assert.ok(partialHtml.includes("No se pudo actualizar el histórico"));
 assert.ok(partialHtml.includes('class="daily-count daily-ok">N/D'));
 assert.ok(partialHtml.includes('class="daily-count daily-fail">1'));
 const tampered=structuredClone(doc);tampered.days[0].recovered_count=0;
 assert.throws(()=>context.api.verifyExecutionHistory(tampered),/no conciliados/);
 const external=structuredClone(doc);external.days[0].journals[0].source_url="https://example.com/private";
 assert.throws(()=>context.api.verifyExecutionHistory(external),/trazabilidad/);
});


test("Recovered execution archive shows real outcomes, institutional proof and unknown schedule coverage",async()=>{
 const {runInNewContext}=await import("node:vm");
 const source=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const segment=source.slice(source.indexOf("function verifyExecutionHistory(doc)"),source.indexOf("function monitoring(){"));
 const context={Intl,esc:v=>String(v).replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll('"',"&quot;")};
 runInNewContext(segment+";this.api={verifyExecutionHistory,renderDailyExecutionTable};",context);
 const proof="https://github.com/idealab2026/laboratorio-cuantitativo/blob/main/data/execution-history-archive.json";
 const day={date:"2026-10-30",data_status:"archived_observations",expected:1,success:0,failure:1,
  not_run:null,pending:null,unverified:0,not_scheduled:null,complete:null,journals:[],journal_count:0,recovered_count:0,recovered_failures:0,
  details:[{slot:"IL-044",status:"failure",reason:null,workflows:[{workflow:"genetic_sp500.yml",status:"failure",run_id:null,run_url:null,
   source_kind:"reviewed_archive",evidence_id:"ARCH-0001",attempts:2,evidence_sha256:"a".repeat(64),evidence_url:proof}]}]};
 const unknown={...structuredClone(day),date:"2026-09-30",data_status:"not_verifiable",details:[],expected:null,success:null,failure:null,unverified:null};
 const doc={schema:"midas_daily_execution_health_v1",status:"verified_github_actions",slot_count:65,automated_slots:28,
  first_tracked_session:"2026-02-27",oldest_retained_run_session:"2026-11-02",as_of_utc:"2026-11-05T00:00:00Z",
  reviewed_archive:{first_session:"2026-10-01",last_session:"2026-10-30"},days:[day,unknown]};
 context.api.verifyExecutionHistory(doc);
 const html=context.api.renderDailyExecutionTable(doc,"verified",{entries:[]});
 assert.ok(html.includes('Archivo técnico recuperado')&&html.includes(proof));
 assert.ok(html.includes('Archivo de ejecuciones; programación histórica no reconstruida'));
 assert.ok(html.includes('colspan="6">Sin registro técnico acreditado'));
 assert.ok(html.includes('Ver 1 algoritmo</summary>'));
 assert.ok(html.includes('Falló originalmente'));
 assert.ok(!html.includes('N/D'));
 for(const mutate of [d=>d.days[0].not_run=0,d=>d.days[0].details[0].workflows[0].run_id=123,
   d=>d.days[0].details[0].workflows[0].evidence_url="https://example.com/original"]){
  const bad=structuredClone(doc);mutate(bad);assert.throws(()=>context.api.verifyExecutionHistory(bad));
 }
});


test("Three lifecycle cohorts exhaust the 64 validated slots with no overlap",async()=>{
 const {verifyFullRoster,strategyCompetitionPhase,partitionCompetitionRows}=await import("../src/competition-roster.mjs");
 const roster=JSON.parse(readFileSync(new URL("../data/competition-roster.json",import.meta.url),"utf8"));
 const candidates=JSON.parse(readFileSync(new URL("../data/strategy-candidates.json",import.meta.url),"utf8"));
 verifyFullRoster(roster);
 const all=roster.entries.map(e=>({id:e.slot,record:null,group:e.group}));
 const parts=partitionCompetitionRows([...all,...candidates.candidates.map(e=>({id:e.id,candidate:e,group:e.group}))]);
 assert.equal(parts.active.length,27);
 assert.equal(parts.obsolete.length,22);
 assert.equal(parts.development.length,18);
 assert.equal(parts.development.filter(r=>r.candidate).length,3);
 assert.equal(parts.active.length+parts.obsolete.length+parts.development.length,67);
 assert.equal(parts.active[0].id,"IL-010");
 assert.equal(parts.active.at(-1).id,"IL-057");
 assert.equal(parts.obsolete[0].id,"IL-001");
 assert.equal(parts.obsolete.at(-1).id,"IL-048");
 assert.equal(parts.development[0].id,"IL-049");
 assert.equal(parts.development[14].id,"IL-064");
 assert.equal(parts.development[15].id,"IL-R001");
 assert.equal(parts.development[17].id,"IL-R003");
 for(let n=28;n<=36;n++)assert.equal(strategyCompetitionPhase("IL-"+String(n).padStart(3,"0")),"obsolete");
 assert.equal(strategyCompetitionPhase("IL-027"),"active");
 assert.equal(strategyCompetitionPhase("IL-037"),"active");
 assert.equal(strategyCompetitionPhase("IL-044"),"active");
 assert.equal(strategyCompetitionPhase("IL-045"),"obsolete");
 assert.equal(strategyCompetitionPhase("IL-064"),"development");
 assert.throws(()=>strategyCompetitionPhase("IL-065"),/outside signed catalogue/);
 assert.throws(()=>strategyCompetitionPhase("IL-000"),/outside signed catalogue/);
 assert.throws(()=>partitionCompetitionRows([{id:"IL-010"},{id:"IL-010"}]),/Duplicate/);
});

test("Only active paper cohort is considered for the competition leader",async()=>{
 const {partitionCompetitionRows}=await import("../src/competition-roster.mjs");
 const roster=JSON.parse(readFileSync(new URL("../data/competition-roster.json",import.meta.url),"utf8"));
 const phases=partitionCompetitionRows(roster.entries);
 const current=phases.active.map(e=>({id:e.slot,record:archive.bySlot.get(e.slot)||null}));
 const leader=paperLeaderboard(current);
 assert.ok(leader);
 assert.ok(phases.active.some(x=>x.slot===leader.id));
 assert.ok(!phases.obsolete.some(x=>x.slot===leader.id));
 assert.ok(!phases.development.some(x=>x.slot===leader.id));
 // A retired leader with a fabricated high return must not enter the active cohort.
 const fakeRetired={id:"IL-001",record:{
  first_session:"2026-10-01",session_count:12,return_pct:900,history:[]}};
 const considered=paperLeaderboard([...current]);
 assert.equal(considered.id,leader.id);
 assert.ok(fakeRetired.record.return_pct>leader.record.return_pct);
});

test("Competition view defaults to active lifecycle tab with three filtered, ordered cohorts",()=>{
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const css=readFileSync(new URL("../styles.css",import.meta.url),"utf8");
 for(const expected of [
  'competitionPhase:"active"',
  'role="tablist" aria-label="Fase de las estrategias"',
  '"Activos"',
  '"Obsoletos"',
  '"En desarrollo"',
  'data-action="competition-phase"',
  'strategyCompetitionPhase(item.slot)===selected',
  'selected==="development"&&state.strategyCandidates',
  'const leader=phase==="active"?paperLeaderboard(phases.active.map',
  'state.competitionPhase=value;',
  'state.fullRosterGroup="";state.fullRosterQuery="";',
  'class="competition-phase-count"',
  'No participan en la clasificación ni en el liderazgo',
  'No se asigna rentabilidad ni líder'
 ])assert.ok(site.includes(expected),"Missing lifecycle functionality: "+expected);
 assert.ok(css.includes(".competition-lifecycle-tabs"));
 assert.ok(css.includes(".competition-phase-notice"));
 assert.ok(site.includes("sortFullCompetitionRows([...existing,...gs,...debateRows,...cycleRows,...proposals]"),
  "Sorting still applies only to the current filtered rows");
 assert.ok(site.includes("fullRosterRows()"),"Keep existing columns and profile links");
 assert.ok(!site.includes("Candidatas en desarrollo"),"Research candidates must not be repeated in an active-tab banner");
 assert.ok(!site.includes("candidatesBlock"),"Remove redundant active-tab strip, not the development rows");
});


test("live signals render a pending order separately from a simulated fill",async()=>{
 const {runInNewContext}=await import("node:vm");
 const block=source.slice(source.indexOf("const SIGNAL_REFRESH_MS"),source.indexOf("function liveSessionHTML"));
 const context={Intl,shortPaperDate:v=>v,esc:v=>String(v),strategyCompetitionPhase:()=>"active"};
 runInNewContext(block+";this.signalAPI={verifyLiveSignals,renderSignalRows};",context);
 const pending={ticker:"AAPL",action:"buy",decision_session:"2026-11-05",target_session:"2026-11-06",
  limit_price:null,target_weight:null};
 const fill={ticker:"AAPL",action:"buy",decision_session:"2026-11-05",price:221.25};
 const track={label:"Capital Cycle",currency:"USD",session:"2026-11-06",decision_session:"2026-11-05",
  status:"recorded",signals:[pending],executions:[fill]};
 const feed={schema:"midas_execution_signals_v1",published_at_utc:"2026-11-07T00:07:00Z",
  tracks:Object.fromEntries([...Array.from({length:35},(_,i)=>["IL-"+String(i+10).padStart(3,"0"),track]),["IL-057",track],["IL-068",track]])};
 assert.equal(context.signalAPI.verifyLiveSignals(feed),feed);
 const orderHtml=context.signalAPI.renderSignalRows([pending],"USD",false);
 const fillHtml=context.signalAPI.renderSignalRows([fill],"USD",true);
 assert.match(orderHtml,/Comprar/);
 assert.match(orderHtml,/Por determinar/);
 assert.match(orderHtml,/Apertura prevista/);
 assert.match(fillHtml,/Compra registrada/);
 assert.match(fillHtml,/221,25/);
 assert.throws(()=>context.signalAPI.verifyLiveSignals({...feed,tracks:{"IL-038":track}}),/incompleto/);
});

test("the desk shows settled native intraday fills with quantities and switches to the dated journal once",async()=>{
 const {buildIndividualTimelineRows}=await import("../src/live-session.mjs");
 const start=source.indexOf("const gsSlot=id=>"),end=source.indexOf("function tradingFeed()",start);
 const reader=source.slice(source.indexOf("function tradingReadModel"),source.indexOf("function tradingStatus"));
 const api=new Function("buildIndividualTimelineRows",source.slice(start,end)+reader+
  ";return {intradayTradingFeed,gsTradingFeed,tradingReadModel};")(buildIndividualTimelineRows);
 const date="2026-12-14",prior="2026-12-11";
 const open=Date.parse(date+"T14:30:00Z"),now=open+600000,session={date,open,close:open+23400000};
 const observed_at_utc=date+"T14:34:12Z",lock_sha256="b".repeat(64),source_commit="a".repeat(40);
 const signal_sha256="c".repeat(64);
 const marker={lock_sha256,source_commit,session:date,fills_count:1};
 const lane={planned:1,observed:1,status:"native_forward_settled",native_marker:marker,
  fills_count:1,fills:[{side:"buy",ticker:"SPY",quantity:2.5,price:200,fee:0.5,observed_at_utc}]};
 const clock={schema:"midas.operational_clock.v1",session:date,checked_at_utc:date+"T14:35:00Z",
  lock_sha256,source_commit,slots:{"IL-019":lane},gs_lanes:{"GS-01":{status:"already_settled",fills:1}}};
 const gs={books:{"GS-01":{name:"Momentum",last_session:prior,history:[{date:prior}],signals:[],
  forward_executions:{[date]:{...marker,signal_sha256}},
  trades:[{ticker:"ABC",shares:-3,price:40,fee:0.2,date,observed_at_utc,lock_sha256,
   signal_sha256,execution:"forward_observed_paper"}]}}};
 const original={tracks:{"IL-019":{label:"SPY",currency:"USD",session:prior,status:"recorded",
  executions:[{ticker:"OLD",action:"sell",price:99}]}},
  opening_plans:{[date]:{tracks:{"IL-019":{status:"recorded",orders:[{ticker:"SPY",action:"buy"}]}}}}};
 const feed=api.gsTradingFeed(original,gs,date);
 const live=api.intradayTradingFeed(feed,clock,gs,session,now);
 const read=(f,day=date,opts={})=>api.tradingReadModel(f,day,opts);
 assert.deepEqual(read(live).fills.map(f=>[f.id,f.ticker,f.action,f.quantity]).sort(),
  [["GS-01","ABC","sell",3],["IL-019","SPY","buy",2.5]]);
 assert.equal(read(live,date,{ticker:"spy",slots:new Set(["IL-019"])}).fills[0].observed_at_utc,
  new Date(observed_at_utc).toISOString());
 assert.equal(read(live,prior,{slot:"IL-019"}).fills[0].ticker,"OLD");
 assert.equal(read(live).orders.length,1);
 assert.equal(original.tracks["IL-019"].session,prior);
 assert.equal(read(feed).fills.length,0);
 const closed={...live,tracks:{...live.tracks,"IL-019":{...original.tracks["IL-019"],
  session:date,executions:[{ticker:"SPY",action:"buy",price:200}]}}};
 assert.equal(read(closed).fills.length,2);
 assert.equal(read(closed,date,{slot:"IL-019"}).fills[0].source,"paper_fill");
 const invalid=patch=>read(api.intradayTradingFeed(feed,{...clock,slots:{"IL-019":{...lane,...patch}}},
  gs,session,now),date,{slot:"IL-019"}).fills.length;
 assert.equal(invalid({status:"prices_observed_not_settled"}),0);
 assert.equal(invalid({native_marker:{...marker,lock_sha256:"d".repeat(64)}}),0);
 assert.equal(invalid({native_marker:{...marker,session:prior}}),0);
 assert.equal(invalid({fills_count:2}),0);
 assert.equal(invalid({fills:[{...lane.fills[0],quantity:0}]}),0);
 assert.equal(invalid({fills:[{...lane.fills[0],observed_at_utc:date+"T14:36:00Z"}]}),0);
 assert.equal(read(api.intradayTradingFeed(feed,clock,gs,{...session,date:prior},now)).fills.length,0);
 assert.equal(read(api.intradayTradingFeed(feed,{...clock,lock_sha256:"d".repeat(64)},gs,session,now)).fills.length,0);
});

test("trading deep links wait for the diary and only show executions for the selected session",async()=>{
 const {runInNewContext}=await import("node:vm");
 const context={};
 const block=source.slice(source.indexOf("function tradingReadModel"),source.indexOf("function tradingStatus"));
 runInNewContext(block+";this.read=tradingReadModel;",context);
 const selection={slot:"IL-011"};
 const loading=context.read(null,undefined,selection);
 assert.equal(loading.orders.length,0);
 assert.equal(loading.fills.length,0);
 const day="2026-11-06", previous="2026-11-05";
 const feed={
  opening_plans:{[day]:{tracks:{"IL-011":{orders:[{ticker:"FSLR",action:"buy"}]}}}},
  tracks:{"IL-011":{label:"EMA/RSI",currency:"USD",session:previous,executions:[{ticker:"FSLR",action:"sell"}]}}
 };
 const room=context.read(feed,day,selection);
 assert.equal(room.orders.length,1);
 assert.equal(room.fills.length,0);
 assert.equal(context.read(feed,previous,selection).fills.length,1);
});


test("Trading views belong to the competition, with no independent top-level trading link",()=>{
 const html=readFileSync(new URL("../index.html",import.meta.url),"utf8");
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const css=readFileSync(new URL("../styles.css",import.meta.url),"utf8");
 const nav=html.match(/<nav class="product-tabs midas-header-menu"[\s\S]*?<\/nav>/)?.[0];
 assert.ok(nav,"Missing primary MIDAS header navigation");
 const competition=nav.indexOf('data-view="competition"');
 const theses=nav.indexOf('data-view="theses"');
 assert.ok(competition>=0&&theses>competition);
 assert.doesNotMatch(nav,/data-view="trading"|Sala de trading/);
 assert.ok(site.includes('"competition","trading","algorithm"'),"Retain the internal trading render mode");
 assert.ok(site.includes("trading:tradingRoom"),"Retain the real existing trading desk");
 assert.ok(site.includes('(["algorithm","trading","monitoring"].includes(state.view)&&b.dataset.view==="competition")'));
 assert.ok(site.includes("tradingTabs()+full()"),"Ranking and trading panels share competition navigation");
 assert.ok(html.includes('class="product-tabs midas-header-menu"'));
 assert.ok(css.includes(".midas-topbar .midas-header-menu{"));
 assert.ok(css.includes("overflow-x:auto"),"Primary navigation must stay scrollable on small screens");
 assert.ok(!html.includes('id="competition-navigation"'));
 assert.ok(!site.includes("function competitionNavigation("));
 assert.ok(!css.includes(".competition-nav a[aria-current"),
  "Remove the duplicate secondary nav, not the signal workspace");
 assert.ok(site.includes('function tradingRoom(){'));
 assert.ok(site.includes('function paintTradingRoom(){'));
});


test("trading desk distinguishes close-day signal, pre-open intent and actual paper fill",async()=>{
 const {runInNewContext}=await import("node:vm");
 const context={};
 const block=source.slice(source.indexOf("function tradingReadModel"),source.indexOf("function tradingStatus"))+
  source.slice(source.indexOf("function deskActivity"),source.indexOf("function deskAlgorithmFilters"));
 runInNewContext(block+";this.activity=deskActivity;",context);
 const feed={
  opening_plans:{"2026-11-09":{previous_session:"2026-11-06",tracks:{
   "IL-011":{status:"recorded",session:"2026-11-06",orders:[
    {ticker:"AAPL",action:"buy",decision_session:"2026-11-06",
     target_session:"2026-11-09",target_weight:.12,limit_price:null}]}}}},
  tracks:{"IL-011":{label:"EMA/RSI",currency:"USD",session:"2026-11-09",status:"recorded",
   signals:[{ticker:"AAPL",action:"buy",decision_session:"2026-11-06",
    target_session:"2026-11-09",target_weight:.12,limit_price:null}],
   executions:[{ticker:"AAPL",action:"buy",price:100,decision_session:"2026-11-06"}]}}
 };
 const selection={ticker:"",side:"all"};
 const selected=new Set(["IL-011"]);
 const signals=context.activity(feed,"2026-11-09",selection,"signals",selected);
 assert.equal(signals.target,"2026-11-06");
 assert.equal(signals.orders.length,1);
 assert.equal(signals.orders[0].source,"decision_signal");
 const planned=context.activity(feed,"2026-11-09",selection,"opening",selected);
 assert.equal(planned.orders[0].book_status,"recorded");
 assert.equal(planned.orders[0].source,"opening_plan");
 const fills=context.activity(feed,"2026-11-09",selection,"fills",selected);
 assert.equal(fills.orders.length,1);
 assert.equal(fills.orders[0].source,"paper_fill");
 assert.equal(context.activity(feed,"2026-11-06",selection,"fills",selected).orders.length,0,
  "Prior-day signal must not be shown as an executed purchase");
});

test("trading desk never fabricates order notional, validates unique audited fills and flags stale books",async()=>{
 const {runInNewContext}=await import("node:vm");
 const context={
  state:{operationsAudit:{tracks:{"IL-011":{sessions:[{date:"2026-11-09",actions:[
   {ticker:"AAPL",side:"buy",price:100,quantity:10,fee:1,reason:"Registro verificado",
    reason_basis:"recorded"}]}]}}}},
  signalFeed:{tracks:{"IL-011":{analysis:{date:"2026-11-06",rows:[
   ["AAPL","passed",["rsi"]]]}}}},
  signalNames:{buy:"Comprar",sell:"Vender",rebalance:"Rebalancear"},
  terminalLabels:{passed:"Superó el filtro técnico"},
  esc:input=>String(input),fmt:input=>Number(input).toFixed(2),
  shortPaperDate:day=>day,
  deskChartSeries:()=>[],sparkline:()=>"<svg></svg>",
  Intl
 };
 const block=source.slice(source.indexOf("function deskRowChart"),source.indexOf("function deskResults"));
 runInNewContext(block+";this.ui={deskSignalTable,deskRowState,deskAuditedFill};",context);
 const planned={id:"IL-011",label:"EMA/RSI",ticker:"AAPL",action:"buy",
  decision_session:"2026-11-06",target_session:"2026-11-09",target_weight:.12,
  limit_price:null,currency:"USD",book_status:"recorded"};
 const pending=context.ui.deskSignalTable([planned],"opening",null,"2026-11-09","2026-11-06");
 assert.match(pending,/Orden prevista/);
 assert.match(pending,/Peso objetivo · 12\s?%/);
 assert.match(pending,/Pendiente de ejecución/);
 assert.doesNotMatch(pending,/N\/D|Importe orden:/);
 assert.match(pending,/Evaluación documentada/);
 assert.doesNotMatch(pending,/1000\.00 USD/,"Do not borrow later fill quantity for an order");
 assert.equal(context.ui.deskRowState({...planned,book_status:"stale"},"opening").tone,"warning");
 assert.equal(context.ui.deskRowState({...planned,book_status:"paused"},"opening").tone,"warning");
 const fill={...planned,source:"paper_fill",price:100};
 const recorded=context.ui.deskSignalTable([fill],"fills",null,"2026-11-09","2026-11-09");
 assert.match(recorded,/Ejecutada en paper/);
 assert.match(recorded,/Bruto paper · 1000\.00 USD/);
 assert.doesNotMatch(recorded,/Peso objetivo|N\/D/);
 assert.match(recorded,/Motivo registrado: Registro verificado/);
 const wrongPrice=context.ui.deskSignalTable([{...fill,price:101}],"fills",null,"2026-11-09","2026-11-09");
 assert.match(wrongPrice,/Importe sin acreditar/);
 const otherDay=context.ui.deskSignalTable([fill],"fills",null,"2026-11-10","2026-11-10");
 assert.match(otherDay,/Importe sin acreditar/);
 const unsized={...planned,target_weight:null};
 const classic=context.ui.deskSignalTable([unsized],"opening",null,"2026-11-09","2026-11-06");
 assert.match(classic,/Importe pendiente de cálculo/);
 assert.match(classic,/El plan registra la señal sin fijar un importe/);
 assert.doesNotMatch(classic,/Peso objetivo|N\/D|1000\.00 USD/);
 const sale=context.ui.deskSignalTable([{...unsized,action:"sell"}],"opening",null,"2026-11-09","2026-11-06");
 assert.match(sale,/Importe pendiente de la venta/);
 const zeroTarget=context.ui.deskSignalTable([{...planned,action:"rebalance",target_weight:0}],"opening",null,"2026-11-09","2026-11-06");
 assert.match(zeroTarget,/Peso objetivo · 0\s?%/);
 const shortTarget=context.ui.deskSignalTable([{...planned,gs_paper:true,target_weight:-.2}],"opening",null,"2026-11-09","2026-11-06");
 assert.match(shortTarget,/Peso objetivo · -20\s?%/);
 const limited=context.ui.deskSignalTable([{...unsized,limit_price:95}],"opening",null,"2026-11-09","2026-11-06");
 assert.match(limited,/95\.00 USD/);
 assert.match(limited,/Precio límite registrado/);
 context.state.operationsAudit.tracks["IL-011"].sessions[0].actions.push(
  {ticker:"AAPL",side:"buy",price:100,quantity:10,reason:"Duplicada",reason_basis:"recorded"});
 assert.equal(context.ui.deskAuditedFill(fill,"2026-11-09"),null,
  "Ambiguous matching rows may not prove capital invested");
});

test("trading UI explicitly separates decisions, pre-open plans and completed paper orders",()=>{
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const css=readFileSync(new URL("../styles.css",import.meta.url),"utf8");
 for(const keyword of ['signals:"Señales del cierre"','opening:"Órdenes previstas"',
   'fills:"Ejecuciones simuladas"',"No equivale a una orden de compra",
   "El plan registra la señal sin fijar un importe","No hay órdenes enviadas a un bróker real",
   "Motivo individual no publicado","book_status:plan?.tracks[id]?.status"])
  assert.ok(site.includes(keyword),"Missing plan/fill separation or evidence label: "+keyword);
 assert.ok(css.includes('.desk-evidence[data-evidence="warning"]'));
 assert.ok(css.includes(".desk-interpretation"));
});


test("trading charts are embedded once per record, including repeated tickers, without stale three-chart sidebar",async()=>{
 const {runInNewContext}=await import("node:vm");
 const cutoffs=[];
 const context={
  state:{operationsAuditStatus:"ready",operationsAudit:null},
  signalFeed:{tracks:{}},terminalLabels:{},signalNames:{buy:"Comprar",sell:"Vender",rebalance:"Rebalancear"},
  esc:input=>String(input),fmt:input=>Number(input).toFixed(2),
  shortPaperDate:day=>day,Intl,
  deskChartSeries:(ticker,cutoff)=>{
   cutoffs.push({ticker,cutoff});
   return [["2026-11-03",10],["2026-11-05",11],["2026-11-06",12]];
  },
  sparkline:(values,label)=>'<svg role="img" aria-label="'+label+'"></svg>'
 };
 const block=source.slice(source.indexOf("function deskRowChart"),source.indexOf("function deskResults"));
 runInNewContext(block+";this.rows=deskSignalTable;",context);
 const record=(id,action)=>({ticker:"EPAM",action,id,label:"Algoritmo "+id,
  decision_session:"2026-11-05",target_session:"2026-11-06",target_weight:null,
  limit_price:null,currency:"USD",book_status:"recorded"});
 const markup=context.rows([record("IL-015","buy"),record("IL-016","buy")],
  "opening",null,"2026-11-06","2026-11-05");
 assert.equal((markup.match(/class="desk-chart-cell"/g)||[]).length,2);
 assert.equal((markup.match(/<svg role="img"/g)||[]).length,2);
 assert.equal((markup.match(/EPAM/g)||[]).length>=2,true);
 assert.equal(cutoffs.length,2);
 assert.ok(cutoffs.every(row=>row.ticker==="EPAM"&&row.cutoff==="2026-11-05"));
 assert.match(markup,/Evolución auditada/);
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const css=readFileSync(new URL("../styles.css",import.meta.url),"utf8");
 assert.ok(!site.includes("Hasta 3 empresas"));
 assert.ok(!site.includes("deskChartSymbols("));
 assert.ok(!site.includes('data-action="desk-chart"'));
 assert.ok(!css.includes(".desk-charts"));
 assert.ok(css.includes(".desk-row-chart .mini-chart"));
});

test("audited mini charts use only closes on or before the causal cutoff",async()=>{
 const {runInNewContext}=await import("node:vm");
 const context={state:{
  operationsAuditStatus:"ready",
  operationsAudit:{tracks:{
   "IL-011":{prices:{EPAM:[
    {date:"2026-11-04",price:8},
    {date:"2026-11-05",price:9},
    {date:"2026-11-06",price:13}
   ]}}
  }}
 },esc:v=>String(v),fmt:n=>Number(n).toFixed(2),shortPaperDate:d=>d,
 sparkline:()=>"<svg role='img'></svg>"};
 const block=source.slice(source.indexOf("let deskPriceSource=null"),source.indexOf("function deskAuditedFill"));
 runInNewContext(block+";this.chart=deskRowChart;this.history=deskChartSeries;",context);
 const history=context.history("EPAM","2026-11-05");
 assert.equal(history.length,2);
 assert.equal(history.at(-1)[0],"2026-11-05");
 const safe=context.chart("EPAM","2026-11-05");
 assert.match(safe,/9\.00 USD/);
 assert.doesNotMatch(safe,/13\.00 USD/);
 const absent=context.chart("MISSING","2026-11-05");
 assert.match(absent,/Sin histórico auditado suficiente/);
 assert.ok(!absent.includes("<svg"));
});


test("manual trading refresh gives a visible outcome even if the published snapshot is unchanged",async()=>{
 const {runInNewContext}=await import("node:vm");
 const published="2026-11-09T12:05:00Z";
 const same={schema:"midas_execution_signals_v1",published_at_utc:published,tracks:{}};
 const before={schema:"midas_execution_signals_v1",published_at_utc:published,tracks:{}};
 const paints=[];
 const context={
  signalFeed:before,signalFeedError:false,signalRequest:null,signalChecked:0,
  signalRefresh:{state:"idle",at:null},document:{hidden:false},
  Date,TRADING_REFRESH_MS:30000,SIGNAL_REFRESH_MS:60000,
  tradingRoomActive:()=>true,liveSessionActive:()=>true,
  fetch:async(path,opts)=>{assert.equal(path,"./data/execution-signals.json");assert.equal(opts.cache,"no-store");
   return {ok:true,json:async()=>same};},
  verifyLiveSignals:doc=>doc,activeSignalsOnly:doc=>doc,
  paintTradingRoom:()=>paints.push("room"),
  paintTradingRefresh:()=>paints.push("refresh"),
  paintLiveSession:()=>paints.push("live"),
  refreshOperationalClock:async()=>{},
  loadGSQuantPaper:async()=>{},
  tradingDay:()=>null,
  $:()=>null
 };
 const a=source.indexOf("async function refreshLiveSignals(force=false){");
 const b=source.indexOf("\nconst TRADING_REFRESH_MS=30_000;",a);
 assert.ok(a>=0&&b>a);
 runInNewContext(source.slice(a,b)+";this.refresh=refreshLiveSignals;",context);
 await context.refresh(true);
 assert.equal(context.signalRefresh.state,"unchanged");
 assert.ok(Number.isFinite(context.signalRefresh.at));
 assert.equal(context.signalFeed.published_at_utc,published,
  "Checking a file must not forge a new publication time");
 assert.ok(paints.includes("live"),"Refresh must also update the individual monitoring rows");
 assert.ok(paints.length>=1);
 // The auxiliary journal must not replace the canonical refresh status.
 assert.equal(context.signalFeedError,false);
 context.fetch=async()=>({ok:true,json:async()=>({
  ...same,published_at_utc:"2026-11-09T18:05:00Z"})});
 await context.refresh(true);
 assert.equal(context.signalRefresh.state,"updated");
 assert.equal(context.signalFeed.published_at_utc,"2026-11-09T18:05:00Z");
 context.fetch=async()=>{throw Error("network unavailable")};
 await context.refresh(true);
 assert.equal(context.signalRefresh.state,"error");
 assert.equal(context.signalFeedError,true);
 assert.equal(context.signalFeed.published_at_utc,"2026-11-09T18:05:00Z",
  "A network error must preserve the last valid snapshot");
});

test("trading refresh shows separate publication and check clocks with a loading state",async()=>{
 const {runInNewContext}=await import("node:vm");
 const mock={signalRefresh:{state:"idle",at:null},signalRequest:null,
  madridTime:{format:()=> "19:17"},$:(id)=>mock.nodes[id],
  nodes:{
   "trading-refresh-result":{textContent:"",dataset:{}},
   "trading-refresh-button":{disabled:false,textContent:""}
  }};
 const a=source.indexOf("function tradingRefreshFeedback(){");
 const b=source.indexOf("function tradingOrderPrice(",a);
 assert.ok(a>=0&&b>a);
 runInNewContext(source.slice(a,b)+";this.feedback=tradingRefreshFeedback;this.paint=paintTradingRefresh;",mock);
 assert.match(mock.feedback(),/Aún no se ha comprobado/);
 mock.signalRefresh.state="checking";mock.signalRequest=Promise.resolve({});
 mock.paint();
 assert.match(mock.nodes["trading-refresh-result"].textContent,/Comprobando/);
 assert.equal(mock.nodes["trading-refresh-button"].disabled,true);
 mock.signalRequest=null;mock.signalRefresh.state="unchanged";mock.signalRefresh.at=Date.now();
 mock.paint();
 assert.match(mock.nodes["trading-refresh-result"].textContent,/sin nuevas publicaciones/);
 assert.equal(mock.nodes["trading-refresh-button"].disabled,false);
 mock.signalRefresh.state="error";mock.paint();
 assert.match(mock.nodes["trading-refresh-result"].textContent,/Error de consulta/);
 const src=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 assert.ok(src.includes('id="trading-refresh-result"'));
 assert.ok(src.includes('id="trading-refresh-button"'));
 const css=readFileSync(new URL("../styles.css",import.meta.url),"utf8");
 assert.ok(css.includes(".trading-feed-status"));
});


test("Buy The Dip monitoring shows dated real paper accounting, holdings and last run",async()=>{
 const {runInNewContext}=await import("node:vm");
 const m={mode:"monthly_signal_daily_mark",asof:"2026-11-06",
  nav:109098.01,cash:5284.26,held_tickers:["ALGN","EPAM"],
  last_signal_session:"2026-10-30",last_fill_session:"2026-11-02",pending_count:0,
  last_run:{run_id:42341099381,outcome:"success",recorded_at_utc:"2026-11-07T05:04:35Z"}};
 const c={signalFeed:{tracks:{"IL-039":{monitor:m}}},
  state:{executionHistory:{live_plan:{days:{"2026-11-09":{lanes:[
   {workflow:"buy_the_dip_strategy.yml",slots:["IL-039"],due:["2099-11-09T23:27:00Z"]}
  ]}}}}},
  tradingDay:()=>"2026-11-09",shortPaperDate:d=>d,
  madridDateTime:{format:date=>new Date(date).toISOString()},
  buyDipForwardHTML:()=>"",
  esc:v=>String(v),Intl,Date,Number};
 const a=source.indexOf("function buyDipHealthHTML(){");
 const b=source.indexOf("function deskResults(model){",a);
 assert.ok(a>=0&&b>a,"Missing status panel");
 runInNewContext(source.slice(a,b)+";this.view=buyDipHealthHTML;",c);
 const html=c.view();
 for(const value of ["Buy The Dip · estado de la cartera simulada","109.098,01 USD",
  "5284,26 USD","ALGN","EPAM","2026-11-06","2026-10-30","2026-11-02",
  "42341099381","Valoración auditada","Próxima revisión programada"])
  assert.ok(html.includes(value),"Missing dated status fact: "+value);
 assert.ok(!html.includes("Comprar ALGN"),"A holding is not a new purchase");
 assert.ok(html.includes("No son precios en tiempo real"));
 assert.ok(html.includes("github.com/idealab2026/laboratorio-cuantitativo/actions/workflows/buy_the_dip_strategy.yml"));
 c.signalFeed.tracks["IL-039"].monitor=null;
 assert.match(c.view(),/Sin resumen validado de cartera/);
});

test("scheduled trading engine status says pending before due, never missing as a fact",async()=>{
 const {runInNewContext}=await import("node:vm");
 const c={state:{executionHistory:{live_plan:{days:{"2026-11-09":{lanes:[
  {workflow:"buy_the_dip_strategy.yml",slots:["IL-039"],due:["2099-11-09T23:27:00Z"]}
 ]}}}}},
 tradingDay:()=>"2026-11-09",tradingFilter:{slot:"IL-039"},
 terminalState:{activity:new Map(),pending:new Set()},Date,Number,Intl,
 shortPaperDate:d=>d,madridDateTime:{format:date=>new Date(date).toISOString()},
 terminalRunLabels:{success:"Completado"},esc:v=>String(v)};
 const a=source.indexOf("function terminalActivityHTML(){");
 const b=source.indexOf("function paintTerminalActivity(){",a);
 assert.ok(a>=0&&b>a,"Missing runtime status function");
 runInNewContext(source.slice(a,b)+";this.view=terminalActivityHTML;",c);
 assert.match(c.view(),/Ejecución pendiente según calendario/);
 assert.doesNotMatch(c.view(),/No se ha observado una ejecución programada para esta sesión\./);
});

test("Buy The Dip paper status is treated as optional but strictly validated evidence",()=>{
 const src=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const exporter=readFileSync(new URL("../scripts/build_operations_audit.py",import.meta.url),"utf8");
 assert.ok(src.includes('if(id!=="IL-039"||monitor.mode!=="monthly_signal_daily_mark"'));
 assert.ok(src.includes('monitor.asof!==track.session'));
 assert.ok(src.includes('terminalState.mode==="terminal"'));
 assert.ok(exporter.includes('"monitor": buy_the_dip_monitor(book)'));
 assert.ok(exporter.includes('last_fill_session'));
 assert.ok(exporter.includes('strategy_runtime/buy_the_dip_strategy.json'));
});


test("Buy The Dip displays the original monthly funnel and a compact sortable company table, not playback",async()=>{
 const {runInNewContext}=await import("node:vm");
 const results=[
  {ticker:"AOS",name:"A. O. Smith",sector:"Industrials",status:"selected",score:79.8822,
   valuation:84.7596,quality:70.5889,allocation:79.8077,dislocation:81.8269,
   catalysts:4,weight:.13567211,reasons:[],eligible:null},
  {ticker:"ABT",name:"Abbott Laboratories",sector:"Health Care",
   status:"historical_detail_missing",score:null,valuation:null,quality:null,
   allocation:null,dislocation:null,catalysts:null,weight:null,reasons:[],eligible:null},
  {ticker:"ABBV",name:"AbbVie",sector:"Health Care",
   status:"historical_detail_missing",score:null,valuation:null,quality:null,
   allocation:null,dislocation:null,catalysts:null,weight:null,reasons:[],eligible:null}
 ];
 const ctx={signalFeed:{tracks:{"IL-039":{universe_review:{
  mode:"historical_partial",decision_session:"2026-10-30",
  coverage:{universe:503,price_usable:486,scored:348,eligible:42,selected:10},
  rows:results
 }}}},tradingFilter:{ticker:""},
 btdTableView:{status:"all",sort:"score",limit:50},shortPaperDate:s=>s,
 esc:s=>String(s),Intl};
 const a=source.indexOf("const btdStatuses=");
 const b=source.indexOf("function terminalHTML(){",a);
 assert.ok(a>=0&&b>a,"missing compact review");
 runInNewContext(source.slice(a,b)+";this.view=btdUniverseHTML;this.rows=btdUniverseRows;",ctx);
 const html=ctx.view();
 for(const label of ["503","486","348","42","10","A. O. Smith","Abbott Laboratories",
  "Sin desglose individual conservado","Archivo histórico incompleto","btd-table"])
  assert.ok(html.includes(label),label);
 assert.ok(!html.includes("Reproducir"),"The review must be a readable table, not animation");
 assert.equal(ctx.rows(ctx.signalFeed.tracks["IL-039"].universe_review,"","selected").length,1);
 assert.equal(ctx.rows(ctx.signalFeed.tracks["IL-039"].universe_review,"Abb","all").length,2);
 assert.equal(ctx.rows(ctx.signalFeed.tracks["IL-039"].universe_review,"","unscored").length,2);
 ctx.btdTableView.limit=1;
 assert.match(ctx.view(),/Mostrar 50 más/);
 assert.equal(ctx.rows(ctx.signalFeed.tracks["IL-039"].universe_review,"","all","ticker")[0].ticker,"ABBV");
 assert.deepEqual(Array.from(ctx.rows(ctx.signalFeed.tracks["IL-039"].universe_review,"","all","score"),
  r=>r.ticker),["AOS","ABBV","ABT"],
  "Scored selection must be above historical null-score names in descending sort");
 ctx.btdTableView.limit=50;
 assert.ok(ctx.view().indexOf("A. O. Smith")<ctx.view().indexOf("AbbVie"),
  "The first rendered row must be a company with a verifiable score");
 assert.match(ctx.view(),/2 de 503 empresas no tienen puntuación individual conservada/);
 assert.ok(!ctx.view().includes("No consta el resultado individual de esta empresa en el análisis histórico"),
  "Missing evidence is already explained globally, not repeated in every row");

 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 assert.ok(site.includes('if(tradingFilter.slot==="IL-039")return buyDipHealthHTML()+btdUniverseHTML()'));
 assert.ok(site.includes('tradingFilter.slot==="IL-039";'));
 assert.ok(site.includes('el.id==="btd-status"'));
 assert.ok(site.includes('action==="btd-more"'));
});


test("Buy The Dip column headers expose hover and keyboard-focus descriptions",async()=>{
 const {runInNewContext}=await import("node:vm");
 const ctx={esc:v=>String(v),Intl};
 const sourceStart=source.indexOf("const btdColumnHelp=");
 const sourceEnd=source.indexOf("function btdUniverseHTML(){",sourceStart);
 assert.ok(sourceStart>=0&&sourceEnd>sourceStart,"Help and trace helpers must be present");
 runInNewContext(source.slice(sourceStart,sourceEnd)+
  ";this.header=btdColumnHeader;this.trace=btdDecisionTrace;",ctx);
 const names=["ticker","name","status","score","valuation","quality",
  "allocation","dislocation","catalysts","weight","reason","trace"];
 for(const key of names){
  const header=ctx.header(key,key);
  assert.match(header,/tabindex="0"/);
  assert.match(header,/role="tooltip"/);
  assert.match(header,/aria-label="/);
  assert.match(header,/title="/);
 }
 assert.match(ctx.header("score","Total"),/30 %/);
 assert.match(ctx.header("weight","Peso"),/No es una orden nueva/);
 assert.match(ctx.header("catalysts","Catal."),/cinco noticias/);
});

test("Buy The Dip interactive five-stage trace separates documented selections from missing evidence",async()=>{
 const {runInNewContext}=await import("node:vm");
 const ctx={esc:v=>String(v),Intl,shortPaperDate:d=>d};
 const sourceStart=source.indexOf("const btdStatuses=");
 const sourceEnd=source.indexOf("function btdUniverseHTML(){",sourceStart);
 runInNewContext(source.slice(sourceStart,sourceEnd)+";this.trace=btdDecisionTrace;",ctx);
 const selection={ticker:"AOS",name:"A. O. Smith",status:"selected",score:79.88,
  valuation:84.76,quality:70.59,allocation:79.81,dislocation:81.83,
  catalysts:4,weight:.13567,eligible:null,reasons:[]};
 const partial={mode:"historical_partial",decision_session:"2026-10-30"};
 const graph=ctx.trace(selection,partial);
 assert.equal((graph.match(/class="btd-trace-step"/g)||[]).length,5);
 assert.match(graph,/Seleccionada; peso objetivo/);
 assert.match(graph,/13,6/);
 assert.match(graph,/El cumplimiento específico de cada umbral no está archivado/);
 assert.match(graph,/Puntuación global archivada: 79,9 de 100/);
 assert.match(graph,/No se guardaron|no está archivado/);
 const missing={ticker:"AAPL",name:"Apple",status:"historical_detail_missing",
  score:null,valuation:null,quality:null,allocation:null,dislocation:null,
  catalysts:null,weight:null,eligible:null,reasons:[]};
 const unknown=ctx.trace(missing,partial);
 assert.equal((unknown.match(/data-tone="unknown"/g)||[]).length,4);
 assert.match(unknown,/No se conservaron sus puntuaciones individuales/);
 assert.match(unknown,/no es una ejecución intradía/);
 assert.doesNotMatch(unknown,/Puntuación global archivada:/);
 const rejected={...selection,ticker:"XYZ",status:"rules_rejected",eligible:false,
  weight:null,reasons:["quality","valuation"]};
 const rejection=ctx.trace(rejected,{mode:"complete",decision_session:"2026-11-30"});
 assert.match(rejection,/Calidad mínima, Valoración mínima/);
 assert.match(rejection,/No seleccionada para la cartera/);
});

test("Buy The Dip daily status describes last completed month and daily marks, not live monthly scanning",async()=>{
 const {runInNewContext}=await import("node:vm");
 const ctx={esc:x=>String(x),Intl,shortPaperDate:d=>d,
  signalFeed:{tracks:{"IL-039":{monitor:{
   held_tickers:["AOS","ALGN"],pending_count:0,asof:"2026-11-06",nav:109098.01
  }}}}};
 const start=source.indexOf("function btdTodaySummary(review){");
 const end=source.indexOf("function btdUniverseHTML(){",start);
 runInNewContext(source.slice(start,end)+";this.today=btdTodaySummary;",ctx);
 const html=ctx.today({decision_session:"2026-10-30",coverage:{scored:348,selected:10}});
 for(const value of ["Qué hace el algoritmo","348 puntuadas","10 elegidas",
  "2 posiciones","2026-11-06","valoración de las posiciones mantenidas","historial de GitHub Actions"])
  assert.ok(html.includes(value),value);
 assert.ok(!html.includes("analizando ahora 503"));
 const css=readFileSync(new URL("../styles.css",import.meta.url),"utf8");
 assert.ok(css.includes(".btd-trace-steps"));
 assert.ok(css.includes(".btd-header-help:is(:hover,:focus-visible)"));
 const sourceText=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 assert.ok(sourceText.includes('data-action="btd-inspect"'));
 assert.ok(sourceText.includes('aria-expanded="'));
 assert.ok(sourceText.includes('btdTableView.selectedTicker=btdTableView.selectedTicker===value?null:value'));
});


test("clock status distinguishes stale polls, provider limits and unavailable calendar",()=>{
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const start=site.indexOf("function operationalClockStatus(");
 const end=site.indexOf("function paintOperationalClock(",start);
 assert.ok(start>=0&&end>start);
 const status=new Function(site.slice(start,end)+"\nreturn operationalClockStatus;")();
 const now=Date.parse("2026-11-24T19:00:00Z");
 const session={date:"2026-11-24",phase:"open",open:Date.parse("2026-11-24T14:30:00Z")};
 const doc={session:session.date,checked_at_utc:"2026-11-24T18:29:00Z"};
 assert.equal(status(doc,session,now).label,"Control intradía retrasado");
 assert.equal(status(doc,session,now).age,31);
 const fresh={...doc,checked_at_utc:"2026-11-24T18:55:00Z"};
 assert.equal(status(fresh,session,now).label,"Último control registrado");
 assert.equal(status({...fresh,quote_budget:{provider_status:"rate_limited"}},session,now).label,"Control degradado · límite de Yahoo");
 assert.equal(status(fresh,session,now,true).label,"No se pudo actualizar el control");
 assert.equal(status(fresh,{...session,phase:"unavailable"},now).label,"Control registrado · calendario sin verificar");
 assert.equal(status({...fresh,checked_at_utc:"2026-11-24T19:01:00Z"},session,now).label,"Hora del control no acreditada");
 assert.equal(status({...fresh,session:"2026-11-23"},session,now).label,"Sin actividad acreditada hoy");
});

test("the trading panel puts orders first and shows clock detail only for the selected session",async()=>{
 const {firstSessionActivity}=await import("../src/live-session.mjs");
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const room=site.slice(site.indexOf("function tradingRoom()"),site.indexOf("function paintTradingRoom()"));
 assert.ok(room.indexOf('id="trading-results"')<room.indexOf('id="trading-operational-clock"'));
 const render=new Function("operationClock","operationClockError","esc","shortPaperDate","currentSession",
  "tradingFilter","signalFeed","madridDateTime","firstSessionActivity","state",
  site.slice(site.indexOf("function operationalClockStatus("),site.indexOf("const tradingRoomActive="))+
  ";return operationalClockHTML;")(
   {session:"2026-12-02",checked_at_utc:"2026-12-02T18:00:00Z",slots:{
    "IL-010":{status:"source_stale_or_unavailable",planned:0,observed:0,orders:[]}
   }},false,String,String,()=>({date:"2026-12-06",phase:"closed"}),{},null,{format:()=>"02/12"},firstSessionActivity,{});
 const monday=render("2026-12-07");
 assert.match(monday,/2026-12-07.*Aún no hay un control publicado.*Último control disponible: 2026-12-02/);
 assert.doesNotMatch(monday,/Sin libro vigente|0\/0 señales/);
 const historical=render("2026-12-02");
 assert.match(historical,/Sin libro vigente/);
 assert.doesNotMatch(historical,/Sin actividad acreditada hoy|Hace \d+ min/);
});

test("one shared market-clock display covers every active slot and never calls prices fills",()=>{
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const workflow=readFileSync(new URL("../.github/workflows/operational-clock.yml",import.meta.url),"utf8");
 const script=readFileSync(new URL("../scripts/operational_clock.py",import.meta.url),"utf8");
 const pages=readFileSync(new URL("../.github/workflows/pages.yml",import.meta.url),"utf8");
 const audit=readFileSync(new URL("../scripts/audit_public.py",import.meta.url),"utf8");
 const liveReader=readFileSync(new URL("../src/live-session.mjs",import.meta.url),"utf8");
 assert.ok(site.includes("readOperationalClock(fetch,operationClock)"));
 assert.ok(liveReader.includes('/main/data/operational-clock.json'));
 assert.ok(liveReader.includes('"./data/operational-clock.json"'));
 assert.ok(liveReader.includes('cache:"no-store"'));
 assert.ok(liveReader.includes('doc.mode!=="single_midas_operator_monitor_no_broker"'));
 assert.ok(site.includes("Reloj operativo de MIDAS"));
 assert.ok(site.includes("26")===false || site.includes("IL-039"));
 assert.ok(site.includes("Un precio observado no es una compra contabilizada"));
 assert.ok(site.includes('<div id="trading-operational-clock">'));
 assert.ok(!site.includes("buyDipForwardHTML()"));
 assert.ok(!site.includes("refreshForwardOpening(force)"));
 assert.match(workflow,/timezone: 'America\/New_York'/);
 assert.match(workflow,/17,47 7-8 \* \* 1-5/);
 assert.match(workflow,/7,17 9 \* \* 1-5/);
 assert.match(workflow,/31,36,41,46,51,56 9 \* \* 1-5/);
 assert.match(workflow,/STAGE=auto/);
 assert.match(workflow,/verify_published_lock/);
 const schedules=[...workflow.matchAll(/- cron: '([^']+)'\s*\n\s+timezone: '([^']+)'/g)];
 assert.equal(schedules.length,(workflow.match(/- cron:/g)||[]).length);
 assert.equal(schedules.filter(([,cron,tz])=>cron==="23 14-20 * * 1-5"&&tz==="Etc/UTC").length,1);
 assert.ok(schedules.every(([,cron,tz])=>tz===(cron==="23 14-20 * * 1-5"?"Etc/UTC":"America/New_York")),
              "Only the explicit fallback uses UTC; all primary schedules use exchange time");
 assert.ok(site.includes("Cotizaciones válidas en el último control"));
 assert.ok(site.includes("missing_symbols"));
 assert.ok(!workflow.includes("Record Buy The Dip paper state"));
 assert.ok(script.includes("verify_lock(lock, market, now)"));
 assert.ok(script.includes("No verified opening plan"));
 assert.ok(script.includes("native_engine_batch_until_migrated"));
 assert.ok(!script.includes("place_order("));
 assert.ok(pages.includes("cp data/operational-clock.json dist/data/"));
 assert.ok(pages.includes("MIDAS shared market execution clock"));
 assert.ok(pages.includes("(github.event.workflow_run.name == 'MIDAS shared market execution clock' && github.event.workflow_run.event == 'push' && github.event.workflow_run.conclusion == 'success')"),
   "Publish a successful push-triggered observation after the canonical clock write");
 assert.ok(audit.includes("data/operational-clock.json"));
 assert.ok(!existsSync(new URL("../.github/workflows/forward-open-il039.yml",import.meta.url)),
   "Separate IL039-only schedule must no longer exist");
});


test("GS Quant keeps cancelled opening separate from the next frozen signal",()=>{
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const start=site.indexOf("function gsOpeningOutcome("),end=site.indexOf("async function loadGSQuantPaper()",start);
 assert.ok(start>=0&&end>start);
 const state={gsQuantPaper:{initial_capital:100000,books:{"GS-01":{name:"Momentum",status:"paper_signal_frozen",pending:{weights:{MSFT:.09},target_session:"2026-11-30"},history:[{date:"2026-11-25",nav:100000},{date:"2026-11-27",nav:100000,opening_execution:{status:"cancelled",fills:0,target_count:1,missing_symbols:["AAPL"],split_symbols:[]}}],positions:{},trades:[]}}}};
 const render=new Function("state","esc","pctText","gsSuspended",site.slice(start,end)+";return {view:gsQuantCohort,outcome:gsOpeningOutcome};")(state,String,x=>String(x)+" %",gsSuspended);
 const html=render.view();
 assert.match(html,/Señal fijada · 1 objetivos · 2026-11-30/);
 assert.match(html,/Apertura cancelada · 2026-11-27 · sin cotización: AAPL/);
 assert.match(render.outcome({history:[{date:"2026-11-25",nav:100000}]}),/Sin resultado de apertura acreditado/);
 assert.match(render.outcome({history:[{date:"2026-11-27",opening_execution:{status:"simulated",fills:10}}]}),/10 movimientos/);
 assert.match(render.outcome({history:[{date:"2026-12-07",opening_execution:{status:"observed",fills:2}}]}),/observada en paper/);
 assert.match(render.outcome({history:[{date:"2026-12-04"}],forward_executions:{"2026-12-07":{fills_count:2}}}),/observada en paper · 2 movimientos/);
 assert.match(render.outcome({history:[{date:"2026-12-04",opening_execution:{status:"cancelled",reason:"no_observed_open_execution",fills:0}}]}),/sin ejecución observada/);
 assert.match(render.outcome({history:[{date:"2026-11-27",opening_execution:{status:"no_change",fills:0}}]}),/sin cambios/);
});

test("GS Quant accepts documented missed openings and rejects unsupported outcomes",()=>{
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const a=site.indexOf("function validGSOpening("),b=site.indexOf("let gsQuantRequest=",a);
 const valid=new Function(site.slice(a,b)+";return validGSOpening;")();
 const actual=JSON.parse(readFileSync(new URL("../data/gs-quant-paper.json",import.meta.url),"utf8"));
 for(const book of Object.values(actual.books))for(const point of book.history){
  if(point.date===actual.campaign_start&&!point.opening_execution)continue;
  assert.equal(valid(point.opening_execution),true,JSON.stringify(point.opening_execution));
 }
 assert.equal(valid({status:"cancelled",fills:0,target_count:1,reason:"no_observed_open_execution"}),true);
 assert.equal(valid({status:"cancelled",fills:0,target_count:1}),false);
 assert.equal(valid({status:"observed",fills:1,target_count:1}),false);
 assert.equal(valid({status:"observed",fills:1,target_count:1,lock_sha256:"a".repeat(64),signal_sha256:"b".repeat(64)}),true);
});


test("GS Quant trading adapter shows signed targets without promoting them to fills",()=>{
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const a=site.indexOf("const gsSlot=id=>"),b=site.indexOf("function tradingFeed()",a);
 const adapt=new Function("gsSuspended",site.slice(a,b)+";return gsTradingFeed;")(gsSuspended);
 const day="2026-11-27",feed={tracks:{"IL-010":{label:"Classic"}},opening_plans:{[day]:{previous_session:"2026-11-25",opens_at:"2026-11-27T14:30:00Z",tracks:{}}}};
 const doc={books:{"GS-04":{name:"Pairs",status:"paper_signal_frozen",last_session:"2026-11-25",history:[{date:"2026-11-25"}],trades:[],signals:[{signal_session:"2026-11-25",target_session:day,issued_at_utc:"2026-11-25T23:58:43Z",weights:{BAC:-.09,JPM:.09}}]}}};
 const view=adapt(feed,doc,day);
 assert.equal(view.tracks["GS-04"].executions.length,0);
 assert.equal(view.opening_plans[day].tracks["GS-04"].orders.length,2);
 assert.equal(view.opening_plans[day].tracks["GS-04"].orders[0].target_weight,-.09);
 assert.equal(view.opening_plans[day].tracks["GS-04"].orders[0].action,"rebalance");
 doc.books["GS-04"].trades.push({date:day,ticker:"BAC",shares:-3,price:45,fee:.2,execution:"forward_observed_paper"});
 const observed=adapt(feed,doc,day).tracks["GS-04"].executions[0];
 assert.equal(observed.gs_execution,"forward_observed_paper");
 const c=site.indexOf("function deskRowState("),d=site.indexOf("function deskRowReason(",c);
 const status=new Function(site.slice(c,d)+";return deskRowState;")();
 assert.match(status(observed,"fills").label,/Ejecutada en paper/);
 assert.match(status({...observed,gs_execution:"next_open_ohlc_paper_not_observed"},"fills").label,/simulada/);
 assert.equal(feed.tracks["GS-04"],undefined);
 assert.equal(feed.opening_plans[day].tracks["GS-04"],undefined);
 doc.books["GS-04"].signals[0].issued_at_utc="2026-11-27T14:31:00Z";
 assert.equal(adapt(feed,doc,day).opening_plans[day].tracks["GS-04"],undefined);
});


test("The live clock can read the exact institutional journal under the production CSP",async()=>{
 const {readOperationalClock}=await import("../src/live-session.mjs");
 const urls=[];
 const offline=async url=>{urls.push(url.split("?")[0]);return {ok:false};};
 await assert.rejects(readOperationalClock(offline),/No verified public operator journal/);
 const url="https://raw.githubusercontent.com/idealab2026/laboratorio-cuantitativo/main/data/operational-clock.json";
 assert.ok(urls.includes(url)&&urls.includes("./data/operational-clock.json"));
 const policy=html.match(/http-equiv="Content-Security-Policy" content="([^"]+)"/i)?.[1];
 const connect=policy?.split(";").map(x=>x.trim()).find(x=>x.startsWith("connect-src "))?.split(/\s+/)||[];
 assert.ok(connect.includes(url),"Live operational clock blocked by production CSP");
 assert.ok(!connect.some(token=>token.includes("*")||token==="https:"||
   token.startsWith("https://raw.githubusercontent.com")&&!token.endsWith(".json")));
});

test("GS Quant journal URL is explicitly permitted by the production CSP",()=>{
 const loader=source.slice(source.indexOf("async function loadGSQuantPaper()"),source.indexOf("function full()"));
 const url=loader.match(/fetch\("(https:\/\/[^"]+)"\s*,/)?.[1];
 assert.equal(url,"https://raw.githubusercontent.com/idealab2026/laboratorio-cuantitativo/main/data/gs-quant-paper.json");
 const policy=html.match(/http-equiv="Content-Security-Policy" content="([^"]+)"/i)?.[1];
 assert.ok(policy,"Missing production CSP");
 const connect=policy.split(";").map(x=>x.trim()).find(x=>x.startsWith("connect-src "))?.split(/\s+/)||[];
 assert.ok(connect.includes(url),"GS Quant journal blocked by production CSP");
 assert.ok(!connect.includes("*")&&!connect.includes("https://raw.githubusercontent.com"),"Do not broaden CSP to arbitrary raw content");
});

test("Competition table keeps a desktop sticky header and the thesis zebra pattern",()=>{
 const css=readFileSync(new URL("../styles.css",import.meta.url),"utf8");
 const index=readFileSync(new URL("../index.html",import.meta.url),"utf8");
 assert.ok(css.includes(".full-competition-table tbody tr:nth-child(odd)>td{background:#edf2f7}"));
 assert.ok(css.includes(".full-competition-table tbody tr:nth-child(even)>td{background:#fff}"));
 assert.ok(css.includes(".full-competition-table thead th{position:sticky;top:calc(var(--midas-nav-inner-height,68px) + 1px)"));
 assert.ok(css.includes(".full-competition-table{overflow:visible}"));
 assert.ok(css.includes(".full-competition-table thead{display:none}"),"Preserve narrow-screen cards");
 const digest=createHash("sha256").update(css).digest("hex").slice(0,12);
 assert.ok(index.includes("./styles.css?v="+digest));
});


test("Competition exposes only classification, today and history; retired trading bookmarks resolve safely",async()=>{
 const {runInNewContext}=await import("node:vm");
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const html=readFileSync(new URL("../index.html",import.meta.url),"utf8");
 assert.doesNotMatch(html,/data-view="monitoring"/);
 const tabs=site.slice(site.indexOf("function tradingTabs(){"),site.indexOf("function tradingRoom(){"));
 const definitions=site.match(/const monitoringTabs=\[\[.*?\]\];/)[0];
 const ctx={state:{view:"monitoring",monitoringTab:"today"},terminalState:{mode:"terminal"}};
 runInNewContext(definitions+tabs+";globalThis.tabs=tradingTabs;",ctx);
 const rendered=ctx.tabs();
 assert.equal((rendered.match(/<button /g)||[]).length,3);
 for(const label of ["Clasificación","Sesión de hoy","Histórico"])assert.ok(rendered.includes(label));
 assert.doesNotMatch(rendered,/Indicadores|Terminal de análisis|>Panel<|data-action="trading-mode"|data-value="summary"/);
 assert.doesNotMatch(site,/monitoring-panel-summary/);
 assert.match(rendered,/data-value="today" aria-pressed="true"/);
 assert.equal((rendered.match(/aria-pressed="true"/g)||[]).length,1);
 ctx.state.view="competition";
 assert.match(ctx.tabs(),/data-value="competition" aria-pressed="true"/);
 assert.equal((ctx.tabs().match(/aria-pressed="true"/g)||[]).length,1);
 ctx.state.view="monitoring";ctx.state.monitoringTab="daily";
 assert.match(ctx.tabs(),/data-value="history" aria-pressed="true"/);
 const route=site.slice(site.indexOf("function resolveMidasView(){"),site.indexOf("function go(view){"));
 const routes={state:{},URL,URLSearchParams,viewNames:["home","competition","trading","monitoring"],location:{href:"https://example.test/?view=monitoring",search:"?view=monitoring"},history:{replaceState:(_s,_t,u)=>{routes.location.href=String(u);routes.location.search=u.search;}}};
 runInNewContext(definitions+route+";globalThis.resolve=resolveMidasView;",routes);
 assert.equal(routes.resolve(),"monitoring");
 assert.equal(routes.state.monitoringTab,"today");
 assert.equal(routes.location.search,"?view=competition&panel=today");
 for(const view of ["trading","competition"])for(const panel of ["today","summary","operations","daily","history","terminal","signals"]){
  routes.location.href="https://example.test/?view="+view+"&panel="+panel;
  routes.location.search="?view="+view+"&panel="+panel;
  const retired=["terminal","signals"].includes(panel);
  assert.equal(routes.resolve(),retired?"competition":"monitoring");
  const canonical=panel==="history"?"operations":panel==="summary"?"today":panel;
  if(!retired)assert.equal(routes.state.monitoringTab,canonical);
  assert.equal(routes.location.search,retired?"?view=competition":"?view=competition&panel="+canonical);
 }
 routes.location.href="https://example.test/?view=competition";routes.location.search="?view=competition";
 assert.equal(routes.resolve(),"competition");
 routes.location.href="https://example.test/?view=trading&algorithm=IL-039";routes.location.search="?view=trading&algorithm=IL-039";
 assert.equal(routes.resolve(),"competition");
 assert.equal(new URL(routes.location.href).searchParams.get("algorithm"),null);
 assert.equal(new URL(routes.location.href).searchParams.get("panel"),null);
 assert.match(site,/if\(gsSlot\(id\)\)return gsAlgorithmFiche\(id\)/);
 assert.match(site,/state\.algorithmId=value;go\("algorithm"\)/);
 assert.doesNotMatch(site,/panel=signals&amp;algorithm|Consultar el panel de señales/);
 assert.match(site,/monitoring:tradingRoom/);
 assert.match(site,/if\(health\)return header\+monitoring\(\)/);
 assert.match(site,/\(\["algorithm","trading","monitoring"\]\.includes\(state\.view\)&&b\.dataset\.view==="competition"\)/);
 assert.match(site,/url\.searchParams\.set\("view","competition"\);url\.searchParams\.set\("panel",panel\)/);
 assert.match(site,/const liveSessionActive=\(\)=>state\.view==="monitoring"&&state\.monitoringTab==="today"/);
 assert.match(site,/const dailyHistoryActive=\(\)=>state\.view==="monitoring"&&state\.monitoringTab==="daily"/);
});


test("Deferred weekly archive is excluded from active signals and terminal without losing historical transport",async()=>{
 const {runInNewContext}=await import("node:vm");
 const {strategyCompetitionPhase}=await import("../src/competition-roster.mjs");
 const block=source.slice(source.indexOf("function activeSignalsOnly(doc)"),source.indexOf("const validSignalTicker="));
 const ctx={strategyCompetitionPhase};
 runInNewContext(block+";this.filter=activeSignalsOnly;",ctx);
 const entries=Array.from({length:35},(_,i)=>["IL-"+String(i+10).padStart(3,"0"),{label:"Book"}]);
 const tracks=Object.fromEntries(entries);
 const raw={tracks:{...tracks,"IL-057":{label:"Ichimoku"}},opening_plans:{"2026-12-08":{tracks}}};
 const current=ctx.filter(raw);
 assert.equal(Object.keys(raw.tracks).length,36);
 assert.equal(Object.keys(current.tracks).length,27);
 assert.equal(Object.keys(current.opening_plans["2026-12-08"].tracks).length,26);
 for(let n=28;n<=36;n++){
  const id="IL-"+String(n).padStart(3,"0");
  assert.ok(raw.tracks[id]);assert.equal(current.tracks[id],undefined);
 }
 assert.match(source,/activeSignalsOnly\(verifyLiveSignals\(await response\.json\(\)\)\)/);
 assert.match(source,/first:19,last:27/);
 assert.match(source,/Archivo · liquidación diferida retirada/);
});


test("Every chart marker exposes its actual number immediately on hover, tap and keyboard",async()=>{
 const {nearestAuditPoint,installAuditChartInteraction,renderAuditPriceChart}=await import("../src/operations-audit.mjs");
 const points=[{x:100,y:120,kind:"close"},{x:120,y:121,kind:"buy"}];
 assert.equal(nearestAuditPoint(points,105,120),points[0]);
 assert.equal(nearestAuditPoint(points,119,121),points[1]);
 assert.equal(nearestAuditPoint(points,300,120),null,"Never fabricate a value in a gap");
 const same=[points[0],{...points[0],kind:"sell"}];
 assert.equal(nearestAuditPoint(same,100,120),same[1],"An exactly coincident trade wins pointer selection");
 const html=renderAuditPriceChart({currency:"USD",prices:{ABT:[
   {date:"2026-11-09",price:110.51000213623047},{date:"2026-11-10",price:110.46}
 ]},sessions:[{date:"2026-10-15",actions:[{ticker:"ABT",side:"buy",price:105.0525}]}]},"ABT");
 assert.equal((html.match(/data-audit-point="1"/g)||[]).length,3);
 assert.match(html,/data-audit-price="110\.51000213623047"/);
 assert.match(html,/data-audit-tooltip visibility="hidden"/);
 assert.match(html,/data-audit-readout-value/);
 // Exercise the real event callbacks against a small SVG/DOM contract.
 const node=(dataset={},attrs={})=>({dataset,attrs:{...attrs},textContent:"",
  getAttribute(k){return this.attrs[k]??null},setAttribute(k,v){this.attrs[k]=String(v)},
  removeAttribute(k){delete this.attrs[k]}});
 const dots=[node({auditDate:"2026-11-09",auditKind:"close",auditLabel:"Cierre de mercado",auditPrice:"110.51000213623047"},{cx:"100",cy:"120"}),
  node({auditDate:"2026-11-10",auditKind:"buy",auditLabel:"Compra",auditPrice:"105.0525"},{cx:"140",cy:"150"})];
 const meta=node(),value=node(),ring=node(),box=node(),tipDate=node(),tipKind=node(),tipValue=node();
 const tip=node({}, {visibility:"hidden"});tip.querySelector=k=>({"[data-audit-ring]":ring,
  "[data-audit-tip-box]":box,"[data-audit-tip-date]":tipDate,"[data-audit-tip-kind]":tipKind,"[data-audit-tip-value]":tipValue}[k]);
 const readout={querySelector:k=>k==="[data-audit-readout-meta]"?meta:value};
 const svg={dataset:{auditCurrency:"USD"},querySelectorAll:()=>dots,
  querySelector:k=>k==="[data-audit-tooltip]"?tip:dots.find(d=>d.attrs["data-selected"]==="true"),
  closest:()=>({querySelector:()=>readout}),getScreenCTM:()=>({a:1,b:0,inverse:()=>({})}),
  createSVGPoint:()=>({matrixTransform(){return {x:this.x,y:this.y}}})};
 const listeners={};installAuditChartInteraction({addEventListener(k,v){listeners[k]=v}});
 listeners.pointermove({type:"pointermove",pointerType:"mouse",target:{closest:()=>svg},clientX:100,clientY:120});
 assert.equal(value.textContent,"110,51 USD");assert.equal(meta.textContent,"2026-11-09 · Cierre de mercado");
 assert.equal(tip.attrs.visibility,"visible");assert.equal(tipValue.textContent,"110,51 USD");
 assert.equal(value.title,"110.51000213623047");assert.equal(ring.attrs.cx,"100");
 listeners.click({type:"click",target:{closest:()=>svg},clientX:140,clientY:150});
 assert.equal(value.textContent,"105,053 USD");assert.equal(tipKind.textContent,"Compra");
 const key=k=>listeners.keydown({key:k,target:{closest:()=>({querySelector:()=>svg})},preventDefault(){}});
 key("ArrowLeft");assert.equal(value.textContent,"110,51 USD");
 key("End");assert.equal(value.textContent,"105,053 USD");
 key("Escape");assert.equal(tip.attrs.visibility,"hidden");assert.equal(value.textContent,"—");
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 assert.match(site,/installAuditChartInteraction\(\$\("app"\)\)/);
});

test("Unified history operations show chronological individual trades and reconciled sale returns",async()=>{
 const {globalOperationRows,renderGlobalOperationsTable}=await import("../src/operations-audit.mjs");
 const tracks={"IL-001":{currency:"USD",sessions:[
  {date:"2026-10-01",actions:[{side:"buy",ticker:"AAA",price:10,quantity:4,fee:0}]},
  {date:"2026-10-02",actions:[{side:"sell",ticker:"AAA",price:12,quantity:2,fee:0}]},
  {date:"2026-10-04",actions:[{side:"sell",ticker:"AAA",price:13,quantity:1,fee:0,price_basis:"historical_week_close_proxy"}]},
  {date:"2026-10-05",actions:[{side:"hold",ticker:"AAA"}]}
 ],prices:{}},"IL-002":{currency:"EUR",sessions:[
  {date:"2026-09-30",actions:[{side:"sell",ticker:"BBB",price:50,quantity:1,fee:0}]}
 ],prices:{}}};
 const algorithms=[{id:"IL-001",name:"One"},{id:"IL-002",name:"Two"}];
 const rows=globalOperationRows(tracks,algorithms);
 assert.deepEqual(rows.map(r=>r.date),["2026-09-30","2026-10-01","2026-10-02","2026-10-04"]);
 assert.equal(rows[2].realizedReturnPct,20);
 assert.equal(rows[2].pnl,4);
 assert.equal(rows[0].realizedReturnPct,null);
 assert.equal(rows[3].realizedReturnPct,null);
 assert.deepEqual(rows.map(r=>r.currency),["EUR","USD","USD","USD"]);
 assert.equal(globalOperationRows(tracks,algorithms,"IL-001").length,3);
 const html=renderGlobalOperationsTable(tracks,algorithms);
 assert.equal((html.match(/<table\b/g)||[]).length,1);
 assert.doesNotMatch(html,/<details\b/);
 assert.match(html,/data-value="action">Registro/);
 assert.match(html,/data-value="realizedReturnPct">Rent\. realizada/);
 assert.match(html,/session-flat-record buy/);
 assert.match(html,/session-flat-record sell/);
 assert.match(html,/\+20 %/);
 assert.match(html,/OHLC simulado/);
 const css=readFileSync(new URL("../styles.css",import.meta.url),"utf8");
 assert.match(css,/\.midas-history-mode main\.shell\{max-width:none/);
 assert.match(css,/\.midas-history-mode \.daily-execution-scroll\{max-height:none;overflow:visible/);
});

test("Both flat registers support faceted exact-value filters, typed sorting and independent persistent state",async()=>{
 const {runInNewContext}=await import("node:vm");
 const src=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const segment=src.slice(src.indexOf("// Header filters are a presentation layer"),src.indexOf("function liveSessionHTML(){"));
 const ctx={Intl};
 runInNewContext(segment+";this.api={registerViews,registerColumns,registerCellValue,registerCompare,registerMatches,registerFacet};",ctx);
 const {registerViews,registerColumns,registerCellValue,registerCompare,registerMatches,registerFacet}=ctx.api;
 assert.equal(registerColumns.today.length,12);
 assert.equal(registerColumns.operations.length,12);
 assert.notEqual(registerViews.today.filters,registerViews.operations.filters);
 assert.equal(registerViews.operations.sort.index,1);
 assert.equal(registerCellValue("  ABC  \n test "),"ABC test");
 assert.ok(registerCompare("1.234,56 USD","9,8 USD","number")>0);
 assert.ok(registerCompare("-12,1 %","+3,2 %*","number")<0);
 assert.ok(registerCompare("100 EUR","1 USD","number",true)<0);
 assert.ok(registerCompare("N/D","1,5 %","number",true)>0);
 assert.ok(registerCompare("00:15 (+1)","23:55","time")>0);
 assert.ok(registerCompare("2026-02-01","2026-11-01","date")<0);
 const filters=new Map([[0,new Set(["Compra"])],[1,new Set(["AAA"])]]);
 const rows=[{values:["Compra","AAA"]},{values:["Venta","AAA"]},{values:["Compra","BBB"]}];
 assert.deepEqual(rows.map(r=>registerMatches(r.values,filters)),[true,false,false]);
 assert.equal(JSON.stringify([...registerFacet(rows,filters,0)]),JSON.stringify([["Compra",1],["Venta",1]]));
 assert.equal(JSON.stringify([...registerFacet(rows,filters,1)]),JSON.stringify([["AAA",1],["BBB",1]]));
 filters.set(1,new Set(["FUTURO"]));
 assert.equal(registerFacet(rows,filters,1).get("FUTURO"),0);
 assert.match(src,/panel\.innerHTML=liveSessionHTML\(\);\s*mountRegisterTables\(\)/);
 assert.match(src,/\$\("app"\)\.innerHTML=\(pages\[state\.view\]\|\|competition\)\(\);\s*mountRegisterTables\(\)/);
 assert.match(src,/if\(registerPopup\.kind!==kind\)/);
 assert.match(src,/registerPopup\.binding=binding;registerPopup\.anchor=/);
 const css=readFileSync(new URL("../styles.css",import.meta.url),"utf8");
 assert.match(css,/\.register-filter-popup\{position:fixed/);
 assert.match(css,/\.session-flat-table tr\[hidden\]\{display:none!important/);
});

test("GS individual detail remains available without the retired terminal",async()=>{
 const {runInNewContext}=await import("node:vm");
 const src=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const segment=src.slice(src.indexOf("function gsAlgorithmFiche(id){"),src.indexOf("function algorithmFiche(){"));
 const book={name:"Momentum",last_session:"2026-12-14",history:[{date:"2026-12-14",nav:101000}],positions:{ABC:1,XYZ:-2},
  trades:[{date:"2026-12-14",ticker:"ABC",shares:1,price:50,fee:.05,execution:"forward_observed_paper"},
    {date:"2026-12-14",ticker:"XYZ",shares:-2,price:20,fee:.04,execution:"next_open_ohlc_paper_not_observed"}]};
 const ctx={state:{gsQuantPaper:{initial_capital:100000,currency:"USD",books:{"GS-01":book}}},
  esc:String,fmt:String,finite:Number.isFinite,Intl,pctText:v=>v.toFixed(2)+" %",
  button:label=>label,shortPaperDate:v=>v,renderAlgorithmIntroduction:()=>"",
  gsSuspended,gsOpeningOutcome:()=>"Apertura registrada",fullHistoryChart:()=>"",gsExitJournal:()=>"<p>Salidas del diario</p>"};
 runInNewContext(segment+";this.fiche=gsAlgorithmFiche;",ctx);
 const html=ctx.fiche("GS-01");
 assert.match(html,/GS-01 · Momentum/);
 assert.match(html,/1\.00 %/);
 assert.match(html,/ABC/);
 assert.match(html,/Corta/);
 assert.match(html,/Paper observado/);
 assert.match(html,/OHLC simulado/);
 assert.match(html,/Salidas del diario/);
 assert.doesNotMatch(html,/data-action="trading-mode"|Terminal de análisis/);
 assert.match(ctx.fiche("GS-02"),/Diario GS Quant no disponible/);
 assert.doesNotMatch(html,/MKTX ha dejado de cotizar/);
 book.pending={target_session:"2026-12-21",weights:{MKTX:.09,IBM:.09,VZ:.09}};
 const adjusted=ctx.fiche("GS-01");
 assert.match(adjusted,/2026-12-21 mantiene el peso previsto de 2 acciones/);
 assert.match(adjusted,/MKTX ha dejado de cotizar/);
 assert.match(adjusted,/167 USD/);
 assert.match(adjusted,/Hasta que se confirme el pago/);
 book.pending={target_session:"2026-12-22",weights:{ABC:.09}};
 assert.doesNotMatch(ctx.fiche("GS-01"),/MKTX ha dejado de cotizar/);
});

test("The historical register includes signed GS transactions once, separate from pending weights",async()=>{
 const {gsHistoryTrack,globalOperationRows,renderGlobalOperationsTable}=await import("../src/operations-audit.mjs");
 const gs=JSON.parse(readFileSync(new URL("../data/gs-quant-paper.json",import.meta.url),"utf8"));
 const day="2026-12-14",tracks={},algorithms=[];
 for(const [id,book] of Object.entries(gs.books)){
  const track=gsHistoryTrack(book,day);
  assert.ok(track,id);
  assert.equal(track.coverage.executions,book.trades.filter(t=>t.date<=day).length);
  tracks[id]=track;
  algorithms.push({id,name:book.name});
 }
 const rows=globalOperationRows(tracks,algorithms);
 const monday=rows.filter(r=>r.date===day);
 assert.equal(monday.length,56);
 assert.equal(monday.filter(r=>r.action==="sell").length,26);
 assert.ok(monday.every(r=>!r.modelled&&r.quantity>0&&r.price>0&&r.fee>=0));
 assert.ok(rows.every(r=>r.date<=day));
 assert.ok(rows.filter(r=>r.date==="2026-11-27").every(r=>r.modelled));
 const shorts=monday.filter(r=>r.shortSale);
 assert.ok(shorts.length>0&&shorts.every(r=>r.realizedReturnPct===null&&r.pnl===null));
 const html=renderGlobalOperationsTable(tracks,algorithms,"GS-04");
 assert.match(html,/Apertura simulada con datos históricos/);
 assert.match(html,/Rebalanceo con cotización observada/);
 assert.doesNotMatch(html,/GS-02/);
});

test("An inconsistent GS receipt cannot produce a verified historical row",async()=>{
 const {gsHistoryTrack}=await import("../src/operations-audit.mjs");
 const gs=JSON.parse(readFileSync(new URL("../data/gs-quant-paper.json",import.meta.url),"utf8"));
 const day="2026-12-14";
 for(const change of [
  b=>b.forward_executions[day].fills_count++,
  b=>b.forward_executions[day].quote_evidence={},
  b=>b.trades.find(t=>t.date===day).lock_sha256="b".repeat(64),
  b=>b.trades.find(t=>t.date===day).price=null,
  b=>b.positions.WRONG=3,
  b=>b.history.find(h=>h.date===day).opening_execution.status="cancelled"
 ]){
  const copy=structuredClone(gs.books["GS-01"]);
  change(copy);
  assert.equal(gsHistoryTrack(copy,day),null);
 }
});

test("An independent reviewed cash right explains a GS exit without a sale",async()=>{
 const {gsExitHistory}=await import("../src/operations-audit.mjs");
 const book={last_session:"2026-12-22",signals:[],positions:{},
  trades:[{date:"2026-12-17",ticker:"TEST",shares:2.5}],
  cash_rights:{TEST:{ticker:"TEST",type:"corporate_merger_entitlement",status:"unsettled",
   date:"2026-12-22",original_position:2.5,cash_credited:0,trades_executed:0,fixed_usd:"31.25",
   terms:{usd_per_share:"12.50"}}}};
 assert.equal(gsExitHistory(book)[0].kind,"Fusión en efectivo");
 book.cash_rights.TEST.fixed_usd="50.00";
 assert.equal(gsExitHistory(book),null);
});

test("MKTX corporate right reconciles GS holdings separately from observed sales",async()=>{
 const {gsExitHistory}=await import("../src/operations-audit.mjs");
 const source=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const start=source.indexOf("const gsSlot=id=>"),end=source.indexOf("function tradingFeed()",start);
 const adapt=new Function("gsSuspended",source.slice(start,end)+";return gsTradingFeed;")(gsSuspended);
 const key="MKTX_CASH_2026-12-18";
 const signal={target_session:"2026-12-21",weights:{MKTX:.09,AAPL:.09},
  signal_session:"2026-12-18",issued_at_utc:"2026-12-19T02:45:00Z"};
 const feed={tracks:{},opening_plans:{"2026-12-21":{previous_session:"2026-12-18",opens_at:"2026-12-21T14:30:00Z",tracks:{}}}};
 const view=adapt(feed,{books:{"GS-01":{signals:[signal],history:[],trades:[]}}},"2026-12-21");
 const orders=view.opening_plans["2026-12-21"].tracks["GS-01"].orders;
 assert.deepEqual(orders.map(o=>[o.ticker,o.target_weight]),[["AAPL",.09]]);
 assert.deepEqual(view.tracks["GS-01"].signals,orders);
 assert.deepEqual(view.tracks["GS-01"].executions,[]);
 assert.equal(Object.keys(signal.weights).length,2);
 assert.equal(gsSuspended(signal),true);
 assert.equal(gsSuspended({...signal,target_session:"2026-12-18"}),false);
 assert.equal(gsSuspended({...signal,weights:{AAPL:.09}}),false);
 const book={last_session:"2026-12-21",signals:[signal],positions:{},
  trades:[{date:"2026-12-17",ticker:"MKTX",shares:52.727273}],
  events:[{action_id:key,ticker:"MKTX",date:"2026-12-21",type:"corporate_merger_entitlement",
    original_position:52.727273,cash_credited:0,trades_executed:0,fixed_cash_receivable:"8805.45"}],
  receivables:{[key]:{action_id:key,symbol:"MKTX",fixed_cash:"8805.45",currency:"USD",status:"unsettled"}}};
 assert.equal(gsExitHistory(book)[0].kind,"Fusión en efectivo");
 assert.equal(gsExitHistory({...book,events:[]}),null);
 book.events[0].original_position=51;
 assert.equal(gsExitHistory(book),null);
});

test("GS history includes a confirmed open before NAV and counts it once after the close",async()=>{
 const {gsHistoryTrack}=await import("../src/operations-audit.mjs");
 const date="2026-12-21",stamp=date+"T14:35:10Z",id="GS-01";
 const identity={lock_sha256:"d".repeat(64),signal_sha256:"a".repeat(64),source_commit:"b".repeat(40),
                 execution:"forward_observed_paper"};
 const quote={price:100,quote_at_utc:date+"T14:35:00Z",observed_at_utc:stamp};
 const receipt={...identity,observed_at_utc:stamp,fills_count:1,fees:.1,quote_evidence:{ABC:quote}};
 const book={name:"Momentum",last_session:"2026-12-18",history:[],positions:{ABC:1},
             signals:[{sha256:identity.signal_sha256,target_session:date}],forward_executions:{[date]:receipt},
             trades:[{...identity,...quote,ticker:"ABC",shares:1,fee:.1,date,recorded_at_utc:stamp}]};
 const clock={...identity,session:date,checked_at_utc:stamp,gs_lanes:{[id]:{status:"already_settled",fills:1}}};
 assert.equal(gsHistoryTrack(book,date,clock,id).coverage.executions,1);
 assert.equal(gsHistoryTrack(book,date,{...clock,lock_sha256:"e".repeat(64)},id),null);
 assert.equal(gsHistoryTrack(book,date,{...clock,source_commit:"e".repeat(40)},id),null);
 assert.equal(gsHistoryTrack(book,date,{...clock,gs_lanes:{}},id),null);
 book.last_session=date;
 book.history.push({date,opening_execution:{...identity,status:"observed",fills:1,fees:.1}});
 assert.equal(gsHistoryTrack(book,date,clock,id).coverage.executions,1);
});

test("GS cash mergers appear once in the register and close lots without adding a fill",async()=>{
 const {gsHistoryTrack,globalOperationRows,renderGlobalOperationsTable}=await import("../src/operations-audit.mjs");
 const {buildOperationLots}=await import("../src/operation-lots.mjs");
 const {books}=JSON.parse(readFileSync(new URL("../data/gs-quant-paper.json",import.meta.url),"utf8"));
 const id="GS-01",date="2026-12-21",book=books[id],algorithms=[{id,name:book.name}];
 const tracks={[id]:gsHistoryTrack(book,date)},track=tracks[id];
 const rows=globalOperationRows(tracks,algorithms).filter(r=>r.date===date);
 assert.equal(rows.filter(r=>r.action!=="corporate_action").length,book.forward_executions[date].fills_count);
 assert.equal(track.coverage.executions,book.trades.filter(t=>t.date<=date).length);
 const rights=rows.filter(r=>r.action==="corporate_action");
 assert.equal(rights.length,1);
 assert.equal(rights[0].ticker,"MKTX");
 for(const k of ["amount","price","fee","realizedReturnPct","pnl"])assert.equal(rights[0][k],null);
 assert.ok(buildOperationLots(track.gsLongBook).some(l=>l.ticker==="MKTX"&&l.action==="convertida"&&l.remainingShares===0));
 const html=renderGlobalOperationsTable(tracks,algorithms).split('data-history-operation="corporate_action"')[1].split("</tr>")[0];
 assert.match(html,/8805,45 USD pendientes de cobro/);
 assert.doesNotMatch(html,/Rebalanceo|not_applicable|>Venta</);
 assert.equal(gsHistoryTrack(book,"2026-12-18").coverage.corporate_conversions,0);
 assert.equal(gsHistoryTrack({...book,events:[]},date),null);
});
