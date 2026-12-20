// Public navigation only. Index 12.1.6 and the original catalogue remain immutable.
import {escape, webArchive} from "./hims_sources.mjs";

const groups={
 SEC:"filing",SEG:"contract",IR:"earnings",PROXY:"filing",DEUDA:"filing",BONOS:"filing",CONSEJO:"filing",JUNTA:"filing",
 GOOGL:"peer",AMZN:"peer",AWS:"peer",GOOGLE:"peer",NUBE:"other",FCPA:"other",UE:"other",
 PMSFT:"market",PSPY:"market",PIGV:"market",PGOOGL:"market",PAMZN:"market",YF:"market",TESORO:"market",NYU:"peer"
};
const cdn="https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/";
const sec="https://www.sec.gov/Archives/edgar/data/789019/";
const extras=[
 ["slides","presentation","FY2027 Q1 · Presentación de resultados",cdn+"SlidesFY27q1.pptx"],
 ["outlook","presentation","FY2027 Q2 · Previsiones de la dirección",cdn+"OutlookFY27Q2.pptx"],
 ["slides26","presentation","FY2026 Q4 · Presentación de resultados",cdn+"SlidesFY26Q4.pptx","FY2026 Q4 Earnings Slides"],
 ["outlook26","presentation","FY2027 Q1 · Previsiones de la dirección",cdn+"OutlookFY27Q1.pptx","FY2027 Q1 Outlook"],
 ["press26","earnings","FY2026 Q4 · Comunicado de resultados",cdn+"PressReleaseFY26Q4.docx","FY2026 Q4 Press Release"],
 ["metrics26","earnings","FY2026 Q4 · Indicadores operativos","https://www.microsoft.com/en-us/investor/earnings/fy-2026-q4/metrics","FY2026 Q4 Metrics"],
 ["accounts26","earnings","FY2026 Q4 · Estados financieros",cdn+"FinancialStatementFY26Q4.xlsx","FY2026 Q4 Financial Statements"],
 ["word26","annual","FY2026 · 10-K de Microsoft",cdn+"MSFT_FY26Q4_10K.docx","FY2026 10-K"],
 ["call26","transcript","FY2026 Q4 · Llamada de resultados",cdn+"TranscriptFY26Q4.docx","FY2026 Q4 Earnings Call Transcript"],
 ["txt10q","txt","FY2027 Q1 · 10-Q · 0001193125-26-436133",sec+"000119312526436133/0001193125-26-436133.txt"],
 ["txt8k","txt","FY2027 Q1 · 8-K · 0001193125-26-436122",sec+"000119312526436122/0001193125-26-436122.txt"]
];

export function microsoftWebArchive(rows,files){
 const records=new Map(),origins=new Set(),titles=new Set();
 function add(id,group,display,href,alias=""){
  const url=new URL(href);
  if(!group||records.has(id)||origins.has(href)||url.protocol!=="https:"||url.username||url.password||url.port||
     /(^|\.)google\.com$/.test(url.hostname))throw Error("Fuente no válida de MSFT: "+id);
  const kind=url.pathname.match(/\.(txt|pdf|xlsx|docx|pptx|json)$/i)?.[1].toUpperCase()||"HTML";
  const quarter=display.match(/FY(\d{4}) Q([1-4])/);
  const terms=quarter?" · "+quarter[1]+"T"+quarter[2]+" · "+quarter[2]+"T"+quarter[1]:"";
  records.set(id,{group,display,href,kind,title:(alias||display)+" · "+id+terms});
  origins.add(href);
  if(alias)titles.add(alias);
 }
 for(const {id,title,form,date,href} of rows){
  const period=id.match(/^(C?)(\d{4})T([1-4])$/);
  if(period){
   const [,call,y,q]=period;
   if(call){
    if(!href.endsWith("/fy-"+y+"/earnings-fy-"+y+"-q"+q))throw Error(id);
    add(id,"transcript","FY"+y+" Q"+q+" · Llamada de resultados",href,"FY"+y+" Q"+q+" EARNINGS CALL TRANSCRIPT");
   }else{
    const annual=q==="4",stamp=href.match(/(\d{4})(\d\d)(\d\d)\.htm$/);
    if(!href.startsWith(sec)||!stamp||form!==(annual?"10-K":"10-Q"))throw Error(id);
    const label="FY"+y+(annual?"":" Q"+q)+" "+form;
    const alias=label+" periodo-"+stamp.slice(1).join("-");
    add(id,annual?"annual":"quarterly",label+" · "+date,href,alias);
    if(annual)titles.add("MSFT_FY"+y+"_10K_"+href.split("/").at(-2)+"_SEC.html");
   }
  }else{
   const label=id==="IR"?"FY2027 Q1 · Comunicado y resultados":title+" · "+form+" · "+date;
   add(id,groups[id],label,href,id==="PROXY"?"MSFT_FY2026_DEF14A_"+href.split("/").at(-2)+"_SEC.html":"");
  }
 }
 for(const row of extras)add(...row);
 for(const file of files)if(!titles.has(file.title))throw Error("Documento de MSFT sin original: "+file.title);
 const link=(key,label)=>{
  const item=records.get(key);
  if(!item)throw Error("Falta la fuente de MSFT "+key);
  return '<a target="_blank" rel="noopener noreferrer" href="'+escape(item.href)+'">'+escape(label||item.display)+'</a>';
 };
 const block=(name,links)=>'<p><strong>'+name+'</strong>'+links.join(' · ')+'</p>';
 const reportIDs=rows.filter(r=>/^\d{4}T[1-4]$/.test(r.id)).reverse();
 const sources='<details><summary>Previsiones, operaciones, informes y cotizaciones</summary>'+
  block("Previsiones y operaciones",[link("C2027T1"),link("outlook"),link("slides"),link("IR"),link("SEG"),link("DEUDA"),link("BONOS")])+
  block("9.4 · Informes originales de la SEC",reportIDs.map(r=>link(r.id,r.id)))+
  block("Series y cotizaciones",["SEC","PMSFT","YF","TESORO","PGOOGL","PAMZN"].map(k=>link(k)))+
  '<p><a href="#e9.4">Ir al análisis de múltiplos</a> · <a href="#e10.4">Modelo y cálculos</a> · <a href="#e12.1.6">Índice completo de fuentes</a></p></details>';
 const list=[...records.values()].sort((a,b)=>(b.display.match(/^FY\d{4}( Q\d)?/)?.[0]||"").localeCompare(a.display.match(/^FY\d{4}( Q\d)?/)?.[0]||""));
 const archive=webArchive("MSFT",list,sources,"#e9.4");
 if(archive.split("<li>").length-1!==list.length)throw Error("Clasificación incompleta de MSFT");
 return '<style>@media screen{#report-documents.thesis-report-documents{padding:0;border:0;background:white}#report-documents .hs a{margin-right:0}#report-documents .hs input{box-sizing:border-box}}</style>'+archive;
}
