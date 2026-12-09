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
    n(fills(l)),operationalLabel(l.status)]);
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
const gsSettled=l=>["settled_native_paper","already_settled"].includes(l?.status);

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
  if(count!==null)return {text:count>0?count+" operaciones paper":"Plan procesado · 0 operaciones",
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
  return [...catalogue.values()].sort((a,b)=>{
    const rank=id=>id.startsWith("GS-")?1:id==="IL-R002"?2:0;
    return rank(a.id)-rank(b.id)||a.id.localeCompare(b.id);
  }).map(entry=>{
    const id=entry.id,isGS=gsIds.includes(id),isDebate=id==="IL-R002";
    const related=lanes.filter(l=>l.slots.includes(id)||
      isGS&&l.workflow==="gs_quant_paper.yml"||isDebate&&l.workflow==="multi_agent_paper.yml");
    const lane=doc?.slots?.[id],gsLane=doc?.gs_lanes?.[id],book=gs[id],track=tracks[id];
    let activity=portfolioActivity(lane), planned=[],fills=[];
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
      if((gsLane&&["before_open","awaiting_fresh_quotes","settled_native_paper","already_settled"].includes(gsLane.status))||
         book?.pending?.target_session===session.date)
        planned.push({time:session.open,label:"Plan de apertura GS"});
      if(gsSettled(gsLane)){
        activity={text:fmtCount(gsLane.fills)+" operaciones paper · rebalanceo procesado",tone:gsLane.fills>0?"success":"unknown"};
        const marker=book?.forward_executions?.[session.date];
        if(marker&&marker.lock_sha256===doc.lock_sha256&&marker.fills_count===gsLane.fills&&
            /^[a-f0-9]{64}$/.test(marker.signal_sha256||"")&&Array.isArray(book.trades)){
          const dated=book.trades.filter(f=>f.date===session.date&&f.execution==="forward_observed_paper"&&
            f.lock_sha256===marker.lock_sha256&&f.signal_sha256===marker.signal_sha256&&
            validTime(Date.parse(f.observed_at_utc),session,now)&&Number.isFinite(f.shares)&&f.shares!==0);
          if(dated.length===marker.fills_count)fills=dated.map(f=>normalized(f,f.shares>0?"buy":"sell",Math.abs(f.shares)));
        }
      }else if(gsLane)activity={text:gsLane.status==="awaiting_fresh_quotes"?"Esperando cotizaciones":
        gsLane.status==="before_open"?"Apertura GS pendiente":operationalLabel(gsLane.status),
        tone:gsLane.status==="before_open"?"waiting":"unknown",
        sub:Array.isArray(gsLane.missing)?gsLane.missing.join(", "):""};
    }else if(isDebate){
      const report=doc?.debate;
      activity=report?{text:"Control: "+operationalLabel(report.status),tone:"unknown"}:
        {text:"Sin liquidación individual acreditada hoy",tone:"unknown"};
      if(context.debate&&doc&&context.debate.last_session===doc.previous_session)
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
    const last=isGS?book?.last_session:isDebate?context.debate?.last_session:track?.session;
    const mark=last===session.date?"Cierre de hoy registrado"+(track?.status==="paused"?" · entradas pausadas":""):
      typeof last==="string"&&datePattern.test(last)?"Últ. cierre "+last.slice(8,10)+"/"+last.slice(5,7):"Cierre no acreditado";
    const flow=!related.length?"Sin flujo poscierre previsto":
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
    const confirmedCount=lane?.status==="native_forward_settled"&&nonnegative(lane.fills_count)?lane.fills_count:
      isGS&&gsSettled(gsLane)&&nonnegative(gsLane.fills)?gsLane.fills:null;
    return {...entry,activity,planned,fills,related,control,mark,flow,marked:last===session.date,
      datedJournal,confirmedCount,incidents,contingencySales,currency:isGS?context.gs?.currency:track?.currency};
  });
}

const operationNumber=(value,digits=2)=>Number.isFinite(value)&&value>=0?
  new Intl.NumberFormat("es-ES",{minimumFractionDigits:0,maximumFractionDigits:digits}).format(value):"N/D";
