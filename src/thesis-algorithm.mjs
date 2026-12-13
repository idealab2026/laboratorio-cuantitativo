// IDEA LAB · the source figures are the published HIMS cut, not live market data.
// See HIMS §§9.1–9.8 and the QA11 continuity / annual capital schedules.
// Dimensionless rates in the cash model, USD millions and millions of shares.
import {renderThesisLatex} from "./thesis-latex.mjs?v=8409af78cfed";

const observed=[45.32527528111362,51.38974480362147];
const mean=(observed[0]+observed[1])/2;
const sd=Math.sqrt(observed.reduce((s,x)=>s+(x-mean)**2,0));
const years=1853/365.25;
const reference=14.87;
const reserve=200;
const cases={
 bear:{name:"Bajista",sales:3130,growth:[.06,.04,.03,.03,.03],costs:[57,27,10.5,7,8.5],da:118.03215828182401,
  capex:.035,wc:.15,sbc:.003,anchor:mean-sd,persistence:.35,cash:200,debt:489.7561395965572,
  ordinary:397.76622948905265,options:0,proceeds:0,bond:0,dcf:.655898},
 base:{name:"Central",sales:3140,growth:[.18,.16,.14,.12,.10],costs:[58,26,10,6.5,7.5],da:176.94899956736003,
  capex:.045,wc:.075,sbc:.002,anchor:mean,persistence:.50,cash:200,debt:760.423070531443+402.5,
  ordinary:286.9984162947325,options:7.726715,proceeds:39.28064865,bond:402.5,dcf:8.610842},
 bull:{name:"Alcista",sales:3150,growth:[.28,.24,.22,.20,.18],costs:[60,24,9.5,6,7.5],da:244.5632270336,
  capex:.05,wc:.03,sbc:.0015,anchor:mean+sd,persistence:.75,cash:377.5344666372086,debt:402.5,
  ordinary:267.0176598144255,options:7.726715,proceeds:39.28064865,bond:402.5,dcf:35.344837}
};

for(const c of Object.values(cases)){
 const [gross,...expense]=c.costs;
 c.margin=(gross-expense.reduce((a,b)=>a+b,0))/100;
}

function operatingCase(c){
 const path=c.growth.reduce((a,g)=>[...a,a.at(-1)*(1+g)],[c.sales]);
 const sales=path.at(-1),ebit=sales*c.margin,tax=Math.max(ebit,0)*.25;
 const maintenance=sales*Math.min(.03,c.capex),expansion=sales*c.capex-maintenance;
 const working=(sales-path.at(-2))*c.wc,stock=sales*c.sbc;
 const adjustments=c.da-tax-maintenance-working-stock;
 const flow=ebit+adjustments,economic=flow-expansion;
 const realization=economic/flow;
 const raw=c.anchor*c.persistence*realization;
 return {path,sales,ebit,tax,maintenance,expansion,working,stock,adjustments,flow,economic,realization,raw};
}

function priceBridge(enterprise,c){
 const liquid=Math.max(0,c.cash-reserve),debt=c.debt-liquid;
 const shares=c.ordinary+c.options;
 // The bond principal is already in debt. Solve only the intrinsic premium
 // against the final price. Do not count the underlying shares twice.
 const underlying=c.bond*33.859/1000;
 const pre=enterprise-debt+c.proceeds;
 const premium=Math.max(0,(pre*underlying-c.bond*shares)/(shares+underlying));
 const claims=-debt+c.proceeds-premium;
 const equity=enterprise+claims;
 return {liquid,debt,shares,premium,claims,equity,exit:equity/shares};
}
function returns(exit,required){
 const annualized=n=>100*((exit/reference)**(1/n)-1);
 return {entry:exit/(1+required/100)**years,cagr:annualized(years),cagr5:annualized(5)};
}

export function thesisScenario(key="base",required=15){
 if(!Object.hasOwn(cases,key)||![10,12,15,20].includes(required))throw Error("Escenario o tasa sin definir");
 const c=cases[key],op=operatingCase(c);
 const multiple=key==="bull"?Math.min(op.raw,operatingCase(cases.base).raw):op.raw;
 const enterprise=op.flow*multiple;
 const bridge=priceBridge(enterprise,c);
 return {key,c,required,...op,multiple,enterprise,...bridge,...returns(bridge.exit,required)};
}

// The guide's existing sensitivity exercise holds the central rights fixed.
export function valuationExample(flowChange=0,multiple=operatingCase(cases.base).raw,required=15){
 const flow=operatingCase(cases.base).flow*(1+flowChange/100);
 const enterprise=flow*multiple;
 const {exit}=priceBridge(enterprise,cases.base);
 return {flow,enterprise,exit,...returns(exit,required)};
}

