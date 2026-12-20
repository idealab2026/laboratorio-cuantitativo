// Public navigation for the sealed META edition. Keep private copies out of the web archive.
import {escape, webArchive} from "./hims_sources.mjs";

const groups={
 R:"earnings",C:"transcript",IR:"presentation",DIV:"earnings",
 F:"contract",F1:"contract",F2:"contract",U:"contract",U0:"contract",E:"contract",
 P26:"filing",L:"filing",J0:"filing",J:"filing",D:"filing",P:"filing","META-f":"filing",
 G:"peer",A:"peer","GOOG-f":"peer","SNAP-f":"peer","PINS-f":"peer",SAG:"peer",GREV:"peer",NYAM:"peer",
 M:"market",H:"market",T:"market",FX:"market",NASDAQ10:"market",MS:"market",SA:"market",SAM:"market",
 W:"other",CL112:"other",NYU:"other",GRO:"other",CR:"other",SEC19:"other",FTC20:"other"
};
const sec="https://www.sec.gov/Archives/edgar/data/1326801/";
const cdn="https://s21.q4cdn.com/399680738/files/";
const quarter=(year,q)=>"FY"+year+" Q"+q;
const release="META_FY2026_Q3_EARNINGS_RELEASE_ISSUER.pdf";

// Official investor relations paths from the verified 2023 Q1 to 2026 Q2 transcript inventory.
function transcript(year,q,follow){
 const period=year+"/q"+q+"/";
 const path=period==="2023/q3/"?"doc_earnings/"+period+"transcript/":
  "doc_financials/"+period+(period==="2025/q1/"?"Transcripts/":"");
 const suffix=period==="2025/q1/"&&!follow?"-1":"";
 return cdn+path+"META-Q"+q+"-"+year+(follow?"-Follow-Up":"-Earnings")+"-Call-Transcript"+suffix+".pdf";
}

function format(url){
 if(url.searchParams.get("format")==="csvdata")return "CSV";
 if(url.hostname==="api.nasdaq.com"||url.pathname.startsWith("/api/"))return "JSON";
 return url.pathname.match(/\.(txt|pdf|json|xml)$/i)?.[1].toUpperCase()||"HTML";
}

