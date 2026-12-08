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
  const slots = new Set(rows.flatMap(row => row.slots));
  const active = rows.filter(row => row.slots.length);
  const done = [...slots].filter(slot => active.filter(row => row.slots.includes(slot))
    .every(row => row.status === "success")).length;
  const running = new Set(active.filter(row => ["queued", "running"].includes(row.status)).flatMap(row => row.slots)).size;
  const failures = active.filter(row => row.status === "failure").length;
  const end = Math.max(session.close, ...rows.flatMap(row => row.due), ...attempts.map(a => a.time));
  const position = time => Math.max(0, Math.min(100, 100 * (time - session.open) / (end - session.open)));
  const style = time => "left:" + position(time).toFixed(2) + "%";
  const statusText = latest?.status === "error" ? (latest.checked ?
    "GitHub no responde. Última lectura a las " + madrid.format(latest.checked) + " (Madrid)." : "GitHub no responde. El horario previsto sigue disponible.") :
    latest?.partial ? "Lectura parcial de GitHub Actions." :
    latest?.checked ? "Última consulta " + madrid.format(latest.checked) + " (Madrid)." : "Consultando GitHub Actions…";
  const marketWidth = position(session.close).toFixed(2);
  const nowMarker = now >= session.open && now <= end ? '<i class="session-live-now" style="' + style(now) + '" aria-hidden="true"></i>' : "";
  const chartRows = rows.map(row => {
    const planned = row.due.map(time => '<i class="session-live-marker planned" style="' + style(time) +
      '" title="Previsto ' + clock(time, session) + '" aria-hidden="true"></i>').join("");
    const observed = row.observed.map(a => '<a class="session-live-marker ' + a.status + '" style="' + style(a.time) +
      '" href="' + escape(a.url) + '" target="_blank" rel="noopener noreferrer" title="' + statuses[a.status] + ' · ' +
      clock(a.time, session) + '" aria-label="' + labelFor(row.workflow) + ', ' + statuses[a.status] + ', ' +
      clock(a.time, session) + '"></a>').join("");
    return '<div class="session-live-lane"><div class="session-live-lane-name"><strong>' + labelFor(row.workflow) +
      '</strong><small>' + (row.slots.length ? row.slots.length + (row.slots.length === 1 ? " algoritmo" : " algoritmos") : EXTRA_FLOWS[row.workflow] || "Fuente compartida") +
      '</small></div><div class="session-live-track" style="--market-width:' + marketWidth + '%">' +
      nowMarker + planned + observed + '</div><span class="session-live-status ' + row.status + '">' +
      statuses[row.status] + '<small>' + clock(row.observed.at(-1)?.time ?? row.due[0], session) + '</small></span></div>';
  }).join("");
  const counts = latest?.checked ? '<strong>' + done + ' / ' + slots.size +
    '</strong><span>algoritmos del catálogo original con flujos poscierre completados</span><span>' + running + ' en cola o en curso</span>' :
    '<strong>' + slots.size + '</strong><span>algoritmos previstos en el calendario poscierre</span>';
  // The comparison cohort is defined by the verified roster. The plan alone
  // cannot prove how many strategies are active but not scheduled today.
  const hasCohort = Number.isInteger(competingStrategies) && competingStrategies >= slots.size;
  const unscheduled = hasCohort ? competingStrategies - slots.size : null;
  const cohortLine = hasCohort ?
    '<div class="session-live-cohort" role="note" aria-label="Desglose de estrategias en competición para esta sesión">' +
    '<span><strong>' + competingStrategies + '</strong> en el catálogo original activo</span>' +
    '<span class="session-live-cohort-equals">=</span>' +
    '<span><strong>' + slots.size + '</strong> con flujo poscierre</span>' +
    '<span class="session-live-cohort-equals">+</span>' +
    '<span><strong>' + unscheduled + '</strong> sin flujo poscierre en este calendario</span></div>' :
    '<p class="session-live-cohort-pending">Mostrando solo las programadas para esta sesión; comprobando el catálogo activo.</p>';

  const absent=Array.isArray(context.roster)?context.roster.filter(r=>!slots.has(r.slot)):[];
  const absentRows=absent.map(r=>[r.slot,r.name,
    r.group==="ML semanal · legado"?"ML legado · valoración semanal, sin flujo diario en este calendario":
    "Sin flujo poscierre en el calendario publicado; no acredita inactividad"]);
  const absentDetails=detailTable("unscheduled","Algoritmos originales sin flujo poscierre · "+absent.length,
    absentRows,["Código","Algoritmo","Motivo"]);
  return header + renderOperationalOverview(session,context,now)+
    '<h4 class="session-phase-heading">3 · Después del cierre · captura, valoración y señales</h4>'+
    '<div class="session-live-summary">' + counts +
    (failures ? '<span class="session-live-status failure">' + failures + (failures === 1 ? ' flujo con incidencias' : ' flujos con incidencias') + '</span>' : "") +
    '</div>' + cohortLine + absentDetails +
    '<p class="session-live-note">GS Quant (6 carteras, incluida su referencia) y Debate Alpha (1 motor independiente) aparecen como flujos adicionales, fuera del contador del catálogo original. Un mismo algoritmo puede tener varios procesos.</p>'+
    '<p class="session-live-freshness" role="status">' + statusText + ' Actualización cada 3 min.</p>' +
    '<div class="session-live-scroll" tabindex="0" role="region" aria-label="Cronología de ejecuciones">' +
    '<div class="session-live-chart"><div class="session-live-lane session-live-axis"><span>Motor</span><div class="session-live-track">' +
    '<span class="session-live-open">Apertura ' + clock(session.open, session) + '</span>' +
    '<span class="session-live-close" style="' + style(session.close) + '">Cierre ' + clock(session.close, session) + '</span>' +
    '<span class="session-live-end">' + clock(end, session) + '</span></div><span>Estado</span></div>' + chartRows + '</div></div>' +
    '<div class="session-live-legend"><span><i class="legend-planned"></i>Horario previsto</span>' +
    '<span><i class="legend-run"></i>Ejecución observada</span><span><i class="legend-market"></i>Mercado abierto</span>' +
    '<span><i class="legend-now"></i>Ahora</span><span>Hora de Madrid · (+1) día siguiente</span></div>' +
    '<p class="session-live-note">Cronología de procesos programados de GitHub Actions después del cierre; no incluye lanzamientos manuales ni todos los encadenamientos. Completado indica estado del flujo, no una operación; las valoraciones y liquidaciones se acreditan en sus diarios.</p>';
}