const fmt=(x,n=2)=>x.toLocaleString("es-ES",{minimumFractionDigits:n,maximumFractionDigits:n,useGrouping:"always"}).replace("-","−");
const money=x=>fmt(x)+" USD";
const amount=x=>fmt(x)+" M";
const pct=x=>fmt(x)+" %";
const times=x=>fmt(x,4)+"×";
const enc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const hims=id=>`./reports/HIMS/index.html#sub-${id.replace(".","-")}`;
const gateIcons=[
 'M5 3h10l4 4v14H5z M14 3v5h5 M8 12h8 M8 16h6',
 'M3 21h18 M5 21V10L12 4l7 6v11 M9 21v-7h6v7 M10 10h4',
 'M5 3h14v18H5z M8 7h8 M9 12h.2 M15 12h.2 M9 16.5h.2 M15 16.5h.2',
 'M17.5 10.5a7 7 0 1 1-14 0 7 7 0 1 1 14 0 M16 16l5 5 M8 10.5l2 2 3.5-4',
 'M4 13v7h16v-7 M12 16V3 M7 8l5-5 5 5'
];
const arrow='<svg aria-hidden="true" viewBox="0 0 30 12" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M0 6h28m-5-5 5 5-5 5"/></svg>';
const gates=[
 {name:"Fuentes",title:"Qué sabemos y de dónde sale",summary:"Antes de proyectar, fijamos la empresa, la fecha, la moneda y el número de acciones. Recuperamos el análisis anterior y comprobamos qué sigue siendo válido.",
  branches:[
   ["Cuentas y notas","Informes anuales y trimestrales, flujos, contratos y vencimientos.","Datos observados","5.2"],
   ["Dirección y gobierno","Previsiones, presentaciones, incentivos y compromisos que hay que verificar.","Declaraciones","6.6"],
   ["Mercado y sector","Precio fechado, competidores, cuota, regulación y comparables del mismo periodo.","Contexto externo","12.4"]
  ],result:"Registro de evidencia","refs":["10.1","12.1","12.2","12.3","12.4"],
  check:"Una fuente crítica ausente bloquea G01. Una laguna acotada queda identificada con su alcance y se revisa cuando aparezca el dato."},
 {name:"Negocio",title:"Cómo pasa un hallazgo a una hipótesis",summary:"El análisis de la empresa y de su entorno se traduce en supuestos que se pueden contrastar. Una marca conocida o un equipo directivo convincente, por sí solos, no aumentan el precio objetivo.",
  branches:[
   ["Clientes y competencia","Altas, bajas, recurrencia, precio por cliente, cuota y crecimiento orgánico frente a compras.","Ventas por año","8.1"],
   ["Costes y ventaja competitiva","Poder de precios, proveedores, captación de clientes y capacidad de mantener la ventaja.","Margen operativo","4.5"],
   ["Dirección y capital","Retorno incremental, inversión, compras, remuneración en acciones, vencimientos y emisiones.","Caja y dilución","6.7"]
  ],result:"Hipótesis bajista, central y alcista",refs:["2.1","3.7","4.6","5.6","6.4","7.8","8.2","9.1"],
  check:"Si las ventas requieren más capacidad de la que se puede financiar, revisamos crecimiento, inversión y dilución juntos. Un riesgo ya recogido en el margen no debe volver a restarse por defecto."},
 {name:"Valoración",title:"Cómo se calcula el precio por acción"},
 {name:"Revisión",title:"Qué podría invalidar la valoración",summary:"Otro revisor busca errores y contrasta el caso central con el bajista, las expectativas del mercado y un segundo método. Una discrepancia relevante debe quedar a la vista.",
  branches:[
   ["Riesgo operativo","¿Resisten las ventas y el margen si se pierde cuota, suben los costes o cambia la regulación?","Revisar el negocio","11.2"],
   ["Financiación","¿Queda liquidez tras invertir y pagar vencimientos? Separar continuidad, captación de capital y liquidación.","Rehacer el balance","9.3"],
   ["Método y expectativas","Contrastar múltiplo y descuento de flujos a la misma fecha, revisar dilución y descartar dobles conteos.","Explicar la diferencia","9.6"]
  ],result:"Dictamen y límites de la tesis",refs:["9.4","9.10","9.11","9.12","10.4","11.4"],
  check:"Un error material devuelve la tesis a la primera puerta afectada. Un riesgo sin datos suficientes se acota con escenarios o restringe la conclusión. Las puertas posteriores se vuelven a revisar."},
 {name:"Publicación",title:"Qué se publica y cuándo se vuelve a revisar",summary:"Tras el dictamen independiente se comprueba la entrega. Para considerar una empresa pilar se examinan por separado la resistencia de la caja, el balance, la reinversión y la asignación de capital. El precio exige su propia prueba.",
  branches:[
   ["Informe web","Trazabilidad, 13 capítulos, 99 epígrafes, dos diagramas Sankey, series históricas y gráficos de valoración.","Lectura pública","10.4"],
   ["PDF y Excel","Verificar la paridad del informe, recalcular el libro y comprobar que las descargas solo admiten al propietario.","Archivos privados","10.2"],
   ["Seguimiento","Comparar nuevos resultados con el plan, vigilar alertas, explicar cambios en caja, deuda y precio por acción.","Revisión fechada","13.4"]
  ],result:"Tesis publicada y vigilada",refs:["1.4","8.5","11.3","12.5","13.1","13.2","13.3","13.4"],
  check:"Los resultados nuevos reabren la primera puerta afectada y las posteriores. Un cambio aislado de cotización modifica el retorno y el margen de seguridad, mientras el valor de salida puede seguir igual."}
];

function stageBar(index){
 return '<div class="ta-steps" role="group" aria-label="Cinco puertas de revisión independiente">'+gates.map((gate,i)=>
  `<button type="button" class="ta-gate" data-gate="${i}" aria-pressed="${i===index}" aria-controls="ta-stage">
    <svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"><path d="${gateIcons[i]}"/></svg>
    <span><small>G0${i+1}</small>${gate.name}</span>
   </button>${i<4?arrow:""}`).join("")+'</div>';
}

function chapters(ids,impact){
 return '<div class="ta-chapters"><span>Ver epígrafes</span>'+ids.map(id=>
  `<a data-section-link="${id}" title="${enc(impact[id][0])}" aria-label="${id} · ${enc(impact[id][0])}" href="#epigrafe-${id.replace(".","-")}">${id}</a>`).join("")+'</div>';
}

function gateBody(index,impact){
 const g=gates[index];
 return `<div class="ta-other"><h3>${g.title}</h3><p>${g.summary}</p>
  <div class="ta-branches">
   ${g.branches.map(([title,text,result,ref])=>`<div>
    <strong>${title}</strong><p>${text}</p>
    <a data-section-link="${ref}" href="#epigrafe-${ref.replace(".","-")}">${result} · ${ref}</a>
   </div>`).join("")}
  </div>
  <div class="ta-union">${g.result}</div>
  <p class="ta-review">${g.check}</p>
  ${chapters(g.refs,impact)}
  <button type="button" class="ta-advance" data-next="${(index+1)%5}">${index===4?"Volver a G01 con nueva información":"Continuar con G0"+(index+2)+" · "+gates[index+1].name} ${arrow}</button></div>`;
}

