import test from "node:test";
import {runInNewContext} from "node:vm";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {review94,renderCashReview,series94,exit94} from "../src/thesis-cash.mjs";
import {THESIS_FRAMEWORK,THESIS_DOWNLOADS} from "../src/thesis-report.mjs";
const read=p=>readFileSync(new URL("../"+p,import.meta.url),"utf8");
const check=(actual,expected)=>assert.ok(Number.isFinite(actual)&&Math.abs(actual-expected)<1e-5,String(actual)+" != "+expected);
test("Finishing a delayed SEC load refreshes the catalogue and leaves a thesis reader mounted",async()=>{
 const source=read("src/site.mjs");
 const loader=source.slice(source.indexOf("async function loadSecFilings()"),source.indexOf("async function loadOfficialYield()"));
 for(const view of ["thesis","theses"])for(const ok of [true,false]){
  let count=0,finish;
  const state={data:{},view};
  const loading=runInNewContext(loader+"\nloadSecFilings()",{
   state,render:()=>count++,verifySecFilings:()=>({status:"verified_filings"}),
   fetch:()=>new Promise(resolve=>{finish=()=>resolve({ok,json:async()=>({})})})
  });
  assert.equal(count,0);
  finish();
  await loading;
  assert.equal(state.secStatus,ok?"ok":"unavailable");
  assert.equal(count,view==="theses"?1:0);
 }
});
const ids=["sales_cash_ltm","cash_multiple_ltm","cash_price_divergence","cash_market_history","cash_exit_sensitivity"];

test("9.4 · independent reviews identify the delivered data, HTML, and private files",()=>{
 const audit=JSON.parse(read("docs/THESIS_94_REVIEWS.json"));
 assert.equal(audit.version,THESIS_FRAMEWORK.version);
 const digest=text=>createHash("sha256").update(text).digest("hex");
 for(const [k,d] of Object.entries(series94)){
  const review=audit.reports[k];
  assert.match(review.independent_review_sha256,/^[a-f0-9]{64}$/);
  assert.equal(review.series_sha256,digest(JSON.stringify(d)));
  assert.equal(review.section_sha256,digest(renderCashReview(k,k==="HIMS")));
  for(const ext of ["pdf","xlsx"])assert.equal(review[ext+"_sha256"],THESIS_DOWNLOADS[k][ext].sha256);
  for(const id of ids)assert.ok(review.locations[id]>0&&review.locations[id]<review.locations.archive);
  assert.ok(review.locations.archive<=review.pages);
 }
});

test("9.4 · required figures, valuations, links and published cache key",()=>{
 const active=JSON.parse(read("data/thesis-reports.json")).reports.map(r=>r.ticker);
 assert.deepEqual(Object.keys(series94).sort(),active.sort());
 for(const key of ids){
  const row=THESIS_FRAMEWORK[key.startsWith("cash_market")||key.includes("sensitivity")?"tables":"charts"].find(z=>z[0]===key);
  assert.equal(row[1],"valuation");assert.equal(row[3],"Análisis histórico de múltiplos");
 }
 const digest=createHash("sha256").update(read("src/thesis-cash.mjs")).digest("hex").slice(0,12);
 assert.ok(read("src/thesis-report.mjs").includes("thesis-cash.mjs?v="+digest));
 assert.ok(read(".github/workflows/pages.yml").includes("cp src/thesis-cash.mjs"));
});

