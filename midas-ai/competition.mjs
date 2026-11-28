import {paperLeaderboard,economicRecordFor} from '../src/algorithm-detail.mjs?v=202611270002';
import {verifyOriginalPaper} from '../src/original-paper.mjs';
import {verifyPaperFeed} from '../src/paper-feed.mjs';
import {parseLocalPaperResults,parseLocalPaperCurves} from '../src/private-paper.mjs';
import {verifyFullRoster, partitionCompetitionRows} from '../src/competition-roster.mjs';
import {verifyOperationsAudit} from '../src/operations-audit.mjs';

export function isCompetitionListQuestion(question) {
  const q=String(question).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
  if (/\bil-\d{3}\b|\bgs-\d{2}\b|\b(mejor|peor|gana\w*|lider|rentab\w*|rendimiento|ranking|clasificacion)\b/.test(q)) return false;
  const entities=/\b(algoritmos|estrategias|modelos)\b/.test(q);
  return entities && /\b(compit\w*|competir|particip\w*|actual\w*|activos|vigentes|cuales|list\w*)\b/.test(q) ||
    /\bcompeticion\b/.test(q)&&/\b(cuales|lista|listar|enumer\w*)\b/.test(q)&&entities;
}

export function competitionAnswer(roster, labels, gs) {
  verifyFullRoster(roster);
  const active=partitionCompetitionRows(roster.entries).active;
  const groups=new Map();
  for (const entry of active) {
    if (!groups.has(entry.group)) groups.set(entry.group, []);
    groups.get(entry.group).push(`${entry.slot} ${labels?.get(entry.slot) || entry.name}`);
  }
  const lines=[`En la pestaña «Activos» de la competición figuran ${active.length} estrategias y referencias de la cohorte vigente:`, ''];
  for (const [group, entries] of groups) lines.push(`${group}:\n${entries.join('\n')}`, '');
  lines.push('La pestaña «Activos» incluye referencias de comparación. Pertenecer a esta cohorte no garantiza que una estrategia haya operado hoy ni que sus resultados sean comparables.');
  const ids=['GS-01','GS-02','GS-03','GS-04','GS-05','GS-SPY'];
  if (gs?.schema==='midas.gs_quant_research.v1' && gs.currency==='USD' &&
      gs.initial_capital===100000 && gs.campaign_start==='2026-11-25' &&
      Object.keys(gs.books || {}).sort().join('|')===ids.join('|') &&
      ids.every(id=>typeof gs.books[id]?.name==='string' && gs.books[id].name.length>0 && gs.books[id].name.length<=160)) {
    lines.push('', 'Además, la web muestra por separado la cohorte prospectiva GS Quant:');
    for (const id of ids) lines.push(`${id} ${gs.books[id].name}`);
    lines.push('Es una cohorte paper separada: no debe mezclarse automáticamente con la clasificación anterior.');
  } else lines.push('', 'La cohorte GS Quant adicional no se ha podido comprobar en este momento.');
  if (!labels) lines.push('', 'Se muestran los nombres del catálogo; algunos nombres de la tabla pueden ser más específicos.');
  return lines.join('\n');
}