// Each node has a visible label, its direct dependencies, a worked calculation
// and links into both the general 99-section framework and the reviewed case.
function nodes(m){
 const {c}=m;
 const v=x=>fmt(x,3);
 const term=(k,x)=>[k,v(x)];
 return {
  profit:{label:"Beneficio operativo",value:amount(m.ebit),refs:["2.3","3.15","4.6","5.3","8.1","9.2"],source:"9.2",
   explanation:"Clientes, retención y precio determinan las ventas. Los costes y la ventaja competitiva limitan el margen. Se proyecta cada año desde la base de 2026.",
   rows:[term("Ventas de partida",c.sales),["Crecimiento de 2027 a 2031",c.growth.map(g=>Math.round(g*100)+" %").join(" · ")],term("Ventas en 2031",m.sales),["Margen operativo",pct(c.margin*100)]],
   tex:"EBIT=V_{2031}\\,m_{2031}",result:"EBIT de 2031",total:v(m.ebit)+" M"},
  adjustments:{label:"Ajustes de caja",value:amount(m.adjustments),refs:["5.4","5.7","6.4","9.1","9.3"],source:"9.2",
   explanation:"Restamos impuesto operativo, mantenimiento, aumento de circulante y retribución en acciones capitalizada. Sumamos las amortizaciones. La expansión se descuenta después.",
   rows:[term("Impuesto sobre el EBIT",-m.tax),term("Amortizaciones",c.da),term("Mantenimiento",-m.maintenance),term("Circulante",-m.working),term("Coste capitalizado",-m.stock)],
   result:"Ajuste neto",total:v(m.adjustments)+" M"},
  anchor:{label:"Referencia histórica",value:times(c.anchor),refs:["3.14","4.5","9.4","10.3"],source:"9.4",
   explanation:"Se contrastan los múltiplos históricos con pares y con las ventas de los últimos doce meses. En HIMS solo dos flujos positivos son comparables. Los extremos usan la media menos o más una desviación muestral.",
   rows:[["EV / FCF de 2024",times(observed[0])],["EV / FCF de 2025",times(observed[1])],["Media",times(mean)],["Desviación",times(sd)]],
   tex:{bear:"M_h=\\mu-\\sigma",base:"M_h=\\mu",bull:"M_h=\\mu+\\sigma"}[m.key],result:"Referencia del caso",total:times(c.anchor)},
  flow:{label:"Flujo normalizado",value:amount(m.flow),refs:["5.1","5.4","5.7","9.2"],source:"9.5",from:["profit","adjustments"],
   explanation:"Es la caja estimada después de mantener la actividad y antes de financiarla. No se restan intereses cuando la deuda se descuenta al pasar del negocio al accionista.",
   rows:[term("EBIT",m.ebit),term("Ajustes netos",m.adjustments)],
   tex:"F_N=EBIT+\\text{ajustes}",result:"Flujo normalizado",total:v(m.flow)+" M"},
  economic:{label:"Flujo económico",value:amount(m.economic),refs:["5.4","5.6","6.7","9.2","9.3"],source:"9.5",from:["flow"],
   explanation:"Crecer exige inversión adicional. Al restarla obtenemos la caja económica. Su relación con el flujo normalizado ajusta el múltiplo de HIMS. La inversión se recoge una sola vez.",
   rows:[term("Flujo normalizado",m.flow),term("Inversión de crecimiento",-m.expansion),term("Flujo económico",m.economic)],
   tex:"q=\\frac{FCFF}{F_N}",result:"Conversión en caja",total:pct(m.realization*100)},
  multiple:{label:"Múltiplo de salida",value:times(m.multiple),refs:["4.5","5.6","9.4","9.5","9.7"],source:"9.4",from:["anchor","economic"],
   explanation:"En este modelo, el historial se ajusta por la duración esperada de la ventaja y la conversión a caja. La persistencia es un supuesto del analista."+ (m.key==="bull"?" En el caso alcista se aplica como techo el múltiplo central.":""),
   rows:[["Referencia histórica",times(c.anchor)],["Persistencia",pct(100*c.persistence)],["Conversión en caja",pct(100*m.realization)],["Antes del límite",times(m.raw)]],
   tex:m.key==="bull"?"M=\\min(M_h\\,p\\,q,M_{\\mathrm{base}})":"M=M_h\\times p\\times q",result:"Múltiplo aplicado",total:fmt(m.multiple,4)+"×"},
  enterprise:{label:"Valor del negocio",value:amount(m.enterprise),refs:["9.4","9.5","9.6","9.7"],source:"9.5",from:["flow","multiple"],
   explanation:"El múltiplo se aplica a la misma definición de flujo utilizada para estimarlo. En HIMS la conversión ya recoge la inversión de crecimiento. El DCF comprueba el resultado de forma independiente.",
   rows:[term("Flujo normalizado",m.flow),["Múltiplo elegido",fmt(m.multiple,4)+"×"]],
   tex:"EV=F_N\\times M",result:"Negocio en 2031",total:v(m.enterprise)+" M"},
  claims:{label:"Deuda y derechos",value:amount(m.claims),from:m.c.bond?["enterprise"]:[],refs:["5.5","5.8","6.7","9.3","9.5"],source:"9.5",
   explanation:"Solo la caja que supera la reserva se suma al valor. La deuda incluye el nominal del convertible. Se deduce la prima de conversión si el valor por acción supera el precio de ejercicio. El nominal se resta una sola vez.",
   rows:[term("Caja de cierre",c.cash),term("Reserva",-reserve),term("Deuda financiera",-c.debt),term("Ejercicio de opciones",c.proceeds),term("Prima de conversión",-m.premium)],
   result:"Ajuste al negocio",total:v(m.claims)+" M"},
  equity:{label:"Valor del capital",value:amount(m.equity),refs:["5.5","9.3","9.5","10.4"],source:"9.5",from:["enterprise","claims"],
   explanation:"Del valor del negocio se separa lo que pertenece a los acreedores y a otros titulares de derechos. El resto corresponde a las acciones del escenario.",
   rows:[term("Negocio",m.enterprise),term("Deuda neta de caja disponible",-m.debt),term("Ejercicio de opciones",c.proceeds),term("Prima de conversión",-m.premium)],
   tex:"E=EV-D_{N}+O-P_{c}",result:"Capital atribuible",total:v(m.equity)+" M"},
  shares:{label:"Acciones de salida",value:fmt(m.shares,3)+" M",refs:["5.8","6.4","9.3","9.5"],source:"9.3",
   explanation:"El denominador incorpora las emisiones, la financiación y la remuneración de cada caso. Se añaden las opciones ejercidas y se reconoce su cobro en el capital. Aquí M indica millones de acciones.",
   rows:[term("Acciones ordinarias",c.ordinary),term("Opciones ejercidas",c.options)],
   tex:"N=N_{\\rm ord}+N_{\\rm opc}",result:"Millones de títulos",total:fmt(m.shares,6)},
  exit:{label:"Precio de salida",value:money(m.exit),refs:["9.3","9.5","9.7","9.8","10.4"],source:"9.8",from:["equity","shares"],
   explanation:"Dividimos el capital entre los títulos que existirían al cierre de 2031. Es el precio futuro de este escenario. Para decidir cuánto pagar en la fecha de estudio hay que exigir una rentabilidad.",
   rows:[term("Capital en millones de USD",m.equity),term("Millones de acciones",m.shares)],
   tex:"P_T=\\frac{E}{N}",result:"Salida a 31/12/2031",total:money(m.exit)},
  cagr:{label:"Rentabilidad anual",value:pct(m.cagr),refs:["1.3","9.8","9.11","9.12"],source:"9.8",from:["exit"],
   explanation:"Es la tasa anual que convertiría la cotización de referencia en el precio de salida. Se usan los días reales del intervalo. El cálculo excluye los dividendos.",
   rows:[["Precio a 04/12/2026",money(reference)],["Precio a 31/12/2031",money(m.exit)],["Plazo en años",fmt(years,4)]],
   tex:"r=\\left(\\frac{P_T}{P_0}\\right)^{1/t}-1",result:"Retorno del precio",total:pct(m.cagr)},
  entry:{label:"Entrada al "+m.required+" %",value:money(m.entry),refs:["1.3","9.8","9.9","13.2"],source:"9.9",from:["exit"],
   explanation:"Descontamos el precio futuro a la rentabilidad que exigimos. Subir esa exigencia reduce el precio de entrada, sin cambiar el valor de salida del negocio.",
   rows:[["Precio futuro",money(m.exit)],["Rentabilidad exigida",m.required+" %"],["Plazo en años",fmt(years,4)],["Cotización de referencia",money(reference)]],
   tex:"P_{\\rm entrada}=\\frac{P_T}{(1+r)^t}",result:"Entrada máxima",total:money(m.entry)}
 };
}

