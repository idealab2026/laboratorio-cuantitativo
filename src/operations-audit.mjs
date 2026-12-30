// Read-only audit UI. No unrecorded fills, reasons or quote history are invented.
import {buildOperationLots,sortOperationLots,isModelledExit,longTradeQuantity} from "./operation-lots.mjs?v=b1851921e7ef";
const esc=s=>String(s??"").replaceAll("&","&amp;").replaceAll("<","&lt;").replaceAll(">","&gt;").replaceAll('"',"&quot;").replaceAll("'","&#39;");
const num=v=>typeof v==="number"&&Number.isFinite(v);
const day=v=>typeof v==="string"&&/^\d{4}-\d{2}-\d{2}$/.test(v);
const stamp=v=>Date.parse(v+"T00:00:00Z");
const fmt=v=>num(v)?new Intl.NumberFormat("es-ES",{minimumFractionDigits:2,maximumFractionDigits:3}).format(v):"No verificable";
const fmtUnits=v=>num(v)?new Intl.NumberFormat("es-ES",{maximumFractionDigits:6}).format(v):"No verificable";
function valueCell(a,currency){
 const unit=esc(currency||"");
 if(a.side==="corporate_action")return '<span class="audit-corporate-note">Conversión corporativa; no hubo precio de compraventa</span>';
 if(num(a.price))return '<span class="'+
  (isModelledExit(a)?"audit-price-market":"audit-price-execution")+
  '">'+esc(fmt(a.price))+' '+unit+
  '<small class="smallline">'+
  (isModelledExit(a)?
   "Precio utilizado en una simulación histórica":
   a.price_basis==="corporate_original_entry"?"Precio de compra original acreditado por la conversión":
   a.price_basis==="trade_entry_cost_derived"?"Precio reconstruido: coste registrado / unidades / (1 + comisión)":
   a.price_basis==="trade_net_proceeds_derived"?"Precio reconstruido: cobro registrado / unidades / (1 − comisión)":
   a.price_basis==="position_entry"?"Precio de entrada conservado de la posición":
   "Precio de ejecución conservado")+'</small></span>';
 if(num(a.reference_close))return '<span class="audit-price-market">'+esc(fmt(a.reference_close))+' '+unit+
  '<small class="smallline">Cierre de mercado de esta sesión (no es precio de orden)</small></span>';
 if(num(a.entry_price))return '<span class="audit-price-entry">'+esc(fmt(a.entry_price))+' '+unit+
  '<small class="smallline">Precio de entrada ('+esc(a.entry_date||"")+
  '). No es un cierre de esta sesión</small></span>';
 return '<span class="audit-missing-source">No se conserva el precio de esta sesión</span>';
}
const safePath=v=>v===null||typeof v==="string"&&v.length<170&&!/https?:|[<>@]|\.\./.test(v);
const ruleSources=new Set(["classic_sp500/run.py","weekly_ml/daily.py","weekly_ml/paper.py",
 "scripts/forward_weekly_ml_settlement.py","timesfm_strategy/run.py","timesfm_strategy/daily_run.py",
 "timesfm_strategy/forward_execution.py","tfm_shadow/paper.py"]);
const weeklyProxySources=new Set(["weekly_ml_daily_state/ledger.json","weekly_ml_state/ledger.json","timesfm_state/ledger.json"]);
const dailyProxySources=new Set(["timesfm_daily_state/ledger.json","tfm_state/ledger.json"]);
export function verifyOperationsAudit(doc){
 if(doc?.schema!=="midas_operations_audit_v1"||doc.purpose!=="read_only_paper_decision_evidence"||
    !doc.tracks||![64,65].includes(Object.keys(doc.tracks).length)||!day(doc.asof))
  throw Error("Contrato de historial de operaciones incorrecto");
 const count=Object.keys(doc.tracks).length;
 if(count===65&&doc.tracks["IL-068"]?.source_id!=="classic_sp500_ichimoku_weekly_9_26_52")
  throw Error("Identidad semanal no verificable");
 for(let i=1;i<=count;i++){
  const n=i===65?68:i;
  const id="IL-"+String(n).padStart(3,"0"),t=doc.tracks[id];
  if(!t||!["partial_executions_documented","nav_only_or_no_actions","no_executed_actions_documented"].includes(t.status)||
      !Array.isArray(t.sessions)||!t.prices||!safePath(t.source_path)||
      ![null,"EUR","USD"].includes(t.currency)||
      t.source_sha256!==null&&!/^[a-f0-9]{64}$/.test(t.source_sha256))
   throw Error("Libro paper no verificable");
  let previous="";
  for(const session of t.sessions){
   if(!day(session.date)||session.date<=previous||!Array.isArray(session.actions)||session.actions.length>2000)
    throw Error("Secuencia de sesiones inválida");
   previous=session.date;
   for(const a of session.actions){
    if(!/^[A-Z0-9][A-Z0-9.-]{0,13}$/.test(a.ticker||"")||
       !["buy","sell","hold","corporate_action"].includes(a.side)||
       !["recorded","not_recorded","inferred_position_continuity","engine_rule"].includes(a.reason_basis)||
       typeof a.reason!=="string"||a.reason.length>1000||!safePath(a.evidence)||
       a.price!==null&&(!num(a.price)||a.price<=0)||
       a.quantity!==null&&(!num(a.quantity)||a.quantity<=0)||
       a.fee!==undefined&&a.fee!==null&&(!num(a.fee)||a.fee<0)||
       a.signal_date!==null&&!day(a.signal_date)||
       a.entry_price!==undefined&&a.entry_price!==null&&(!num(a.entry_price)||a.entry_price<=0)||
       a.entry_date!==undefined&&!day(a.entry_date)||
       a.reference_close!==undefined&&(!num(a.reference_close)||a.reference_close<=0)||
       a.reference_sha256!==undefined&&!/^[a-f0-9]{64}$/.test(a.reference_sha256)||
       a.rule_source!==undefined&&!ruleSources.has(a.rule_source)||
       a.price_basis!==undefined&&
        !["book_fill","position_entry","corporate_original_entry","trade_entry_cost_derived",
          "trade_net_proceeds_derived","historical_week_close_proxy","historical_day_close_proxy","historical_simulation",
          "not_recorded","not_applicable"].includes(a.price_basis))
     throw Error("Fila de operación inválida");
    if(a.price_basis==="historical_week_close_proxy"&&
       (a.side!=="sell"||!weeklyProxySources.has(t.source_path)))
      throw Error("Weekly OHLC proxy misattributed as an executable price");
    if(a.price_basis==="historical_day_close_proxy"&&(a.side!=="sell"||!dailyProxySources.has(t.source_path)) ||
       a.price_basis==="historical_simulation"&&(a.side!=="sell"||!(t.source_path==="tfg_state/ledger.json"||t.source_path?.endsWith("/diario_portfolio_forward_2026-10-12.json"))))
      throw Error("Historical simulation has no compatible ledger");
    if(a.side==="hold"&&(a.price!==null||a.reason_basis!=="inferred_position_continuity"))
     throw Error("Mantenimiento atribuido como una orden");
    if(a.side==="corporate_action"&&(
      a.price!==null||a.price_basis!=="not_applicable"||
      !((/^[A-Z0-9][A-Z0-9.-]{0,13}$/.test(a.successor_ticker||"")&&
         num(a.successor_quantity)&&a.successor_quantity>0)||
        (a.successor_ticker===null&&a.successor_quantity===null&&
         t.source_path==="classic_sp500_state/ledger.json"&&
         num(a.receivable_cash)&&a.receivable_cash>0))||
      !num(a.receivable_cash)||a.receivable_cash<0||
      typeof a.recorded_at_utc!=="string"||!a.recorded_at_utc.endsWith("+00:00")||
      typeof a.action_id!=="string"||a.action_id.length>100))
     throw Error("Conversión corporativa sin procedencia verificada");
   }
  }
  // Counters are derived from the exact published action rows; accepting a
  // forged count would put retrospective OHLC models back into the fill KPI.
  const economic=t.sessions.flatMap(s=>s.actions.filter(a=>a.side==="buy"||a.side==="sell"));
  const estimated=economic.filter(a=>a.price_basis==="historical_week_close_proxy").length;
  const cov=t.coverage;
  if(!cov||!Number.isInteger(cov.executions)||cov.executions!==economic.length||
     !Number.isInteger(cov.modelled_week_close_sales)||cov.modelled_week_close_sales!==estimated||
     !Number.isInteger(cov.ledger_actions_excluding_week_close_proxy)||
     cov.ledger_actions_excluding_week_close_proxy!==economic.length-estimated||
     cov.modelled_exit_sales!==undefined&&cov.modelled_exit_sales!==economic.filter(isModelledExit).length)
    throw Error("Conteo de cierres OHLC simulados no conciliado");
  if(t.splits!==undefined&&(!Array.isArray(t.splits)||t.splits.some(s=>
     !day(s.date)||!/^[A-Z0-9][A-Z0-9.-]{0,13}$/.test(s.ticker||"")||
     !num(s.ratio)||s.ratio<=0)))throw Error("Split sin trazabilidad");
  for(const [ticker,quotes] of Object.entries(t.prices)){
   if(!/^[A-Z0-9][A-Z0-9.-]{0,13}$/.test(ticker)||!Array.isArray(quotes)||quotes.length>1000||
      t.currency!=="USD"&&quotes.length)throw Error("Cotizaciones de divisa incompatible");
   for(const q of quotes)
    if(!day(q.date)||!num(q.price)||q.price<=0||q.source!=="dated_market_close"||
      !/^[a-f0-9]{64}$/.test(q.snapshot_sha256))throw Error("Cotización sin prueba");
  }
 }
 return {count,withExecution:Object.values(doc.tracks).filter(t=>t.status==="partial_executions_documented").length};
}
// A bounded label budget keeps the plot readable. All observations remain
// exact, individually identifiable, and available in the expandable data table.
const AX={left:85,right:885,top:40,bottom:244,rail:267,width:920,height:320};
const shortDate=d=>d.slice(8,10)+"/"+d.slice(5,7);
const priceName=p=>p.kind==="buy"?"Compra":p.kind==="sell"?"Venta":p.kind==="modelled"?"OHLC sim.":"Cierre";
const labelText=p=>p.kind==="close"?fmt(p.price):priceName(p)+" "+fmt(p.price);
const fullPrice=v=>num(v)?new Intl.NumberFormat("es-ES",{maximumSignificantDigits:15}).format(v):"N/D";
const rawTitle=p=>p.date+" · "+(p.kind==="modelled"?"Venta OHLC simulada, no observada":priceName(p))+
  ": "+fullPrice(p.price);
