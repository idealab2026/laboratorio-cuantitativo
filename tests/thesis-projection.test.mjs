import test from "node:test";
import assert from "node:assert/strict";
import {distribution,tenor,marketRule,walkForward,economicExit,exitRequirement,
  equityBridge,project,evaluateCohort} from "../src/thesis-projection.mjs";

const near=(x,y)=>assert.ok(Number.isFinite(x)&&Math.abs(x-y)<1e-8,x+" ≠ "+y);
const history=[12,10,9,16].map((multiple,i)=>({date:"202"+i+"-01-10",multiple,intensity:i/4}));
const input={ticker:"DEMO",price:50,start:"2024-01-01",end:"2028-07-01",history,currentMultiple:8,
  currency:"USD",metric:"EBIT",source:"sample",locator:"demo",rule:{type:"recent",count:4,reason:"Four quarters"}};
const plan={metric:80,shares:10,netCash:40,viable:true,dcf:{wacc:.1,g:.03,flows:[60,64],terminalFlow:68},
  today:{shares:11,netCash:-50,flows:[["2025-01-01",12],[input.end,32]]}};
const issuer={...input,cases:[plan,plan,plan]};

test("No minimum cap or circular selection, even across a decision boundary",()=>{
  const base=project(input,plan), shock=project(input,plan,{price:80,hurdle:.30,multiple:99});
  near(base.market.exit,92); near(base.constant.exit,68);
  near(shock.market.exit,base.market.exit);near(shock.economic.exit,base.economic.exit);
  near(shock.stress.exit,796);
  assert.notEqual(shock.requiredMultiple,base.requiredMultiple);
  assert.notEqual(shock.reverse.terminalFlow,base.reverse.terminalFlow);
  assert.equal(base.crossing,true);
  const low=project(input,{...plan,dcf:{...plan.dcf,wacc:.16}});
  near(low.market.exit,base.market.exit);assert.ok(low.economic.exit<low.market.exit);
  const high=project({...input,rule:{type:"documented",value:27,reason:"Synthetic"}},plan);
  near(high.economic.exit,base.economic.exit);assert.ok(high.market.exit>high.economic.exit);
  near(high.present,base.present);
});

test("DCF dates, separate bridges and both inversions close algebraically",()=>{
  const r=project(input,plan), d=r.result;
  near(d.ev,60/1.1+64/1.1**2+68/.07/1.1**2);
  near(r.present,(12/1.1**(366/365.25)+(32+d.ev)/1.1**r.years-50)/11);
  near(project(input,plan,{price:r.present}).reverse.ratio,1);
  near(exitRequirement(d,plan.dcf,d.ev).ratio,1);
  near(r.requiredMultiple*plan.metric+40,10*r.required);
  near(r.market.entry*1.15**r.years,r.market.exit);
  assert.notEqual(r.market.five,r.market.annual);
  assert.equal(r.market.irr,null);
  near(project(input,{...plan,dividends:[]}).market.irr,r.market.annual);
  const paid=project(input,{...plan,dividends:[[input.end,8]]});
  near(paid.market.irr,(100/50)**(1/r.years)-1);
  assert.throws(()=>economicExit({...plan.dcf,g:.1}));
  assert.throws(()=>tenor("2023-02-29",input.end));
  assert.throws(()=>tenor(input.end,input.start));
  assert.throws(()=>project(input,{...plan,today:{...plan.today,flows:[]}}));
});

test("Ordered strikes, settlement, cash and shares each affect equity once",()=>{
  const b=equityBridge({netCash:-20,shares:10,rights:[[2,30],[1,10]]});
  for(const p of [5,10,18,30,99])near(b.price(b.enterprise(p)),p);
  near(b.price(530),(530-20+10+60)/13);
  assert.equal(b.price(10),null);
  assert.throws(()=>equityBridge({shares:0,netCash:0}));
});

test("No implicit substitution of DCF, unfinanced plan or missing metric",()=>{
  const hold=project({...input,rule:{type:"withhold",reason:"History invalid"}},plan);
  assert.ok(hold.economic);assert.equal(hold.market,null);assert.equal(hold.status,"insufficient");
  for (const x of [0,null,-1,NaN]) {
    const result=project(input,{...plan,metric:x});
    assert.equal(result.market,null);assert.equal(result.requiredMultiple,null);
  }
  const stopped=project(input,{...plan,viable:false});
  assert.equal(stopped.market,null);assert.equal(stopped.economic,null);
  assert.equal(stopped.constant,null);assert.equal(stopped.present,null);
  assert.equal(project(input,{...plan,dcf:null}).economic,null);
  assert.throws(()=>project(input,plan,{price:0}));
});