function caseSelector(s){
 return '<div class="ta-cases" role="group" aria-label="Escenario de HIMS">'+Object.entries(cases).map(([id,c])=>
  `<button type="button" data-case="${id}" aria-pressed="${s.key===id}">${c.name}</button>`).join("")+'</div>';
}

function workpaper(node,impact){
 return `<div class="ta-work-heading"><h4>${node.label}</h4>
   <button type="button" data-close aria-label="Cerrar el desglose">×</button></div>
   <p>${node.explanation}</p>
   <dl class="ta-lines">${node.rows.map(([label,value])=>`<div><dt>${label}</dt><dd>${value}</dd></div>`).join("")}</dl>
   ${node.tex?`<div class="ta-math">${renderThesisLatex(node.tex,true)}</div>`:""}
   <dl class="ta-sum"><div><dt>${node.result}</dt><dd>${node.total}</dd></div></dl>
   ${chapters(node.refs,impact)}
   <a class="ta-original" href="${hims(node.source)}">Cálculo en HIMS · ${node.source}</a>`;
}
function chartMarkup(m){
 return `<div class="ta-plot" role="group" aria-label="Cálculo de la valoración por múltiplos">
  <svg class="ta-wires" aria-hidden="true" focusable="false"></svg>
  ${Object.entries(nodes(m)).map(([id,n])=>`<button type="button" data-node="${id}" aria-controls="ta-proof" aria-pressed="false" class="ta-node ta-${id}">
     <span>${n.label}</span><strong>${n.value}</strong>
    </button>`).join("")}
  </div>`;
}

function comparison(m){
 return `<div class="ta-comparison">
   <div><h4>Contraste por descuento de flujos</h4>
   <p>Ambos precios corresponden a diciembre de 2031. El DCF inicial descuenta los flujos posteriores y da un precio menor por acción. La diferencia reduce la confianza en el múltiplo. Los dos precios se mantienen separados.</p>
   <a href="${hims("9.6")}">Ver hipótesis del DCF en HIMS · 9.6</a></div>
   <div class="ta-bars" role="img" aria-label="A 2031, múltiplo ${money(m.exit)} y DCF de contraste ${money(m.c.dcf)}">
   ${[["Múltiplo",m.exit],["DCF",m.c.dcf]].map(([label,price])=>`<div><span>${label}</span>
     <svg aria-hidden="true" width="100%" height="12" viewBox="0 0 100 12" preserveAspectRatio="none"><rect width="100" height="12" fill="#e2eaf1"/><rect width="${100*price/Math.max(m.exit,m.c.dcf)}" height="12" fill="currentColor"/></svg>
     <strong>${money(price)}</strong></div>`).join("")}
   </div></div>`;
}

// Read the starting point from the same five lines as HIMS §5.1.
// The scenario decompositions (HIMS §§5.3, 9.1 and 10.3) are judgments.
const revenueQ3=890.373;
const baseline=[509.199,247.280,107.196,69.387,151.482].map(x=>100*x/revenueQ3);
const lines=[
 ["Margen bruto","5.1","Precio y mezcla de tratamientos. Una venta de marca puede dejar menos beneficio por pedido."],
 ["Marketing","4.1","Renovaciones y captación. Si suben las bajas, hace falta más publicidad para mantener clientes."],
 ["Operaciones","4.2","Más pedidos por instalación permiten repartir el coste de preparación y soporte."],
 ["Tecnología","3.4","El ahorro de tiempo debe superar el coste de desarrollo, supervisión y seguridad."],
 ["Administración","5.3","El gasto central tiene que crecer mucho menos que las ventas al terminar partidas de integración."]
];
const paths={
 bear:["Menor tracción comercial","Se diluye el efecto de las compras","Menos altas netas","Se mantiene la demanda recurrente","Crecimiento maduro"],
 base:["Año completo de Eucalyptus y mejora moderada","Más volumen sobre una base mayor","Más actividad por paciente sin nuevas compras","Normalización y límites de financiación","Una base más madura frena el ritmo"],
 bull:["Integración y fuerte recuperación comercial","Más altas y renovaciones","Mayor actividad por paciente","Escala internacional con financiación","Persistencia de un crecimiento alto"]
};
const labels={v:"Crecimiento de ventas",m:"Margen EBIT",x:"Múltiplo EV / FCF"};
// The first-use gate is independent from these channels of influence.
// A dash is a cross-check, a conclusion or an audit trail, never a fourth driver.
const influence=[
 "vm vmx - -",
 "vm v vm vm vm vm v vm vm vm v m m m -",
 "vm vmx vm mx m vm v vx vmx vmx vx vx mx vmx v",
 "vm m vm m vmx mx x",
 "m vm m x - x x - mx",
 "vm vm - m - vm x",
 "vmx vmx vmx v vmx vm vmx vmx",
 "v vm v vx vm",
 "vmx vm x x x x vmx - - vmx - vx",
 "vmx vmx vmx vmx",
 "vmx vmx vmx vmx",
 "vmx vmx vmx vx -",
 "x - - -"
];
export const sectionChannels=Object.fromEntries(influence.flatMap((list,i)=>list.split(" ").map((code,j)=>
 [(i+1)+"."+(j+1),code==="-"?[]:Array.from(code)])));
