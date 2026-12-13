// An edition can also be opened directly, outside the main site.
export const explanations = [
 ["Quién puede recibir atención a distancia",
  "Un paciente puede querer el tratamiento y aun así quedarse fuera del servicio. Si su médico necesita otro registro para recetarlo en su estado, la plataforma tiene que contar con un profesional habilitado. Mientras lo consigue puede perder altas, retrasar renovaciones o derivar pacientes a una consulta presencial.",
  "La exposición varía según el tratamiento. En la oferta hormonal importa la continuidad de las recetas sujetas a control. Extender ese riesgo a todas las suscripciones exageraría el impacto. Una vía más clara para renovar tampoco concede a Hims una ventaja exclusiva frente a sus rivales.",
  "Comprobar dónde permanece disponible cada tratamiento, cuántas renovaciones se completan y cuánto cuesta mantener la cobertura. Si se reduce el acceso, revisar primero el volumen de pacientes y después el gasto de cumplimiento.",
  "Marco de prescripción y registros","3-6","Motores de crecimiento","8-1"],
 ["Qué ocurre cuando el paciente paga de su bolsillo",
  "El coste que compara un paciente incluye consulta, medicamento y entrega. Si otra plataforma ofrece el mismo fármaco a un precio similar, la comodidad y la continuidad del servicio tienen que justificar la renovación. Una rebaja puede atraer más pedidos a costa de ganar menos por cada uno.",
  "La mezcla de productos también importa. Una receta de marca puede elevar la venta por paciente a la vez que encarece el medicamento. Si crece la facturación y queda menos dinero para pagar la captación y el servicio, hace falta más financiación para sostener la expansión.",
  "Contrastar clientes, ingreso por cliente y beneficio bruto después de marketing. Si los dos primeros suben pero el tercero se estanca, revisar el margen antes de extrapolar el crecimiento. Contrastar por separado los vencimientos y el coste de refinanciarlos.",
  "Estructura de costes","5-3","Deuda y liquidez","5-5"],
 ["Por qué probar el servicio y volver son decisiones distintas",
  "La discreción de una consulta a distancia puede animar a pedir ayuda por primera vez, por ejemplo ante la caída del cabello. Para repetir, el paciente también tiene que confiar en el seguimiento clínico, entender cómo renovar o cancelar y saber qué ocurre con sus datos.",
  "Si una parte mayor de los clientes abandona, captar reemplazos puede mantener estable el total de suscriptores. Ese total ocultaría el aumento de gasto necesario para sostener los ingresos. Además, una relación duradera en una especialidad dice poco sobre las renovaciones en otra.",
  "Buscar renovaciones y bajas por grupo de alta, especialidad y país. Mientras falte ese desglose, comparar el crecimiento con el gasto de captación y evitar atribuir el cambio a una fidelidad que aún no se puede medir.",
  "Ventaja competitiva","4-5","Señales de alerta","11-3"],
 ["Cuándo una mejora del software se convierte en ahorro",
  "Una herramienta que organiza el historial del paciente puede acortar la preparación de la consulta. Si el profesional tiene que verificar cada dato o repetir el trabajo ante errores, el tiempo que se ahorra en una tarea puede reaparecer en la siguiente.",
  "El efecto económico depende del coste completo por paciente atendido. Hay que sumar desarrollo, supervisión clínica, protección de datos y mantenimiento. Si el desarrollo se contabiliza como inversión, el gasto corriente puede parecer menor mientras la salida de caja sigue ahí.",
  "Contrastar gasto tecnológico y de operaciones con pacientes atendidos, inversión en software e incidencias de servicio. Exigir evidencia de productividad y calidad antes de elevar el margen o atribuir una ventaja permanente a la automatización.",
  "Innovación","4-3","Generación de caja","5-4"],
 ["El coste de entregar un tratamiento físico",
  "La consulta es digital, pero cada pedido requiere preparación, embalaje y transporte. Un envío que haya que repetir consume materiales y trabajo adicionales sin que necesariamente entre más dinero. Los requisitos de conservación y la gestión de residuos pueden variar según el producto y el país.",
  "Una red propia podría acortar recorridos, aunque también exige instalaciones y capacidad suficiente para cubrir sus costes fijos. El expediente disponible describe la operación y carece de una medición separada de residuos, reenvíos y gasto ambiental por pedido. No hay base para asignarles un importe.",
  "Buscar coste por envío, incidencias, mermas e inversión obligatoria en instalaciones. Si aparece un coste verificable, distinguir el gasto recurrente de la inversión puntual y comprobar antes si ya se recoge en el coste de prestación.",
  "Capacidad de producción","4-2","Reinversión","5-6"],
 ["Qué cambiaría si se restringiera un producto",
  "Conviene separar las condiciones para ofrecer un tratamiento, los contratos de suministro y los procedimientos abiertos. Una restricción efectiva sobre una preparación podría obligar a cambiar de proveedor o de producto. Parte de los pacientes podría aceptar la alternativa y otra parte abandonar por precio o disponibilidad.",
  "Incluso si se mantienen los pedidos, la alternativa podría dejar menos beneficio por receta. El precio que ve el paciente no revela el coste de compra para Hims. Por separado, una reclamación puede originar gastos de defensa sin que exista una sanción firme.",
  "Ante una resolución o un cambio contractual, identificar producto, país, fecha y pacientes expuestos. Revisar ventas y margen por la sustitución. Registrar un eventual pago por separado y comprobar si ya está provisionado para evitar descontarlo dos veces.",
  "Poder de los proveedores","3-13","Condiciones de invalidación","11-4"]
];

