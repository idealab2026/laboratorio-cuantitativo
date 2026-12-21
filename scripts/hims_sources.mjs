// Public HIMS navigation. The dated evidence catalogue and the reviewed print edition stay immutable.
import {readFileSync} from "node:fs";
import {archive94} from "../src/thesis-cash.mjs";

const originals=JSON.parse(readFileSync(new URL("./hims_originals.json",import.meta.url),"utf8"));
const hosts=new Set(["s27.q4cdn.com","www.sec.gov","investors.hims.com","www.nasdaq.com",
 "www.nyse.com","www.ftc.gov","www.fda.gov","www.govinfo.gov"]);
const categories=[
 ["transcript","Transcripciones"],["presentation","Presentaciones"],["earnings","Resultados y cartas"],
 ["quarterly","Informes trimestrales"],["annual","Informes anuales"],["contract","Contratos y anexos"],
 ["peer","Empresas comparables"],["market","Mercado y cotización"],
 ["filing","Otros formularios de la SEC"],["txt","Envíos completos a la SEC"],
 ["other","Noticias, regulación y otros documentos"]
];
export const escape=s=>s.replaceAll("&","&amp;").replaceAll('"',"&quot;").replaceAll("<","&lt;").replaceAll(">","&gt;");

export function himsDestinations(files,urls=originals){
 // Resolve by document identity, never by position, folder or the ID of an obsolete Drive copy.
 const seen=new Set(), links=new Set();
 const records=files.map(({title,type,format,txt_drive_id})=>{
  const href=Object.hasOwn(urls,title)?urls[title]:null;
  if(!href||seen.has(title))throw Error("Falta el original de HIMS o está duplicado: "+title);
  const u=new URL(href);
  if(u.protocol!=="https:"||!hosts.has(u.hostname)||u.username||u.password||u.port||links.has(u.href))
   throw Error("Destino de HIMS no autorizado o duplicado: "+title);
  const accession=title.match(/\b\d{10}-\d{2}-\d{6}\b/)?.[0];
  const base=accession && "https://www.sec.gov/Archives/edgar/data/1773751/"+accession.replaceAll("-","")+"/";
  if(base&&!href.startsWith(base))throw Error("El número SEC no coincide: "+title);
  const kind=/\.pdf$/i.test(u.pathname)?"PDF":/\.txt$/i.test(u.pathname)?"TXT":format==="json"?"Web":"HTML";
  if((format==="txt"&&kind!=="TXT")||(type==="transcript"&&(kind!=="PDF"||!href.startsWith("https://s27.q4cdn.com/787306631/"))))
   throw Error("Formato de HIMS incorrecto: "+title);
  const group=format==="txt"?"txt":type==="other"&&accession?"filing":type;
  if(!categories.some(([k])=>k===group))throw Error("Categoría de HIMS desconocida: "+title);
  if(txt_drive_id&&!base)throw Error("Envío sin número SEC: "+title);
  seen.add(title);
  links.add(u.href);
  return {title,href,kind,group,submission:txt_drive_id?base+accession+".txt":null};
 });
 if(seen.size!==Object.keys(urls).length)throw Error("Revisar el catálogo de originales de HIMS");
 return records;
}

function entry({title,href,kind,submission,display}){
 const label=display??title.replace(/ \(PDF (?:de lectura derivado|original)[^)]*\)$/,"")
  .replace(" FULL SUBMISSION","").replace(" EARNINGS CALL TRANSCRIPT"," · Llamada de resultados")
  .replace(" EARNINGS PRESENTATION"," · Presentación de resultados")
  .replace(" SHAREHOLDER LETTER"," · Carta a los accionistas").replace(" EARNINGS RELEASE"," · Resultados");
 const attr=' target="_blank" rel="noopener noreferrer"';
 const extra=submission?' <a href="'+escape(submission)+'"'+attr+'>Envío completo · TXT</a>':'';
 return '<li><a href="'+escape(href)+'" title="'+escape(title)+'"'+attr+'><span>'+kind+
  '</span> '+escape(label)+'</a>'+extra+'</li>';
}

// Inline in the standalone web edition only. The native controls and links work even without search.
const styles=`<style>@media screen {
 #report-documents .hs{font:15px/1.53 system-ui,sans-serif;color:#193954;min-width:0;padding:1.15em clamp(10px,2vw,24px);border:1px solid #d5e0ea;border-top:0}
 #report-documents .hs h3{margin:0 0 .4em;font:bold 1.24em/1.3 Georgia,serif;color:#112f50}
 #report-documents .hs p{margin:.5em 0 .9em;max-width:none;line-height:1.55}
 #report-documents .hs summary{cursor:pointer;line-height:1.4;padding:.7em .8em;color:#173c60;font-weight:650;overflow-wrap:anywhere}
 #report-documents .hs summary:hover,#report-documents .hs details[open]>summary{background:#edf4fa}
 #report-documents .hs :focus-visible{outline:2px solid #246da1;outline-offset:2px}
 #report-documents .hs details{margin:.48em 0;border:1px solid #d6e0e9;border-radius:4px;min-width:0}
 #report-documents .hs details>p{margin:.8em 1em}
 #report-documents .hs details strong{display:block;color:#112f50}
 #report-documents .hs details br{display:none}
 #report-documents .hs small{font:600 .85em system-ui;color:#42617b;margin-left:.45em}
 #report-documents .hs ul{padding:0 1em;list-style:none;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,310px),1fr));gap:0 1.5em;margin:.4em 0 1em}
 #report-documents .hs li{padding:.45em 0;margin:0;border-bottom:1px solid #e8eef5;min-width:0}
 #report-documents .hs li a{display:block;text-decoration:none;font-size:.95em}
 #report-documents .hs li a:hover{text-decoration:underline}
 #report-documents .hs li span{display:inline-block;font:650 .78em/1.6 system-ui;border-radius:3px;padding:.05em .4em;background:#e8f0f7;color:#173c60;margin-right:.2em}
 #report-documents .hs input{width:min(100%,28em);padding:.6em;border:1px solid #829bad;font:inherit;color:inherit;background:white;border-radius:4px}
 #report-documents .hs output{display:inline-block;font-size:.9em;margin:.35em .6em}
 #report-documents .hs [hidden]{display:none}
 #report-documents .hs a{text-underline-offset:.14em}
 #report-documents .hs details,#report-documents{scroll-margin-top:3.5em}
}</style>`;

