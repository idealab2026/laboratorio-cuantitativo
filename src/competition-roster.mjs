// Contract for an independently operated institutional MIDAS strategy catalogue.
// No network requests, user-account data, provider authorizations or trade simulation.
const IDENTIFIER=/^IL-\d{3}$/;
const DAY=/^\d{4}-\d\d-\d\d$/;
const HEX=/^[0-9a-f]{64}$/;
const safeNumber=v=>v===null||(typeof v==="number"&&Number.isFinite(v));
const optionalDay=v=>v===null||(typeof v==="string"&&DAY.test(v)&&Number.isFinite(Date.parse(v+"T00:00:00Z")));
const nullMetrics=entry=>entry.currency===null&&entry.first_session===null&&entry.last_session===null&&
  entry.initial_capital===null&&entry.last_equity===null&&entry.return_pct===null&&
  entry.day_return_pct===null&&Object.values(entry.risk).every(x=>x===null)&&
  entry.positions===null&&entry.pending_orders===null&&entry.history.length===0&&
  entry.comparison.eligible===false&&entry.comparison.universe_id===null;
const weeklyName="Ichimoku semanal · S&P 500 (9/26/52)";
const classicGroup="S&P 500 · cartera ampliada";
export function verifyFullRoster(doc){
 const expanded=doc?.expected===65;
 if(!doc||doc.schema!=="idea_lab_strategy_coverage_v1"||
    doc.data_class!=="institutional_registry_without_market_results"||
    doc.notice!=="Functional slots only. No live ledger, trade, prices, inferred returns or imported private research history."||
    (!expanded&&doc.expected!==64)||!Array.isArray(doc.entries)||doc.entries.length!==doc.expected)
  throw Error("Wrong institutional strategy register");
 const seen=new Set(),groups=new Map();
 const sourceKeys=["slot","group","name","record_status","activity","currency","first_session","last_session",
  "initial_capital","last_equity","return_pct","day_return_pct","risk","positions","pending_orders","history","comparison"];
 for(const item of doc.entries){
  if(!item||Object.keys(item).sort().join("|")!==[...sourceKeys].sort().join("|")||
     !IDENTIFIER.test(item.slot||"")||seen.has(item.slot)||
     typeof item.name!=="string"||item.name.length<2||item.name.length>100||
     typeof item.group!=="string"||item.group.length<2||item.group.length>100||
     !["not_migrated","verified_institutional"].includes(item.record_status)||
     !["unavailable","pending","cash","active","paused","error"].includes(item.activity))
    throw Error("Unknown strategy identity or lifecycle");
  seen.add(item.slot);groups.set(item.group,(groups.get(item.group)||0)+1);
  if(!item.risk||Object.keys(item.risk).sort().join("|")!==
      ["volatility_pct","max_drawdown_pct","sharpe_0rf"].sort().join("|")||
     !Object.values(item.risk).every(safeNumber)||
     !item.comparison||Object.keys(item.comparison).sort().join("|")!==["eligible","universe_id"].sort().join("|")||
     typeof item.comparison.eligible!=="boolean"||
     !(item.comparison.universe_id===null||typeof item.comparison.universe_id==="string")||
     !optionalDay(item.first_session)||!optionalDay(item.last_session)||
     !["USD","EUR",null].includes(item.currency)||
     ![item.initial_capital,item.last_equity,item.return_pct,item.day_return_pct].every(safeNumber)||
     !(item.positions===null||Number.isInteger(item.positions)&&item.positions>=0)||
     !(item.pending_orders===null||Number.isInteger(item.pending_orders)&&item.pending_orders>=0)||
     !Array.isArray(item.history)||item.history.length>2000)
    throw Error("Untrusted or non-finite portfolio fields");
  if(item.record_status==="not_migrated"){
   if(item.activity!=="unavailable"||!nullMetrics(item))throw Error("Unmigrated strategy cannot report returns or positions");
  }else{
   // Prevent false verification through a static fixture: production operation
   // requires a separate signed institutional ledger and effective data rights.
   throw Error("Verified live ledgers require an independent source adapter; not supported by this public-only file");
  }
 }
 const promoted=doc.entries.find(x=>x.slot==="IL-057")?.group==="S&P 500 · cartera ampliada";
 for(let n=1;n<=64;n++)if(!seen.has("IL-"+String(n).padStart(3,"0")))throw Error("Missing historical slot");
 const weekly=doc.entries.find(x=>x.slot==="IL-068");
 if(expanded&&(!promoted||weekly?.group!==classicGroup||weekly?.name!==weeklyName))
  throw Error("Invalid weekly Ichimoku registration");
 const required=[9,9,9,expanded?11:promoted?10:9,1,1,1,2,2,1,4,promoted?15:16].sort((a,b)=>a-b);
 const found=[...groups.values()].sort((a,b)=>a-b);
 if(JSON.stringify(required)!==JSON.stringify(found))throw Error("Incomplete strategy-family coverage");
 return {count:seen.size,groups:[...groups].map(([name,count])=>({name,count})),
  migrated:0,active:0,withReturns:0};
}
// Project the current mandate after validating the immutable coverage snapshot.
// The central catalogue records the original research family, not paper activity.
export function currentRoster(doc){
 verifyFullRoster(doc);
 const entries=doc.entries.map(item=>item.slot==="IL-057"?
  {...item,group:"S&P 500 · cartera ampliada",name:"Ichimoku diario · S&P 500 (9/26/52)"}:item);
 if(doc.expected===64){
  // The signed 64-row snapshot is historical. Add an unmarked identity only.
  // All economic evidence comes from the separately verified weekly journal.
  entries.push({slot:"IL-068",group:classicGroup,name:weeklyName,record_status:"not_migrated",
   activity:"unavailable",currency:null,first_session:null,last_session:null,initial_capital:null,
   last_equity:null,return_pct:null,day_return_pct:null,
   risk:{volatility_pct:null,max_drawdown_pct:null,sharpe_0rf:null},
   positions:null,pending_orders:null,history:[],comparison:{eligible:false,universe_id:null}});
 }
 const projected={...doc,expected:entries.length,entries};
 verifyFullRoster(projected);
 return projected;
}
export function filterRoster(doc,{group="",query=""}={}){
 verifyFullRoster(doc);
 const q=String(query).trim().toLocaleLowerCase("es");
 return doc.entries.filter(x=>(!group||x.group===group)&&
  (!q||[x.slot,x.group,x.name].some(v=>v.toLocaleLowerCase("es").includes(q))));
}