const normalise=q=>String(q).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
export function asksForCertainFuture(question){
 const q=normalise(question);
 const future=/\b(manana|dentro de|en \d+ (?:dias?|mes(?:es)?|anos?)|futuro|proxim\w*)\b/.test(q);
 const event=/\b(valdra|cotizara|precio exacto|rentabilidad exacta|ejecutara\w*|se ejecutaran|cuantas operaciones|predecir|predice|garantiz\w*)\b/.test(q);
 return future&&event&&!/\b(ordenes previstas|plan(?:es)? de apertura)\b/.test(q);
}
// Requests for dated session evidence must not fall through to the roster list.
// These tools are deliberately read-only and never infer activity from an absent row.
export function sessionIntent(question){
 const q=normalise(question);
 const temporal=/\b(ayer|anteayer|hoy|sesion|dia|jornada|\d{4}-\d{2}-\d{2})\b/.test(q);
 if(!temporal)return null;
 if(/\b(operacion\w*|ejecucion\w*|ejecutad\w*|compras?|ventas?)\b/.test(q))return 'operations';
 if(/\b(competicion|algoritm\w*|estrateg\w*|sesion|jornada|il-\d{3}|gs-\d{2}|gs-spy)\b/.test(q)&&/\b(como|resumen|resultado\w*|rendimiento|rentabilidad|evolucion|ido|fue|gan\w*|mejor|peor)\b/.test(q))return 'summary';
 return null;
}
export function sessionDate(question,now=new Date()){
 const q=normalise(question),explicit=q.match(/\b\d{4}-\d{2}-\d{2}\b/);
 if(explicit){const date=explicit[0],parsed=new Date(date+'T00:00:00Z');return Number.isFinite(parsed.valueOf())&&parsed.toISOString().slice(0,10)===date?date:null;}
 if(!/\b(hoy|ayer|anteayer)\b/.test(q))return null;
 const parts=Object.fromEntries(new Intl.DateTimeFormat('en-CA',{timeZone:'Europe/Madrid',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(now).map(x=>[x.type,x.value]));
 const date=new Date(`${parts.year}-${parts.month}-${parts.day}T00:00:00Z`);
 date.setUTCDate(date.getUTCDate()-(q.includes('anteayer')?2:q.includes('ayer')?1:0));
 return date.toISOString().slice(0,10);
}
export function sessionEvidence(audit,date,slot=null){
 verifyOperationsAudit(audit);
 if(slot!==null&&(!/^IL-\d{3}$/.test(slot)||!audit.tracks[slot]))throw Error('Cartera no disponible');
 const rows=[];let withSession=0, modelled=0;
 const tracks=Object.entries(audit.tracks).filter(([id])=>slot===null||id===slot);
 for(const [id,track] of tracks){
  const session=track.sessions.find(item=>item.date===date);if(!session)continue;withSession++;
  for(const action of session.actions){
   if(action.side!=='buy'&&action.side!=='sell')continue;
   if(action.price_basis==='historical_week_close_proxy'){modelled++;continue;}
   rows.push({id,side:action.side,ticker:action.ticker});
  }
 }
 return {date,asof:audit.asof,withSession,totalTracks:tracks.length,rows,modelled,slot};
}
export function sessionAnswer(evidence,mode='operations'){
 const {date,asof,withSession,totalTracks,rows,modelled,slot}=evidence;
 if(date>asof)return `El diario auditado llega hasta ${asof}; no puedo verificar la sesión ${date}.`;
 if(!withSession)return `No encuentro sesiones documentadas para ${date} en el diario auditado. Esto no demuestra que hubiera cero operaciones.`;
 const buys=rows.filter(x=>x.side==='buy').length,sells=rows.length-buys;
 const scope=slot?` de ${slot}`:'';
 const heading=mode==='summary'?`Para la sesión ${date}${scope}, el diario auditado ofrece información parcial:`:`Para ${date}${scope}, el diario auditado recoge:`;
 const exclusions=modelled?`Se excluyen ${modelled} cierres semanales modelados, además de señales y posiciones mantenidas.`:'Se excluyen señales, posiciones mantenidas y cierres semanales modelados.';
 const coverage=slot?'Hay una sesión documentada para esta cartera.':`${withSession} de ${totalTracks} carteras tienen una sesión documentada para esa fecha.`;
 const portfolios=new Set(rows.map(x=>x.id)).size;
 return `${heading}\n\n${rows.length} ${rows.length===1?'anotación':'anotaciones'} de compraventa en libros paper (${buys} ${buys===1?'compra':'compras'} y ${sells} ${sells===1?'venta':'ventas'}), en ${portfolios} ${portfolios===1?'cartera':'carteras'}. ${coverage}\n\nEl registro mezcla campañas con periodos y políticas de ejecución distintos; no demuestra que cada anotación se ejecutara en tiempo real. ${exclusions} La cobertura es parcial y no permite afirmar el total de toda la competición.`;
}
export function sessionPerformance(roster,original,date,slot=null){
 verifyFullRoster(roster);
 if(!original?.bySlot||!original?.labels)return 'No se ha podido verificar el diario de valoraciones para esta fecha.';
 if(slot){
  const record=original.bySlot.get(slot),history=record?.history||[],index=history.findIndex(point=>point.date===date);
  if(index<1||history[index-1].nav<=0)return `No hay cierres suficientes verificados para calcular la variación de ${slot} en ${date}.`;
  const before=history[index-1],value=100*(history[index].nav/before.nav-1);
  if(!Number.isFinite(value))return `No se pudo verificar la variación de ${slot}.`;
  const pct=new Intl.NumberFormat('es-ES',{minimumFractionDigits:2,maximumFractionDigits:2,signDisplay:'exceptZero'}).format(value);
  return `${original.labels.get(slot)||slot} (${slot}): variación de ${pct} % en ${record.currency} entre el cierre anterior registrado (${before.date}) y ${date}. Es un resultado simulado de esa cartera.`;
 }
 const groups=new Map();
 for(const entry of partitionCompetitionRows(roster.entries).active){
  const record=original.bySlot.get(entry.slot),history=record?.history||[],index=history.findIndex(point=>point.date===date);
  if(index<1||history[index-1].nav<=0)continue;
  const previous=history[index-1],current=history[index],value=100*(current.nav/previous.nav-1);
  if(!Number.isFinite(value))continue;
  const key=JSON.stringify([entry.group,record.currency,previous.date]);
  if(!groups.has(key))groups.set(key,{group:entry.group,currency:record.currency,previous:previous.date,rows:[]});
  groups.get(key).rows.push({id:entry.slot,name:original.labels.get(entry.slot)||entry.name,value});
 }
 const cohorts=[...groups.values()].filter(group=>group.rows.length>=2).sort((a,b)=>b.previous.localeCompare(a.previous)||b.rows.length-a.rows.length||a.group.localeCompare(b.group));
 if(!cohorts.length)return `No hay suficientes cierres comparables verificados para resumir ${date}.`;
 const cohort=cohorts[0],rows=cohort.rows.sort((a,b)=>b.value-a.value||a.id.localeCompare(b.id));
 const pct=x=>new Intl.NumberFormat('es-ES',{minimumFractionDigits:2,maximumFractionDigits:2,signDisplay:'exceptZero'}).format(x)+' %';
 const describe=x=>`${x.name} (${x.id}): ${pct(x.value)}`;
 return `Entre las ${rows.length} carteras y referencias con cierre verificable en «${cohort.group}» (${cohort.currency}), comparando ${date} con el cierre anterior registrado del ${cohort.previous}:\nMayor variación: ${describe(rows[0])}.\nMenor variación: ${describe(rows.at(-1))}.\n\nEs una comparación dentro de ese grupo, no un ganador de todas las cohortes. Otros grupos pueden tener calendarios, ejecución o divisas diferentes; faltan carteras sin cierres válidos para estas fechas.`;
}
export function competitionRankingIntent(question){
 const q=normalise(question);
 // Individual strategy/company and methodology questions are not leaderboard queries.
 if(/\bil-\d{3}\b|\bgs-(?:\d{2}|spy)\b|\b(tesis|empresa|adobe|palantir|comprar|recomiend\w*|predec\w*|prediccion|futuro)\b/.test(q))return null;
 const topic=/\b(algoritm\w*|estrateg\w*|modelos?|competicion|ranking|clasificacion|lider\w*|quien|cual)\b/.test(q);
 if(!topic&&!/\b(va ganando|van ganando|quien gana)\b/.test(q))return null;
 if(/\b(hoy|diari[oa]|ultimo dia|esta sesion)\b/.test(q)&&/\b(gana\w*|mejor|rentab\w*|rendimiento|lider\w*|ranking)\b/.test(q))return 'day';
 const last=/\b(ultimo|ultima|ultimos|ultimas)\b/.test(q)&&/\b(rentab\w*|algoritm\w*|estrateg\w*|competicion|clasificacion|ranking)\b/.test(q)&&!/\bultimo (dia|cierre|resultado|periodo)\b/.test(q);
 if(last||/\b(peor|perdedor|perdiendo|menor rentabilidad|menos rentable)\b/.test(q))return 'worst';
 if(/\b(ranking|clasificacion|top|primeros|mejores|mayor rentabilidad)\b/.test(q))return 'ranking';
 if(/\b(gana\w*|ganador\w*|lider\w*|mejor|mas rentable|mas rentabilidad|primero|primera|encabeza\w*)\b/.test(q))return 'leader';
 return null;
}
export function leaderboardRows(roster, evidence, mode='leader'){
 verifyFullRoster(roster);
 const rows=partitionCompetitionRows(roster.entries).active.map(item=>({
  id:item.slot,name:evidence.original?.labels?.get(item.slot)||item.name,
  record:economicRecordFor(item.slot,evidence)
 }));
 // Reuse precisely the eligibility/tie-breaker from the public leaderboard.
 const valid=rows.filter(row=>paperLeaderboard([row])!==null);
 if(mode==='day')return valid.filter(row=>Number.isFinite(row.record.day_return_pct)).sort((a,b)=>b.record.day_return_pct-a.record.day_return_pct||a.id.localeCompare(b.id));
 if(mode==='worst')return valid.sort((a,b)=>a.record.return_pct-b.record.return_pct||a.id.localeCompare(b.id));
 return valid.sort((a,b)=>b.record.return_pct-a.record.return_pct||a.id.localeCompare(b.id));
}
export function rankingEntity(roster,evidence,mode='leader'){
 // A single ranked result can anchor a follow-up; a list or incomparable day cannot.
 if(mode!=='leader'&&mode!=='worst')return null;
 const row=leaderboardRows(roster,evidence,mode)[0];
 return row?{type:'strategy',id:row.id}:null;
}
export function rankingAnswer(roster,evidence,mode='leader'){
 if(mode==='day')return 'Para comparar variaciones de una sesión, indica la fecha concreta. Las últimas variaciones de los diarios pueden corresponder a cierres y periodos diferentes, por lo que no puedo ordenarlas como si fueran del mismo día.';
 const rows=leaderboardRows(roster,evidence,mode);
 if(!rows.length)return 'No hay resultados paper verificables para esta clasificación. No puedo asignar un ganador sin datos.';
 const pct=x=>new Intl.NumberFormat('es-ES',{minimumFractionDigits:2,maximumFractionDigits:2,signDisplay:'exceptZero'}).format(x)+' %';
 const day=mode==='day',list=mode==='ranking'?rows.slice(0,5):rows.slice(0,1);
 const lead=evidence.partial?'Resultado provisional entre las fuentes disponibles; no puedo verificar la clasificación completa:':mode==='ranking'?'Clasificación provisional por rentabilidad acumulada paper:':day?'Mayor rentabilidad de la última sesión registrada (no necesariamente de hoy):':mode==='worst'?'Menor rentabilidad acumulada registrada:':'El líder provisional de la competición por rentabilidad acumulada paper es:';
 return [lead,'',...list.map((x,i)=>(mode==='ranking'?(i+1)+'. ':'')+x.name+' ('+x.id+'): '+pct(day?x.record.day_return_pct:x.record.return_pct)+' · '+x.record.currency+'\nInicio: '+x.record.first_session+' · último cierre: '+(x.record.last_session||'N/D')+' · '+x.record.session_count+' sesiones.'),'','Capital simulado; las estrategias pueden tener distintas fechas, divisas y grupos de comparación. La cohorte GS Quant se clasifica por separado.',evidence.partial?'Alguna fuente no se pudo comprobar; la clasificación puede estar incompleta.':''].filter((x,i,a)=>x!==''||i!==a.length-1).join('\n');
}
export async function fetchRankingEvidence(roster,get,getText){
 const results=await Promise.allSettled([
  Promise.all([get('https://raw.githubusercontent.com/idealab2026/laboratorio-cuantitativo/main/strategy_state/dashboard.json'),get('../data/original-track-map.json')]).then(([d,m])=>verifyOriginalPaper(d,m)),
  get('../data/institutional-paper-feed.json').then(d=>verifyPaperFeed(d,roster)),
  Promise.all([getText('../data/historical-paper-results.csv'),getText('../data/historical-paper-curves.csv')]).then(([r,c])=>{const historical=parseLocalPaperResults(r);return {historical,curves:parseLocalPaperCurves(c,historical)};})
 ]);
 const [original,feed,archive]=results.map(x=>x.status==='fulfilled'?x.value:null);
 return {original,feed,...(archive||{}),partial:results.some(x=>x.status!=='fulfilled')};
}