test("Regime selection, percentiles and empty samples",()=>{
  const policy={type:"regime",cutoff:.5,minimum:2,reason:"Capital cycle"};
  near(marketRule(history,policy).selected,12.5);
  assert.equal(marketRule(history,{...policy,minimum:3}).selected,null);
  const d=distribution([1,null,-1,0,2,3,4,5]);
  near(d.p10,1.4);near(d.p25,2);near(d.p50,3);near(d.p75,4);near(d.p90,4.6);
  assert.equal(d.excluded,3);assert.equal(distribution([]).mean,null);
  assert.equal(evaluateCohort([issuer])[0].cases.length,3);
  assert.throws(()=>evaluateCohort([issuer,issuer]));
  assert.throws(()=>project({...input,history:history.toReversed()},plan));
  assert.throws(()=>project({...input,history:[{date:"2024-01-02",multiple:5}]},plan));
  assert.throws(()=>project({...input,history:[{date:"2024-01-01",published:"2024-01-03",multiple:5}]},plan));
});

test("Rolling origin uses only the known prefix and preserves fiscal gaps",()=>{
  const x=Array.from({length:21},(_,i)=>10+i);
  assert.equal(walkForward(x,4).n,14);
  assert.equal(walkForward(x,12).n,6);
  assert.equal(walkForward(x,20).scores.last.mae,null);
  near(walkForward(x,4).scores.last.bias,-4);
  const a=walkForward(x,4).cuts[0];
  x[7]=100;assert.deepEqual(a.predictions,walkForward(x,4).cuts[0].predictions);
  x[7]=null;assert.ok(!walkForward(x,4).cuts.some(c=>c.destination===7));
  assert.equal(walkForward(x,4).cuts[0].destination,8);
});

import {buildTabs} from "../scripts/projection-sheets.mjs";
const demo={...issuer,source:"https://www.sec.gov/",stress:11};
test("Separate private table and traceable financial worksheets",()=>{
  const requests=buildTabs([demo,{...demo,ticker:"PENDING",rule:{type:"withhold",reason:"Excluded"}}]);
  const tabs=requests.filter(r=>r.addSheet).map(r=>r.addSheet.properties);
  assert.deepEqual(tabs.map(t=>t.title),["Comparativa","Escenarios","Continuidad","Fuentes","Muestras","Validacion","Contraste"]);
  const cells=requests.filter(x=>x.updateCells).map(x=>x.updateCells.rows);
  const formula=(t,r,c)=>cells[t][r-1].values[c-1].userEnteredValue?.formulaValue;
  assert.equal(formula(3,5,8),undefined);
  assert.match(formula(0,6,3),/Escenarios!J6/);
  assert.match(formula(0,7,3),/Escenarios!J9/);
  assert.match(formula(0,7,6),/Escenarios!K9/);
  assert.match(formula(1,6,6),/Fuentes!H4/);
  assert.doesNotMatch(formula(1,6,6),/MIN|Continuidad/);
  assert.match(formula(1,6,7),/Continuidad!S6/);
  assert.match(formula(2,6,18),/C6>D6/);
  for(const [i,t] of tabs.entries()){
    assert.equal(t.gridProperties.columnCount,cells[i][0].values.length);
    assert.ok(cells[i].length<=t.gridProperties.rowCount);
  }
  assert.throws(()=>buildTabs([{...demo,source:"http://example.org"}]));
  assert.throws(()=>buildTabs([{...demo,metric:"=1+1"}]));
});

test("External reference has its own price, denominator and period, with independent reverse DCF",()=>{
  const benchmark={label:"External",metric:"OCF",price:60,amount:95,multiple:12,
    target:130,source:"Annual presentation",url:demo.source};
  const rows=buildTabs([{...demo,benchmark}]).filter(x=>x.updateCells).at(-1).updateCells.rows;
  const formula=(r,c)=>rows[r-1].values[c-1].userEnteredValue?.formulaValue;
  assert.equal(formula(6,4),"=(C11*E11+Escenarios!D6)/Escenarios!E6");
  assert.match(formula(7,5),/D7\/C7.*1\/5/);
  assert.match(formula(16,5),/SUM\(E19:E20\)/);
  assert.match(formula(16,6),/Escenarios!G6/);
  assert.match(formula(16,10),/Continuidad!P6/);
  assert.throws(()=>buildTabs([{...demo,benchmark:{...benchmark,amount:0}}]));
});
