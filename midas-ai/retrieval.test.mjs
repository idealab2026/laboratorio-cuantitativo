import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {createHash,webcrypto} from 'node:crypto';
import {buildCorpus,retrieve,exactSource,selectSources,structuredAnswer,contextualQuery,wantsRaw,readPageContext,referenceContext,technicalAnswer,loadAssistantRoster,assistantStorage} from './retrieval.mjs';
import {isCompetitionListQuestion,competitionAnswer,competitionRankingIntent,leaderboardRows,rankingAnswer,rankingEntity,fetchRankingEvidence,sessionIntent,sessionDate,sessionEvidence,sessionAnswer,sessionPerformance,asksForCertainFuture} from './competition.mjs';

import {verifyOriginalPaper} from '../src/original-paper.mjs';

const json = async path => JSON.parse(await readFile(new URL(path, import.meta.url)));
const corpus = buildCorpus(await json('../data/competition-roster.json'), await json('../data/public-theses.json'));
test('asistente contrasta catálogo central y comunica fallos o diferencias',async()=>{
 const raw=await readFile(new URL('../data/competition-roster.json',import.meta.url));
 const digest=bytes=>createHash('sha256').update(bytes).digest('hex');
 const mkManifest=bytes=>({schema:'idealab.dataset.snapshot.v1',dataset_id:'midas.algorithms.coverage',
  canonical_source:'https://raw.githubusercontent.com/idealab2026/laboratorio-cuantitativo/main/data/competition-roster.json',
  sha256:digest(bytes),records:64,snapshot:`snapshots/${digest(bytes)}.json`});
 const read=({origin=raw,central=raw}={})=>async (url,options)=>{
  assert.equal(options.credentials,'omit');
  if(url==='../data/competition-roster.json')return origin?new Response(origin):new Response('',{status:503});
  if(url.endsWith('manifest.json'))return central?new Response(JSON.stringify(mkManifest(central))):new Response('',{status:503});
  return central?new Response(central):new Response('',{status:503});
 };
 const selected=await loadAssistantRoster({fetcher:read(),subtle:webcrypto.subtle});
 assert.equal(selected.status,'central_verified');assert.deepEqual(selected.doc,JSON.parse(raw));
 assert.equal((await loadAssistantRoster({fetcher:read({central:null}),subtle:webcrypto.subtle})).status,'origin_only');
 const cached=await loadAssistantRoster({fetcher:read({origin:null}),subtle:webcrypto.subtle});
 assert.equal(cached.status,'central_unconfirmed');assert.match(cached.notice,/antigüedad no confirmada/);
 const different=Buffer.from(JSON.stringify(JSON.parse(raw)));
 const source=await loadAssistantRoster({fetcher:read({central:different}),subtle:webcrypto.subtle});
 assert.equal(source.status,'source_differs');assert.deepEqual(source.doc,JSON.parse(raw));
 await assert.rejects(()=>loadAssistantRoster({fetcher:read({origin:null,central:null}),subtle:webcrypto.subtle}));
});
test('caché pública: conserva instantánea admitida, muestra fecha y rechaza alteraciones',async()=>{
 const raw=await readFile(new URL('../data/competition-roster.json',import.meta.url));
 const sha=createHash('sha256').update(raw).digest('hex');
 const manifest={schema:'idealab.dataset.snapshot.v1',dataset_id:'midas.algorithms.coverage',
  canonical_source:'https://raw.githubusercontent.com/idealab2026/laboratorio-cuantitativo/main/data/competition-roster.json',
  sha256:sha,records:64,snapshot:`snapshots/${sha}.json`};
 const online=async url=>url.endsWith('manifest.json')?new Response(JSON.stringify(manifest)):new Response(raw);
 const offline=async()=>{throw Error('offline')};
 const data=new Map(),storage={getItem:k=>data.get(k),setItem:(k,v)=>data.set(k,v)};
 const selected=await loadAssistantRoster({fetcher:online,subtle:webcrypto.subtle,storage,now:()=>1796080000000});
 assert.equal(selected.status,'central_verified');
 const saved=await loadAssistantRoster({fetcher:offline,subtle:webcrypto.subtle,storage});
 assert.equal(saved.status,'offline_cache');assert.deepEqual(saved.doc,JSON.parse(raw));
 assert.match(saved.notice,/fecha de guardado registrada en este dispositivo/);
 assert.match(saved.notice,/No se ha podido comprobar el origen ahora/);
 const key=[...data.keys()][0],record=JSON.parse(data.get(key));
 record.text+=' ';data.set(key,JSON.stringify(record));
 await assert.rejects(()=>loadAssistantRoster({fetcher:offline,subtle:webcrypto.subtle,storage}));
 record.sha=createHash('sha256').update(record.text).digest('hex');data.set(key,JSON.stringify(record));
 await assert.rejects(()=>loadAssistantRoster({fetcher:offline,subtle:webcrypto.subtle,storage}));
 assert.equal(assistantStorage({get localStorage(){throw Error('blocked')}}),null);
 const denied={getItem(){throw Error('blocked')},setItem(){throw Error('blocked')}};
 assert.equal((await loadAssistantRoster({fetcher:online,subtle:webcrypto.subtle,storage:denied})).status,'central_verified');
 await assert.rejects(()=>loadAssistantRoster({fetcher:offline,subtle:webcrypto.subtle,storage:denied}));
});
test('consultas de sesión y operaciones no se confunden con listas de estrategias',()=>{
 assert.equal(sessionIntent('como ha ido el dia de ayer en la competición'),'summary');
 assert.equal(sessionIntent('ayer cuantas operaciones se han ejecutado?'),'operations');
 assert.equal(sessionIntent('¿Qué algoritmo ganó ayer?'),'summary');
 assert.equal(sessionIntent('¿Qué rentabilidad tuvo IL-012 el 2026-11-27?'),'summary');
 assert.equal(sessionIntent('¿Qué rendimiento tuvo GS-01 ayer?'),'summary');
 assert.equal(sessionIntent('¿Qué algoritmos están compitiendo?'),null);
 assert.equal(sessionIntent('¿Cuál es el mejor algoritmo?'),null);
 const now=new Date('2026-11-28T12:00:00Z');
 assert.equal(sessionDate('ayer',now),'2026-11-27');
 assert.equal(sessionDate('anteayer',now),'2026-11-26');
 assert.equal(sessionDate('hoy',new Date('2026-11-28T23:30:00Z')),'2026-11-29');
 assert.equal(sessionDate('2026-02-30',now),null);
 assert.equal(sessionDate('última sesión',now),null);
});
test('no presenta hechos futuros inciertos como realizados ni bloquea planes',()=>{
 assert.equal(asksForCertainFuture('¿Cuánto valdrá Adobe exactamente dentro de dos años?'),true);
 assert.equal(asksForCertainFuture('¿Cuántas operaciones ejecutará IL-012 mañana?'),true);
 assert.equal(asksForCertainFuture('¿Qué órdenes previstas hay mañana?'),false);
 assert.equal(asksForCertainFuture('¿Cuántas operaciones se ejecutaron ayer?'),false);
});
test('herramienta de diario distingue compras, mantenimientos, ventas modeladas y ausencia de cobertura',()=>{
 const tracks=Object.fromEntries(Array.from({length:64},(_,i)=>['IL-'+String(i+1).padStart(3,'0'),{
  status:'no_executed_actions_documented',sessions:[],prices:{},source_path:null,currency:null,source_sha256:null,
  coverage:{executions:0,modelled_week_close_sales:0,ledger_actions_excluding_week_close_proxy:0}
 }]));
 const action=(side,price_basis)=>({ticker:'TEST',side,reason_basis:side==='hold'?'inferred_position_continuity':'not_recorded',reason:'',evidence:null,price:null,quantity:null,signal_date:null,...(price_basis?{price_basis}:{})});
 tracks['IL-001'].sessions=[{date:'2026-11-27',actions:[action('buy'),action('hold')]}];
 tracks['IL-001'].coverage={executions:1,modelled_week_close_sales:0,ledger_actions_excluding_week_close_proxy:1};
 tracks['IL-002'].source_path='weekly_ml_daily_state/ledger.json';
 tracks['IL-002'].sessions=[{date:'2026-11-27',actions:[{...action('sell','historical_week_close_proxy'),price:10}]}];
 tracks['IL-002'].coverage={executions:1,modelled_week_close_sales:1,ledger_actions_excluding_week_close_proxy:0};
 const doc={schema:'midas_operations_audit_v1',purpose:'read_only_paper_decision_evidence',asof:'2026-11-27',tracks};
 const evidence=sessionEvidence(doc,'2026-11-27');
 assert.equal(evidence.rows.length,1);assert.equal(evidence.withSession,2);assert.equal(evidence.modelled,1);
 assert.equal(sessionEvidence(doc,'2026-11-27','IL-001').rows.length,1);
 assert.equal(sessionEvidence(doc,'2026-11-27','IL-002').rows.length,0);
 assert.throws(()=>sessionEvidence(doc,'2026-11-27','IL-099'));
 assert.match(sessionAnswer(evidence),/1 anotación/);assert.match(sessionAnswer(evidence),/cobertura es parcial/);
 assert.match(sessionAnswer(sessionEvidence(doc,'2026-11-26')),/no demuestra que hubiera cero/);
 assert.match(sessionAnswer(sessionEvidence(doc,'2026-11-28')),/llega hasta 2026-11-27/);
 tracks['IL-001'].coverage.executions=2;assert.throws(()=>sessionEvidence(doc,'2026-11-27'));
});
test('resumen de sesión compara solo cierres disponibles en el mismo grupo y periodo',async()=>{
 const [roster,dashboard,mapping]=await Promise.all([json('../data/competition-roster.json'),json('../strategy_state/dashboard.json'),json('../data/original-track-map.json')]);
 const original=verifyOriginalPaper(dashboard,mapping);
 const summary=sessionPerformance(roster,original,'2026-11-27');
 assert.match(summary,/2026-11-27/);assert.match(summary,/2026-11-25/);
 assert.match(summary,/ML semanal · vigente/);assert.match(summary,/no un ganador de todas las cohortes/);
 assert.match(sessionPerformance(roster,original,'2026-01-01'),/No hay suficientes cierres/);
 // Model the missing-close scenario independently of live ledger recovery.
 const genetic=original.bySlot.get('IL-012');
 assert.ok(genetic);
 const withoutClose={...original,bySlot:new Map(original.bySlot)};
 withoutClose.bySlot.set('IL-012',{...genetic,history:genetic.history.filter(p=>p.date!=='2026-11-27')});
 assert.match(sessionPerformance(roster,withoutClose,'2026-11-27','IL-012'),/No hay cierres suficientes/);
 const restored={...original,bySlot:new Map(original.bySlot)};
 restored.bySlot.set('IL-012',{...genetic,currency:'USD',history:[
  {date:'2026-11-25',nav:100000},{date:'2026-11-27',nav:100250}
 ]});
 const restoredAnswer=sessionPerformance(roster,restored,'2026-11-27','IL-012');
 assert.match(restoredAnswer,/\+0,25 %/);assert.match(restoredAnswer,/2026-11-25.*2026-11-27/);
 assert.match(sessionPerformance(roster,original,'2026-11-27','IL-021'),/\+3,31 %/);
});
test('recupera la empresa y la estrategia exactas sin mezclar identificadores', () => {
  assert.match(retrieve('¿Qué dice la tesis de Palantir?',corpus)[0].title,/PLTR/);
  assert.deepEqual(retrieve('¿Qué es IL-001?',corpus).map(x=>x.title),['IL-001 · SPY · benchmark']);
});
test('no inventa una fuente cuando no hay coincidencias', () => {
  assert.deepEqual(retrieve('ornitorrinco',corpus),[]);
});
test('muestra la fuente literal solo para un identificador inequívoco', () => {
  assert.match(exactSource('¿Qué es IL-001?',corpus).title,/IL-001/);
  assert.match(exactSource('¿Qué dice Palantir Technologies?',corpus).title,/PLTR/);
  assert.match(exactSource('¿Qué dice Palantir?',corpus).title,/PLTR/);
  assert.equal(exactSource('¿Qué es MIDAS?',corpus),null);
});
test('rechaza datos que no cumplen el esquema esperado', () => {
  assert.throws(()=>buildCorpus({entries:[]},{records:[]}),/incompatibles/);
});
test('reconoce la pregunta del usuario y distingue las peticiones de rentabilidad', () => {
  for(const question of ['Que algoritmos están compitiendo?', '¿Qué estrategias compiten actualmente?', '¿Cuáles son los algoritmos activos?'])
    assert.equal(isCompetitionListQuestion(question),true,question);
  for(const question of ['¿Qué es IL-001?', '¿Qué algoritmo es el mejor?', '¿Qué estrategias tienen mayor rentabilidad?'])
    assert.equal(isCompetitionListQuestion(question),false,question);
});
test('describe exactamente la cohorte vigente y separa GS Quant', async () => {
  const roster=await json('../data/competition-roster.json'),gs=await json('../data/gs-quant-paper.json');
  const answer=competitionAnswer(roster,null,gs);
  assert.match(answer,/28 estrategias y referencias/);
  assert.match(answer,/IL-068 Ichimoku semanal/);
  assert.match(answer,/IL-057 Ichimoku diario/);
  assert.match(answer,/IL-010 Equiponderación 503/);
  assert.match(answer,/IL-044 Algoritmo genético/);
  assert.doesNotMatch(answer,/IL-001|IL-028|IL-036|IL-045|IL-R001/);
  assert.match(answer,/cohorte prospectiva GS Quant/);
  assert.match(answer,/GS-05 Multifactor cuantitativo/);
  assert.match(answer,/GS-SPY Referencia SPY/);
  assert.match(competitionAnswer(roster,null,null),/GS Quant adicional no se ha podido comprobar/);
  assert.throws(()=>competitionAnswer({schema:'incorrecto',entries:[]},null,null));
});

