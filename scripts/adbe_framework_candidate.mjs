// ADBE research candidate; not ratified; Node standard library, no network.
// Execute: node scripts/adbe_framework_candidate.mjs
export const data = {
  "version": "ADBE v2.0-candidate.1 / framework 2026-12-08.3",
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
    "buybackRationale": "cash budget, not imposed terminal shares. Existing 22,530 authorization capped through FY29; any renewal modeled explicitly beginning FY30 (not approved). Allocation share applies to annual cash after capex, acquisitions, tax settlement and note maturities, subject to floor. Assumed repurchase price path is independent of terminal valuation. No dividends assumed. Projected issuance from SBC net of net settlement is a proxy, not exact shares issued; compare guidance weighted average using linear net retirement."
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
 const fy26=o.FY26,fy25=o.FY25;
 const cash=fy26.cash+fy26.shortInvestments, carryingDebt=fy26.currentDebt+fy26.longDebt;
 const spotProxy=fy25.spotSharesRounded*(1-fy26.shareReductionRounded), principal=o.notes.reduce((s,n)=>s+n.principal,0);
 const agg=Object.fromEntries(Object.keys(o.cash9M).filter(k=>k!=="source").map(k=>[k,o.cash9M[k]+o.cashQ4[k]]));
 const actual={...agg,cashFCF:agg.cfo-agg.capex,cashFCFLessSBC:agg.cfo-agg.capex-agg.sbc,afterMnaRepurchases:agg.cfo-agg.capex-agg.acquisitions-agg.repurchases,afterEquitySettlement:agg.cfo-agg.capex-agg.acquisitions-agg.repurchases-agg.equityNetSettlement,otherCFO:agg.cfo-fy26.netIncome-agg.da-agg.sbc,netDebtCarrying:carryingDebt-cash,principalVsCarrying:principal-carryingDebt,spotProxy,spotReferenceEV:p*spotProxy+carryingDebt-cash,normalizedIDC:(fy26.ebit-a.normalizedAnchorInterest)*(1-a.tax)+agg.da-fy26.revenue*a.maintenance,margin:fy26.ebit/fy26.revenue,priorMargin:fy25.ebit/fy25.revenue,revenueGrowth:fy26.revenue/fy25.revenue-1};
 actual.proxyMultiple=actual.spotReferenceEV/actual.normalizedIDC;
 actual.guidanceGrowth=(o.guidance.revenueLow+o.guidance.revenueHigh)/2/fy26.revenue-1;
 actual.guidanceGrowth52Weeks=((o.guidance.revenueLow+o.guidance.revenueHigh)/2-o.guidance.extraWeek)/fy26.revenue-1;
 actual.guidanceImpliedNI=(o.guidance.epsLow+o.guidance.epsHigh)/2*o.guidance.avgDilutedShares;
 actual.guidanceImpliedMargin=(actual.guidanceImpliedNI/(1-o.guidance.gaapTax)+a.normalizedAnchorInterest)/((o.guidance.revenueLow+o.guidance.revenueHigh)/2);
 const results={};
 for(const [name,c] of Object.entries(data.cases)){
  let liquidity=cash,debt=principal,shares=spotProxy,auth=fy26.authorizationRemaining,revenue=c.fy27;
  const rows=[];
  for(let i=0;i<5;i++){
   const year=2027+i;
   if(i===1)revenue=(revenue-o.guidance.extraWeek)*(1+c.growth[0]);
   if(i>1)revenue*=1+c.growth[i-1];
   const margin=c.startMargin+(c.endMargin-c.startMargin)*i/4,ebit=revenue*margin;
   const due=o.notes.filter(n=>n.year===year).reduce((s,n)=>s+n.principal,0);
   const grossInterest=o.notes.filter(n=>n.year>=year).reduce((s,n)=>s+n.principal*n.coupon*(n.year===year?.5:1),0);
   const cashInterest=liquidity*a.cashYield,netInterest=grossInterest-cashInterest;
   const taxes=(ebit-netInterest)*a.tax,netIncome=ebit-netInterest-taxes,da=revenue*a.da,maintenance=revenue*a.maintenance,growthCapex=revenue*c.growthCapex,wc=revenue*c.wc,sbc=revenue*a.sbc,settlement=sbc*a.netSettlement;
   const idc=netIncome+da-maintenance-wc;
   const fcff=ebit*(1-a.tax)+da-maintenance-wc;
   const fcffEconomic=fcff-growthCapex-c.mna;
   const cfo=netIncome+da+sbc-wc,cashFCF=cfo-maintenance-growthCapex;
   const reserve=(revenue-ebit)*a.cashReserveMonths/12;
   const annualCash=cashFCF-c.mna-settlement-due;
   const beforeRepurchase=liquidity+annualCash;
   const financingGap=Math.max(0,reserve-beforeRepurchase);
   // No assumed new financing; if liquidity falls below floor, report as unfunded.
   const renewal=i>=3&&c.renewAuthorization;
   if(i>=3&&!c.renewAuthorization)auth=0;
   const limit=renewal?Infinity:auth;
   const grossRepurchases=Math.min(Math.max(0,annualCash)*c.buybackAllocation,Math.max(0,beforeRepurchase-reserve),limit);
   if(!renewal)auth-=grossRepurchases;
   const repurchasePrice=p*(1+c.buybackPriceGrowth)**(i+.5);
   const issuanceProxy=(sbc-settlement)/repurchasePrice;
   const repurchasedShares=grossRepurchases/repurchasePrice;
   const endShares=shares+issuanceProxy-repurchasedShares,averageShares=(shares+endShares)/2;
   const endLiquidity=beforeRepurchase-grossRepurchases,endDebt=debt-due;
   const row={year,revenue,margin,ebit,grossInterest,cashInterest,netInterest,taxes,netIncome,da,maintenance,growthCapex,wc,sbc,settlement,idc,fcff,fcffEconomic,cfo,cashFCF,mna:c.mna,openingLiquidity:liquidity,reserve,due,annualCash,beforeRepurchase,financingGap,grossRepurchases,authorizationRemaining:renewal?null:auth,renewalAssumed:renewal,repurchasePrice,openingShares:shares,issuanceProxy,repurchasedShares,averageShares,endShares,epsProxy:netIncome/averageShares,openingDebt:debt,endDebt,endLiquidity,excessCash:Math.max(0,endLiquidity-reserve)};
   if(Math.abs(row.endLiquidity-(row.openingLiquidity+row.cashFCF-row.mna-row.settlement-row.due-row.grossRepurchases))>1e-8||Math.abs(row.endShares-(row.openingShares+row.issuanceProxy-row.repurchasedShares))>1e-8||row.endShares<=0||row.endDebt<0)throw Error("Bridge failed");
   rows.push(row);liquidity=endLiquidity;debt=endDebt;shares=endShares;
  }
  const last=rows.at(-1),financed=rows.every(r=>r.financingGap===0);
  const enterprise=last.idc*c.exitMultiple, equity=enterprise-last.endDebt+last.excessCash;
  const terminalPrice=financed?Math.max(0,equity)/last.endShares:null;
  const noExcessPrice=financed?Math.max(0,enterprise-last.endDebt)/last.endShares:null;
  const reinvestmentAdjustedPrice=financed?Math.max(0,(last.idc-last.growthCapex-last.mna)*c.exitMultiple-last.endDebt+last.excessCash)/last.endShares:null;
  const pvFlows=rows.reduce((s,r,i)=>s+r.fcffEconomic/(1+c.wacc)**(i+1),0);
  const terminalEvDCF=last.fcffEconomic*(1+c.perpetualGrowth)/(c.wacc-c.perpetualGrowth),pvTerminal=terminalEvDCF/(1+c.wacc)**5;
  const initialReserve=(fy26.revenue-fy26.ebit)*a.cashReserveMonths/12,initialExcess=Math.max(0,cash-initialReserve);
  const dcfPrice=(pvFlows+pvTerminal-principal+initialExcess)/spotProxy;
  results[name]={assumptions:c,rows,financed,terminalPrice,enterprise,equity,noExcessPrice,reinvestmentAdjustedPrice,cagr:terminalPrice===null?null:(terminalPrice/p)**(1/N)-1,entryPrices:terminalPrice===null?null:Object.fromEntries([.10,.12,.15,.20].map(x=>[x,terminalPrice/(1+x)**N])),dcf:{pvFlows,terminalEvDCF,pvTerminal,terminalShare:pvTerminal/(pvFlows+pvTerminal),initialReserve,initialExcess,price:dcfPrice},multipleSensitivity:[6,8,10,12,14,16,18].map(x=>({multiple:x,price:(last.idc*x-last.endDebt+last.excessCash)/last.endShares,cagr:(((last.idc*x-last.endDebt+last.excessCash)/last.endShares)/p)**(1/N)-1})),fy27GuideComparison:{avgShares:rows[0].averageShares,guideAvgShares:o.guidance.avgDilutedShares,cfo:rows[0].cfo,guideCFO:o.guidance.cfo,epsProxy:rows[0].epsProxy,guideEPS:(o.guidance.epsLow+o.guidance.epsHigh)/2}};
 }
 return {version:data.version,reference:data.reference,actual,results};
}
export const result = calculate(data);
if (process.argv[1]?.endsWith("adbe_framework_candidate.mjs")) console.log(JSON.stringify(result,null,2));
