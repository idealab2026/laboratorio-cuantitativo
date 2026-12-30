import {buildOperationLots,isModelledExit,longTradeQuantity} from "./operation-lots.mjs?v=b1851921e7ef";
const REPOSITORY = "idealab2026/laboratorio-cuantitativo";
const ACTIONS_API = "https://api.github.com/repos/" + REPOSITORY + "/actions/runs";
const ACTIONS_WEB = "https://github.com/" + REPOSITORY + "/actions/runs/";
const CAPTURE = "market_data_xnys.yml";
const EXTRA_FLOWS = {"gs_quant_paper.yml":"6 carteras GS (incluye referencia)", "multi_agent_paper.yml":"1 motor independiente · IL-R002"};
export const LIVE_REFRESH_MS = 180_000;
const labels = {
  [CAPTURE]: "Captura de mercado",
  classic_sp500: "Clásicos S&P 500",
  weekly_ml_daily: "ML semanal · valoración",
  weekly_ml: "ML semanal · señal",
  tfg_ahp: "AHP · señal semanal",
  tfg_ahp_forward_daily: "AHP · valoración diaria",
  capital_cycle: "Capital Cycle",
  buy_the_dip_strategy: "Buy The Dip",
  timesfm_daily: "TimesFM",
  timesfm_weekly: "TimesFM · señal semanal",
  timesfm_one_day: "TimesFM · 1 día",
  genetic_sp500: "Genético S&P 500",
  gs_quant_paper: "GS Quant · cierre y señal",
  multi_agent_paper: "Debate Alpha · cierre y señal",
};
const statuses = {
  waiting: "Previsto",
  queued: "En cola",
  running: "En curso",
  success: "Completado",
  failure: "Con incidencias",
  unknown: "Sin confirmar",
};
const madrid = new Intl.DateTimeFormat("es-ES", {
  timeZone: "Europe/Madrid", hour: "2-digit", minute: "2-digit",
});
const madridDate = new Intl.DateTimeFormat("sv-SE", {timeZone: "Europe/Madrid", dateStyle: "short"});
const newYorkDate = new Intl.DateTimeFormat("sv-SE", {timeZone: "America/New_York", dateStyle: "short"});
const longDate = new Intl.DateTimeFormat("es-ES", {timeZone: "UTC", dateStyle: "full"});
const dayMs = 86_400_000;
const datePattern = /^\d{4}-\d{2}-\d{2}$/;
const escape = value => String(value ?? "").replace(/[&<>"']/g, c =>
  ({"&":"&amp;", "<":"&lt;", ">":"&gt;", '"':"&quot;", "'":"&#39;"})[c]);
const labelFor = workflow => {
  if (typeof workflow !== "string") return undefined;
  const key = workflow === CAPTURE ? CAPTURE : workflow.replace(/\.yml$/, "");
  return Object.hasOwn(labels, key) ? labels[key] : undefined;
};
const dayAfter = day => new Date(Date.parse(day) + dayMs).toISOString().slice(0, 10);


/** The allowlisted public operator journal in main is the live source.
 * Pages publishes the identical file, but only after its full site build.
 * Choose the freshest valid copy, never invent a control or regress a timestamp.
 */
const CLOCK_RAW = "https://raw.githubusercontent.com/" + REPOSITORY + "/main/data/operational-clock.json";
function verifyOperationalClock(doc, now) {
  if(!Number.isFinite(Date.parse(doc?.checked_at_utc))||Date.parse(doc.checked_at_utc)>now||
     doc?.schema!=="midas.operational_clock.v1"||
     doc.mode!=="single_midas_operator_monitor_no_broker"||
     !doc.slots||typeof doc.slots!=="object"||Array.isArray(doc.slots)||
     !(doc.session===null||/^\d{4}-\d{2}-\d{2}$/.test(doc.session))||
     Object.entries(doc.slots).some(([slot,lane])=>
      !/^IL-\d{3}$/.test(slot)||!lane||
      !["before_open","source_stale_or_unavailable","exit_only_waiting_preclose","active_no_orders",
        "partial_data","prices_observed_not_settled","native_forward_settled",
        "opening_window_missed"].includes(lane.status)||
      !Number.isInteger(lane.planned)||lane.planned<0||
      !Number.isInteger(lane.observed)||lane.observed<0||
      !Array.isArray(lane.orders)||lane.orders.length>800))
   throw Error("Invalid operator journal");
  return doc;
}
export async function readOperationalClock(fetcher = fetch, previous = null, now = Date.now()) {
  const sources = [CLOCK_RAW+"?tick="+Math.floor(now/30000), "./data/operational-clock.json"];
  const results = await Promise.allSettled(sources.map(async url => {
    const response = await fetcher(url, {cache:"no-store", credentials:"omit", signal:AbortSignal.timeout(8000)});
    if(!response.ok)throw Error("Operational clock unavailable");
    return verifyOperationalClock(await response.json(), now);
  }));
  const candidates = results.filter(r=>r.status==="fulfilled").map(r=>r.value);
  if(!candidates.length)throw Error("No verified public operator journal");
  if(previous)try{candidates.push(verifyOperationalClock(previous,now));}catch{}
  candidates.sort((a,b)=>Date.parse(b.checked_at_utc)-Date.parse(a.checked_at_utc));
  return candidates[0];
}

export function sessionToday(plan, now = Date.now()) {
  const date = newYorkDate.format(now);
  if (!plan || !datePattern.test(plan.from) || !datePattern.test(plan.through) ||
      date < plan.from || date > plan.through || !plan.days) return {date, phase: "unavailable"};
  const session = plan.days[date];
  if (!session) {
    const next = Object.keys(plan.days).sort().find(day => day > date);
    return {date, phase: "closed", next: plan.days[next]?.open};
  }
  const open = Date.parse(session.open), close = Date.parse(session.close);
  if (!(open < close) || !Array.isArray(session.lanes) ||
      !session.lanes.length || session.lanes.some(lane =>
        !labelFor(lane.workflow) || !Array.isArray(lane.slots) ||
        lane.slots.some(slot => !/^IL-\d{3}$/.test(slot)) ||
        !Array.isArray(lane.due) || !lane.due.length ||
        lane.due.some(time => !Number.isFinite(Date.parse(time))))) {
    return {date, phase: "unavailable"};
  }
  return {date, open, close, lanes: session.lanes,
    phase: now < open ? "before" : now < close ? "open" : "after"};
}

function outcome(record, accountingStep) {
  if (record.status === "in_progress") return "running";
  if (["queued", "requested", "pending", "waiting"].includes(record.status)) return "queued";
  if (["failure", "cancelled", "timed_out", "action_required", "startup_failure"].includes(record.conclusion)) return "failure";
  if (record.status === "completed" && record.conclusion === "success" &&
      (!accountingStep || record.steps?.some(step => step.name === accountingStep && step.conclusion === "success"))) return "success";
  return "unknown";
}

async function getJSON(url, fetcher) {
  const response = await fetcher(url, {cache: "no-store", credentials: "omit", signal: AbortSignal.timeout(12000)});
  if (!response.ok) throw new Error("GitHub Actions unavailable");
  return response.json();
}

export async function readLiveAttempts(session, fetcher = fetch, finishedJobs = new Map()) {
  const nextDay = dayAfter(session.date);
  const url = new URL(ACTIONS_API);
  url.search = new URLSearchParams({event: "schedule", created: session.date + ".." + nextDay, per_page: "100"});
  const data = await getJSON(url, fetcher);
  if (!Array.isArray(data.workflow_runs) || !Number.isInteger(data.total_count) ||
      data.total_count > data.workflow_runs.length) throw new Error("Incomplete run list");
  const lanes = new Map(session.lanes.map(lane => [lane.workflow, lane]));
  const end = Date.parse(nextDay + "T12:00:00Z");
  const runs = data.workflow_runs.filter(run => run.event === "schedule" && run.head_branch === "main" &&
    Number.isSafeInteger(run.id) && run.id > 0 && Date.parse(run.created_at) >= session.close &&
    Date.parse(run.created_at) < end && lanes.has(run.path?.split("/").at(-1)));
  const attempts = [];
  let partial = false;
  const add = (workflow, record, run, job = false) => {
    const time = Date.parse(job ? record.started_at || run.created_at : run.created_at);
    if (!Number.isFinite(time)) return;
    const status = outcome(record, job ? lanes.get(workflow)?.accounting_step : null);
    attempts.push({workflow, status, time, url: ACTIONS_WEB + run.id + (job ? "/job/" + record.id : "")});
  };
  await Promise.all(runs.map(async run => {
    const workflow = run.path.split("/").at(-1);
    if (workflow !== CAPTURE) {
      // A green validation-only job is not a completed paper accounting flow.
      if (Object.hasOwn(EXTRA_FLOWS, workflow) && run.status === "completed" &&
          run.conclusion === "success") {
        try {
          const result = await getJSON(ACTIONS_API + "/" + run.id + "/jobs?per_page=100", fetcher);
          if (!Array.isArray(result.jobs) || result.total_count > result.jobs.length)
            throw new Error("Incomplete job list");
          const job = result.jobs.find(j => j.steps?.some(step =>
            step.name === lanes.get(workflow)?.accounting_step));
          if (job && Number.isSafeInteger(job.id) && job.id > 0) add(workflow, job, run, true);
          else attempts.push({workflow, status:"unknown", time:Date.parse(run.created_at), url:ACTIONS_WEB+run.id});
        } catch {
          partial = true;
          attempts.push({workflow, status:"unknown", time:Date.parse(run.created_at), url:ACTIONS_WEB+run.id});
        }
      } else add(workflow, run, run);
      return;
    }
    try {
      const key = run.id + "/" + run.run_attempt;
      let jobs = finishedJobs.get(key);
      if (!jobs) {
        const result = await getJSON(ACTIONS_API + "/" + run.id + "/jobs?per_page=100", fetcher);
        if (!Array.isArray(result.jobs) || result.total_count > result.jobs.length) throw new Error("Incomplete job list");
        jobs = result.jobs;
        if (run.status === "completed") {
          if (finishedJobs.size >= 10) finishedJobs.clear();
          finishedJobs.set(key, jobs);
        }
      }
      let sawCapture = false;
      for (const job of jobs) {
        if (!Number.isSafeInteger(job.id) || job.id <= 0) continue;
        const name = job.name?.split(" / ")[0];
        if (name === "capture") {
          sawCapture = true;
          add(CAPTURE, job, run, true);
        } else if (name?.startsWith("consume-")) {
          const child = name.slice(8) + ".yml";
          if (lanes.get(child)?.accounting_step) add(child, job, run, true);
        }
      }
      if (!sawCapture) attempts.push({workflow: CAPTURE, time: Date.parse(run.created_at),
        status: run.status === "completed" ? "unknown" : outcome(run), url: ACTIONS_WEB + run.id});
    } catch {
      partial = true;
      attempts.push({workflow: CAPTURE, time: Date.parse(run.created_at), status: "unknown", url: ACTIONS_WEB + run.id});
    }
  }));
  return {attempts: attempts.sort((a, b) => a.time - b.time), partial};
}

function laneStatus(attempts, due, now, verified) {
  if (attempts.some(attempt => attempt.status === "running")) return "running";
  if (attempts.some(attempt => attempt.status === "queued")) return "queued";
  if (attempts.some(attempt => attempt.status === "success")) return "success";
  if (attempts.some(attempt => attempt.status === "failure")) return "failure";
  if (attempts.length || (!verified && now >= due[0]) || now > due.at(-1) + 150 * 60_000) return "unknown";
  return "waiting";
}

function clock(time, session) {
  const next = madridDate.format(time) !== madridDate.format(session.open);
  return madrid.format(time) + (next ? " (+1)" : "");
}


const nonnegative = n => Number.isSafeInteger(n) && n >= 0;
const clockLink = "https://github.com/" + REPOSITORY + "/actions/workflows/operational-clock.yml";
const operationalLabels = {
  before_open:"Apertura pendiente", source_stale_or_unavailable:"Libro no vigente",
  exit_only_waiting_preclose:"Solo salida en precierre", active_no_orders:"Sin órdenes de apertura",
  partial_data:"Cotizaciones incompletas", prices_observed_not_settled:"Precio observado, no liquidado",
  native_forward_settled:"Liquidación paper registrada", opening_window_missed:"Apertura vencida · sin ejecución",
  not_ready:"No preparado", evidence_error:"Evidencia insuficiente", settled_native_paper:"Liquidación paper registrada",
  already_settled:"Liquidación previamente registrada", awaiting_quotes:"Esperando cotizaciones"
};
const operationalLabel = code => operationalLabels[code] || "Consultar estado en el diario";
function detailTable(key, title, rows, heads) {
  if (!rows.length) return "";
  return '<details class="session-phase-detail" data-session-detail="'+escape(key)+'"><summary>'+
    escape(title)+'</summary><div class="session-phase-tablewrap"><table><thead><tr>'+
    heads.map(h=>'<th>'+escape(h)+'</th>').join("")+'</tr></thead><tbody>'+
    rows.map(row=>'<tr>'+row.map(value=>'<td>'+escape(value)+'</td>').join("")+'</tr>').join("")+
    '</tbody></table></div></details>';
}

/** Plans, price observations and journal-confirmed fills have separate units.
 * The current clock journal is never borrowed from a different session.
 */
export function renderOperationalOverview(session, context = {}, now = Date.now()) {
  const {clock:doc, clockError, roster, debate}=context;
  const heading='<h4 class="session-phase-heading">1 · Apertura y seguimiento intradía</h4>';
  if (!doc || doc.session !== session.date || doc.schema !== "midas.operational_clock.v1" ||
      !Number.isFinite(Date.parse(doc.checked_at_utc)) || Date.parse(doc.checked_at_utc)>now ||
      !doc.slots || Array.isArray(doc.slots)) return heading+
    '<p class="session-live-note">'+(clockError?"No se pudo consultar el reloj operativo.":"Sin control publicado para esta sesión.")+
    (doc?.session?' Último control: '+escape(doc.session)+'.':'')+
    ' Las órdenes y liquidaciones de hoy no se pueden confirmar.</p>'+
    '<p><a href="'+clockLink+'" target="_blank" rel="noopener noreferrer">Abrir reloj operativo</a></p>';
  const entries=Object.entries(doc.slots).sort(([a],[b])=>a.localeCompare(b));
  const names=new Map((Array.isArray(roster)?roster:[]).map(r=>[r.slot,r.name]));
  const name=id=>id+(names.has(id)?" · "+names.get(id):"");
  const valid=entries.length>0&&entries.every(([id,lane])=>/^IL-\d{3}$/.test(id)&&lane&&
    nonnegative(lane.planned)&&nonnegative(lane.observed)&&Array.isArray(lane.orders)&&
    lane.orders.length===lane.planned&&lane.orders.every(o=>o.target_session===session.date&&
      Date.parse(o.scheduled_at_utc)===session.open&&["buy","sell","rebalance"].includes(o.action)));
  const planned=valid?entries.reduce((n,[,l])=>n+l.planned,0):null;
  const observed=valid?entries.reduce((n,[,l])=>n+l.observed,0):null;
  const count=action=>entries.reduce((n,[,l])=>n+l.orders.filter(o=>o.action===action).length,0);
  const fills=lane=>lane.status==="native_forward_settled"?
    (nonnegative(lane.fills_count)?lane.fills_count:null):0;
  const confirmed=entries.every(([,l])=>fills(l)!==null)?entries.reduce((n,[,l])=>n+fills(l),0):null;
  const gs=Object.entries(doc.gs_lanes||{}).filter(([id])=>/^GS-(0[1-5]|SPY)$/.test(id));
  const gsReady=gs.filter(([,l])=>l?.status==="before_open").length;
  const gsFills=gs.length===6&&gs.every(([,l])=>nonnegative(l?.fills))?
    gs.reduce((n,[,l])=>n+l.fills,0):null;
  const closing=entries.filter(([,l])=>l.exit_only_ready===true||l.weekly_exit_progress);
  const exitRemaining=l=>Array.isArray(l.weekly_exit_progress?.remaining_tickers)?
    l.weekly_exit_progress.remaining_tickers.length:nonnegative(l.holdings_count)?l.holdings_count:null;
  const exitDone=l=>Array.isArray(l.weekly_exit_progress?.closed_tickers)?l.weekly_exit_progress.closed_tickers.length:0;
  const pending=closing.every(([,l])=>exitRemaining(l)!==null)?
    closing.reduce((n,[,l])=>n+exitRemaining(l),0):null;
  const closed=closing.reduce((n,[,l])=>n+exitDone(l),0);
  const n=v=>v===null||v===undefined?"N/D":String(v);
  const ago=Math.floor((now-Date.parse(doc.checked_at_utc))/60000);
  const health=clockError?"No se pudo actualizar; último control conservado":
    session.phase==="open"&&ago>=30?"Control retrasado":
    session.phase==="before"?"Plan de preapertura publicado":"Último control publicado";
  const opening=entries.filter(([,l])=>l.planned>0);
  const openingRows=opening.map(([id,l])=>[name(id),l.planned,
    l.orders.map(o=>(o.action==="buy"?"C ":o.action==="sell"?"V ":"R ")+o.ticker).join(", "),
    l.observed,operationalLabel(l.status)]);
  const allRows=entries.map(([id,l])=>[name(id),n(l.holdings_count),n(l.planned),
    n(fills(l)),firstSessionActivity(id,doc,context.originalPaper)?.state||operationalLabel(l.status)]);
  const gsRows=gs.map(([id,l])=>[id,operationalLabel(l.status),n(nonnegative(l.fills)?l.fills:null)]);
  const exitRows=closing.map(([id,l])=>[name(id),n(exitRemaining(l)),exitDone(l),operationalLabel(l.status)]);
  const debateText=debate?'<p class="session-live-note">Debate Alpha (IL-R002) · último cierre '+
    escape(debate.last_session)+' · '+n(debate.positions)+' posiciones · '+n(debate.pending_orders)+
    ' objetivos pendientes en ese diario (no equivale a órdenes de hoy).</p>':
    '<p class="session-live-note">Debate Alpha (IL-R002) · diario no disponible en esta lectura.</p>';
  return heading+'<p class="session-live-freshness">'+escape(health)+' · '+escape(madrid.format(Date.parse(doc.checked_at_utc)))+
    ' (Madrid) · <a href="'+clockLink+'" target="_blank" rel="noopener noreferrer">Reloj compartido</a></p>'+
    '<div class="session-phase-grid"><div><small>Órdenes fijadas para las '+clock(session.open,session)+'</small><strong>'+n(planned)+
    '</strong><span>'+(valid?count("buy")+' compras · '+count("sell")+' ventas'+(count("rebalance")?' · '+count("rebalance")+' rebalanceos':''):'Plan no conciliado')+
    '</span></div><div><small>Órdenes con precio observado</small><strong>'+n(observed)+' / '+n(planned)+
    '</strong><span>No equivale a ejecución.</span></div><div><small>Operaciones paper confirmadas en el control</small><strong>'+n(confirmed)+
    '</strong><span>Incluye apertura, stops y salidas; excluye GS.</span></div><div><small>GS Quant · cohorte separada</small><strong>'+
    (gs.length===6?gs.length:"N/D")+'</strong><span>'+(gs.length===6?gsReady+' pendientes de apertura · '+n(gsFills)+' liquidaciones registradas':'Sin cobertura completa')+
    '</span></div></div>'+
    detailTable("opening","Desglose de órdenes de apertura · "+opening.length+" algoritmos",openingRows,["Algoritmo","Órdenes","C = compra · V = venta · R = rebalanceo","Con precio","Estado"])+
    detailTable("gs","GS Quant · estado por cartera",gsRows,["Cartera","Estado","Operaciones paper registradas"])+
    debateText+detailTable("intraday","Todos los algoritmos del reloj · incluyendo los que mantienen posiciones",allRows,
      ["Algoritmo","Posiciones de origen","Órdenes de apertura","Operaciones paper confirmadas","Estado"])+
    '<h4 class="session-phase-heading">2 · Precierre · '+clock(session.close,session)+'</h4>'+
    '<p><strong>'+n(pending)+'</strong> posiciones pendientes en '+closing.length+
    ' carteras habilitadas para salida condicionada · <strong>'+closed+'</strong> salidas documentadas en este control. '+
    'Solo se liquidan dentro de la ventana permitida, con cotizaciones verificadas.</p>'+
    detailTable("preclose","Desglose de salidas de precierre",exitRows,["Algoritmo","Posiciones pendientes","Salidas registradas","Estado"]);
}


const gsIds=["GS-01","GS-02","GS-03","GS-04","GS-05","GS-SPY"];
const goodClock=(session,doc,now)=>doc?.schema==="midas.operational_clock.v1"&&
  doc.session===session.date&&Number.isFinite(Date.parse(doc.checked_at_utc))&&
  Date.parse(doc.checked_at_utc)<=now&&doc.slots&&!Array.isArray(doc.slots);
const validTime=(t,session,now)=>Number.isFinite(t)&&t>=session.open&&t<session.close&&t<=now;
const fmtCount=n=>nonnegative(n)?String(n):"N/D";
const openingSettled=l=>["settled_native_paper","already_settled"].includes(l?.status);

// The first opening deliberately has no previous NAV. Only a verified
// cash-only launch book can explain an empty clock lane.
export function firstSessionActivity(id,doc,originalPaper){
 const lane=doc?.slots?.[id];
 if(doc?.session!=="2026-12-30"||doc.previous_session!=="2026-12-29"||
    !["IL-057","IL-068"].includes(id)||lane?.status!=="source_stale_or_unavailable"||
    lane.source_session!==null||lane.holdings_count!==0||lane.planned!==0||lane.observed!==0||
    !Array.isArray(lane.orders)||lane.orders.length||lane.exit_only_ready||lane.fills_count||lane.fills?.length)
  return null;
 const waiting=originalPaper?.awaiting?.get(id);
 if(waiting?.awaiting&&waiting.initial_capital===100000&&waiting.session_count===0)
  return {state:"Primer cierre pendiente",tone:"waiting",
   text:"Alta en efectivo. No había órdenes para la apertura de hoy."};
 const first=originalPaper?.bySlot?.get(id);
 if(first?.first_session===doc.session&&first.last_session===doc.session&&first.history?.length===1)
  return {state:"Primer cierre registrado",tone:"success",text:"Alta en efectivo con una sola valoración."};
 return null;
}

function documentedPause(id, lane, session, doc, signals) {
  if(lane?.status!=="source_stale_or_unavailable" || lane.planned!==0 ||
     !Array.isArray(lane.orders) || lane.orders.length || lane.exit_only_ready)return null;
  const plan=signals?.opening_plans?.[session.date], track=plan?.tracks?.[id];
  if(!track || plan.previous_session!==doc.previous_session || Date.parse(plan.opens_at)!==session.open ||
     !Array.isArray(track.orders) || track.orders.length || !Array.isArray(track.holdings) ||
     track.holdings.length!==lane.holdings_count || !datePattern.test(track.session))return null;
  if(id==="IL-037" && track.inactivity==="weekly_no_selection" && track.session===lane.source_session &&
     track.holdings.length===0 && track.status==="stale")
    return {text:"El filtro semanal dejó muy pocas candidatas. La cartera sigue en efectivo.",
      state:"Sin selección",tone:"neutral"};
  if(id==="IL-044" && track.status==="paused" && track.session===doc.previous_session &&
     datePattern.test(track.inactive_until) && track.inactive_until>session.date)
    return {text:"Se recuperó la valoración con la apertura ya fijada. Puede volver a operar a partir del "+
      track.inactive_until.slice(8)+"/"+track.inactive_until.slice(5,7)+" si hay una nueva señal válida.",
      state:"En pausa",tone:"unknown"};
  return null;
}

function portfolioActivity(lane) {
  if(!lane)return {text:"Sin control individual de hoy",tone:"unknown"};
  const planned=nonnegative(lane.planned)?lane.planned:null;
  const count=lane.status==="native_forward_settled"&&nonnegative(lane.fills_count)?lane.fills_count:null;
  const pending=Array.isArray(lane.weekly_exit_progress?.remaining_tickers)?
    lane.weekly_exit_progress.remaining_tickers.length:
    lane.exit_only_ready&&nonnegative(lane.holdings_count)?lane.holdings_count:null;
  if(lane.status==="source_stale_or_unavailable")
    return {text:"Libro no vigente",tone:"failure"};
  if(pending!==null&&pending>0)return {text:pending+" posiciones por cerrar · precierre",tone:"waiting",
    sub:count!==null?count+" operaciones registradas":""};
  if(count!==null)return {text:count>0?count+(count===1?" operación paper":" operaciones paper"):"Plan procesado · 0 operaciones",
    tone:count>0?"success":planned>0?"unknown":"waiting",
    sub:planned>0?planned+" órdenes fijadas para apertura":""};
  if(lane.status==="opening_window_missed")return {text:"Apertura vencida · no ejecutada",tone:"failure"};
  if(lane.status==="partial_data")return {text:"Cotizaciones incompletas",tone:"unknown",
    sub:fmtCount(lane.observed)+"/"+fmtCount(planned)+" órdenes con precio"};
  if(lane.status==="prices_observed_not_settled")return {text:"Precios observados · sin liquidar",tone:"unknown",
    sub:fmtCount(lane.observed)+"/"+fmtCount(planned)+" órdenes con precio"};
  if(planned>0)return {text:planned+" órdenes de apertura · pendientes",tone:"waiting"};
  if(planned===0)return {text:nonnegative(lane.holdings_count)&&lane.holdings_count===0?
    "Sin órdenes · en efectivo":"Sin órdenes de apertura",tone:"waiting",
    sub:nonnegative(lane.holdings_count)&&lane.holdings_count>0?lane.holdings_count+" posiciones de origen":""};
  return {text:"Actividad no acreditada",tone:"unknown"};
}

// The public close and the live clock can carry the same opening. Use one
// verified receipt per session. A workflow status or a target is never a trade.
export function debateHistoryTrack(paper,clock,now=Date.now()){
  const days=new Map(),openings=paper?.openings??[];
  if(!Array.isArray(openings)||openings.length>2000||
     (paper&&openings.reduce((n,o)=>n+(o?.actions?.length??0),0)!==(paper.fills??0)))return null;
  const live=clock?.debate?.opening;
  for(const entry of [...openings,...(live?[live]:[])]){
    const recorded=Date.parse(entry?.recorded_at_utc);
    if(!datePattern.test(entry?.date)||typeof entry.recorded_at_utc!=="string"||!Number.isFinite(recorded)||recorded>now||
       !entry.recorded_at_utc.startsWith(entry.date+"T")||
       !/^[a-f0-9]{64}$/.test(entry.lock_sha256)||!/^[a-f0-9]{40}$/.test(entry.source_commit)||
       !Array.isArray(entry.actions)||!entry.actions.length||entry.actions.length>10)return null;
    if(entry===live&&entry.date!==clock.session)return null;
    if(clock?.session===entry.date&&(entry.lock_sha256!==clock.lock_sha256||
       entry.source_commit!==clock.source_commit||!openingSettled(clock.debate)||
       !(recorded<=Date.parse(clock.checked_at_utc))))return null;
    const seen=new Set(),actions=[];
    for(const f of entry.actions){
      const quote=Date.parse(f?.quote_at_utc),at=Date.parse(f?.observed_at_utc);
      if(typeof f?.quote_at_utc!=="string"||typeof f.observed_at_utc!=="string"||!["buy","sell"].includes(f.side)||!/^[A-Z0-9.-]{1,15}$/.test(f.ticker||"")||
         seen.has(f.side+":"+f.ticker)||![f.quantity,f.price,f.fee].every(Number.isFinite)||
         f.quantity<=0||f.price<=0||f.fee<0||!(quote<=at&&at<=recorded&&recorded-quote<=180000)||
         !f.quote_at_utc.startsWith(entry.date+"T")||!f.observed_at_utc.startsWith(entry.date+"T"))return null;
      seen.add(f.side+":"+f.ticker);
      actions.push({ticker:f.ticker,side:f.side,price:f.price,quantity:f.quantity,fee:f.fee,
        observed_at_utc:f.observed_at_utc,quote_at_utc:f.quote_at_utc,price_basis:"book_fill",
        reason:"Ajuste semanal de Debate Alpha con cotización observada."});
    }
    const session={date:entry.date,actions};
    if(days.has(entry.date)&&(entry!==live||JSON.stringify(session)!==JSON.stringify(days.get(entry.date))))return null;
    days.set(entry.date,session);
  }
  if(!paper&&!days.size)return null;
  const sessions=[...days.values()].sort((a,b)=>a.date.localeCompare(b.date));
  return {name:"Debate Alpha",currency:"USD",sessions,
    coverage:{executions:sessions.reduce((n,s)=>n+s.actions.length,0)}};
}

/** One row per participating portfolio. Shared workflow attempts are not
 * individual executions; only dated native fills draw operation markers. */
export function buildIndividualTimelineRows(session, lanes, context={}, now=Date.now()) {
  const doc=goodClock(session,context.clock,now)?context.clock:null;
  const gs=context.gs?.books||{};
  const tracks=context.signals?.tracks||{};
  const catalogue=new Map();
  for(const entry of Array.isArray(context.roster)?context.roster:[])
    if(/^IL-\d{3}$/.test(entry.slot))catalogue.set(entry.slot,{id:entry.slot,name:entry.name,group:entry.group});
  for(const id of new Set([...lanes.flatMap(l=>l.slots),...Object.keys(doc?.slots||{})]))
    if(/^IL-\d{3}$/.test(id)&&!catalogue.has(id))
      catalogue.set(id,{id,name:tracks[id]?.label||id,group:"Catálogo original"});
  if(lanes.some(l=>l.workflow==="gs_quant_paper.yml")||Object.keys(gs).length||doc?.gs_lanes)
    for(const id of gsIds)catalogue.set(id,{id,name:gs[id]?.name||id,group:"GS Quant · cohorte independiente"});
  if(lanes.some(l=>l.workflow==="multi_agent_paper.yml")||context.debate||doc?.debate)
    catalogue.set("IL-R002",{id:"IL-R002",name:"Debate Alpha",group:"Participación experimental"});
  if(context.cycle)catalogue.set("IL-R003",{id:"IL-R003",name:"Global Cyclical Value",group:"Capital Cycle global"});
  return [...catalogue.values()].sort((a,b)=>{
    const rank=id=>id.startsWith("GS-")?1:id==="IL-R002"?2:id==="IL-R003"?3:0;
    return rank(a.id)-rank(b.id)||a.id.localeCompare(b.id);
  }).map(entry=>{
    const id=entry.id,isGS=gsIds.includes(id),isDebate=id==="IL-R002";
    const related=lanes.filter(l=>l.slots.includes(id)||
      isGS&&l.workflow==="gs_quant_paper.yml"||isDebate&&l.workflow==="multi_agent_paper.yml");
    const lane=doc?.slots?.[id],gsLane=doc?.gs_lanes?.[id],book=gs[id],track=tracks[id];
    let activity=firstSessionActivity(id,doc,context.originalPaper)||
      documentedPause(id,lane,session,doc,context.signals)||portfolioActivity(lane), planned=[],fills=[];
    const normalized=(f,side,quantity)=>({
      time:Date.parse(f.observed_at_utc),label:(side==="buy"?"Compra ":"Venta ")+f.ticker,
      ticker:f.ticker,side,price:f.price,quantity,fee:f.fee
    });
    if(lane){
      if(nonnegative(lane.planned)&&lane.planned>0)
        planned.push({time:session.open,label:lane.planned+" órdenes fijadas · apertura"});
      if(lane.exit_only_ready||lane.weekly_exit_progress)
        planned.push({time:session.close-270000,label:"Salida condicionada · ventana de precierre"});
      if(lane.status==="native_forward_settled"&&nonnegative(lane.fills_count)&&lane.fills_count>0&&Array.isArray(lane.fills))
        fills=lane.fills.filter(f=>validTime(Date.parse(f.observed_at_utc),session,now)&&
          (f.date===undefined||f.date===session.date)&&
          ["buy","sell"].includes(f.side)&&typeof f.ticker==="string")
          .map(f=>normalized(f,f.side,f.quantity));
    }else if(isGS){
      const suspended=gsLane?.reason==="listing_suspended_corporate_action";
      if(suspended)activity={text:"Rebalanceo bloqueado por suspensión",tone:"unknown",
        sub:(gsLane?.suspended_symbols||["MKTX"]).join(", ")};
      else if((gsLane&&["before_open","awaiting_fresh_quotes","settled_native_paper","already_settled"].includes(gsLane.status))||
         book?.pending?.target_session===session.date)
        planned.push({time:session.open,label:"Plan de apertura GS"});
      if(openingSettled(gsLane)){
        activity={text:fmtCount(gsLane.fills)+" operaciones paper · rebalanceo procesado",tone:gsLane.fills>0?"success":"unknown"};
        const marker=book?.forward_executions?.[session.date];
        if(marker&&marker.lock_sha256===doc.lock_sha256&&marker.fills_count===gsLane.fills&&
            /^[a-f0-9]{64}$/.test(marker.signal_sha256||"")&&Array.isArray(book.trades)){
          const dated=book.trades.filter(f=>f.date===session.date&&f.execution==="forward_observed_paper"&&
            f.lock_sha256===marker.lock_sha256&&f.signal_sha256===marker.signal_sha256&&
            validTime(Date.parse(f.observed_at_utc),session,now)&&Number.isFinite(f.shares)&&f.shares!==0);
          if(dated.length===marker.fills_count)fills=dated.map(f=>normalized(f,f.shares>0?"buy":"sell",Math.abs(f.shares)));
        }
      }else if(gsLane&&!suspended)activity={text:gsLane.status==="awaiting_fresh_quotes"?"Esperando cotizaciones":
        gsLane.status==="before_open"?"Apertura GS pendiente":operationalLabel(gsLane.status),
        tone:gsLane.status==="before_open"?"waiting":"unknown",
        sub:gsLane.missing?.length?(gsLane.status==="opening_window_missed"?"Faltó un precio válido en el último intento para ":"")+gsLane.missing.join(", "):gsLane.suspended_symbols?.length?
          "Fuera del ajuste por suspensión · "+gsLane.suspended_symbols.join(", "):""};
    }else if(isDebate){
      const report=doc?.debate;
      activity=report?{text:"Control: "+operationalLabel(report.status),tone:"unknown"}:
        {text:"Sin liquidación individual acreditada hoy",tone:"unknown"};
      const opening=doc&&debateHistoryTrack(context.debate,doc,now)?.sessions.find(s=>s.date===session.date);
      if(opening&&opening.actions.every(f=>validTime(Date.parse(f.observed_at_utc),session,now)&&
          validTime(Date.parse(f.quote_at_utc),session,now)&&Date.parse(f.observed_at_utc)<=session.open+1800000)){
        fills=opening.actions.map(f=>normalized(f,f.side,f.quantity));
        activity={text:fills.length+" operaciones verificadas en el diario de Debate Alpha",tone:"success"};
      }else if(context.debate&&doc&&context.debate.last_session===doc.previous_session)
        activity.sub=fmtCount(context.debate.positions)+" posiciones al cierre anterior · "+
          fmtCount(context.debate.pending_orders)+" objetivos en el diario";
    }else if(entry.group==="ML semanal · legado")
      activity={text:"ML legado · sin control intradía",tone:"waiting",
        sub:"Sin flujo diario en el calendario"};
    // Preflight discards are signals, never rejected opening fills.
    if(doc&&Array.isArray(track?.cash_decisions)){
      const discarded=track.cash_decisions.filter(r=>r.stage==="preflight"&&r.date===doc.previous_session);
      if(discarded.length)activity={...activity,sub:[activity.sub,discarded.length+" señales descartadas antes de ordenar"].filter(Boolean).join(" · ")};
    }
    if(id==="IL-R003"){
      const rec=context.cycle;
      activity={text:rec.activity,tone:"waiting",sub:"Control "+rec.check.at.slice(0,10)+" · "+rec.check.quotes+"/8 cotizaciones"};
      fills=rec.trades.filter(t=>validTime(Date.parse(t.at),session,now)).map(t=>normalized(
        {observed_at_utc:t.at,ticker:t.id,price:t.price_usd,fee:t.cost_usd},t.units>0?"buy":"sell",Math.abs(t.units)));
    }
    const last=id==="IL-R003"?context.cycle.last_session:isGS?book?.last_session:isDebate?context.debate?.last_session:track?.session;
    const mark=last===session.date?"Cierre de hoy registrado"+(track?.status==="paused"?" · entradas pausadas":""):
      typeof last==="string"&&datePattern.test(last)?"Últ. cierre "+last.slice(8,10)+"/"+last.slice(5,7):"Cierre no acreditado";
    const flow=id==="IL-R003"?"Control diario · decisión mensual":!related.length?"Sin flujo poscierre previsto":
      related.map(l=>(l.slots.length>1||isGS?"Motor compartido: ":"")+
        labelFor(l.workflow)+" · "+statuses[l.status]).join(" / ");
    const control=doc&&(lane||gsLane||isDebate&&doc.debate)&&
      validTime(Date.parse(doc.checked_at_utc),session,now)?Date.parse(doc.checked_at_utc):null;
    // The verified signal feed contains executions for its own dated session,
    // but does not attest an intraday timestamp or quantity. Never plot these
    // date-only journal records as timed markers or add them to clock fills.
    const sessionJournal=!isGS&&!isDebate&&track?.session===session.date&&Array.isArray(track.executions)?track.executions:null;
    const contingencySales=(sessionJournal||[]).filter(f=>f.action==="sell"&&
      f.contingency?.policy==="weekly_exit_contingency_v1"&&f.contingency.scheduled_session===session.date&&
      Number.isFinite(Date.parse(f.contingency.recorded_at_utc))&&Date.parse(f.contingency.recorded_at_utc)<=now);
    const datedJournal=sessionJournal?
      sessionJournal.filter(f=>!f.contingency&&["buy","sell"].includes(f.action)&&typeof f.ticker==="string")
        .map(f=>({time:null,ticker:f.ticker,side:f.action,price:f.price,quantity:null,fee:null})):null;
    if(contingencySales.length&&track.status==="recorded")
      activity={text:"Cierre contabilizado · contingencia",tone:"unknown",
        sub:contingencySales.length+" ventas OHLC no observadas"};
    // Incidents are explicitly recorded rejections, not an inference from
    // planned orders minus fills. Their date can be newer than the NAV mark.
    const incidents=Array.isArray(track?.order_incidents)?track.order_incidents.filter(o=>
      o.date===session.date&&validTime(Date.parse(o.recorded_at_utc),session,now)):[];
    // A partially executed weekly basket has explicit, symbol-level evidence.
    // Avoid counting the same exception again when the closing feed arrives.
    const isolation=lane?.opening_quote_isolation;
    if(/^IL-(019|02[0-7])$/.test(id)&&isolation?.scope==="paper_forward_open_only"&&
       Array.isArray(isolation.unfilled_tickers)&&validTime(Date.parse(isolation.checked_at_utc),session,now)){
      for(const ticker of isolation.unfilled_tickers){
        if(!lane.orders?.some(o=>o.ticker===ticker&&o.action==="buy")||
           fills.some(f=>f.ticker===ticker)||incidents.some(o=>o.ticker===ticker))continue;
        incidents.push({ticker,side:"buy",reason:"unavailable_observed_quote",recorded_at_utc:isolation.checked_at_utc,
          retry:lane.native_marker?.retry_tickers?.includes(ticker)&&now<=session.open+1800000});
      }
    }
    if(id==="IL-044"&&lane?.status==="native_forward_settled"&&lane.session_fill_reconciled&&
       Array.isArray(lane.native_markers)&&Array.isArray(lane.orders)){
      const opening=lane.native_markers.find(m=>m?.mode==="open"&&m.key==="IL-044:"+session.date+":open:all:genetic_forward_v1");
      const at=Date.parse(opening?.recorded_at_utc);
      if(validTime(at,session,now)&&at<=session.open+1800000&&at<=Date.parse(doc.checked_at_utc)){
        // Earlier receipts carry the reason in the native journal only.
        // Join that projection to the exact same plan and opening.
        const archived=Array.isArray(track?.genetic_open_rejections)&&track.genetic_open_rejections.find(r=>
          r?.session===session.date&&r.recorded_at_utc===opening.recorded_at_utc&&
          r.lock_sha256===doc.lock_sha256&&/^[a-f0-9]{64}$/.test(r.lock_sha256)&&
          r.source_commit===doc.source_commit&&/^[a-f0-9]{40}$/.test(r.source_commit));
        const rejected=opening.below_minimum_tickers??archived?.below_minimum_tickers;
        if(Array.isArray(rejected)&&rejected.length<=lane.orders.length){
          for(const ticker of new Set(rejected)){
            if(typeof ticker!=="string"||!/^[A-Z0-9.-]{1,14}$/.test(ticker)||
               !lane.orders.some(o=>o.ticker===ticker&&o.action==="buy"&&o.target_session===session.date)||
               fills.some(f=>f.ticker===ticker)||incidents.some(o=>o.ticker===ticker))continue;
            incidents.push({ticker,side:"buy",reason:"genetic_minimum",recorded_at_utc:opening.recorded_at_utc});
          }
        }
      }
    }
    const block=doc?.engine_blocks?.[id];
    if(block){
      const causes={preflight_failed:"Falló una prueba de seguridad antes de operar.",
        plan_failed:"No se pudo validar el plan de esta cartera.",
        source_failed:"Faltan datos de mercado verificados para esta cartera.",
        settlement_failed:"No se pudo verificar la operación. Se conservan las operaciones anteriores."};
      activity={state:"Bloqueada",tone:"failure",text:causes[block]||"Control de seguridad pendiente.",
        sub:"Esta cartera queda en pausa durante la sesión."};
    }
    const confirmedCount=lane?.status==="native_forward_settled"&&nonnegative(lane.fills_count)?lane.fills_count:
      isGS&&openingSettled(gsLane)&&nonnegative(gsLane.fills)?gsLane.fills:isDebate&&fills.length?fills.length:null;
    return {...entry,activity,planned,fills,related,control,mark,flow,marked:last===session.date,
      datedJournal,confirmedCount,incidents,contingencySales,currency:isGS?context.gs?.currency:isDebate||id==="IL-R003"?"USD":track?.currency};
  });
}

const operationNumber=(value,digits=2)=>Number.isFinite(value)&&value>=0?
  new Intl.NumberFormat("es-ES",{minimumFractionDigits:0,maximumFractionDigits:digits}).format(value):"N/D";
const incidentReasons={
  genetic_minimum:"Importe inferior al mínimo",
  insufficient_cash:"Efectivo insuficiente",
  below_minimum_notional:"Importe inferior al mínimo",
  unavailable_observed_quote:"Sin cotización válida de apertura"
};
function incidentSummary(incidents){
  const count=incidents.length;
  if(incidents.every(o=>o.retry))return count+(count===1?" orden pendiente de precio":" órdenes pendientes de precio");
  const reasons=new Set(incidents.map(o=>o.reason));
  return count+" "+(count===1?"orden no ejecutada":"órdenes no ejecutadas")+" · "+
    (reasons.size===1?(incidentReasons[incidents[0].reason]||"Motivo registrado").toLowerCase():"varios motivos");
}
// Classify by signal/selection cadence, not by daily mark-to-market or
// workflow execution frequency. Passive references follow their own cohort.
const sessionFrequencies=[["daily","Diarios"],["weekly","Semanales"],["other","Otros"]];
export function sessionFrequency(id){
  if(gsIds.includes(id))return "daily";
  if(id==="IL-R002")return "weekly"; // Debate Alpha: weekly rebalance, daily valuation.
  if(!/^IL-\d{3}$/.test(id))return "other";
  const n=Number(id.slice(3));
  if((n>=10&&n<=18)||[42,43,44,57].includes(n))return "daily";
  if((n>=19&&n<=36)||[37,40,41,68].includes(n))return "weekly";
  return "other"; // Monthly Capital Cycle/Buy The Dip and unclassified cadences.
}
const compactFrequency={daily:"Diario",weekly:"Semanal",other:"Otros"};
const workflowStates={
 waiting:["Pendiente","waiting"],queued:["En cola","running"],running:["En proceso","running"],
 success:["Completado","success"],failure:["Error","failure"],unknown:["Sin confirmar","unknown"]
};
function portfolioState(row,lane,gsLane){
 if(row.activity.state==="Bloqueada")return ["Bloqueada","failure"];
 if(gsLane?.status==="opening_window_missed")return ["Sin ejecutar","failure"];
 if(row.incidents.length&&row.incidents.every(o=>o.reason==="genetic_minimum"))
  return [row.fills.length?"Ejecución parcial":"Sin ejecutar","neutral"];
 if(row.incidents.length)return row.incidents.every(o=>o.retry)?["En espera","waiting"]:["Con incidencias","failure"];
 if(row.activity.state&&!row.fills.length&&!row.datedJournal?.length&&!row.contingencySales.length)
  return [row.activity.state,row.activity.tone];
 if(lane?.status==="source_stale_or_unavailable"||lane?.status==="opening_window_missed")return ["Error","failure"];
 if(row.confirmedCount>0||row.fills.length||row.datedJournal?.length)return ["Ejecutado","success"];
 if(row.contingencySales.length)return ["Contingencia OHLC","unknown"];
 if(row.marked)return ["Cierre registrado","success"];
 if(row.confirmedCount===0)return ["Procesado · sin órdenes","neutral"];
 if(lane?.status==="active_no_orders")return ["Sin órdenes","neutral"];
 if(["partial_data","prices_observed_not_settled"].includes(lane?.status)||gsLane?.status==="awaiting_fresh_quotes")
  return ["En proceso","running"];
 if(row.planned.length||["before_open","exit_only_waiting_preclose"].includes(lane?.status))return ["Pendiente","waiting"];
 if(!lane&&!gsLane&&!row.related.length)return ["Sin programación","neutral"];
 return ["Sin confirmar","unknown"];
}
// Read-only realized returns. The existing FIFO lot builder accounts for
// splits, partial exits and documented commissions. Match a sale uniquely
// before assigning its allocated cost and realized P/L to a session record.
const saleNear=(a,b)=>Number.isFinite(a)&&Number.isFinite(b)&&Math.abs(a-b)<=Math.max(1e-6,Math.abs(b)*1e-8);
const saleMissing=()=>null;
function fifoSaleReader(track,date){
 if(!track||!Array.isArray(track.sessions))return saleMissing;
 const history=track.sessions.filter(s=>s.date<=date);
 const sales=(history.find(s=>s.date===date)?.actions||[]).filter(a=>a.side==="sell");
 if(!sales.length)return saleMissing;
 const receipts=buildOperationLots({...track,sessions:history}).flatMap(l=>l.sales
  .filter(s=>s.date===date).map(s=>({...s,ticker:l.ticker})));
 return fill=>{
  const matching=sales.filter(s=>s.ticker===fill.ticker&&saleNear(s.price,fill.price));
  // Identical same-day sale prices cannot be attributed to an individual
  // row unless the source uniquely identifies the complete event.
  if(matching.length!==1)return null;
  const sale=matching[0];
  if(isModelledExit(sale)||!Number.isFinite(sale.quantity)||sale.quantity<=0||
     Number.isFinite(fill.quantity)&&!saleNear(sale.quantity,fill.quantity))return null;
  const parts=receipts.filter(s=>s.ticker===fill.ticker&&saleNear(s.price,sale.price));
  if(!parts.length||parts.some(s=>s.modelled||!Number.isFinite(s.cost)||s.cost<=0||!Number.isFinite(s.pnl)||!Number.isFinite(s.quantity))||
     !saleNear(parts.reduce((n,s)=>n+s.quantity,0),sale.quantity))return null;
  const cost=parts.reduce((n,s)=>n+s.cost,0),pnl=parts.reduce((n,s)=>n+s.pnl,0);
  return {pct:100*pnl/cost,pnl,cost,quantity:sale.quantity,feeComplete:parts.every(s=>s.feeComplete)};
 };
}
function gsSaleReader(book,date){
 if(!Array.isArray(book?.trades)||!book.positions)return saleMissing;
 const balance=new Map(),sessions=new Map(),sales=[],unreconciled=new Set();
 let previous="";
 for(const trade of book.trades){
  const {ticker,shares,price,fee}=trade;
  if(!datePattern.test(trade.date)||trade.date<previous||trade.date>date||
     typeof ticker!=="string"||!Number.isFinite(shares)||shares===0)return saleMissing;
  previous=trade.date;
  const before=balance.get(ticker)||0,after=before+shares;
  balance.set(ticker,after);
  if(!Number.isFinite(price)||price<=0)unreconciled.add(ticker);
  // A short opening is not a realized long sale. On a reversal only the
  // closed long quantity contributes; a buy covering a short is excluded
  // from long-lot cost basis. Allocate its fee proportionally.
  const quantity=longTradeQuantity(before,shares);
  const side=shares>0?"buy":"sell";
  if(side==="sell"&&trade.date===date)
   sales.push({ticker,price,quantity:Math.abs(shares),closed:quantity,observed:trade.execution==="forward_observed_paper"});
  if(quantity<=1e-7)continue;
  if(!sessions.has(trade.date))sessions.set(trade.date,[]);
  sessions.get(trade.date).push({ticker,side,quantity,price,
   fee:Number.isFinite(fee)&&fee>=0?fee*quantity/Math.abs(shares):null,
   price_basis:side==="sell"&&trade.execution!=="forward_observed_paper"?"historical_simulation":"book_fill"});
 }
 for(const ticker of new Set([...balance.keys(),...Object.keys(book.positions)])){
  if(!saleNear(balance.get(ticker)||0,book.positions[ticker]||0))unreconciled.add(ticker);
 }
 const read=fifoSaleReader({sessions:[...sessions].map(([date,actions])=>({date,actions})),prices:{}},date);
 return fill=>{
  if(unreconciled.has(fill.ticker))return null;
  const matching=sales.filter(s=>s.ticker===fill.ticker&&saleNear(s.price,fill.price));
  if(matching.length!==1||!matching[0].observed||!saleNear(matching[0].quantity,fill.quantity))return null;
  const sale=matching[0];
  if(sale.closed<=1e-7)return {notRealized:true};
  const result=read({...fill,quantity:sale.closed});
  return result?{...result,partialClose:sale.closed<sale.quantity-1e-7,gsPaper:true}:null;
 };
}
export function sessionSaleReader(row,session,context={},doc=null){
 if(gsIds.includes(row.id))return gsSaleReader(context.gs?.books?.[row.id],session.date);
 const track=row.id==="IL-R002"?debateHistoryTrack(context.debate,doc):context.audit?.tracks?.[row.id];
 if(!track||!Array.isArray(track.sessions)||row.currency&&track.currency&&row.currency!==track.currency)return saleMissing;
 const sessions=track.sessions.filter(s=>s.date<=session.date);
 const prior=sessions.at(-1)?.date;
 if(prior===session.date)return fifoSaleReader(track,session.date);
 // Pages can lag today's native clock. Append only a complete confirmed
 // current-session fill set to a ledger that reaches the previous session.
 // Never combine a partial current-day audit with a second copy of fills.
 const lane=doc?.slots?.[row.id];
 if(!doc?.previous_session||prior!==doc.previous_session||
    lane?.status!=="native_forward_settled"||!Number.isInteger(row.confirmedCount)||
    row.confirmedCount<=0||row.fills.length!==row.confirmedCount||
    row.fills.some(f=>!["buy","sell"].includes(f.side)||!Number.isFinite(f.time)||
      !Number.isFinite(f.quantity)||f.quantity<=0||!Number.isFinite(f.price)||f.price<=0))return saleMissing;
 const actions=[...row.fills].sort((a,b)=>a.time-b.time).map(f=>({
  ticker:f.ticker,side:f.side,quantity:f.quantity,price:f.price,fee:f.fee,price_basis:"book_fill"
 }));
 return fifoSaleReader({...track,sessions:[...sessions,{date:session.date,actions}]},session.date);
}
function compactSessionTable(session,rows,individual,doc,context={}){
 const cell=v=>escape(v??"—");
 const money=(v,currency,digits=2)=>Number.isFinite(v)&&v>=0?operationNumber(v,digits)+(currency?" "+currency:""):"N/D";
 const time=t=>Number.isFinite(t)?clock(t,session):"N/D";
 const side=s=>({buy:"Compra",sell:"Venta",rebalance:"Rebalanceo"})[s]||"Orden";
 const status=([label,tone])=>'<span class="session-flat-status '+tone+'">'+cell(label)+'</span>';
 const algorithm=(id,name,group,kind)=>'<span class="session-flat-identity" title="'+cell([id,name!==id?name:"",kind==="portfolio"?group:""].filter(Boolean).join(" · "))+'"><strong>'+cell(id)+'</strong>'+(name&&name!==id?' <small>'+cell(name)+'</small>':"")+'</span>';
 const realized=value=>{
  if(value?.notRealized)return '<span title="Apertura o ampliación de corto; no realiza beneficio de una posición larga">—</span>';
  if(!value||!Number.isFinite(value.pct))return '<span title="Coste de adquisición o venta no conciliable con el diario">N/D</span>';
  const pct=(value.pct>0?"+":"")+new Intl.NumberFormat("es-ES",{minimumFractionDigits:2,maximumFractionDigits:2}).format(value.pct)+" %";
  const note="FIFO paper: coste "+operationNumber(value.cost)+"; P/L "+new Intl.NumberFormat("es-ES",{maximumFractionDigits:2}).format(value.pnl)+
   "; unidades cerradas "+operationNumber(value.quantity,6)+(value.feeComplete?"; comisiones incluidas":"; comisiones no completas")+
   (value.partialClose?"; solo tramo de cierre largo":"")+(value.gsPaper?"; base histórica del diario GS paper":"");
  return '<strong class="session-flat-return '+(value.pct>0?"gain":value.pct<0?"loss":"")+'" title="'+cell(note)+'">'+cell(pct)+(value.feeComplete?"":"*")+'</strong>';
 };
 const tr=({attrs="",identity,frequency="—",at="—",type,ticker="—",state,quantity="—",price="—",amount="—",fee="—",detail="",tradeSide="",returnHTML="—",detailLink=""})=>
  '<tr '+attrs+'><td class="session-flat-algorithm">'+identity+'</td><td>'+cell(frequency)+'</td><td>'+cell(at)+'</td><td class="session-flat-record'+(tradeSide?" "+tradeSide:"")+'" title="'+cell(type)+'">'+cell(type)+'</td><td class="session-flat-realized">'+returnHTML+'</td><td class="session-flat-ticker">'+cell(ticker)+'</td><td title="'+cell(state[0])+'">'+status(state)+'</td><td class="session-flat-number">'+cell(quantity)+'</td><td class="session-flat-number">'+cell(price)+'</td><td class="session-flat-number">'+cell(amount)+'</td><td class="session-flat-number">'+cell(fee)+'</td><td class="session-flat-detail"><div><span title="'+detail+'">'+detail+'</span>'+detailLink+'</div></td></tr>';
 const events=[];
 for(const row of individual){
  const lane=doc?.slots?.[row.id],gsLane=doc?.gs_lanes?.[row.id];
  const auditedCurrency=context.audit?.tracks?.[row.id]?.currency;
  const sourceCurrency=row.currency||auditedCurrency||(gsIds.includes(row.id)?context.gs?.currency:null);
  const currency=["USD","EUR"].includes(sourceCurrency)?sourceCurrency:"";
  const saleReturn=sessionSaleReader(row,session,context,doc);
  const freq=compactFrequency[sessionFrequency(row.id)];
  const identity=algorithm(row.id,row.name,row.group,"portfolio");
  const compactId=algorithm(row.id,row.name,null,"record");
  const record=(kind,values)=>tr({attrs:'data-session-record="'+kind+'" data-record-algorithm="'+cell(row.id)+'"',identity:compactId,frequency:freq,...values});
  const journal=row.datedJournal;
  // Same evidence precedence as the individual operation view: never add
  // both a verified intraday fill and its date-only journal representation.
  const useJournal=journal!==null&&journal!==undefined&&journal.length>row.fills.length;
  const trades=useJournal?journal:[...row.fills].sort((a,b)=>a.time-b.time);
  const knownZero=journal?.length===0||row.confirmedCount===0;
  const coverage=row.activity.state&&!trades.length?"":trades.length?(useJournal?"Diario de la sesión · sin hora individual publicada":"Operaciones paper verificadas")+
    " · "+trades.length+(row.confirmedCount!==null&&!useJournal&&trades.length<row.confirmedCount?" de "+row.confirmedCount+" acreditadas (detalle parcial)":""):
    row.confirmedCount>0?"El control acredita "+row.confirmedCount+" operaciones; detalle individual no verificado.":
    row.contingencySales.length?"No hay fills contemporáneos individuales acreditados.":
    knownZero?"No hay compras ni ventas registradas.":"Sin operaciones individuales acreditadas. No equivale a cero operaciones.";
  const detail=[row.activity.text,row.activity.sub,row.incidents.length?incidentSummary(row.incidents):"",coverage,row.mark,row.flow].filter(Boolean).map(cell).join(" · ");
  events.push(tr({attrs:'data-session-algorithm="'+cell(row.id)+'" data-session-record="portfolio"',identity,frequency:freq,at:row.control!==null?time(row.control):"—",type:"Control",state:portfolioState(row,lane,gsLane),detail}));
  // Show unsettled individual plans as plans, not purchases/sales. A settled
  // plan remains represented by the control summary and the actual fills.
  if(lane&&lane.status!=="native_forward_settled"&&Array.isArray(lane.orders)){
   for(const o of lane.orders){
    if(o.target_session!==session.date||Date.parse(o.scheduled_at_utc)!==session.open||
       !["buy","sell","rebalance"].includes(o.action)||typeof o.ticker!=="string")continue;
    const observed=Number.isFinite(o.observed_price)&&Number.isFinite(Date.parse(o.observed_at_utc));
    const failed=lane.status==="opening_window_missed"||lane.status==="source_stale_or_unavailable";
    events.push(record("plan",{at:time(session.open),type:"Orden prevista · "+side(o.action),ticker:o.ticker,
     state:failed?["No ejecutado","failure"]:observed?["Precio observado","running"]:["Pendiente","waiting"],
     price:observed?money(o.observed_price,currency,4):"—",
     detail:cell("Plan de apertura; no acredita ejecución"+(observed?" · Cotización observada "+time(Date.parse(o.observed_at_utc)):""))}));
   }
  }
  for(const f of trades)events.push(record("fill",{at:time(f.time),type:side(f.side),ticker:f.ticker,
   state:["Ejecutado","success"],tradeSide:f.side,returnHTML:f.side==="sell"?realized(saleReturn(f)):"—",quantity:operationNumber(f.quantity,6),price:money(f.price,currency,4),
   amount:money(Number.isFinite(f.quantity)&&Number.isFinite(f.price)?f.quantity*f.price:null,currency),
   fee:money(f.fee,currency),detail:cell(useJournal?"Diario de la sesión · sin hora individual publicada":"Operación paper verificada")}));
  for(const f of row.contingencySales)events.push(record("contingency",{at:time(Date.parse(f.contingency.recorded_at_utc)),type:"Venta de contingencia",ticker:f.ticker,
   state:["Contingencia OHLC","unknown"],tradeSide:"sell",returnHTML:realized(null),quantity:operationNumber(f.quantity,6),price:money(f.price,currency,4),fee:money(f.fee,currency),
   amount:money(Number.isFinite(f.quantity)&&Number.isFinite(f.price)?f.quantity*f.price:null,currency),
   detail:cell("Sesión prevista "+f.contingency.scheduled_session+" · Cierre RAW "+money(f.contingency.raw_close,currency,4)+" · incluido en NAV paper; no es un fill contemporáneo")}));
  for(const o of row.incidents){
   if(o.reason==="genetic_minimum"){
    events.push(record("incident",{at:time(Date.parse(o.recorded_at_utc)),type:"Orden no ejecutada · Compra",ticker:o.ticker,
     state:["Sin ejecutar","neutral"],detail:cell("El importe de la compra quedó por debajo del mínimo que exige el algoritmo.")}));
    continue;
   }
   if(o.reason==="unavailable_observed_quote"){
    events.push(record("incident",{at:time(Date.parse(o.recorded_at_utc)),type:o.retry?"Compra pendiente":"Orden no ejecutada · "+side(o.side),ticker:o.ticker,
     state:o.retry?["En espera","waiting"]:["Sin ejecutar","failure"],
     detail:cell(incidentReasons[o.reason]+(o.retry?". Se volverá a consultar durante la apertura.":"."))}));
    continue;
   }
   const deficit=o.reason==="insufficient_cash"&&Number.isFinite(o.required_cash)&&Number.isFinite(o.available_cash)?Math.max(0,o.required_cash-o.available_cash):null;
   events.push(record("incident",{at:time(Date.parse(o.recorded_at_utc)),type:"Orden rechazada · "+side(o.side),ticker:o.ticker,
    state:["Error","failure"],detail:cell((incidentReasons[o.reason]||"Motivo no disponible")+" · Requerido: "+money(o.required_cash,currency)+" · Disponible: "+money(o.available_cash,currency)+
      (deficit!==null?" · Déficit: "+money(deficit,currency):"")+
      (o.reason==="below_minimum_notional"&&Number.isFinite(o.minimum_notional)?" · Mínimo: "+money(o.minimum_notional,currency):""))}));
  }
 }
 // One row per shared workflow attempt (or pending workflow if no attempt).
 // Retried failures remain visible; neither a successful capture nor a
 // successful shared workflow is represented as an individual fill.
 for(const row of rows){
  const name=labelFor(row.workflow),scheduled=row.due.map(t=>time(t)).join(" / ");
  const identity='<span class="session-flat-identity" title="'+cell(name+' · Motor compartido · no es algoritmo')+'"><strong>'+cell(name)+'</strong></span>';
  const items=row.observed.length?row.observed:[{time:row.due[0],status:row.status,url:null}];
  for(const item of items){
   const detail=cell("Motor compartido · no es algoritmo · Previsto: "+scheduled+(row.slots.length?" · "+row.slots.length+" carteras asociadas":""));
   const detailLink=item.url?' <a href="'+cell(item.url)+'" target="_blank" rel="noopener noreferrer">Registro</a>':"";
   events.push(tr({attrs:'data-session-record="workflow"',identity,at:time(item.time),type:row.observed.length?"Motor · intento":"Motor · previsto",state:workflowStates[item.status]||workflowStates.unknown,detail,detailLink}));
  }
 }
 return '<div class="session-flat-scroll"><table class="session-flat-table" aria-label="Registro general de la sesión de hoy"><thead><tr>'+
  ["Algoritmo / motor","Frec.","Hora (Madrid)","Registro","Rent. realizada","Activo","Estado","Cantidad","Precio","Importe bruto","Comisión","Detalle / evidencia"].map(h=>'<th scope="col">'+cell(h)+'</th>').join("")+
  '</tr></thead><tbody>'+events.join("")+'</tbody></table></div>';
}

export function renderLiveSession(session, live, now = Date.now(), loadingPlan = false, competingStrategies = null, context = {}) {
  const date = longDate.format(new Date(session.date + "T12:00:00Z"));
  const phase = {before: "Antes de la apertura", open: "Mercado abierto",
    after: "Mercado cerrado", closed: "Sin sesión bursátil", unavailable: "Calendario pendiente"};
  const button = '<button type="button" class="smallbtn" data-action="live-session-refresh">Actualizar</button>';
  const header = '<div class="session-live-heading"><div><h3>' + escape(date) +
    '</h3><p>' + phase[session.phase] + ' · Mercado de Nueva York</p></div>' + button + '</div>';
  if (session.phase === "unavailable") {
    return header + '<p role="status" class="session-live-note">' +
      (loadingPlan ? "Cargando el calendario oficial de la sesión…" : "No hay un calendario publicado que cubra esta fecha.") + '</p>';
  }
  if (session.phase === "closed") {
    return header + '<p class="session-live-note">' + (session.next ?
      'Próxima apertura: ' + escape(new Intl.DateTimeFormat("es-ES", {timeZone:"Europe/Madrid",
        dateStyle:"long", timeStyle:"short"}).format(new Date(session.next))) + ' (Madrid).' : "La próxima apertura se publicará con el calendario.") + '</p>';
  }
  const latest = live?.date === session.date ? live : null;
  const attempts = latest?.attempts ?? [];
  const verified = latest?.status === "ok" && !latest.partial;
  const rows = [...session.lanes].sort((a, b) => a.workflow === CAPTURE ? -1 :
    b.workflow === CAPTURE ? 1 : Date.parse(a.due[0]) - Date.parse(b.due[0])).map(lane => {
    const observed = attempts.filter(attempt => attempt.workflow === lane.workflow);
    const due = lane.due.map(Date.parse);
    return {...lane, observed, due, status: laneStatus(observed, due, now, verified)};
  });
  const statusText = latest?.status === "error" ? (latest.checked ?
    "GitHub no responde. Última lectura a las " + madrid.format(latest.checked) + " (Madrid)." : "GitHub no responde. El horario previsto sigue disponible.") :
    latest?.partial ? "Lectura parcial de GitHub Actions." :
    latest?.checked ? "Última consulta " + madrid.format(latest.checked) + " (Madrid)." : "Consultando GitHub Actions…";
  const individual=buildIndividualTimelineRows(session,rows,context,now);
  const clockDoc=goodClock(session,context.clock,now)?context.clock:null;
  const clockAge=clockDoc?Math.floor((now-Date.parse(clockDoc.checked_at_utc))/60000):null;
  const clockText=clockDoc?
    "Control operativo: "+madrid.format(Date.parse(clockDoc.checked_at_utc))+" (Madrid)"+
      (context.clockError?" · última copia; fallo de consulta":session.phase==="open"&&clockAge>=30?" · retrasado":""):
    context.clockError?"No se pudo consultar el reloj operativo":"Sin control operativo publicado para esta sesión";
  return header+
    '<p class="session-live-freshness" role="status">'+escape(statusText)+' '+escape(clockText)+
    ' · Apertura '+clock(session.open,session)+' · Cierre '+clock(session.close,session)+
    ' · Reloj cada 30 s; motores cada 3 min. (+1) día siguiente.</p>'+
    compactSessionTable(session,rows,individual,clockDoc,context)+
    '<p class="session-live-note">Control, órdenes previstas y motores no son operaciones individuales. Solo las compras y ventas paper acreditadas se muestran como ejecutadas; las contingencias OHLC y los rechazos se distinguen. Rentabilidad realizada por venta = P/L FIFO / coste de las unidades cerradas (paper); * comisiones no completas. N/D significa que el dato no está acreditado. — no aplica. Pasa el cursor por los campos truncados para ver el detalle.</p>';
}
