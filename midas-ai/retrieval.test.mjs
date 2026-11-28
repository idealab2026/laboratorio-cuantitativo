import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {buildCorpus,retrieve,exactSource,selectSources,structuredAnswer,contextualQuery,wantsRaw} from './retrieval.mjs';
import {isCompetitionListQuestion,competitionAnswer,competitionRankingIntent,leaderboardRows,rankingAnswer,fetchRankingEvidence,sessionIntent,sessionDate,sessionEvidence,sessionAnswer,sessionPerformance,asksForCertainFuture} from './competition.mjs';

import {verifyOriginalPaper} from '../src/original-paper.mjs';

const json = async path => JSON.parse(await readFile(new URL(path, import.meta.url)));
const corpus = buildCorpus(await json('../data/competition-roster.json'), await json('../data/public-theses.json'));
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
 assert.match(sessionPerformance(roster,original,'2026-11-27','IL-012'),/No hay cierres suficientes/);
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
  assert.match(answer,/35 estrategias y referencias/);
  assert.match(answer,/IL-010 Equiponderación 503/);
  assert.match(answer,/IL-044 Algoritmo genético/);
  assert.doesNotMatch(answer,/IL-001|IL-045|IL-R001/);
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