test('sala de trading y terminal: documentación operacional recuperable',()=>{
  for(const q of ['¿Cómo funciona la sala de trading?','sala trading','¿Qué es el terminal de análisis?','¿Dónde veo las órdenes previstas?','¿El diario se actualiza cada 30 segundos?']){
    assert.match(selectSources(q,corpus).sources[0].title,/Sala de trading/,q);
  }
  assert.match(structuredAnswer(selectSources('sala de trading',corpus).exact),/No se envían órdenes reales/);
});
test('la tesis exacta se puede explicar y conserva valores históricos',()=>{
  for(const q of ['explícame la tesis de Adobe','ADBE','tesis de Adobe Inc.','valoración de Adobe','qué riesgos tiene Adobe','precio de referencia Adobe','escenario base de Adobe','escenario alcista de Adobe','escenario bajista Adobe','CAGR Adobe']){
    const x=selectSources(q,corpus);
    assert.equal(x.exact.record.ticker,'ADBE',q);
    assert.equal(x.raw,false,q);
    assert.match(structuredAnswer(x.exact),/hipótesis históricas/);
  }
  const doc=selectSources('tesis Adobe',corpus).exact;
  assert.ok(structuredAnswer(doc).includes(new Intl.NumberFormat('es-ES',{maximumFractionDigits:4}).format(doc.record.baseTarget)));
});
test('memoria de entidad y petición explícita de fuente',()=>{
  for(const q of ['¿Y los riesgos?','¿Y su rentabilidad?','¿Sus factores de crecimiento?','¿Qué riesgos tiene?','¿Y el escenario base?','Profundiza en la valoración']){
    assert.equal(selectSources(q,corpus,'ADBE').exact.record.ticker,'ADBE',q);
  }
  assert.equal(selectSources('tesis de Palantir',corpus,'ADBE').exact.record.ticker,'PLTR');
  for(const q of ['texto original de Adobe','registro original Adobe','fragmento original Adobe','Adobe sin resumir','Adobe literal'])assert.equal(wantsRaw(q),true);
  assert.equal(contextualQuery('ornitorrinco','ADBE'),'ornitorrinco');
  assert.equal(selectSources('ornitorrinco',corpus,'ADBE').sources.length,0);
});
test('informe ampliado solo si supera el contrato público',()=>{
  const roster={schema:'idea_lab_strategy_coverage_v1',entries:[]},theses={schema:'midas_public_theses_v1',records:[{ticker:'TEST',company:'Test Company'}]};
  const reports={schema:'midas_canonical_web_reports_v1',reports:[{ticker:'TEST',publication_gate:'approved',source_text:'Supuestos de valoración: flujo de caja de referencia.'}]};
  const c=buildCorpus(roster,theses,reports);
  assert.equal(selectSources('valoración TEST',c).sources.length,2);
  assert.equal(selectSources('tesis TEST',c).sources.length,1);
  reports.reports[0].publication_gate='pending';
  assert.equal(selectSources('valoración TEST',buildCorpus(roster,theses,reports)).sources.length,1);
});

