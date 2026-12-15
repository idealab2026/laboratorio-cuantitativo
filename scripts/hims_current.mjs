// Current decision tables for both delivery formats. The signed exhibits stay in the archive.
import {series94, next94} from "../src/thesis-cash.mjs";
import {readFileSync} from "node:fs";
import {THESIS_FRAMEWORK as framework} from "../src/thesis-report.mjs";
import {line943,direction945,build943,peers943} from "../src/thesis-economics.mjs";
import {rights94} from "../src/thesis-choice.mjs";
import {renderThesisLatex} from "../src/thesis-latex.mjs";

const f=(n,d=2)=>Number.isFinite(n)?(Math.abs(n)<.5*10**(-d)?0:n).toLocaleString("es-ES",{minimumFractionDigits:d,maximumFractionDigits:d}):"N/D";
const pct=n=>f(n*100)+" %", m=n=>f(n)+"×", n1=n=>f(n,1);
// Concrete display labels, including units, are bound to ordered semantic columns.
const bindings=JSON.parse(readFileSync(new URL("../docs/THESIS_HIMS_BINDINGS.json",import.meta.url),"utf8"));

const title=(group,key)=>(bindings.legacy.prior[group].find(x=>x[0]===key)??framework[group].find(x=>x[0]===key))[2];
const labelsByAnchor=new Map(Object.values(bindings.sections).flatMap(section=>
 Object.entries(section.items).filter(([id])=>id.startsWith("table:")).map(([id,node])=>[node.anchor,[id.slice(6),node.columns]])));