/* Technical readiness is a separate axis from source-attested economic activity.
 * Counts describe installed code paths only; no positions or returns are inferred.
 */
export function technicalStage(slot){
 if(slot==="IL-068")return {id:"weekly_classic",label:"Motor clásico semanal · apertura siguiente"};
 if(!IDENTIFIER.test(slot)||Number(slot.slice(3))<1||Number(slot.slice(3))>64)
  throw Error("Unknown institutional strategy slot");
 const id=Number(slot.slice(3));
 if(id===57)return {id:"daily_classic",label:"Motor clásico diario · apertura siguiente"};
 if(id<=2||(id>=10&&id<=18)||id===38||id===39)
  return {id:"book_unstarted",label:"Motor paper preparado · sin iniciar"};
 if(id>=19&&id<=27)
  return {id:"signal_contract",label:"Contrato semanal · sin modelos certificados"};
 return {id:"pending",label:"Implementación pendiente"};
}
export function technicalCoverage(roster){
 verifyFullRoster(roster);
 const totals={book_unstarted:0,signal_contract:0,daily_classic:0,pending:0};
 if(roster.expected===65)totals.weekly_classic=0;
 for(const x of roster.entries)totals[technicalStage(x.slot).id]++;
 if(totals.book_unstarted!==13||totals.signal_contract!==9||
    totals.daily_classic!==1||totals.pending!==41||(roster.expected===65&&totals.weekly_classic!==1))throw Error("Unexpected technical readiness");
 return totals;
}