test('las consultas de cifras y seguimiento devuelven el dato pertinente',()=>{
  const adobe=selectSources('Adobe',corpus).exact;
  const base=structuredAnswer(adobe,'¿Y el escenario base?');
  assert.match(base,/Base:/);
  assert.doesNotMatch(base,/Alcista:/);
  assert.match(structuredAnswer(adobe,'¿Qué riesgos tiene?'),/Riesgos de Adobe/);
  assert.match(structuredAnswer(adobe,'precio de referencia'),/No es una cotización actual/);
});

test('preguntas coloquiales de clasificación no se envían al LLM',()=>{
 for(const q of ['q algoritmo va ganando?','¿Qué algoritmo es el mejor?','¿Quién va ganando?','¿Cuál es el líder?','¿Qué estrategia va primera?','¿Qué modelo es más rentable?'])assert.equal(competitionRankingIntent(q),'leader',q);
 for(const q of ['ranking de algoritmos','clasificación de estrategias','top 5 modelos'])assert.equal(competitionRankingIntent(q),'ranking',q);
 for(const q of ['¿Cuál va último por rentabilidad acumulada?','¿Qué estrategia ha quedado última en la competición?'])assert.equal(competitionRankingIntent(q),'worst',q);
 for(const q of ['¿Qué algoritmo gana hoy?','¿Qué estrategia tiene mejor rentabilidad diaria?'])assert.equal(competitionRankingIntent(q),'day',q);
 for(const q of ['¿Cuál es la tesis de Adobe?','¿Qué rentabilidad tiene IL-012?','¿Qué algoritmos están compitiendo?','¿Cómo funciona la sala de trading?'])assert.equal(competitionRankingIntent(q),null,q);
});
test('clasificación usa las mismas fuentes públicas y excluye las cohortes retiradas',async()=>{
 const roster=await json('../data/competition-roster.json');
 const fromFile=async url=>json(url.startsWith('https:')?'../strategy_state/dashboard.json':url);
 const fromText=async url=>readFile(new URL(url,import.meta.url),'utf8');
 const evidence=await fetchRankingEvidence(roster,fromFile,fromText);
 assert.ok(evidence.original,'diario original válido');
 const rows=leaderboardRows(roster,evidence);
 assert.ok(rows.length>0);
 assert.ok(rows.every((row,i)=>i===0||rows[i-1].record.return_pct>=row.record.return_pct));
 assert.match(rankingAnswer(roster,evidence),new RegExp(rows[0].id));
 assert.match(rankingAnswer(roster,evidence),/Capital simulado/);
 assert.match(rankingAnswer(roster,{...evidence,partial:true}),/no puedo verificar la clasificación completa/);
 assert.match(rankingAnswer(roster,evidence,'day'),/periodos diferentes/);
 assert.equal(leaderboardRows(roster,{}).length,0);
 assert.match(rankingAnswer(roster,{}),/No hay resultados/);
});