const overlap=(a,b,pad=3)=>a.left<b.right+pad&&a.right>b.left-pad&&a.top<b.bottom+pad&&a.bottom>b.top-pad;
export function layoutAuditPriceLabels(points,{maxLabels=8}={}){
 const closes=points.filter(p=>p.kind==="close").sort((a,b)=>a.date.localeCompare(b.date));
 const trades=points.filter(p=>p.kind!=="close").sort((a,b)=>b.date.localeCompare(a.date));
 const anchors=closes.length?[closes.at(-1),closes[0],
   closes.reduce((a,b)=>a.price<=b.price?a:b),closes.reduce((a,b)=>a.price>=b.price?a:b)]:[];
 const candidates=[...new Set([...trades.slice(0,Math.min(6,maxLabels)),...anchors,
   ...(points.length<=maxLabels?closes:[])])];
 const placed=[];
 for(const point of candidates){
  if(placed.length>=maxLabels)break;
  const text=labelText(point),width=text.length*7.7+12;
  for(const [dx,dy] of [[0,-15],[0,24],[0,-30],[0,39],[28,-15],[-28,-15],[28,24],[-28,24]]){
   const x=Math.max(AX.left+width/2,Math.min(AX.right-width/2,point.x+dx));
   const y=point.y+dy;
   const rect={left:x-width/2,right:x+width/2,top:y-13,bottom:y+4};
   if(rect.top<AX.top+2||rect.bottom>AX.bottom-2||
      placed.some(p=>overlap(rect,p.rect,5))||
      points.some(p=>overlap(rect,{left:p.x-4,right:p.x+4,top:p.y-4,bottom:p.y+4},2)))continue;
   placed.push({x,y,anchor:"middle",rect,kind:point.kind,text,date:point.date,price:point.price,
     pointX:point.x,pointY:point.y});break;
  }
 }
 return placed;
}
function nicePriceTicks(values){
 const p0=Math.min(...values),p1=Math.max(...values);
 const spread=Math.max(p1-p0,p1*.035,1e-8);
 const rough=spread*1.35/4;
 const power=10**Math.floor(Math.log10(rough));
 const step=([1,2,2.5,5,10].find(v=>v*power>=rough)||10)*power;
 const lo=Math.max(0,Math.floor((p0-spread*.15)/step)*step);
 const hi=Math.max(lo+step,Math.ceil((p1+spread*.15)/step)*step);
 const ticks=Array.from({length:Math.round((hi-lo)/step)+1},(_,i)=>lo+i*step);
 return {lo,hi,ticks,step};
}
export function buildAuditChartModel(track,ticker){
 const quote=(track.prices[ticker]||[]).map(q=>({date:q.date,price:q.price,kind:"close"}))
   .sort((a,b)=>a.date.localeCompare(b.date));
 const trades=track.sessions.flatMap(s=>s.actions.filter(a=>a.ticker===ticker&&
  (a.side==="buy"||a.side==="sell")&&num(a.price)).map(a=>({
   date:s.date,price:a.price,kind:isModelledExit(a)?"modelled":a.side
  })));
 const other=track.sessions.flatMap(s=>s.actions.filter(a=>a.ticker===ticker&&
  (a.side==="corporate_action"||(a.side==="buy"||a.side==="sell")&&!num(a.price)))
  .map(a=>({date:s.date,kind:a.side,price:null,successor:a.successor_ticker})));
 const all=[...quote,...trades],dated=[...all,...other];
 if(!dated.length)return {quote,trades,other,points:[],labels:[],groups:[],dates:[],gaps:[]};
 const dates=[...new Set(dated.map(p=>p.date))].sort(),start=dates[0],end=dates.at(-1);
 const d0=stamp(start),d1=stamp(end);
 const x=d=>d1===d0?(AX.left+AX.right)/2:AX.left+(AX.right-AX.left)*(stamp(d)-d0)/(d1-d0);
 const scale=all.length?nicePriceTicks(all.map(p=>p.price)):null;
 const y=p=>AX.bottom-(AX.bottom-AX.top)*(p-scale.lo)/(scale.hi-scale.lo);
 const points=all.map(p=>({...p,x:x(p.date),y:y(p.price)}));
 const dateTicks=[];
 for(const d of dates){
  const pos=x(d);
  if(d===start||d===end){dateTicks.push({date:d,x:pos});continue;}
  if(pos-dateTicks.at(-1).x>=135&&x(end)-pos>=100)dateTicks.push({date:d,x:pos});
 }
 // Never connect through a known trading session without a preserved close.
 const knownDates=track.sessions.map(s=>s.date).sort();
 const groups=[],gaps=[];let group=[];
 for(const p of points.filter(p=>p.kind==="close")){
  if(group.length){
   const prev=group.at(-1);
   if(stamp(p.date)-stamp(prev.date)>4*86400000||knownDates.some(d=>d>prev.date&&d<p.date)){
    gaps.push({from:prev.date,to:p.date,left:prev.x,right:p.x});
    groups.push(group);group=[];
   }
  }
  group.push(p);
 }
 if(group.length)groups.push(group);
 if(quote.length&&start<quote[0].date)gaps.unshift({from:start,to:quote[0].date,left:x(start),right:x(quote[0].date)});
 if(quote.length&&end>quote.at(-1).date)gaps.push({from:quote.at(-1).date,to:end,left:x(quote.at(-1).date),right:x(end)});
 const events=other.map(p=>({...p,x:x(p.date)}));
 return {quote,trades,other,points,labels:layoutAuditPriceLabels(points),groups,dates,dateTicks,gaps,events,scale,start,end};
}
const n=v=>Number(v.toFixed(2));
const plotTitle=p=>p.kind==="corporate_action"?"Conversión → "+(p.successor||"efectivo"):
 (p.kind==="buy"?"Compra":"Venta")+" sin precio de mercado";