/** Independent research queue: never included in the 64 signed prospective book slots. */
export function verifyStrategyCandidates(doc){
 if(!doc||doc.schema!=="idea_lab_research_candidate_register_v1"||
  doc.data_class!=="research_proposals_without_market_results"||
  !DAY.test(doc.as_of||"")||!Array.isArray(doc.candidates)||![2,3].includes(doc.candidates.length))
  throw Error("Unknown research candidate registry");
 const seen=new Set();
 const allowedKeys=["id","ordinal","name","group","subject","status","universe",
  "first_signal_at","last_session","return_pct","day_return_pct","positions",
  "method","rule","research_requirements","validation","limitations","source","source_name","data_reference"];
 for(const [index,c] of doc.candidates.entries()){
  if(!c||Object.keys(c).sort().join("|")!==allowedKeys.sort().join("|")||
   !/^IL-R\d{3}$/.test(c.id||"")||seen.has(c.id)||
   c.id!==`IL-R00${index+1}`||c.ordinal!==65+index||typeof c.name!=="string"||c.name.length<3||c.name.length>100||
   typeof c.group!=="string"||c.group.length<3||c.group.length>100||
   !Array.isArray(c.universe)||c.universe.length<1||c.universe.length>8||
   !c.universe.every(t=>/^[A-Z]{1,5}$/.test(t)||(c.id==="IL-R002"&&["S&P-derived 503","SPY (benchmark)"].includes(t))||(c.id==="IL-R003"&&["Global small/mid caps (pendiente)","Refino · EE. UU., Japón y Australia"].includes(t)))||
   c.first_signal_at!==null||c.last_session!==null||
   c.return_pct!==null||c.day_return_pct!==null||c.positions!==null)
   throw Error("Candidate cannot be declared as an executed investment strategy");
  seen.add(c.id);
  for(const key of ["subject","status","method","rule","research_requirements","validation","limitations","source_name"]){
   if(typeof c[key]!=="string"||!c[key]||c[key].length>1200)
    throw Error("Invalid research candidate description");
  }
  if(!((c.id==="IL-R001"&&c.source==="https://doi.org/10.1017/S0022109023001448"&&
      c.data_reference==="https://catalog.data.gov/dataset/national-agriculture-imagery-program-naip-imagery")||
     (c.id==="IL-R002"&&c.source==="https://github.com/TauricResearch/TradingAgents"&&
      c.data_reference==="https://github.com/idealab2026/laboratorio-cuantitativo/tree/main/multi_agent")||
     (c.id==="IL-R003"&&c.source==="https://www.youtube.com/@Buy_The_Dip"&&
      c.data_reference==="https://github.com/idealab2026/laboratorio-cuantitativo/blob/main/buy_the_dip_strategy/README.md")))
   throw Error("Research reference not allowlisted");
 }
 return {candidates:doc.candidates.length,registeredPaperSlots:64};
}
export function filterStrategyCandidates(doc,{group="",query=""}={}){
 verifyStrategyCandidates(doc);
 const q=String(query).trim().toLocaleLowerCase("es");
 return doc.candidates.filter(c=>(!group||group===c.group)&&
  (!q||[c.id,c.name,c.group,c.subject,...c.universe].some(v=>v.toLocaleLowerCase("es").includes(q))));
}

/** Present GS paper books in the same ranking without changing their identity or history. */
// A suspended instrument keeps its original weight in the signed decision.
export function gsSuspended(signal,ticker="MKTX"){
 return signal?.target_session>="2026-12-21"&&ticker==="MKTX"&&Object.hasOwn(signal.weights||{},ticker);
}
export function gsCompetitionRows(doc){
 if(!doc)return [];
 if(doc.schema!=="midas.gs_quant_research.v1"||doc.initial_capital!==100000||doc.currency!=="USD"||
    !doc.books||typeof doc.books!=="object")throw Error("Unverified GS paper source");
 return Object.entries(doc.books).map(([id,b])=>{
  if(!/^GS-(0[1-5]|SPY)$/.test(id)||typeof b.name!=="string"||!Array.isArray(b.history)||
     !b.positions||!Array.isArray(b.trades))throw Error("Invalid GS paper book");
  const history=b.history,last=history.at(-1),previous=history.at(-2);
  if(history.some((p,i)=>!DAY.test(p.date||"")||!Number.isFinite(p.nav)||p.nav<=0||
       (i&&p.date<=history[i-1].date)))throw Error("Invalid GS paper history");
  let peak=doc.initial_capital,drawdown=0;
  for(const p of history){peak=Math.max(peak,p.nav);drawdown=Math.min(drawdown,100*(p.nav/peak-1));}
  const activity=b.status==="awaiting_first_signal"?"Pendiente de primer cierre":
   b.status==="blocked"?"Bloqueado: "+(b.diagnostic||"sin evidencia"):
   gsSuspended(b.pending)?Object.keys(b.pending.weights).filter(t=>!gsSuspended(b.pending,t)).length+" objetivos · MKTX excluida por fusión · "+b.pending.target_session:
   b.pending?"Señal fijada · "+Object.keys(b.pending.weights||{}).length+" objetivos · "+b.pending.target_session:
   "Sin nueva señal";
  return {id,name:id+" · "+b.name,group:"GS Quant · investigación",gs:true,benchmark:id==="GS-SPY",
   candidate:null,record:{activity,currency:"USD",first_session:history[0]?.date??null,
    last_session:last?.date??null,session_count:history.length,initial_capital:doc.initial_capital,
    last_equity:last?.nav??null,return_pct:last?100*(last.nav/doc.initial_capital-1):null,
    day_return_pct:last&&previous?100*(last.nav/previous.nav-1):null,
    positions:Object.keys(b.positions).length,pending_orders:Object.keys(b.pending?.weights||{}).filter(t=>!gsSuspended(b.pending,t)).length,
    risk:{max_drawdown_pct:history.length?drawdown:null},history,comparison:{eligible:false},
    comparison_note:"Campaña desde el 25/11; aperturas anteriores simuladas con OHLC"}};
 });
}