const incidentReasons={
  insufficient_cash:"Efectivo insuficiente",
  below_minimum_notional:"Importe inferior al mínimo",
  unavailable_observed_quote:"Sin cotización válida de apertura"
};
function incidentSummary(incidents){
  const count=incidents.length;
  const reasons=new Set(incidents.map(o=>o.reason));
  return count+" "+(count===1?"orden no ejecutada":"órdenes no ejecutadas")+" · "+
    (reasons.size===1?(incidentReasons[incidents[0].reason]||"Motivo registrado").toLowerCase():"varios motivos");
}
function renderSessionIncidents(row,session,currency){
  if(!row.incidents?.length)return "";
  return '<div class="session-incidents"><strong>Incidencias de apertura · '+row.incidents.length+
    '</strong><p class="session-live-note">Órdenes rechazadas por el motor; no son operaciones realizadas.</p>'+
    '<table class="session-trade-table"><thead><tr>'+
    ["Hora de registro (Madrid)","Ticker","Orden","Motivo","Capital requerido ("+currency+")",
      "Efectivo disponible ("+currency+")","Déficit ("+currency+")"].map(h=>'<th scope="col">'+escape(h)+'</th>').join("")+
    '</tr></thead><tbody>'+row.incidents.map(o=>{
      const deficit=o.reason==="insufficient_cash"&&Number.isFinite(o.required_cash)&&Number.isFinite(o.available_cash)?
        Math.max(0,o.required_cash-o.available_cash):null;
      return '<tr><td>'+escape(clock(Date.parse(o.recorded_at_utc),session))+
        '</td><th scope="row">'+escape(o.ticker)+'</th><td>'+escape(o.side==="buy"?"Compra":"Venta")+
        '</td><td><strong class="session-incident-reason">'+escape(incidentReasons[o.reason]||"Motivo no disponible")+
        '</strong>'+(o.reason==="below_minimum_notional"&&Number.isFinite(o.minimum_notional)?
          '<small> Mínimo: '+operationNumber(o.minimum_notional)+' '+escape(currency)+'</small>':"")+
        '</td><td>'+operationNumber(o.required_cash)+'</td><td>'+operationNumber(o.available_cash)+'</td><td>'+
        operationNumber(deficit)+'</td></tr>';
    }).join("")+'</tbody></table></div>';
}
function renderSessionContingencies(row,currency){
  if(!row.contingencySales?.length)return "";
  const time=new Intl.DateTimeFormat("es-ES",{timeZone:"Europe/Madrid",dateStyle:"short",timeStyle:"short"});
  return '<div class="session-incidents"><strong>Ventas de contingencia · '+row.contingencySales.length+
    '</strong><p class="session-live-note">Cierre OHLC de la sesión prevista, registrado después de la ventana operativa. Incluido en NAV paper; no es un fill contemporáneo.</p>'+
    '<table class="session-trade-table"><thead><tr>'+
    ["Ticker","Sesión prevista","Registro (Madrid)","Cantidad","Cierre RAW ("+currency+")","Precio paper ("+currency+")","Comisión ("+currency+")"]
      .map(h=>'<th scope="col">'+escape(h)+'</th>').join("")+'</tr></thead><tbody>'+
    row.contingencySales.map(f=>'<tr><th scope="row">'+escape(f.ticker)+'</th><td>'+escape(f.contingency.scheduled_session)+
      '</td><td>'+escape(time.format(new Date(f.contingency.recorded_at_utc)))+'</td><td>'+operationNumber(f.quantity,6)+
      '</td><td>'+operationNumber(f.contingency.raw_close,4)+'</td><td>'+operationNumber(f.price,4)+
      '</td><td>'+operationNumber(f.fee)+'</td></tr>').join("")+'</tbody></table></div>';
}
function renderSessionTrades(row,session){
  const journal=row.datedJournal;
  // Prefer dated, individually reconciled fills. If the end-of-session journal
  // has wider coverage, show that source separately, never add both counts.
  const useJournal=journal!==null&&journal!==undefined&&journal.length>row.fills.length;
  const trades=useJournal?journal:[...row.fills].sort((a,b)=>a.time-b.time);
  const knownZero=journal?.length===0||row.confirmedCount===0;
  const currency=["USD","EUR"].includes(row.currency)?row.currency:"moneda N/D";
  const source=useJournal?"Diario de la sesión · sin hora individual publicada":"Control operativo · operaciones paper verificadas";
  const title='<div class="session-trade-content"><strong>Operaciones de esta sesión · '+escape(row.id)+'</strong>';
  if(!trades.length)return title+'<p class="session-live-note">'+
    (row.confirmedCount>0?"El control acredita "+row.confirmedCount+" operaciones, pero su detalle individual todavía no está verificado.":
      row.contingencySales?.length?"No hay fills contemporáneos individuales acreditados; las ventas de contingencia figuran abajo.":
      knownZero?"No hay compras ni ventas registradas en la fuente disponible para esta sesión.":
      "Sin operaciones individuales acreditadas para esta sesión en las fuentes disponibles. No equivale a cero operaciones.")+
    '</p>'+renderSessionContingencies(row,currency)+renderSessionIncidents(row,session,currency)+'</div>';
  const partial=!useJournal&&row.confirmedCount!==null&&trades.length<row.confirmedCount;
  return title+'<p class="session-live-note">'+escape(source)+' · '+trades.length+' operaciones'+
    (partial?' de '+row.confirmedCount+' acreditadas (detalle parcial)':'')+
    (useJournal&&row.fills.length?' · El diario tiene mayor cobertura; no se suma al control intradía.':'')+
    '</p><table class="session-trade-table"><thead><tr>'+
    ["Hora observada (Madrid)","Ticker","Operación","Cantidad","Precio ("+currency+")","Importe bruto ("+currency+")","Comisión ("+currency+")"]
      .map(h=>'<th scope="col">'+escape(h)+'</th>').join("")+'</tr></thead><tbody>'+
    trades.map(f=>'<tr><td>'+escape(Number.isFinite(f.time)?clock(f.time,session):"N/D")+
      '</td><th scope="row">'+escape(f.ticker)+'</th><td><strong class="audit-'+escape(f.side)+'">'+
      (f.side==="buy"?"Compra":"Venta")+'</strong></td><td>'+operationNumber(f.quantity,6)+'</td><td>'+
      operationNumber(f.price,4)+'</td><td>'+operationNumber(Number.isFinite(f.quantity)&&Number.isFinite(f.price)?f.quantity*f.price:null)+
      '</td><td>'+operationNumber(f.fee)+'</td></tr>').join("")+'</tbody></table>'+renderSessionContingencies(row,currency)+renderSessionIncidents(row,session,currency)+'</div>';
}