function chartDataTable(model,currency){
 const rows=[...model.points,...model.events].sort((a,b)=>b.date.localeCompare(a.date)||a.kind.localeCompare(b.kind));
 return '<details class="audit-price-data"><summary>Ver todos los precios y eventos · '+rows.length+'</summary>'+
  '<div class="audit-price-data-scroll"><table class="audit-price-data-table"><thead><tr><th>Fecha</th><th>Tipo</th><th>Precio ('+currency+')</th></tr></thead><tbody>'+
  rows.map(p=>'<tr><td>'+esc(p.date)+'</td><td>'+esc(p.price===null?plotTitle(p):p.kind==="modelled"?"Venta OHLC simulada (no observada)":priceName(p))+
    '</td><td>'+(p.price===null?"N/D":'<span title="'+esc(String(p.price))+'">'+esc(fullPrice(p.price))+'</span>')+'</td></tr>').join("")+
  '</tbody></table></div></details>';
}
// An explicit, immediate readout rather than the browser's delayed SVG title.
// Hit testing uses only existing marker coordinates, never interpolated prices.
export function nearestAuditPoint(points,x,y,radius=16){
 let best=null,dist=radius*radius;
 for(const p of points){
  const dx=p.x-x,dy=p.y-y,d=dx*dx+dy*dy;
  if(!Number.isFinite(d)||d>dist)continue;
  if(d<dist||!best||best.kind==="close"&&p.kind!=="close"){
   best=p;dist=d;
  }
 }
 return best;
}
const auditPointKind=p=>p.kind==="modelled"?"Venta OHLC simulada":p.kind==="close"?"Cierre de mercado":priceName(p);
function pointAttributes(p,label=auditPointKind(p)){
 return ' data-audit-point="1" data-audit-kind="'+esc(p.kind)+'" data-audit-date="'+esc(p.date)+
  '" data-audit-price="'+esc(p.price===null?"":String(p.price))+'" data-audit-label="'+esc(label)+'"';
}
function chartPoints(svg){
 return [...svg.querySelectorAll("[data-audit-point]")].map(node=>({
  node,x:Number(node.getAttribute("cx")),y:Number(node.getAttribute("cy")),
  kind:node.dataset.auditKind,date:node.dataset.auditDate,
  price:node.dataset.auditPrice===""?null:Number(node.dataset.auditPrice),label:node.dataset.auditLabel
 })).filter(p=>Number.isFinite(p.x)&&Number.isFinite(p.y)&&day(p.date)&&(p.price===null||num(p.price)&&p.price>0))
   .sort((a,b)=>a.date.localeCompare(b.date)||a.x-b.x||a.y-b.y);
}
function selectAuditPoint(svg,p){
 const tip=svg.querySelector("[data-audit-tooltip]"),wrap=svg.closest(".audit-price-interactive");
 const readout=wrap?.querySelector("[data-audit-readout]");
 if(!tip||!readout)return;
 const unit=svg.dataset.auditCurrency||"";
 const value=p.price===null?"N/D":fmt(p.price)+(unit?" "+unit:"");
 if(svg.querySelector('[data-audit-point][data-selected="true"]')===p.node)return;
 svg.querySelector('[data-audit-point][data-selected="true"]')?.removeAttribute("data-selected");
 p.node.setAttribute("data-selected","true");
 readout.querySelector("[data-audit-readout-meta]").textContent=p.date+" · "+p.label;
 const output=readout.querySelector("[data-audit-readout-value]");
 output.textContent=value;output.title=p.price===null?"Precio no conservado":String(p.price);
 const ring=tip.querySelector("[data-audit-ring]");
 ring.setAttribute("cx",p.x);ring.setAttribute("cy",p.y);
 const tx=Math.max(8,Math.min(AX.width-228,p.x+12));
 const ty=p.y>=AX.top+67?p.y-65:Math.min(AX.height-68,p.y+12);
 tip.querySelector("[data-audit-tip-box]").setAttribute("transform","translate("+tx+" "+ty+")");
 tip.querySelector("[data-audit-tip-date]").textContent=p.date;
 tip.querySelector("[data-audit-tip-kind]").textContent=p.label;
 tip.querySelector("[data-audit-tip-value]").textContent=value;
 tip.setAttribute("visibility","visible");
}
function clearAuditPoint(svg){
 svg.querySelector('[data-audit-point][data-selected="true"]')?.removeAttribute("data-selected");
 svg.querySelector("[data-audit-tooltip]")?.setAttribute("visibility","hidden");
 const readout=svg.closest(".audit-price-interactive")?.querySelector("[data-audit-readout]");
 if(readout){
  readout.querySelector("[data-audit-readout-meta]").textContent="Selecciona un punto del gráfico";
  const value=readout.querySelector("[data-audit-readout-value]");value.textContent="—";value.title="";
 }
}
// Register once on the persistent app container. Ticker changes replace the
// chart markup but do not require new listeners. Pointer, touch and keyboard
// are all supported; the last inspected real observation stays in the readout.
export function installAuditChartInteraction(root){
 const locate=e=>e.target?.closest?.(".audit-price-chart");
 const pointer=e=>{
  const svg=locate(e);if(!svg)return;
  if(e.type==="pointermove"&&e.pointerType==="touch")return;
  const ctm=svg.getScreenCTM?.();if(!ctm)return;
  const v=svg.createSVGPoint();v.x=e.clientX;v.y=e.clientY;
  const q=v.matrixTransform(ctm.inverse()),points=chartPoints(svg);
  const scale=Math.hypot(ctm.a,ctm.b)||1;
  const hit=nearestAuditPoint(points,q.x,q.y,Math.min(25,Math.max(9,14/scale)));
  if(hit)selectAuditPoint(svg,hit);
 };
 root.addEventListener("pointermove",pointer);
 root.addEventListener("click",pointer);
 root.addEventListener("keydown",e=>{
  if(!["ArrowLeft","ArrowRight","Home","End","Escape"].includes(e.key))return;
  const area=e.target?.closest?.(".audit-price-scroll");
  const svg=area?.querySelector(".audit-price-chart");if(!svg)return;
  e.preventDefault();
  if(e.key==="Escape"){clearAuditPoint(svg);return;}
  const points=chartPoints(svg);if(!points.length)return;
  const current=points.findIndex(p=>p.node.getAttribute("data-selected")==="true");
  const index=e.key==="Home"?0:e.key==="End"?points.length-1:e.key==="ArrowLeft"?
   current<0?points.length-1:Math.max(0,current-1):Math.min(points.length-1,current+1);
  selectAuditPoint(svg,points[index]);
 });
}
export function renderAuditPriceChart(track,ticker){
 const m=buildAuditChartModel(track,ticker);
 if(!m.dates.length)return '<p class="audit-method-note">No existen ejecuciones o cierres con fecha para este activo.</p>';
 const currency=esc(track.currency||"divisa sin verificar");
 const grid=m.scale?m.scale.ticks.map(v=>{
  const y=n(AX.bottom-(AX.bottom-AX.top)*(v-m.scale.lo)/(m.scale.hi-m.scale.lo));
  const digits=Math.max(0,Math.min(12,-Math.floor(Math.log10(m.scale.step))+1));
  const value=new Intl.NumberFormat("es-ES",{maximumFractionDigits:digits}).format(v);
  return '<line class="audit-grid-line" x1="'+AX.left+'" x2="'+AX.right+'" y1="'+y+'" y2="'+y+'"/>'+
   '<text class="audit-axis-label" text-anchor="end" x="'+(AX.left-9)+'" y="'+(y+4)+'">'+esc(value)+'</text>';
 }).join(""):"";
 const dates=m.dateTicks.map(p=>'<line class="audit-date-tick" x1="'+n(p.x)+'" x2="'+n(p.x)+'" y1="'+AX.bottom+'" y2="'+(AX.bottom+5)+'"/>'+
  '<text class="audit-axis-label" x="'+n(p.x)+'" y="302" text-anchor="'+(p.date===m.start&&m.start!==m.end?"start":p.date===m.end&&m.start!==m.end?"end":"middle")+'">'+esc(p.date)+'</text>').join("");
 const shade=m.gaps.map(g=>'<rect class="audit-unobserved-gap" x="'+n(g.left)+'" y="'+AX.top+'" width="'+n(g.right-g.left)+'" height="'+(AX.bottom-AX.top)+'"><title>Sin cierres de mercado archivados entre '+esc(g.from)+' y '+esc(g.to)+'</title></rect>').join("");
 const lines=m.groups.filter(g=>g.length>1).map(g=>'<polyline class="audit-price-line" points="'+g.map(p=>n(p.x)+","+n(p.y)).join(" ")+'"/>').join("");
 const dots=m.points.map(p=>{
  const cls=p.kind==="close"?"audit-close-dot":p.kind==="modelled"?"audit-modelled-dot":p.kind==="buy"?"audit-buy-dot":"audit-sell-dot";
  const guide=p.kind==="close"?"":'<line class="'+(p.kind==="buy"?"audit-buy-guide":"audit-sell-guide")+'" x1="'+n(p.x)+'" x2="'+n(p.x)+'" y1="'+n(p.y)+'" y2="'+AX.bottom+'"/>';
  return guide+'<circle class="'+cls+'" cx="'+n(p.x)+'" cy="'+n(p.y)+'" r="'+(p.kind==="close"?3.5:6.5)+'" '+(p.kind==="modelled"?'fill="none" stroke="currentColor" stroke-width="2.5" stroke-dasharray="3 3"':"")+pointAttributes(p)+'><title>'+esc(rawTitle(p))+'</title></circle>';
 }).join("");
 const labels=m.labels.map(p=>{
  const edge=p.y<p.pointY?p.y+4:p.y-13;
  return '<line class="audit-label-leader" x1="'+n(p.pointX)+'" y1="'+n(p.pointY)+'" x2="'+n(p.x)+'" y2="'+n(edge)+'"/>'+
    '<text class="audit-point-price audit-price-'+p.kind+'" x="'+n(p.x)+'" y="'+n(p.y)+'" text-anchor="middle">'+esc(p.text)+'</text>';
 }).join("");
 // Unpriced events occupy their own rail, never the numerical price axis.
 const grouped=new Map();
 for(const p of m.events){const key=p.date;const rows=grouped.get(key)||[];rows.push(p);grouped.set(key,rows);}
 const rail=[...grouped.values()].map(rows=>{
  const p=rows[0],cx=n(p.x),title=rows.map(r=>r.date+" · "+plotTitle(r)).join("; ");
  return '<g class="'+(rows.some(r=>r.kind==="corporate_action")?"audit-corporate-marker":"audit-undocumented-operation")+'">'+
   '<line class="audit-undocumented-guide" x1="'+cx+'" x2="'+cx+'" y1="'+(AX.rail-8)+'" y2="'+(AX.rail+8)+'"/>'+
   '<circle class="audit-date-event" cx="'+cx+'" cy="'+AX.rail+'" r="5"'+pointAttributes({...p,price:null},rows.length===1?plotTitle(p):rows.length+" eventos sin precio")+'><title>'+esc(title)+'</title></circle></g>';
 }).join("");
 const gapNote=m.gaps.length?'<p class="audit-gap-summary">Sin cierres de mercado archivados en '+m.gaps.length+' '+(m.gaps.length===1?"intervalo":"intervalos")+' (sombreado). No se reconstruyen precios.</p>':"";
 const latest=m.quote.at(-1);
 const summary='<div class="audit-price-summary"><span><strong>'+esc(ticker)+'</strong> · '+m.quote.length+' cierres archivados · '+m.trades.length+' operaciones con precio'+(m.events.length?' · '+m.events.length+' eventos sin precio':"")+'</span>'+
  (latest?'<span>Último cierre: <strong>'+esc(fmt(latest.price))+' '+currency+'</strong> · '+esc(latest.date)+'</span>':"")+'</div>';
 const title=m.scale?"Fechas y precios de "+ticker+" con operaciones paper":"Operaciones con fecha y precio no conservado";
 return summary+gapNote+
  (!m.scale?'<p class="audit-method-note">Las operaciones tienen fecha, pero no un precio de ejecución o cierre conservado. Sus marcadores se sitúan únicamente sobre el eje temporal.</p>':"")+
  '<div class="audit-price-interactive"><div class="audit-price-readout" data-audit-readout aria-live="polite" aria-atomic="true">'+
   '<span data-audit-readout-meta>Selecciona un punto del gráfico</span><strong data-audit-readout-value>—</strong></div>'+
  '<div class="audit-price-scroll" tabindex="0" role="region" aria-label="Gráfico de precios y operaciones. Pasa el ratón, pulsa un punto o usa las flechas para consultar su precio; Escape para limpiar.">'+
  '<svg viewBox="0 0 920 320" class="audit-price-chart" role="img" data-audit-currency="'+currency+'" aria-label="'+esc(title)+'">'+
  '<title>'+esc(ticker)+' · precios, compras y ventas paper</title>'+
  (m.scale?'<text x="'+AX.right+'" y="24" text-anchor="end" class="audit-axis-label">Precio ('+currency+')</text>':"")+
  shade+grid+'<line class="audit-axis" x1="'+AX.left+'" x2="'+AX.right+'" y1="'+AX.bottom+'" y2="'+AX.bottom+'"/>'+
  lines+dots+labels+
  (m.events.length?'<line class="audit-event-rail" x1="'+AX.left+'" x2="'+AX.right+'" y1="'+AX.rail+'" y2="'+AX.rail+'"/>'+
   '<text class="audit-axis-label" x="'+(AX.left-9)+'" y="'+(AX.rail+4)+'" text-anchor="end">Sin precio</text>':"")+rail+dates+
  '<g class="audit-price-tooltip" data-audit-tooltip visibility="hidden" aria-hidden="true">'+
   '<circle data-audit-ring class="audit-inspected-ring" cx="0" cy="0" r="9"/>'+
   '<g data-audit-tip-box><rect width="220" height="62" rx="6" class="audit-tooltip-box"/>'+
   '<text x="10" y="15" class="audit-tooltip-date" data-audit-tip-date></text>'+
   '<text x="10" y="36" class="audit-tooltip-value" data-audit-tip-value></text>'+
   '<text x="10" y="52" class="audit-tooltip-kind" data-audit-tip-kind></text></g></g></svg></div></div>'+
  '<div class="audit-legend"><span class="audit-legend-buy">● Compras registradas</span><span class="audit-legend-sell">● Ventas registradas</span><span class="audit-legend-close">◌ Ventas OHLC simuladas (no observadas)</span><span class="audit-legend-close">● Precio de cierre de mercado (no es una operación)</span><span class="audit-legend-corporate">│ Conversión corporativa, no venta / evento sin precio</span></div>'+
  '<p class="audit-method-note">Los puntos azules son cierres archivados de mercado, NO ejecuciones. Las compras y ventas registradas se distinguen de los círculos discontinuos: estos últimos son salidas modeladas mediante OHLC histórico. Pasa el ratón o pulsa un punto para ver inmediatamente su fecha y precio. También puedes recorrerlos con las flechas del teclado o abrir la tabla completa. Las etiquetas visibles se limitan para evitar solapamientos. No se interpolan precios ni se reconstruyen horas.</p>'+
  chartDataTable(m,currency);
}
/** Individual fiches retain their original lot ordering and accounting. */
export function renderTradeLotsTable(track, key="recent", descending=true){
 return renderLotTable(sortOperationLots(buildOperationLots(track),key,descending).map(l=>({...l,currency:track.currency})),key,descending);
}
/** Merge only documented lots, preserving the originating algorithm and currency. */
export function globalOperationLots(tracks,algorithms,selected="",key="date",descending=false){
 const rows=algorithms.filter(a=>!selected||a.id===selected).flatMap(a=>{
  const track=tracks?.[a.id];
  return track?buildOperationLots(track).map(l=>({...l,algorithm:a.id,algorithmName:a.name,currency:track.currency})): [];
 });
 const date=l=>l.buyDate||l.saleDate||"";
 const tie=(a,b)=>a.algorithm.localeCompare(b.algorithm)||a.ticker.localeCompare(b.ticker);
 if(key==="date")return rows.sort((a,b)=>{
  const x=date(a),y=date(b);
  if(!x||!y)return x? -1:y?1:tie(a,b);
  return (descending?y.localeCompare(x):x.localeCompare(y))||tie(a,b);
 });
 if(key==="algorithm")return rows.sort((a,b)=>(descending?b.algorithm.localeCompare(a.algorithm):a.algorithm.localeCompare(b.algorithm))||date(a).localeCompare(date(b))||tie(a,b));
 return sortOperationLots(rows,key,descending);
}
export function renderGlobalTradeLotsTable(tracks,algorithms,selected="",key="date",descending=false){
 const lots=globalOperationLots(tracks,algorithms,selected,key,descending);
 const documented=new Set(lots.map(l=>l.algorithm));
 const without=algorithms.filter(a=>(!selected||a.id===selected)&&!documented.has(a.id));
 const coverage=without.length?'<details class="monitoring-no-lots"><summary>'+without.length+' algoritmos sin lotes documentados</summary><p>'+
  without.map(a=>esc(a.id+" · "+a.name)).join(" · ")+'</p></details>':"";
 return renderLotTable(lots,key,descending,true)+coverage;
}
// GS has its own dated receipts. Neither pending weights nor quotes are trades.
export function gsHistoryTrack(book,through,clock=null,id=null){
 if(!day(through)||!day(book?.last_session)||!Array.isArray(book.history)||!Array.isArray(book.trades)||
    book.trades.some(t=>!t)||book.history.some(h=>!h||!day(h.date))||
    !Array.isArray(book.signals)||book.signals.some(s=>!s)||!book.positions||Object.values(book.positions).some(v=>!num(v)))return null;
 const exits=gsExitHistory(book);
 if(!exits)return null;
 const reasons=new Map(exits.map(e=>[e.date+"|"+e.ticker,e.reason]));
 const signals=new Map(book.signals.map(s=>[s.sha256,s.target_session]));
 const grouped=new Map(),balances=new Map(),sessions=[],longSessions=[];
 const digest=v=>typeof v==="string"&&/^[0-9a-f]{64}$/.test(v);
 let previous="",executions=0;
 for(const t of book.trades){
  if(t.date<previous||!num(t.price)||t.price<=0||!num(t.fee)||t.fee<0)return null;
  previous=t.date;
  if(t.date>through)continue;
  if(!day(t.date))return null;
  if(!grouped.has(t.date))grouped.set(t.date,[]);
  grouped.get(t.date).push(t);
 }
 // Between the observed open and the nightly NAV, validate the receipt
 // against the clock and the same trade/fee/quote checks as a closed day.
 // Never synthesize a close or include an unexecuted target weight.
 const openings=book.history.map(({date,opening_execution})=>({date,opening_execution}));
 if(clock?.session>book.last_session&&clock.session<=through){
  const m=book.forward_executions?.[clock.session],lane=clock.gs_lanes?.[id];
  if(m&&["settled_native_paper","already_settled"].includes(lane?.status)&&
     m.lock_sha256===clock.lock_sha256&&m.source_commit===clock.source_commit&&
     m.fills_count===lane.fills&&m.observed_at_utc?.startsWith(clock.session+"T")&&
     Date.parse(m.observed_at_utc)<=Date.parse(clock.checked_at_utc))
   openings.push({date:clock.session,opening_execution:{...m,status:"observed",fills:m.fills_count}});
 }
 for(const {date,opening_execution:o} of openings){
  if(date>through)continue;
  const trades=grouped.get(date)||[];
  if(!trades.length&&!o?.fills)continue;
  if(!o||o.fills!==trades.length||!num(o.fees)||Math.abs(o.fees-trades.reduce((sum,t)=>sum+t.fee,0))>1e-6||
     !digest(o.signal_sha256)||signals.get(o.signal_sha256)!==date||
     new Set(trades.map(t=>t.ticker)).size!==trades.length)return null;
  const simulated=o.status==="simulated", receipt=book.forward_executions?.[date];
  if(simulated?(date>="2026-12-04"||receipt):
     (o.status!=="observed"||!digest(o.lock_sha256)||receipt?.lock_sha256!==o.lock_sha256||
      receipt.signal_sha256!==o.signal_sha256||receipt.fills_count!==o.fills||
      receipt.execution!=="forward_observed_paper"||!num(receipt.fees)||Math.abs(receipt.fees-o.fees)>1e-6||
      !/^[0-9a-f]{40}$/.test(receipt.source_commit)))return null;
  const actions=[],long=[];
  for(const t of trades){
   const quote=receipt?.quote_evidence?.[t.ticker];
   if(t.signal_sha256!==o.signal_sha256||(simulated?
     t.execution!=="next_open_ohlc_paper_not_observed":
     t.execution!=="forward_observed_paper"||t.lock_sha256!==o.lock_sha256||
     t.source_commit!==receipt.source_commit||t.recorded_at_utc!==receipt.observed_at_utc||
     !quote||!num(quote.price)||quote.price<=0||quote.quote_at_utc!==t.quote_at_utc||
     quote.observed_at_utc!==t.observed_at_utc||typeof t.quote_at_utc!=="string"||!t.quote_at_utc.startsWith(date+"T")||
     !(Date.parse(t.quote_at_utc)<=Date.parse(t.observed_at_utc)&&
       Date.parse(t.observed_at_utc)<=Date.parse(t.recorded_at_utc))))return null;
   const {ticker,shares,price,fee}=t,side=shares>0?"buy":"sell",quantity=Math.abs(shares);
   const before=balances.get(ticker)||0,longQuantity=longTradeQuantity(before,shares);
   balances.set(ticker,before+shares);
   const short=longQuantity<1e-7;
   const reason=reasons.get(date+"|"+ticker)||(short?
    (side==="sell"?"Apertura o aumento de una posición corta.":"Reducción de una posición corta."):
    "Ajuste de la cartera al peso previsto.");
   const action={side,ticker,price,quantity,fee,reason,longQuantity,gsSimulated:simulated,
    price_basis:simulated?"historical_simulation":"book_fill"};
   actions.push(action);
   if(!short)long.push({...action,quantity:longQuantity,fee:fee*longQuantity/quantity});
  }
  sessions.push({date,actions});
  longSessions.push({date,actions:long});
  executions+=actions.length;
  grouped.delete(date);
 }
 if(grouped.size)return null;
 // Only rights reconciled against the shares by gsExitHistory can close
 // lots. They never contribute to the opening receipt or trade count.
 const rights=exits.filter(e=>e.receivableCash>0&&e.date<=through);
 for(const {date,ticker,quantity,reason,receivableCash} of rights){
  const action={side:"corporate_action",ticker,quantity,reason,receivable_cash:receivableCash,
   price:null,fee:null,price_basis:"not_applicable",successor_ticker:null,successor_quantity:null};
  for(const journal of [sessions,longSessions]){
   const session=journal.find(s=>s.date===date);
   if(session)session.actions.push(action);
   else journal.push({date,actions:[action]});
  }
 }
 if(rights.length)for(const journal of [sessions,longSessions])journal.sort((a,b)=>a.date.localeCompare(b.date));
 return {name:book.name,currency:"USD",sessions,gsLongBook:{sessions:longSessions},
  coverage:{executions,corporate_conversions:rights.length}};
}