const currentMargin=baseline[0]-baseline.slice(1).reduce((a,b)=>a+b,0);
export function assumptionBridge(m){
 const inputs=m.c.costs;
 const rows=lines.map(([label,id,driver],i)=>({label,id,driver,observed:baseline[i],target:inputs[i],
  points:(inputs[i]-baseline[i])*(i?-1:1)}));
 const improvement=m.c.margin*100-currentMargin;
 const ga2025=272.724/2347.637;
 const stress=m.c.margin+inputs[4]/100-ga2025;
 const stressTax=Math.max(stress*m.sales,0)*.25;
 return {rows,improvement,currentMargin,weight:rows[4].points/improvement,ga2025,stress,
  stressFlow:m.economic+m.sales*stress-m.ebit+m.tax-stressTax,
  growth:(m.sales/m.c.sales)**(1/5)-1};
}
function sourceLink(id,name){
 return `<a href="${hims(id)}">${id} · ${name}</a>`;
}
function routesFor(id){
 const channels=sectionChannels[id];
 return channels.length?`<div class="ta-links"><span>Revisar en el modelo</span>${channels.map(code=>
  `<button type="button" data-channel="${code}">${labels[code]} ↘</button>`).join("")}</div>`:
  '<p>Este epígrafe sirve de control o recoge el resultado. No se asigna un ajuste automático a las tres hipótesis.</p>';
}
function evidence(links){
 return `<div class="ta-facts"><span>Comprobar en HIMS</span>${links.map(x=>sourceLink(...x)).join("")}</div>`;
}
const mathNumber=(v,n)=>fmt(v,n).replaceAll(".","").replace(",", "{,}");
const equation=tex=>`<div class="ta-math">${renderThesisLatex(tex,true)}</div>`;
function marginTrace(m,d){
 const g=d.rows[4];
 const markers=d.rows.map(row=>`<div class="ta-bridge-line">
  <div><a href="${hims(row.id)}">${row.label}</a><small>${row.driver}</small></div>
  <span>${pct(row.observed)}</span><strong>${pct(row.target)}</strong>
  <div class="ta-delta"><span class="ta-track"><i style="width:${Math.abs(row.points)/Math.max(...d.rows.map(r=>Math.abs(r.points)))*100}%"></i></span>
   <b>${row.points>0?"+":""}${fmt(row.points)} pp</b></div></div>`).join("");
 return `<h4>¿Qué tendría que cambiar para ganar ${fmt(m.c.margin*100,0)} por cada 100 de ventas?</h4>
  <p>En el tercer trimestre de 2026 la empresa perdía ${fmt(-currentMargin)} por cada 100 facturados. Comparamos ese trimestre con el objetivo anual de 2031. Cada barra mide cuánto aporta cada cambio en puntos porcentuales (pp).</p>
  <div class="ta-bridge">
   <div class="ta-bridge-line ta-head"><span>% de ventas</span><span>T3 2026</span><span>2031</span><span>Mejora</span></div>
   ${markers}
   <div class="ta-bridge-line ta-total"><span>Margen EBIT</span><span>${pct(currentMargin)}</span><span>${pct(100*m.c.margin)}</span><span>+${fmt(d.improvement)} pp</span></div>
  </div>
  ${equation(m.c.costs.map(n=>mathNumber(n,Number.isInteger(n)?0:1)).join("-")+"="+mathNumber(100*m.c.margin,0)+String.raw`\,\%`)}
  <p><b>La condición más exigente.</b> Administración aporta ${pct(100*d.weight)} de la mejora. ${m.key==="base"?`El gasto anual tendría que pasar de 440,19 M USD en los últimos doce meses, excluida la contingencia legal específica, a solo ${amount(m.sales*g.target/100)} USD mientras las ventas se duplican. Algunas amortizaciones y pagos de integración vencen, pero falta demostrar cuánto gasto desaparece.`:`El presupuesto implícito de administración es ${amount(m.sales*g.target/100)} USD. Contrástalo con la evolución de la plantilla, la remuneración en acciones y los costes de integración.`}</p>
  <p class="ta-test"><b>Si administración mantiene el peso de 2025 (${pct(d.ga2025*100)})</b>, el margen queda en ${pct(100*d.stress)} y el flujo libre económico pasa de ${amount(m.economic)} a ${amount(d.stressFlow)} USD, con el resto constante y recalculando el impuesto. Es una sensibilidad aislada.</p>
  ${evidence([["5.1","Cuenta de resultados"],["5.3","Costes"],["9.1","Supuestos"],["11.3","Alertas"]])}`;
}
function salesTrace(m,d){
 const {c}=m;
 const reported=revenueQ3/598.976-1,without=(revenueQ3-135)/598.976-1;
 return `<h4>De las ventas publicadas al ritmo de crecimiento</h4>
  <p><b>Punto de partida.</b> La guía de 2026 abarca 3.130–3.150 M USD. Tomamos ${amount(c.sales)} USD, ${({bear:"el extremo inferior",base:"el punto medio",bull:"el extremo superior"})[m.key]}. En el tercer trimestre las ventas crecieron un ${pct(100*reported)}. Al restar solo los 135 M USD aproximados de Eucalyptus que estimó la dirección, queda un ${pct(100*without)}. Otras adquisiciones y las divisas impiden llamarlo crecimiento orgánico.</p>
  <div class="ta-trend">${c.growth.map((g,i)=>`<div><span>${2027+i}</span><b>+${fmt(g*100,0)} %</b>
    <div class="ta-track"><i style="width:${g/.28*100}%"></i></div><strong>${amount(m.path[i+1])} USD</strong><small>${paths[m.key][i]}</small></div>`).join("")}</div>
  <p><b>Decisión del analista.</b> El ritmo se modera al desaparecer el efecto de incorporar negocios completos. Hace falta contrastar altas, renovaciones e ingresos por paciente a perímetro comparable. Las tasas anuales son supuestos y la guía de la empresa solo cubre 2026.${m.key==="bull"?" El arranque alcista exige superar también el máximo de la guía trimestral en 3,31 M USD.":""}</p>
  ${equation(String.raw`V_t=V_{t-1}\,(1+g_t)`)}
  <p class="ta-test"><b>Comprobación.</b> Desde el punto de partida hasta ${amount(m.sales)} USD, el crecimiento anual compuesto equivale al ${pct(100*d.growth)}. Si los ingresos adquiridos ocultan debilidad local, revisar el primer salto y la desaceleración de los años siguientes.</p>
  ${evidence([["3.7","Mercado accesible"],["8.1","Demanda"],["8.2","Adquisiciones"],["9.1","Senda anual"],["9.2","Proyección"]])}`;
}
function multipleTrace(m){
 const {c}=m;
 const delta=m.key==="base"?"media":m.key==="bear"?"media menos una desviación":"media más una desviación";
 return `<h4>¿Cuánto del múltiplo histórico se puede defender?</h4>
  <div class="ta-rule">
   <div><small>Historia · ${delta}</small><strong>${times(c.anchor)}</strong><p>Solo 2024 (${times(observed[0])}) y 2025 (${times(observed[1])}) ofrecen ratios válidas. Media de ${times(mean)} y desviación muestral de ${times(sd)}.</p></div>
   <div><small>Juicio · persistencia</small><strong>${pct(c.persistence*100)}</strong><p>Las ventas crecían cerca del 69 % y del 59 % en esos ejercicios. En 2031 proyectamos ${pct(c.growth.at(-1)*100)}. ${m.key==="base"?"Conservamos la mitad por la maduración y la incertidumbre de los márgenes.":m.key==="bull"?"La hipótesis favorable conserva tres cuartas partes antes del límite.":"El menor crecimiento lleva a conservar algo más de un tercio."}</p></div>
   <div><small>Cálculo · caja disponible</small><strong>${pct(m.realization*100)}</strong><p>De ${amount(m.flow)} USD de flujo normalizado, ${amount(m.expansion)} USD se destinan a crecer. Quedan ${amount(m.economic)} USD de flujo económico.</p></div>
  </div>
  ${equation(mathNumber(c.anchor,4)+String.raw`\times `+mathNumber(c.persistence,2)+String.raw`\times `+mathNumber(m.realization,6)+String.raw`\simeq `+mathNumber(m.raw,4)+String.raw`\times`)}
  <p><b>Se aplica ${times(m.multiple)}.</b> ${m.raw>m.multiple?"El caso alcista queda limitado al múltiplo central para evitar premiar dos veces el éxito operativo.":"El ajuste de caja ya descuenta la inversión de crecimiento. Aplicar este múltiplo al flujo económico volvería a restarla."} Dos observaciones positivas son insuficientes para estimar la persistencia estadísticamente. El descuento de flujos se contrasta por separado.</p>
  <details class="ta-test"><summary>9.4 · Cómo se decide si la historia sirve para valorar</summary>
   <ol><li>Emparejar cada publicación con el primer cierre posterior. Reconstruir las ventas de doce meses, la caja normalizada y el flujo de explotación después de inversión.</li>
   <li>Comparar la variación de ventas, caja y cotización con una base positiva común. Separar precio, dilución y cambio del denominador. Excluir de la media la última referencia y los flujos no positivos.</li>
   <li>G03 · Antes de elegir la salida, contrastar el múltiplo actual, mediana, media, pares homogéneos y bandas del 20 % con el seleccionado. Traducir cada uno a precio, CAGR y entrada al 15 %.</li>
   <li>G04 · Revisar qué ocurre si la caja no se recupera. Exigir causas distintas para recortar crecimiento, margen y persistencia.</li></ol>
   <p>En HIMS el flujo normalizado de referencia es negativo. Para el escenario central, los dos cierres anuales posteriores a resultados dan 17,88× tras aplicar persistencia y conversión. El cálculo histórico del mapa conserva su ancla original. <a href="./reports/HIMS/index.html#cash-94">Contrastar las tres gráficas y el cálculo de HIMS</a></p></details>
  <p class="ta-test"><b>Cuánto pesa el criterio.</b> ${[.4,.5,.6].map(f=>`Con ${fmt(f*100,0)} % saldrían ${times(c.anchor*f*m.realization)}`).join(" · ")}. Estos ejemplos varían solo la persistencia antes del límite. El escenario seleccionado sigue intacto.</p>
  ${evidence([["4.5","Ventaja competitiva"],["5.6","Reinversión"],["9.4","Historia"],["9.6","Contraste DCF"],["10.3","Justificación"]])}`;
}
function traceMarkup(){
 return `<section class="ta-assumptions" aria-label="Cómo se eligen las hipótesis">
  <h4>De la evidencia a las hipótesis</h4>
  <div class="ta-choices">${Object.entries(labels).map(([id,label])=>`<button type="button" data-assumption="${id}" aria-controls="ta-reason"><span>${label}</span><strong></strong><small>${{v:"Tasa anual · 2026–2031",m:"Estructura de costes · 2031",x:"Por cada dólar de flujo · 2031"}[id]}</small></button>`).join("")}</div>
  <div id="ta-reason"></div>
 </section>`;
}
function showTrace(chart,m,key){
 const d=assumptionBridge(m);
 const values={v:pct(d.growth*100),m:pct(m.c.margin*100),x:times(m.multiple)};
 for(const btn of chart.querySelectorAll("[data-assumption]")){
  btn.setAttribute("aria-pressed",String(btn.dataset.assumption===key));
  btn.querySelector("strong").textContent=values[btn.dataset.assumption];
 }
 chart.querySelector("#ta-reason").innerHTML=({v:salesTrace,m:marginTrace,x:multipleTrace})[key](m,d);
}


