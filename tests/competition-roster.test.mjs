import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {verifyFullRoster,currentRoster,filterRoster,technicalStage,technicalCoverage,verifyStrategyCandidates,filterStrategyCandidates,gsCompetitionRows,FULL_SORT_KEYS,sortFullCompetitionRows} from "../src/competition-roster.mjs";
import {paperLeaderboard} from "../src/algorithm-detail.mjs";

const doc=JSON.parse(readFileSync(new URL("../data/competition-roster.json",import.meta.url),"utf8"));
test("GS paper books join the general ranking with their own dates and recorded returns",()=>{
 const gs=JSON.parse(readFileSync(new URL("../data/gs-quant-paper.json",import.meta.url),"utf8"));
 const rows=gsCompetitionRows(gs),book=gs.books["GS-02"],row=rows.find(x=>x.id==="GS-02");
 assert.equal(rows.length,6);
 assert.equal(row.record.first_session,book.history[0].date);
 assert.equal(row.record.last_session,book.history.at(-1).date);
 assert.equal(row.record.return_pct,100*(book.history.at(-1).nav/gs.initial_capital-1));
 assert.equal(row.record.comparison.eligible,false);
 assert.equal(rows.find(x=>x.id==="GS-SPY").benchmark,true);
 const general=sortFullCompetitionRows([{id:"IL-010",name:"Otra",record:{return_pct:0}},...rows],{key:"return",ascending:false});
 assert.equal(general.length,7);
 assert.equal(paperLeaderboard([{id:"IL-010",record:{return_pct:-50,first_session:"2026-10-12",session_count:1}},...rows.filter(x=>!x.benchmark)]).gs,true);
 assert.deepEqual(gsCompetitionRows(null),[]);
 const broken=structuredClone(gs);broken.books["GS-02"].history.at(-1).nav=NaN;
 assert.throws(()=>gsCompetitionRows(broken),/Invalid GS paper history/);
});
test("Institutional full-coverage manifest has exactly 64 independent functional slots",()=>{
 const result=verifyFullRoster(doc);
 assert.equal(result.count,64);
 assert.equal(result.groups.length,12);
 assert.equal(result.migrated,0);
 assert.equal(result.withReturns,0);
 assert.deepEqual(result.groups.map(x=>x.count).sort((a,b)=>a-b),[1,1,1,1,2,2,4,9,9,9,9,16]);
 assert.equal(new Set(doc.entries.map(x=>x.slot)).size,64);
 assert.ok(doc.entries.every(x=>x.record_status==="not_migrated"&&x.last_equity===null&&x.history.length===0));
});
test("IL-057 is a daily classic with a dedicated identity and no duplicate research row",()=>{
 const view=currentRoster(doc);
 const group=view.entries.find(x=>x.slot==="IL-011").group;
 assert.equal(filterRoster(view,{group}).length,11);
 assert.deepEqual(filterRoster(view,{group,query:"Ichimoku"}).map(x=>x.slot),["IL-057","IL-068"]);
 assert.equal(verifyFullRoster(view).count,65);
 assert.equal(currentRoster(view).entries.length,65);
 assert.equal(technicalStage("IL-068").id,"weekly_classic");
 assert.equal(view.entries.at(-1).history.length,0);
 assert.equal(doc.entries.length,64);
 assert.equal(technicalStage("IL-057").id,"daily_classic");
 assert.equal(view.entries.filter(x=>x.slot==="IL-057").length,1);
});
test("Functional roster filters both by group and strategy query",()=>{
 const first=doc.entries[0];
 assert.equal(filterRoster(doc,{group:first.group}).length,9);
 assert.equal(filterRoster(doc,{query:first.name}).length>=1,true);
 assert.equal(filterRoster(doc,{query:"inexistente"}).length,0);
});
test("Unmigrated strategy cannot report fabricated profits, timestamps or exposure",()=>{
 for(const edit of [
   x=>x.entries[0].return_pct=12.5,
   x=>x.entries[0].activity="active",
   x=>x.entries[0].last_session="2026-10-30",
   x=>x.entries[0].positions=1,
   x=>x.entries[0].comparison.eligible=true,
   x=>x.entries[0].risk.volatility_pct=10,
   x=>x.entries[0].history=[{session:"2026-10-30",nav:120000}],
   x=>x.entries.pop(),
   x=>x.entries[1].slot=x.entries[0].slot,
   x=>x.data_class="paper_trading_real",
   x=>x.entries[0].record_status="verified_institutional"
 ]){
  const changed=structuredClone(doc);edit(changed);
  assert.throws(()=>verifyFullRoster(changed));
 }
});
test("The 64-row UI is distinct from the existing synthetic competitions",()=>{
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const html=readFileSync(new URL("../index.html",import.meta.url),"utf8");
 const workflow=readFileSync(new URL("../.github/workflows/pages.yml",import.meta.url),"utf8");
 assert.ok(site.includes("function full(){"));
 const loader=readFileSync(new URL("../src/central-roster.mjs",import.meta.url),"utf8");
 assert.ok(site.includes("loadCentralRoster({storage})"));
 assert.ok(loader.includes('"./data/competition-roster.json"'));
 assert.ok(site.includes('full-group-select'));
 assert.ok(site.includes('full-export'));
 assert.ok(site.includes("Sin evidencia comparable"));
 assert.ok(html.includes('data-view="competition"'));
 // Classification must still use the institutional full roster, now inside
 // the unified competition navigation (rather than a standalone trading page).
 const competitionBody=site.slice(site.indexOf("function competition(){"),site.indexOf("function detail(s){"));
 assert.ok(competitionBody.includes("tradingTabs()+full()"));
 assert.doesNotMatch(competitionBody,/syntheticCompetition\(|simulate\(|tradingRoom\(/);
 assert.doesNotMatch(html,/<button[^>]*data-view="trading"/);
 assert.ok(workflow.includes("data/competition-roster.json data/strategy-candidates.json data/institutional-paper-feed.json dist/data/"));
 assert.ok(site.includes("function paperAccountingView(){"));
});

test("Academic origin labels are absent from institutional public output",()=>{
 const groups=new Set(doc.entries.map(x=>x.group));
 assert.ok(groups.has("Selección multicriterio · riesgo"));
 assert.ok(groups.has("Predicción cuantitativa · cuatro enfoques"));
 const readme=readFileSync(new URL("../README.md",import.meta.url),"utf8");
 const manifest=readFileSync(new URL("../data/competition-roster.json",import.meta.url),"utf8");
 const originPattern=/\bTF[GM]\b|\bpersonal_[a-z0-9_]+\b/i;
 assert.doesNotMatch(readme,originPattern);
 assert.doesNotMatch(manifest,originPattern);
});

test("Readiness taxonomy counts only code and never declares economic activity",()=>{
 const counts=technicalCoverage(doc);
 assert.deepEqual(counts,{book_unstarted:13,signal_contract:9,daily_classic:1,pending:41});
 for(const row of doc.entries){
  const stage=technicalStage(row.slot);
  assert.ok(["book_unstarted","signal_contract","daily_classic","pending"].includes(stage.id));
  assert.equal(row.record_status,"not_migrated");
  assert.equal(row.return_pct,null);
 }
 assert.equal(technicalStage("IL-001").id,"book_unstarted");
 assert.equal(technicalStage("IL-010").id,"book_unstarted");
 assert.equal(technicalStage("IL-038").id,"book_unstarted");
 assert.equal(technicalStage("IL-019").id,"signal_contract");
 assert.equal(technicalStage("IL-027").id,"signal_contract");
 assert.equal(technicalStage("IL-045").id,"pending");
 assert.throws(()=>technicalStage("IL-999"));
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 assert.ok(!site.includes("Preparación del motor institucional nuevo:"));
 assert.ok(site.includes("originalStrategyName(item)"));
 assert.ok(site.includes("technicalStage(id).label"));
 assert.ok(site.includes('"Fase técnica"'));
});

test("Satellite Alternative Data registers as research-only 65th candidate, not a 65th signed paper slot",()=>{
 const candidate=JSON.parse(readFileSync(new URL("../data/strategy-candidates.json",import.meta.url),"utf8"));
 assert.deepEqual(verifyStrategyCandidates(candidate),{candidates:3,registeredPaperSlots:64});
 assert.equal(verifyFullRoster(doc).count,64);
 assert.equal(candidate.candidates[0].ordinal,65);
 assert.equal(candidate.candidates[0].id,"IL-R001");
 assert.equal(candidate.candidates[0].return_pct,null);
 assert.equal(candidate.candidates[1].ordinal,66);
 assert.equal(candidate.candidates[1].id,"IL-R002");
 assert.equal(candidate.candidates[1].return_pct,null);
 assert.equal(candidate.candidates[2].ordinal,67);
 assert.equal(candidate.candidates[2].id,"IL-R003");
 assert.equal(candidate.candidates[2].return_pct,null);
 assert.equal(filterStrategyCandidates(candidate,{query:"Global Cyclical Value"}).length,1);
 assert.deepEqual(filterStrategyCandidates(candidate,{query:"capital cycle"}).map(c=>c.id),["IL-R003"]);
 assert.match(candidate.candidates[2].status,/investigación/i);
 assert.doesNotMatch(candidate.candidates[2].limitations,/sin implementación/i);
 for(const field of ["first_signal_at","last_session","positions","return_pct","day_return_pct"]){
  const fake=structuredClone(candidate);
  fake.candidates[2][field]=0;
  assert.throws(()=>verifyStrategyCandidates(fake));
 }
 const legacy=structuredClone(candidate);legacy.candidates.pop();
 assert.equal(verifyStrategyCandidates(legacy).candidates,2);
 const invalid=structuredClone(candidate);invalid.candidates[2].source="https://example.com";
 assert.throws(()=>verifyStrategyCandidates(invalid));
 const active=structuredClone(candidate);active.candidates[2].positions=1;
 assert.throws(()=>verifyStrategyCandidates(active));
 assert.equal(filterStrategyCandidates(candidate,{query:"Debate Alpha"}).length,1);
 assert.equal(filterStrategyCandidates(candidate,{query:"satellite"}).length,1);
 assert.equal(filterStrategyCandidates(candidate,{query:"WMT"}).length,1);
 assert.equal(filterStrategyCandidates(candidate,{query:"cacao"}).length,0);
 const tampered=structuredClone(candidate);tampered.candidates[0].return_pct=25;
 assert.throws(()=>verifyStrategyCandidates(tampered));
 const changed=structuredClone(candidate);changed.candidates[0].first_signal_at="2026-11-02";
 assert.throws(()=>verifyStrategyCandidates(changed));
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 assert.ok(site.includes("loadCandidates()"));
 assert.ok(site.includes("verifyStrategyCandidates(doc)"));
 assert.ok(site.includes("state.strategyCandidates"));
 assert.ok(site.includes('button("Ver detalle","full-detail",id'));
 assert.ok(site.includes("function algorithmFiche(){"));
 const release=readFileSync(new URL("../.github/workflows/pages.yml",import.meta.url),"utf8");
 assert.ok(release.includes("data/strategy-candidates.json data/institutional-paper-feed.json dist/data/"));
});


test("All MIDAS competition headings sort their effective paper records with N/D last",()=>{
 assert.equal(FULL_SORT_KEYS.length,14);
 const rows=[
  {id:"IL-001",name:"A benchmark",group:"Technical",record:{return_pct:-1.4,day_return_pct:0,positions:1,pending_orders:0,last_session:"2026-11-01",risk:{volatility_pct:15,max_drawdown_pct:-3},activity:"Active",currency:"USD",comparison:{eligible:true},history:[{nav:1},{nav:2}]}},
  {id:"IL-002",name:"B strategy",group:"Research",record:{return_pct:8.3,day_return_pct:2.3,positions:0,pending_orders:1,last_session:"2026-11-02",risk:{volatility_pct:22,max_drawdown_pct:-8},activity:"Cash",currency:"EUR",comparison:{eligible:false},history:[{nav:1},{nav:2},{nav:3}]}},
  {id:"IL-003",name:"C pending",group:"Research",record:null},
  {id:"IL-R001",name:"Satellite Alternative Data",group:"Data",record:null,candidate:{status:"PENDIENTE"}}
 ];
 for(const key of FULL_SORT_KEYS){
  for(const ascending of [true,false]){
   const snapshot=structuredClone(rows);
   const sorted=sortFullCompetitionRows(rows,{key,ascending});
   assert.equal(sorted.length,4);
   assert.deepEqual(rows,snapshot,"Comparator must not mutate source records");
   assert.equal(new Set(sorted.map(r=>r.id)).size,4);
  }
 }
 assert.deepEqual(sortFullCompetitionRows(rows,{key:"return",ascending:false}).map(r=>r.id),["IL-002","IL-001","IL-003","IL-R001"]);
 assert.deepEqual(sortFullCompetitionRows(rows,{key:"return",ascending:true}).map(r=>r.id),["IL-001","IL-002","IL-003","IL-R001"]);
 assert.deepEqual(sortFullCompetitionRows(rows,{key:"date",ascending:false}).map(r=>r.id),["IL-002","IL-001","IL-003","IL-R001"]);
 assert.deepEqual(sortFullCompetitionRows(rows,{key:"curve",ascending:false}).map(r=>r.id),["IL-002","IL-001","IL-003","IL-R001"]);
 assert.deepEqual(sortFullCompetitionRows(rows,{key:"positions",ascending:false}).slice(0,2).map(r=>r.id),["IL-001","IL-002"]);
 assert.deepEqual(sortFullCompetitionRows(rows,{key:"comparison",ascending:false}).slice(0,2).map(r=>r.id),["IL-001","IL-002"]);
 assert.throws(()=>sortFullCompetitionRows(rows,{key:"__proto__",ascending:true}));
 assert.throws(()=>sortFullCompetitionRows(rows,{key:"return",ascending:"desc"}));
});
test("Competition uses accessible sortable headers, shares ordering with export and preserves filters",()=>{
 const s=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 for(const label of ["Estrategia / ID","Familia","Actividad","Inicio","Sesiones","Último cierre","Divisa","Rent. acumulada","Rent. día","Drawdown","Comparabilidad","Detalle"]){
  assert.ok(s.includes('"'+label+'"'));
 }
 assert.ok(s.includes('data-action="full-column"'));
 assert.ok(s.includes('aria-sort="'));
 assert.ok(s.includes('sortFullCompetitionRows([...existing,...gs,...debateRows,...cycleRows,...proposals]'));
 assert.ok(s.includes('...sortedFullRosterRows().map('));
 assert.ok(s.includes('document.querySelector("#full-rows")?.closest(".table-scroll")'));
 assert.ok(s.includes('if(e.target.id==="full-query")'));
 assert.ok(s.includes('if(el.id==="full-group-select")'));
});


test("Capital Cycle and Buy The Dip are searchable by their canonical names and mapped to original diaries",async()=>{
 const cycle=doc.entries.find(e=>e.slot==="IL-038"),dip=doc.entries.find(e=>e.slot==="IL-039");
 assert.ok(cycle.name.startsWith("Capital Cycle"));
 assert.ok(dip.name.startsWith("Buy The Dip"));
 assert.deepEqual(filterRoster(doc,{query:"capital cycle"}).map(x=>x.slot),["IL-038"]);
 assert.deepEqual(filterRoster(doc,{query:"buy the dip"}).map(x=>x.slot),["IL-039"]);
 assert.deepEqual(filterRoster(doc,{group:"Ciclo de capital",query:"Capital Cycle"}).map(x=>x.slot),["IL-038"]);
 const mapping=JSON.parse(readFileSync(new URL("../data/original-track-map.json",import.meta.url),"utf8"));
 assert.equal(mapping.capital_cycle_inflection_2026,"IL-038");
 assert.equal(mapping.buy_the_dip_corpus_2026_v0,"IL-039");
 const source=JSON.parse(readFileSync(new URL("../strategy_state/dashboard.json",import.meta.url),"utf8"));
 const {verifyOriginalPaper}=await import("../src/original-paper.mjs");
 const verified=verifyOriginalPaper(source,mapping);
 for(const id of ["IL-038","IL-039"]){
  const record=verified.bySlot.get(id);
  assert.ok(record&&record.history.length>=2, "Mapped original economic history must exist");
  assert.ok(Number.isFinite(record.return_pct));
  assert.match(record.last_session,/^\d{4}-\d{2}-\d{2}$/);
 }
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 assert.ok(site.includes('button("Ver detalle","full-detail",id'));
 assert.ok(site.includes('state.algorithmId=value;go("algorithm")'));
 assert.ok(site.includes('const leader=phase==="active"?paperLeaderboard(phases.active.map('),
  "Only active paper strategies should be eligible as current leader");
 assert.ok(site.includes('const phases=partitionCompetitionRows(d.entries);'));
});


test("All 65 institutional rows preserve the exact journal display names",async()=>{
 const mapping=JSON.parse(readFileSync(new URL("../data/original-track-map.json",import.meta.url),"utf8"));
 const source=JSON.parse(readFileSync(new URL("../strategy_state/dashboard.json",import.meta.url),"utf8"));
 const {verifyOriginalPaper}=await import("../src/original-paper.mjs");
 const original=verifyOriginalPaper(source,mapping);
 assert.equal(original.labels.size,65);
 assert.equal(original.bySlot.size,48+Number(original.bySlot.has("IL-057"))+Number(original.bySlot.has("IL-068"))); // absent diaries must still retain their original names
 for(const track of source.tracks){
  assert.equal(original.labels.get(mapping[track.id]),track.label);
 }
 assert.equal(original.labels.get("IL-038"),"Capital Cycle Inflection · underinvestment + calidad + giro");
 assert.equal(original.labels.get("IL-039"),"Buy The Dip corpus v0 · deep value + special situations");
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 assert.ok(site.includes('state.originalPaper?.labels?.get(item.slot)||item.name'));
 assert.ok(site.includes('name:originalStrategyName(item)'));
 assert.ok(site.includes('originalStrategyName(item)].some('));
 assert.ok(site.includes("full-strategy-name"));
});
test("Responsive competition preserves explicit detail actions and compact mobile cards",()=>{
 const css=readFileSync(new URL("../styles.css",import.meta.url),"utf8");
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 assert.ok(css.includes('.full-competition-table table{table-layout:fixed;width:100%;min-width:0'));
 assert.ok(css.includes('.paper-leader{'));
 assert.ok(css.includes('.algorithm-profile{'));
 assert.ok(css.includes('.detail-cell{'));
 assert.ok(css.includes('@media(max-width:1050px)'));
 assert.ok(css.includes('.full-competition-table .competition-row{display:grid;grid-template-columns:repeat(4,minmax(0,1fr))'));
 assert.ok(css.includes('.full-competition-table .competition-row td:before'));
 assert.ok(site.includes('FULL_COMPETITION_COLUMNS=['));
 assert.ok(site.includes('function fullMobileSortControls()'));
 assert.ok(site.includes("data-label="));
 assert.ok(site.includes('if(el.id==="full-mobile-sort")'));
 assert.ok(site.includes('else if(action==="full-sort-direction")'));
 const keys=["Estrategia","Familia","Actividad","Inicio","Sesiones","Último cierre","Divisa","Rent. acumulada","Rent. día","Drawdown","Comparabilidad","Detalle"];
 for(const key of keys)assert.ok(site.includes('"'+key+'"'));
});


test("Competition removes the entire filter/export/explanatory toolbar without hiding paper records",()=>{
 const src=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const begin=src.indexOf("function full(){"),end=src.indexOf("function fullHistoryChart(",begin);
 assert.ok(begin>=0&&end>begin);
 const competition=src.slice(begin,end);
 for(const removed of ["competition-filters","full-group-select","full-query","Exportar CSV","competition-disclaimer","full-count","Orden inicial: mayor rentabilidad acumulada"]){
  assert.ok(!competition.includes(removed),"Unwanted introductory block: "+removed);
 }
 assert.ok(competition.includes("fullRosterRows()"));
 assert.ok(competition.includes("fullRosterHeaders()"));
 assert.ok(competition.includes("fullMobileSortControls()"));
 assert.ok(competition.includes("paperLeaderboard("));
});
test("Competition displays No verificable for missing cells, keeping the numeric sort as missing",()=>{
 const src=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const a=src.indexOf("function compactCell("),b=src.indexOf("function sortedFullRosterRows(",a);
 const cells=src.slice(a,b);
 assert.ok(cells.includes('html==="N/D"'));
 assert.ok(cells.includes('class="unverified-text">No verificable'));
 const full=src.slice(src.indexOf("function fullRosterRows(){"),src.indexOf("function full(){"));
 assert.ok(full.includes("finite(record.day_return_pct)"));
 assert.ok(full.includes("finite(risk.max_drawdown_pct)"));
 const css=readFileSync(new URL("../styles.css",import.meta.url),"utf8");
 assert.ok(css.includes(".full-competition-table .unverified-text"));
 assert.ok(css.includes("white-space:normal"));
});
test("Comparability explanation opens on hover, keyboard focus and in mobile sort controls",()=>{
 const src=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const css=readFileSync(new URL("../styles.css",import.meta.url),"utf8");
 for(const term of ["mismo grupo de comparación","universo","divisa","costes","No comparable","Archivo","Investigación"]){
  assert.ok(src.toLocaleLowerCase("es").includes(term.toLocaleLowerCase("es")));
 }
 assert.ok(src.includes('role="tooltip"'));
 assert.ok(src.includes("aria-describedby="));
 assert.ok(src.includes('key==="comparison"?comparabilityHelp('));
 assert.ok(src.includes('comparabilityHelp("competition-comparability-tip-mobile")'));
 assert.ok(css.includes(".comparison-help-wrap:hover .comparison-help-popup"));
 assert.ok(css.includes(".comparison-help-wrap:focus-within .comparison-help-popup"));
 assert.ok(css.includes(".comparison-header:hover .comparison-help-popup"));
 assert.ok(css.includes(".full-competition-table{overflow:visible}"));
});

test('Debate Alpha report discloses recovered closes and validates its benchmark', async()=>{
 const {debatePaperRecord}=await import('../src/competition-roster.mjs');
 const d={schema:'idealab_debate_public_v1',status:'paper',ledger_sha256:'a'.repeat(64),
  initial_capital:100000,last_session:'2026-12-01',positions:0,fills:0,pending_targets:0,
  history:[{date:'2026-11-30',nav:100000,cash:100000,positions:0,recovered_close_only:false},
           {date:'2026-12-01',nav:100000,cash:100000,positions:0,recovered_close_only:true}]};
 const r=debatePaperRecord(d);
 assert.equal(r.return_pct,0); assert.equal(r.fills,0); assert.equal(r.recovered_sessions,1);
 assert.equal(debatePaperRecord({schema:d.schema,status:'unavailable'}),null);
 assert.throws(()=>debatePaperRecord({...d,last_session:'2026-12-02'}));
 assert.throws(()=>debatePaperRecord({...d,history:[d.history[1],d.history[0]]}));
 const b={symbol:'SPY',method:'first_close_hold_dividends_cash_no_costs',initial_capital:100000,
  first_session:'2026-11-30',last_session:'2026-12-01',history:[{date:'2026-11-30',nav:100000},{date:'2026-12-01',nav:102000}]};
 assert.ok(Math.abs(debatePaperRecord({...d,benchmark:b}).benchmark.return_pct-2)<1e-8);
 assert.throws(()=>debatePaperRecord({...d,benchmark:{...b,last_session:'2026-12-02'}}));
});


test('Debate waits for a verified forward close and never ranks historical cash marks', async()=>{
 const {debatePaperRecord,debateCompetitionRow}=await import('../src/competition-roster.mjs');
 const candidate={id:'IL-R002',name:'Debate Alpha',group:'Comité'};
 const base={schema:'idealab_debate_public_v1',status:'paper',ledger_sha256:'a'.repeat(64),
  initial_capital:100000,last_session:'2026-12-04',positions:0,fills:0,pending_targets:0,
  history:[{date:'2026-12-04',nav:100000,cash:100000,positions:0,recovered_close_only:false}]};
 const plan={status:'awaiting_first_close',target_session:'2026-12-07',decision_issued_at_utc:'2026-12-05T13:26:15Z',
  first_session:null,history:[],return_pct:null,day_return_pct:null,initial_capital:100000,
  comparison_eligible:false,scientific_validation:false};
 const pending=debateCompetitionRow(candidate,debatePaperRecord({...base,forward_competition:plan}));
 assert.ok(pending.record.activity.includes('2026-12-07'));
 assert.equal(pending.record.return_pct,null);
 assert.equal(paperLeaderboard([pending]),null);
 assert.throws(()=>debatePaperRecord({...base,forward_competition:{...plan,return_pct:0}}));
 const close={date:'2026-12-07',nav:100000,cash:100000,positions:0,recovered_close_only:false};
 const actual={...base,last_session:close.date,history:[...base.history,close]};
 const proof={...plan,status:'paper_active',first_session:close.date,history:[{date:close.date,nav:100000,recovered_close_only:false}],return_pct:0,day_return_pct:0};
 const active=debateCompetitionRow(candidate,debatePaperRecord({...actual,forward_competition:proof}));
 assert.equal(active.record.return_pct,0);
 assert.equal(active.record.first_session,'2026-12-07');
 assert.equal(active.record.comparison.eligible,false);
 assert.equal(paperLeaderboard([active]).id,'IL-R002');
 assert.throws(()=>debatePaperRecord({...actual,forward_competition:{...proof,history:[{...proof.history[0],nav:100001}]}}));
 assert.throws(()=>debatePaperRecord({...actual,forward_competition:{...proof,history:[{...proof.history[0],recovered_close_only:true}]}}));
});

test("IL-R003 admits one provisional row only with its dated independent report",async()=>{
 const {globalCycleRecord,globalCycleRow}=await import("../src/competition-roster.mjs");
 const candidate=JSON.parse(readFileSync(new URL("../data/strategy-candidates.json",import.meta.url))).candidates[2];
 const ledger=JSON.parse(readFileSync(new URL("../buy_the_dip_global_cycle_v1/ledger.json",import.meta.url)));
 const doc={schema:ledger.schema,id:ledger.id,mode:"paper",campaign:ledger.campaign,ledger_sha256:ledger.sha256,
  admitted_at:ledger.admitted_at,first_review:"2026-12-31",currency:"USD",initial_capital:100000,
  checks:1,eligible:8,positions:0,pending:0,fills:0,history:[],trades:[],funded_closes:0,
  last_decision:null,last_control:null,last_check:ledger.inspections[0]};
 assert.equal(globalCycleRow(candidate,null),null);
 const record=globalCycleRecord(doc),row=globalCycleRow(candidate,record);
 assert.equal(row.id,"IL-R003");
 assert.equal(row.provisional,true);
 assert.equal(record.return_pct,null);
 assert.equal(record.first_session,null);
 assert.equal(paperLeaderboard([row]),null);
 assert.equal(globalCycleRow({id:"IL-038"},record),null);
 for(const patch of [{id:"IL-039"},{mode:"synthetic"},{return_pct:100},{positions:1},{fills:1},
  {history:[{date:"2026-11-30",nav:1e6}]},{last_check:{...doc.last_check,quotes:9}},
  {last_check:{...doc.last_check,full:"targets",ranked:0}}]){
   assert.throws(()=>globalCycleRecord({...doc,...patch}));
 }
 const idle={...doc,funded_closes:1,last_control:doc.first_review,last_decision:"abstain"};
 assert.equal(globalCycleRecord(idle).day_return_pct,null);
 const trade={decision:"2026-12-31T22:00:00Z",at:"2027-01-04T14:30:00Z",id:"XNYS.PBF",units:10,price_usd:50,cost_usd:.75};
 const active={...doc,funded_closes:2,last_control:"2027-01-04",last_decision:"targets",positions:1,
  history:[{date:doc.first_review,nav:100000},{date:"2027-01-04",nav:99900}],trades:[trade],fills:1};
 assert.ok(Math.abs(globalCycleRecord(active).return_pct+.1)<1e-8);
 assert.throws(()=>globalCycleRecord({...active,trades:[{...trade,at:trade.decision}]}));
 assert.throws(()=>globalCycleRecord({...active,trades:[{...trade,id:"XNYS.DINO"}]}));
});

test("Pages counts the single bounded IL-R003 summary through all four packaging checks",()=>{
 const workflow=readFileSync(new URL("../.github/workflows/pages.yml",import.meta.url),"utf8");
 const pack=workflow.split("- name: Build allowlisted static package")[1].split("- name: Validate and package the exact")[0];
 const cp=pack.split("\n").map(line=>line.trim()).filter(line=>line.startsWith("cp "));
 const copied=cp.flatMap(line=>{
  const parts=line.split(/\s+/);
  return parts.slice(1,-1).map(path=>parts.at(-1)+path.split("/").at(-1));
 });
 assert.equal(copied.length,new Set(copied).size);
 assert.ok(!copied.some(path=>path.includes("ledger.json")&&!path.includes("fx-forecast-ledger.json")));
 const generated=[...pack.matchAll(/(?:> |--output |--signals-output )(dist\/data\/[\w.-]+\.json)/g)].map(m=>m[1]);
 assert.equal(generated.filter(x=>x==="dist/data/il-r003-paper.json").length,1);
 assert.ok(pack.includes("test -s dist/data/il-r003-paper.json"));
 const initial=copied.length+generated.length+1; // One PDF for the HIMS historical preview.
 const checks=[...workflow.matchAll(/wc -l\)" -eq (\d+)/g)].map(m=>Number(m[1]));
 assert.deepEqual(checks,[initial,initial+4,initial+5,initial+6]);
});