// Flat historical register: one row per documented action, not one row
// per buy lot. Keep the existing individual lot view unchanged. Match each
// realized sale to its allocated FIFO receipts in the same algorithm only.
export function globalOperationRows(tracks,algorithms,selected="",key="date",descending=false){
 const result=[];
 for(const a of algorithms){
  if(selected&&a.id!==selected)continue;
  const track=tracks?.[a.id];
  if(!Array.isArray(track?.sessions))continue;
  const receiptKey=(date,ticker,price)=>JSON.stringify([date,ticker,price]);
  const receipts=new Map(),sales=new Map();
  for(const session of track.sessions)for(const action of session.actions||[]){
   if(action.side!=="sell")continue;
   const k=receiptKey(session.date,action.ticker,action.price);
   sales.set(k,(sales.get(k)||0)+1);
  }
  for(const lot of buildOperationLots(track.gsLongBook||track))for(const sale of lot.sales){
   const k=receiptKey(sale.date,lot.ticker,sale.price);
   if(!receipts.has(k))receipts.set(k,[]);
   receipts.get(k).push(sale);
  }
  for(const session of track.sessions)for(const action of session.actions||[]){
   if(!["buy","sell","corporate_action"].includes(action.side))continue;
   const modelled=isModelledExit(action)||action.gsSimulated===true;
   const price=num(action.price)?action.price:null,quantity=num(action.quantity)?action.quantity:null,fee=num(action.fee)?action.fee:null;
   let realizedReturnPct=null,pnl=null,cost=null,feeComplete=false;
   const closed=track.gsLongBook?action.longQuantity:quantity;
   if(action.side==="sell"&&!modelled&&closed>(track.gsLongBook?1e-7:0)&&price>0){
    const k=receiptKey(session.date,action.ticker,action.price),parts=receipts.get(k)||[];
    const matched=parts.reduce((n,p)=>n+(num(p.quantity)?p.quantity:0),0);
    if(sales.get(k)===1&&parts.length&&Math.abs(matched-closed)<=Math.max(1e-6,closed*1e-8)&&
      parts.every(p=>!p.modelled&&num(p.cost)&&p.cost>0&&num(p.pnl)&&num(p.quantity))){
     cost=parts.reduce((n,p)=>n+p.cost,0);pnl=parts.reduce((n,p)=>n+p.pnl,0);
     realizedReturnPct=100*pnl/cost;feeComplete=parts.every(p=>p.feeComplete);
    }
   }
   result.push({algorithm:a.id,algorithmName:a.name,date:session.date,ticker:action.ticker,action:action.side,
    price,quantity,fee,amount:price!==null&&quantity!==null?price*quantity:null,
    currency:track.currency,modelled,realizedReturnPct,pnl,cost,feeComplete,
    reason:action.reason||"",priceBasis:action.price_basis||"not_recorded",
    ...(track.gsLongBook?{gs:true,shortSale:action.side==="sell"&&closed<=1e-7}:{}),
    successor:action.successor_ticker||null,sequence:result.length});
  }
 }
 const field=({buyPrice:"price",salePrice:"price",returnPct:"realizedReturnPct",invested:"amount",shares:"quantity"})[key]||key;
 const cmp=(a,b)=>{
  const x=a[field],y=b[field];
  if(x==null&&y!=null)return 1;if(y==null&&x!=null)return -1;
  const n=x==null?0:typeof x==="number"?x-y:String(x).localeCompare(String(y),"es");
  return (descending?-n:n)||a.date.localeCompare(b.date)||a.algorithm.localeCompare(b.algorithm)||a.sequence-b.sequence;
 };
 return result.sort(cmp);
}
export function renderGlobalOperationsTable(tracks,algorithms,selected="",key="date",descending=false){
 const rows=globalOperationRows(tracks,algorithms,selected,key,descending);
 const covered=new Set(rows.map(r=>r.algorithm));
 const without=algorithms.filter(a=>(!selected||a.id===selected)&&!covered.has(a.id));
 const missing=without.length?'<span class="history-missing" title="'+esc(without.map(a=>a.id+" · "+a.name).join("; "))+'">'+without.length+' algoritmos sin operaciones documentadas</span>':"";
 if(!rows.length)return '<p class="audit-method-note">No constan operaciones individuales documentadas para esta selección. El NAV no permite inventarlas.</p>'+missing;
 const labels=[["algorithm","Algoritmo"],["date","Fecha"],["action","Registro"],["realizedReturnPct","Rent. realizada"],["ticker","Activo"],["status","Estado"],["quantity","Cantidad"],["price","Precio"],["amount","Importe bruto"],["fee","Comisión"],["pnl","P/L realizado"],["reason","Detalle / evidencia"]];
 const numeric=(n,unit="",digits=2)=>num(n)?esc(new Intl.NumberFormat("es-ES",{maximumFractionDigits:digits}).format(n))+(unit?" "+esc(unit):""):"N/D";
 const signed=(n,unit)=>num(n)?(n>0?"+":"")+numeric(n,unit):"N/D";
 const tone=n=>num(n)?n>0?"gain":n<0?"loss":"":"";
 const status=r=>r.action==="corporate_action"?["Conversión","unknown"]:r.modelled?["OHLC simulado","unknown"]:r.price===null?["Precio N/D","unknown"]:["Registrado","success"];
 const cols=labels.map(([k,label])=>'<th scope="col"'+(k==="status"||k==="reason"?'':' aria-sort="'+(key===k?(descending?"descending":"ascending"):"none")+'"')+'>'+
  (k==="status"||k==="reason"?esc(label):'<button type="button" data-action="audit-sort" data-value="'+k+'">'+esc(label)+(key===k?(descending?" ↓":" ↑"):"")+'</button>')+'</th>').join("");
 const data=rows.map(r=>{
  const cc=r.currency||"",side=r.action==="buy"?"Compra":r.action==="sell"?"Venta":"Conversión";
  const [label,cls]=status(r);
  const title=num(r.realizedReturnPct)?"FIFO · coste "+numeric(r.cost,cc)+" · P/L "+signed(r.pnl,cc)+(r.feeComplete?" · comisiones incluidas":" · comisiones no completas"):"Coste o venta no conciliable";
  const realized=r.action==="sell"&&!r.shortSale?'<strong class="session-flat-return '+tone(r.realizedReturnPct)+'" title="'+esc(title)+'">'+signed(r.realizedReturnPct,"%")+(num(r.realizedReturnPct)&&!r.feeComplete?"*":"")+'</strong>':"—";
  const provenance=r.action==="corporate_action"?["Conversión societaria",r.reason,r.successor?"Sucesora: "+r.successor:""].filter(Boolean).join(" · "):
   [r.gs?(r.modelled?"Apertura simulada con datos históricos":"Rebalanceo con cotización observada"):r.modelled?"Venta OHLC simulada; no es fill observado":"Diario paper",r.gs?"":r.priceBasis,r.reason].filter(Boolean).join(" · ");
  return '<tr data-history-operation="'+esc(r.action)+'"><td><a class="session-flat-identity" title="'+esc(r.algorithm+" · "+r.algorithmName)+'" href="./index.html?view=algorithm&amp;algorithm='+esc(r.algorithm)+'"><strong>'+esc(r.algorithm)+'</strong> <small>'+esc(r.algorithmName===r.algorithm?"":r.algorithmName)+'</small></a></td>'+
   '<td>'+esc(r.date)+'</td><td class="session-flat-record '+esc(r.action)+'">'+esc(side)+'</td><td class="session-flat-realized">'+realized+'</td>'+
   '<td class="session-flat-ticker">'+esc(r.ticker)+'</td><td><span class="session-flat-status '+cls+'">'+label+'</span></td>'+
   '<td class="session-flat-number">'+(r.action==="corporate_action"?"—":numeric(r.quantity,"",6))+'</td><td class="session-flat-number">'+(r.action==="corporate_action"?"—":numeric(r.price,cc,4))+'</td>'+
   '<td class="session-flat-number">'+(r.action==="corporate_action"?"—":numeric(r.amount,cc))+'</td><td class="session-flat-number">'+(r.action==="corporate_action"?"—":numeric(r.fee,cc))+'</td>'+
   '<td class="session-flat-number session-flat-return '+tone(r.pnl)+'">'+(r.action==="sell"&&!r.shortSale?signed(r.pnl,cc):"—")+'</td><td class="session-flat-detail" title="'+esc(provenance)+'">'+esc(provenance)+'</td></tr>';
 }).join("");
 return '<p class="history-register-meta">'+rows.length+' registros · '+covered.size+' algoritmos con registros'+(missing?' · '+missing:"")+'</p>'+
  '<div class="session-flat-scroll"><table class="session-flat-table historical-flat-table" aria-label="Histórico de operaciones"><thead><tr>'+cols+'</tr></thead><tbody>'+data+'</tbody></table></div>'+
  '<p class="audit-method-note">Una fila por acción documentada. Rentabilidad realizada = P/L FIFO / coste de las unidades cerradas. * Comisiones no completas. N/D indica evidencia insuficiente. Las ventas OHLC modeladas no acreditan un fill observado. Las conversiones no son compraventas. No se incluyen mantenimientos inferidos ni se suman divisas. La vista por lotes y el detalle completo se conservan en la ficha de cada algoritmo.</p>';
}
function renderLotTable(lots,key,descending,general=false){
 if(!lots.length)return '<p class="audit-method-note">No consta ninguna compra o venta individual acreditada. La evolución del NAV no permite inventar operaciones.</p>';
 const numberCell=(n,suffix="")=>num(n)?esc(fmt(n))+(suffix?" "+suffix:""):'<span class="audit-no-data">N/D</span>';
 const calc=lots.filter(l=>num(l.pnl));
 const open=lots.filter(l=>["abierta","parcial"].includes(l.action)).length;
 const partial=lots.filter(l=>l.action==="parcial").length;
 const closed=lots.filter(l=>l.action==="cerrada").length;
 const converted=lots.filter(l=>l.action==="convertida").length;
 const modelledLots=lots.filter(l=>l.modelledSale).length;
 const cells=[
  ...(general?[["algorithm","Algoritmo"],["date","Fecha"]]:[]),
  ["ticker","Activo"],["action","Estado"],["buyPrice","Precio de compra"],
  ["salePrice","Precio de venta"],["realizedReturnPct","Rentabilidad realizada"],
  ["returnPct","Rentabilidad total"],["pnl","P/L total"],
  ["invested","Capital invertido"],["shares","Acciones compradas"]
 ];
 const status=l=>l.action==="convertida"?"CONVERSIÓN → "+(l.convertedTo||"SUCESORA"):
  l.modelledSale?
  (l.action==="parcial"?"VENTA PARCIAL · OHLC SIMULADO":"VENTA · OHLC SIMULADO"):
  l.action==="abierta"?"COMPRA · ABIERTA":
  l.action==="parcial"?"VENTA PARCIAL · ABIERTA":
  l.action==="cerrada"?"VENTA · CERRADA":
  l.buyDate?"COMPRA · SIN CONCILIAR":"VENTA · SIN COMPRA ACREDITADA";
 const gainClass=v=>num(v)?(v>0?"audit-gain":v<0?"audit-loss":""):"";
 const saleDetails=(l,cc,signed)=>l.sales.length?'<details class="audit-sale-detail"><summary>'+
  l.sales.length+(l.sales.length===1?" venta · detalle":" ventas · detalle")+'</summary>'+
  l.sales.map(s=>'<div class="audit-sale-receipt"><strong>'+esc(s.date)+'</strong><small>'+
   (num(s.quantity)?esc(fmtUnits(s.quantity))+" acciones":"Unidades N/D")+" · "+numberCell(s.price,cc)+
   (s.modelled?" · OHLC simulado":"")+'</small>'+
   '<small class="'+gainClass(s.pnl)+'">'+(s.modelled?"Resultado no certificable":
    "Rent. "+signed(s.returnPct,true)+" · P/L "+signed(s.pnl))+'</small>'+
   (!s.modelled&&!s.feeComplete?'<small>Comisiones no completas</small>':"")+'</div>').join("")+'</details>':"";
 return '<div class="audit-lot-stats">'+
  (general?'<span>'+new Set(lots.map(l=>l.algorithm)).size+' algoritmos con lotes</span>':"")+
  '<span>'+lots.length+' lotes documentados</span><span>'+open+' abiertos</span>'+
  (partial?'<span>'+partial+' con ventas parciales</span>':"")+
  '<span>'+closed+' cerrados</span>'+
  (converted?'<span>'+converted+' convertidos (sin venta)</span>':"")+
  (modelledLots?'<span class="audit-warning">'+modelledLots+
   ' lotes con venta OHLC simulada: P/L no certificable</span>':"")+
  (calc.length!==lots.length?'<span class="audit-warning">'+(lots.length-calc.length)+' sin P/L verificable</span>':"")+
  '</div><div class="table-scroll audit-lot-scroll'+(general?' global-lot-scroll':'')+'"><table class="audit-lot-table'+(general?' global-lot-table':'')+'"><thead><tr>'+
  cells.map(([keyName,label])=>'<th scope="col" aria-sort="'+(key===keyName?(descending?"descending":"ascending"):"none")+'"><button type="button" data-action="audit-sort" data-value="'+keyName+
   '" aria-label="Ordenar por '+esc(label)+'">'+esc(label)+(key===keyName?(descending?" ↓":" ↑"):" ↕")+'</button></th>').join("")+
  '</tr></thead><tbody>'+
  lots.map(l=>{
   const cc=esc(l.currency||"");
   const signed=(n,percent=false)=>num(n)?
    (n>0?"+":"")+new Intl.NumberFormat("es-ES",{minimumFractionDigits:2,maximumFractionDigits:2}).format(n)+(percent?" %":" "+cc):
    '<span class="audit-no-data">N/D</span>';
   const statusTitle=l.modelledSale?
    "Al menos una venta se calculó con cierre histórico OHLC; NO existe evidencia de fill observado ni P/L realizado acreditado.":
    l.action==="parcial"?"Quedan "+fmt(l.remainingShares)+" acciones abiertas; precio de venta ponderado por la cantidad vendida.":
    l.action==="convertida"?"Conversión societaria, no venta ni realización de P/L.":
    l.action==="sin_base"?"La operación no permite reconstrucción contable suficiente.":
    l.action==="abierta"?"Valoración a último cierre conservado, no venta realizada.":"Venta cerrada en el libro paper.";
   const priceInfo=l.splitFactor!==1?
    '<small>Compra ajustada por split ×'+esc(fmt(l.splitFactor))+'; acciones de la columna: compra original</small>':"";
   const pnlClass=gainClass(l.pnl),realizedClass=gainClass(l.realizedPnl);
   const sold=l.sales.length>0;
   const quantityInfo=sold&&l.action!=="sin_base"?
    '<small>Vendidas: '+esc(fmtUnits(l.soldShares))+(num(l.soldPct)?" ("+esc(fmt(l.soldPct))+" %)":"")+
    ' · Restantes: '+esc(fmtUnits(l.remainingShares))+'</small>':"";
   const saleInfo=sold?numberCell(l.salePrice,cc)+
    (l.saleDate?'<small>'+(l.sales.length>1?"Última: ":"")+esc(l.saleDate)+'</small>':"")+
    (l.sales.length>1?'<small>Media ponderada</small>':"")+
    (l.modelledSale?'<small>Incluye referencia OHLC no observada</small>':"")+
    saleDetails(l,cc,signed):l.action==="sin_base"?numberCell(null):'<span class="audit-no-data">Sin venta</span>';
   const realizedInfo=sold?signed(l.realizedReturnPct,true)+
    '<small class="'+realizedClass+'">P/L '+signed(l.realizedPnl)+'</small>'+
    (num(l.realizedPnl)&&!l.feeComplete?'<small>Comisiones no completas</small>':"")+
    (l.modelledSale?'<small>OHLC no certificable</small>':""):'<span class="audit-no-data">—</span>';
   const provenance=l.modelledSale?"Cierre OHLC simulado: no contabilizar como P/L de ejecución prospectiva":
    l.action==="convertida"?"Conversión societaria no contabilizada como venta":
    l.action==="sin_base"?"Importes no conciliables":
    l.markDate?"Abierta · cierre observado "+esc(l.markDate):
    "P/L realizado por precio de venta";
   const date=esc(l.buyDate||l.saleDate||"Fecha no acreditada");
   const algorithmCell=general?'<td class="global-lot-algorithm"><a href="./index.html?view=algorithm&amp;algorithm='+esc(l.algorithm)+'" title="'+esc(l.algorithm+" · "+l.algorithmName)+'"><strong>'+esc(l.algorithm)+'</strong> <span>'+esc(l.algorithmName===l.algorithm?"":l.algorithmName)+'</span></a></td><td class="global-lot-date">'+date+'</td>':"";
   const shortProvenance=l.modelledSale?"OHLC simulado":l.action==="convertida"?"Conversión":l.action==="sin_base"?"No conciliable":l.markDate?"Cierre "+l.markDate:"Realizado";
   return '<tr>'+algorithmCell+'<td><strong>'+esc(l.ticker)+'</strong>'+(general?"":'<small>'+date+'</small>')+'</td>'+
    '<td><span class="audit-lot-status '+esc(l.action)+'" title="'+esc(statusTitle)+'">'+esc(status(l))+'</span>'+
    quantityInfo+'</td>'+
    '<td>'+numberCell(l.buyPrice,cc)+priceInfo+'</td>'+
    '<td class="audit-sale-cell">'+saleInfo+'</td>'+
    '<td class="audit-realized-cell '+realizedClass+'">'+realizedInfo+'</td>'+
    '<td class="'+pnlClass+'">'+signed(l.returnPct,true)+'</td>'+
    '<td class="'+pnlClass+'">'+signed(l.pnl)+'<small'+(general?' title="'+esc(provenance)+'"':'')+'>'+(general?esc(shortProvenance):provenance)+'</small></td>'+
    '<td>'+numberCell(l.invested,cc)+'</td>'+
    '<td>'+numberCell(l.shares)+'</td></tr>';
  }).join("")+'</tbody></table></div>'+
  '<p class="audit-method-note">Cada fila representa un lote de compra documentado; las ventas parciales se atribuyen por FIFO técnico de visualización (no es una identificación fiscal de lotes). '+
  'Rentabilidad realizada = P/L de las ventas / coste de adquisición asignado a las unidades vendidas. No depende del precio de las acciones restantes. El precio de venta agregado es una media ponderada; el detalle conserva las cantidades, fechas y precios de cada venta. Tras un split, los agregados se expresan en unidades ajustadas y el detalle conserva las unidades originales de cada movimiento. '+
  'Rentabilidad total y P/L total = resultado realizado más la variación de valor de las acciones restantes al último cierre archivado, sobre el capital original para el porcentaje. '+
  'Se descuentan comisiones únicamente cuando constan en el libro; los demás importes son brutos. '+
  'No incluye dividendos, efectos de divisa ni valoración de derechos derivados de fusiones. '+
  'Los lotes con ventas modeladas a cierre histórico conservan cantidades y precios por trazabilidad, pero su P/L se marca N/D para no certificar un fill inexistente. '+
  'Si no existen precios, cantidades o procedencia suficientes se muestra N/D; ninguna conversión corporativa se presenta como una venta.</p>';
}
/**
 * Historical/archived execution coverage only, not proof of an active runner.
 * Counts executed orders, not inferred holds, signals or conversions.
 */