// Kept self-contained because the published article also works outside the application shell.
function enhance(){
 const root=document.getElementById("report-documents");
 const input=root.querySelector("input");
 const groups=[...root.querySelectorAll("details[data-source-type]")];
 const normalize=s=>s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
 const index=groups.map(group=>({group,items:[...group.querySelectorAll("li")].map(li=>({
  li,text:normalize([group.querySelector("summary").firstChild.textContent,li.textContent,li.querySelector("a").title].join(" "))
 }))}));
 let prior;
 input.hidden=false;
 input.addEventListener("input",()=>{
  const words=normalize(input.value).split(/\s+/).filter(Boolean);
  if(words.length&&!prior)prior=new Set(groups.filter(g=>g.open));
  let total=0;
  for(const {group,items} of index){
   let count=0;
   for(const {li,text} of items){
    li.hidden=!words.every(word=>text.includes(word));
    if(!li.hidden)count++;
   }
   total+=count;
   group.hidden=count===0;
   group.querySelector("small").textContent=count;
   if(words.length)group.open=count>0;
   else if(prior)group.open=prior.has(group);
  }
  if(!words.length)prior=null;
  root.querySelector("output").textContent=words.length?(total?total+(total===1?" resultado":" resultados"):"Sin resultados"):"";
 });
 function reveal(){
  const target=document.getElementById(location.hash.slice(1));
  if(!target||!root.contains(target))return;
  root.open=true;
  if(target.matches("details"))target.open=true;
  requestAnimationFrame(()=>target.scrollIntoView({block:"start"}));
 }
 document.querySelector('header a[href="#report-documents"]')?.addEventListener("click",()=>{root.open=true});
 window.addEventListener("hashchange",reveal);
 reveal();
}

export function himsWebArchive(files){
 const records=himsDestinations(files);
 const sources=archive94("HIMS",'<details><summary>Previsiones, operaciones, informes y cotizaciones</summary></details>');
 const latest=records.filter(r=>r.group==="transcript").sort((a,b)=>a.title.localeCompare(b.title)).at(-1);
 if(!latest||!sources.includes('href="'+escape(latest.href)+'"'))throw Error("La última llamada de HIMS difiere entre valoración y archivo");
 return webArchive("HIMS",records,sources,"#cash-94");
}

// Keep the standalone readers on the same controls, order and search implementation.
export function webArchive(ticker,records,sources,valuation,sections=null){
 // The 9.4.6 chapter index reserves h3 for numbered thesis sections.
 const navOnly=sections!==null||ticker==="MSFT"||ticker==="META";
 const heading=text=>navOnly?'<div role="heading" aria-level="3">'+text+'</div>':'<h3>'+text+'</h3>';
 const skin=navOnly?styles.replace(".hs h3{",'.hs [role="heading"]{'):styles;
 const groups=(sections??categories).map(([key,label])=>{
  const rows=records.filter(row=>row.group===key);
  if(!rows.length)return "";
  return '<details data-source-type="'+key+'" id="'+ticker.toLowerCase()+'-'+key+'"><summary>'+escape(label)+
   ' <small>'+rows.length+'</small></summary><ul>'+rows.map(entry).join("")+'</ul></details>';
 }).join("");
 return skin+'<details class="thesis-report-documents" id="report-documents"><summary>Documentación oficial <small>'+
  records.length+' registros</small></summary><div class="hs">'+heading("1. Fuentes de la valoración")+
  '<p>Consulta los documentos que sustentan las hipótesis y los cálculos del apartado 9.4. Para consultar el índice de evidencia, ve al <a href="#sub-12-1">apartado 12.1</a>.</p>'+
  sources+'</div><div class="hs">'+heading("2. Archivo por tipo de documento")+
  '<p>Busca un trimestre, una empresa o un formulario. Los documentos citados arriba también pueden aparecer aquí. Cada enlace indica el formato que abre.</p>'+
  '<p>Los enlaces web de cotizaciones y noticias muestran datos actualizados. Para las cifras en la fecha del análisis, consulta el <a href="'+valuation+'">apartado 9.4</a>.</p>'+
  '<input hidden type="search" aria-label="Buscar en el archivo de '+ticker+'" placeholder="Buscar por título, año o trimestre…">'+
  '<output aria-live="polite"></output>'+groups+'</div></details><script>('+enhance.toString()+')()</script>';
}