const mappedCorpus=buildCorpus(await json('../data/competition-roster.json'),await json('../data/public-theses.json'),null,await json('../data/original-track-map.json'));
const page=id=>({type:'strategy',id});
test('benchmark determinista de contexto y fichas: 36 preguntas, sin generación simulada',()=>{
 const cases=[
 ['que hace ese algoritmo?','IL-012',null,'IL-012'],
 ['qué hace ese algoritmo','IL-012',null,'IL-012'],
 ['cual es la formula de ese algoritmo?','IL-012',null,'IL-012'],
 ['¿cuál es su fórmula?','IL-012',null,'IL-012'],
 ['¿Cómo funciona ese modelo?','IL-012',null,'IL-012'],
 ['¿Y sus reglas?','IL-012',null,'IL-012'],
 ['¿Sus parámetros?','IL-012',null,'IL-012'],
 ['¿Qué riesgos tiene?','IL-012',null,'IL-012'],
 ['¿Cuál es su rentabilidad?','IL-012',null,'IL-012'],
 ['¿Cómo funciona?','IL-012',null,'IL-012'],
 ['¿Qué hace?','IL-012',null,'IL-012'],
 ['¿Qué hace este algoritmo?',null,page('IL-012'),'IL-012'],
 ['¿Qué hace este algoritmo?','IL-044',page('IL-012'),'IL-012'],
 ['¿Qué hace ese algoritmo?','IL-012',page('IL-044'),'IL-012'],
 ['¿Qué hace IL-044?','IL-012',page('IL-012'),'IL-044'],
 ['¿Y el IL-044?','IL-012',page('IL-012'),'IL-044'],
 ['¿Cuál es la fórmula de IL-022?','IL-012',page('IL-012'),'IL-022'],
 ['¿Cómo funciona IL-025?',null,page('IL-012'),'IL-025'],
 ['¿Cuál es la fórmula de IL-026?',null,null,'IL-026'],
 ['¿Qué hace ese algoritmo?',null,page('IL-022'),'IL-022'],
 ['¿Qué hace este algoritmo?',null,page('IL-044'),'IL-044'],
 ['¿Cuál es su fórmula?',null,page('IL-025'),'IL-025'],
 ['¿Y sus riesgos?','ADBE',null,'ADBE'],
 ['¿Cuál es su fórmula?','IL-044',null,'IL-044'],
 ['¿Qué hace IL-012?',null,null,'IL-012'],
 ['¿Qué hace ese algoritmo?',null,null,null],
 ['¿Qué hace ese algoritmo?','ADBE',null,null],
 ['¿Qué hace IL-999?','IL-012',page('IL-012'),null],
 ['¿Qué hace IL-012 e IL-044?','IL-012',null,null],
 ['ornitorrinco','IL-012',null,null],
 ['¿Qué dice la tesis de Adobe?','IL-012',page('IL-012'),'ADBE'],
 ['¿Qué dice la tesis de Palantir?','ADBE',page('IL-012'),'PLTR'],
 ['¿Y los riesgos?','ADBE',page('IL-012'),'ADBE'],
 ['¿Qué hace esta estrategia?','IL-012',page('IL-025'),'IL-025'],
 ['¿Qué hace esta tesis?','IL-012',{type:'thesis',id:'ADBE'},'ADBE'],
 ['¿Qué hace ese algoritmo?','IL-044',null,'IL-044']
 ];
 assert.equal(cases.length,36);
 for(const [question,previous,context,id] of cases){
  const s=selectSources(question,mappedCorpus,previous,context);
  assert.equal(s.exact?.identity?.[0]||null,id,question+' / '+previous+' / '+JSON.stringify(context));
  if(id?.startsWith('IL-'))assert.ok(s.sources.every(x=>x.title.includes(id)),question);
 }
});
test('la ficha técnica comparte el registro de metodología y distingue dos genéticos',()=>{
 const query=(q,id)=>selectSources(q,mappedCorpus,id);
 const weekly=query('qué hace IL-068','IL-057');
 assert.match(technicalAnswer(weekly.exact,'qué hace IL-068'),/79 semanas/);
 assert.equal(weekly.exact.technical.sourceId,'classic_sp500_ichimoku_weekly_9_26_52');
 const daily=query('qué hace IL-057','IL-068');
 assert.match(technicalAnswer(daily.exact,'qué hace IL-057'),/79 sesiones/);
 const x=query('cual es la formula de ese algoritmo?','IL-012');
 const a=technicalAnswer(x.exact,'cual es la formula de ese algoritmo?');
 assert.match(a,/IL-012/);assert.match(a,/Fitness/);assert.match(a,/Formulación teórica de referencia/);
 assert.equal(x.sources[0].href,'../index.html?view=algorithm&algorithm=IL-012');
 assert.match(technicalAnswer(x.exact,'que hace ese algoritmo?'),/no reentrena/);
 const historical=query('qué hace IL-044','IL-012');
 assert.doesNotMatch(technicalAnswer(historical.exact,'qué hace IL-044'),/no reentrena|reglas congeladas/);
 assert.match(technicalAnswer(historical.exact,'qué hace IL-044'),/IL-044/);
 const missing=selectSources('que hace IL-012',corpus);
 assert.match(technicalAnswer(missing.exact,'que hace IL-012'),/No consta una ficha técnica/);
 assert.match(technicalAnswer(query('fórmula IL-025','IL-012').exact,'fórmula IL-025'),/cₜ/);
});
test('contexto de navegación solo de fichas válidas y no conserva una ficha al volver al ranking',()=>{
 const root='https://idealab2026.github.io/laboratorio-cuantitativo/index.html';
 assert.deepEqual(readPageContext(root+'?view=algorithm&algorithm=IL-012'),page('IL-012'));
 assert.equal(readPageContext(root+'?view=competition&algorithm=IL-012'),null);
 assert.equal(readPageContext(root+'?view=algorithm&algorithm=invalid'),null);
 assert.deepEqual(readPageContext(root+'?view=thesis&ticker=ADBE'),{type:'thesis',id:'ADBE'});
});
test('el resultado estructurado del ranking conserva la identidad que se ha respondido',async()=>{
 const roster=await json('../data/competition-roster.json');
 const fromFile=async url=>json(url.startsWith('https:')?'../strategy_state/dashboard.json':url);
 const fromText=async url=>readFile(new URL(url,import.meta.url),'utf8');
 const evidence=await fetchRankingEvidence(roster,fromFile,fromText);
 const leader=rankingEntity(roster,evidence);
 assert.ok(leader);assert.match(rankingAnswer(roster,evidence),new RegExp(leader.id));
 assert.equal(selectSources('que hace ese algoritmo?',mappedCorpus,leader).exact.identity[0],leader.id);
 assert.equal(rankingEntity(roster,evidence,'ranking'),null);
 assert.equal(rankingEntity(roster,evidence,'day'),null);
 assert.equal(rankingEntity(roster,{}),null);
});

test('el asistente fecha el precio de referencia del estudio y no la observación de seguimiento',()=>{
  const palantir=selectSources('tesis Palantir',corpus).exact;
  const price=structuredAnswer(palantir,'precio de referencia');
  assert.match(price,/192,07 USD \(2026-10-06\)/);
  assert.doesNotMatch(price,/2026-10-08/);
  const nve=selectSources('tesis NVEC',corpus).exact;
  assert.match(structuredAnswer(nve,'precio de referencia'),/97,62 USD \(2026-09-10\)/);
});

test('el asistente identifica los precios implícitos del estudio de actuadores',()=>{
 const novanta=selectSources('tesis NOVT',corpus).exact;
 assert.match(structuredAnswer(novanta,'escenario central'),/208,53 USD/);
 assert.match(structuredAnswer(novanta,'escenario central'),/precios implícitos son aproximados/);
});