export function summarizeOperationsAudit(doc){
 if(!doc || !doc.tracks || typeof doc.tracks!=="object") return null;
 const rows=Object.values(doc.tracks);
 let withExecutions=0, executions=0, modelledSales=0, latestTrade=null, latestSession=null, converted=0;
 for(const track of rows){
  let found=false;
  for(const session of track.sessions||[]){
   if(!latestSession||session.date>latestSession)latestSession=session.date;
   for(const a of session.actions||[]){
    if(isModelledExit(a)){
     modelledSales++;
    }else if(a.side==="buy"||a.side==="sell"){
     found=true;executions++;
     if(!latestTrade||session.date>latestTrade)latestTrade=session.date;
    }else if(a.side==="corporate_action")converted++;
   }
  }
  if(found)withExecutions++;
 }
 return {slots:rows.length,withExecutions,withoutExecutions:rows.length-withExecutions,
         executions,modelledSales,totalLedgerActions:executions+modelledSales,
         latestTrade,latestSession,conversions:converted};
}
/**
 * Compact session matrix from dated paper executions.
 * A '*' is used only when a documented sale leaves a positive quantity
 * of the same security in the reconstructed position. Without a known
 * starting quantity there is deliberately no partial-sale assertion.
 * A corporate entitlement is never a buy, sell or explicit hold.
 */
