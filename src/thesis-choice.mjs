import {build943,release943} from "./thesis-economics.mjs?v=cecc7dadaa14";
// The former HIMS branch is retained for reproducing the signed prior edition only.
// MIDAS 9.4.2 · No price, return target or prior exit multiple is an estimator input.
// USD millions and millions of shares. Source keys are explained in THESIS_RESEARCH_PROTOCOL.
const pos=x=>Number.isFinite(x)&&x>0;
const check=(condition,why)=>{if(!condition)throw Error("9.4 · "+why)};
const median=v=>{const a=v.filter(pos).sort((a,b)=>a-b),n=a.length;return n?(a[(n-1)>>1]+a[n>>1])/2:null};
export function evidence94(rows){
 const history=rows.filter(r=>r.p!=="REF");
 const observations=history.map(r=>{
  check(r.end<r.pub&&r.pub<r.date,"publicación y cierre no ordenados");
  return {period:r.p,year:Number(r.p.slice(0,4)),value:pos(r.ev)&&pos(r.n)?r.ev/r.n:null,
          margin:pos(r.sales)&&Number.isFinite(r.ebit)?r.ebit/r.sales:null};
 });
 const fy=observations.filter(r=>r.period.endsWith("Q4")&&pos(r.value));
 function pairs(lag){
  return fy.flatMap(a=>fy.filter(b=>b.year-a.year===lag).map(b=>({from:a.year,to:b.year,ratio:b.value/a.value})));
 }
 const annual=fy.map(r=>r.value);
 const recent=observations.slice(-4).map(r=>r.value).filter(pos);
 return {fy,annual,observations,recent,pairs1:pairs(1),pairs5:pairs(5),mean:annual.length?annual.reduce((s,v)=>s+v,0)/annual.length:null,
  positive:observations.filter(r=>pos(r.value)).length,median:median(annual),last:observations.at(-1)?.value};
}

// Evidence 5.6, historical_extension_inputs.json#derived.annual and G03 inputs.
// A temporary tax shield on acquired amortization is excluded from recurring cash.
export const hims94={
 ic:[176.465,612.173],tax:.25,amort:20,rate:.12,
 bear:{sales:3130,growth:[.06,.04,.03,.03,.03],costs:[57,27,10.5,7,8.5],da:118.03215828182401,capex:.035,wc:.15,sbc:.003,
       shares:397.76622948905265,net:489.7561395965572},
 base:{sales:3140,growth:[.18,.16,.14,.12,.10],costs:[58,26,10,6.5,7.5],da:176.94899956736003,capex:.045,wc:.075,sbc:.002,
       shares:286.9984162947325,net:760.423070531443+402.5},
 bull:{sales:3150,growth:[.28,.24,.22,.20,.18],costs:[60,24,9.5,6,7.5],da:244.5632270336,capex:.05,wc:.03,sbc:.0015,
       shares:267.0176598144255,net:402.5-(377.5344666372086-200)}
};
export function himsChoice(rows,key="base",assumptions=hims94){
 const e=evidence94(rows),c=assumptions[key],{rate,tax,amort,ic}=assumptions;
 const fy=[2024,2025].map(y=>rows.find(r=>r.p===y+"Q4"));
 check(fy.every(r=>pos(r?.ebit))&&ic[1]>ic[0]&&pos(rate),"falta capital o EBIT comparable");
 const ronic=(fy[1].ebit-fy[0].ebit)*(1-tax)/(ic[1]-ic[0]);
 // Before using a historical premium require matching horizons and sustainable reinvestment.
 // Never silently switch regimes on a data refresh.
 const reasons=[];
 if(!e.pairs5.length)reasons.push("sin pareja fiscal positiva a cinco años");
 if(!pos(e.last))reasons.push("último flujo normalizado no positivo");
 if(ronic<=rate)reasons.push("retorno incremental inferior a la tasa de contraste");
 check(reasons.length,"reabrir la evidencia de rentas antes de usar el régimen estacionario");
 const path=c.growth.reduce((a,g)=>[...a,a.at(-1)*(1+g)],[c.sales]);
 const sales=path.at(-1),margin=c.costs.reduce((a,x,i)=>a+(i?-x:x),0)/100;
 const ebit=sales*margin,working=(sales-path.at(-2))*c.wc,maintenance=sales*Math.min(.03,c.capex);
 const expansion=sales*c.capex-maintenance,stock=sales*c.sbc;
 const flow=ebit-Math.max(0,ebit)*tax+c.da-maintenance-stock-working;
 const economic=flow-expansion;
 const recurrent=(ebit+amort)*(1-tax)+(c.da-amort)-maintenance-stock;
 check([flow,economic,recurrent,ebit].every(pos),"flujos fuera del dominio de continuidad");
 const ev=recurrent/rate;
 const multiple=ev/flow;
 const persistence=pos(e.mean)?ev/(e.mean*economic):null;
 return {route:"stationary",key,e,rate,ronic,margin,ebit,sales,working,stock,maintenance,expansion,flow,economic,
  recurrent,ev,multiple,persistence,reasons,shares:c.shares,net:c.net};
}