/**
 * Sort the displayed competition records without mutating the roster/ledgers.
 * Numeric missing data (including an absent satellite NAV) always sorts last.
 * Presentation order must not be interpreted as economic comparability.
 */
export const FULL_SORT_KEYS=Object.freeze(["name","group","activity","start","sessions","date","currency",
 "return","day","volatility","drawdown","positions","comparison","curve"]);
export function sortFullCompetitionRows(rows,{key="name",ascending=true}={}){
 if(!Array.isArray(rows)||!FULL_SORT_KEYS.includes(key)||typeof ascending!=="boolean")
  throw Error("Unsupported competition sort column/direction");
 const metric=row=>{
  const r=row.record;
  switch(key){
   case "name":return row.name;
   case "group":return row.group;
   case "activity":return r?.activity??row.candidate?.status??null;
   case "start":return r?.first_session??null;
   case "sessions":return r?.session_count??(Array.isArray(r?.history)?r.history.length:null);
   case "date":return r?.last_session??null;
   case "currency":return r?.currency??null;
   case "return":return r?.return_pct??null;
   case "day":return r?.day_return_pct??null;
   case "volatility":return r?.risk?.volatility_pct??null;
   case "drawdown":return r?.risk?.max_drawdown_pct??null;
   case "positions":return r?.positions??null;
   case "comparison":return r?.comparison?.eligible===true?1:r?0:null;
   case "curve":return Array.isArray(r?.history)&&r.history.length>=2?r.history.length:null;
  }
 };
 const value=row=>{
  const raw=metric(row);
  return raw===null||raw===undefined||raw===""||
   typeof raw==="number"&&!Number.isFinite(raw)?null:raw;
 };
 const collator=new Intl.Collator("es",{numeric:true,sensitivity:"base"});
 return [...rows].sort((a,b)=>{
  const left=value(a),right=value(b);
  if(left===null||right===null){
   if(left===null&&right!==null)return 1;
   if(right===null&&left!==null)return -1;
  }else{
   const cmp=typeof left==="number"&&typeof right==="number"?
    Math.sign(left-right):collator.compare(String(left),String(right));
   if(cmp)return ascending?cmp:-cmp;
   if(key==="positions"){
    const pa=a.record?.pending_orders??null,pb=b.record?.pending_orders??null;
    if(pa!==null&&pb!==null&&pa!==pb)return ascending?pa-pb:pb-pa;
   }
  }
  return collator.compare(String(a.id),String(b.id));
 });
}


