import test from "node:test";
import assert from "node:assert/strict";
import {readLiveAttempts, renderLiveSession, renderOperationalOverview, sessionToday} from "../src/live-session.mjs";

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
  assert.match(renderLiveSession(session, {date, status:"ok", checked:now, ...live}, now), /0 \/ 1/);
  job.steps[0].conclusion = "success";
  const verified = await readLiveAttempts(session, fetcher);
  assert.match(renderLiveSession(session, {date, status:"ok", checked:now, ...verified}, now), /1 \/ 1/);
});

test("Unavailable and truncated data show the plan without a fabricated execution count", async () => {
  const now = Date.parse(date + "T22:00:00Z");
  const session = sessionToday(plan, now);
  await assert.rejects(readLiveAttempts(session, async () => ({ok:true, json:async () =>
    ({total_count:101, workflow_runs:[]})})), /Incomplete/);
  const html = renderLiveSession(session, {date, status:"error"}, now);
  assert.match(html, /algoritmos previstos/);
  assert.doesNotMatch(html, /0 \/ 1/);
  assert.match(html, /GitHub no responde/);
});


test("Today's headline explains active cohort versus scheduled and unscheduled strategies", () => {
 const now=Date.parse("2026-11-05T14:10:00Z");
 const session=sessionToday(plan,now);
 const sample={date,status:"ok",checked:now,attempts:[],partial:false};
 const html=renderLiveSession(session,sample,now,false,35);
 assert.match(html,/0 \/ 1/);
 assert.match(html,/<strong>35<\/strong> en el catálogo original activo/);
 assert.match(html,/<strong>1<\/strong> con flujo poscierre/);
 assert.match(html,/<strong>34<\/strong> sin flujo poscierre en este calendario/);
 assert.match(html,/class="session-live-cohort"/);
 assert.match(html,/algoritmos del catálogo original con flujos poscierre completados/);
 const withoutRoster=renderLiveSession(session,sample,now,false,null);
 assert.doesNotMatch(withoutRoster,/<strong>35<\/strong> en el catálogo original activo/);
 assert.match(withoutRoster,/comprobando el catálogo activo/);
 const badRoster=renderLiveSession(session,sample,now,false,0);
 assert.doesNotMatch(badRoster,/sin flujo poscierre en este calendario/);
});

test("The session count is calculated from the actual slots, not hardcoded at 25", () => {
 const many=structuredClone(plan);
 many.days[date].lanes[1].slots=Array.from({length:25},(_,i)=>"IL-"+String(10+i).padStart(3,"0"));
 const session=sessionToday(many,Date.parse("2026-11-05T14:00:00Z"));
 const now=Date.parse("2026-11-05T14:00:00Z");
 const html=renderLiveSession(session,{date,status:"ok",checked:now,attempts:[],partial:false},now,false,35);
 assert.match(html,/0 \/ 25/);
 assert.match(html,/<strong>35<\/strong> en el catálogo original activo/);
 assert.match(html,/<strong>25<\/strong> con flujo poscierre/);
 assert.match(html,/<strong>10<\/strong> sin flujo poscierre en este calendario/);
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
 assert.match(html,/0 \/ 1/);
 assert.match(html,/GS Quant · cierre y señal/);
 assert.match(html,/Debate Alpha · cierre y señal/);
 assert.match(html,/IL-028<\/td><td>ML diferido/);
 assert.match(html,/sin flujo diario en este calendario/);
});