function valuationStage(state,impact){
 const m=thesisScenario(state.key,state.rate);
 return `<div class="ta-tools"><div><h3>${gates[2].title}</h3>
   <p>HIMS · Ejemplo a diciembre de 2031</p></div>
   ${caseSelector(state)}
   <label>Retorno exigido<select id="ta-rate">${[10,12,15,20].map(v=>`<option value="${v}" ${state.rate===v?"selected":""}>${v} %</option>`).join("")}</select></label>
  </div>
  <div class="ta-case-summary" aria-live="polite"></div>
  ${traceMarkup()}
  <div class="ta-reading">
   <span>Selecciona una cifra para ver el cálculo sin redondeos intermedios.</span>
   <span>M indica millones de USD o de acciones.</span>
  </div>
  <div class="ta-body">
    <div class="ta-canvas">${chartMarkup(m)}</div>
    <aside class="ta-sheet" aria-label="Desglose de la cifra elegida"><div id="ta-proof">${workpaper(nodes(m)[state.node],impact)}</div></aside>
    <dialog aria-label="Desglose de valoración" class="ta-dialog"></dialog>
  </div>
  <div class="ta-control">${comparison(m)}</div>
  <details class="valuation-detail"><summary>Qué cambia según el sector y el escenario</summary>
   <p>Para un negocio operativo proyectamos ventas, margen, impuestos, inversión, circulante, financiación y títulos. En HIMS se valora el flujo normalizado con un múltiplo ajustado por su conversión en caja. Cada escenario conserva la trayectoria de financiación, derechos y acciones del informe. Los supuestos cualitativos requieren evidencia, sin puntuaciones ni pesos automáticos. El bajista supone continuidad financiada.</p>
   <p>En financieras se puede valorar directamente el patrimonio o el beneficio por acción. En inmobiliarias cotizadas se contrasta el precio con el flujo de operaciones inmobiliarias y con su versión ajustada. Si el método ya valora el capital, no se resta la deuda por segunda vez. Cuando un múltiplo no es defendible, se justifica la alternativa y se conserva un contraste independiente.</p>
   <p>Con solo dos observaciones históricas válidas en HIMS, la elección del múltiplo depende del criterio del analista. La empresa puede no lograr el margen previsto, captar capital en peores condiciones o requerir más inversión. El análisis se reabre si cambia una hipótesis material.</p>
  </details>
  <button type="button" class="ta-advance" data-next="3">Continuar con G04 · Revisión ${arrow}</button>`;
}