/**
 * MIDAS competition lifecycle is orthogonal to market return and technical
 * readiness. "Active" means a slot belongs to the CURRENT paper comparison
 * cohort, NOT that a scheduled job necessarily succeeded on a given day.
 * Historical books stay visible but cannot win the current leaderboard.
 * A research candidate does not consume one of the 64 institutional slots.
 *
 * These ranges are versioned against the audited 64-slot public roster:
 *  - IL-001..009: retired 8-asset campaign
 *  - IL-010..027, IL-037..044, IL-057, IL-068: current paper cohort (benchmarks too)
 *  - IL-028..036: deferred weekly settlement archive, retired 2026-12-08
 *  - IL-045..048: retired four-model historical campaign
 *  - IL-049..056, IL-058..064: unfunded/unadmitted historical ideas or development
 */
export const COMPETITION_PHASES=Object.freeze(["active","obsolete","development"]);
export function strategyCompetitionPhase(id){
 if(/^IL-R\d{3}$/.test(id))return "development";
 if(!IDENTIFIER.test(id))throw Error("Unknown competition strategy ID");
 const n=Number(id.slice(3));
 if(id==="IL-068")return "active";
 if(!Number.isInteger(n)||n<1||n>64)throw Error("Strategy slot outside signed catalogue");
 if((n>=10&&n<=27)||(n>=37&&n<=44)||n===57)return "active";
 if(n<=9||(n>=28&&n<=36)||(n>=45&&n<=48))return "obsolete";
 return "development";
}
export function partitionCompetitionRows(rows){
 if(!Array.isArray(rows))throw Error("Expected competition strategy rows");
 const groups={active:[],obsolete:[],development:[]},seen=new Set();
 for(const row of rows){
  const id=row?.id??row?.slot;
  if(typeof id!=="string"||seen.has(id))throw Error("Duplicate or missing competition identity");
  seen.add(id);
  groups[strategyCompetitionPhase(id)].push(row);
 }
 return groups;
}

/** A bounded display of an institutional paper ledger and its forward evidence. */
export function debatePaperRecord(doc){
 if(!doc||doc.schema!=="idealab_debate_public_v1")throw Error("Unknown Debate Alpha paper report");
 if(doc.status==="unavailable")return null;
 if(doc.status!=="paper"||doc.initial_capital!==100000||!HEX.test(doc.ledger_sha256||"")||
    !Array.isArray(doc.history)||!doc.history.length||doc.history.length>2000||
    !Number.isInteger(doc.positions)||doc.positions<0||doc.positions>5||
    !Number.isInteger(doc.fills)||doc.fills<0||!Number.isInteger(doc.pending_targets)||doc.pending_targets<0||doc.pending_targets>5)
  throw Error("Invalid Debate Alpha paper report");
 for(const [i,p] of doc.history.entries()){
  if(!DAY.test(p.date||"")||!Number.isFinite(Date.parse(p.date+"T00:00:00Z"))||
     (i&&p.date<=doc.history[i-1].date)||!Number.isFinite(p.nav)||p.nav<=0||
     !Number.isFinite(p.cash)||p.cash<0||!Number.isInteger(p.positions)||p.positions<0||p.positions>5||
     typeof p.recovered_close_only!=="boolean")throw Error("Invalid Debate Alpha NAV observation");
 }
 const history=doc.history,last=history.at(-1),previous=history.at(-2);
 if(last.date!==doc.last_session||last.positions!==doc.positions)throw Error("Inconsistent Debate Alpha last session");
 let benchmark=null;
 if(doc.benchmark!==null&&doc.benchmark!==undefined){
  const b=doc.benchmark;
  if(b.symbol!=="SPY"||b.method!=="first_close_hold_dividends_cash_no_costs"||
     b.initial_capital!==doc.initial_capital||!Array.isArray(b.history)||b.history.length!==history.length||
     b.first_session!==history[0].date||b.last_session!==last.date||
     b.history.some((p,i)=>p.date!==history[i].date||!Number.isFinite(p.nav)||p.nav<=0)||
     Math.abs(b.history[0].nav-b.initial_capital)>0.000001)throw Error("Invalid same-session SPY benchmark");
  benchmark={return_pct:100*(b.history.at(-1).nav/b.initial_capital-1),history:b.history};
 }
 let forward=null;
 if(doc.forward_competition!==null&&doc.forward_competition!==undefined){
  const f=doc.forward_competition;
  if(!["awaiting_first_close","paper_active"].includes(f.status)||!DAY.test(f.target_session||"")||
     !Number.isFinite(Date.parse(f.target_session+"T00:00:00Z"))||!Number.isFinite(Date.parse(f.decision_issued_at_utc||""))||f.initial_capital!==doc.initial_capital||
     f.comparison_eligible!==false||f.scientific_validation!==false||!Array.isArray(f.history)||f.history.length>history.length)
   throw Error("Invalid forward competition proof");
  if(f.status==="awaiting_first_close"){
   if(f.first_session!==null||f.history.length||f.return_pct!==null||f.day_return_pct!==null)
    throw Error("Unstarted participant cannot report returns");
   forward={status:f.status,target_session:f.target_session,history:[]};
  }else{
   if(!DAY.test(f.first_session||"")||f.first_session<f.target_session||!f.history.length||
      f.history[0].date!==f.first_session||f.history[0].recovered_close_only!==false||
      Math.abs(f.history[0].nav-doc.initial_capital)>0.000001)
    throw Error("Invalid first forward close");
   const suffix=history.slice(-f.history.length);
   if(f.history.some((p,i)=>p.date!==suffix[i].date||p.nav!==suffix[i].nav||
       p.recovered_close_only!==suffix[i].recovered_close_only))throw Error("Forward history differs from journal");
   const ret=100*(last.nav/doc.initial_capital-1),before=f.history.length>1?f.history.at(-2).nav:doc.initial_capital;
   const day=100*(last.nav/before-1);
   if(!Number.isFinite(f.return_pct)||!Number.isFinite(f.day_return_pct)||
      Math.abs(f.return_pct-ret)>1e-8||Math.abs(f.day_return_pct-day)>1e-8)
    throw Error("Forward performance differs from recorded NAV");
   forward={status:f.status,target_session:f.target_session,first_session:f.first_session,
            history:f.history,return_pct:ret,day_return_pct:day};
  }
 }
 return {currency:"USD",first_session:history[0].date,last_session:last.date,benchmark,forward,
  session_count:history.length,initial_capital:doc.initial_capital,last_equity:last.nav,
  return_pct:100*(last.nav/doc.initial_capital-1),day_return_pct:previous?100*(last.nav/previous.nav-1):null,
  positions:doc.positions,pending_orders:doc.pending_targets,fills:doc.fills,history,
  openings:doc.openings??[],post_close_opening:doc.post_close_opening===true,
  recovered_sessions:history.filter(p=>p.recovered_close_only).length};
}