export function metaWebArchive(rows,files){
 const records=new Map(),origins=new Map(),titles=new Set();
 function add(id,group,display,href,alias=""){
  const url=new URL(href);
  if(!group||records.has(id)||url.protocol!=="https:"||url.username||url.password||url.port||
     /(^|\.)google\.com$/.test(url.hostname))throw Error("Fuente no válida de META: "+id);
  const known=origins.get(href);
  if(known){
   // The long series cites the same annual filings again under their FY codes.
   if(group!=="annual"||known.group!==group||!/^FY202[0-5]$/.test(id)||!known.display.startsWith(id+" "))
    throw Error("Fuente duplicada de META: "+id);
   known.title+=" · "+id;
   return;
  }
  const stamp=display.match(/^FY(\d{4}) Q([1-4])/);
  const terms=stamp?" · "+stamp[1]+"T"+stamp[2]+" · "+stamp[2]+"T"+stamp[1]+" · T"+stamp[2]+" "+stamp[1]:"";
  const record={id,group,display,href,kind:format(url),title:(alias||display)+" · "+id+terms};
  origins.set(href,record);
  records.set(id,record);
  if(alias)titles.add(alias);
 }
 const labels={
  R:"FY2026 Q3 · Comunicado de resultados · Anexo 99.1 del 8-K",
  C:"FY2026 Q3 · Llamada de resultados",IR:"FY2026 Q3 · Presentación de resultados",
  CL112:"IDC · Club 112 · Gestión de cartera y actualización de empresas · Acceso restringido",
  "META-f":"Meta · Estados financieros en XBRL · SEC",P:"SEC · Guía de datos financieros en XBRL",
  G:"Alphabet · 10-Q · FY2026 Q3",A:"Amazon · 10-Q · FY2026 Q3"
 };
 const aliases={C:"META_FY2026_Q3_EARNINGS_CALL_TRANSCRIPT_ISSUER.pdf",IR:"META_FY2026_Q3_EARNINGS_PRESENTATION_ISSUER.pdf",
  P26:"META_FY2026_DEF14A_000162828026025532_SEC.html"};
 for(const {id,title,form,date,href} of rows){
  if(form==="10-K"||form==="10-Q"){
   const annual=form==="10-K";
   const period={Q:"2026-09-30",K:"2025-12-31"}[id]||title.match(/\d{4}-\d\d-\d\d/)?.[0]||id.slice(2)+"-12-31";
   const year=period.slice(0,4),q=Number(period.slice(5,7))/3;
   const stamp=period.replaceAll("-","");
   const legacy="fb-"+stamp.slice(4)+year+(annual?"x10k":"x10q")+".htm";
   if(!href.startsWith(sec)||!(href.endsWith(stamp+".htm")||href.endsWith(legacy))||
      !Number.isInteger(q)||annual!==(q===4))throw Error("Periodo de META: "+id);
   const name=(annual?"FY"+year:quarter(year,q))+" "+form;
   const alias=annual&&["2021","2022"].includes(year)?"META_FY"+year+"_10K_"+href.split("/").at(-2)+"_SEC.html":name+" periodo-"+period;
   add(id,annual?"annual":"quarterly",name+" · "+period,href,alias);
  }else if(/^R\d{4}$/.test(id)){
   const month=Number(date.slice(5,7)),q=Math.ceil(month/3)-1;
   const fy=Number(date.slice(0,4))-(q?0:1);
   if(!href.startsWith(sec)||!href.endsWith(".txt")||form!=="8-K")throw Error(id);
   add(id,"txt",quarter(fy,q||4)+" · 8-K · "+date,href);
  }else{
   const group=id.endsWith("-h")?"market":groups[id];
   add(id,group,labels[id]||[title,form,date].join(" · "),href,aliases[id]);
  }
 }
 for(let y=2023;y<=2026;y++)for(let q=1;q<=(y===2026?2:4);q++)for(const follow of [false,true]){
  const label=quarter(y,q);
  add((follow?"S":"C")+y+"T"+q,"transcript",label+(follow?" · Llamada de seguimiento":" · Llamada de resultados"),
      transcript(y,q,follow),label+(follow?" FOLLOW UP":" EARNINGS")+" CALL TRANSCRIPT");
 }
 add("PDF","earnings","FY2026 Q3 · Comunicado de resultados de Meta",cdn+"content_files/Meta-09-30-2026-Exhibit-99-1_FINAL.pdf",release);
 add("TXT","txt","FY2026 Q3 · 10-Q · 2026-10-22",sec+"000162828026066773/0001628280-26-066773.txt");
 for(const file of files)if(!titles.has(file.title))throw Error("Documento de META sin original: "+file.title);
 const link=(key,label)=>{
  const item=records.get(key);
  if(!item)throw Error("Falta la fuente de META "+key);
  return '<a target="_blank" rel="noopener noreferrer" href="'+escape(item.href)+'">'+escape(label||item.display)+'</a>';
 };
 const block=(name,links)=>'<p><strong>'+name+'</strong>'+links.join(' · ')+'</p>';
 const list=[...records.values()].sort((a,b)=>(b.display.match(/^FY\d{4}( Q\d)?/)?.[0]||"").localeCompare(a.display.match(/^FY\d{4}( Q\d)?/)?.[0]||""));
 const sources='<details><summary>Previsiones, operaciones, informes y cotizaciones</summary>'+
  block("Resultados y previsiones",[link("C"),link("IR"),link("PDF"),link("SA"),link("MS")])+
  block("Financiación y operaciones",["F","F1","F2","U","E","U0","DIV"].map(k=>link(k)))+
  block("9.4 · Informes originales de la SEC",[link("Q"),...list.filter(r=>r.group==="annual").map(r=>link(r.id,r.display.split(" · ")[0]))])+
  block("Series y cotizaciones",["META-f","H","NASDAQ10","M","SAM","T","FX","NYAM"].map(k=>link(k)))+
  '<p><a href="#e9.4">Ir al análisis de múltiplos</a> · <a href="#e10.4">Modelo y cálculos</a> · <a href="#e12.1.6">Índice completo de fuentes</a></p></details>';
 const archive=webArchive("META",list,sources,"#e9.4");
 if(archive.split("<li>").length-1!==list.length)throw Error("Clasificación incompleta de META");
 return '<style>@media screen{#report-documents.thesis-report-documents{padding:0;border:0;background:white}#report-documents .hs a{margin-right:0}#report-documents .hs input{box-sizing:border-box}}</style>'+archive;
}
