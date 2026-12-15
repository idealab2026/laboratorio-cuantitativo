// MIDAS 9.4.6 · Research companion. The signed 9.4.5 ledgers are immutable.
// Amounts and shares use the same scale. Rates in the model are fractions.
const finite = Number.isFinite;
function requireValue(ok, message) {
  if (!ok) throw new RangeError(message);
}
function epoch(date) {
  const ms = Date.parse(date + "T00:00:00Z");
  requireValue(/^\d{4}-\d{2}-\d{2}$/.test(date) && finite(ms) &&
    new Date(ms).toISOString().slice(0, 10) === date, "Fecha inválida");
  return ms;
}
export function tenor(start, end) {
  const years = (epoch(end) - epoch(start)) / 31557600000;
  requireValue(years > 0, "Plazo no positivo");
  return years;
}
const mean = xs => xs.length ? xs.reduce((sum, x) => sum + x, 0) / xs.length : null;
function quantile(sorted, q) {
  if (!sorted.length) return null;
  const i = q * (sorted.length - 1), l = Math.floor(i);
  return sorted[l] + (i - l) * (sorted[Math.ceil(i)] - sorted[l]);
}
export function distribution(values) {
  const xs = values.filter(x => finite(x) && x > 0).sort((a,b) => a-b);
  const [p10,p25,p50,p75,p90] = [.1,.25,.5,.75,.9].map(p => quantile(xs,p));
  return {n:xs.length, excluded:values.length-xs.length, mean:mean(xs),p10,p25,p50,p75,p90};
}

// Contiguous fiscal quarters. Keep gaps in place, never compress time by filtering.
export function walkForward(observations, lag, minimum = 4) {
  requireValue(Number.isInteger(lag) && lag > 0 && Number.isInteger(minimum) && minimum >= 1,
    "Ventana o desfase inválido");
  const errors = {last:[], expandingMean:[], expandingMedian:[], recentMedian:[]};
  const cuts = [];
  for (let i=minimum-1; i+lag < observations.length; i++) {
    const actual = observations[i+lag], known = observations.slice(0,i+1);
    const all = distribution(known), recent = distribution(known.slice(-4));
    if (!(finite(actual) && actual>0) || all.n<minimum || recent.n<Math.min(4,minimum) ||
        !finite(known.at(-1)) || known.at(-1)<=0) continue;
    const predictions = {last:known.at(-1), expandingMean:all.mean,
      expandingMedian:all.p50, recentMedian:recent.p50};
    for (const [k,p] of Object.entries(predictions)) errors[k].push(p - actual);
    cuts.push({origin:i, destination:i+lag, actual, predictions});
  }
  return {lag,n:cuts.length,cuts, scores:Object.fromEntries(Object.entries(errors)
    .map(([k,x]) => [k,{mae:mean(x.map(Math.abs)),bias:mean(x)}]))};
}

// A rule sees neither the hurdle nor the current purchase price nor the DCF.
export function marketRule(history, rule) {
  requireValue(rule && rule.reason?.trim(), "Falta la justificación de la regla");
  const h = history.map(o=>o.multiple);
  const summary = distribution(h);
  if (rule.type==="withhold") return {selected:null,summary};
  let selected;
  if (rule.type==="documented") selected=rule.value;
  else if (rule.type==="recent") {
    requireValue(Number.isInteger(rule.count) && rule.count>0,"Periodo inválido");
    const subset=distribution(h.slice(-rule.count));
    selected=subset.n===rule.count ? subset.p50 : null;
  } else if (rule.type==="regime") {
    requireValue(finite(rule.cutoff) && Number.isInteger(rule.minimum) && rule.minimum>0,
      "Falta la condición de comparabilidad");
    const subset=distribution(history.filter(o=>finite(o.intensity) && o.intensity>=rule.cutoff)
      .map(o=>o.multiple));
    selected=subset.n>=rule.minimum ? subset.p50 : null;
  } else throw new RangeError("Regla de mercado no reconocida");
  requireValue(selected===null || (finite(selected) && selected>0), "Múltiplo inválido");
  return {selected,summary};
}

// Positive netCash adds to enterprise value. Net-settled awards are accounted for once.
export function equityBridge({netCash,shares,rights=[]}) {
  requireValue(finite(netCash) && finite(shares) && shares>0,"Balance o acciones inválidos");
  const tranches = rights.map(([q,k])=>{
    requireValue(finite(q)&&q>=0&&finite(k)&&k>=0,"Derechos inválidos");
    return [q,k];
  }).sort((a,b)=>a[1]-b[1]);
  return {
    price(ev) {
      if (!finite(ev)) return null;
      let equity=ev+netCash, count=shares;
      if (equity<=0) return null;
      for (const [q,k] of tranches) {
        if (equity/count<=k) break;
        equity+=q*k; count+=q;
      }
      return equity/count;
    },
    enterprise(price) {
      requireValue(finite(price)&&price>=0,"Precio inválido");
      return price*shares-netCash+tranches.reduce((v,[q,k])=>v+q*Math.max(0,price-k),0);
    }
  };
}

// FCFFs are annual, first at T+1. terminalFlow is the first cash flow after the path.
export function economicExit({flows,wacc,g,terminalFlow}) {
  requireValue(Array.isArray(flows)&&flows.every(finite)&&finite(terminalFlow)&&terminalFlow>0,
    "Flujos de continuidad inválidos");
  requireValue(finite(wacc)&&finite(g)&&wacc>g&&g>-1,"WACC debe superar el crecimiento estable");
  const explicit=flows.reduce((s,f,i)=>s+f/(1+wacc)**(i+1),0);
  const residual=terminalFlow/(wacc-g)/(1+wacc)**flows.length;
  const ev=explicit+residual;
  requireValue(finite(ev) && ev>0, "Continuidad no interpretable");
  return {explicit,residual,ev,residualWeight:residual/ev};
}

