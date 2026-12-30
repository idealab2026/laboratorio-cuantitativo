import test from "node:test";
import assert from "node:assert/strict";
import {readLiveAttempts, readOperationalClock, renderLiveSession, renderOperationalOverview, sessionToday, buildIndividualTimelineRows, sessionFrequency, sessionSaleReader} from "../src/live-session.mjs";

const date = "2026-11-05";
const capture = "market_data_xnys.yml";
const classic = "classic_sp500.yml";
const plan = {from: date, through: "2026-11-08", days: {
  [date]: {open: date + "T14:30:00Z", close: date + "T21:00:00Z", lanes: [
    {workflow: capture, slots: [], due: [date + "T23:07:00Z"]},
    {workflow: classic, slots: ["IL-010"], due: ["2026-11-06T00:30:00Z"],
      accounting_step: "Record next-open paper ledger"},
  ]},
}};

test("Today follows the NYSE date and the published exchange calendar", () => {
  assert.equal(sessionToday(plan, Date.parse(date + "T14:00:00Z")).phase, "before");
  assert.equal(sessionToday(plan, Date.parse(date + "T20:00:00Z")).phase, "open");
  assert.equal(sessionToday(plan, Date.parse("2026-11-06T01:20:00Z")).date, date);
  assert.equal(sessionToday(plan, Date.parse("2026-11-07T16:00:00Z")).phase, "closed");
  assert.equal(sessionToday(plan, Date.parse("2026-11-09T16:00:00Z")).phase, "unavailable");
});

test("Shared capture success and skipped accounting do not certify an algorithm", async () => {
  const now = Date.parse("2026-11-06T02:00:00Z");
  const session = sessionToday(plan, now);
  const run = {id: 7, run_attempt: 1, head_branch: "main", event: "schedule", path: ".github/workflows/" + capture,
    created_at: "2026-11-06T00:03:00Z", status: "completed", conclusion: "success"};
  const job = {id: 32, name: "consume-classic_sp500 / classic", started_at: "2026-11-06T00:15:00Z",
    status: "completed", conclusion: "success", steps: [{name: "Record next-open paper ledger", conclusion: "skipped"}]};
  const fetcher = async url => ({ok: true, json: async () => String(url).includes("/jobs") ?
    {total_count: 2, jobs: [{id: 31, name: "capture", status: "completed", conclusion: "success"}, job]} :
    {total_count: 2, workflow_runs: [run, {...run, id: 8, created_at: date + "T02:00:00Z"}]}});
  const live = await readLiveAttempts(session, fetcher);
  assert.deepEqual(live.attempts.map(a => [a.workflow, a.status]), [[capture, "success"], [classic, "unknown"]]);
  assert.match(renderLiveSession(session, {date, status:"ok", checked:now, ...live}, now), /Clásicos S&amp;P 500 · Sin confirmar/);
  job.steps[0].conclusion = "success";
  const verified = await readLiveAttempts(session, fetcher);
  assert.match(renderLiveSession(session, {date, status:"ok", checked:now, ...verified}, now), /Clásicos S&amp;P 500 · Completado/);
});

test("Unavailable and truncated data show the plan without a fabricated execution count", async () => {
  const now = Date.parse(date + "T22:00:00Z");
  const session = sessionToday(plan, now);
  await assert.rejects(readLiveAttempts(session, async () => ({ok:true, json:async () =>
    ({total_count:101, workflow_runs:[]})})), /Incomplete/);
  const html = renderLiveSession(session, {date, status:"error"}, now);
  assert.match(html, /data-session-algorithm="IL-010"/);
  assert.doesNotMatch(html, /0 \/ 1/);
  assert.match(html, /GitHub no responde/);
});


