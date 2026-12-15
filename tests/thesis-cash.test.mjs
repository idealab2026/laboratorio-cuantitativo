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
 assert.equal(audit.version,release943);
 assert.equal(audit.reports.HIMS.structure_version,THESIS_FRAMEWORK.version);
 assert.equal(JSON.parse(read("docs/THESIS_HIMS_BINDINGS.json")).version,THESIS_FRAMEWORK.version);
 const digest=text=>createHash("sha256").update(text).digest("hex");
 for(const [k,d] of Object.entries(series94)){
  const review=audit.reports[k];
  assert.match(review.independent_review_sha256,/^[a-f0-9]{64}$/);
  assert.equal(review.series_sha256,digest(JSON.stringify(d)));
  assert.equal(review.section_sha256,digest(renderCashReview(k,k==="HIMS")));
  for(const ext of k==="HIMS"?["pdf"]:["pdf","xlsx"])assert.equal(review[ext+"_sha256"],THESIS_DOWNLOADS[k][ext].sha256);
  if(k==="HIMS"){
   const {sheets}=THESIS_DOWNLOADS[k];
   assert.equal(digest("https://docs.google.com/spreadsheets/d/"+sheets.id+"/edit#gid="+sheets.gid),review.direction_review.native.destination);
   assert.equal(sheets.mime,"application/vnd.google-apps.spreadsheet");
   assert.equal(THESIS_DOWNLOADS[k].xlsx,undefined);
  }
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
 assert.ok(THESIS_DOWNLOADS[k][k==="HIMS"?"sheets":"xlsx"]);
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
 assert.equal((markup.match(/<svg /g)||[]).length,k==="HIMS"?6:3);
 assert.doesNotMatch(markup,/NaN|Infinity|undefined|file:\/\/|\/Users\//);
 for(const key of ["observation","cause","selection","challenge","basis","bridge"])assert.ok(d.analysis[key].join(" ").length>100);
});
test("9.4 · HIMS rights, dated return, no re-rating by division through zero",()=>{
 const {valid,scenarios,last,b}=review94(series94.HIMS);
 assert.equal(valid.n,8);assert.equal(b.p,"2024Q2");
 check(last.n,-241.065);check(last.c,8.244);
 check(series94.HIMS.archive.price,13.76547592115);check(scenarios[0].price,32.01323734051);check(scenarios[0].entry,15.75415209846);check(scenarios[7].price,32.4958412263);
 for(const x of [1,5,10,20,45,95]){
  const m=series94.HIMS.model,p=exit94(m,x);
  check(m.shares*p+m.options.reduce((v,[q,s])=>v+q*Math.max(0,p-s),0),Math.max(0,m.flow*x-m.net));
 }
 assert.equal(review94(series94.NAUT).valid.n,0);
 assert.equal(review94(series94.NAUT).rows.filter(r=>r.nv!=null).length,0);
 for(const k of ["META","MSFT"])assert.notEqual(series94[k].ref,series94[k].rows.at(-1).price);
});