export function buildSessionActionColumns(track){
 if(!track||!Array.isArray(track.sessions))return [];
 const holdings=new Map(),epsilon=1e-7;
 const splits=(track.splits||[]).filter(split=>
  day(split.date)&&num(split.ratio)&&split.ratio>0&&typeof split.ticker==="string")
  .sort((a,b)=>a.date.localeCompare(b.date));
 let nextSplit=0;
 const summary=[];
 for(const session of track.sessions){
  const buy=new Set(),sell=new Set(),modelledSell=new Set(),
        hold=new Set(),partial=new Set(),corporate=[],exits=[];
  // Apply every split known before this session, even if its effective
  // date had no separately archived session in the paper ledger.
  while(nextSplit<splits.length&&splits[nextSplit].date<=session.date){
   const split=splits[nextSplit++];
   if(holdings.has(split.ticker)&&holdings.get(split.ticker)!==null){
    holdings.set(split.ticker,holdings.get(split.ticker)*split.ratio);
   }
  }
  for(const action of session.actions||[]){
   const ticker=action.ticker;
   if(!ticker)continue;
   if(action.side==="buy"){
    buy.add(ticker);
    const qty=action.quantity;
    holdings.set(ticker,num(qty)&&qty>0?
      ((holdings.has(ticker)&&holdings.get(ticker)!==null?holdings.get(ticker):0)+qty):null);
   }else if(action.side==="sell"){
    exits.push(action);
    if(isModelledExit(action))modelledSell.add(ticker);
    else sell.add(ticker);
    const qty=action.quantity,previous=holdings.get(ticker);
    if(num(qty)&&qty>0&&num(previous)&&previous>epsilon){
     const remaining=previous-qty;
     if(remaining>epsilon&&!isModelledExit(action))
      partial.add(ticker);
     holdings.set(ticker,remaining>epsilon?remaining:0);
    }else holdings.set(ticker,null);
   }else if(action.side==="hold"){
    hold.add(ticker); // Recorded source marks this explicitly as inferred continuity.
   }else if(action.side==="corporate_action"){
    exits.push(action);
    holdings.delete(ticker);
    if(action.successor_ticker){
     const old=holdings.get(action.successor_ticker);
     const qty=action.successor_quantity;
     holdings.set(action.successor_ticker,num(qty)&&qty>0?
      ((num(old)?old:0)+qty):null);
     corporate.push(ticker+" → "+action.successor_ticker);
    }else if(action.successor_ticker===null&&action.successor_quantity===null){
     corporate.push(ticker+" → efectivo");
    }
   }
  }
  const sorted=set=>[...set].sort((a,b)=>a.localeCompare(b));
  summary.push({
   date:session.date, buys:sorted(buy),sells:sorted(sell),
   modelledSells:sorted(modelledSell),
   holds:sorted(hold),partialSells:sorted(partial),corporate,exits
  });
 }
 return summary;
}