test("Today displays a single compact register including unscheduled roster rows", () => {
 const now=Date.parse("2026-11-05T14:10:00Z");
 const session=sessionToday(plan,now);
 const sample={date,status:"ok",checked:now,attempts:[],partial:false};
 const html=renderLiveSession(session,sample,now,false,2,{roster:[
   {slot:"IL-010",name:"Clásico"},{slot:"IL-028",name:"ML diferido",group:"ML semanal · legado"}]});
 assert.equal((html.match(/data-session-algorithm="/g)||[]).length,2);
 assert.match(html,/ML diferido/);
 assert.match(html,/Sin flujo diario en el calendario/);
 assert.doesNotMatch(html,/Apertura y seguimiento intradía|Desglose de salidas de precierre|session-live-cohort|session-live-summary/);
 assert.match(html,/session-flat-table/);
 assert.equal((html.match(/<table\b/g)||[]).length,1);
 assert.doesNotMatch(html,/<details\b|<summary\b| hidden|session-frequency-tabs/);
});

test("The session count is calculated from the actual slots, not hardcoded at 25", () => {
 const many=structuredClone(plan);
 many.days[date].lanes[1].slots=Array.from({length:25},(_,i)=>"IL-"+String(10+i).padStart(3,"0"));
 const session=sessionToday(many,Date.parse("2026-11-05T14:00:00Z"));
 const now=Date.parse("2026-11-05T14:00:00Z");
 const html=renderLiveSession(session,{date,status:"ok",checked:now,attempts:[],partial:false},now,false,35);
 assert.equal((html.match(/data-session-algorithm="/g)||[]).length,25);
 assert.doesNotMatch(html,/session-live-cohort|session-live-summary/);
});

test("A failed safety check is visible only on the affected portfolio", () => {
 const now=Date.parse(date+"T14:10:00Z");
 const lane={planned:0,observed:0,orders:[],holdings_count:1,status:"before_open"};
 const clock={schema:"midas.operational_clock.v1",session:date,checked_at_utc:date+"T14:00:00Z",
   engine_blocks:{"IL-012":"preflight_failed"},
   slots:{"IL-011":lane,"IL-012":{...lane,status:"source_stale_or_unavailable"}}};
 const html=renderLiveSession(sessionToday(plan,now),{date,status:"ok",checked:now,attempts:[],partial:false},
   now,false,2,{clock,roster:[{slot:"IL-011",name:"EMA"},{slot:"IL-012",name:"Genético"}]});
 const row=id=>html.split("</tr>").find(r=>r.includes('data-session-algorithm="'+id+'"'));
 assert.match(row("IL-012"),/Bloqueada/);
 assert.match(row("IL-012"),/Falló una prueba de seguridad/);
 assert.doesNotMatch(row("IL-011"),/Bloqueada/);
 assert.match(row("IL-011"),/Sin órdenes de apertura/);
});

test("Opening orders, observed prices, GS fills and preclose exits are not conflated", () => {
 const now=Date.parse(date+"T14:10:00Z");
 const session=sessionToday(plan,now);
 const order=(ticker,action)=>({ticker,action,target_session:date,scheduled_at_utc:date+"T14:30:00Z"});
 const doc={schema:"midas.operational_clock.v1",session:date,checked_at_utc:date+"T14:00:00Z",slots:{
  "IL-011":{planned:2,observed:1,orders:[order("ABC","buy"),order("XYZ","sell")],holdings_count:3,status:"prices_observed_not_settled"},
  "IL-023":{planned:0,observed:0,orders:[],holdings_count:10,exit_only_ready:true,status:"exit_only_waiting_preclose"},
  "IL-038":{planned:0,observed:0,orders:[],holdings_count:12,status:"before_open"}
 },gs_lanes:Object.fromEntries(["GS-01","GS-02","GS-03","GS-04","GS-05","GS-SPY"].map(id=>[id,{status:"before_open",fills:0}]))};
 const html=renderOperationalOverview(session,{clock:doc},now);
 assert.match(html,/1 compras · 1 ventas/);
 assert.match(html,/1 \/ 2/);
 assert.match(html,/6 pendientes de apertura · 0 liquidaciones registradas/);
 assert.match(html,/<strong>10<\/strong> posiciones pendientes en 1 carteras/);
 assert.match(html,/IL-038<\/td><td>12/);
 assert.match(html,/No equivale a ejecución/);
 const missing=renderOperationalOverview(session,{clock:{...doc,session:"2026-11-04"}},now);
 assert.match(missing,/no se pueden confirmar/);
 assert.doesNotMatch(missing,/Órdenes fijadas para las/);
 const partial=structuredClone(doc);
 partial.slots["IL-023"].weekly_exit_progress={closed_tickers:["ABC"],remaining_tickers:["XYZ"]};
 partial.slots["IL-023"].status="native_forward_settled";
 partial.slots["IL-023"].fills_count=1;
 assert.match(renderOperationalOverview(session,{clock:partial},now),/<strong>1<\/strong> posiciones pendientes en 1 carteras habilitadas para salida condicionada · <strong>1<\/strong> salidas/);
});

test("Extra scheduled flows do not inflate original roster or certify validation-only jobs", async () => {
 const now=Date.parse("2026-11-06T04:50:00Z");
 const extra=structuredClone(plan);
 extra.days[date].lanes.push({workflow:"gs_quant_paper.yml",slots:[],due:["2026-11-06T03:53:00Z"],accounting_step:"Consume verified common close"});
 extra.days[date].lanes.push({workflow:"multi_agent_paper.yml",slots:[],due:["2026-11-06T03:31:00Z"],accounting_step:"Recover verified marks"});
 const session=sessionToday(extra,now);
 const run={id:73,run_attempt:1,event:"schedule",head_branch:"main",path:".github/workflows/gs_quant_paper.yml",created_at:"2026-11-06T03:53:00Z",status:"completed",conclusion:"success"};
 const fetcher=async url=>({ok:true,json:async()=>String(url).includes("/jobs")?
  {total_count:1,jobs:[{id:83,started_at:run.created_at,status:"completed",conclusion:"success",steps:[{name:"Consume verified common close",conclusion:"skipped"}]}]}:
  {total_count:1,workflow_runs:[run]}});
 const live=await readLiveAttempts(session,fetcher);
 assert.equal(live.attempts[0].status,"unknown");
 const html=renderLiveSession(session,{date,checked:now,status:"ok",...live},now,false,2,
  {roster:[{slot:"IL-010",name:"Clásico"},{slot:"IL-028",name:"ML diferido",group:"ML semanal · legado"}]});
 assert.match(html,/GS Quant · cierre y señal/);
 assert.match(html,/Debate Alpha · cierre y señal/);
 assert.match(html,/data-session-algorithm="IL-028"/);
 assert.match(html,/ML diferido/);
 assert.match(html,/Sin flujo diario en el calendario/);
});


test("Every active portfolio has one row; a shared job does not create fills or individual closes",()=>{
 const now=Date.parse(date+"T14:37:00Z");
 const session=sessionToday(plan,now);
 const roster=Array.from({length:35},(_,i)=>({slot:"IL-"+String(10+i).padStart(3,"0"),name:"Cartera "+(10+i),
  group:i>=18&&i<=26?"ML semanal · legado":"Original"}));
 const t=date+"T14:34:00Z";
 const slots={
  "IL-011":{planned:1,observed:1,status:"native_forward_settled",fills_count:0,fills:[],holdings_count:7,orders:[]},
  "IL-012":{planned:1,observed:1,status:"native_forward_settled",fills_count:1,fills:[{side:"buy",ticker:"ABC",observed_at_utc:t}],orders:[]},
  "IL-023":{planned:0,observed:0,exit_only_ready:true,holdings_count:10,status:"exit_only_waiting_preclose",orders:[]}
 };
 const gs_lanes=Object.fromEntries(["GS-01","GS-02","GS-03","GS-04","GS-05","GS-SPY"].map(id=>[id,{status:"before_open",fills:0}]));
 const doc={schema:"midas.operational_clock.v1",session:date,checked_at_utc:t,lock_sha256:"a".repeat(64),slots,gs_lanes};
 const lanes=[{workflow:classic,slots:["IL-011","IL-012"],due:[Date.parse("2026-11-06T00:30:00Z")],status:"success",observed:[]},
  {workflow:"gs_quant_paper.yml",slots:[],due:[Date.parse("2026-11-06T03:53:00Z")],status:"waiting",observed:[]},
  {workflow:"multi_agent_paper.yml",slots:[],due:[Date.parse("2026-11-06T03:31:00Z")],status:"waiting",observed:[]}];
 const context={clock:doc,roster,signals:{tracks:{"IL-012":{session:date,status:"recorded"}}},debate:{last_session:"2026-11-04"}};
 const rows=buildIndividualTimelineRows(session,lanes,context,now);
 assert.equal(rows.length,42);
 assert.equal(new Set(rows.map(r=>r.id)).size,42);
 const row=id=>rows.find(r=>r.id===id);
 assert.equal(row("IL-011").fills.length,0);
 assert.match(row("IL-011").activity.text,/0 operaciones/);
 assert.equal(row("IL-011").marked,false);
 assert.equal(row("IL-012").fills.length,1);
 assert.equal(row("IL-012").marked,true);
 assert.match(row("IL-023").activity.text,/10 posiciones por cerrar/);
 assert.match(row("IL-028").activity.text,/ML legado/);
 assert.ok(row("GS-01"));
 assert.ok(row("IL-R002"));
 const html=renderLiveSession(session,{date,checked:now,status:"ok",attempts:[]},now,false,35,context);
 assert.equal((html.match(/data-session-algorithm="/g)||[]).length,42);
 assert.match(html,/data-session-algorithm="IL-012"/);
 assert.match(html,/Operaciones paper verificadas/);
 const stale=buildIndividualTimelineRows(session,lanes,{...context,clock:{...doc,session:"2026-11-04"}},now);
 assert.equal(stale.find(r=>r.id==="IL-012").fills.length,0);
});

test("GS fill dots require a matching native receipt and dated per-book trades",()=>{
 const now=Date.parse(date+"T14:37:00Z"),session=sessionToday(plan,now);
 const time=date+"T14:34:00Z", lock="a".repeat(64),signal="b".repeat(64);
 const doc={schema:"midas.operational_clock.v1",session:date,checked_at_utc:time,lock_sha256:lock,slots:{},
  gs_lanes:{"GS-01":{status:"already_settled",fills:1}}};
 const book={name:"Momentum",last_session:"2026-11-04",
  forward_executions:{[date]:{lock_sha256:lock,signal_sha256:signal,fills_count:1}},
  trades:[{ticker:"ABC",date,observed_at_utc:time,execution:"forward_observed_paper",lock_sha256:lock,signal_sha256:signal,shares:1}]};
 const get=b=>buildIndividualTimelineRows(session,[],{clock:doc,gs:{books:{"GS-01":b}}},now).find(r=>r.id==="GS-01");
 assert.equal(get(book).fills.length,1);
 assert.equal(get({...book,trades:[]}).fills.length,0);
 assert.equal(get({...book,forward_executions:{[date]:{...book.forward_executions[date],lock_sha256:"c".repeat(64)}}}).fills.length,0);
});


test("The single session table has a sticky page-scroll header, one status column and no disclosures",async()=>{
 const {readFileSync}=await import("node:fs");
 const now=Date.parse(date+"T14:37:00Z");
 const session=sessionToday(plan,now);
 const html=renderLiveSession(session,{date,checked:now,status:"ok",attempts:[]},now,false,1,
  {roster:[{slot:"IL-010",name:"Cartera clásica"}]});
 assert.equal((html.match(/<table\b/g)||[]).length,1);
 assert.match(html,/<th scope="col">Estado<\/th>/);
 assert.match(html,/data-session-algorithm="IL-010"/);
 assert.match(html,/data-session-record="workflow"/);
 assert.match(html,/Motor compartido · no es algoritmo/);
 assert.doesNotMatch(html,/<details\b|<summary\b|session-live-sticky/);
 const css=readFileSync(new URL("../styles.css",import.meta.url),"utf8");
 assert.match(css,/\.session-flat-scroll\{overflow:visible;max-height:none/);
 assert.match(css,/\.session-flat-table thead th\{position:sticky;top:/);
 assert.match(css,/\.session-flat-table tbody tr:nth-child\(odd\)>td/);
});

test("Preflight cash discards are distinct from opening fills and older decisions",()=>{
 const now=Date.parse(date+"T14:37:00Z"), session=sessionToday(plan,now);
 const lane={planned:1,observed:1,status:"native_forward_settled",fills_count:0,fills:[],holdings_count:7,orders:[]};
 const clock={schema:"midas.operational_clock.v1",session:date,previous_session:"2026-11-04",
  checked_at_utc:date+"T14:34:00Z",slots:{"IL-010":lane}};
 const tracks={"IL-010":{cash_decisions:[{stage:"preflight",date:"2026-11-04",ticker:"FFIV",reason:"insufficient_cash_preflight",required_cash:15000,available_cash:1000},
   {stage:"preflight",date:"2026-11-03",ticker:"OLD",reason:"insufficient_cash_preflight"}]}};
 const rows=buildIndividualTimelineRows(session,[],{clock,signals:{tracks}},now);
 const row=rows.find(r=>r.id==="IL-010");
 assert.match(row.activity.sub,/1 señales descartadas antes de ordenar/);
 assert.doesNotMatch(row.activity.sub,/2 señales descartadas/);
 assert.equal(row.fills.length,0);
});


test("Flat records show the same session's paper fills, with no synthetic times or duplicate counts",()=>{
 const now=Date.parse(date+"T14:37:00Z"),session=sessionToday(plan,now);
 const time=date+"T14:34:00Z";
 const lane={planned:1,observed:1,status:"native_forward_settled",fills_count:1,holdings_count:0,orders:[],
  fills:[{ticker:"ABC",side:"buy",observed_at_utc:time,price:25,quantity:4,fee:0.1},
         {ticker:"OLD",side:"sell",observed_at_utc:"2026-11-04T14:34:00Z",price:30,quantity:1},
         {ticker:"FUTURE",side:"sell",observed_at_utc:date+"T14:38:00Z",price:30,quantity:1}]};
 const clock={schema:"midas.operational_clock.v1",session:date,checked_at_utc:time,slots:{"IL-010":lane}};
 const live={date,checked:now,status:"ok",attempts:[]};
 const context={clock,signals:{tracks:{"IL-010":{session:date,currency:"USD",executions:[{ticker:"ABC",action:"buy",price:25}]}}}};
 const html=renderLiveSession(session,live,now,false,1,context);
 assert.match(html,/data-session-algorithm="IL-010"/);
 assert.match(html,/data-session-record="fill" data-record-algorithm="IL-010"/);
 assert.match(html,/<th scope="col">Hora \(Madrid\)<\/th>/);
 assert.match(html,/<td>15:34<\/td><td class="session-flat-record buy" title="Compra">Compra<\/td><td class="session-flat-realized">—<\/td><td class="session-flat-ticker">ABC<\/td>/);
 assert.match(html,/<td class="session-flat-number">4<\/td><td class="session-flat-number">25 USD<\/td><td class="session-flat-number">100 USD<\/td>/);
 assert.equal((html.match(/data-session-record="fill"/g)||[]).length,1);
 assert.doesNotMatch(html,/\bOLD\b|\bFUTURE\b/);
 const datedOnly=renderLiveSession(session,live,now,false,1,{...context,clock:null});
 assert.match(datedOnly,/Diario de la sesión · sin hora individual publicada/);
 assert.match(datedOnly,/<td>N\/D<\/td><td class="session-flat-record buy" title="Compra">Compra<\/td><td class="session-flat-realized">—<\/td><td class="session-flat-ticker">ABC<\/td>/);
 assert.equal((datedOnly.match(/data-session-record="fill"/g)||[]).length,1);
 const stale=renderLiveSession(session,live,now,false,1,{...context,clock:null,signals:{tracks:{
  "IL-010":{session:"2026-11-04",currency:"USD",executions:[{ticker:"OLD",action:"buy",price:25}]}}}});
 assert.doesNotMatch(stale,/session-flat-ticker">OLD/);
 assert.match(stale,/No equivale a cero operaciones/);
 const empty=renderLiveSession(session,live,now,false,1,{clock:{...clock,slots:{
  "IL-010":{...lane,fills_count:0,fills:[]}}}});
 assert.match(empty,/No hay compras ni ventas registradas/);
});

test("Today's panel excludes legacy signals and preserves refresh or evidence-link focus",async()=>{
 const {readFileSync}=await import("node:fs");
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const monitoring=site.slice(site.indexOf("function monitoring(){"),site.indexOf("function syntheticMonitoring(){"));
 assert.doesNotMatch(monitoring,/liveSignalsPanel\(|Abrir Sala de trading para filtrar las señales/);
 assert.match(monitoring,/monitoring-live-status/);
 assert.match(site,/savedLive\.refresh/);
 assert.match(site,/if\(refresh\)panel\.querySelector/);
 assert.doesNotMatch(site,/liveSessionFrequency/);
});

test("Competition startup cannot wait for the four independently published thesis files",async()=>{
 const {readFileSync}=await import("node:fs");
 const site=readFileSync(new URL("../src/site.mjs",import.meta.url),"utf8");
 const startup=site.slice(site.indexOf("async function init(){"),site.indexOf("async function loadDebatePaper()"));
 const catalog=site.slice(site.indexOf("async function loadThesisCatalog(){"),site.indexOf("async function init(){"));
 assert.match(startup,/verify\(data\).*verifyIssuerCatalog\(universe\)/);
 assert.match(startup,/loadOperationsAudit\(\).*loadExecutionHistory\(\)/);
 assert.doesNotMatch(startup,/loadThesisCatalog|verifyPublicTheses/);
 for(const name of ["public-theses","thesis-reports","provisional-thesis-reports","financial-sankeys"]){
  assert.ok(catalog.includes('fetch("./data/'+name+'.json"'));
  assert.ok(!startup.includes(name+'.json'));
 }
 assert.match(site,/needsThesisCatalog=\(\)=>state.view==="theses"\|\|state.view==="thesis"/);
 assert.match(catalog,/verifyOfficialThesisDocuments[\s\S]+verifyFinancialSankeys[\s\S]+thesisCatalogStatus="verified"/);
 assert.match(catalog,/thesisCatalogStatus="unavailable"[\s\S]+if\(needsThesisCatalog\(\)\)render\(\)/);
});

test("The single table includes all active portfolio cadences without hiding any",async()=>{
 const {readFileSync}=await import("node:fs");
 const {strategyCompetitionPhase,currentRoster}=await import("../src/competition-roster.mjs");
 const roster=currentRoster(JSON.parse(readFileSync(new URL("../data/competition-roster.json",import.meta.url),"utf8")))
  .entries.filter(e=>strategyCompetitionPhase(e.slot)==="active");
 const gs=["GS-01","GS-02","GS-03","GS-04","GS-05","GS-SPY"];
 const ids=[...roster.map(e=>e.slot),...gs,"IL-R002"];
 assert.equal(ids.length,35);
 assert.deepEqual(ids.filter(id=>sessionFrequency(id)==="daily"),
  ["IL-010","IL-011","IL-012","IL-013","IL-014","IL-015","IL-016","IL-017","IL-018","IL-042","IL-043","IL-044","IL-057",...gs]);
 assert.deepEqual(ids.filter(id=>sessionFrequency(id)==="weekly"),
  ["IL-019","IL-020","IL-021","IL-022","IL-023","IL-024","IL-025","IL-026","IL-027","IL-037","IL-040","IL-041","IL-068","IL-R002"]);
 assert.deepEqual(ids.filter(id=>sessionFrequency(id)==="other"),["IL-038","IL-039"]);
 const now=Date.parse(date+"T14:37:00Z");
 const session=sessionToday(plan,now),live={date,status:"ok",checked:now,attempts:[],partial:false};
 const context={roster,gs:{books:Object.fromEntries(gs.map(id=>[id,{name:id}]))},debate:{last_session:date}};
 const html=renderLiveSession(session,live,now,false,28,context);
 const all=[...html.matchAll(/data-session-algorithm="([^"]+)"/g)];
 assert.equal(all.length,35);
 assert.deepEqual(new Set(all.map(m=>m[1])),new Set(ids));
 assert.match(html,/<td>Diario<\/td>/);
 assert.match(html,/<td>Semanal<\/td>/);
 assert.match(html,/<td>Otros<\/td>/);
 assert.doesNotMatch(html,/<details\b| hidden|session-frequency-tabs/);
 assert.match(html,/Captura de mercado/);
});

test("Current-session planned orders and shared workflow retries have distinct states",()=>{
 const now=Date.parse(date+"T14:37:00Z"),session=sessionToday(plan,now);
 const o=(ticker,target_session=date)=>({ticker,action:"buy",target_session,scheduled_at_utc:date+"T14:30:00Z"});
 const context={clock:{schema:"midas.operational_clock.v1",session:date,checked_at_utc:date+"T14:34:00Z",
  slots:{"IL-010":{status:"partial_data",planned:2,observed:1,orders:[{...o("ABC"),observed_price:50,observed_at_utc:date+"T14:34:00Z"},o("XYZ"),o("OLD","2026-11-04")]}}}};
 const live={date,status:"ok",checked:now,attempts:[{workflow:classic,status:"failure",time:now-120000},{workflow:classic,status:"running",time:now-1000}]};
 const html=renderLiveSession(session,live,now,false,1,context);
 assert.equal((html.match(/data-session-record="plan"/g)||[]).length,2);
 assert.doesNotMatch(html,/session-flat-ticker">OLD|data-session-record="fill"/);
 assert.match(html,/Precio observado/);
 assert.match(html,/Pendiente/);
 assert.match(html,/En proceso/);
 assert.match(html,/session-flat-status failure">Error/);
 assert.equal((html.match(/data-session-record="workflow"/g)||[]).length,3);
});

test("The timeline exposes insufficient cash rejections before daily NAV is marked, without counting fills",()=>{
 const now=Date.parse(date+"T14:40:00Z");
 const session=sessionToday(plan,now);
 const rejection={date,ticker:"INCY",side:"buy",reason:"insufficient_cash",
   recorded_at_utc:date+"T14:34:23Z",required_cash:16310.085428932225,
   available_cash:15444.354531701549,minimum_notional:10};
 const context={roster:[{slot:"IL-010",name:"Clásico"}],
   signals:{tracks:{"IL-010":{session:"2026-11-04",currency:"USD",executions:[],
     order_incidents:[rejection,{...rejection,ticker:"OLD",date:"2026-11-04"},
       {...rejection,ticker:"FUTURE",recorded_at_utc:date+"T15:00:00Z"}]}}},
   clock:{schema:"midas.operational_clock.v1",session:date,checked_at_utc:date+"T14:35:00Z",
     slots:{"IL-010":{status:"native_forward_settled",planned:1,observed:1,fills_count:0,fills:[],holdings_count:7}}}};
 const live={date,status:"ok",checked:now,attempts:[],partial:false};
 const html=renderLiveSession(session,live,now,false,1,context);
 assert.match(html,/Plan procesado · 0 operaciones/);
 assert.match(html,/1 orden no ejecutada · efectivo insuficiente/);
 assert.match(html,/data-session-record="incident"/);
 assert.match(html,/<td class="session-flat-ticker">INCY<\/td>/);
 assert.match(html,/Efectivo insuficiente/);
 assert.match(html,/865,73/);
 assert.match(html,/Hora \(Madrid\)/);
 assert.doesNotMatch(html,/session-flat-ticker">(?:OLD|FUTURE)<\/td>/);
 assert.doesNotMatch(html,/data-session-record="fill"/);
 const withFill=structuredClone(context);
 withFill.clock.slots["IL-010"].fills_count=1;
 withFill.clock.slots["IL-010"].fills=[{ticker:"ABC",side:"buy",price:10,quantity:1,fee:.01,
   observed_at_utc:date+"T14:34:00Z"}];
 const mixed=renderLiveSession(session,live,now,false,1,withFill);
 assert.match(mixed,/<td class="session-flat-ticker">ABC<\/td>/);
 assert.match(mixed,/<td class="session-flat-ticker">INCY<\/td>/);
 assert.match(mixed,/1 orden no ejecutada/);
});


test("Expired GS rebalance stays unexecuted even with the target still in the journal",()=>{
 const now=Date.parse(date+"T15:10:00Z"),session=sessionToday(plan,now);
 const live={date,status:"ok",checked:now,attempts:[],partial:false};
 const clock={schema:"midas.operational_clock.v1",session:date,checked_at_utc:date+"T15:05:00Z",
   slots:{},gs_lanes:{"GS-02":{status:"opening_window_missed",fills:0,missing:["LW"]}}};
 const gs={books:{"GS-02":{pending:{target_session:date}}}};
 const html=renderLiveSession(session,live,now,false,1,{clock,gs});
 assert.match(html,/Sin ejecutar/);
 assert.match(html,/Faltó un precio válido en el último intento para LW/);
 assert.doesNotMatch(html,/data-session-record="fill"/);
});

test("IL-044 identifies explicit minimum rejections once, from the live receipt or the matching dated journal",()=>{
 const stamp=date+"T14:37:20Z",now=Date.parse(date+"T14:40:00Z");
 const session=sessionToday(plan,now);
 const live={date,status:"ok",checked:now,attempts:[],partial:false};
 const opening={mode:"open",key:"IL-044:"+date+":open:all:genetic_forward_v1",recorded_at_utc:stamp};
 const lane={status:"native_forward_settled",session_fill_reconciled:true,native_markers:[opening],
   planned:4,observed:4,orders:["ITW","NTAP","WAB","WST"].map(ticker=>({ticker,action:"buy",target_session:date})),
   fills_count:1,fills:[{side:"buy",ticker:"ITW",observed_at_utc:stamp,price:200,quantity:.1,fee:.02}]};
 const source={session:date,lock_sha256:"a".repeat(64),source_commit:"b".repeat(40)};
 const clock={...source,schema:"midas.operational_clock.v1",checked_at_utc:stamp,slots:{"IL-044":lane}};
 const archived={...source,recorded_at_utc:stamp,below_minimum_tickers:["NTAP","WAB","WST"]};
 const show=(event)=>renderLiveSession(session,live,now,false,1,{clock,
   signals:{tracks:{"IL-044":{genetic_open_rejections:[event]}}}});
 for(const stale of [undefined,{...archived,lock_sha256:"c".repeat(64)},
   {...archived,source_commit:"d".repeat(40)},{...archived,recorded_at_utc:date+"T14:31:00Z"}]){
   assert.doesNotMatch(show(stale),/data-session-record="incident"/);
 }
 const projected=show(archived);
 assert.match(projected,/Ejecución parcial/);
 assert.match(projected,/3 órdenes no ejecutadas · importe inferior al mínimo/);
 assert.equal((projected.match(/data-session-record="incident"/g)||[]).length,3);
 assert.equal((projected.match(/data-session-record="fill"/g)||[]).length,1);
 opening.below_minimum_tickers=archived.below_minimum_tickers;
 assert.equal(show(archived),projected);
 assert.equal(show(),projected);
 opening.below_minimum_tickers=["ITW","OTHER","NTAP","NTAP"];
 assert.equal((show().match(/data-session-record="incident"/g)||[]).length,1);
});

test("Weekly contingency sales retain scheduled and recorded dates without intraday markers",()=>{
 const now=Date.parse(date+"T23:45:00Z");
 const session=sessionToday(plan,now);
 const contingency={policy:"weekly_exit_contingency_v1",scheduled_session:date,
   recorded_at_utc:date+"T23:30:00Z",raw_close:110,
   source:"verified_common_raw_close",bar_sha256:"a".repeat(64)};
 const context={frequency:"weekly",roster:[{slot:"IL-021",name:"Weekly ML"}],
   signals:{tracks:{"IL-021":{session:date,currency:"USD",status:"recorded",
     executions:[{ticker:"AAA",action:"sell",price:109.945,quantity:2,fee:.21989,contingency}]}}}};
 const live={date,status:"ok",checked:now,attempts:[],partial:false};
 const html=renderLiveSession(session,live,now,false,1,context);
 assert.match(html,/Cierre contabilizado · contingencia/);
 assert.match(html,/data-session-record="contingency"/);
 assert.match(html,/No hay fills contemporáneos individuales acreditados/);
 assert.match(html,/<td class="session-flat-ticker">AAA<\/td>/);
 assert.match(html,/Sesión prevista 2026-11-05/);
 assert.match(html,/no es un fill contemporáneo/);
 assert.doesNotMatch(html,/data-session-record="fill"/);
 assert.equal((html.match(/data-session-record="contingency"/g)||[]).length,1);
});

test("The operational clock reads the current public journal without waiting for Pages",async()=>{
 const now=Date.parse(date+"T14:40:00Z");
 const doc=stamp=>({schema:"midas.operational_clock.v1",mode:"single_midas_operator_monitor_no_broker",
  session:date,checked_at_utc:date+"T"+stamp+"Z",
  slots:{"IL-010":{status:"active_no_orders",planned:0,observed:0,orders:[]}}});
 const current=doc("14:39:00"),old=doc("13:19:00"),future=doc("14:41:00");
 const calls=[];
 const reply=value=>({ok:true,json:async()=>value});
 const fetcher=async(url,options)=>{
   calls.push(url);assert.equal(options.cache,"no-store");assert.equal(options.credentials,"omit");
   return reply(url.startsWith("https://raw.githubusercontent.com/")?current:old);
 };
 assert.equal(await readOperationalClock(fetcher,null,now),current);
 assert.equal(calls.length,2);
 assert.equal(await readOperationalClock(async url=>reply(url.startsWith("https://")?old:current),null,now),current);
 assert.equal(await readOperationalClock(async url=>{if(url.startsWith("https://"))throw Error("raw unavailable");return reply(old);},null,now),old);
 assert.equal(await readOperationalClock(async()=>reply(old),current,now),current);
 assert.equal(await readOperationalClock(async url=>reply(url.startsWith("https://")?future:old),null,now),old);
 await assert.rejects(readOperationalClock(async()=>reply({}),null,now),/No verified public operator journal/);
 const session=sessionToday(plan,now),live={date,status:"ok",checked:now,attempts:[],partial:false};
 assert.match(renderLiveSession(session,live,now,false,1,{clock:current}),/Control operativo:/);
 assert.match(renderLiveSession(session,live,now,false,1,{clockError:true}),/No se pudo consultar el reloj operativo/);
});

test("Today's sale return uses the FIFO sold cost, commissions and unique fill evidence, never portfolio NAV",()=>{
 const now=Date.parse(date+"T14:37:00Z"),session=sessionToday(plan,now);
 const buy=(quantity,price,fee)=>({ticker:"ABC",side:"buy",quantity,price,fee,price_basis:"book_fill"});
 const sell={ticker:"ABC",side:"sell",quantity:3,price:150,fee:3,price_basis:"book_fill"};
 const history=[{date:"2026-11-03",actions:[buy(2,100,2)]},{date:"2026-11-04",actions:[buy(4,120,4)]}];
 const track={currency:"USD",sessions:[...history,{date,actions:[sell]}],prices:{}};
 const fill={ticker:"ABC",side:"sell",time:Date.parse(date+"T14:34:00Z"),price:150,quantity:3,fee:3};
 const row={id:"IL-010",currency:"USD",confirmedCount:1,fills:[fill]};
 const context={audit:{tracks:{"IL-010":track}}};
 const result=sessionSaleReader(row,session,context)(fill);
 assert.equal(result.cost,323);
 assert.equal(result.pnl,124);
 assert.ok(Math.abs(result.pct-100*124/323)<1e-10);
 assert.equal(result.feeComplete,true);
 assert.equal(sessionSaleReader(row,session,{})(fill),null);
 assert.equal(sessionSaleReader(row,session,context)({...fill,quantity:4}),null);
 const duplicate={...context,audit:{tracks:{"IL-010":{...track,sessions:[...history,{date,actions:[sell,sell]}]}}}};
 assert.equal(sessionSaleReader(row,session,duplicate)(fill),null);
 const proxy={...context,audit:{tracks:{"IL-010":{...track,sessions:[...history,{date,actions:[{...sell,price_basis:"historical_week_close_proxy"}]}]}}}};
 assert.equal(sessionSaleReader(row,session,proxy)(fill),null);
 const stale={audit:{tracks:{"IL-010":{...track,sessions:history}}}};
 const clock={schema:"midas.operational_clock.v1",session:date,previous_session:"2026-11-04",checked_at_utc:date+"T14:35:00Z",
  slots:{"IL-010":{status:"native_forward_settled",planned:1,observed:1,fills_count:1,fills:[{...sell,observed_at_utc:date+"T14:34:00Z"}],orders:[]}}};
 assert.deepEqual(sessionSaleReader(row,session,stale,clock)(fill),result);
 assert.equal(sessionSaleReader({...row,confirmedCount:2},session,stale,clock)(fill),null);
 const html=renderLiveSession(session,{date,status:"ok",checked:now,attempts:[]},now,false,1,{...stale,clock});
 assert.match(html,/<th scope="col">Registro<\/th><th scope="col">Rent\. realizada<\/th>/);
 assert.match(html,/class="session-flat-record sell" title="Venta">Venta<\/td><td class="session-flat-realized"><strong class="session-flat-return gain"[^>]*>\+38,39 %<\/strong>/);
});
test("GS long sales and short openings do not share an invented acquisition cost",()=>{
 const session=sessionToday(plan,Date.parse(date+"T14:37:00Z"));
 const trade=(date,ticker,shares,price,fee,execution)=>({date,ticker,shares,price,fee,execution});
 const book={positions:{ABC:1,SHORT:-2},trades:[
  trade("2026-11-04","ABC",3,100,3,"next_open_ohlc_paper_not_observed"),
  trade(date,"ABC",-2,110,2,"forward_observed_paper"),
  trade(date,"SHORT",-2,30,1,"forward_observed_paper")
 ]};
 const row={id:"GS-04",currency:"USD"};
 const read=sessionSaleReader(row,session,{gs:{books:{"GS-04":book}}});
 assert.equal(read({ticker:"ABC",price:110,quantity:2}).pnl,16);
 assert.equal(read({ticker:"ABC",price:110,quantity:2}).cost,202);
 assert.deepEqual(read({ticker:"SHORT",price:30,quantity:2}),{notRealized:true});
 const inconsistent=sessionSaleReader(row,session,{gs:{books:{"GS-04":{...book,positions:{ABC:5,SHORT:-2}}}}});
 assert.equal(inconsistent({ticker:"ABC",price:110,quantity:2}),null);
});

test("Only a verified first close explains an empty opening on Ichimoku admission day",()=>{
 const day="2026-12-30",previous="2026-12-29",now=Date.parse(day+"T12:00:00Z");
 const dayPlan={from:day,through:day,days:{[day]:{open:day+"T14:30:00Z",close:day+"T21:00:00Z",
  lanes:[{workflow:classic,slots:["IL-057","IL-068"],due:[day+"T23:47:00Z"]}]}}};
 const session=sessionToday(dayPlan,now);
 const ids=["IL-057","IL-068"];
 const empty={status:"source_stale_or_unavailable",planned:0,observed:0,orders:[],
  holdings_count:0,source_session:null,exit_only_ready:false};
 const clock={schema:"midas.operational_clock.v1",session:day,previous_session:previous,
  checked_at_utc:day+"T11:36:11Z",slots:Object.fromEntries(ids.map(id=>[id,empty]))};
 const awaiting=new Map(ids.map(id=>[id,{awaiting:true,session_count:0,initial_capital:100000}]));
 const render=(paper,doc=clock)=>renderLiveSession(session,{date:day,status:"ok",checked:now,attempts:[]},
  now,false,2,{clock:doc,originalPaper:paper});
 const html=render({awaiting});
 assert.equal((html.match(/session-flat-status waiting">Primer cierre pendiente/g)||[]).length,2);
 assert.doesNotMatch(html,/Libro no vigente|data-session-record="fill"/);
 const marked={bySlot:new Map(ids.map(id=>[id,{first_session:day,last_session:day,history:[{date:day,nav:100000}]}]))};
 assert.equal((render(marked).match(/session-flat-status success">Primer cierre registrado/g)||[]).length,2);
 assert.match(render(null),/Libro no vigente/);
 for(const conflict of [{holdings_count:1},{observed:1},{planned:1},{source_session:previous},{fills_count:1}]){
  const failed=render({awaiting},{...clock,slots:{"IL-068":{...empty,...conflict}}});
  assert.match(failed,/Libro no vigente/);
  assert.doesNotMatch(failed,/Primer cierre pendiente/);
 }
 const later={...clock,session:"2026-12-31",previous_session:day};
 const rows=buildIndividualTimelineRows({...session,date:later.session},[],{clock:later,originalPaper:{awaiting}},now+86400000);
 assert.ok(rows.every(r=>r.activity.tone==="failure"));
});

test("Only matching dated evidence explains an inactive TFG or genetic lane",()=>{
 const now=Date.parse(date+"T14:00:00Z"), session=sessionToday(plan,now);
 const previous="2026-11-04", friday="2026-10-30";
 const lane={planned:0,orders:[],status:"source_stale_or_unavailable",source_session:friday,holdings_count:0};
 const clock={schema:"midas.operational_clock.v1",session:date,previous_session:previous,
  checked_at_utc:date+"T13:59:00Z",slots:{"IL-037":lane,"IL-044":{...lane,holdings_count:1}}};
 const tracks={"IL-037":{status:"stale",session:friday,holdings:[],orders:[],inactivity:"weekly_no_selection"},
  "IL-044":{status:"paused",session:previous,holdings:["DE"],orders:[],inactive_until:"2026-11-06"}};
 const opening={opens_at:date+"T14:30:00Z",previous_session:previous,tracks};
 const render=(current,doc=clock)=>renderLiveSession(session,{date,status:"ok",checked:now,attempts:[]},now,false,2,
   {clock:doc,signals:{opening_plans:{[date]:current}}});
 const html=render(opening);
 assert.match(html,/Sin selección/);
 assert.match(html,/cartera sigue en efectivo/);
 assert.match(html,/En pausa/);
 assert.match(html,/a partir del 06\/11/);
 assert.doesNotMatch(html,/data-session-record="fill"/);
 for(const invalid of [null,{...opening,previous_session:friday},{...opening,tracks:{
   "IL-037":{...tracks["IL-037"],session:previous},"IL-044":{...tracks["IL-044"],holdings:[]}}}]){
  const failed=render(invalid);
  assert.equal((failed.match(/session-flat-status failure">Error/g)||[]).length,2);
  assert.match(failed,/Libro no vigente/);
  assert.doesNotMatch(failed,/Sin selección|En pausa/);
 }
 const conflict=render(opening,{...clock,slots:{"IL-037":{...lane,planned:1}}});
 assert.match(conflict,/Libro no vigente/);
 assert.doesNotMatch(conflict,/Sin selección/);
});

test("Debate Alpha reconciles dated executions once across the live clock and the public close",async()=>{
 const {debateHistoryTrack}=await import("../src/live-session.mjs");
 const now=Date.parse(date+"T14:37:00Z"), session=sessionToday(plan,now);
 const stamp=date+"T14:34:00Z", lock="a".repeat(64), source="b".repeat(40);
 const action={ticker:"AAA",price:123.75,quantity:8,fee:.99,side:"buy",
               quote_at_utc:date+"T14:33:00Z",observed_at_utc:stamp};
 const opening={date,recorded_at_utc:stamp,lock_sha256:lock,source_commit:source,actions:[action]};
 const clock={schema:"midas.operational_clock.v1",session:date,checked_at_utc:stamp,slots:{},
              lock_sha256:lock,source_commit:source,debate:{status:"already_settled",opening}};
 const paper={fills:1,openings:[opening],last_session:date};
 const live=(clock,debate)=>buildIndividualTimelineRows(session,[],{clock,debate},now).find(r=>r.id==="IL-R002");
 assert.equal(live(clock,null).fills.length,1);
 assert.equal(live(clock,paper).fills.length,1);
 assert.equal(live({...clock,debate:{status:"already_settled"}},paper).fills.length,1);
 assert.equal(live({...clock,debate:{status:"already_settled"}},null).fills.length,0);
 assert.equal(live({...clock,lock_sha256:"d".repeat(64)},paper).fills.length,0);
 assert.equal(debateHistoryTrack(paper,clock,now).coverage.executions,1);
 for(const edit of [{price:-1},{quantity:0},{fee:-1},{quote_at_utc:date+"T14:30:00Z"},{observed_at_utc:date+"T14:35:00Z"}]){
  const altered={...opening,actions:[{...action,...edit}]};
  assert.equal(debateHistoryTrack({...paper,openings:[altered]},null,now),null);
 }
 const conflict={...opening,actions:[{...action,price:124}]};
 assert.equal(debateHistoryTrack({...paper,openings:[conflict]},clock,now),null);
});

test("Weekly missing prices show a named incident without adding or inferring trades",()=>{
 const now=Date.parse(date+"T14:48:00Z"),session=sessionToday(plan,now);
 const stamp=date+"T14:34:00Z",orders=[{ticker:"EPAM",action:"buy"}];
 const lane={planned:1,orders,status:"native_forward_settled",fills_count:0,fills:[],
             opening_quote_isolation:{checked_at_utc:stamp,scope:"paper_forward_open_only",unfilled_tickers:["EPAM","OTHER"]}};
 const clock={schema:"midas.operational_clock.v1",session:date,checked_at_utc:stamp,slots:{"IL-026":lane}};
 const inspect=()=>buildIndividualTimelineRows(session,[],{clock},now).find(r=>r.id==="IL-026");
 assert.deepEqual(inspect().incidents.map(i=>i.ticker),["EPAM"]);
 assert.equal(inspect().fills.length,0);
 lane.native_marker={retry_tickers:["EPAM"]};
 assert.equal(inspect().incidents[0].retry,true);
 lane.fills_count=1;
 lane.fills=[{side:"buy",ticker:"EPAM",observed_at_utc:stamp,quantity:1,price:100,fee:.1}];
 assert.equal(inspect().incidents.length,0);
});