import {select94,rights94,himsChoice,himsCases,hims94,choiceInputs,evidence94} from "../src/thesis-choice.mjs";
import {next94,reviseRecord94,himsDecisions94} from "../src/thesis-cash.mjs";
test("Selection and valuation never depend on a legacy multiple, persistence or target",()=>{
 const answers={HIMS:32.01323734051,ADBE:334.24082459,MSFT:503.14299424,META:585.72490706,PLTR:112.90346483,CAT:679.07103376,SYM:10.29294082,NAUT:.27636975};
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
 const {rows,operating}=series94.HIMS,c=himsCases(rows,operating.options)[1];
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
 const hi=himsCases(rows,operating.options)[2];
 assert.ok(rights94(hi.recurrent/.09,hi.net,hi.shares,operating.options).issued>8);
 const changed=structuredClone(rows);changed.find(r=>r.p==="2025Q4").ev*=2;
 const other=himsChoice(changed);
 check(other.ev,c.ev);assert.notEqual(other.persistence,c.persistence);
 const broken=structuredClone(rows);broken[5].pub=broken[5].date;
 assert.throws(()=>evidence94(broken));assert.throws(()=>select94("UNKNOWN",rows,{}));
 assert.throws(()=>himsChoice(rows,"base",{...hims94,rate:0}));
 for(const key of ["1-3","9-5","9-8","13-2"])assert.ok(himsDecisions94()[key].includes(key==="9-5"?"32,013":"32,01"),key);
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

import {reconcileMandate,actual943,scenarios943,build943,release943,kpi943} from "../src/thesis-economics.mjs";
test("HIMS · the fourth scenario is solved, not blended, with 63 monthly funding decisions",()=>{
 const d=series94.HIMS,{paths,months,grid}=build943(d.rows);
 assert.equal(JSON.parse(read("docs/THESIS_94_REVIEWS.json")).reports.HIMS.version,release943);
 assert.equal(THESIS_FRAMEWORK.version,"2026-12-15.1");
 assert.equal(months.length,63);assert.equal(paths.length,4);
 assert.equal(actual943.guide.length,24);
 const history=kpi943(d.rows);
 assert.equal(history.length,20);
 check(history.at(-1).ltm,1831.224);
 assert.equal(paths[3].name,"Cumplimiento del plan estratégico de la dirección");
 check(paths[3].annual[3].sales,6500);check(paths[3].annual[3].adjusted,1300);
 assert.ok(paths[1].annual[3].adjusted<1300);
 for(const [i,p]of paths.entries()){
  assert.ok(p.feasible&&p.rate>p.g&&p.g>0&&p.roic>p.g);
  check(p.transition.at(-1).growth,p.g);
  check(p.transition[0].growth,p.yoy+(p.g-p.yoy)/7);
  check(p.ev,p.near+p.far);check(p.tv,p.firstCash/(p.rate-p.g));
  check(p.net,p.funds.at(-1).debt+200-p.funds.at(-1).end);
  check(p.dcfPrice,rights94(p.dcf,p.net,p.shares,p.optionSchedule).price);
  check(p.hedged,rights94(p.ev+p.payoff,p.net,p.shares,p.optionSchedule).price);
  check(p.price,grid[1109].cells[i].v);
  for(const a of p.annual){
   check(a.sales,a.subs*12*a.arpu);
   check(a.ebitda,a.adjusted-a.equityPay-a.other);check(a.ebit,a.ebitda-a.da);
   check(a.economic,a.nopat+a.da-a.investment-a.stock-a.working);
  }
  assert.ok(months.every(m=>m.end[i]>=200-1e-7));
  for(const bridge of p.bridge)check(bridge.at(-1),p.price);
 }
 check(paths[1].bridge[0][0],13.76547592115);check(paths[1].bridge[1][0],5.823171104);
 check(paths[1].returnsTest[0].price,16.003231007526);
 assert.ok(build943(d.rows,actual943,scenarios943,{noCut:true}).stress.headroom<0);
 assert.equal(build943(d.rows,actual943,scenarios943,{issue:.75}).paths[0].feasible,false);
});
test("G05 · guidance, demand, gross profit and delayed collections propagate to the result",()=>{
 const rows=series94.HIMS.rows,base=build943(rows).paths[1];
 for(const type of ["guidance","customers","costs","credibility"]){
  const facts=structuredClone(actual943),a=structuredClone(scenarios943);
  if(type==="guidance")facts.guide[23][0]+=5;
  if(type==="customers")a.volume[0][1]+=.01;
  if(type==="costs")facts.kpis.at(-1)[4]-=1;
  if(type==="credibility")for(const x of facts.annual)x[0]-=5;
  const p=build943(rows,facts,a).paths[1];
  assert.ok(Math.abs(p.price-base.price)>1e-5,type);
 }
 const test=opt=>build943(rows,actual943,scenarios943,opt).paths[1];
 assert.ok(test({collection:100,release:true}).price>test({collection:100}).price);
 assert.throws(()=>test({comparable:false}));assert.throws(()=>test({rate:.015}));
 const html=Object.values(himsDecisions94()).join("")+renderCashReview("HIMS");
 for(const id of ["operating_scale", "operating_conversion", "operating_market", "credibility_sales", "credibility_profit", "guide_link", "operating_path", "margin_drivers", "earnings_bridge", "funding_path", "operating_kpis", "operating_ltm", "terminal_evidence", "terminal_path", "value_bridge", "plan_test", "gross_evidence", "goal_landing", "cost_path", "plan_refutation"])assert.ok(html.includes('id="'+id+'"'),id);
 for(const table of html.matchAll(/<table id="(.*?)">([\s\S]*?)<\/table>/g)){
  const width=table[2].match(/scope="col"/g).length;
  for(const row of table[2].split("<tbody>")[1].matchAll(/<tr>(.*?)<\/tr>/g))
    assert.equal(row[1].match(/<t[hd]\b/g)?.length,width,table[1]);
 }
});

import {currentEdition} from "../scripts/hims_current.mjs";
test("HIMS · una única edición activa con calendario, objetivos y controles para cuatro casos",()=>{
 const blocks=currentEdition(himsDecisions94());
 const contents=Object.values(blocks).join("");
 assert.doesNotMatch(contents,/previous94|QA11 anterior|NaN|Infinity|undefined/);
 for(const [chapter,id,n] of [["1-3","summary_cases",4],["9-2","projected_income",20],
   ["9-2","projected_cash_balance",20],["9-3","financing_projection",24],["9-3","first_shortfall",4],
   ["9-5","multiple_valuation",4],["9-6","dcf_valuation",28],["9-7","scenario_comparison",4],
   ["9-8","price_cagr",4],["9-9","entry_thresholds",4],["9-10","sensitivity_grid",12],
   ["10-4","calculation_reconciliation",32]]){
  const prefix=`id="table-${id}"`;
  assert.equal(contents.split(prefix).length,2,id);
  const piece=blocks[chapter].split(prefix)[1].split("</table>")[0];
  assert.equal((piece.match(/scope="row"/g)||[]).length,n,id);
  for(const name of ["Bear","Base","Bull","Plan"])assert.ok(piece.includes(`scope="row">${name}`),id);
 }
 for(const id of ["scenario_fundamentals","scenario_targets","scenario_paths","scenario_total_return","entry_price","valuation_sensitivity"])
  assert.equal(contents.split(`id="chart-${id}"`).length,2,id);
 for(const id of ["1-3","9-5","9-8","13-2"])assert.ok(blocks[id].includes("32,01"),id);
 for(const id of ["1-3","13-1","13-2","13-3"])assert.doesNotMatch(blocks[id],/13,77|46,43|5,82\b/);
});

test("HIMS · cada desvío de un plan favorable se acredita en ambos sentidos",()=>{
 const rows=series94.HIMS.rows;
 const {facts:f,mandate:m,paths:[,b,,p]}=build943(rows);
 check(f.eligible,1);check(f.status,1);
 check(b.annual[3].sales,6500);check(p.annual[3].adjusted,1300);
 check(f.delta,12*2.8395*(f.budget-381.174/(3*2.8395)));
 check(b.annual[3].adjusted,1300+f.delta);
 check(f.grossGap,f.revision-f.delta/6500);
 check(f.durable+f.recovery,f.drop);
 check(f.oneOff+f.remaining,f.m9old-f.m9);
 check(f.unitLedger,6500*(1-f.gross));
 assert.ok(f.lowEffect<0&&f.highEffect>0);
 for(const sign of [-1,1]){
  const better=build943(rows,actual943,scenarios943,{unitChange:sign}).paths[1];
  check(better.annual[3].adjusted,b.annual[3].adjusted-sign*12*2.8395);
  assert.ok((better.price-b.price)*sign<0);
  for(const [i,n]of [100,65].entries()){
   const policy=structuredClone(scenarios943);policy.mandate[i]+=n*sign;
   const v=build943(rows,actual943,policy);
   check(v.paths[3].annual[3][i?"adjusted":"sales"],policy.mandate[i]);
   assert.ok((v.paths[1].price-b.price)*sign>0);
   assert.notEqual(v.paths[1].grossRaised,b.grossRaised);
   assert.notEqual(v.paths[1].titles,b.titles);
  }
 }
 for(const change of [r=>r.movements.pop(),r=>r.movements.push(r.movements[0]),r=>r.observed.sales++,
    r=>r.movements[0].support="",r=>r.movements[2].challenge="",r=>r.movements[1].review=" "]){
  const copy=structuredClone(m);change(copy);assert.throws(()=>reconcileMandate(copy));
 }
 const lost=structuredClone(actual943);
 for(const x of lost.annual)x[0]-=180;
 assert.throws(()=>build943(rows,lost),/reabrir/);
});
test("HIMS · volumen independiente de la monetización y del descuento por coste",()=>{
 const rows=series94.HIMS.rows;
 for(const [growth,expected]of [[.1,29.8811208414],[0,12.2141584646]]){
  const policy=structuredClone(scenarios943);
  policy.volume.slice(0,growth?1:4).forEach(r=>r[1]=growth);
  const {paths:[,b,,plan],facts:f}=build943(rows,actual943,policy,{volumeTest:true});
  check(b.annual[3].arpu,plan.annual[3].arpu);check(b.price,expected);
  check(f.scope,Math.min(f.installed,b.annual[3].subs));
  check(f.central,1300+f.operatingScale+f.delta);
  check(b.annual[3].sales,6500+f.volumeEffect);
 }
});

test("HIMS · las siete potencias de descuento se redondean una vez en cualquier motor",()=>{
 const {paths}=build943(series94.HIMS.rows);
 for(const p of paths){
  const factor=1+p.rate;
  const mantissa=BigInt(factor*2**52);
  let exact=1n;
  for(const [i,step] of p.transition.entries()){
   exact*=mantissa;
   const discount=Number(exact)/Number(1n<<BigInt(52*(i+1)));
   assert.equal(step.pv,step.fcf/discount);
  }
  assert.equal(p.far,p.tv/(Number(exact)/Number(1n<<364n)));
 }
});

import {direction945} from "../src/thesis-economics.mjs";
import {nativeValuations} from "../src/public-theses.mjs";

test("HIMS · 6.6 ends with a verdict and drives all 75 observations of 9.1",()=>{
 const review=JSON.parse(read("docs/THESIS_94_REVIEWS.json")).reports.HIMS.direction_review;
 const {counts,stages,bridge}=direction945(series94.HIMS.rows);
 assert.deepEqual(counts.map(x=>[x.floor,x.inside]),[[5,2],[5,1]]);
 assert.deepEqual(THESIS_DOWNLOADS.HIMS.sheets,nativeValuations.HIMS);
 const blocks=currentEdition(himsDecisions94());
 assert.ok(blocks["6-6"].endsWith("</tbody></table></div></div>"));
 assert.equal(blocks["6-6"].split('id="table-direction_verdict"')[1].split('<th scope="row">').length,8);
 assert.ok(blocks["9-1"].includes('id="direction_path"'));
 assert.equal(stages.length,5);
 for(const [i,a] of stages.entries())for(const k of Object.keys(a)){
  if(k==="feasible")assert.equal(review.path[i][k],a[k]);
  else check(review.path[i][k],a[k]);
 }
 check(stages[3].price,bridge.final);
 check(bridge.premium,33.7843217527);
 check(bridge.legacyPrice,review.contrast_usd);
 check(bridge.legacyPrice,35.3312006114);
 check(stages[3].price-stages[2].price,.0221939079);
 const adverse=structuredClone(actual943);
 adverse.kpis.at(-1)[4]=462;
 const alt=direction945(series94.HIMS.rows,adverse);
 assert.equal(alt.stages[0].price,null);
 assert.equal(alt.stages[0].cagr,null);
 assert.ok(alt.stages[3].feasible);
});
test("HIMS · native recalc, dilution and stress match the four operating paths",()=>{
 const proof=JSON.parse(read("docs/THESIS_94_REVIEWS.json")).reports.HIMS.direction_review;
 const rows=series94.HIMS.rows;
 const {paths}=build943(rows);
 for(const [j,p] of paths.entries()){
  const [price,multiple,dated,five,entry,state,issue,titles]=proof.official[j];
  check(price,p.price);check(multiple,p.multiple);check(dated,p.cagr);
  check(five,(p.price/14.87)**.2-1);check(entry,p.entry);
  assert.equal(state,"Condicional");check(issue,p.grossRaised);check(titles,p.titles);
 }
 for(const i of [0,1]){
  const sign=i?1:-1;
  for(const [key,policy,stress] of [
   ["sales",{...scenarios943,mandate:[6500+100*sign,1300]},{}],
   ["margin",{...scenarios943,mandate:[6500,1300+10*sign]},{}],
   ["cost",scenarios943,{unitChange:sign}],
   ["rate",scenarios943,{rate:.0963+sign*.01}]]){
   check(build943(rows,actual943,policy,stress).paths[1].price,proof.probes[key][i]);
  }
 }
 assert.deepEqual(proof.native.controls,[0,0]);
 assert.deepEqual(proof.probes.funding_states,["Condicional","Sin fondos","Sin fondos"]);
 assert.deepEqual(proof.native.series.map(a=>a.length),[2,2,3,3,2,5,4]);
 assert.equal(proof.native.tests,19);
 for(const price of proof.probes.unchanged_under_flow)check(price,paths[1].price);
});