function datedFlows(entries,start,end) {
  let prev=epoch(start);
  return entries.map(([date,amount])=>{
    const time=epoch(date);
    requireValue(finite(amount)&&time>prev&&time<=epoch(end),"Flujos fuera del horizonte o repetidos");
    prev=time;
    return {years:tenor(start,date),amount};
  });
}
function grossIRR(price,exit,years,dates) {
  if (dates===null || exit===null) return null;
  const f=r=>exit/(1+r)**years+dates.reduce((s,d)=>s+d.amount/(1+r)**d.years,0)-price;
  let lo=-.999999,hi=1;
  while (f(hi)>0 && hi<1e6) hi*=2;
  if (f(lo)<0 || f(hi)>0) return null;
  for(let i=0;i<80;i++){
    const mid=(lo+hi)/2;
    if(f(mid)>0) lo=mid; else hi=mid;
  }
  return (lo+hi)/2;
}
export function project(input,scenario,settings={}) {
  const {start,end,history,rule}=input;
  const years=tenor(start,end),price=settings.price??input.price,hurdle=settings.hurdle??.15;
  requireValue(finite(price)&&price>0&&finite(hurdle)&&hurdle>=0,"Precio o exigencia inválidos");
  let previous=-Infinity;
  for(const obs of history) {
    const stamp=epoch(obs.date);
    requireValue(stamp>previous&&stamp<=epoch(start),"Historial repetido, desordenado o futuro");
    if(obs.published) requireValue(epoch(obs.published)<=stamp,"Cotización anterior al dato");
    previous=stamp;
  }
  const decision=marketRule(history,rule);
  const required=price*(1+hurdle)**years;
  const common={years,price,hurdle,required,decision};
  if(scenario.viable!==true) return {...common,status:"suspended",market:null,economic:null,
    constant:null,reverse:null,present:null,requiredMultiple:null};
  const bridge=equityBridge(scenario);
  const dividends=scenario.dividends==null?null:datedFlows(scenario.dividends,start,end);
  requireValue(!dividends || dividends.every(d=>d.amount>=0),"Dividendo negativo");
  function describe(ev) {
    const exit=bridge.price(ev);
    if(exit===null) return null;
    return {ev,exit,annual:(exit/price)**(1/years)-1,five:(exit/price)**.2-1,
      entry:exit/(1+hurdle)**years,irr:grossIRR(price,exit,years,dividends)};
  }
  const valid=finite(scenario.metric)&&scenario.metric>0;
  const byMultiple=m=>valid&&finite(m)&&m>0?describe(m*scenario.metric):null;
  const market=byMultiple(decision.selected),constant=byMultiple(input.currentMultiple);
  const requiredMultiple=valid?bridge.enterprise(required)/scenario.metric:null;
  const dcf=scenario.dcf;
  const result=dcf?economicExit(dcf):null;
  const economic=result?describe(result.ev):null;
  const implied=valid&&economic?result.ev/scenario.metric:null;
  // A user stress never changes the reference decision.
  const stress=byMultiple(settings.multiple);
  let present=null,reverse=null;
  if(scenario.today && dcf) {
    const today=scenario.today, now=equityBridge(today);
    const interim=datedFlows(today.flows,start,end);
    requireValue(interim.length>0&&interim.at(-1).years===years,"Faltan flujos hasta la salida");
    const pv=interim.reduce((s,d)=>s+d.amount/(1+dcf.wacc)**d.years,0);
    const factor=(1+dcf.wacc)**years;
    present=now.price(pv+result.ev/factor);
    // Implied sustainable FCFF at the observed price, holding g, WACC and interim flows fixed.
    const expectedEV=(now.enterprise(price)-pv)*factor;
    const needed=(expectedEV-result.explicit)*(dcf.wacc-dcf.g)*(1+dcf.wacc)**dcf.flows.length;
    reverse={expectedEV,terminalFlow:needed>0?needed:null,ratio:needed>0?needed/dcf.terminalFlow:null};
  }
  const crossing=market&&economic?(market.exit>=required)!==(economic.exit>=required):null;
  return {...common,market,economic,constant,stress,implied,result,present,reverse,crossing,
    status:!market?"insufficient":!economic?"market-only":crossing?"conditional":"comparable",
    requiredMultiple:requiredMultiple>0?requiredMultiple:null};
}

// How much recurring cash at T+n+1 would make a specified exit EV sustainable?
export function exitRequirement(result,dcf,targetEV) {
  if(!result || !dcf || !finite(targetEV) || targetEV<=0) return null;
  const amount=(targetEV-result.explicit)*(dcf.wacc-dcf.g)*(1+dcf.wacc)**dcf.flows.length;
  return amount>0?{amount,ratio:amount/dcf.terminalFlow}:null;
}

export function evaluateCohort(records) {
  const identities=new Set();
  return records.map(r=>{
    requireValue(/^[A-Z0-9.\-]{1,14}$/.test(r.ticker) && !identities.has(r.ticker),"Ticker inválido o repetido");
    identities.add(r.ticker);
    requireValue(/^[A-Z]{3}$/.test(r.currency)&&r.metric?.trim()&&r.locator?.trim()&&r.source?.trim(),
      "Falta la métrica, divisa o procedencia");
    requireValue([3,4].includes(r.cases.length),"Faltan escenarios");
    const cases=r.cases.map(s=>project(r,s));
    const multiples=r.history.map(x=>x.multiple);
    return {ticker:r.ticker,start:r.start,end:r.end,currency:r.currency,metric:r.metric,cases,
      tests:[4,8,12,20].map(lag=>walkForward(multiples,lag))};
  });
}