function readingNotes(root){
 explanations.forEach(([question,what,why,watch,first,a,second,b],i)=>{
  const section=root.querySelector("#sub-3-"+(i+1));
  if(!section || section.querySelector(".mr-factor"))return;
  const note=document.createElement("aside");
  note.className="mr-factor";
  note.setAttribute("aria-label",question);
  // Only editorial constants are interpolated. The evidence and the original matrix remain in place.
  note.innerHTML='<span class="mr-editorial">Guía de lectura</span><strong>'+question+'</strong><div class="mr-copy"><p>'+what+'</p><p>'+why+'</p></div>'+
   '<p><b>Qué vigilar.</b> '+watch+'</p><div class="mr-related"><a href="#sub-'+a+'">'+a.replace('-', '.')+' · '+first+' ↗</a><a href="#sub-'+b+'">'+b.replace('-', '.')+' · '+second+' ↗</a></div>';
  if(i===5) section.querySelector("h3").after(note);
  else section.append(note);
 });
}

// Keep consecutive prose together. Wide objects and their captions never enter a column.
function prose(root,standalone){
 // A display formula can be embedded between two runs of ordinary prose.
 // Keep its punctuation with it and span both columns for the formula only.
 for(const formula of root.querySelectorAll("p > .latex-equation")){
  const next=formula.nextSibling;
  if(next?.nodeType===Node.TEXT_NODE && /^[.;,]/.test(next.data)){
   formula.append(next.data[0]);
   next.deleteData(0,1);
   formula.classList.add("mr-punctuated");
  }
  if(!formula.parentElement.matches(".note"))formula.parentElement.classList.add("mr-mixed");
 }
 const parents='#cash-94,'+(standalone?'section[id^="sub-"],.calculation-block,.previous94,.decision-body':'.thesis-report-section,.thesis-report-copy,.thesis-source-body,.thesis-report-decision,.calculation-block');
 for(const parent of root.querySelectorAll(parents)){
  let block=null,size=0;
  for(const item of Array.from(parent.children)){
   if(!item.matches('p:not(.note,.thesis-report-muted,.thesis-source-intro,[id])') ||
      item.querySelector(".latex-equation,.equation-steps,.katex-display,table,svg,figure,pre")){
    block=null;
    continue;
   }
   if(!block||size>1600){
    block=document.createElement("div");
    block.className="mr-copy";
    item.before(block);
    size=0;
   }
   block.append(item);
   size+=item.textContent.length;
  }
 }
}

