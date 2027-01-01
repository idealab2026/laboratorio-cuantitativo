import {readFileSync} from "node:fs";
import assert from "node:assert/strict";
const input=JSON.parse(readFileSync(new URL("../research/adbe/FY26-framework-supplement.json",import.meta.url),"utf8"));
function alphaCalculate(z){
 const {dates,adbe,spyOld,spyNew,igv,gs1m}=z;
 if([dates,adbe,igv,gs1m].some(a=>a.length!==61)||spyOld.length!==57||spyNew.length!==5)throw Error("aligned series");
 const factor=spyNew[0]/spyOld.at(-1),spy=spyOld.slice(0,-1).map(v=>v*factor).concat(spyNew);
 const levels=dates.map((month,i)=>({month,ADBE:adbe[i],SPY:spy[i],IGV:igv[i],GS1M:gs1m[i]}));
 const returns=levels.slice(1).map((v,i)=>({month:v.month,ADBE:v.ADBE/levels[i].ADBE-1,SPY:v.SPY/levels[i].SPY-1,IGV:v.IGV/levels[i].IGV-1,rf:levels[i].GS1M/1200}));
 const sum=a=>a.reduce((s,v)=>s+v,0),avg=a=>sum(a)/a.length;
 function fit(arr,ticker){
  const n=arr.length,x=arr.map(q=>q[ticker]-q.rf),y=arr.map(q=>q.ADBE-q.rf),mx=avg(x),my=avg(y);
  const sxx=sum(x.map(q=>(q-mx)**2)),syy=sum(y.map(q=>(q-my)**2)),sxy=sum(x.map((q,i)=>(q-mx)*(y[i]-my))),beta=sxy/sxx,intercept=my-beta*mx,residuals=y.map((q,i)=>q-intercept-beta*x[i]),sse=sum(residuals.map(q=>q*q)),sigma2=sse/(n-2),se=Math.sqrt(sigma2*(1/n+mx*mx/sxx)),crit=n===60?2.001717484:n===36?2.032244509:null;
  if(!crit)throw Error("unsupported confidence interval n");
  const stock=arr.reduce((v,q)=>v*(1+q.ADBE),1)**(12/n)-1,benchmark=arr.reduce((v,q)=>v*(1+q[ticker]),1)**(12/n)-1;
  return {benchmark:ticker,n,firstReturnMonth:arr[0].month,lastReturnMonth:arr.at(-1).month,stockCagr:stock,benchmarkCagr:benchmark,excessCagr:stock-benchmark,beta,alphaMonthly:intercept,alphaAnnual:12*intercept,rSquared:1-sse/syy,interceptStandardError:se,confidence95:[12*(intercept-crit*se),12*(intercept+crit*se)],tCritical:crit,meanMarketExcess:mx,meanStockExcess:my,sxx,sxy,syy,sse,sigma2};
 }
 const full=["SPY","IGV"].map(t=>fit(returns,t));const rolling=returns.slice(35).map((v,i)=>({month:v.month,SPY:fit(returns.slice(i,i+36),"SPY"),IGV:fit(returns.slice(i,i+36),"IGV")}));
 return {factor,levels,returns,full,rolling,indexed:levels.map(v=>({month:v.month,ADBE:v.ADBE/levels[0].ADBE*100,SPY:v.SPY/levels[0].SPY*100,IGV:v.IGV/levels[0].IGV*100}))};
}
function financeHistory(rows){
 const out=rows.map(v=>({...v,liquid:v.cash+v.sti,netDebt:v.debt-v.cash-v.sti,capital:v.equity+v.debt-v.cash-v.sti,nopat:v.ebit*.78,cashFCF:v.cfo-v.capex,netEquitySettlement:v.netEquitySettlement??v.taxSettlement-v.issuanceCash}));
 return out.map((v,i)=>{
  const prior=out[i-1],delta=prior?v.capital-prior.capital:null,meanCapital=prior?(v.capital+prior.capital)/2:null;
  return {...v,deltaCapital:delta,meanCapital,roic:meanCapital===null?null:v.nopat/meanCapital,deltaCapitalOverNopat:delta===null?null:delta/v.nopat,incrementalBookReturn:delta>0?(v.nopat-prior.nopat)/delta:null,netEquityCashUse:v.repurchases+v.netEquitySettlement,cashAfterMnaEquity:v.cashFCF-v.acq-v.repurchases-v.netEquitySettlement,cashAfterAllSpecified:v.cashFCF-v.acq-v.repurchases-v.netEquitySettlement+v.debtIssued-v.debtPaid,unallocatedResidual:v.cashDelta-(v.cashFCF-v.acq-v.repurchases-v.netEquitySettlement+v.debtIssued-v.debtPaid),netDebtOverEbitda:v.netDebt/(v.ebit+v.da),retirement:prior?1-v.shares/prior.shares:null,repurchaseOverFcf:v.repurchases/(v.cfo-v.capex)};
 });
}
const alpha=alphaCalculate(input.alphaInput), historicalFinance=financeHistory(input.annualInputs);
assert.deepEqual(alpha,input.alpha);assert.deepEqual(historicalFinance,input.historicalFinance);
console.log(JSON.stringify({alpha:alpha.full,rolling:alpha.rolling.length,historicalFinance},null,2));