const table=(key,rows,text=false,heading=null,headers=null)=>{
 const [slot,labels]=labelsByAnchor.get("table-"+key)??[key];
 const roles=framework.tables.find(x=>x[0]===slot);
 const names=headers??labels??roles[4];
 if(names.length!==roles[4].length)throw Error("Columnas sin registrar en "+key);
 if(!rows.length||rows.some(r=>r.length!==names.length||r.some(x=>x==null||/NaN|undefined|Infinity/.test(x))))throw Error("Datos incompletos en "+key);
 const cells=r=>r.map((v,i)=>i?`<td>${v}</td>`:`<th scope="row">${v}</th>`).join("");
 return `<div class="m94-scroll current943${text?" prose943":""}" tabindex="0"><table id="table-${key}"><caption>${heading??title("tables",key)}</caption><thead><tr>${names.map(v=>`<th scope="col">${v}</th>`).join("")}</tr></thead><tbody>${rows.map(r=>`<tr>${cells(r)}</tr>`).join("")}</tbody></table></div>`;
};
const explain=s=>`<div class="m94-text"><p>${s}</p></div>`;
const equation=s=>`<div class="m94-eq">${renderThesisLatex(s,true)}</div>`;
const labels=["Bear","Base","Bull","Plan"];
const thesis=["Menor captación y marketing defensivo","Meta comercial y coste actual en la actividad instalada","Más clientes y mejor conversión de ventas en caja","Cumplimiento de las dos metas de 2030"];
const tests=["El recorte no basta para sostener la caja","El mix impide recuperar el bruto","La retención o la escala decepcionan","Se incumple una de las dos metas"];
const close=(v,w)=>{if(!Number.isFinite(v+w)||Math.abs(v-w)>1e-6)throw Error("No concilia la edición operativa")};
const figTitle=key=>title("charts",key);
const curves=(key,caption,xs,ps,fn,units,foot)=>{
 const dat=xs.map((p,j)=>({p,v:ps.map(a=>fn(a,j))}));
 return line943("chart-"+key,caption,dat,labels.map((v,k)=>[v,r=>r.v[k]]),units,foot,f);
};
export function currentEdition(blocks){
 const d=series94.HIMS,c=next94(d),ps=c.paths,b=ps[1],years=d.model.years;
 const {grid,months}=build943(d.rows);
 const input=(key,i=0)=>grid.find(g=>g.title===key).cells[i].v;
 const terms="Retención, comisión, cupón nuevo y descuento",fee=input(terms,1);
 const add=(id,chunk)=>{blocks[id]+=`<div class="m94 decision-body">${chunk}</div>`};
 const byCase=fn=>ps.map((a,i)=>[labels[i],...fn(a,i)]);
 const annual=fn=>ps.flatMap((a,i)=>a.annual.map((r,j)=>[labels[i],r.y,...fn(a,r,j,a.funds[j+1])]));
 const exit=(a,mul=1,cf=1)=>rights94(a.multiple*mul*a.flow*cf,a.net,a.shares,a.optionSchedule).price;
 for(const a of ps)close(a.price,exit(a));
 add("1-3",table("summary_cases",byCase((a,i)=>[f(a.price),"31/12/2031",pct(a.cagr),f(a.entry),thesis[i]]),true)+
  explain("Todos los precios se expresan en USD por acción. P15 es el máximo a pagar en la fecha de referencia para exigir el 15 % anual. Las cuatro cifras de salida dependen de conseguir financiación."));
 add("9-1",table("valuation_inputs",ps.flatMap((a,i)=>[
  [labels[i],2026,"Ventas",f(a.rev26),"MUSD","Guía de noviembre","Cruce anual y trimestral",f(ps[0].rev26)+" a "+f(ps[2].rev26),"6.6 y 9.1"],
  [labels[i],2031,"Abonados al cierre",f(a.end,3),"Millones","Cierre 2026 de "+f(a.dec,3),thesis[i],f(ps[0].end)+" a "+f(ps[2].end),"8.1 y 9.2"],
  [labels[i],2031,"Margen EBIT",pct(a.margin),"% ventas","Bruto de "+pct(a.gross),"Cuatro gastos operativos",pct(ps[0].margin)+" a "+pct(ps[2].margin),"5.3 y 9.2"],
  [labels[i],2038,"Crecimiento estable",pct(a.g),"Anual","2031 con "+pct(a.yoy),"Maduración en siete años","Contraste DCF al 2 %","9.4 y 9.6"]
 ]),true)+explain("Los intervalos muestran los extremos de los casos económicos. Los mínimos de dirección originan la Base y se contrastan con su cumplimiento íntegro. Los desgloses siguientes detallan los cambios anuales."));
 const earnings=(a,r,j,z)=>{
  const interest=a.roll*input(terms,2)*(r.y===2030?8/12:r.y===2031?1:0);
  const profit=r.ebit-interest-r.tax;
  return [n1(r.sales),pct(r.yoy),n1(r.gross*r.sales),n1(r.ebitda),n1(r.da),n1(r.ebit),n1(-interest),n1(-r.tax),n1(profit),f(profit/z.shares)];
 };
 const cash=(a,r,j,z)=>{
  const cfo=z.monthly+r.investment;
  close(cfo-r.maintenance-r.expansion,z.monthly);
  return [n1(cfo),n1(r.maintenance),n1(r.expansion),n1(r.working),n1(z.monthly),n1(z.end),n1(z.debt),j===4?n1(a.titles):"N/D",n1(z.shares)];
 };
 add("9-2",table("projected_income",annual(earnings))+
  explain("Importes en millones de dólares, salvo el BPA en USD. El beneficio es una aproximación operativa después del impuesto sobre EBIT y del cupón de la renovación desde mayo de 2030. Se omiten escudos fiscales nuevos y revalorizaciones contingentes. El BPA divide por las acciones ordinarias al cierre. El ejercicio de derechos se evalúa al precio de salida.")+
  table("projected_cash_balance",annual(cash))+
  explain("El CFO aproxima la caja de operación después del circulante, retenciones e intereses. El FCF de esta tabla es el disponible para pagos tras ambos tipos de CapEx. El FCFF económico de la tabla anterior ya descuenta la remuneración en acciones. La diferencia se concilia con la parte pagada en títulos y los intereses. La dilución por opciones depende del precio y solo se calcula en la salida. Los títulos están en millones.")+
  [["scenario_fundamentals","Ventas · MUSD","sales",""],["margin_5y","Margen EBIT","margin","%"],["fcff_5y","Flujo libre económico · MUSD","economic",""]].map(([key,label,prop,units],i)=>
   curves(key,i?label:figTitle(key)+" · "+label,b.annual.map(r=>r.y),ps,(a,j)=>a.annual[j][prop]*(units?100:1),units,"Proyecciones de 2027 a 2031. El primer punto parte de la estimación del cierre de 2026.")).join(""));
 const funding=ps.flatMap((a,i)=>a.funds.map((r,j)=>{
  const start=j?a.funds[j-1].end:input("Liquidez de apertura");
  const cap=j?a.annual[j-1].investment:input("Inversión pagada en 4T",i);
  const roll=r.year===2030?a.roll:0,net=1-fee;
  close(start+r.monthly-r.pay+net*(roll+r.issue),r.end);
  return [labels[i],j?r.year:"4T26",n1(start),n1(r.monthly+cap),n1(-cap),n1(-r.pay),n1(roll*net),n1(r.issue*net),"0",n1(r.end),n1(r.shares)];
 }));
 const gaps=ps.map((a,i)=>{
  let opening=input("Liquidez de apertura");
  for(const z of months){
   const before=opening-z.pay;
   const after=before+z.monthly[i];
   if(Math.min(before,after)<0)return [labels[i],z.dt,f(opening),f(z.pay),f(before),f(after)];
   opening=after;
  }
  throw Error("Revisar el límite de continuidad de "+a.name);
 });
 add("9-3",table("financing_projection",funding)+
  explain(`Importes de caja en MUSD. La deuda nueva y la emisión se presentan después del ${pct(fee)} de gastos. El flujo disponible se mide antes del CapEx. Los vencimientos incluyen los pagos comprometidos. Las acciones finales recogen emisión y remuneración. No se suponen recompras. La prueba siguiente excluye la colocación y la renovación desde el inicio. Primero se pagan los compromisos y después se recibe el flujo mensual.`)+
  table("first_shortfall",gaps,false,"Primer déficit sin nuevo capital ni refinanciación · MUSD",["Caso","Mes","Inicio","Pagos","Tras pagos","Fin de mes"]));
 add("9-5",table("multiple_valuation",byCase((a,i)=>[f(a.flow),m(a.multiple),f(a.ev),f(-a.net),f(a.paid),f(a.ev-a.net+a.paid),f(a.titles),f(a.price),thesis[i]]),true,"Puente al accionista y valoración por múltiplos")+
  explain("El múltiplo se aplica al FCF normalizado en MUSD. Caja y deuda recoge el excedente después de proteger la reserva. Otros derechos muestra el efectivo que se recibe al ejercitarlos. Los títulos equivalentes se suman al denominador."));
 const dcfs=ps.flatMap((a,i)=>a.transition.map((r,j)=>{
  const last=j===a.transition.length-1,terminal=r.dcfCash*1.02/(a.rate-.02);
  const factor=(1+a.rate)**(-j-1);
  close(factor*r.dcfCash,r.dcfPV);
  if(last)close(a.transition.reduce((s,z)=>s+z.dcfPV,0)+factor*terminal,a.dcf);
  return [labels[i],r.yr,f(r.dcfCash),pct(a.rate),f(factor,4),f(r.dcfPV),last?f(terminal):"—",last?f(a.dcf):"—",last?f(a.dcfPrice):"—"];
 }));
 add("9-6",table("dcf_valuation",dcfs)+equation(String.raw`VT_{2038}=\frac{FCFF_{2038}\,(1+g)}{r-g}`)+
  explain("El valor presente de cada flujo se sitúa al cierre de 2031. El valor de continuidad a cierre de 2038 se descuenta siete años y se suma a esos flujos. El EV y precio mostrados en la última fila de cada caso se refieren a 2031."));
 add("9-7",table("scenario_comparison",byCase((a,i)=>[pct(a.yoy),pct(a.margin),f(a.capital),f(a.grossRaised),m(a.multiple),thesis[i],tests[i]]),true)+
  explain("Crecimiento de ventas, margen EBIT y reinversión neta de 2031. La financiación mide las ampliaciones brutas acumuladas desde el cuarto trimestre de 2026 en millones de dólares."));

 const bars=(section,previous,key,extra)=>{
  const change=new RegExp('id="choice-'+previous+'"><figcaption>[^<]+</figcaption>');
  if(!change.test(blocks[section]))throw Error("Falta la barra de "+key);
  blocks[section]=blocks[section].replace(change,`id="chart-${key}"><figcaption>${figTitle(key)}${extra}</figcaption>`);
 };
 const comparison=(section,key,prop)=>{
  const scale=Math.max(d.ref,...ps.map(a=>a[prop]));
  const ref=`<div><span>Referencia</span><svg aria-hidden="true" viewBox="0 0 300 12"><rect width="300" height="12" fill="#e1e9f1"/><rect width="${300*d.ref/scale}" height="12" fill="#ad7922"/></svg><strong>${f(d.ref)}</strong></div>`;
  blocks[section]=blocks[section].replace(new RegExp('(id="chart-'+key+'"><figcaption>[^<]+</figcaption>)(.*?)</figure>'),(_,cap,body)=>{
   const rows=body.match(/<div>.*?<\/div>/g);
   if(rows.length!==4)throw Error("Serie truncada");
   return cap+ref+rows.map((row,i)=>{
    const a=ps[i];
    return row.replace(/<rect width="[\d.]+" height="12" fill="#147568"/,`<rect width="${300*a[prop]/scale}" height="12" fill="#147568"`)
     .replace("</strong>",(prop==="price"?"<br><small>"+pct(a.cagr)+"</small>":"")+"</strong>");
   }).join("")+"</figure>";
  });
 };
 bars("9-8","targets","scenario_targets"," y plan · USD y tasa anual");
 bars("9-8","return","scenario_total_return"," · cambio del precio hasta 2031, barras en valor absoluto");
 bars("9-9","p15","entry_price"," · USD");
 comparison("9-8","scenario_targets","price");
 comparison("9-9","entry_price","entry");
 add("9-8",table("price_cagr",byCase(a=>[f(d.ref),"04/12/2026",f(a.price),"31/12/2031",f(years,5),pct(a.cagr),pct(a.price/d.ref-1)]))+
  explain("La variación acumulada se iguala al retorno bruto en USD al suponer dividendos nulos. Se excluyen comisiones, impuestos personales y cambio de divisa. Los puntos intermedios representan fracciones iguales del horizonte a rendimiento constante.")+
  curves("scenario_paths",figTitle("scenario_paths"),["Inicio","20 %","40 %","60 %","80 %","2031"],ps,(a,j)=>d.ref*(a.price/d.ref)**(j/5),"","USD por acción. El recorrido ilustra el cálculo del CAGR. El modelo solo estima la salida."));
 add("9-9",table("entry_thresholds",byCase(a=>[f(a.price),...[.1,.12,.15,.2].map(r=>f(a.price/(1+r)**years)),f(d.ref),pct(1-d.ref/a.entry),"10.2"]))+
  explain("Margen de seguridad sobre P15 en la fecha de referencia. Un resultado negativo indica cuánto excede el precio observado al límite de entrada para esa exigencia."));
 const steps=[.8,1,1.2],level=["−20 %","Sin cambio","+20 %"];
 add("9-10",table("sensitivity_grid",ps.flatMap((a,i)=>steps.map((s,k)=>[labels[i],"FCF norm.","Múltiplo",level[k],"−20 / 0 / +20 %",steps.map(l=>f(exit(a,l,s))).join(" · "),"Deuda y títulos previos"])),true)+
  explain("Cada fila aplica al flujo el cambio indicado y lee de izquierda a derecha los tres cambios relativos de múltiplo. Los extremos del 20 % solo delimitan una prueba simétrica. Se resuelve otra vez el ejercicio de opciones en cada celda. La tabla de resistencia anterior sí estima las necesidades de financiación.")+
  curves("valuation_sensitivity",figTitle("valuation_sensitivity"),["−20 %","Central","+20 %"],ps,(a,j)=>exit(a,steps[j]),"","USD por acción frente al cambio porcentual del múltiplo propio, manteniendo el flujo. El punto central es el de cada caso.")+
  table("dcf_grid",ps.flatMap((a,i)=>[-.01,0,.01].map(dr=>{
   const rate=a.rate+dr,flows=a.transition;
   const at=g=>{
    const ev=flows.reduce((s,x,k)=>s+x.dcfCash/(1+rate)**(k+1),0)+flows.at(-1).dcfCash*(1+g)/(rate-g)/(1+rate)**flows.length;
    return rights94(ev,a.net,a.shares,a.optionSchedule).price;
   };
   if(dr===0)close(a.dcfPrice,at(.02));
   return [labels[i],pct(rate),...[.01,.02,.03].map(g=>f(at(g)))];
  })),false,"DCF · efecto aislado de un punto de tasa o crecimiento sobre el precio en USD",["Caso","Tasa","g del 1 %","g del 2 %","g del 3 %"])+
  explain("El contraste fija los flujos de 2032 a 2038 y cambia solo el coste del capital y el crecimiento de la caja desde 2039. Es una sensibilidad aritmética. Los casos económicos completos vuelven a estimar la reinversión."));
 add("9-12",table("alpha_thesis",[
  ["La caída de la cotización coincide con menor margen","La mezcla puede mejorar","Parte del coste es de integración","Mayor bruto tras captación","Mayor FCFF","Renovaciones y venta cruzada","Persistencia de costes de marca","5.3 y 9.4"],
  ["La caja depende de capital externo","La financiación puede encarecerse","Menor importe por acción emitida","Más títulos para cubrir los pagos","Menor precio por título","Refinanciación o ampliación","Falta de capacidad para colocar","9.3 y 9.10"]
 ],true)+explain("La primera columna recoge señales observables. No se conoce la expectativa exacta del inversor marginal y no se presume una rentabilidad superior al índice."));
 const inputs=[
  ["D1","Precio",f(d.ref),"USD","04/12/26","Cierre","9.4 · referencia","Fecha fija"],
  ["D2","Abonados medios",f(b.subs,5),"Millones","2031","Proyección","9.2 · media","Sin altas brutas"],
  ["D3","Ingreso mensual",f(b.arpu,5),"USD","2031","Proyección","9.2 · ingreso","Incluye mix"],
  ["D4","Margen EBIT",pct(b.margin),"%","2031","Hipótesis","9.2 · costes","Exige escala"],
  ["D5","FCF normalizado",f(b.flow,5),"MUSD","2031","Cálculo","9.2 · caja","Sin expansión"],
  ["D6","Múltiplo",m(b.multiple),"Veces","2031","Cálculo","9.4 · transición","Sensible al retorno"],
  ["D7","Deuda y reserva netas",f(b.net,5),"MUSD","2031","Cálculo","9.3 y 9.5","Emisión supuesta"],
  ["D8","Cobros por ejercicio",f(b.paid,5),"MUSD","2031","Cálculo","9.5 · derechos","Por tramos"],
  ["D9","Títulos finales",f(b.titles,5),"Millones","2031","Cálculo","9.5 · capital","Con ejercicio"]
 ];
 add("10-1",table("input_registry",inputs,true)+explain("Se listan los puentes centrales. Para las cuatro columnas, la hoja 9.4 Operaciones y la función pública build943 conservan los operandos, el orden y las fórmulas sin redondear."));
 const eq=s=>renderThesisLatex(s,false);
 add("10-2",table("formula_registry",[
  ["F1","Ventas",eq("12 S A"),"D2, D3","Media de saldos","MUSD",f(b.sales,5)],
  ["F2","EBIT",eq("V m"),"F1, D4","Margen operativo","MUSD",f(b.ebit,5)],
  ["F3","EV",eq("FCF_N M"),"D5, D6","Sin redondeo","MUSD",f(b.ev,5)],
  ["F4","Precio",eq(String.raw`\frac{EV-D+C}{N}`),"F3, D7–D9","Tras ejercicio","USD",f(b.price,5)],
  ["F5","CAGR",eq(String.raw`(P/P_0)^{1/t}-1`),"F4, D1","Días / 365,25","%",pct(b.cagr)]
 ],true));
 add("10-3",table("assumption_register",[
  ["H1","Guía de ventas","Último rango","Ejecución histórica","Cambio de perímetro","Cruce de rangos","Prioridad cercana"],
  ["H2","Margen operativo","Bruto y costes","Escala potencial","Marca y captación","Detalle en 9.2","Exigir mejora conjunta"],
  ["H3","Rendimiento del capital","Capital invertido","Mejor uso de capacidad","Retorno de 2025","Límites en 9.10","Validar por cohortes"],
  ["H4","Financiación","Pagos mensuales","Opción de captar","Precio desconocido","Estrés de emisión","Sin fondos se invalida"]
 ],true));
 const rec=ps.flatMap((a,i)=>{
  const checks=[
   ["Ventas",a.sales,12*a.subs*a.arpu],["EBIT",a.ebit,a.sales*(a.gross-a.marketing-a.service-a.tech-a.ga)],
   ["FCFF",a.economic,a.flow-a.expansion],["EV",a.ev,a.near+a.far],["Precio",a.price,exit(a)],
   ["DCF",a.dcfPrice,rights94(a.dcf,a.net,a.shares,a.optionSchedule).price],
   ["CAGR",a.cagr,(a.price/d.ref)**(1/years)-1],["P15",a.entry,a.price/(1.15**years)]
  ];
  return checks.map(([key,x,y])=>{close(x,y);return [labels[i]+" · "+key,f(x,6),f(y,6),f(Math.abs(x-y),6),"0,000001","build943 · "+a.key,"Concilia"]});
 });
 add("10-4",table("calculation_reconciliation",rec)+explain("Cada comprobación usa los importes del motor antes de redondear. El CAGR se muestra como tanto por uno. Se comprueba cada tramo del precio por separado, con la misma convención de opciones en los dos métodos."));
 add("11-2",table("contrarian_case",[
  ["El plan puede ser exigente","La dirección adelantó los objetivos de 2025","Mejora de escala","Mayor margen","Seguir el bruto y la caja","6.6 y 9.7"],
  ["La presión puede ser temporal","La mezcla de marca cambia el coste de servicio","Menor margen estructural","Menor flujo por cliente","Revisar el margen tras marketing","5.3 y 9.2"],
  ["Existe acceso a financiación","No hay compromiso firme a las condiciones simuladas","Emisión con descuento","Dilución o ruptura de caja","Suspender el precio si faltan fondos","9.3 y 9.10"]
 ],true)+explain("Una caída de margen simultánea a un encarecimiento de la financiación puede agotar el límite antes de lo que indica cada prueba aislada. El umbral es mensual. En el caso defensivo sin recorte se pierde la continuidad financiera."));
 add("13-4",explain('El expediente conserva las <a href="https://github.com/idealab2026/laboratorio-cuantitativo/blob/4de203a1fe7f94a62b2074677b3691a74ed74160/research/hims/framework-2026-12-08.3/edition/index.html">tablas y cálculos archivados</a> y el <a href="https://github.com/idealab2026/laboratorio-cuantitativo/blob/4de203a1fe7f94a62b2074677b3691a74ed74160/src/thesis-choice.mjs">selector anterior</a>. La valoración que se aplica ahora se reproduce en el capítulo 10.'));
 const bars943=(id,title,rows,fn)=>{
  const max=Math.max(...rows.map(([,v])=>Math.abs(v)));
  return `<figure id="${id}" class="choice-bars"><figcaption>${title}</figcaption>${rows.map(([label,v])=>`<div><span>${label}</span><svg aria-hidden="true" viewBox="0 0 300 12"><rect width="300" height="12" fill="#e1e9f1"/><rect width="${300*Math.abs(v)/max}" height="12" fill="${v<0?"#ab452d":"#147568"}"/></svg><strong>${fn(v)}</strong></div>`).join("")}</figure>`;
 };
 add("5-3",bars943("qa12-figure-2","Puente al margen operativo central · 2031, gastos en valor absoluto",
  [["Bruto",b.gross],["Marketing",-b.marketing],["Operaciones",-b.service],["Tecnología",-b.tech],["Administración",-b.ga],["EBIT",b.margin]],pct));
 add("9-10",bars943("qa12-figure-3","Sensibilidad de la valoración central a madurez y reinversión · USD",
  [[pct(b.returnsTest[0].r),b.returnsTest[0].price],[pct(b.returnsTest[1].r),b.returnsTest[1].price],[pct(b.roic),b.price]],f)+
  explain("Cada barra indica el precio si la reinversión produce el retorno señalado. El resto de hipótesis del caso central permanece fijo."));
 add("9-6",table("peers943",peers943.map(([ticker,ev,flow,cash])=>[ticker,f(ev),f(flow),f(cash),flow>0?m(ev/flow):flow==null?"N/D":"N/M"]),false,
  "Contraste con comparables · MUSD y veces",["Empresa","EV","FCF normalizado","CFO menos CapEx","EV / FCF norm."])+
  explain("Los periodos y las fuentes de cada comparable aparecen en 9.4. Un flujo no positivo deja el múltiplo sin interpretación económica. El único par con una base positiva comparable en signo presta un servicio diferente y no determina el precio de HIMS."));
 const ref=d.rows.at(-1),evs=ref.ev/ref.sales,reserve=input("Reserva mínima");
 add("9-5",table("ev_sales943",byCase(a=>{
  const ev=a.sales*evs+reserve;
  const price=rights94(ev,a.net,a.shares,a.optionSchedule).price;
  return [m((a.ev-reserve)/a.sales),pct(a.economic/a.sales),a.economic>0?m(a.ev/a.economic):"N/M",f(price),pct((price/d.ref)**(1/years)-1),a.economic>0?m(ev/a.economic):"N/M"];
 }),false,"Qué exigiría mantener el EV sobre ventas de referencia",["Caso","EV / ventas","FCFF / ventas","EV modelo / FCFF","Precio USD¹","CAGR¹","EV / FCFF exigido¹"])+
  explain(`¹ Mantener el múltiplo financiero de ${m(evs)} implica multiplicar las ventas de 2031 por el EV de referencia de ${f(ref.ev)} MUSD dividido entre ${f(ref.sales)} MUSD de ingresos LTM. El EV financiero deduce toda la caja. Para volver al puente del modelo se suman ${f(reserve,0)} MUSD de reserva y se recalcula el ejercicio de derechos. Las dos últimas ratios sobre FCFF usan el EV del modelo. Es un contraste de mercado, sin efecto en el objetivo.`));


 {
 const audit=direction945(d.rows),{stages:s,bridge:h,counts:hit}=audit;
 const [neutral,commercial,efficient,base,plan]=s;
 const reason=[
  ["Previsiones anuales","Fiables como umbral inicial en 2021–2025. Menos precisas como intervalo.","En ventas y EBITDA ajustado superó los cinco mínimos y cuatro techos iniciales. Solo "+hit[0].inside+" y "+hit[1].inside+" cierres, respectivamente, quedaron en la última banda.","En 9.1 se cruza la última guía anual con el cuarto trimestre. Se acota el ajuste a la intersección."],
  ["Estrategia anterior","Historial favorable, con un único plan vencido comparable.","Las metas de 2025 de 1.200 y 100 MUSD se superaron en 2024 con 1.476,51 y 176,87. La previsión previa a cotizar pertenece a otro calendario.","Los dos mínimos de 2030 se modelan por separado. Un solo cumplimiento anticipado impide estimar una probabilidad."],
  ["Sesgo","Conservador en el centro inicial. El tamaño del error disminuye al acercarse el cierre.","Ventas superó el centro inicial en cuatro de cinco años y el ajustado en cinco. Medianas firmadas de +127 y +22,984 MUSD. En 2025 faltaron 2,36 MUSD de ventas frente al centro.","Se aplican solo los errores de la última guía, +6,416 y +5,015 MUSD. No se repiten cada año."],
  ["Plan vigente","Referencia comercial admisible. Rentabilidad condicionada a la eficiencia.","Los mínimos son 6.500 y 1.300 MUSD en 2030. La base instalada cuesta "+f(audit.facts.unit)+" USD al mes frente a "+f(audit.facts.budget)+" implícitos. Se necesita reducir el coste un "+pct(audit.facts.saving)+".","Se mantienen las ventas. El exceso de coste en "+f(audit.facts.scope,4)+" millones de unidades equivalentes reduce el ajustado en "+f(-audit.facts.delta)+" MUSD."],
  ["Evidencia favorable y adversa","El volumen y la mezcla deben verificarse juntos.","El 3T26 quedó dentro de ambas bandas. El avance de los genéricos en Canadá ayuda, pero se perdieron 103.000 abonados netos. De agosto a noviembre los centros anuales bajaron 60 y 33 MUSD.","Contrastar altas, precio y coste mensual en cada cierre. La captación más cara puede absorber la mejora del margen bruto."],
  ["Reservas","El cambio de perímetro y el de definición reducen la comparabilidad.","Eucalyptus se consolida desde junio. El cambio por divisas suma 4,064 MUSD en el trimestre. Aislado ese cambio, 82,388 baja a 78,324 y permanece dentro de 75–95.","Reabrir si la dirección retira los mínimos, cambia la definición o desaparece la capacidad de financiar la continuidad."],
  ["Decisión de valoración","Aceptar los ingresos del plan y ajustar su coste por actividad.","En 2030 la Base exige un bruto del "+pct(base.gross)+" y un EBIT del "+pct(base.ebit)+". Cumplir todo exige un bruto del "+pct(plan.gross)+".","9.1 y 9.2 trasladan el coste a caja y emisión. En 9.4 el múltiplo resulta de reinvertir. En 9.5 se deducen los derechos. Ninguna prima adicional."]
 ];
 add("6-6",explain("Las 24 publicaciones se agrupan por ejercicio para evitar contar las revisiones como aciertos nuevos. Se comparan cinco cierres completos. 2026 sigue abierto. Fuentes del dictamen en las dos series anteriores, el anuncio del 27/02/2023, los resultados y la conciliación no GAAP del 09/11/2026 y la presentación de noviembre, página 20.")+table("direction_verdict",reason,true));
 const show=(v,fmt=f)=>Number.isFinite(v)?fmt(v):"N/M";
 const difference=(a,b,n=2)=>Number.isFinite(a.price)&&Number.isFinite(b.price)?f(a.price-b.price,n)+" USD":"sin comparación por falta de un precio elegible";
 const seriesNames=["Sin historial","Ingreso del plan","Eficiencia parcial","Base MIDAS","Plan completo"];
 const chartTitle=figTitle("direction_path");
 const barScale=Math.max(1,...s.map(v=>v.price??0));
 const bars=s.map((v,i)=>{
  const y=30+40*i,color=i===3?"#137362":i===4?"#98661b":"#285579";
  const length=Number.isFinite(v.price)?v.price/barScale*440:0;
  return '<text x="0" y="'+y+'">'+seriesNames[i]+'</text><rect fill="'+color+'" x="194" y="'+(y-16)+'" height="19" width="'+length+'"/><text x="'+(206+length)+'" y="'+y+'" font-weight="700">'+show(v.price)+'</text>';
 }).join("");
 const diagram='<figure class="m94-fig" id="direction_path"><figcaption>'+chartTitle+'</figcaption><div class="m94-scroll" tabindex="0"><svg viewBox="0 0 744 215" role="img" aria-label="'+chartTitle+'. Valores en la tabla anterior." style="width:100%;height:auto"><g font-family="Arial,sans-serif" fill="#163450" font-size="17">'+bars+'</g></svg></div><p>USD por acción a diciembre de 2031. Las primeras cuatro barras incorporan sucesivamente las hipótesis aceptadas. La quinta añade el ahorro que aún falta demostrar en la actividad instalada.</p></figure>';
 const metrics=[
 ["Ingresos 2026 · MUSD","fy"],["Ajustado 2026 · MUSD","adj"],["Ingresos 2030 · MUSD","sales"],["Margen bruto 2030","gross",pct],["Margen EBIT 2030","ebit",pct],
 ["Ajustado 2030 · MUSD","adjusted"],["FCF normalizado 2031 · MUSD","flow"],["FCFF 2031 · MUSD","fcff"],["Emisión bruta · MUSD","raised"],
 ["Acciones de financiación · M","shares"],["Acciones equivalentes · M","total"],["EV / FCF 2031","multiple",m],["Salida 2031 · USD","price"],["CAGR entre fechas","cagr",pct],["Entrada al 15 % · USD","entry"]];
 add("9-1",explain("Qué cambia al usar el historial. El primer caso usa los centros de los intervalos compatibles del cuarto trimestre. Mantiene el ingreso mensual de ese trimestre hasta 2030 y el coste observado por unidad. Es una referencia sin mejora de monetización ni de coste unitario. Mantiene la misma senda de clientes, gastos relativos, tasas de inversión, condiciones de emisión y descuento. No constituye una previsión alternativa de la empresa.")+
 explain("Cada columna añade información. Primero se adopta el ingreso mensual que permite llegar a 6.500 MUSD. Después se reconoce el ahorro del plan solo para la actividad adicional. Por último, la evidencia anual mueve el trimestre dentro del rango, de 886,655 a 893,071 MUSD en ventas y de 80,005 a 85,020 en ajustado. La última columna exige también la eficiencia completa en la actividad instalada.")+
 table("direction_effect",metrics.map(([label,k,fmt])=>[label,...s.map(v=>show(v[k],fmt))]))+diagram+
 explain("El ingreso mensual modifica la salida en "+difference(commercial,neutral)+". El ahorro de la actividad adicional supone "+difference(efficient,commercial)+" y el ajuste anual aporta "+difference(base,efficient,4)+". El efecto conjunto de aceptar esas hipótesis es "+difference(base,neutral)+". Depende de este orden. No identifica un premio de mercado a la reputación. La diferencia frente al plan es "+difference(base,plan)+" por el coste de la actividad instalada y sus consecuencias financieras.")+
 explain("La financiación se calcula mes a mes. Los títulos equivalentes incluyen opciones y, si procede, el convertible como ejercicio con aportación equivalente. Los precios se suspenden si la emisión requerida supera el límite. La hoja 4.Valoracion reproduce estas columnas en las filas 101–116."));
 const sc=ps.map((a,i)=>a.feasible?[labels[i],m(a.multiple),f(a.price),pct(a.cagr),pct((a.price/audit.reference)**.2-1),f(a.entry),"Condicional"]:[labels[i],"N/M","N/M","N/M","N/M","N/M",a.headroom<0?"Sin fondos":"Revisar"]);
 add("9-5",table("official_exit",sc)+
 explain("La referencia es 14,87 USD del 04/12/2026. La salida se sitúa el 31/12/2031. El primer CAGR y el precio de entrada utilizan 1.853 días divididos entre 365,25. El segundo CAGR usa cinco años exactos y permite comparar el contraste con la valoración oficial.")+
 table("price_reconciliation",[
 ["Flujo anual","MUSD",f(h.unitFlow,3),f(h.flow,3),"Se revierten 37,50 de interés neto después de impuestos y se deducen "+f(h.stock,3)+" de retribución capitalizada."],
 ["Múltiplo","veces",f(base.multiple,5),f(base.multiple,5),"La capacidad de reinversión determina el múltiplo en ambos."],
 ["Deuda neta y reserva","MUSD",f(h.legacyNet,3),f(h.net,3),"El contraste suma la retribución en acciones al ritmo LTM (177,943 / 2.869,509 de ventas). De 655,172 se restan los cambios de caja de 2.FCF, L22–P22, de "+h.cashChanges.map(v=>f(v,3)).join(", ")+". En la tesis, "+f(h.debt)+" de deuda más "+f(h.reserve)+" de reserva menos "+f(h.cash)+" de efectivo."],
 ["Acciones antes de opciones","millones",f(h.titles,4),f(h.titles,4),"Incluye las emisiones y la retribución previstas en la Base."],
 ["Opciones","MUSD y millones","Sin ejercicio","+"+f(h.cashIn,3)+" y +"+f(h.options,4),"Entran el efectivo de ejercicio y las acciones adicionales."],
 ["Prima del convertible","MUSD","Sin ajuste","−"+f(h.premium,3),"El umbral económico es "+f(h.strike,4)+" USD. Solo se resta el exceso sobre el umbral. El nominal ya está en la deuda."],
 ["Precio 2031","USD",f(h.legacyPrice),f(h.final),"La equivalencia de prima neta usa "+f(h.titles+h.options,4)+" millones de títulos. La vía de ejercicio bruto usa "+f(base.total,4)+" y añade 402,50 MUSD. Se elige una sola vía."],
 ["CAGR exacto a cinco años","% anual",pct((h.legacyPrice/audit.reference)**.2-1),pct(base.five),"Misma fecha de referencia y mismo exponente. La diferencia procede de los flujos y los derechos."]
 ],true)+equation(String.raw`P=\frac{FCF\cdot M-D-R+C+I_{op}-N_{conv}\max(0,P-K)}{N+N_{op}}`)+
 explain("La prima económica de "+f(h.premium)+" MUSD corresponde a "+f(h.claims,5)+" millones de derechos sobre el exceso de precio. Que la acción supere el umbral no implica que se produzca una conversión contractual en esa fecha. La posible cobertura se estudia aparte. Véanse la nota 13 del 10-Q y el contrato de mayo de 2026. El contraste ilustrativo está en F32 y el cálculo de la tesis en E67 de 7.TIKR_IS y F39 de 4.Valoracion."));

 }
 return blocks;
}