// Standalone HIMS uses its approved chapter ids. New theses already
// contain their own six company-specific PESTEL sections in the article.
export function prepareThesisLayout(root,standalone=false){
 if(!root || root.classList.contains("mr-ready"))return;
 if(standalone)readingNotes(root);
 prose(root,standalone);
 root.classList.add("mr-ready");
}

const normalize=s=>s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase().trim();
export function mountThesisReader(root,standalone=false){
 if(!root || root.classList.contains("mr-ready"))return;
 const chapters=[...root.querySelectorAll(standalone?":scope > section[id]:has(>h2)":".thesis-report-section[id]:has(>h2)")];
 if(!chapters.length)return;
 const side=document.createElement("aside");
 side.className="mr-index";
 side.id="mr-index";
 side.setAttribute("role","navigation");
 side.setAttribute("aria-label","Índice de la tesis");
 side.innerHTML='<div class="mr-head"><strong>Índice</strong><button type="button" class="mr-collapse">Contraer todo</button><button type="button" class="mr-close" aria-label="Ocultar índice">×</button></div>'+
  '<input type="search" aria-label="Buscar epígrafe" placeholder="Buscar epígrafe…" autocomplete="off">'+
  '<div class="mr-list"></div><span class="mr-empty" hidden>Sin coincidencias</span>';
 const toggle=document.createElement("button");
 toggle.className="mr-toggle";
 toggle.type="button";
 toggle.setAttribute("aria-controls",side.id);
 toggle.innerHTML='<span aria-hidden="true">☰</span> Índice';
 const list=side.querySelector(".mr-list"),query=side.querySelector("input"),entries=[],groups=[];
 function link(target,heading,group,parent){
  const a=document.createElement("a");
  a.href="#"+target.id;
  a.textContent=heading.textContent.trim();
  parent.append(a);
  entries.push({target,a,group,text:normalize(a.textContent)});
  return a;
 }
 for(const section of chapters){
  const group=document.createElement("div");
  group.className="mr-group";
  const head=document.createElement("div"),children=document.createElement("div");
  head.className="mr-item";children.className="mr-children";
  const button=document.createElement("button");
  button.type="button";button.textContent="›";
  head.append(button);
  const a=link(section,section.querySelector("h2"),group,head);
  children.id="mr-items-"+section.id;
  button.setAttribute("aria-controls",children.id);
  button.setAttribute("aria-label","Desplegar o contraer "+a.textContent);
  const sub=section.querySelectorAll(standalone?':scope > section[id^="sub-"] > h3':"h3");
  for(const [i,h] of [...sub].entries()){
   const target=standalone?h.parentElement:h;
   if(!target.id)target.id=section.id+"-part-"+(i+1);
   link(target,h,group,children);
  }
  button.disabled=!sub.length;
  group.append(head,children);list.append(group);
  group.open=value=>{children.hidden=!value;button.setAttribute("aria-expanded",String(value))};
  group.open(false);
  button.onclick=()=>group.open(children.hidden);
  groups.push(group);
 }
 const small=matchMedia("(max-width: 1039px)");
 function show(open){
  root.classList.toggle("mr-open",open);
  side.hidden=!open;
  toggle.setAttribute("aria-expanded",String(open));
  if(open&&small.matches)query.focus({preventScroll:true});
  if(!open&&side.contains(document.activeElement))toggle.focus({preventScroll:true});
 }
 function reset(){show(!small.matches)}
 const ctrl=new AbortController(),on=(target,event,fn)=>target.addEventListener(event,fn,{signal:ctrl.signal,passive:true});
 let current,frame=0;
 const boundary=()=>parseFloat(getComputedStyle(entries[0].target).scrollMarginTop)||0;
 function track(){
  frame=0;
  const top=boundary()+14;
  let next=entries[0];
  for(const row of entries){
   if(row.target.getBoundingClientRect().top>top)break;
   next=row;
  }
  // Several headings can share the last possible scroll position. Honor
  // a direct link to any of them even when the viewport cannot move again.
  if(Math.ceil(scrollY+innerHeight)>=document.documentElement.scrollHeight-1){
   const linked=entries.find(row=>"#"+row.target.id===location.hash);
   const y=linked?.target.getBoundingClientRect().top;
   if(y>=0&&y<innerHeight)next=linked;
  }
  if(next===current)return;
  current?.a.removeAttribute("aria-current");
  current=next;
  current.a.setAttribute("aria-current","location");
  if(query.value)return;
  current.group.open(true);
  if(!side.hidden && !list.matches(":hover") && !list.contains(document.activeElement)){
   const r=current.a.getBoundingClientRect(),box=list.getBoundingClientRect();
   if(r.top<box.top||r.bottom>box.bottom)list.scrollTop+=r.top-box.top-box.height*.3;
  }
 }
 function schedule(){if(!frame)frame=requestAnimationFrame(track)}
 function reveal(){
  const target=entries.find(x=>"#"+x.target.id===location.hash);
  if(target)target.target.scrollIntoView({block:"start"});
  schedule();
 }
 query.oninput=()=>{
  const text=normalize(query.value);
  for(const {a,text:label} of entries)a.hidden=!!text&&!label.includes(text);
  for(const group of groups){
   const head=group.querySelector(".mr-item a");
   const matched=!head.hidden;
   group.hidden=!matched&&!group.querySelector(".mr-children a:not([hidden])");
   head.hidden=false;
   if(matched)for(const child of group.querySelectorAll(".mr-children a"))child.hidden=false;
   group.open(text?!group.hidden:group===current?.group);
  }
 };
 query.onkeydown=e=>{
  if(e.key==="Enter"&&query.value){
   const hit=entries.find(x=>x.text.includes(normalize(query.value)));
   if(hit){e.preventDefault();hit.a.click()}
  }
 };
 side.querySelector(".mr-collapse").onclick=()=>{
  query.value="";query.oninput();
  groups.forEach(g=>g.open(false));
 };
 side.querySelector(".mr-close").onclick=()=>show(false);
 toggle.onclick=()=>{show(side.hidden);if(!side.hidden)query.focus({preventScroll:true})};
 side.onclick=e=>{
  const a=e.target.closest("a");
  if(!a)return;
  if(small.matches)show(false);
  if(query.value){query.value="";query.oninput()}
  const target=entries.find(x=>x.a===a);
  target?.group.open(true);
  schedule();
  if(target){target.target.tabIndex=-1;target.target.focus({preventScroll:true})}
 };
 on(document,"keydown",e=>{if(e.key==="Escape"&&!side.hidden){show(false);toggle.focus({preventScroll:true})}});
 on(document,"click",e=>{if(small.matches&&!side.hidden&&!side.contains(e.target)&&!toggle.contains(e.target))show(false)});
 on(small,"change",reset);
 on(window,"scroll",schedule);
 on(window,"resize",schedule);
 on(window,"hashchange",schedule);
 prepareThesisLayout(root,standalone);
 root.append(toggle,side);
 reset();
 requestAnimationFrame(reveal);
 return ()=>{ctrl.abort();cancelAnimationFrame(frame);toggle.remove();side.remove();root.classList.remove("mr-open","mr-ready")};
}

if(typeof document!=="undefined"){
 const standalone=!!document.body?.querySelector(":scope > header.review-cover");
 if(document.documentElement.hasAttribute("data-midas-print")){
  prepareThesisLayout(standalone?document.body:document.querySelector("article.thesis-report"),standalone);
 }else if(standalone)mountThesisReader(document.body,true);
}