// Inverse bridge with ordered option strikes. Nominal debt is subtracted once.
export function rights94(ev,net,shares,options=[]){
 check(Number.isFinite(ev)&&Number.isFinite(net)&&pos(shares),"puente incompleto");
 let paid=0,issued=0;
 for(const [qty,strike] of options){
  if(ev-net+paid<=strike*(shares+issued))break;
  paid+=qty*strike;issued+=qty;
 }
 return {paid,issued,price:Math.max(0,(ev-net+paid)/(shares+issued))};
}
export function himsCases(rows,options,inputs=hims94){
 return ["bear","base","bull"].map(key=>{
  const c=himsChoice(rows,key,inputs);
  return {...c,...rights94(c.ev,c.net,c.shares,options)};
 });
}

// Annual inputs are from the respective 9.2, 9.5 and 9.6 schedules.
// No use of d.model.price, d.model.multiple, implied values or prior targets.
export const choiceInputs={
 ADBE:{interest:100,tax:.22},
 PLTR:{growth:[.14,.13,.12,.11,.10],initialMargin:.50,finalMargin:.52,dilution:0,rate:.10,g:.03},
 MSFT:{explicit:717316,terminal:2896539},
 META:{explicit:397440,terminal:1259650},
 SYM:{operating:5175.2748293389905,cash:2344.2737852682753,claims:[688.4796611395584,25,578.8436142606117]},
 NAUT:{rate:.17,g:.02,transition:18.982169720827272,cash:28.621875,claims:57.2285970623223}
};
// Integer years in the transition. A fixed multiplication order avoids
// architecture-dependent last-bit differences in Math.pow and the signed ledger.
function annualFactor(base,years){
 if(!years)return 1;
 const half=annualFactor(base,Math.floor(years/2));
 return half*half*(years%2?base:1);
}
export function fade94(a){
 check(a.rate>a.g&&pos(a.initialMargin)&&pos(a.finalMargin)&&a.growth.length>0,"transición inválida");
 let level=1,pv=0;
 const path=a.growth.map((growth,i)=>{
  const t=i+1,margin=a.initialMargin+(a.finalMargin-a.initialMargin)*t/a.growth.length;
  level*=(1+growth)/(1+a.dilution);
  const cash=level*margin/a.initialMargin,discounted=cash/annualFactor(1+a.rate,t);
  pv+=discounted;
  return {t,growth,margin,cash,discounted};
 });
 const tail=path.at(-1).discounted*(1+a.g)/(a.rate-a.g);
 return {path,pv,tail,factor:pv+tail};
}
export function select94(ticker,rows,{flow,net,shares,options=[]},a=choiceInputs[ticker]){
 const e=evidence94(rows);
 let route,ev,detail={},multiple=null;
 switch(ticker){
 case "HIMS":{
  const {paths,facts,mandate}=build943(rows),b=paths[1];
  return {...b,route:"operating-transition",facts,mandate,e,paths,options:b.optionSchedule,version:release943};
 }
 case "ADBE":{
  // Dollar for dollar enterprise comparisons exclude after-tax net interest.
  check(e.recent.length===4&&e.annual.length>=4&&Math.max(...e.recent)<median(e.annual.slice(0,-1)),
    "revisar el régimen competitivo de Adobe");
  flow+=a.interest*(1-a.tax);
  multiple=median(e.recent);route="recent";break;
 }
 case "CAT":
  check(e.annual.length===5,"serie industrial incompleta");
  route="cycle";multiple=e.median;break;
 case "PLTR":
  check(e.positive<e.observations.length&&Math.max(...e.observations.map(x=>x.margin))<a.initialMargin,
   "revisar comparabilidad de márgenes y caja");
  route="fade";detail=fade94(a);multiple=detail.factor;break;
 case "MSFT":case "META":
  // Discounted, non-overlapping components of the 2031 enterprise value.
  check(rows.at(-2).cap>rows.at(-2).maint,"revisar carga de inversión");
  route="capital";ev=a.explicit+a.terminal;break;
 case "SYM":
  check(e.positive<e.observations.length,"revisar anticipos");
  route="advances";ev=a.operating;net=a.claims.reduce((x,y)=>x+y,0)-a.cash;break;
 case "NAUT":
  check(e.positive===0&&a.rate>a.g,"revisar lanzamiento y perpetuidad");
  route="launch";ev=Math.max(0,flow/(a.rate-a.g)-a.transition);net=a.claims-a.cash;break;
 default: throw Error("9.4 · falta una política de salida justificada para "+ticker);
 }
 check(pos(flow),"falta flujo terminal");
 if(multiple!==null)ev=multiple*flow;
 check(pos(ev),"valor de empresa sin identificar");
 return {route,e,detail,ev,multiple,implicit:multiple===null&&route!=="launch"?ev/flow:null,
   flow,net,shares,options,...rights94(ev,net,shares,options)};
}
