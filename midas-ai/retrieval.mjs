import {algorithmTheory} from '../src/algorithm-detail.mjs?v=202611270002';
// Public sources only. Retrieval and exact numeric summaries are independent of generation.
const stop = new Set('que es en de la el los las un una y por para con como del al se su qué cómo cuál cuáles me puedes sobre hay son sus dime informacion explicame explica explicacion cuentame funciona funcionamiento decir quiero saber'.split(' '));
function tokens(text) {
  return String(text).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase()
    .match(/il-\d{3}|[a-z0-9]+/g)?.filter(x => x.length > 1 && !stop.has(x)) ?? [];
}
export function buildCorpus(roster, theses, reports=null, mapping=null) {
  if (roster?.schema !== 'idea_lab_strategy_coverage_v1' || !Array.isArray(roster.entries) ||
      theses?.schema !== 'midas_public_theses_v1' || !Array.isArray(theses.records)) throw Error('Fuentes públicas incompatibles.');
  const documents = [{
    title: 'Qué es MIDAS', href: 'https://idealab2026.github.io/laboratorio-cuantitativo/',
    text: 'MIDAS es un proyecto de investigación de IDEA LAB. Estudia estrategias de inversión automatizada con operaciones simuladas y capital virtual y también el análisis fundamental de empresas cotizadas. Los escenarios y resultados deben interpretarse según su fuente y fecha; no constituyen asesoramiento de inversión.'
  }, {
    title: 'Registro de estrategias', href: '../data/competition-roster.json',
    text: `El registro institucional describe ${roster.expected} plazas de estrategias. ${roster.notice} Los estados y la disponibilidad se deben consultar por estrategia; una plaza en el catálogo no acredita resultados.`
  }];
  documents.push({
    title: 'Sala de trading · panel y terminal de análisis',
    identity: ['sala de trading','sala trading','terminal de análisis'],
    href: '../index.html?view=trading',
    text: 'La sala de trading muestra señales y órdenes previstas de carteras simuladas. No envía órdenes reales. Tiene dos vistas: Panel y Terminal de análisis. El diario se consulta y actualiza cada 30 segundos y los gráficos muestran cierres auditados. Puedes seleccionar sesión, algoritmos, fase de señales, ticker y tipo de señal. El plan de apertura distingue órdenes previstas, ejecuciones simuladas de la sesión y órdenes para la siguiente apertura. El botón Actualizar comprueba el diario. El reloj operativo muestra el estado de la sesión. Las señales, planes y ejecuciones paper no son operaciones reales ni garantía de rentabilidad.',
    concise: 'La sala de trading es el panel operativo de las carteras simuladas de MIDAS.\n\n1. Selecciona la sesión y los algoritmos que quieras consultar.\n2. En Panel puedes filtrar las señales por fase, ticker y tipo; verás planes de apertura y ejecuciones paper.\n3. En Terminal de análisis puedes consultar un algoritmo y sus gráficos de cierres auditados.\n\nEl diario se consulta cada 30 segundos y puedes actualizarlo manualmente. No se envían órdenes reales.'
  });
  // Match the site's public technical registry by its published track-to-slot map.
  // Never infer a specific implementation from the strategy name alone.
  const sourceIds=new Map();
  if(mapping&&typeof mapping==='object'&&!Array.isArray(mapping)){
    const pairs=Object.entries(mapping);
    const slots=new Set(roster.entries.map(e=>e.slot));
    if(pairs.length===slots.size&&new Set(pairs.map(([,slot])=>slot)).size===slots.size&&pairs.every(([id,slot])=>/^[a-z0-9_]+$/.test(id)&&slots.has(slot))){
      for(const [id,slot] of pairs)sourceIds.set(slot,id);
    }
  }
  for (const e of roster.entries) {
    if (!e.slot || !e.name) continue;
    const sourceId=sourceIds.get(e.slot);
    const method=sourceId?algorithmTheory(sourceId,e.group):null;
    const technical=method?{...method,sourceId,href:'../index.html?view=algorithm&algorithm='+encodeURIComponent(e.slot)}:null;
    // The historical genetic variant is not the frozen variant. The common
    // family formula is a reference, not its recovered exact rules.
    if(technical?.familyId==='genetic'&&!sourceId.includes('frozen')){
      technical.theory=technical.theory.split(' La versión congelada')[0];
      technical.signal='Las reglas específicas de esta variante histórica requieren su protocolo y código verificados.';
    }
    documents.push({title: `${e.slot} · ${e.name}`, identity: [e.slot], technical, href: '../data/competition-roster.json',
      kind:'strategy', record:e, text: `Estrategia ${e.slot}: ${e.name}. Grupo: ${e.group}. Estado del registro: ${e.record_status}; actividad: ${e.activity}. Última sesión: ${e.last_session ?? 'no disponible'}. Rentabilidad registrada: ${e.return_pct == null ? 'no disponible' : `${e.return_pct}%`}. Una posición en el catálogo no acredita por sí sola ejecución ni rentabilidad comparable.`});
  }
  for (const t of theses.records) {
    if (!t.ticker || !t.company) continue;
    const firstName = t.company.split(/\s+/)[0];
    documents.push({title: `${t.ticker} · ${t.company}`, identity: [t.ticker, t.company, ...(firstName.length >= 5 ? [firstName] : [])], href: '../data/public-theses.json',
      kind:'thesis', record:t, text: `Tesis histórica de ${t.company} (${t.ticker}), tema ${t.theme || 'no indicado'}. Fecha de estudio ${t.studyDate || 'no indicada'}. ${t.summary || ''} Riesgos: ${Array.isArray(t.risks) ? t.risks.join('; ') : t.risks || 'no indicados'}. Factores de crecimiento: ${t.drivers || 'no indicados'}. Los escenarios son hipótesis históricas, no cotizaciones actuales ni rentabilidades obtenidas. Publicación del archivo: ${theses.published_as_of || 'fecha no indicada'}.`});
  }
  if(reports?.schema==='midas_canonical_web_reports_v1' && Array.isArray(reports.reports)){
    for(const entry of reports.reports){
      if(entry.publication_gate!=='approved'||typeof entry.source_text!=='string') continue;
      const thesis=documents.find(d=>d.kind==='thesis'&&d.record.ticker===entry.ticker);
      if(!thesis) continue;
      thesis.report=entry.source_text;
      thesis.reportHref='../data/thesis-reports.json';
    }
  }
  return documents;
}
// Exact entity detection selects grounding; it does not bypass generation.
export function exactSource(query, docs) {
  const q = ` ${tokens(query).join(' ')} `;
  const matches = docs.filter(doc => doc.identity?.some(name => {
    const term = tokens(name).join(' ');
    return term && q.includes(` ${term} `);
  }));
  return matches.length === 1 ? matches[0] : null;
}
export function retrieve(query, docs, limit = 4) {
  const terms = [...new Set(tokens(query))];
  if (!terms.length) return [];
  const identifier = terms.find(term => /^il-\d{3}$/.test(term));
  const indexed = docs.map(doc => ({doc,title:new Set(tokens(doc.title)),body:new Set(tokens(doc.text))}));
  // Downweight generic words (e.g. "diario") relative to discriminating
  // terms such as "segundos" or "apertura". No external model is required.
  const weights = new Map(terms.map(term => [term,1+Math.log((indexed.length+1)/(1+indexed.filter(d=>d.title.has(term)||d.body.has(term)).length))]));
  const ranked = indexed.filter(d=>!identifier||d.title.has(identifier)).map(({doc,title,body})=>{
    const score = terms.reduce((sum,term)=>sum+weights.get(term)*((title.has(term)?2:0)+(body.has(term)?1:0)),0);
    return {doc,score};
  }).filter(x=>x.score>0).sort((a,b)=>b.score-a.score);
  return ranked.filter(x => x.score >= ranked[0].score / 2).slice(0, limit).map(x => x.doc);
}