for(const [k,d] of Object.entries(series94))test(k+" · no lookahead, no zero multiple, cash bridge and seven references",()=>{
 const {rows,scenarios,valid,last,b}=review94(d);
 assert.ok(THESIS_DOWNLOADS[k].xlsx);
 assert.equal(rows.at(-1).p,"REF");
 assert.equal(last.date,d.asOf);
 assert.equal(last.end,rows.at(-2).end);
 for(const key of ["n","c","shares","debt","cash","inv","sales","pub"])assert.equal(last[key],rows.at(-2)[key]);
 assert.equal(new Set(rows.map(r=>r.p)).size,rows.length);
 assert.equal(rows.length,k==="SYM"?18:21);
 let eligible=0;
 for(const [i,r] of rows.entries()){
  assert.ok(r.end<r.pub&&r.sd<=r.pub&&r.pub<r.date&&r.date<=d.asOf,r.p);
  if(i)assert.ok(r.date>rows[i-1].date);
  assert.match(r.source,/^https:\/\/www\.sec\.gov\/Archives\/edgar\/data\//);
  assert.ok(r.acc.some(id=>r.source.includes(id.replaceAll("-",""))));
  check(r.ev,r.price*r.shares+r.debt-r.cash-r.inv);
  check(r.c,r.cfo-r.cap);
  if(r.n!=null){
   check(r.n,r.ebit-Math.max(0,r.ebit)*(d.tax??.25)+r.da-r.maint-r.wc-r.sbc);
   const cc=a=>a[0]+a[1]-a[2]-a[3];
   check(r.wc,cc(r.balances[0])-cc(r.balances[1]));
  }
  for(const [value,multiple] of [[r.n,r.mn],[r.c,r.mc]]){
   if(value==null)assert.equal(multiple,null);
   else if(value<=0)assert.equal(multiple,undefined);
   else check(multiple,r.ev/value);
  }
  if(r.p!=="REF"&&r.mn>0)eligible++;
  if(r.date<b.date)assert.equal(r.nv,null);
 }
 assert.equal(valid.n,eligible);
 assert.deepEqual(scenarios.slice(0,7).map(s=>s.label),["Tesis","Actual","Mediana","Media","Sector","Actual −20 %","Actual +20 %"]);
 check(scenarios[0].price,d.model.price);
 for(const s of scenarios)if(s.price!=null){
  check(s.entry,s.price/1.15**d.model.years);
  check(s.cagr,100*((s.price/d.ref)**(1/d.model.years)-1));
 }
 if(last.mn>0){check(scenarios[5].x,.8*last.mn);check(scenarios[6].x,1.2*last.mn)}
 else for(const i of [1,5,6])assert.equal(scenarios[i].price,null);
 const markup=renderCashReview(k);
 for(const id of ids)assert.ok(markup.includes('id="'+id+'"'));
 assert.equal((markup.match(/<svg /g)||[]).length,3);
 assert.doesNotMatch(markup,/NaN|Infinity|undefined|file:\/\/|\/Users\//);
 for(const key of ["observation","cause","selection","challenge","basis","bridge"])assert.ok(d.analysis[key].join(" ").length>100);
});
test("9.4 · HIMS rights, dated return, no re-rating by division through zero",()=>{
 const {valid,scenarios,last,b}=review94(series94.HIMS);
 assert.equal(valid.n,8);assert.equal(b.p,"2024Q2");
 check(last.n,-241.065);check(last.c,8.244);
 check(series94.HIMS.archive.price,13.76547592115);check(scenarios[0].price,5.823171104);check(scenarios[0].entry,2.86566217);check(scenarios[7].price,14.6795618594);
 for(const x of [1,5,10,20,45,95]){
  const m=series94.HIMS.model,p=exit94(m,x);
  check(m.shares*p+m.options.reduce((v,[q,s])=>v+q*Math.max(0,p-s),0),Math.max(0,m.flow*x-m.net));
 }
 assert.equal(review94(series94.NAUT).valid.n,0);
 assert.equal(review94(series94.NAUT).rows.filter(r=>r.nv!=null).length,0);
 for(const k of ["META","MSFT"])assert.notEqual(series94[k].ref,series94[k].rows.at(-1).price);
});

import {select94,rights94,himsChoice,hims94,choiceInputs,evidence94} from "../src/thesis-choice.mjs";
import {next94,reviseRecord94,himsDecisions94} from "../src/thesis-cash.mjs";
test("Selection and valuation never depend on a legacy multiple, persistence or target",()=>{
 const answers={HIMS:5.823171104,ADBE:334.24082459,MSFT:503.14299424,META:585.72490706,PLTR:112.90346483,CAT:679.07103376,SYM:10.29294082,NAUT:.27636975};
 for(const [k,d] of Object.entries(series94)){
  let copy=structuredClone(d);
  for(const key of ["price","multiple","persistence","implicit","target"]){
   copy.model[key]=copy.operating[key]=copy.archive[key]=999;
  }
  check(review94(copy).scenarios[0].price,answers[k]);
  delete copy.model;delete copy.archive;delete copy.ref;
  check(next94(copy).price,answers[k]);
  const alt=structuredClone(d);
  alt.rows.at(-1).price*=3;alt.rows.at(-1).ev*=3;
  check(next94(alt).price,answers[k]);
  assert.match(renderCashReview(k),/id="cash_choice"/);
  if(["HIMS","PLTR","CAT"].includes(k))check(reviseRecord94({ticker:k}).baseTarget,answers[k]);
  const c=next94(d);
  check(c.ev-c.net,c.price*c.shares+c.options.reduce((n,[v,t])=>n+v*Math.max(0,c.price-t),0));
  if(k!=="HIMS"){
   const changed=structuredClone(d),a=structuredClone(choiceInputs[k]);
   if(k==="ADBE"||k==="CAT")for(const row of changed.rows)row.ev*=1.1;
   else if(k==="PLTR"||k==="NAUT")a.g-=.005;
   else if(k==="SYM")a.operating*=.9;
   else a.explicit*=.9;
   assert.notEqual(c.price,select94(k,changed.rows,changed.operating,a).price,k);
  }
 }
});
test("HIMS persistence is a diagnostic after pricing, conditional on duration, funding and cash",()=>{
 const {rows,operating}=series94.HIMS,c=next94(series94.HIMS);
 assert.equal(c.e.pairs5.length,0);assert.equal(c.e.pairs1.length,1);
 check(c.ronic,.07523961);check(c.recurrent,340.9709991014);check(c.persistence,.2606774507);
 check(c.recurrent/(c.e.mean*.5*c.economic),.06256259);
 check(c.price,rights94(c.ev,c.net,c.shares,operating.options).price);
 const prices=[7.756608875,5.823171104,4.422727691];
 [.1,.12,.14].forEach((rate,i)=>{
  const x=himsChoice(rows,"base",{...hims94,rate});
  check(rights94(x.ev,x.net,x.shares,operating.options).price,prices[i]);
 });
 assert.ok(rights94(c.recurrent/.07,c.net,c.shares,operating.options).issued>0);
 const hi=next94(series94.HIMS).paths[2];
 assert.ok(rights94(hi.recurrent/.09,hi.net,hi.shares,operating.options).issued>8);
 const changed=structuredClone(rows);changed.find(r=>r.p==="2025Q4").ev*=2;
 const other=himsChoice(changed);
 check(other.ev,c.ev);assert.notEqual(other.persistence,c.persistence);
 const broken=structuredClone(rows);broken[5].pub=broken[5].date;
 assert.throws(()=>evidence94(broken));assert.throws(()=>select94("UNKNOWN",rows,{}));
 assert.throws(()=>himsChoice(rows,"base",{...hims94,rate:0}));
 for(const key of ["1-3","9-5","9-8","13-2"])assert.ok(himsDecisions94()[key].includes("5,82"),key);
});

test("PLTR · SBC remains in EBIT, extra issuance is only a stress",()=>{
 const d=series94.PLTR;
 assert.equal(choiceInputs.PLTR.dilution,0);
 const issue=select94("PLTR",d.rows,d.operating,{...choiceInputs.PLTR,dilution:.01});
 check(issue.price,108.35556358);
 assert.ok(issue.price<next94(d).price);
});
test("NAUT · terminal sensitivities keep transition investment exactly once",()=>{
 const a=review94(series94.NAUT).scenarios;
 check(a[8].price,a[0].price);
 for (const [i,rate] of [.15,.17,.19].entries()){
  const x=(16.26849/(rate-.02)-18.982169720827272+28.621875-57.2285970623223)/220.240125;
  check(a[i+7].price,x);
 }
});