// Routes point to the first place to inspect. A qualitative control does
// not receive a numerical weight. The descriptions come from THESIS_IMPACT.
const firstUse=[
 "G02 G01 cagr G05",
 "G02 profit profit profit G02 G04 profit profit profit profit profit economic profit profit G02",
 "G04 claims profit economic economic G04 G02 profit profit profit multiple G04 adjustments anchor profit",
 "profit economic economic adjustments multiple profit multiple",
 "G01 G01 profit flow claims economic adjustments shares G04",
 "G02 G02 G04 shares G04 G02 claims",
 "G04 G04 multiple profit G02 G02 G02 G04",
 "profit claims profit G04 G05",
 "G02 profit claims anchor enterprise G04 G04 cagr entry G04 G04 G04",
 "G01 G04 G02 G04",
 "G04 G04 G05 G04",
 "G01 G01 G01 G01 G05",
 "G05 entry G05 G05"
];
export const sectionRoutes=Object.freeze(Object.fromEntries(firstUse.flatMap((list,i)=>
 list.split(" ").map((target,j)=>[(i+1)+"."+(j+1),target]))));

function sectionPicker(impact,sections){
 return `<div class="ta-jump">
  <p>Recorre las cinco puertas o elige un epígrafe para ver dónde interviene.</p>
  <select id="ta-section" aria-label="Localizar un epígrafe en las cinco puertas">
    <option value="">Localizar un epígrafe (${Object.keys(impact).length})</option>
    ${sections.map(([key,title],i)=>`<optgroup label="${i+1}. ${enc(title)}">
     ${Object.entries(impact).filter(([id])=>id.startsWith((i+1)+".")).map(([id,[label]])=>
       `<option value="${id}">${id} · ${enc(label)}</option>`).join("")}</optgroup>`).join("")}
  </select></div>`;
}
export function renderThesisAlgorithm(impact,sections){
 const state={key:"base",rate:15,node:"exit"};
 return `<div class="ta" id="algoritmo">
   ${sectionPicker(impact,sections)}
   ${stageBar(2)}
   <div class="ta-return"><svg viewBox="0 0 1000 26" preserveAspectRatio="none" aria-hidden="true"><path d="M905 1v6q0 12-10 12H105q-10 0-10-12V1" fill="none" vector-effect="non-scaling-stroke" stroke="currentColor" stroke-dasharray="4 3"/></svg><span>Un dato nuevo o un error material reabre la puerta afectada</span></div>
   <div class="ta-relevance" role="status" hidden></div>
   <div id="ta-stage">${valuationStage(state,impact)}</div>
  </div>`;
}

// Connect the actual edges of the buttons after font layout and after a resize.
// The narrow layout has a separate route for the long link from FCF to EV.
function draw(plot,model,selected,trace){
 const area=plot.getBoundingClientRect();
 if(!area.width)return;
 const data=nodes(model),upstream=new Set();
 function visit(id){
  if(upstream.has(id))return;
  upstream.add(id);
  for(const key of data[id].from??[])visit(key);
 }
 visit(selected);
 // Every price-dependent output remains on the selected path. Trace the
 // effects forward when starting from a chosen section instead of a result.
 const downstream=new Set();
 if(trace){
  downstream.add(selected);
  for(const [id,n] of Object.entries(data)){
   if(n.from?.some(p=>downstream.has(p)))downstream.add(id);
  }
 }
 const boxes={};
 for(const el of plot.querySelectorAll("[data-node]")){
  const id=el.dataset.node;
  el.setAttribute("aria-pressed",String(id===selected));
  el.classList.toggle("ta-upstream",trace?downstream.has(id):upstream.has(id));
  const rect=el.getBoundingClientRect();
  boxes[id]={left:rect.left-area.left,top:rect.top-area.top,right:rect.right-area.left,
   bottom:rect.bottom-area.top,x:rect.left-area.left+rect.width/2,y:rect.top-area.top+rect.height/2,width:rect.width};
 }
 const compact=boxes.anchor.top>boxes.flow.top;
 const routes=[];
 for(const [to,info] of Object.entries(data))for(const from of info.from??[]){
  const a=boxes[from],b=boxes[to];
  let d;
  if(compact&&from==="flow"&&to==="enterprise"){
   d=`M${a.left} ${a.y} H4 V${b.y} H${b.left-2}`;
  }else if(Math.abs(a.y-b.y)<2){
   d=a.x<b.x?`M${a.right} ${a.y} H${b.left-2}`:`M${a.left} ${a.y} H${b.right+2}`;
  }else{
   const offset=Math.sign(a.x-b.x)*Math.min(b.width*.25,54);
   const shift=from==="exit"&&compact&&to==="cagr"?-a.width*.25:0;
   const start=a.x+shift+(from==="enterprise"&&to==="claims"?-a.width*.25:0),end=b.x+offset;
   const mid=(a.bottom+b.top)/2;
   d=`M${start} ${a.bottom} V${mid} H${end} V${b.top-2}`;
  }
  const tone=(trace?downstream.has(from):upstream.has(to))?"key":"dim";
  routes.push(`<path data-edge="${from}-${to}" class="ta-${tone}" d="${d}" marker-end="url(#ta-${tone})"/>`);
 }
 const wires=plot.querySelector(".ta-wires");
 wires.setAttribute("viewBox",`0 0 ${area.width} ${area.height}`);
 wires.innerHTML='<defs>'+["key","dim"].map(t=>`<marker id="ta-${t}" viewBox="0 0 9 10" refX="8" refY="5" markerWidth="8" markerHeight="9" markerUnits="userSpaceOnUse" orient="auto"><path d="M0 0 9 5 0 10Z" class="ta-${t}"/></marker>`).join("")+'</defs>'+routes.join("");
}