const norm=s=>String(s).normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
// An acronym question is an explicit factual-definition request, not
// permission to guess an expansion from a loosely related passage.
// Keep documented definitions separate from an inferred interpretation.
export function definitionAnswer(question,docs){
  const original=String(question).normalize('NFD').replace(/[\u0300-\u036f]/g,'').trim().replace(/^[¿?\s]+/,'');
  const match=original.match(/^(?:que significa[n]?|que quiere[n]? decir|que se entiende por|que son|que es|cual es el significado d(?:e|el)|como se interpreta)\s+(?:(?:la|las|el|los)\s+)?(?:(siglas?|acronimos?|prefijos?|identificador(?:es)?|abreviaturas?)\s+(?:de\s+)?)?["'«“]?([a-z0-9-]+)(?=$|[\s?.,!:"'»”])/i);
  if(!match)return null;
  const raw=match[2], term=raw.toUpperCase();
  const glossary={
    IL:{
      text:'IL es el prefijo de los identificadores institucionales del catálogo de MIDAS, como IL-012 o IL-044. Coincide con las iniciales de IDEA LAB, pero la documentación pública consultada no define expresamente la expansión de la sigla. El número identifica una plaza del registro, no una rentabilidad ni una familia de modelos.',
      sources:[
        {title:'MIDAS · documentación institucional',href:'https://github.com/idealab2026/laboratorio-cuantitativo/blob/main/README.md',text:'MIDAS · Laboratorio cuantitativo de IDEA LAB. La nomenclatura es institucional y los ID son nuevos.'},
        {title:'Registro de estrategias',href:'../data/competition-roster.json',text:'El registro identifica las plazas de estrategia con códigos como IL-001; son identificadores del catálogo.'}
      ]
    },
    PAPER:{
      text:'En MIDAS, paper significa que las operaciones se simulan con capital virtual. No son operaciones reales de un bróker. Un resultado paper requiere evidencia de la sesión y no garantiza rentabilidad futura.',
      sources:[{title:'Sala de trading',href:'../index.html?view=trading',text:'La sala de trading muestra señales y órdenes previstas de carteras simuladas. No envía órdenes reales.'}]
    }
  };
  if(Object.hasOwn(glossary,term))return glossary[term];
  if(/^IL-\d{3}$/.test(term)){
    // Technical questions about a specific algorithm remain in the
    // existing grounded technical-answer path; only explicit ID meanings
    // are handled here.
    if(!match[1]&&!/^(que significa[n]?|que quiere[n]? decir|cual es el significado de)/i.test(original))return null;
    const doc=docs.find(d=>d.kind==='strategy'&&d.identity?.[0]===term);
    return doc?{text:term+' identifica la estrategia '+doc.record.name+' en el registro institucional. El código no describe por sí solo sus reglas ni su rendimiento.',sources:[doc]}:{text:'No consta ese identificador en el catálogo público consultado.',sources:[]};
  }
  if(!match[1]&&docs.some(d=>d.kind==='thesis'&&d.identity?.[0]===term)&&/^que (es|son)\b/i.test(original))return null;
  if(match[1]||(/^[A-Z][A-Z0-9-]{1,14}$/.test(raw)&&!['MIDAS','IDEA','LAB'].includes(term))){
    // Missing glossary coverage is not proof that the term has no meaning.
    return {text:'No dispongo de una definición verificada de «'+raw+'» en el glosario público de MIDAS. No puedo confirmar qué significa en este contexto.',sources:[]};
  }
  return null;
}
export function technicalIntent(question){
  const q=norm(question);
  if(/\b(formula|formulacion|ecuacion|matematic[ao]s?|fitness|funcion objetivo)\b/.test(q))return 'formula';
  if(/\b(reglas?|senal(?:es)?|entrada|salida|rebalanceo|parametros?|hiperparametros?|pesos)\b/.test(q))return 'rules';
  if(/\b(validacion|validar|sobreajuste|backtest|riesgos?)\b/.test(q))return 'validation';
  if(/\b(funciona\w*|funcionamiento|hace|hacen|teoria|fundamento|metodologia|explica\w*|que es|como es|describe\w*)\b/.test(q))return 'explain';
  return null;
}
export function readPageContext(href){
  try{
    const url=new URL(href);
    const view=url.searchParams.get('view');
    if(view==='algorithm'){
      const id=(url.searchParams.get('algorithm')||'').toUpperCase();
      return /^IL-\d{3}$/.test(id)?{type:'strategy',id}:null;
    }
    if(view==='thesis'){
      const id=(url.searchParams.get('ticker')||'').toUpperCase();
      return /^[A-Z0-9][A-Z0-9.-]{0,14}$/.test(id)?{type:'thesis',id}:null;
    }
  }catch{/* malformed URL */}
  return null;
}
function contextId(previous){return typeof previous==='string'?previous:previous?.id||'';}
export function referenceContext(question,docs,previous='',page=null){
  const q=norm(question).trim().replace(/^[¿?\s]+/,'');
  const ids=[...new Set((question.match(/\bIL-\d{3}\b/gi)||[]).map(s=>s.toUpperCase()))];
  const known=id=>docs.find(d=>d.identity?.[0]===id)||null;
  if(ids.length>1)return {doc:null,ambiguous:true};
  if(ids.length===1)return {doc:known(ids[0]),ambiguous:!known(ids[0])};
  const direct=exactSource(question,docs);
  if(direct)return {doc:direct,ambiguous:false};
  const deictic=/\b(este|esta|estos|estas|ese|esa|esos|esas|dicho|dicha|mismo|misma)\s+(algoritmo|estrategia|modelo|cartera|tesis|empresa)\b/;
  const pageFirst=/\b(este|esta|actual|de esta pagina)\b/.test(q);
  const anaphoric=deictic.test(q)||/^(y\b|sus\b|su\b|eso\b|ese\b|esa\b|el mismo\b|la misma\b|amplia\b|profundiza\b|que riesgos\b|cuales son los riesgos\b|que rentabilidad\b)/.test(q)||/\b(su|sus)\s+(formula|reglas|riesgos|rentabilidad|funcionamiento|parametros|resultados)\b/.test(q)||/^(como funciona|que hace|cual es la formula|cual es su formula|que formula tiene|como se calcula|explicamelo|explicala|explicalo|en que consiste)\??$/.test(q);
  const pageDoc=known(page?.id),prevDoc=known(contextId(previous));
  if(anaphoric){
    const type=/\b(algoritmo|estrategia|modelo|cartera)\b/.test(q)?'strategy':/\b(tesis|empresa)\b/.test(q)?'thesis':null;
    const acceptable=d=>d&&(!type||d.kind===type);
    const candidate=(pageFirst&&acceptable(pageDoc)?pageDoc:null)||(acceptable(prevDoc)?prevDoc:null)||(acceptable(pageDoc)?pageDoc:null);
    return {doc:candidate||null,ambiguous:!candidate};
  }
  // An unqualified technical question on an open fiche has a page anchor,
  // but do not override explicit entities or unrelated free-text questions.
  if(pageDoc&&/^(que hace|como funciona|cual es (la |su )?formula|explica (el |la )?(algoritmo|estrategia|modelo|tesis)|cuales son (las |sus )?reglas)\b/.test(q))return {doc:pageDoc,ambiguous:false};
  return {doc:null,ambiguous:false};
}
export function contextualQuery(question, previous){
  const q=norm(question).trim().replace(/^[¿?\s]+/,'');
  if(!previous||!(/^(y\b|sus\b|su\b|eso\b|ese\b|esa\b|el mismo\b|la misma\b|amplia\b|profundiza\b|que riesgos\b|cuales son los riesgos\b|que rentabilidad\b)/.test(q)||/\b(este|esta|ese|esa|dicho|dicha)\s+(algoritmo|estrategia|modelo|cartera|tesis|empresa)\b/.test(q)||/\b(su|sus)\s+(formula|reglas|riesgos|rentabilidad|funcionamiento|parametros)\b/.test(q)))return question;
  return contextId(previous)+' '+question;
}
export function technicalAnswer(doc,question){
  const intent=technicalIntent(question);
  if(doc?.kind!=='strategy'||!intent)return '';
  const t=doc.technical;
  const title=doc.identity[0]+' · '+doc.record.name;
  if(!t)return title+'\nNo consta una ficha técnica verificable en las fuentes disponibles. No atribuyo una fórmula o reglas sin documentación.';
  const chunks=[title];
  if(intent==='formula')chunks.push('Formulación matemática de referencia:\n'+t.equation);
  else if(intent==='rules')chunks.push('Reglas y señales:\n'+t.signal);
  else if(intent==='validation')chunks.push('Control científico:\n'+t.validation);
  else chunks.push(t.theory,'Reglas y señales:\n'+t.signal);
  chunks.push(t.scope);
  return chunks.join('\n\n');
}
export function wantsRaw(question){
  return /\b(literal|fragmento original|texto original|registro original|sin resumir)\b/.test(norm(question));
}
const number=v=>typeof v==='number'&&Number.isFinite(v)?new Intl.NumberFormat('es-ES',{maximumFractionDigits:4}).format(v):'no disponible';
export function structuredAnswer(doc,question=''){
  if(!doc)return '';
  if(doc.concise)return doc.concise;
  const t=doc.record;
  if(doc.kind==='thesis'&&t){
    const currency=t.currency||'moneda no indicada';
    const line=(name,target,cagr)=>name+': '+number(target)+' '+currency+'; CAGR estimado '+number(cagr)+(typeof cagr==='number'?' %':'');
    const q=norm(question);
    if(/\b(riesgos|amenazas)\b/.test(q)&&!(/\b(tesis|resumen|explicame)\b/.test(q)))return 'Riesgos de '+t.company+' según la tesis del '+(t.studyDate||'fecha no indicada')+': '+(Array.isArray(t.risks)?t.risks.join('; '):t.risks||'no indicados')+'.';
    if(/\b(factores|drivers|catalizadores)\b/.test(q)&&!(/\b(tesis|resumen)\b/.test(q)))return 'Factores de crecimiento de '+t.company+': '+(t.drivers||'no indicados')+'.';
    if(/\b(escenario|cagr|objetivo|target)\b/.test(q)&&!(/\b(tesis|resumen)\b/.test(q))){
      const lines=[];
      if(/\b(bajista|bear)\b/.test(q))lines.push(line('Bajista',t.bearTarget,t.bearCagr));
      if(/\b(base|central)\b/.test(q))lines.push(line('Base',t.baseTarget,t.baseCagr));
      if(/\b(alcista|bull)\b/.test(q))lines.push(line('Alcista',t.bullTarget,t.bullCagr));
      if(!lines.length)lines.push(line('Bajista',t.bearTarget,t.bearCagr),line('Base',t.baseTarget,t.baseCagr),line('Alcista',t.bullTarget,t.bullCagr));
      return t.company+' · escenarios de la tesis histórica:\n'+lines.join('\n')+'\nSon hipótesis, no resultados realizados.';
    }
    if(/\bprecio de referencia\b/.test(q)&&!(/\b(tesis|resumen)\b/.test(q)))return t.company+': '+number(t.referencePrice)+' '+currency+' ('+(t.priceDate||'fecha no indicada')+'). No es una cotización actual.';
    return [
      'Tesis histórica de '+t.company+' ('+t.ticker+'), estudiada el '+(t.studyDate||'fecha no indicada')+'. Tema: '+(t.theme||'no indicado')+'.',
      'Precio de referencia: '+number(t.referencePrice)+' '+currency+' ('+(t.priceDate||'fecha no indicada')+').',
      'Escenarios de valoración:\n'+line('Bajista',t.bearTarget,t.bearCagr)+'\n'+line('Base',t.baseTarget,t.baseCagr)+'\n'+line('Alcista',t.bullTarget,t.bullCagr),
      'Factores de crecimiento: '+(t.drivers||'no indicados')+'.',
      'Riesgos: '+(Array.isArray(t.risks)?t.risks.join('; '):t.risks||'no indicados')+'.',
      'Estado: '+(t.thesisStatus||t.valuationStatus||'no indicado')+'. Son hipótesis históricas, no rentabilidades realizadas ni precios actuales.'
    ].join('\n\n');
  }
  if(doc.kind==='strategy'&&t){
    return 'Estrategia '+t.slot+' · '+t.name+'\nGrupo: '+t.group+'\nEstado: '+t.record_status+' / '+t.activity+'\nÚltima sesión: '+(t.last_session||'no disponible')+'\nRentabilidad registrada: '+number(t.return_pct)+(typeof t.return_pct==='number'?' %':'')+'\nLa presencia en el catálogo no acredita ejecución ni comparabilidad.';
  }
  return '';
}
export function selectSources(question,docs,previous='',page=null){
  const resolved=referenceContext(question,docs,previous,page);
  if(resolved.ambiguous)return {query:question,exact:null,sources:[],raw:false,ambiguous:true};
  const exact=resolved.doc;
  const query=exact?exact.identity[0]+' '+question:question;
  let sources=exact?[exact]:retrieve(query,docs);
  if(exact?.technical&&technicalIntent(question)){
    const t=exact.technical;
    sources=[{title:exact.identity[0]+' · ficha técnica pública',href:t.href,text:[t.theory,t.equation,t.signal,t.validation,t.scope].join('\n\n'),identity:exact.identity}];
  }
  if(exact?.report && /\b(metodologia|supuesto|supuestos|valoracion|detalle|modelo|dcf|multiplo|multiplo[s]?|fundamento|profundiza)\b/.test(norm(question))){
    const terms=new Set(tokens(question));
    const chunks=exact.report.match(/[\s\S]{1,1400}/g)||[];
    const ranked=chunks.map((text,i)=>({text,i,score:tokens(text).filter(w=>terms.has(w)).length})).sort((a,b)=>b.score-a.score).slice(0,2);
    sources=sources.concat(ranked.map(c=>({title:exact.record.ticker+' · informe público, fragmento '+(c.i+1),href:exact.reportHref,text:c.text})));
  }
  return {query,exact,sources,raw:wantsRaw(question)};
}