// Classify by signal/selection cadence, not by daily mark-to-market or
// workflow execution frequency. Passive references follow their own cohort.
const sessionFrequencies=[["daily","Diarios"],["weekly","Semanales"],["other","Otros"]];
export function sessionFrequency(id){
  if(gsIds.includes(id))return "daily";
  if(id==="IL-R002")return "weekly"; // Debate Alpha: weekly rebalance, daily valuation.
  if(!/^IL-\d{3}$/.test(id))return "other";
  const n=Number(id.slice(3));
  if((n>=10&&n<=18)||[42,43,44].includes(n))return "daily";
  if((n>=19&&n<=36)||[37,40,41].includes(n))return "weekly";
  return "other"; // Monthly Capital Cycle/Buy The Dip and unclassified cadences.
}
function sessionFrequencyTabs(rows,selected){
  const counts={daily:0,weekly:0,other:0};
  for(const row of rows)counts[sessionFrequency(row.id)]++;
  return '<div class="terminal-mode session-frequency-tabs" role="group" aria-label="Frecuencia de selección de los algoritmos">'+
    sessionFrequencies.map(([key,label])=>'<button type="button" class="outline-btn" data-action="session-frequency" data-value="'+key+
      '" aria-pressed="'+(selected===key)+'" aria-controls="session-frequency-rows">'+label+' <span class="session-frequency-count">'+counts[key]+'</span></button>').join("")+
    '</div>';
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
   const end = Math.max(session.close, ...rows.flatMap(row => row.due), ...attempts.map(a => a.time));
  const position = time => Math.max(0, Math.min(100, 100 * (time - session.open) / (end - session.open)));
  const style = time => "left:" + position(time).toFixed(2) + "%";
  const statusText = latest?.status === "error" ? (latest.checked ?
    "GitHub no responde. Última lectura a las " + madrid.format(latest.checked) + " (Madrid)." : "GitHub no responde. El horario previsto sigue disponible.") :
    latest?.partial ? "Lectura parcial de GitHub Actions." :
    latest?.checked ? "Última consulta " + madrid.format(latest.checked) + " (Madrid)." : "Consultando GitHub Actions…";
  const marketWidth = position(session.close).toFixed(2);
  const nowMarker = now >= session.open && now <= end ? '<i class="session-live-now" style="' + style(now) + '" aria-hidden="true"></i>' : "";
  const individual=buildIndividualTimelineRows(session,rows,context,now);
  const selectedFrequency=sessionFrequencies.some(([key])=>key===context.frequency)?context.frequency:"daily";
  const marker=(time,kind,label,url=null)=> {
    if(!Number.isFinite(time))return "";
    const title=escape(label+" · "+clock(time,session));
    const attrs=' class="session-live-marker '+kind+'" style="'+style(time)+'" title="'+title+'" aria-label="'+title+'"';
    return url?'<a'+attrs+' href="'+escape(url)+'" target="_blank" rel="noopener noreferrer"></a>':
      '<i'+attrs+' role="img"></i>';
  };
  const sharedMarks=lane=>lane.due.map(t=>marker(t,"planned","Horario del motor: "+labelFor(lane.workflow))).join("")+
    lane.observed.map(a=>marker(a.time,"shared-"+a.status,"Motor: "+labelFor(lane.workflow)+" · "+statuses[a.status],a.url)).join("");
  const chartRows=individual.map(row=>{
    // Multiple fills in the same minute are one readable marker, not a single trade.
    const buckets=new Map();
    for(const fill of row.fills){
      const key=Math.floor(fill.time/60000);
      if(!buckets.has(key))buckets.set(key,{time:fill.time,labels:[]});
      buckets.get(key).labels.push(fill.label);
    }
    const trades=[...buckets.values()].map(b=>marker(b.time,"trade",
      b.labels.length+" operaciones paper: "+b.labels.join(", "))).join("");
    const name=row.name===row.id||row.name?.startsWith(row.id+" ")?row.name:row.id+" · "+row.name;
    const frequency=sessionFrequency(row.id);
    return '<details class="session-individual-lane session-trade-disclosure" data-session-detail="'+escape(session.date+":"+row.id)+'" data-session-algorithm="'+escape(row.id)+'" data-session-frequency="'+frequency+'"'+(frequency===selectedFrequency?"":" hidden")+'>'+
      '<summary class="session-live-lane session-row-toggle" aria-label="'+escape("Ver operaciones de hoy de "+name)+'">'+
      '<span class="session-live-lane-name"><strong>'+escape(name)+'</strong><small>'+escape(row.group||"")+'</small></span>'+
      '<span class="session-live-track" style="--market-width:'+marketWidth+'%">'+nowMarker+
      row.planned.map(p=>marker(p.time,"planned",p.label)).join("")+
      row.related.map(sharedMarks).join("")+
      (row.control!==null&&!trades?marker(row.control,"control","Control del reloj publicado; no acredita una operación"):"")+trades+'</span>'+
      '<span class="session-live-status '+row.activity.tone+'">'+escape(row.activity.text)+
      (row.activity.sub?'<small>'+escape(row.activity.sub)+'</small>':"")+
      (row.incidents.length?'<small class="session-order-incident">'+escape(incidentSummary(row.incidents))+'</small>':"")+
      '<small class="session-book-mark'+(row.marked?' recorded':'')+'">'+escape(row.mark)+'</small>'+
      '<small class="session-flow-note">'+escape(row.flow)+'</small></span></summary>'+renderSessionTrades(row,session)+'</details>';
  }).join("");
  const sharedCapture=rows.filter(r=>r.workflow===CAPTURE).map(row=>
    '<div class="session-live-lane session-source-lane"><div class="session-live-lane-name"><strong>Captura de mercado</strong><small>Infraestructura común · no es algoritmo</small></div>'+
    '<div class="session-live-track" style="--market-width:'+marketWidth+'%">'+nowMarker+sharedMarks(row)+'</div>'+
    '<span class="session-live-status '+row.status+'">'+statuses[row.status]+'<small>'+
    clock(row.observed.at(-1)?.time??row.due[0],session)+'</small></span></div>').join("");
  const clockDoc=goodClock(session,context.clock,now)?context.clock:null;
  const clockAge=clockDoc?Math.floor((now-Date.parse(clockDoc.checked_at_utc))/60000):null;
  const clockText=clockDoc?
    "Control operativo: "+madrid.format(Date.parse(clockDoc.checked_at_utc))+" (Madrid)"+
      (context.clockError?" · última copia; fallo de consulta":session.phase==="open"&&clockAge>=30?" · retrasado":""):
    context.clockError?"No se pudo consultar el reloj operativo":"Sin control operativo publicado para esta sesión";
  return header+
    '<p class="session-live-freshness" role="status">'+escape(statusText)+' '+escape(clockText)+
    ' · Reloj cada 30 s; motores cada 3 min. Pulsa una fila para ver sus operaciones de hoy.</p>'+
    sessionFrequencyTabs(individual,selectedFrequency)+
    '<div class="session-live-scroll" tabindex="0" role="region" aria-label="Cronología de ejecuciones">' +
    '<div class="session-live-chart"><div class="session-live-sticky">' +
    '<div class="session-live-legend" aria-label="Significado de los marcadores de la cronología">' +
    '<span><i class="legend-planned" aria-hidden="true"></i>Orden o proceso previsto</span>' +
    '<span><i class="legend-control" aria-hidden="true"></i>Control del reloj (no es una operación)</span>' +
    '<span><i class="legend-run" aria-hidden="true"></i>Operaciones paper verificadas</span>' +
    '<span><i class="legend-shared" aria-hidden="true"></i>Motor completado</span>' +
    '<span><i class="legend-shared legend-shared-active" aria-hidden="true"></i>Motor en cola/en curso</span>' +
    '<span><i class="legend-shared legend-shared-failure" aria-hidden="true"></i>Motor con incidencias</span>' +
    '<span><i class="legend-shared legend-shared-unknown" aria-hidden="true"></i>Motor sin confirmar</span>' +
    '<span><i class="legend-market" aria-hidden="true"></i>Mercado abierto</span>' +
    '<span><i class="legend-now" aria-hidden="true"></i>Hora actual</span><span>Madrid · (+1) día siguiente</span></div>' +
    '<div class="session-live-lane session-live-axis"><span>Algoritmo</span><div class="session-live-track">' +
    '<span class="session-live-open">Apertura ' + clock(session.open, session) + '</span>' +
    '<span class="session-live-close" style="' + style(session.close) + '">Cierre ' + clock(session.close, session) + '</span>' +
    '<span class="session-live-end">' + clock(end, session) + '</span></div><span>Actividad individual / poscierre</span></div></div>' +
    '<div class="session-live-body" id="session-frequency-rows">' + chartRows +
    (individual.some(row=>sessionFrequency(row.id)===selectedFrequency)?"":'<p class="session-live-note session-frequency-empty">No hay carteras disponibles en esta categoría.</p>')+
    '</div>' + sharedCapture + '</div></div>' +
    '<p class="session-live-note">Los marcadores de motores no acreditan operaciones individuales. La cronología solo sitúa operaciones con hora verificada; el desplegable muestra también las operaciones fechadas sin hora cuando el diario de hoy las publica.</p>';
}