export function mountThesisAlgorithm(root,impact){
 const chart=root.querySelector("#algoritmo");
 const state={key:"base",rate:15,node:"exit",gate:2,why:"m"};
 const stage=chart.querySelector("#ta-stage");
 let model=thesisScenario();
 const plot=()=>chart.querySelector(".ta-plot");
 const picker=chart.querySelector("#ta-section");
 const note=chart.querySelector(".ta-relevance");
 const repaint=()=>{if(plot())draw(plot(),model,state.node,!!picker.value)};
 function clearRoute(){
  picker.value="";
  note.hidden=true;
  note.replaceChildren();
 }
 function followSection(){
  const id=picker.value;
  if(!id){clearRoute();repaint();return}
  const [title,,,effect]=impact[id];
  const target=sectionRoutes[id],gate=target.startsWith("G")?Number(target.slice(1))-1:2;
  changeGate(gate);
  let where="G0"+(gate+1)+" · "+gates[gate].name;
  if(gate===2){
   state.node=target;
   state.why=sectionChannels[id][0]||state.why;
   where+=" · "+nodes(model)[target].label;
   update();
  }
  note.hidden=false;
  note.innerHTML=`<div><strong>${id} · ${enc(title)}</strong>
   <span>${where}</span></div>
   <p>${enc(effect)} <a href="#epigrafe-${id.replace(".","-")}" data-section-link="${id}">Ver el epígrafe</a></p>${routesFor(id)}`;
 }
 const observer=new ResizeObserver(repaint);
 function update(){
  if(!plot())return;
  model=thesisScenario(state.key,state.rate);
  showTrace(chart,model,state.why);
  const items=nodes(model);
  for(const b of chart.querySelectorAll("[data-case]"))b.setAttribute("aria-pressed",String(b.dataset.case===state.key));
  for(const b of chart.querySelectorAll("[data-node]")){
   const item=items[b.dataset.node];
   b.querySelector("span").textContent=item.label;
   b.querySelector("strong").textContent=item.value;
  }
  chart.querySelector("#ta-proof").innerHTML=workpaper(items[state.node],impact);
  chart.querySelector(".ta-control").innerHTML=comparison(model);
  chart.querySelector(".ta-case-summary").innerHTML=`<span>Ventas <b>${amount(model.sales)} USD</b></span><span>Margen EBIT <b>${pct(model.c.margin*100)}</b></span><span>Inversión de crecimiento <b>${amount(model.expansion)} USD</b></span><span class="ta-sr">${model.c.name}. Salida ${money(model.exit)}. Entrada al ${state.rate} % de ${money(model.entry)}.</span>`;
  repaint();
 }
 function selectNode(id){
  state.node=id;
  const sheet=chart.querySelector(".ta-sheet"),proof=chart.querySelector("#ta-proof");
  proof.innerHTML=workpaper(nodes(model)[id],impact);
  repaint();
  if(!sheet.getClientRects().length){
   const dialog=chart.querySelector("dialog");
   dialog.append(proof);
   dialog.addEventListener("close",()=>sheet.append(proof),{once:true});
   dialog.showModal();
  }
 }
 function changeGate(index){
  if(index===state.gate)return;
  state.gate=index;
  observer.disconnect();
  for(const b of chart.querySelectorAll("[data-gate]"))b.setAttribute("aria-pressed",String(+b.dataset.gate===index));
  stage.innerHTML=index===2?valuationStage(state,impact):gateBody(index,impact);
  if(plot()){observer.observe(plot());update()}
 }
 chart.addEventListener("click",event=>{
  const button=event.target.closest("button,a");
  if(!button)return;
  const {gate,next,node,case:scenario,close,sectionLink}=button.dataset;
  const {channel,assumption}=button.dataset;
  if(channel||assumption){
   state.why=channel||assumption;
   state.node=state.why==="x"?"multiple":"profit";
   changeGate(2);
   update();
   if(channel){
    chart.querySelector('[data-assumption="'+channel+'"]').focus({preventScroll:true});
    chart.querySelector(".ta-assumptions").scrollIntoView({block:"start"});
   }
   return;
  }
  if(gate!==undefined||node||next!==undefined)clearRoute();
  if(gate!==undefined){changeGate(+gate);repaint()}
  if(next!==undefined){
   changeGate(+next);
   chart.querySelector('[data-gate="'+next+'"]').focus({preventScroll:true});
   chart.scrollIntoView({block:"start"});
  }
  if(node)selectNode(node);
  if(scenario&&scenario!==state.key){state.key=scenario;update()}
  if(close!==undefined||sectionLink)chart.querySelector("dialog[open]")?.close();
  if(sectionLink){
   root.querySelector("#valuation-type").value="";
   const search=root.querySelector("#valuation-query");
   search.value="";
   search.dispatchEvent(new Event("input",{bubbles:true}));
  }
 });
 chart.addEventListener("change",event=>{
  if(event.target===picker)followSection();
  if(event.target.id==="ta-rate"){
   clearRoute();
   state.rate=Number(event.target.value);
   state.node="entry";
   update();
  }
 });
 observer.observe(plot());
 update();
 return ()=>observer.disconnect();
}
