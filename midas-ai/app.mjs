import {buildCorpus,selectSources,structuredAnswer,technicalAnswer,referenceContext,loadAssistantRoster,assistantStorage} from './retrieval.mjs?v=7db51fdf3352';
import {isCompetitionListQuestion,competitionAnswer,competitionRankingIntent,fetchRankingEvidence,rankingAnswer,rankingEntity,sessionIntent,sessionDate,sessionEvidence,sessionAnswer,sessionPerformance,asksForCertainFuture} from './competition.mjs?v=1ad2b9a26d28';
import {verifyOriginalPaper} from '../src/original-paper.mjs';
const $ = id => document.getElementById(id);
const load = $('load'), input = $('question'), send = $('send'), status = $('status'), messages = $('messages'), badge = $('badge');
let corpus, worker, pendingSources=[], pendingFallback='', previous=null, pageContext=null, pageRequest=null, queued=null, ready=false, loading=false, busy=false;
async function getRoster(){
  try{
    const selected=await loadAssistantRoster({storage:assistantStorage()});
    $('roster-origin').textContent=selected.notice;
    document.documentElement.dataset.rosterOrigin=selected.status;
    return selected.doc;
  }catch(error){
    $('roster-origin').textContent='No se ha podido verificar el catálogo de estrategias.';
    document.documentElement.dataset.rosterOrigin='unavailable';
    throw error;
  }
}
// Fresh, same-origin navigation context per question; no arbitrary URL or
// text from the parent is treated as model instructions.
window.addEventListener('message',event=>{
  if(event.origin!==location.origin||event.source!==window.parent||event.data?.type!=='midas-ai-page-context')return;
  const x=event.data.context;
  pageContext=x&&((x.type==='strategy'&&/^IL-\d{3}$/.test(x.id))||(x.type==='thesis'&&/^[A-Z0-9][A-Z0-9.-]{0,14}$/.test(x.id)))?{type:x.type,id:x.id}:null;
  if(pageRequest&&event.data.requestId===pageRequest.id){pageRequest.resolve(pageContext);pageRequest=null;}
});
let requestSeq=0;
function refreshPageContext(){
  if(window.parent===window)return Promise.resolve(null);
  return new Promise(resolve=>{
    const id=++requestSeq;
    pageRequest={id,resolve};
    window.parent.postMessage({type:'midas-ai-context-request',requestId:id},location.origin);
    setTimeout(()=>{if(pageRequest?.id===id){pageRequest=null;pageContext=null;resolve(null);}},350);
  });
}
function setBusy(value) { busy=value; input.disabled=value||!corpus; send.disabled=value||!corpus; }
function message(role, content, sources=[]) {
  messages.querySelector('.welcome')?.remove();
  const box=document.createElement('div'); box.className=`message ${role}`;
  const label=document.createElement('strong'); label.textContent=role==='user'?'Tú':role==='source'?'Fragmento de la fuente':role==='data'?'Datos verificados de la fuente':'MIDAS AI · respuesta experimental';
  const text=document.createElement('p'); text.textContent=content; box.append(label,text);
  if(sources.length){const refs=document.createElement('div');refs.className='sources';refs.append('Fuentes consultadas: ');
    sources.forEach((source,i)=>{if(i) refs.append(' · ');const a=document.createElement('a');a.href=source.href;a.target='_blank';a.rel='noopener noreferrer';a.textContent=source.title;refs.append(a);});box.append(refs);
    const details=document.createElement('details'), summary=document.createElement('summary');summary.textContent='Ver fragmentos recuperados';details.append(summary);
    for(const source of sources){const h=document.createElement('strong'),p=document.createElement('p');h.textContent=source.title;p.textContent=source.text;details.append(h,p);}box.append(details);}
  messages.append(box);messages.scrollTop=role==='user'?messages.scrollHeight:Math.max(0,messages.scrollHeight-box.offsetHeight-60);
}
async function initialise() {
  if(loading||ready)return; loading=true;load.hidden=true;load.disabled=true; status.textContent='Cargando fuentes públicas y preparando el modelo…';
  try {
    const [roster,response]=await Promise.all([getRoster(),fetch('../data/public-theses.json')]);
    if(!response.ok) throw Error('No se pudieron cargar las fuentes públicas.');
    const theses=await response.json();
    let reports=null;
    try{const response=await fetch('../data/thesis-reports.json');if(response.ok)reports=await response.json();}catch{/* optional public reports */}
    let mapping=null;
    try{const response=await fetch('../data/original-track-map.json');if(response.ok)mapping=await response.json();}catch{/* technical grounding unavailable */}
    corpus=buildCorpus(roster,theses,reports,mapping);setBusy(false);
    worker=new Worker('./worker.mjs?v=202611280004',{type:'module'});
    worker.onerror=(event)=>fail(`No se pudo iniciar el modelo: ${event.message || 'revisa la compatibilidad del navegador'}.`);
    worker.onmessage=({data})=>{
      if(data.type==='progress') status.textContent=`Descargando modelo: ${Math.round(data.progress)} %`;
      if(data.type==='ready'){ready=true;loading=false;status.textContent='Modelo listo. El procesamiento se realiza en este dispositivo.';badge.textContent='Listo';load.hidden=true;if(queued){const payload=queued;queued=null;status.textContent='Preparando respuesta…';worker.postMessage(payload);}else if(!busy)setBusy(false);}
      if(data.type==='answer'){
        const answer=String(data.answer||'').trim();
        if(answer.length>=20 && !/<think>/i.test(answer) && !(pendingFallback&&/no (consta|hay información|se dispone)/i.test(answer)))message('assistant',pendingFallback?answer+'\n\nDatos verificados:\n'+pendingFallback:answer,pendingSources);
        else if(pendingFallback)message('data',pendingFallback,pendingSources);
        else message('assistant','No he podido elaborar una explicación fiable. Consulta las fuentes recuperadas.',pendingSources);
        pendingSources=[];pendingFallback='';status.textContent='Modelo listo.';setBusy(false);input.focus();
      }
      if(data.type==='error') fail('No se pudo ejecutar el modelo. Comprueba la conexión, el espacio y la memoria, y vuelve a intentarlo.');
    };
    worker.postMessage({type:'load'});
  } catch(e) {fail(e.message || 'No se pudieron cargar las fuentes.');}
}
function fail(text){
  worker?.terminate();worker=null;ready=false;loading=false;
  if(pendingSources.length)message(pendingFallback?'data':'assistant',pendingFallback||'El modelo no ha podido generar una respuesta. Puedes consultar los fragmentos recuperados.',pendingSources);
  queued=null;pendingSources=[];pendingFallback='';setBusy(false);load.hidden=false;load.disabled=false;badge.textContent=corpus?'Solo fuentes':'Sin iniciar';status.textContent=text;
}
async function ask(){const q=input.value.trim();if(!q||!corpus||busy)return;input.value='';message('user',q);setBusy(true);
  const page=await refreshPageContext();setBusy(false);
  if(asksForCertainFuture(q)){
    message('data','No puedo conocer con certeza una cotización futura ni cuántas operaciones se ejecutarán en una sesión que aún no ha ocurrido. Las proyecciones y las órdenes previstas son hipótesis o planes, no hechos realizados.',[{title:'Metodología y límites',href:'../index.html?view=method',text:'Las valoraciones son hipótesis documentadas; las operaciones paper requieren evidencia de su sesión.'}]);
    return;
  }
  const session=sessionIntent(q);
  if(session){
    const date=sessionDate(q);
    if(!date){message('assistant','Indica una fecha concreta (AAAA-MM-DD), hoy, ayer o anteayer para consultar la sesión.');return;}
    if(/\bGS-(?:\d{2}|SPY)\b/i.test(q)){message('assistant','La cohorte GS Quant se consulta por separado; no puedo verificar aquí sus operaciones o resultados por sesión. Consulta la competición o la sala de trading.');return;}
    const slots=[...new Set((q.match(/\bIL-\d{3}\b/gi)||[]).map(id=>id.toUpperCase()))];
    if(slots.length>1){message('assistant','Para verificar cada cartera, consulta una por pregunta o abre la clasificación.');return;}
    const ref=referenceContext(q,corpus,previous,page);
    if(ref.ambiguous){message('assistant','Indica qué cartera concreta quieres consultar (por ejemplo IL-012).');return;}
    const slot=slots[0]||(ref.doc?.kind==='strategy'?ref.doc.identity[0]:null);
    setBusy(true);status.textContent='Consultando el diario auditado…';
    try{
      const r=await fetch('../data/operations-audit.json',{cache:'no-store',credentials:'omit',signal:AbortSignal.timeout(15000)});
      if(!r.ok)throw Error('Diario no disponible');
      const evidence=sessionEvidence(await r.json(),date,slot);
      let text=sessionAnswer(evidence,session);
      const refs=[{title:'Diario auditado de operaciones paper',href:'../data/operations-audit.json',text:`Fuente auditada hasta ${evidence.asof}; la cobertura de las carteras es parcial.`},{title:'Sala de trading',href:'../index.html?view=trading',text:'Señales y diarios paper de MIDAS.'}];
      if(session==='summary'){
        try{
          const get=async url=>{const response=await fetch(url,{cache:'no-store',credentials:'omit',signal:AbortSignal.timeout(15000)});if(!response.ok)throw Error('Fuente no disponible');return response.json();};
          const [roster,dashboard,mapping]=await Promise.all([getRoster(),get('https://raw.githubusercontent.com/idealab2026/laboratorio-cuantitativo/main/strategy_state/dashboard.json'),get('../data/original-track-map.json')]);
          const original=verifyOriginalPaper(dashboard,mapping);
          text+='\n\n'+sessionPerformance(roster,original,date,slot);
          refs.push({title:'Diario de valoraciones institucional',href:'https://raw.githubusercontent.com/idealab2026/laboratorio-cuantitativo/main/strategy_state/dashboard.json',text:'Cierres paper por cartera; fecha de generación '+original.generatedAt+'.'});
        }catch{text+='\n\nNo he podido verificar los cierres para resumir las rentabilidades de esta sesión.';}
      }
      if(slot)previous={type:'strategy',id:slot};else previous=null;
      message('data',text,refs);
    }catch{message('assistant','No he podido verificar el diario auditado de operaciones. Consulta la sala de trading o vuelve a intentarlo.');}
    finally{setBusy(false);status.textContent=ready?'Modelo listo.':loading?'Preparando modelo; datos disponibles.':'Datos disponibles sin modelo.';input.focus();}
    return;
  }
  const ranking=competitionRankingIntent(q);
  if(ranking){
    previous=null;setBusy(true);status.textContent='Verificando la clasificación paper…';
    try{
      const response=async url=>{const r=await fetch(url,{cache:'no-store',credentials:'omit',signal:AbortSignal.timeout(15000)});if(!r.ok)throw Error('Fuente no disponible');return r;};
      const get=async url=>(await response(url)).json(),getText=async url=>(await response(url)).text();
      const roster=await getRoster();
      const evidence=await fetchRankingEvidence(roster,get,getText);
      const text=rankingAnswer(roster,evidence,ranking);
      previous=rankingEntity(roster,evidence,ranking);
      message('data',text,[{title:'Clasificación de algoritmos',href:'../index.html?view=competition',text:'Misma cohorte activa y criterio de rentabilidad que la tabla pública.'}]);
    }catch{message('assistant','No he podido verificar la clasificación actual. Consulta la tabla de competición o vuelve a intentarlo.');}
    finally{setBusy(false);status.textContent=ready?'Modelo listo.':loading?'Preparando modelo; datos disponibles.':'Datos disponibles sin modelo.';input.focus();}
    return;
  }
  if(isCompetitionListQuestion(q)){
    previous=null;setBusy(true);status.textContent='Consultando la competición…';
    try{
      const get=async url=>{const r=await fetch(url,{cache:'no-store',credentials:'omit',signal:AbortSignal.timeout(12000)});if(!r.ok)throw Error('Fuente no disponible');return r.json();};
      const [rosterResult,mapResult,dashboardResult,gsResult]=await Promise.allSettled([
        getRoster(),get('../data/original-track-map.json'),
        get('https://raw.githubusercontent.com/idealab2026/laboratorio-cuantitativo/main/strategy_state/dashboard.json'),
        get('https://raw.githubusercontent.com/idealab2026/laboratorio-cuantitativo/main/data/gs-quant-paper.json')]);
      if(rosterResult.status!=='fulfilled')throw Error('No se ha podido consultar el catálogo.');
      let labels=null;
      if(mapResult.status==='fulfilled'&&dashboardResult.status==='fulfilled'){
        try{labels=verifyOriginalPaper(dashboardResult.value,mapResult.value).labels;}catch(_error){/* use catalog labels */}
      }
      const text=competitionAnswer(rosterResult.value,labels,gsResult.status==='fulfilled'?gsResult.value:null);
      const sources=[{title:'Competición de algoritmos',href:'../index.html?view=competition',text:'Clasificación y fases de las estrategias publicadas por MIDAS.'}];
      if(labels)sources.push({title:'Diario institucional',href:'https://raw.githubusercontent.com/idealab2026/laboratorio-cuantitativo/main/strategy_state/dashboard.json',text:'Nombres de estrategias del diario institucional verificado.'});
      if(gsResult.status==='fulfilled')sources.push({title:'Cohorte GS Quant',href:'https://raw.githubusercontent.com/idealab2026/laboratorio-cuantitativo/main/data/gs-quant-paper.json',text:'Registro publicado de la cohorte GS Quant.'});
      message('data',text,sources);
    }catch(_error){message('assistant','No he podido verificar el registro de la competición ahora mismo. Vuelve a intentarlo o abre la pestaña Competición de algoritmos.');}
    finally{setBusy(false);status.textContent=ready?'Modelo listo.':'Fuentes disponibles; modelo en preparación.';input.focus();}
    return;
  }
  const selection=selectSources(q,corpus,previous,page);
  const {sources,exact,raw}=selection;
  if(selection.ambiguous){message('assistant','No puedo identificar con seguridad a qué algoritmo o entidad te refieres. Indica su identificador o abre su ficha.');return;}
  if(!sources.length){message('assistant','No he encontrado información relacionada en las fuentes públicas disponibles. Prueba con la sala de trading, una estrategia o una empresa.');return;}
  previous=exact?.identity?.[0]?{type:exact.kind||'document',id:exact.identity[0]}:null;
  if(raw&&exact){message('source',sources.map(s=>s.text).join('\n\n'),sources);return;}
  const technical=technicalAnswer(exact,q);
  if(technical){message('data',technical,sources);return;}
  const fallback=structuredAnswer(exact,q);
  if(fallback&&!ready){message('data',fallback,sources);return;}
  if(!ready&&!loading){message('source','El modelo no está disponible. Estas son las fuentes recuperadas.',sources);return;}
  // Exact financial values remain deterministic; use the LLM for the explanation.
  if(fallback&&/\b(precio de referencia|cagr|rentabilidad registrada|escenario (base|central|bajista|alcista))\b/i.test(q)){message('data',fallback,sources);return;}
  pendingSources=sources;pendingFallback=fallback;setBusy(true);status.textContent='Preparando respuesta…';
  const payload={type:'ask',question:selection.query,context:sources.map((s,i)=>`[${i+1}] ${s.title}: ${s.text}`).join('\n\n').slice(0,10000),qualitative:!!fallback};
  if(!ready){queued=payload;status.textContent='Pregunta en cola; se responderá cuando termine la carga.';return;}
  worker.postMessage(payload);
}
load.addEventListener('click',initialise);send.addEventListener('click',ask);
input.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();ask();}});
document.querySelectorAll('[data-example]').forEach(b=>b.addEventListener('click',()=>{input.value=b.dataset.example;if(!input.disabled)input.focus();else status.textContent='Preparando las fuentes públicas…';}));

// Opening the assistant starts loading automatically; the model is cached by the runtime.
void initialise();