/**
 * Use one ticker renderer for the NAV session table and the expanded audit.
 * Values come exclusively from buildSessionActionColumns (never from NAV).
 */
export function renderSessionTickerList(tickers,partial=[]){
 if(!Array.isArray(tickers)||!tickers.length)return '<span class="audit-empty-session">—</span>';
 return tickers.map(t=>'<span class="audit-session-ticker">'+esc(t)+
  (partial.includes(t)?'<span class="audit-partial-star" title="Venta parcial: quedan acciones tras el fill">*</span>':"")+
  '</span>').join(" ");
}

export function renderSessionSales(row,showReasons=false){
 const documented=renderSessionTickerList(row.sells,row.partialSells);
 const simulated=row.exits.filter(isModelledExit);
 const closeSales=[...new Set(simulated.filter(a=>a.price_basis!=="historical_simulation").map(a=>a.ticker))].sort();
 const otherSales=[...new Set(simulated.filter(a=>a.price_basis==="historical_simulation").map(a=>a.ticker))].sort();
 const group=(tickers,label)=>tickers.length?'<span class="audit-modelled-sales"><small>'+label+'</small>'+
  renderSessionTickerList(tickers)+'</span>':"";
 const conversions=showReasons?group(row.corporate,"Cambio societario"):"";
 const reasons=showReasons&&row.exits.length?renderExitReasons(row.exits):"";
 return (row.sells.length||!row.modelledSells.length&&!conversions?documented:"")+
  group(closeSales,"Venta simulada al cierre")+group(otherSales,"Venta simulada")+conversions+reasons;
}

function renderExitReasons(exits){
 const byReason=new Map();
 for(const {ticker,reason} of exits){
  if(!byReason.has(reason))byReason.set(reason,new Set());
  byReason.get(reason).add(ticker);
 }
 const explanation=byReason.size===1?'<p>'+esc(byReason.keys().next().value)+'</p>':
  '<ul>'+[...byReason].map(([reason,tickers])=>'<li><strong>'+esc([...tickers].join(", "))+
   '</strong> · '+esc(reason)+'</li>').join("")+'</ul>';
 return '<details class="audit-exit-reasons"><summary>Motivos de salida</summary>'+explanation+'</details>';
}

export function gsExitHistory(book){
 if(!Array.isArray(book.signals)||!Array.isArray(book.trades)||!book.positions)return null;
 const shares=new Map();
 const signals=new Map(book.signals.map(signal=>[signal.sha256,signal]));
 const exits=[];
 const epsilon=1e-6;
 for(const trade of book.trades){
  if(!day(trade.date)||!num(trade.shares)||!trade.shares||typeof trade.ticker!=="string")return null;
  const before=shares.get(trade.ticker)||0;
  const after=before+trade.shares;
  shares.set(trade.ticker,Math.abs(after)>epsilon?after:0);
  if(Math.abs(before)<=epsilon || Math.abs(after)>epsilon&&Math.sign(after)===Math.sign(before))continue;
  const signal=signals.get(trade.signal_sha256);
  const weight=signal?.weights?.[trade.ticker]||0;
  const reason=signal?.target_session===trade.date&&signal.weights?
   (Math.abs(after)>epsilon?"El rebalanceo cerró la posición anterior y abrió una de signo contrario.":
    weight===0?"El valor quedó fuera de la cartera objetivo del rebalanceo.":
    "El rebalanceo cerró la posición según el movimiento registrado."):
   "Hay una salida registrada, con motivo sin confirmar en el diario de señales.";
  exits.push({date:trade.date,ticker:trade.ticker,reason,
   kind:trade.execution==="next_open_ohlc_paper_not_observed"?"Apertura simulada":
    trade.execution==="forward_observed_paper"?"Cotización observada":"Registro histórico"});
 }
 // The final holding can also end through a verified cash merger.
 const key="MKTX_CASH_2026-12-18",claim=book.receivables?.[key];
 const conversions=(book.events||[]).filter(e=>e.action_id===key);
 if(claim||conversions.length){
  const event=conversions[0],qty=shares.get("MKTX");
  if(!claim||conversions.length!==1||event.type!=="corporate_merger_entitlement"||
     event.date!=="2026-12-21"||event.date>book.last_session||event.ticker!=="MKTX"||
     event.cash_credited!==0||event.trades_executed!==0||!num(event.original_position)||
     !(qty>0)||Math.abs(qty-event.original_position)>epsilon||claim.action_id!==key||
     claim.symbol!=="MKTX"||claim.status!=="unsettled"||claim.currency!=="USD"||
     claim.fixed_cash!==event.fixed_cash_receivable||claim.fixed_cash!==(event.original_position*167).toFixed(2)||
     book.trades.some(t=>t.ticker==="MKTX"&&t.date>="2026-12-18"))return null;
  shares.delete("MKTX");
  exits.push({date:event.date,ticker:"MKTX",kind:"Fusión en efectivo",
   quantity:event.original_position,receivableCash:Number(claim.fixed_cash),
   reason:"Por la fusión del 18 de diciembre, cada acción da derecho a 167 USD. La cartera tiene "+Number(claim.fixed_cash).toLocaleString("es-ES",{minimumFractionDigits:2})+" USD pendientes de cobro."});
 }
 for(const [ticker,right] of Object.entries(book.cash_rights||{})){
  const units=shares.get(ticker),amount=Number(right?.fixed_usd),rate=Number(right?.terms?.usd_per_share);
  if(!right||right.type!=="corporate_merger_entitlement"||right.ticker!==ticker||
     right.status!=="unsettled"||right.cash_credited!==0||right.trades_executed!==0||
     !day(right.date)||right.date>book.last_session||!(units>0)||!num(right.original_position)||
     Math.abs(units-right.original_position)>epsilon||!(rate>0)||!Number.isFinite(amount)||
     Math.abs(right.original_position*rate-amount)>.005001||
     book.trades.some(t=>t.ticker===ticker&&t.date>=right.date))return null;
  shares.delete(ticker);
  exits.push({date:right.date,ticker,kind:"Fusión en efectivo",quantity:right.original_position,receivableCash:amount,
   reason:"La acción dejó de cotizar. La cartera tiene pendiente de cobro "+amount.toLocaleString("es-ES")+" USD por la fusión."});
 }
 const tickers=new Set([...shares.keys(),...Object.keys(book.positions)]);
 for(const ticker of tickers){
  if(Math.abs((shares.get(ticker)||0)-(book.positions[ticker]||0))>epsilon)return null;
 }
 return exits.reverse().sort((a,b)=>b.date.localeCompare(a.date));
}

