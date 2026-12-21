// One HIMS reader and one expanded print section, generated from the same index.
import {readFileSync} from "node:fs";
import {webArchive,escape as esc} from "./hims_sources.mjs";
const {ticker,records,groups,sources,permissions,count,extra,additional}=JSON.parse(readFileSync(0,"utf8"));
const families=Object.entries(groups);
const items=records.map(r=>({...r, display:r.label+" · "+r.ids.join(" / "),
  title:[r.label,...r.ids,...r.titles].join(" · ")}));
const link=r=>'<a href="'+esc(r.href)+'" target="_blank" rel="noopener noreferrer">'+esc(r.display)+' · '+r.kind+'</a>';
const lead=Object.entries(sources).map(([name,ids])=>'<p><strong>'+esc(name)+'</strong>'+
  ids.map(id=>link(items.find(r=>r.ids.includes(id)))).join(' · ')+'</p>').join("");
const info='<p>'+esc(permissions)+'</p><p>'+count+' referencias del índice corresponden a '+(items.length-extra)+
 ' documentos distintos. Los códigos de un mismo enlace identifican el mismo original.</p>'+(extra?'<p>Fuentes complementarias del análisis · '+additional.map(esc).join(', ')+'</p>':'');
const style=`<style id="midas-archive-style">
@media screen {
 #report-documents.thesis-report-documents{padding:0;background:#fff;border:0}
 #report-documents .hs a{margin-right:0;overflow-wrap:anywhere}
 #report-documents .hs input{box-sizing:border-box;font-size:16px}
 #report-documents>summary{padding:1em;color:#173c60;background:#eef4f8;cursor:pointer;font-weight:650}
 #report-documents .hs li a{line-height:1.55;text-align:left}
 #report-documents .hs p{text-align:left}
 #source-end{display:none!important}
}
@media print {
 #report-documents{display:none!important}
 #source-end{display:block!important;break-before:page;font:10pt/1.35 Arial,sans-serif;color:#142d46}
 #source-end .archive-title{font:700 13pt/1.3 Georgia,serif;color:#143f61;margin:12pt 0 5pt;break-after:avoid}
 #source-end .archive-small{break-inside:avoid}
 #source-end .archive-links{columns:2;column-gap:6mm}
 #source-end .archive-links>div{break-inside:avoid;border-bottom:.4pt solid #d5e0ea;padding:4.5pt 0}
 #source-end a{display:inline;padding:0;margin:0;background:none;color:#154f75;text-decoration:none}
 #source-end p{font:10pt/1.35 Arial,sans-serif;margin:4pt 0;text-align:left}
 #source-end strong{display:inline;font:700 10pt/1.4 Arial,sans-serif;margin:0}
 #source-end strong:after{content:" · "}
}
</style>`;
const section='<details class="archive-valuation"><summary>Previsiones, operaciones, informes y cotizaciones</summary>'+lead+'</details>';
const web=style+webArchive(ticker,items,info+section,"#sub-9-4",families);
const title=name=>'<div class="archive-title">'+esc(name)+'</div>';
const print='<div id="source-end"><h2>Archivo documental y fuentes</h2>'+info+title("1. Fuentes de la valoración")+
 lead+title("2. Archivo por tipo de documento")+families.map(([key,name])=>{
   const rows=items.filter(r=>r.group===key);
   return '<div class="'+(rows.length<9?'archive-small':'archive-group')+'">'+title(name+" · "+rows.length)+'<div class="archive-links">'+rows.map(r=>'<div>'+link(r)+'</div>').join("")+'</div></div>';
 }).join("")+'</div>';
process.stdout.write(JSON.stringify({web,print}));
