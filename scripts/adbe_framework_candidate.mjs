// ADBE research candidate; not ratified; Node standard library, no network.
// Execute: node scripts/adbe_framework_candidate.mjs
export const data = {
  "version": "ADBE v2.0-candidate.2 / framework 2026-12-08.3",
  "cutoff": "2026-12-10",
  "reference": {
    "price": 208.1,
    "date": "2026-12-09",
    "source": "https://finance.yahoo.com/quote/ADBE/?no_link=1",
    "session": "regular close; not after hours",
    "target": "2031-12-09",
    "years": 5,
    "terminalFiscalConvention": "FY2031 near calendar anniversary; model uses FY2031 terminal financials and five calendar years to 2031-12-09; fiscal-close date not asserted"
  },
  "sources": {
    "E26": {
      "url": "https://www.sec.gov/Archives/edgar/data/796343/000079634326000177/adbeex991q426.htm",
      "locator": "FY2026 release (furnished, unaudited); 2026-12-09; statements of income, balance sheets and Q4 cash flows"
    },
    "IR26": {
      "url": "https://www.adobe.com/cc-shared/assets/investor-relations/pdfs/90216202/ay5t34tarergf.pdf",
      "locator": "FY2026 release pp 2–7: financial targets, GAAP statements"
    },
    "R26": {
      "url": "https://www.adobe.com/cc-shared/assets/investor-relations/pdfs/90216202/c3w546yjthg.pdf",
      "locator": "prepared remarks, pp 15–20: shares outstanding reduction, ARR, FY27 guidance and extra week"
    },
    "Q326": {
      "url": "https://www.sec.gov/Archives/edgar/data/796343/000079634326000156/adbe-20260828.htm",
      "locator": "nine-month cash flows; Note 14 senior notes at par, maturities and coupons; Q3 date"
    },
    "K25": {
      "url": "https://www.sec.gov/Archives/edgar/data/796343/000079634326000003/adbe-20251128.htm",
      "locator": "FY2025 balance sheet: 413 million common shares (rounded); P&L, CFO, CapEx, SBC; note 16 commitments"
    },
    "P": {
      "url": "https://finance.yahoo.com/quote/ADBE/?no_link=1",
      "locator": "Dec 9 2026 at 16:00 EST regular close, 208.10"
    },
    "M1": {
      "url": "https://github.com/idealab2026/laboratorio-cuantitativo/blob/main/scripts/adbe_review_math.py",
      "locator": "historical IDC convention and reconstructed FY21–25 multiples; FY25 17.87880995×"
    }
  },
  "observed": {
    "FY25": {
      "revenue": 23769,
      "ebit": 8706,
      "netIncome": 7130,
      "spotSharesRounded": 413,
      "cfo": 10031,
      "capex": 179,
      "sbc": 1942,
      "source": "K25"
    },
    "FY26": {
      "revenue": 26642,
      "ebit": 9428,
      "netIncome": 7293,
      "annualDilutedShares": 399,
      "q4DilutedShares": 388,
      "eps": 18.27,
      "cash": 4726,
      "shortInvestments": 1221,
      "currentDebt": 1349,
      "longDebt": 4743,
      "shareReductionRounded": 0.07,
      "repurchaseShares": 34.2,
      "authorizationRemaining": 22530,
      "source": "E26; R26"
    },
    "cash9M": {
      "cfo": 7646,
      "capex": 180,
      "da": 582,
      "sbc": 1582,
      "repurchases": 6821,
      "acquisitions": 1560,
      "equityNetSettlement": 44,
      "source": "Q326 cash flow"
    },
    "cashQ4": {
      "cfo": 2802,
      "capex": 50,
      "da": 228,
      "sbc": 520,
      "repurchases": 2024,
      "acquisitions": 296,
      "equityNetSettlement": 106,
      "source": "E26 Q4 cash flow"
    },
    "guidance": {
      "revenueLow": 27900,
      "revenueHigh": 28100,
      "extraWeek": 520,
      "epsLow": 21.25,
      "epsHigh": 21.45,
      "avgDilutedShares": 365,
      "gaapTax": 0.205,
      "cfo": 11000,
      "arrGrowth": 0.03,
      "source": "IR26 financial targets; R26 pp 18–20"
    },
    "notes": [
      {
        "principal": 850,
        "year": 2027,
        "coupon": 0.0215
      },
      {
        "principal": 500,
        "year": 2027,
        "coupon": 0.0485
      },
      {
        "principal": 800,
        "year": 2028,
        "coupon": 0.0475
      },
      {
        "principal": 750,
        "year": 2029,
        "coupon": 0.048
      },
      {
        "principal": 700,
        "year": 2030,
        "coupon": 0.0495
      },
      {
        "principal": 1300,
        "year": 2030,
        "coupon": 0.023
      },
      {
        "principal": 750,
        "year": 2034,
        "coupon": 0.0495
      },
      {
        "principal": 500,
        "year": 2035,
        "coupon": 0.053
      }
    ]
  },
  "assumptions": {
    "tax": 0.22,
    "taxRationale": "same normalized IDC tax as FY21–25, rather than GAAP 20.5% FY27 guidance; sensitivity required",
    "da": 0.03,
    "daRationale": "FY26 (582+228)/26642=3.04%; total D&A/accretion includes intangibles, not PP&E alone",
    "maintenance": 0.009,
    "maintenanceRationale": "FY26 paid total PP&E capex 230/26642=.86%; round upward as conservative maintenance proxy, not observed maintenance",
    "sbc": 0.08,
    "sbcRationale": "FY26 cash-flow addback (1582+520)/26642=7.89%; already expensed in GAAP EBIT; gross cash reconciliation adds back only to CFO, then models issuance",
    "netSettlement": 0.07,
    "settlementRationale": "FY26 net equity cash use (306-262+106)/2102=7.14%; gross issuance/withholding not individually disclosed for FY26; model settlement and issuance as cash-value approximation",
    "cashYield": 0.02,
    "cashYieldRationale": "illustrative liquid investment yield, not current contractual rate; model interest based on beginning liquidity",
    "cashReserveMonths": 3,
    "reserveRationale": "analyst reserve = 3/12 of annual revenue minus GAAP EBIT; includes noncash costs, not management target; no credit for operational reserve",
    "normalizedAnchorInterest": 100,
    "anchorInterestRationale": "legacy normalized net interest proxy; FY26 income breakdown of interest income pending; sensitivity",
    "normalizedAnchorWC": 0,
    "anchorWCRationale": "match historical normalized IDC convention; forecast WC not zero",
    "noteRationale": "Q3 note principal assumed unchanged following Q4 (commercial paper repayment does not verify each note); use principal 6150 rather than FY26 carrying 6092, explain 58 difference; model no refinancing and half-year coupon on maturities, conservative simplification vs actual early dates",
    "buybackRationale": "Gross buyback budget determined by generated cash, note principal payments, net equity settlement, M&A, reserve and board authorization. Base path solves a fixed point: intra-year repurchase price interpolates geometrically between regular-session reference and resulting terminal price. No exogenous desired target. Compare exogenous price paths and no net retirement as sensitivities. Interim cash yield 2% is recognized in cash, not terminal normalized interest. No dividend, no new debt; renew authorization assumed from FY30 in central/bull/extra, not in bear. SBC divided by scenario repurchase price is proxy for issuance, not measured grant/vesting. FY27 guidance 365 weighted shares is a diagnostic, not imposed end-year share count.",
    "terminalFlowRationale": "Primary valuation: normalized IDC less incremental growth capex and recurring acquisition provision. Constant normalized net interest of 100 M avoids capitalizing interest income on surplus cash that is separately added in the EV–equity bridge. Same IDC convention and historical/current anchor as a reference, but adjusted flow is lower than the historical unadjusted denominator: explicit conservative haircut, not a statistically calibrated homogeneous multiple. Unadjusted IDC retained as sensitivity.",
    "repurchasePriceGrowthSensitivity": [
      -0.05,
      0,
      0.05,
      0.1,
      0.15,
      0.2
    ],
    "noCreditRationale": "No credit for cash beyond reserve is a capital-allocation stress: cash may be destroyed on acquisitions or otherwise unproductive; not baseline fair value nor automatic discount."
  },
  "cases": {
    "Bear": {
      "fy27": 27300,
      "growth": [
        -0.02,
        -0.01,
        0,
        0.01
      ],
      "startMargin": 0.32,
      "endMargin": 0.27,
      "growthCapex": 0.006,
      "wc": 0.005,
      "mna": 300,
      "buybackAllocation": 0.45,
      "buybackPriceGrowth": -0.04,
      "renewAuthorization": false,
      "exitMultiple": 7.5,
      "wacc": 0.11,
      "perpetualGrowth": 0,
      "rationale": "FY27 miss below low guidance; creative substitution and retention deterioration, structural price/compute pressure; no recovered multiple or authorization after FY29. Debt paid at par; continuity stress, not liquidation."
    },
    "Central": {
      "fy27": 28000,
      "growth": [
        0.03,
        0.03,
        0.035,
        0.035
      ],
      "startMargin": 0.35,
      "endMargin": 0.34,
      "growthCapex": 0.003,
      "wc": 0.002,
      "mna": 500,
      "buybackAllocation": 0.8,
      "buybackPriceGrowth": 0.03,
      "renewAuthorization": true,
      "exitMultiple": 10,
      "wacc": 0.1,
      "perpetualGrowth": 0.02,
      "rationale": "FY27 guide midpoint, subsequent modest nominal growth near calendar-adjusted guide; margin slightly below FY26 and no recovery; IDC multiple approximately current proxy. Recurring investment stress and funded purchases."
    },
    "Bull": {
      "fy27": 28100,
      "growth": [
        0.06,
        0.07,
        0.07,
        0.06
      ],
      "startMargin": 0.355,
      "endMargin": 0.36,
      "growthCapex": 0.004,
      "wc": 0.002,
      "mna": 750,
      "buybackAllocation": 0.85,
      "buybackPriceGrowth": 0.08,
      "renewAuthorization": true,
      "exitMultiple": 14,
      "wacc": 0.095,
      "perpetualGrowth": 0.025,
      "rationale": "Guide high; creative stabilizes, AI monetization and CXO growth accelerate; margin only returns near FY25. Partial re-rating below FY25 anchor, not statistical calibration."
    },
    "Extraordinario": {
      "fy27": 28100,
      "growth": [
        0.09,
        0.1,
        0.1,
        0.09
      ],
      "startMargin": 0.355,
      "endMargin": 0.38,
      "growthCapex": 0.006,
      "wc": 0.002,
      "mna": 1000,
      "buybackAllocation": 0.85,
      "buybackPriceGrowth": 0.12,
      "renewAuthorization": true,
      "exitMultiple": 17.87880995,
      "wacc": 0.09,
      "perpetualGrowth": 0.03,
      "rationale": "Guide high then durable near double-digit monetization, stronger pricing/efficiency despite extra investment; exit at FY25 IDC anchor, not historic euphoric mean. No probability assigned."
    }
  }
};
export function calculate(data) {
 const o=data.observed,a=data.assumptions,p=data.reference.price,N=data.reference.years;
 const f=o.FY26,h=o.FY25,cash=f.cash+f.shortInvestments,carry=f.currentDebt+f.longDebt,principal=o.notes.reduce((s,n)=>s+n.principal,0),spot=h.spotSharesRounded*(1-f.shareReductionRounded);
 const agg=Object.fromEntries(Object.keys(o.cash9M).filter(k=>k!=="source").map(k=>[k,o.cash9M[k]+o.cashQ4[k]]));
 const actual={...agg,cashFCF:agg.cfo-agg.capex,cashFCFLessSBC:agg.cfo-agg.capex-agg.sbc,afterMnaRepurchases:agg.cfo-agg.capex-agg.acquisitions-agg.repurchases,afterEquitySettlement:agg.cfo-agg.capex-agg.acquisitions-agg.repurchases-agg.equityNetSettlement,otherCFO:agg.cfo-f.netIncome-agg.da-agg.sbc,netDebtCarrying:carry-cash,principalVsCarrying:principal-carry,spotProxy:spot,spotReferenceEV:p*spot+carry-cash,normalizedIDC:(f.ebit-a.normalizedAnchorInterest)*(1-a.tax)+agg.da-f.revenue*a.maintenance,margin:f.ebit/f.revenue,priorMargin:h.ebit/h.revenue,revenueGrowth:f.revenue/h.revenue-1};
 actual.proxyMultiple=actual.spotReferenceEV/actual.normalizedIDC;
 actual.guidanceGrowth=(o.guidance.revenueLow+o.guidance.revenueHigh)/2/f.revenue-1;
 actual.guidanceGrowth52Weeks=((o.guidance.revenueLow+o.guidance.revenueHigh)/2-o.guidance.extraWeek)/f.revenue-1;
 actual.guidanceImpliedNI=(o.guidance.epsLow+o.guidance.epsHigh)/2*o.guidance.avgDilutedShares;
 actual.guidanceImpliedMargin=(actual.guidanceImpliedNI/(1-o.guidance.gaapTax)+a.normalizedAnchorInterest)/((o.guidance.revenueLow+o.guidance.revenueHigh)/2);
 function project(c,priceGrowth,offsetOnly=false){
  let liquidity=cash,debt=principal,shares=spot,auth=f.authorizationRemaining,revenue=c.fy27;
  const rows=[];
  for(let i=0;i<5;i++){
   const year=2027+i;
   if(i===1)revenue=(revenue-o.guidance.extraWeek)*(1+c.growth[0]);
   if(i>1)revenue*=1+c.growth[i-1];
   const margin=c.startMargin+(c.endMargin-c.startMargin)*i/4,ebit=revenue*margin,due=o.notes.filter(n=>n.year===year).reduce((s,n)=>s+n.principal,0);
   const grossInterest=o.notes.filter(n=>n.year>=year).reduce((s,n)=>s+n.principal*n.coupon*(n.year===year?.5:1),0);
   const cashInterest=liquidity*a.cashYield,netInterest=grossInterest-cashInterest,taxes=(ebit-netInterest)*a.tax,netIncome=ebit-netInterest-taxes,da=revenue*a.da,maintenance=revenue*a.maintenance,growthCapex=revenue*c.growthCapex,wc=revenue*c.wc,sbc=revenue*a.sbc,settlement=sbc*a.netSettlement;
   const idcCash=netIncome+da-maintenance-wc;
   const idc=(ebit-a.normalizedAnchorInterest)*(1-a.tax)+da-maintenance-wc;
   const terminalFlow=idc-growthCapex-c.mna;
   const fcff=ebit*(1-a.tax)+da-maintenance-wc,fcffEconomic=fcff-growthCapex-c.mna;
   const cfo=netIncome+da+sbc-wc,cashFCF=cfo-maintenance-growthCapex,reserve=(revenue-ebit)*a.cashReserveMonths/12,annualCash=cashFCF-c.mna-settlement-due,beforeRepurchase=liquidity+annualCash,financingGap=Math.max(0,reserve-beforeRepurchase);
   const renewal=i>=3&&c.renewAuthorization;
   if(i>=3&&!c.renewAuthorization)auth=0;
   const limit=renewal?Infinity:auth;
   const grossRepurchases=Math.min(Math.max(0,annualCash)*c.buybackAllocation,Math.max(0,beforeRepurchase-reserve),limit,offsetOnly?sbc-settlement:Infinity);
   if(!renewal)auth-=grossRepurchases;
   const repurchasePrice=p*(1+priceGrowth)**(i+.5),issuanceProxy=(sbc-settlement)/repurchasePrice,repurchasedShares=grossRepurchases/repurchasePrice,endShares=shares+issuanceProxy-repurchasedShares,averageShares=(shares+endShares)/2,endLiquidity=beforeRepurchase-grossRepurchases,endDebt=debt-due;
   const row={year,revenue,margin,ebit,grossInterest,cashInterest,netInterest,taxes,netIncome,da,maintenance,growthCapex,wc,sbc,settlement,idcCash,idc,terminalFlow,fcff,fcffEconomic,cfo,cashFCF,mna:c.mna,openingLiquidity:liquidity,reserve,due,annualCash,beforeRepurchase,financingGap,grossRepurchases,authorizationRemaining:renewal?null:auth,renewalAssumed:renewal,repurchasePrice,openingShares:shares,issuanceProxy,repurchasedShares,averageShares,endShares,epsProxy:netIncome/averageShares,openingDebt:debt,endDebt,endLiquidity,excessCash:Math.max(0,endLiquidity-reserve)};
   if(Math.abs(row.endLiquidity-(row.openingLiquidity+row.cashFCF-row.mna-row.settlement-row.due-row.grossRepurchases))>1e-8||Math.abs(row.endShares-(row.openingShares+row.issuanceProxy-row.repurchasedShares))>1e-8||row.endShares<=0||row.endDebt<0||row.grossRepurchases<0||(!renewal&&auth<-.00001))throw Error("Bridge failed");
   rows.push(row);liquidity=endLiquidity;debt=endDebt;shares=endShares;
  }
  const last=rows.at(-1),financed=rows.every(r=>r.financingGap===0);
  const enterprise=last.terminalFlow*c.exitMultiple,equity=enterprise-last.endDebt+last.excessCash;
  const terminalPrice=financed&&equity>0?equity/last.endShares:null;
  const unadjustedPrice=financed?(last.idc*c.exitMultiple-last.endDebt+last.excessCash)/last.endShares:null;
  const noExcessPrice=financed?(enterprise-last.endDebt)/last.endShares:null;
  const pvFlows=rows.reduce((s,r,i)=>s+r.fcffEconomic/(1+c.wacc)**(i+1),0),terminalEvDCF=last.fcffEconomic*(1+c.perpetualGrowth)/(c.wacc-c.perpetualGrowth),pvTerminal=terminalEvDCF/(1+c.wacc)**5,initialReserve=(f.revenue-f.ebit)*a.cashReserveMonths/12,initialExcess=Math.max(0,cash-initialReserve),dcfPrice=(pvFlows+pvTerminal-principal+initialExcess)/spot;
  return {rows,financed,terminalPrice,enterprise,equity,unadjustedPrice,noExcessPrice,dcf:{pvFlows,terminalEvDCF,pvTerminal,terminalShare:pvTerminal/(pvFlows+pvTerminal),initialReserve,initialExcess,price:dcfPrice},priceGrowth};
 }
 const results={};
 for(const [name,c] of Object.entries(data.cases)){
  let rate=c.buybackPriceGrowth;let v;
  for(let i=0;i<100;i++){
   v=project(c,rate);
   if(v.terminalPrice===null)break;
   const implied=(v.terminalPrice/p)**(1/N)-1;
   if(Math.abs(implied-rate)<1e-11){rate=implied;break}
   rate=(rate+implied)/2;
  }
  v=project(c,rate);
  const cagr=v.terminalPrice===null?null:(v.terminalPrice/p)**(1/N)-1;
  if(cagr!==null&&Math.abs(cagr-rate)>1e-8)throw Error("Repurchase path did not converge");
  const last=v.rows.at(-1);
  const dcfSensitivity=[];
  for(const wacc of [.08,.09,.10,.11,.12])for(const gg of [0,.01,.02,.03]){
   const pv=v.rows.reduce((s,q,i)=>s+q.fcffEconomic/(1+wacc)**(i+1),0);
   const tv=last.fcffEconomic*(1+gg)/(wacc-gg)/(1+wacc)**5;
   dcfSensitivity.push({wacc,g:gg,price:(pv+tv-principal+v.dcf.initialExcess)/spot});
  }
  results[name]={assumptions:c,...v,cagr,entryPrices:v.terminalPrice===null?null:Object.fromEntries([.10,.12,.15,.20].map(x=>[x,v.terminalPrice/(1+x)**N])),multipleSensitivity:[6,8,10,12,14,16,18].map(x=>({multiple:x,price:(last.terminalFlow*x-last.endDebt+last.excessCash)/last.endShares,cagr:(((last.terminalFlow*x-last.endDebt+last.excessCash)/last.endShares)/p)**(1/N)-1,nature:"partial sensitivity; shares and liquidity held fixed"})),buybackSensitivity:a.repurchasePriceGrowthSensitivity.map(x=>{const q=project(c,x);return {priceGrowth:x,target:q.terminalPrice,endShares:q.rows.at(-1).endShares,excessCash:q.rows.at(-1).excessCash}}),offsetOnlySensitivity:(()=>{const q=project(c,rate,true);return{target:q.terminalPrice,endShares:q.rows.at(-1).endShares,excessCash:q.rows.at(-1).excessCash}})(),dcfSensitivity,fy27GuideComparison:{avgShares:v.rows[0].averageShares,guideAvgShares:o.guidance.avgDilutedShares,cfo:v.rows[0].cfo,guideCFO:o.guidance.cfo,epsProxy:v.rows[0].epsProxy,guideEPS:(o.guidance.epsLow+o.guidance.epsHigh)/2}};
 }
 return {version:data.version,reference:data.reference,actual,results};
}
export const result = calculate(data);
if (process.argv[1]?.endsWith("adbe_framework_candidate.mjs")) console.log(JSON.stringify(result,null,2));