export function renderOperationsAudit(doc,id,selectedTicker=null,view={}){

 const heading='<section class="algorithm-section audit-section" id="operations-audit"><h3>Operaciones por sesión y motivos</h3>';
 if(!doc)return heading+'<p>Cargando el historial verificado de órdenes…</p></section>';
 const track=doc.tracks[id];
 if(!track)return heading+'<p>Esta estrategia carece de registro individual de operaciones verificable.</p></section>';
 const sessions=track.sessions;
 const symbols=[...new Set(sessions.flatMap(s=>s.actions.map(a=>a.ticker)))].sort();
 const chosen=symbols.includes(selectedTicker)?selectedTicker:
  symbols.find(t=>sessions.some(s=>s.actions.some(a=>a.ticker===t&&a.side!=="hold")))||symbols[0];
 const totals=sessions.reduce((out,s)=>{for(const a of s.actions)out[a.side]++;return out},{buy:0,sell:0,hold:0,corporate_action:0});
 const modelledSales=sessions.reduce((n,s)=>n+s.actions.filter(a=>
  isModelledExit(a)).length,0);
 const missingExecutionPrices=sessions.reduce((n,session)=>n+session.actions.filter(a=>
  (a.side==="buy"||a.side==="sell")&&!num(a.price)).length,0);
 const intro=heading+
  '<p>Consulta las acciones registradas en libros paper, distinguiendo las ventas modeladas retrospectivamente con OHLC de las operaciones documentadas. Los mantenimientos son <strong>inferencias contables</strong>, no decisiones explícitas. Un evento histórico no acredita un fill forward observado.</p>'+
  '<div class="audit-counts"><span>'+sessions.length+' sesiones</span><span>'+totals.buy+' compras</span>'+
  '<span>'+(totals.sell-modelledSales)+' ventas sin proxy OHLC</span>'+
  (modelledSales?'<span class="audit-warning">'+modelledSales+
   ' ventas simuladas con precios históricos (NO observadas)</span>':"")+
  '<span>'+totals.hold+' mantenimientos inferidos</span>'+
  (totals.corporate_action?'<span>'+totals.corporate_action+' conversiones corporativas (no ventas)</span>':"")+
  (missingExecutionPrices?'<span class="audit-warning">'+missingExecutionPrices+
   ' ejecuciones sin precio original trazable (marcadas por fecha)</span>':"")+
  '</div>';
 const graph=symbols.length?
  '<div class="audit-chart-area"><h4>Precio histórico del activo y ejecuciones</h4>'+
  '<label class="audit-ticker-picker">Acción <select id="audit-ticker" aria-label="Elegir ticker del gráfico">'+
  symbols.map(t=>'<option value="'+esc(t)+'"'+(t===chosen?' selected':'')+'>'+esc(t)+'</option>').join("")+'</select></label>'+
  renderAuditPriceChart(track,chosen)+'</div>':
  '<p class="audit-method-note">Los NAV globales no bastan para reconstruir operaciones. No se publican compras o ventas sin evidencias individuales.</p>';
 const sessionColumns=buildSessionActionColumns(track);
 const sessionTickers=renderSessionTickerList;
 const rows=sessions.slice().reverse().map((session,i)=>{
  const actions=session.actions||[];
  const date=esc(session.date),n=sessions.length-i;
  const body=actions.length?
   '<div class="table-scroll audit-table-wrap"><table class="table-compact audit-operation-table"><thead><tr>'+
   '<th>Acción</th><th>Activo</th><th>Precio / referencia</th><th>Unidades</th><th>Motivo y evidencia</th></tr></thead><tbody>'+
   actions.map(a=>{
    const kind=isModelledExit(a)?
     (a.price_basis==="historical_week_close_proxy"?"VENTA SIMULADA · OHLC":"VENTA SIMULADA"):{buy:"COMPRA",sell:"VENTA",hold:"MANTENER · INFERIDO",
      corporate_action:"CONVERSIÓN CORPORATIVA"}[a.side];
    const evidence=isModelledExit(a)?
      "Precio histórico usado para simular la salida.":
     a.side==="corporate_action"?
      "Transformación societaria acreditada; NO es una compraventa ni mantenimiento de la acción anterior":
     a.reason_basis==="recorded"?"Motivo guardado en libro de órdenes":
     a.reason_basis==="engine_rule"?"Regla comprobada en el código de la estrategia":
     a.reason_basis==="inferred_position_continuity"?"Posición y unidades reconstruidas de ejecuciones; regla explicada cuando existe":
     "Sin motivo individual conservado";
    return '<tr><td><strong class="audit-action audit-'+a.side+'">'+esc(kind)+'</strong></td>'+
     '<td>'+esc(a.ticker)+(a.side==="corporate_action"?' → '+esc(a.successor_ticker||"efectivo"):"")+
     '</td><td>'+valueCell(a,track.currency)+'</td><td>'+fmtUnits(a.quantity)+'</td>'+
     '<td>'+esc(a.reason)+(a.side==="corporate_action"?'<small class="smallline">Derecho societario: '+
       (a.successor_ticker?fmtUnits(a.successor_quantity)+' '+esc(a.successor_ticker)+' + ':"")+
       fmt(a.receivable_cash)+' '+esc(track.currency||"")+
       ' de cobro pendiente. Registrado: '+esc(a.recorded_at_utc)+
       '. Sin ejecución de compra o venta.</small>':"")+
     '<small class="smallline">'+esc(evidence)+
     (a.signal_date?' · señal '+esc(a.signal_date):"")+
     (a.rule_source?' · regla: '+esc(a.rule_source):"")+' · libro: '+esc(a.evidence)+'</small></td></tr>';
   }).join("")+'</tbody></table></div>':
   '<p>Sin órdenes ejecutadas ni posiciones reconstruibles documentadas en esta sesión. Esto no prueba que se decidiera mantener efectivo.</p>';
  const group=sessionColumns[sessions.length-1-i];
  const conversions=group.corporate.length?
   '<small class="audit-session-conversion">Conversión societaria: '+esc(group.corporate.join(", "))+' (no venta)</small>':"";
  return '<details class="audit-session"'+(i===0?' open':'')+'><summary class="audit-session-summary">'+
   '<span class="audit-session-title"><strong>Sesión '+n+' · '+date+'</strong>'+
   '<small>'+actions.length+' acciones registradas, modeladas o inferidas</small>'+
   conversions+'</span>'+
   '<span class="audit-session-column audit-session-column-buy"><span class="audit-sr-only">Compras: </span>'+
    sessionTickers(group.buys)+'</span>'+
   '<span class="audit-session-column audit-session-column-sell"><span class="audit-sr-only">Ventas: </span>'+
    renderSessionSales(group)+'</span>'+
   '<span class="audit-session-column audit-session-column-hold"><span class="audit-sr-only">Mantener, inferido: </span>'+
    sessionTickers(group.holds)+'</span>'+
   '</summary>'+body+'</details>';
 }).join("");
 const selectedTab=view.tab==="operations"?"operations":"sessions";
 const tabs='<div class="audit-subtabs" id="audit-tab-strip" role="tablist" aria-label="Historial del algoritmo">'+
  ['sessions','operations'].map(v=>'<button type="button" role="tab" data-action="audit-tab" data-value="'+v+
   '" aria-selected="'+(selectedTab===v)+'" aria-controls="audit-panel-'+v+'">'+
   (v==="sessions"?"Sesiones":"Operaciones")+'</button>').join("")+'</div>';
 const sessionsPanel='<div id="audit-panel-sessions" role="tabpanel"'+(selectedTab!=="sessions"?' hidden':'')+'>'+
  '<h4>Registro por sesión</h4>'+
  '<div class="audit-session-grid-head" aria-hidden="true"><span>SESIÓN</span><span>COMPRAS</span>'+
   '<span>VENTAS</span><span>MANTENER</span></div>'+rows+
  '<p class="audit-method-note">* Identifica una venta parcial: quedan acciones del mismo activo tras la ejecución, según cantidades reconstruibles. Si faltan unidades no se afirma que sea parcial. MANTENER representa continuidad de posición inferida, no una orden.</p></div>';
 const tradesPanel='<div id="audit-panel-operations" role="tabpanel"'+(selectedTab!=="operations"?' hidden':'')+'>'+
  renderTradeLotsTable(track,view.sort||"recent",view.desc!==false)+'</div>';
 return intro+graph+tabs+sessionsPanel+tradesPanel+
  '<p class="audit-method-note">Fuente: '+esc(track.source_path||"Sin libro identificado")+
  '. Huella SHA-256: '+esc(track.source_sha256||"No disponible")+
  '. Los históricos de algunas estrategias son parciales; no se reconstruyen señales u órdenes ausentes.</p></section>';
}