/** A provisional participant with no inferred fills or prior-period returns. */
export function debateCompetitionRow(candidate,doc){
 const f=doc?.forward;
 if(!candidate||candidate.id!=="IL-R002"||!f)return null;
 const active=f.status==="paper_active",history=f.history||[];
 let peak=100000,drawdown=0;
 for(const p of history){peak=Math.max(peak,p.nav);drawdown=Math.min(drawdown,100*(p.nav/peak-1));}
 return {id:candidate.id,name:candidate.name,group:candidate.group,item:null,candidate:null,provisional:true,
  record:{activity:active?"Paper provisional · "+doc.fills+" operaciones observadas":
   "En efectivo · espera el primer cierre desde "+f.target_session,
   currency:"USD",first_session:active?f.first_session:null,last_session:active?history.at(-1).date:null,
   session_count:history.length,initial_capital:100000,last_equity:active?history.at(-1).nav:null,
   return_pct:active?f.return_pct:null,day_return_pct:active?f.day_return_pct:null,
   risk:{max_drawdown_pct:active?drawdown:null},history,comparison:{eligible:false},
   comparison_note:"Participación experimental; la rentabilidad arranca con el primer cierre prospectivo. Sin comparabilidad ni ventaja estadística certificada."}};
}
/** IL-R003 competes prospectively, separately from the original 65 books. */
export function globalCycleRecord(doc){
 const count=(v,max=1000000)=>Number.isInteger(v)&&v>=0&&v<=max;
 const utc=s=>typeof s==="string"&&/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$/.test(s)&&Number.isFinite(Date.parse(s));
 const day=s=>DAY.test(s||"")&&optionalDay(s);
 const p=doc?.last_check;
 if(doc?.schema!=="midas.il-r003.prospective.v1"||doc.id!=="IL-R003"||doc.mode!=="paper"||
    doc.campaign!=="a9c2d4d9fa43c0d2409eaa04ef656d5318276c0e0cf9585eb8cb665ec2af93bc"||
    !HEX.test(doc.ledger_sha256||"")||!utc(doc.admitted_at)||doc.admitted_at!=="2026-12-30T12:01:49Z"||
    doc.first_review!=="2026-12-31"||doc.currency!=="USD"||doc.initial_capital!==100000||doc.eligible!==8||
    !count(doc.checks)||!doc.checks||!count(doc.funded_closes)||!count(doc.positions,8)||!count(doc.pending,8)||
    !utc(p?.at)||p.at<doc.admitted_at||!HEX.test(p.market_digest||"")||!HEX.test(p.evidence_digest||"")||
    !count(p.quotes,8)||!count(p.statements,p.quotes)||!count(p.ranked,p.statements)||
    !["abstain","cash","targets"].includes(p.full)||!["abstain","cash","targets"].includes(p.company_only)||
    (p.ranked<7&&p.full!=="abstain")||![null,"abstain","cash","targets"].includes(doc.last_decision)||
    !Array.isArray(doc.history)||!Array.isArray(doc.trades)||doc.fills!==doc.trades.length||
    doc.history.length>doc.funded_closes||doc.trades.length>doc.funded_closes*16||
    (doc.funded_closes?(!day(doc.last_control)||doc.last_control<doc.first_review):doc.last_control!==null)||
    (!doc.funded_closes&&(doc.last_decision!==null||doc.pending))||
    Object.hasOwn(doc,"return_pct")||Object.hasOwn(doc,"day_return_pct"))
   throw Error("Invalid global cycle journal");
 const h=doc.history;
 if(doc.fills===0?(h.length||doc.positions):h.length<2||h[0].nav!==doc.initial_capital||h.at(-1).date!==doc.last_control)
  throw Error("Unsupported global cycle exposure");
 let peak=doc.initial_capital,dd=0;
 for(const [i,row] of h.entries()){
   if(!day(row.date)||row.date<doc.first_review||(i&&row.date<=h[i-1].date)||!Number.isFinite(row.nav)||row.nav<=0)
    throw Error("Invalid global cycle NAV");
   peak=Math.max(peak,row.nav);dd=Math.min(dd,100*(row.nav/peak-1));
 }
 const ids=new Set(["XNYS.PBF","XNYS.DK","XNYS.PARR","XNYS.CVI","XTKS.5021.T","XTKS.5019.T","XASX.ALD.AX","XASX.VEA.AX"]);
 for(const [i,t] of doc.trades.entries()){
  if(!ids.has(t.id)||!utc(t.at)||!utc(t.decision)||t.at<=t.decision||(i&&t.at<doc.trades[i-1].at)||
     !h.some(r=>r.date+"T22:00:00Z"===t.decision)||t.at>doc.last_control+"T22:00:00Z"||
     !Number.isInteger(t.units)||!t.units||!Number.isFinite(t.price_usd)||t.price_usd<=0||
     !Number.isFinite(t.cost_usd)||t.cost_usd<=0)throw Error("Invalid global cycle fill");
 }
 const last=h.at(-1);
 return {currency:"USD",initial_capital:doc.initial_capital,first_session:h[0]?.date??null,last_session:last?.date??null,
   last_equity:last?.nav??null,session_count:h.length,history:h,positions:doc.positions,pending_orders:doc.pending,
   activity:doc.pending?"Objetivos pendientes":doc.positions?"Cartera invertida":p.full==="abstain"?"Abstención por datos":"En efectivo",
   return_pct:last?100*(last.nav/doc.initial_capital-1):null,day_return_pct:last?100*(last.nav/h.at(-2).nav-1):null,
   risk:{max_drawdown_pct:last?dd:null},comparison:{eligible:false},comparison_note:"Seguimiento prospectivo desde la primera operación simulada.",
   fills:doc.fills,trades:doc.trades,check:p,admission:doc.admitted_at,review:doc.first_review,controls:doc.funded_closes,
   last_control:doc.last_control,decision:doc.last_decision};
}

export function globalCycleRow(candidate,record){
 if(candidate?.id!=="IL-R003"||!record)return null;
 return {id:candidate.id,name:candidate.name,group:candidate.group,record,item:null,candidate:null,provisional:true};
}
