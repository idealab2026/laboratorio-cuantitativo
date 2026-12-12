import {readFileSync} from "node:fs";
import assert from "node:assert/strict";
const d=JSON.parse(readFileSync(new URL("../research/adbe/FY26-framework-ttm-wacc-governance.json",import.meta.url),"utf8"));
function calcPeers(input){
 const keys=["revenue","ebit","ni","cfo","capex","da","sbc"];
 const cap=z=>z.equity+z.debt-z.cash-z.sti;
 return input.map(v=>{
 const q4=v.q4??(v.fyPrior?Object.fromEntries(keys.map(k=>[k,v.fyPrior[k]-v.priorNineMonths[k]])):null);
 const t=v.fy??Object.fromEntries(keys.map(k=>[k,q4[k]+v.nineMonths[k]]));
 const marketCap=v.price*v.shares,netDebt=v.capital.debt-v.capital.cash-v.capital.sti,ev=marketCap+netDebt,fcf=t.cfo-t.capex,fcfLessSbc=fcf-t.sbc,avgCapital=(cap(v.capital)+cap(v.priorCapital))/2,nopat=t.ebit*.78;
 const ratio=(n,d)=>d>0?n/d:null;
 return {ticker:v.ticker,ttmEnd:v.ttmEnd,price:v.price,shares:v.shares,shareDate:v.shareDate,q4,ttm:t,marketCap,netDebt,ev,fcf,fcfLessSbc,nopat,priorCapital:cap(v.priorCapital),endCapital:cap(v.capital),avgCapital,roic:avgCapital>0?nopat/avgCapital:null,ebitMargin:t.ebit/t.revenue,sbcMargin:t.sbc/t.revenue,fcfMargin:fcf/t.revenue,fcfLessSbcMargin:fcfLessSbc/t.revenue,evSales:ratio(ev,t.revenue),evEbit:ratio(ev,t.ebit),equityNI:ratio(marketCap,t.ni),equityFcf:ratio(marketCap,fcf),equityFcfLessSbc:ratio(marketCap,fcfLessSbc),evFcfCashHybrid:ratio(ev,fcf),refs:v.refs,note:v.note};
 });
}
function dcfAt(v,w,g){if(w<=g)throw Error("WACC<=g");const pv=v.flows.reduce((s,x,i)=>s+x/(1+w)**(i+1),0),tv=v.flows.at(-1)*(1+g)/(w-g),pvTv=tv/(1+w)**v.flows.length,ev=pv+pvTv;return{wacc:w,g,pv,pvTv,ev,terminalShare:pvTv/ev,price:(ev+v.initialExcess-v.debtAtPar)/v.shares}}
function calcCapm(v){
 const ke=v.rf+v.beta*v.erp,weightE=v.equity/(v.equity+v.debt),weightD=1-weightE,wacc=k=>weightE*ke+weightD*k*(1-v.tax),baseWacc=wacc(v.couponHistorical),stressWacc=wacc(v.marginalDebtStress);
 let lo=.03,hi=.3;for(let i=0;i<100;i++){let x=(lo+hi)/2;if(dcfAt(v,x,v.g).price>v.price)lo=x;else hi=x;}
 const grid=[.09,.10,.11,.12,.13].flatMap(w=>[0,.01,.02,.03].map(g=>dcfAt(v,w,g)));
 return{ke,weightE,weightD,baseWacc,stressWacc,base:dcfAt(v,baseWacc,v.g),stress:dcfAt(v,stressWacc,v.g),existing:dcfAt(v,.10,v.g),reverseWacc:(lo+hi)/2,grid};
}
const peers=calcPeers(d.inputs),capm=calcCapm(d.capmInputs);
assert.deepEqual(peers,d.peers);assert.deepEqual(capm,d.capm);
for(const v of d.gov.compensation)assert.equal(v.salary+v.nonEquity+v.stock+v.bonus+v.other,v.total);
console.log(JSON.stringify({peers,capm},null,2));
