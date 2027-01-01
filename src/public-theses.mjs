// Reviewed institutional research preserves historical assumptions and dates.
const esc=x=>String(x??"").replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;").replace(/'/g,"&#39;");
const num=v=>typeof v==="number"&&Number.isFinite(v);
const fmt=v=>v===null||!num(v)?"N/D":new Intl.NumberFormat("es-ES",{maximumFractionDigits:2,minimumFractionDigits:2}).format(v);
const percent=v=>num(v)?(v>0?"+":"")+fmt(v)+" %":"N/D";
const money=(v,r)=>num(v)?fmt(v)+(r.currency?" "+esc(r.currency):""):"N/D";
const date=v=>typeof v==="string"&&(/^\d{4}-\d{2}-\d{2}$/.test(v)||v==="");
const TITLES=["ticker","company","theme","lastReview","studyDate","market","currency","priceDate","earningsRecord","thesisStatus","valuationStatus","summary","drivers","risks"];
const AMOUNTS=["recordedPrice","referencePrice","bearCagr","baseCagr","bullCagr","bearTarget","baseTarget","bullTarget","priceFor15"];
const OPTIONAL_FIELDS=new Set(["editorial","referenceDate","targetDate","targetBasis","valuationPresentation","businessActivity","classification","briefComment","nextEarningsDate","nextEarningsStatus","nextEarningsReviewedDate","nextEarningsSource","priceReviewedDate","currentClose","currentCloseDate","currentCloseCurrency","currentCloseSource","extraordinaryCagr","extraordinaryTarget","extraordinaryNote","extraordinaryStatus","reviewedHimsEdition"]);
const PRIVATE=/(?:https?:\/\/|[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}|github_pat_|ghp_|refresh_token|private_key|iban)/i;
const EDITORIAL_TEXT=["opening","business","financial","valuation","monitoring","conclusion"];
const EDITORIAL_LISTS=["drivers","risks"];
function verifyEditorial(entry){
 const isText=value=>typeof value==="string"&&value.trim()&&value.length<=1800&&!PRIVATE.test(value);
 if(!entry||Object.keys(entry).sort().join("|")!==[...EDITORIAL_TEXT,...EDITORIAL_LISTS].sort().join("|")||
    !EDITORIAL_TEXT.every(key=>isText(entry[key]))||
    !EDITORIAL_LISTS.every(key=>Array.isArray(entry[key])&&entry[key].length>=2&&entry[key].length<=5&&entry[key].every(isText)))
  throw Error("Edición de tesis no válida");
}
export function isValuationUnderReview(record){return record?.valuationPresentation==="historical_under_review";}
export function publicValuationLabel(record){
 if(isValuationUnderReview(record))return "Valoración bajo revisión";
 if(!num(record.baseTarget)&&num(record.baseCagr))return "Histórica · solo tasas anuales";
 if(!num(record.baseTarget)&&record.valuationStatus==="COMPLETO")return "Valoración pendiente de reconstruir";
 return record.valuationStatus||record.thesisStatus||"Pendiente";
}
// Existing studies retain their documented five-year convention. An explicitly
// dated target uses elapsed calendar days / 365.25, never an inferred duration.
export function valuationHorizonYears(record){
 if(!record?.targetDate)return 5;
 return (Date.parse(record.targetDate+"T00:00:00Z")-Date.parse(record.referenceDate+"T00:00:00Z"))/(86400000*365.25);
}
const extraordinaryStates=new Map([
 ["not_modelled","Sin estimar"],["pending_review","Sin validar"],["not_applicable","No aplica"]
]);
function verifyExtraordinaryCase(r){
 const has=key=>Object.hasOwn(r,key);
 const price=has("extraordinaryTarget"),rate=has("extraordinaryCagr"),status=has("extraordinaryStatus");
 if(!price&&!rate&&!status&&!has("extraordinaryNote"))return; // Antes de 9.10.1 la ficha era opcional.
 if(!r.extraordinaryNote||price!==rate||(status&&price)||(!status&&!price))
  throw Error("Sensibilidad extraordinaria incompleta o contradictoria");
 if(status){
  if(!extraordinaryStates.has(r.extraordinaryStatus))throw Error("Estado de éxito extraordinario no válido");
  return;
 }
 if(!num(r.extraordinaryTarget)||r.extraordinaryTarget<=0||!num(r.extraordinaryCagr)||r.extraordinaryCagr<=-100||
    !num(r.referencePrice)||r.referencePrice<=0||!r.referenceDate||r.extraordinaryTarget===r.bullTarget)
  throw Error("Sensibilidad extraordinaria no válida");
 // NAUT conserva el horizonte documentado en su informe previo a 9.10.1.
 if(!r.targetDate&&r.ticker!=="NAUT")throw Error("Falta la fecha objetivo de la sensibilidad extraordinaria");
 if(r.targetDate){
  const cagr=100*((r.extraordinaryTarget/r.referencePrice)**(1/valuationHorizonYears(r))-1);
  if(!num(cagr)||Math.abs(cagr-r.extraordinaryCagr)>.005001)throw Error("CAGR extraordinario incompatible con el precio y sus fechas");
 }
}
export function verifyPublicTheses(doc){
 if(!doc||doc.schema!=="midas_public_theses_v1"||
    !["independent_public_research_only","author_approved_public_research_snapshot"].includes(doc.data_class)||
    !date(doc.published_as_of)||!Array.isArray(doc.records)||doc.records.length>1000)
  throw Error("Catálogo publicado ausente o alterado");
 const ids=new Set();
 for(const r of doc.records){
  if(!r||Object.keys(r).filter(key=>!OPTIONAL_FIELDS.has(key)).sort().join("|")!==[...TITLES,...AMOUNTS].sort().join("|")||
     !/^[A-Z0-9]{1,8}(?:\.[A-Z]{1,3})?$/.test(r.ticker||"")||ids.has(r.ticker))
   throw Error("Identidad de tesis no válida");
  ids.add(r.ticker);
  if(Object.hasOwn(r,"reviewedHimsEdition")&&(r.ticker!=="HIMS"||r.reviewedHimsEdition!=="2026-12-12"))
   throw Error("Edición íntegra de HIMS no válida");
  if(Object.hasOwn(r,"valuationPresentation")&&r.valuationPresentation!=="historical_under_review")throw Error("Presentación de valoración inválida");
  if(Object.hasOwn(r,"editorial"))verifyEditorial(r.editorial);
  if(Object.hasOwn(r,"businessActivity")&&(typeof r.businessActivity!=="string"||
     !r.businessActivity.trim()||r.businessActivity.length>500||PRIVATE.test(r.businessActivity)))
   throw Error("Actividad de la empresa no válida");
  for(const key of ["classification","briefComment"]){if(Object.hasOwn(r,key)&&(typeof r[key]!=="string"||!r[key].trim()||r[key].length>220||PRIVATE.test(r[key])))throw Error("Seguimiento no válido");}
  if(Object.hasOwn(r,"nextEarningsDate")&&r.nextEarningsDate!==null&&(!date(r.nextEarningsDate)||!r.nextEarningsDate||!Number.isFinite(Date.parse(r.nextEarningsDate+"T00:00:00Z"))||new Date(r.nextEarningsDate+"T00:00:00Z").toISOString().slice(0,10)!==r.nextEarningsDate))throw Error("Fecha de próximos resultados no válida");
  for(const key of ["priceReviewedDate","nextEarningsReviewedDate"]){if(Object.hasOwn(r,key)&&(!date(r[key])||!r[key]||!Number.isFinite(Date.parse(r[key]+"T00:00:00Z"))||new Date(r[key]+"T00:00:00Z").toISOString().slice(0,10)!==r[key]))throw Error("Fecha de revisión no válida");}
  const closeFields=["currentClose","currentCloseDate","currentCloseCurrency","currentCloseSource"];
  if(closeFields.some(key=>Object.hasOwn(r,key))){
   if(!closeFields.every(key=>Object.hasOwn(r,key))||!num(r.currentClose)||r.currentClose<=0||r.currentClose>1e9||
      !date(r.currentCloseDate)||!r.currentCloseDate||!Number.isFinite(Date.parse(r.currentCloseDate+"T00:00:00Z"))||new Date(r.currentCloseDate+"T00:00:00Z").toISOString().slice(0,10)!==r.currentCloseDate||
      !r.priceReviewedDate||r.currentCloseDate>r.priceReviewedDate||
      !["USD","EUR","GBP","JPY"].includes(r.currentCloseCurrency)||(r.currency&&r.currentCloseCurrency!==r.currency)||
      typeof r.currentCloseSource!=="string"||!r.currentCloseSource.trim()||r.currentCloseSource.length>300||PRIVATE.test(r.currentCloseSource))
    throw Error("Observación de cierre independiente inválida");
  }else if(Object.hasOwn(r,"priceReviewedDate")&&(!r.referenceDate||!num(r.referencePrice)||r.referenceDate>r.priceReviewedDate||!r.currency))throw Error("Cierre revisado sin referencia válida");
  if(Object.hasOwn(r,"nextEarningsStatus")&&(!["confirmed","estimated"].includes(r.nextEarningsStatus)||!r.nextEarningsDate||!r.nextEarningsReviewedDate))throw Error("Estado del próximo resultado no válido");
  for(const key of ["nextEarningsSource","extraordinaryNote"]){if(Object.hasOwn(r,key)&&(typeof r[key]!=="string"||!r[key].trim()||r[key].length>300||PRIVATE.test(r[key])))throw Error("Nota de seguimiento no válida");}
  for(const key of TITLES)
   if(r[key]!==null&&(typeof r[key]!=="string"||r[key].length>1100||PRIVATE.test(r[key])))
    throw Error("Contenido de ficha no autorizado");
  for(const key of ["lastReview","studyDate","priceDate"])
   if(!date(r[key]))throw Error("Fecha de ficha no válida");
  if(r.currency!==null&&!["USD","EUR","GBP","JPY"].includes(r.currency))
   throw Error("Divisa no admitida");
  for(const key of AMOUNTS)
   if(r[key]!==null&&(!num(r[key])||Math.abs(r[key])>1e9))
    throw Error("Cantidad fuera de contrato");
  for(const key of ["recordedPrice","referencePrice","bearTarget","baseTarget","bullTarget","priceFor15"])
   if(r[key]!==null&&r[key]<0)throw Error("Cotización negativa");
  if(Object.hasOwn(r,"referenceDate")&&(!r.referenceDate||!date(r.referenceDate)||!num(r.referencePrice)||!r.currency))
   throw Error("Referencia del estudio sin un precio y fecha válidos");
  if(Object.hasOwn(r,"targetDate")){
   const validDate=value=>typeof value==="string"&&/^\d{4}-\d{2}-\d{2}$/.test(value)&&Number.isFinite(Date.parse(value+"T00:00:00Z"))&&new Date(value+"T00:00:00Z").toISOString().slice(0,10)===value;
   const years=valuationHorizonYears(r);
   if(!validDate(r.targetDate)||!validDate(r.referenceDate)||!num(r.referencePrice)||r.referencePrice<=0||!num(years)||years<=0||years>50)
    throw Error("Horizonte de valoración fechado no válido");
  }
  verifyExtraordinaryCase(r);
  if(Object.hasOwn(r,"targetBasis")&&(r.targetBasis!=="implied_from_cagr"||
     !r.referenceDate||!["bearTarget","baseTarget","bullTarget","bearCagr","baseCagr","bullCagr"].every(key=>num(r[key]))))
   throw Error("Objetivos implícitos sin datos de origen completos");
  if(r.recordedPrice!==null&&(!r.priceDate||!r.currency))
   throw Error("Precio histórico sin fecha o divisa");
 }
 const list=doc.study_list===undefined?[]:doc.study_list;
 if(!Array.isArray(list)||list.length>1000)throw Error("Lista de estudio no válida");
 const seen=new Set();
 for(const item of list){
  if(typeof item?.ticker!=="string"||!/^[A-Z0-9]{1,8}(?:\.[A-Z]{1,3})?$/.test(item.ticker)||seen.has(item.ticker))
   throw Error("Identidad duplicada o no válida en la lista de estudio");
  seen.add(item.ticker);
  // An existing dossier is referenced by ticker only. Candidates carry no valuations or documents.
  if(ids.has(item.ticker)){
   if(Object.keys(item).length!==1)throw Error("Ficha duplicada en la lista de estudio");
  }else if(Object.keys(item).sort().join("|")!=="company|market|ticker"||
    ![item.company,item.market].every(s=>typeof s==="string"&&s.trim()&&s.length<=100&&!PRIVATE.test(s)&&!/[<>@\u0000-\u001f]/.test(s)))
   throw Error("La lista de estudio solo admite identidades");
 }
 return {count:doc.records.length,withCagr:doc.records.filter(r=>r.baseCagr!==null).length,withPrice:doc.records.filter(r=>r.recordedPrice!==null).length};
}

const DOCUMENT_TYPES=[
 ["contract","Contratos y anexos","Anexos contractuales de los informes oficiales"],
 ["quarterly","Trimestrales","10-Q e informes trimestrales equivalentes"],
 ["annual","Anuales","10-K e informes anuales equivalentes"],
 ["half-year","Semestrales","Informes semestrales"],
 ["transcript","Transcripciones","Transcripciones y preguntas y respuestas"],
 ["earnings","Resultados","Comunicados de resultados"],
 ["presentation","Presentaciones","Presentaciones oficiales"],
 ["market","Mercado y cotización","Fuentes oficiales de mercado, cotización y operaciones societarias"],
 ["peer","Comparables","Informes oficiales de otras compañías para comparación"],
 ["other","Otros","Otros documentos oficiales"]
];
const DOCUMENT_TYPE_IDS=new Set(DOCUMENT_TYPES.map(([type])=>type));

export function verifyOfficialThesisDocuments(doc,allowedTickers,types){
 if(doc===undefined)return new Map();
 if(!doc||Object.keys(doc).sort().join("|")!=="as_of|records"||
    !/^\d{4}-\d{2}-\d{2}$/.test(doc.as_of)||!doc.records||
    typeof doc.records!=="object"||Array.isArray(doc.records))
  throw Error("Inventario de documentación oficial no válido");
 if(types!==undefined&&(!types||typeof types!=="object"||Array.isArray(types)))
  throw Error("Clasificación documental no válida");
 const inventory=new Map();
 const classifiedIds=new Set();
 const variantIds=new Set();
 for(const [ticker,files] of Object.entries(doc.records)){
  if(!allowedTickers.has(ticker)||!Array.isArray(files)||files.length>500)
   throw Error("Emisor o inventario documental no autorizado");
  const ids=new Set();
  const classified=files.map(file=>{
   if(!file||Object.keys(file).some(key=>!["title","drive_id","format","pdf_drive_id","txt_drive_id","csv_drive_id","zip_drive_id","pdf_kind"].includes(key))||
      typeof file.title!=="string"||!file.title.trim()||file.title.length>180||
      PRIVATE.test(file.title)||/[@<>\u0000-\u001f]/.test(file.title)||
      typeof file.drive_id!=="string"||!/^[A-Za-z0-9_-]{20,100}$/.test(file.drive_id)||ids.has(file.drive_id))
    throw Error("Documento oficial o enlace de Drive no autorizado");
   if(Object.hasOwn(file,"format")&&!['pdf','html','txt','json','csv','zip'].includes(file.format))throw Error("Formato documental no válido");
   for(const [key,base,format] of [["pdf_drive_id","html","PDF"],["txt_drive_id","html","TXT"],["csv_drive_id","json","CSV"],["zip_drive_id","html","ZIP"]]){
    if(!Object.hasOwn(file,key))continue;
    if(file.format!==base||typeof file[key]!=="string"||!/^[A-Za-z0-9_-]{20,100}$/.test(file[key])||variantIds.has(file[key]))throw Error("Variante "+format+" no válida");
    variantIds.add(file[key]);
   }
   if(Object.hasOwn(file,"pdf_kind")&&(!["extract","ir"].includes(file.pdf_kind)||!file.pdf_drive_id))throw Error("Procedencia PDF no válida");
   ids.add(file.drive_id);
   const type=types===undefined?"other":types[file.drive_id];
   if(!DOCUMENT_TYPE_IDS.has(type))throw Error("Tipo documental no válido");
   classifiedIds.add(file.drive_id);
   return {...file,type};
  });
  inventory.set(ticker,classified);
 }
 if([...variantIds].some(id=>classifiedIds.has(id)))throw Error("Variante PDF, TXT, CSV o ZIP duplicada en inventario");
 if(types!==undefined&&Object.keys(types).length!==classifiedIds.size)
  throw Error("Clasificación con documentos ajenos al inventario");
 return inventory;
}

/* Only independently licensed, already-closed public quotes may replace the table's
   last-close column; historical thesis anchors are never recalculated here. */
export function verifyPublicCloseFeed(doc,allowedTickers,now=Date.now()){
 if(!doc||doc.schema!=="midas.public_closes.v1"||!Array.isArray(doc.quotes)||
    !["not_configured","verified"].includes(doc.status)||doc.quotes.length>1000)
  throw Error("Feed de cierres no válido");
 if(doc.status==="not_configured"){
  if(doc.quotes.length||doc.source!==null||doc.collected_at!==null)throw Error("Feed no habilitado con precios");
  return {status:"not_configured",quotes:new Map(),source:null};
 }
 const source=doc.source;
 if(!source||source.display_rights!=="confirmed_public_redistribution"||
    typeof source.name!=="string"||source.name.length<2||source.name.length>90||
    !/^https:\/\//.test(source.url||"")||/[@<>]/.test(source.url))
   throw Error("Derechos públicos o procedencia no acreditados");
 const stamp=Date.parse(doc.collected_at);
 if(!Number.isFinite(stamp)||stamp>now+60000||stamp<now-14*86400000)
   throw Error("Fecha de obtención de los cierres no válida");
 const quotes=new Map();
 const day=new Date(now).toISOString().slice(0,10);
 const nyParts=Object.fromEntries(new Intl.DateTimeFormat("en-US",{
  timeZone:"America/New_York",year:"numeric",month:"2-digit",day:"2-digit",hour:"2-digit",
  minute:"2-digit",hourCycle:"h23"
 }).formatToParts(new Date(now)).filter(x=>x.type!=="literal").map(x=>[x.type,x.value]));
 const nyDay=nyParts.year+"-"+nyParts.month+"-"+nyParts.day;
 const nyMinute=Number(nyParts.hour)*60+Number(nyParts.minute);
 for(const q of doc.quotes){
  if(!q||typeof q.ticker!=="string"||!allowedTickers.has(q.ticker)||quotes.has(q.ticker)||
     !/^\d{4}-\d{2}-\d{2}$/.test(q.session)||q.session>day||
     !Number.isFinite(Date.parse(q.session+"T00:00:00Z"))||
     new Date(q.session+"T00:00:00Z").toISOString().slice(0,10)!==q.session||
     (q.session===nyDay&&nyMinute<16*60+15)||
     !Number.isFinite(q.close)||q.close<=0||q.close>1e9||
     !["USD","EUR","GBP","JPY"].includes(q.currency))
   throw Error("Cotización sin fecha, símbolo o valor admisibles");
  quotes.set(q.ticker,{close:q.close,currency:q.currency,session:q.session,reviewed:doc.collected_at.slice(0,10)});
 }
 return {status:"verified",quotes,source,updatedAt:doc.collected_at};
}

function nextEarnings(r,day=new Date().toISOString().slice(0,10)){return r?.nextEarningsDate&&r.nextEarningsDate>=day?r.nextEarningsDate:null;}
const shortDate=d=>d?d.split("-").reverse().join("/"):"";
function observedPrice(v,verifiedCloses){
 const q=verifiedCloses.get(v.ticker),r=v.record;
 const manual=r?.priceReviewedDate&&num(r.currentClose)&&r.currentCloseDate&&r.currentCloseCurrency?{close:r.currentClose,currency:r.currentCloseCurrency,session:r.currentCloseDate,reviewed:r.priceReviewedDate,source:r.currentCloseSource,kind:"reviewed"}:null;
 if(q&&(!manual||q.session>=manual.session))return {...q,kind:"feed"};
 if(manual)return manual;
 if(r?.priceReviewedDate&&num(r.referencePrice)&&r.referenceDate&&r.currency)return {close:r.referencePrice,currency:r.currency,session:r.referenceDate,reviewed:r.priceReviewedDate,kind:"reviewed"};
 return null;
}
function thesisValues(row,records,local){
 const i=row.issuer,r=records.get(i.ticker),l=local.get(i.ticker),s=row.screen;
 if(row.pendingStudy){
  const historical=i.market==="Oslo · excluida";
  return {ticker:i.ticker,company:i.company,market:i.market,status:historical?"Caso histórico":"Tesis pendiente",
   classification:historical?"Estudio histórico":"Pendiente de investigación",
   comment:historical?"Excluida de Euronext Growth Oslo en 2024. Revisar la operación de salida.":"Pendientes la tesis y la estimación del CAGR de MIDAS."};
 }
 const historicalReview=isValuationUnderReview(r);
 return {ticker:i.ticker,company:r?.company||i.company,market:r?.market||i.market,
  theme:r?.theme||i.sector,currency:r?.currency||i.currency,record:r,historicalReview,
  status:historicalReview?publicValuationLabel(r):l?"Archivo local":r?publicValuationLabel(r):s?"Screening exploratorio":"Sin tesis pública",
  date:l?l.date||"":r?r.studyDate:s?.asOf||"",
  price:l?null:r?r.recordedPrice:s?.quote.close??null,
  priceDate:l?l.date||"":r?r.priceDate:s?.quote.closeDate||"",
  reference:l?null:r?r.referencePrice:s?.quote.close??null,
  base:historicalReview?null:l?l.base??null:r?r.baseCagr:s?.scenarios.base.cagrPct??null,
  bear:historicalReview?null:l?l.bear??null:r?r.bearCagr:s?.scenarios.bear.cagrPct??null,
  bull:historicalReview?null:l?l.bull??null:r?r.bullCagr:s?.scenarios.bull.cagrPct??null,
  entry:historicalReview?null:l?null:r?r.priceFor15:s?.buyPrice15??null,
  target:historicalReview?null:l?null:r?r.baseTarget:s?.scenarios.base.target??null,
  extraordinary:historicalReview?null:r?.extraordinaryCagr??null,
  extraordinaryLabel:historicalReview?null:extraordinaryStates.get(r?.extraordinaryStatus),
  extraordinaryNote:historicalReview?null:r?.extraordinaryNote,
  classification:r?.classification||(l?"Archivo local":s?"Screening exploratorio":"Pendiente de investigación"),comment:r?.briefComment||null,nextEarnings:nextEarnings(r),
  earnings:r?.earningsRecord||null,report:r?.summary?"Sí":s?"Modelo exploratorio":null};
}
export function orderedThesisRows(rows,records,local,sort,ascending,verifiedCloses=new Map()){
 const values=new Map(rows.map(row=>{
  const values=thesisValues(row,records,local);
  if(sort==="price")values.price=observedPrice(values,verifiedCloses)?.close??null;
  return [row.issuer.ticker,values];
 }));
 const texts=new Set(["ticker","company","market","earnings","report","classification","comment","nextEarnings"]);
 return rows.sort((a,b)=>{
  const x=values.get(a.issuer.ticker)[sort],y=values.get(b.issuer.ticker)[sort];
  const aNull=x===null||x===undefined||x==="",bNull=y===null||y===undefined||y==="";
  if(aNull!==bNull)return aNull?1:-1;
  const delta=aNull?0:texts.has(sort)?String(x).localeCompare(String(y),"es",{numeric:true}):x-y;
  return (ascending?delta:-delta)||a.issuer.ticker.localeCompare(b.issuer.ticker,"es");
 });
}
// Match the recorded exchange without changing its spelling in the signed record.
const tradingViewExchanges=new Map([
 ["NASDAQ","NASDAQ"],["NYSE","NYSE"],["BME","BME"],["TSX","TSX"],["TWSE","TWSE"],
 ["TOKYO STOCK EXCHANGE","TSE"],["LONDON STOCK EXCHANGE","LSE"],
 ["AMS","EURONEXT"],["PARIS","EURONEXT"],["XETRA","XETR"],["MILÁN","MIL"]
]);
export function tradingViewSymbol(ticker,market){
 if(typeof ticker!=="string"||!/^[A-Z0-9]{1,8}(?:\.[A-Z]{1,3})?$/.test(ticker))return null;
 const exchange=tradingViewExchanges.get(String(market??"").trim().toUpperCase());
 const known={"XE":"NASDAQ","MP":"NYSE","SYM":"NASDAQ","MOG.A":"NYSE"};
 const prefix=exchange||known[ticker];
 if(!prefix)return null;
 const symbol=prefix==="BME"?ticker.replace(/\.MC$/,""):prefix==="LSE"?ticker.replace(/\.L$/,""):ticker;
 return prefix+":"+symbol;
}
function thesisIssuerIdentity({ticker,company,market}){
 const name=esc(company);
 const label='<strong class="thesis-issuer-ticker">'+esc(ticker)+'</strong><span class="thesis-issuer-name">'+name+'</span>';
 const symbol=tradingViewSymbol(ticker,market);
 if(!symbol)return '<div class="thesis-issuer-identity">'+label+'</div>';
 const link="https://www.tradingview.com/symbols/"+encodeURIComponent(symbol.replace(":","-"))+"/";
 return '<a class="thesis-issuer-identity" href="'+link+'" target="_blank" rel="noopener noreferrer" aria-label="'+
  esc(ticker)+' '+name+' en TradingView (nueva pestaña)">'+label+'</a>';
}

function thesisDocumentGroups(ticker,files=[]){
 return DOCUMENT_TYPES.map(([type,label,description])=>({
  id:"thesis-documents-"+esc(ticker)+"-"+type,label,description,
  files:files.filter(file=>file.type===type)
 })).filter(group=>group.files.length);
}
function thesisDocumentLinks(documents){
 return documents.map(({title,drive_id})=>'<li><a href="https://drive.google.com/file/d/'+encodeURIComponent(drive_id)+
  '/view" target="_blank" rel="noopener noreferrer">'+esc(title)+'</a></li>').join("");
}
function thesisDocumentFormats(files){
 const formats=[
  {label:"PDF · lectura",files:files.flatMap(f=>f.format==="pdf"?[f]:f.pdf_drive_id?[{...f,drive_id:f.pdf_drive_id,title:f.title+(f.pdf_kind==="extract"?" · extracto del PDF oficial":f.pdf_kind==="ir"?" · PDF publicado por Investor Relations":f.txt_drive_id?" · completo con anexos":"")}]:[])},
  {label:"HTML · originales",files:files.filter(f=>f.format==="html")},
  {label:"TXT · anexos y envíos completos",files:files.flatMap(f=>f.format==="txt"?[f]:f.txt_drive_id?[{...f,drive_id:f.txt_drive_id,title:f.title+" · envío SEC completo"}]:[])},
  {label:"JSON · datos oficiales",files:files.filter(f=>f.format==="json")},
  {label:"CSV · tablas de consulta",files:files.flatMap(f=>f.format==="csv"?[f]:f.csv_drive_id?[{...f,drive_id:f.csv_drive_id,title:f.title+" · tabla derivada del JSON oficial"}]:[])},
  {label:"ZIP · paquete oficial",files:files.flatMap(f=>f.format==="zip"?[f]:f.zip_drive_id?[{...f,drive_id:f.zip_drive_id,title:f.title+" · paquete original completo"}]:[])},
  {label:"Formato no identificado",files:files.filter(f=>!f.format)}
 ];
 return formats.filter(f=>f.files.length);
}
function reportDocumentGrid(groups){
 return groups.length?'<div class="thesis-report-document-grid">'+groups.map(group=>
  '<section class="thesis-report-document-group"><h3>'+esc(group.label)+' <small>'+group.files.length+'</small></h3>'+
  '<p>'+esc(group.description)+'</p><ul>'+thesisDocumentLinks(group.files)+'</ul></section>').join("")+'</div>':
  '<p>No hay documentos oficiales enlazados en el inventario.</p>';
}
export function renderThesisDocumentArchive(ticker,files=[]){
 const formatted=files.some(f=>f.format);
 const groups=thesisDocumentGroups(ticker,files);
 const label=files.length+" "+(files.length===1?"registro documental":"registros documentales");
 const formats=formatted?thesisDocumentFormats(files):[];
 const pending=files.filter(f=>f.format==="html"&&!f.pdf_drive_id).length;
 return '<details class="thesis-report-documents" id="report-documents"><summary>Documentación oficial <small>'+esc(label)+'</small></summary>'+
  '<p>Acceso según tus permisos de Drive.'+(formatted?' Los formatos agrupados se muestran bajo el mismo registro. Los extractos PDF y las tablas derivadas se identifican en sus enlaces. '+(pending?pending+' HTML sin PDF validado.':''):'')+'</p>'+
  (formatted?formats.map(f=>'<section class="thesis-document-format"><h3>'+esc(f.label)+' <small>'+f.files.length+' archivos</small></h3>'+reportDocumentGrid(thesisDocumentGroups(ticker,f.files))+'</section>').join(""):reportDocumentGrid(groups))+'</details>';
}
export const nativeValuations=Object.freeze({HIMS:{"id":"1jhxCds131RbBOhL0fM9FDNhcSRM0vtCL1mlo4t6ntLQ","gid":226671723,"mime":"application/vnd.google-apps.spreadsheet"}});
export function nativeValuationLink(file){
 if(!file || file.mime!=="application/vnd.google-apps.spreadsheet" || !/^[\w-]{20,100}$/.test(file.id) || !Number.isSafeInteger(file.gid) || file.gid<0)throw Error("Falta la hoja de valoración nativa");
 return '<a data-private-file="sheets" href="https://docs.google.com/spreadsheets/d/'+file.id+'/edit#gid='+file.gid+'" target="_blank" rel="noopener noreferrer">Valoración en Google Sheets · privada ↗</a>';
}
function thesisDocumentList(ticker,files,standalone){
 if(!files?.length)return "Sin enlaces";
 // A standalone report owns its live destinations. Do not build a parallel archive from historical receipts.
 if(standalone && ticker==="HIMS")return nativeValuationLink(nativeValuations[ticker])+'<br><a href="./reports/HIMS/index.html#report-documents" target="_blank" rel="noopener noreferrer">Ver '+files.length+' registros de HIMS ↗</a>';
 if(standalone && (ticker==="MSFT"||ticker==="META"))return '<a href="./reports/'+ticker+'/index.html#report-documents" target="_blank" rel="noopener noreferrer">Ver archivo de '+ticker+' ↗</a>';
 const groups=thesisDocumentGroups(ticker,files);
 const tabs=groups.map(({id,label,description},i)=>
  '<button type="button" role="tab" data-action="thesis-document-tab" id="'+id+'-tab" aria-controls="'+id+
  '" aria-selected="'+(i===0)+'" tabindex="'+(i===0?0:-1)+'" title="'+esc(description)+'">'+esc(label)+'</button>').join("");
 const panels=groups.map(({id,files:documents},i)=>
  '<div role="tabpanel" id="'+id+'" aria-labelledby="'+id+'-tab"'+(i===0?"":" hidden")+'>'+
  (documents.some(f=>f.format)?thesisDocumentFormats(documents).map(f=>'<p><strong>'+esc(f.label)+' ('+f.files.length+')</strong></p><ul>'+thesisDocumentLinks(f.files)+'</ul>').join(""):'<ul>'+thesisDocumentLinks(documents)+'</ul>')+'</div>').join("");
 const count=files.length+(files.length===1?" registro":" registros");
 return '<details class="thesis-document-list"><summary aria-label="Documentación oficial de '+esc(ticker)+', '+count+'">Ver '+count+'</summary>'+
  '<p>Acceso según tus permisos de Drive.</p><div class="thesis-document-tabs" role="tablist" aria-label="Tipo de documento de '+
  esc(ticker)+'">'+tabs+'</div>'+panels+'</details>';
}

function isMpMaterialsEdition(v){
 return v.ticker==="MP" && v.record?.studyDate==="2026-12-29" && v.record?.targetDate==="2031-12-31";
}
function mpMaterialsDownloads(){
 return nativeValuationLink({"id":"1pSyWAkcaxzGvpCNELN104O0FDMjgdyN3_I-x6pXf3mA","gid":226671723,"mime":"application/vnd.google-apps.spreadsheet"}).replace('#gid=226671723', '#gid=226671723&amp;range=A4:L7')+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/1NrdCoY1p6VkQhl826h6DqFukd13E6gvf/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/MP/index.html#sub-10-4" target="_blank" rel="noopener noreferrer">Modelo y cálculos ↗</a><br>';
}
function isAepEdition(v){
 return v.ticker==="AEP" && v.record?.studyDate==="2026-12-31" && v.record?.targetDate==="2031-12-31";
}
function aepDownloads(){
 return nativeValuationLink({"id":"1iNuz1UwMZatereyYZINVYhe6_dPiIaKpwd3lrXHDsqU","gid":226671723,"mime":"application/vnd.google-apps.spreadsheet"}).replace('#gid=226671723', '#gid=226671723&amp;range=A4:Q7')+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/1rxqBNeEptm8OM3fJOKE3yz4fl2Haal7k/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/AEP/index.html#sub-10-4" target="_blank" rel="noopener noreferrer">Modelo y cálculos ↗</a><br>';
}
function isCmsEdition(v){
 return v.ticker==="CMS" && v.record?.studyDate==="2026-12-31" && v.record?.targetDate==="2031-12-31";
}
function cmsDownloads(){
 return nativeValuationLink({"id":"1goURBau1h2newWkVLAH2w9rDvh0I7sDhMoSkewDEYro","gid":226671723,"mime":"application/vnd.google-apps.spreadsheet"}).replace('#gid=226671723', '#gid=226671723&amp;range=A3:Z8')+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/1TE4-2L5thlKwF8UyeUKOq5-sE0XT2Pff/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/CMS/index.html#sub-10-4" target="_blank" rel="noopener noreferrer">Modelo y cálculos ↗</a><br>';
}
function isXeEdition(v){
 return v.ticker==="XE" && v.record?.studyDate==="2026-12-31" && v.record?.targetDate==="2031-12-31";
}
function xeDownloads(){
 return nativeValuationLink({"id":"1Zf4DT7qtiuHM2AQXIsHa1zPlmSDSzShIfxya9luggeE","gid":226671723,"mime":"application/vnd.google-apps.spreadsheet"}).replace('#gid=226671723', '#gid=226671723&amp;range=A25:H28')+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/18kpLXTeWBWkyrPiwrOovnb7iIb20WShJ/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/XE/index.html#sub-10-4" target="_blank" rel="noopener noreferrer">Modelo y cálculos ↗</a><br>';
}
function isDteEdition(v){
 return v.ticker==="DTE" && v.record?.studyDate==="2026-12-31" && v.record?.targetDate==="2031-12-31";
}
function dteDownloads(){
 return nativeValuationLink({"id":"1rjxtNWKmmj8QE5EUpD66zHYn0rXtiti1uXUjknp_12c","gid":226671723,"mime":"application/vnd.google-apps.spreadsheet"}).replace('#gid=226671723', '#gid=226671723&amp;range=A4:Q7')+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/14O2i--B195o-VWqkFlOz15tbt8laoTFP/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/DTE/index.html#sub-10-4" target="_blank" rel="noopener noreferrer">Modelo y cálculos ↗</a><br>';
}
function isMoogEdition(v){
 return v.ticker==="MOG.A" && v.record?.studyDate==="2026-12-31" && v.record?.targetDate==="2031-09-27";
}
function moogDownloads(){
 return nativeValuationLink({"id":"17u-4gcHA5ZyR6FQTa-qDhKsxK9Q15ZgJAGsdCxlRB8k","gid":226671723,"mime":"application/vnd.google-apps.spreadsheet"}).replace('#gid=226671723', '#gid=226671723&amp;range=A4:R7')+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/1Axt3VdHzbTnbV9T-EtryRNJGnzFrhdRg/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/MOG.A/index.html#sub-10-4" target="_blank" rel="noopener noreferrer">Modelo y cálculos ↗</a><br>';
}
function isFirstEnergyEdition(v){
 return v.ticker==="FE" && v.record?.studyDate==="2026-12-31" && v.record?.targetDate==="2031-12-31";
}
function firstEnergyDownloads(){
 return nativeValuationLink({"id":"1tvAOkb3bxEGP08zOXdDzTGlDahfC8LcorjXB_PVRKrI","gid":226671723,"mime":"application/vnd.google-apps.spreadsheet"}).replace('#gid=226671723', '#gid=226671723&amp;range=A4:Q7')+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/1FyJvqh6YUuGq0C_-sfOsVcu-SBZyzEUD/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/FE/index.html#sub-10-4" target="_blank" rel="noopener noreferrer">Modelo y cálculos ↗</a><br>';
}
function isVistraEdition(v){
 return v.ticker==="VST" && v.record?.studyDate==="2026-12-29" && v.record?.targetDate==="2031-12-31";
}
function vistraDownloads(){
 return nativeValuationLink({"id":"1ofnX8XZvLcjxgsYswMETigIA0QvPtJAnI7KX-ued-8o","gid":226671723,"mime":"application/vnd.google-apps.spreadsheet"}).replace('#gid=226671723', '#gid=226671723&amp;range=A4:Q7')+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/1VzlnEZyylL7JXsWQt5YxgRU5eixPTSlZ/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/VST/index.html#sub-10-4" target="_blank" rel="noopener noreferrer">Modelo y cálculos ↗</a><br>';
}
function isVistaEdition(v){
 return v.ticker==="VIST" && v.record?.studyDate==="2026-12-29" && v.record?.targetDate==="2031-12-31";
}
function vistaDownloads(){
 return nativeValuationLink({"id":"1R7oPOPbid3Hpk1sjq_jdp02kJeIpmkjuComEt0TwrrY","gid":226671723,"mime":"application/vnd.google-apps.spreadsheet"}).replace('#gid=226671723', '#gid=226671723&amp;range=A4:M8')+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/1iNg6dcTh-RgTIyXGHb9xE6qUSof6zKQ1/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/VIST/index.html#sub-10-4" target="_blank" rel="noopener noreferrer">Modelo y cálculos ↗</a><br>';
}
function isNabtescoEdition(v){
 return v.ticker==="6268" && v.record?.studyDate==="2026-12-29" && v.record?.targetDate==="2031-12-31";
}
function nabtescoDownloads(){
 return nativeValuationLink({"id":"16XkT1PHwectnrFAcVkcRkoi0SZ79ot6vnQgtghwOYPs","gid":226671723,"mime":"application/vnd.google-apps.spreadsheet"}).replace('#gid=226671723', '#gid=226671723&amp;range=A5:O8')+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/10KG6o0fxEqHEKpkl_0xX8d1Svii8wrSg/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/6268/index.html#sub-10-4" target="_blank" rel="noopener noreferrer">Modelo y cálculos ↗</a><br>';
}
function isHarmonicDriveEdition(v){
 return v.ticker==="6324" && v.record?.studyDate==="2026-12-29" && v.record?.targetDate==="2031-12-31";
}
function harmonicDriveDownloads(){
 return nativeValuationLink({"id":"1F9C2WeZHcGkFboFjJxZKWxvuAPCvMT36daFf79e13F4","gid":226671723,"mime":"application/vnd.google-apps.spreadsheet"}).replace('#gid=226671723', '#gid=226671723&amp;range=A4:M8')+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/1Ex8Xtzve8MvkY5EE8AwFgXXyX6-uVizD/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/6324/index.html#sub-10-4" target="_blank" rel="noopener noreferrer">Modelo y cálculos ↗</a><br>';
}
function isAstsEdition(v){
 return v.ticker==="ASTS" && v.record?.studyDate==="2026-12-29" && v.record?.targetDate==="2031-12-31";
}
function astsDownloads(){
 return nativeValuationLink({"id":"1tLuinomwLE_D67sx9IackmbcBTgfjkA1004iTUFQ994","gid":226671723,"mime":"application/vnd.google-apps.spreadsheet"}).replace('#gid=226671723', '#gid=226671723&amp;range=A4:J7')+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/1mzybwi3bbPjJDFMWYKb8Vv3mS9VSmRUh/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/ASTS/index.html#sub-10-4" target="_blank" rel="noopener noreferrer">Modelo y cálculos ↗</a><br>';
}
function isZegonaEdition(v){
 return v.ticker==="ZEG.L" && v.record?.studyDate==="2026-12-29" && v.record?.targetDate==="2032-03-31";
}
function zegonaDownloads(){
 return nativeValuationLink({"id":"1m5cqLaUNZfgsk-tKO69Sm8HKi6Kckr_ZAUeOMLMpDZE","gid":226671723,"mime":"application/vnd.google-apps.spreadsheet"}).replace('#gid=226671723', '#gid=226671723&amp;range=A4:V7')+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/1Q5T681WX1mpcMKaakn34Go54NduoKGti/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/ZEG.L/index.html#sub-10-4" target="_blank" rel="noopener noreferrer">Modelo y cálculos ↗</a><br>';
}
function isNovantaEdition(v){
 return v.ticker==="NOVT" && v.record?.studyDate==="2026-12-29" && v.record?.targetDate==="2031-12-31";
}
function novantaDownloads(){
 return nativeValuationLink({"id":"1HqEzhD3w_pP_oHaXKKlH8xDIadBIS2-e9M6_iv91s7Q","gid":226671723,"mime":"application/vnd.google-apps.spreadsheet"}).replace('#gid=226671723', '#gid=226671723&amp;range=A4:J7')+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/1maozgkvuSr2gSdhNlUslY6GGXtBXvbb2/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/NOVT/index.html#sub-10-4" target="_blank" rel="noopener noreferrer">Modelo y cálculos ↗</a><br>';
}
function isSymboticEdition(v){
 return v.ticker==="SYM" && v.record?.studyDate==="2026-12-28" && v.record?.targetDate==="2031-09-27";
}
function symboticDownloads(){
 return nativeValuationLink({"id":"1OVz-fBli7DGoekMQ1j4lE6KCrubegAyuJJLb9D2Me70","gid":226671723,"mime":"application/vnd.google-apps.spreadsheet"})+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/1yEW6OmQVGA9IqQcj3tyAtwFsI3ItwkkX/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/SYM/index.html#sub-10-4" target="_blank" rel="noopener noreferrer">Modelo y cálculos ↗</a><br>';
}
function isAcsEdition(v){
 return v.ticker==="ACS.MC" && v.record?.studyDate==="2026-12-28" && v.record?.targetDate==="2031-12-31";
}
function acsDownloads(){
 return nativeValuationLink({"id":"12S09ct9Cz-x8FL4qRHUKJBZnghPmDC47P8T-F3se0KQ","gid":226671723,"mime":"application/vnd.google-apps.spreadsheet"})+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/1qTcrtV_4DAn-rgHha_ct5rtpC1vicDMJ/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/ACS.MC/index.html#sub-10-4" target="_blank" rel="noopener noreferrer">Modelo y cálculos ↗</a><br>';
}
function isCaterpillarEdition(v){
 return v.ticker==="CAT" && v.record?.studyDate==="2026-12-28" && v.record?.targetDate==="2031-12-31";
}
function caterpillarDownloads(){
 return nativeValuationLink({"id":"1TX9La-d_cTaRtpqFcjVg5wUzYRHXBw-zY0WHDChcx68","gid":226671723,"mime":"application/vnd.google-apps.spreadsheet"})+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/1CgfIjY39e7pvvgzsuDH7WxY10QrgSKuz/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/CAT/index.html#sub-10-4" target="_blank" rel="noopener noreferrer">Modelo y cálculos ↗</a><br>';
}
function isCloudflareEdition(v){
 return v.ticker==="NET" && v.record?.studyDate==="2026-12-28" && v.record?.targetDate==="2031-12-31";
}
function cloudflareDownloads(){
 return nativeValuationLink({"id":"1xPXMJMGbST0CTmE8tdzSHG4WGPL1k6pYKstm8ziPMo4","gid":226671723,"mime":"application/vnd.google-apps.spreadsheet"})+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/1UejiyBwt_3Bdqx-BjQ_b_f5TMkcT3qyp/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/NET/index.html#sub-10-4" target="_blank" rel="noopener noreferrer">Modelo y cálculos ↗</a><br>';
}
function isNvidiaEdition(v){
 return v.ticker==="NVDA" && v.record?.studyDate==="2026-12-28" && v.record?.targetDate==="2032-01-25";
}
function nvidiaDownloads(){
 return nativeValuationLink({"id":"1fgnF9F0u2kS3ftZillC4IWzyzc1I9Cy5KRe5X8PVYzA","gid":947001,"mime":"application/vnd.google-apps.spreadsheet"})+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/1yILq-ULGY9kzPbjQZX8guuz7muAMZeb9/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/NVDA/index.html#sub-10-4" target="_blank" rel="noopener noreferrer">Modelo y cálculos ↗</a><br>';
}
function isNetflixEdition(v){
 return v.ticker==="NFLX" && v.record?.studyDate==="2026-12-28" && v.record?.targetDate==="2031-12-31";
}
function netflixDownloads(){
 return nativeValuationLink({"id":"1DwG8k03ewkE7HFgL_tdooLNrxBEkZIJUPBfKg7JANGo","gid":947100,"mime":"application/vnd.google-apps.spreadsheet"})+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/11WDWP7WznUe18G8WpnjH5unDrWR7eVmg/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/NFLX/index.html#sub-10-4" target="_blank" rel="noopener noreferrer">Modelo y cálculos ↗</a><br>';
}
function isDuolEdition(v){
 return v.ticker==="DUOL" && v.record?.studyDate==="2026-12-28" && v.record?.targetDate==="2031-12-31";
}
function duolDownloads(){
 return nativeValuationLink({"id":"16PE3GK7RnAm4bwpGliUWT8CDw7fwosniCjaJe1Ito6o","gid":946101,"mime":"application/vnd.google-apps.spreadsheet"})+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/1jaEaIg5j8q8dV_3AbiHjbYRcdpxn5Igc/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/DUOL/index.html#sub-10-4" target="_blank" rel="noopener noreferrer">Modelo y cálculos ↗</a><br>';
}
function isAmazonEdition(v){
 return v.ticker==="AMZN" && v.record?.referenceDate==="2026-12-18" && v.record?.targetDate==="2031-12-31";
}
function amazonDownloads(){
 return nativeValuationLink({id:"13D_5ha_m33qwWKlQXUGRUxWKDiZI5l119Z2P-gadOfg",gid:226671723,mime:"application/vnd.google-apps.spreadsheet"})+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/1GmhHf8hL-lTAOmDCisU-E-rc3xxRnZnF/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/AMZN/index.html#report-documents" target="_blank" rel="noopener noreferrer">Documentación oficial ↗</a><br><a href="./reports/AMZN/index.html#sub-10-4" target="_blank" rel="noopener noreferrer">Modelo y cálculos ↗</a><br>';
}
function isMetaEdition(v){
 return v.ticker==="META" && v.record?.referenceDate==="2026-12-14" && v.record?.targetDate==="2031-12-31";
}
function metaDownloads(){
 return nativeValuationLink({id:"1NVU86FGoVbtgEVQAzoBgF-NPDm-s5P4mM_djo8eRKzg",gid:946459,mime:"application/vnd.google-apps.spreadsheet"})+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/1NUct1X2QcqpEhZJZzdL0EBkaix4bqy1q/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/META/index.html#e10.4" target="_blank" rel="noopener noreferrer">Modelo y cálculos ↗</a><br>';
}
function isMicrosoftEdition(v){
 return v.ticker==="MSFT" && v.record?.referenceDate==="2026-12-14" && v.record?.targetDate==="2031-06-30";
}
function microsoftDownloads(){
 return nativeValuationLink({id:"15Wn8EnMbyPs3AOvaBOuI3cXngJCdstutLPJ2HGzOsOQ",gid:946310,mime:"application/vnd.google-apps.spreadsheet"})+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/13FPlIIEsdac8aGT_il9jo4mcbUqoxW1o/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/MSFT/index.html#e10.4" target="_blank" rel="noopener noreferrer">Modelo y cálculos ↗</a><br>';
}
function isAdobeEdition(v){
 return v.ticker==="ADBE" && v.record?.referenceDate==="2026-12-14" && v.record?.targetDate==="2031-11-28";
}
function adobeDownloads(){
 return nativeValuationLink({id:"1sqtqChk6etwllw6KxzzqRcuMT9O4wtxBHeol1AU_cXw",gid:226671723,mime:"application/vnd.google-apps.spreadsheet"})+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/1mMVxg7AWb2VELrfck8udt-objLigZx-d/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/ADBE/index.html#e10.4" target="_blank" rel="noopener noreferrer">Modelo y cálculos ↗</a><br>';
}
function isRklbEdition(v){
 return v.ticker==="RKLB" && v.record?.referenceDate==="2026-12-14" && v.record?.targetDate==="2031-12-31";
}
function rklbDownloads(){
 return nativeValuationLink({"id":"1Dvj5kmOGvfpXi3paQMceyRjK6yNL1BoUJsUGTgAj_DM","mime":"application/vnd.google-apps.spreadsheet","gid":226671723})+
  '<br><a data-private-file="pdf" href="https://drive.google.com/file/d/10rARXfKoZs1OS9GkyKxvbqW7ieBJymyc/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a>'+
  '<br><a href="./reports/RKLB/modelo.html" target="_blank" rel="noopener noreferrer">Modelo y controles ↗</a><br>';
}
function isPltrEdition(v){
 return v.ticker==="PLTR" && v.record?.referenceDate==="2026-12-14" && v.record?.targetDate==="2031-12-31";
}
function extraordinaryCell(v){
 const note=v.extraordinaryNote||"Sin sensibilidad documentada";
 let content=percent(v.extraordinary);
 if(num(v.extraordinary)){
  const amount=money(v.record.extraordinaryTarget,v);
  const study=isMpMaterialsEdition(v)?'<a href="./reports/MP/index.html#sub-9-10-1" target="_blank" rel="noopener noreferrer">Solo estrés · ver cálculo</a>':isAepEdition(v)?'<a href="./reports/AEP/index.html#sub-9-10-1" target="_blank" rel="noopener noreferrer">Solo estrés · ver cálculo</a>':isCmsEdition(v)?'<a href="./reports/CMS/index.html#sub-9-10-1" target="_blank" rel="noopener noreferrer">Solo estrés · ver cálculo</a>':isVistraEdition(v)?'<a href="./reports/VST/index.html#sub-9-10-1" target="_blank" rel="noopener noreferrer">Solo estrés · ver cálculo</a>':isVistaEdition(v)?'<a href="./reports/VIST/index.html#sub-9-10-1" target="_blank" rel="noopener noreferrer">Solo estrés · ver cálculo</a>':isNabtescoEdition(v)?'<a href="./reports/6268/index.html#sub-9-10-1" target="_blank" rel="noopener noreferrer">Solo estrés · ver cálculo</a>':isHarmonicDriveEdition(v)?'<a href="./reports/6324/index.html#sub-9-10-1" target="_blank" rel="noopener noreferrer">Solo estrés · ver cálculo</a>':isAstsEdition(v)?'<a href="./reports/ASTS/index.html#sub-9-10-1" target="_blank" rel="noopener noreferrer">Solo estrés · ver cálculo</a>':isNovantaEdition(v)?'<a href="./reports/NOVT/index.html#sub-9-10-1" target="_blank" rel="noopener noreferrer">Solo estrés · ver cálculo</a>':isAcsEdition(v)?'<a href="./reports/ACS.MC/index.html#sub-9-10-1" target="_blank" rel="noopener noreferrer">Solo estrés · ver cálculo</a>':isCaterpillarEdition(v)?'<a href="./reports/CAT/index.html#sub-9-10-1" target="_blank" rel="noopener noreferrer">Solo estrés · ver cálculo</a>':isCloudflareEdition(v)?'<a href="./reports/NET/index.html#sub-9-10-1" target="_blank" rel="noopener noreferrer">Solo estrés · ver cálculo</a>':isNvidiaEdition(v)?'<a href="./reports/NVDA/index.html#sub-9-10-1" target="_blank" rel="noopener noreferrer">Solo estrés · ver cálculo</a>':isNetflixEdition(v)?'<a href="./reports/NFLX/index.html#sub-9-10-1" target="_blank" rel="noopener noreferrer">Solo estrés · ver cálculo</a>':isDuolEdition(v)?'<a href="./reports/DUOL/index.html#sub-9-10-1" target="_blank" rel="noopener noreferrer">Solo estrés · ver cálculo</a>':isAmazonEdition(v)?'<a href="./reports/AMZN/index.html#sub-9-10-1" target="_blank" rel="noopener noreferrer" aria-label="Ver cálculo de éxito extraordinario de AMZN, apartado 9.10.1">Ver cálculo</a>':isMetaEdition(v)?'<a href="./reports/META/index.html#e9.10.1" target="_blank" rel="noopener noreferrer" aria-label="Ver cálculo de éxito extraordinario de META, apartado 9.10.1">Ver cálculo</a>':isMicrosoftEdition(v)?'<a href="./reports/MSFT/index.html#e9.10.1" target="_blank" rel="noopener noreferrer" aria-label="Ver cálculo de éxito extraordinario de MSFT, apartado 9.10.1">Ver cálculo</a>':isAdobeEdition(v)?'<a href="./reports/ADBE/index.html#e9.10.1" target="_blank" rel="noopener noreferrer" aria-label="Ver cálculo de éxito extraordinario de ADBE, apartado 9.10.1">Ver cálculo</a>':isRklbEdition(v)?'<a href="./reports/RKLB/index.html#sub-9-10-1" target="_blank" rel="noopener noreferrer" aria-label="Ver cálculo de éxito extraordinario de RKLB, apartado 9.10.1">Ver cálculo</a>':isPltrEdition(v)?'<a href="./reports/PLTR/index.html#e9.10.1" target="_blank" rel="noopener noreferrer" aria-label="Ver cálculo de éxito extraordinario de PLTR, apartado 9.10.1">Ver cálculo</a>':v.ticker==="HIMS"?'<a href="./reports/HIMS/index.html#sub-9-10-1" target="_blank" rel="noopener noreferrer" aria-label="Ver cálculo de éxito extraordinario de HIMS, apartado 9.10.1">Ver cálculo</a>':"";
  content+='<small class="thesis-quote-date">'+(study?amount+'<br>'+study:'Sensibilidad · '+amount)+'</small>';
 }
 else if(v.extraordinaryLabel){
  content=esc(v.extraordinaryLabel);
  if(isZegonaEdition(v))content='<a href="./reports/ZEG.L/index.html#sub-9-10-1" target="_blank" rel="noopener noreferrer">Solo estrés · ver prueba</a>';
  else if(isFirstEnergyEdition(v))content='<small class="thesis-quote-date"><a href="./reports/FE/index.html#sub-9-10-1" target="_blank" rel="noopener noreferrer">Solo estrés · ver prueba</a></small>';
  else if(isXeEdition(v))content='<small class="thesis-quote-date"><a href="./reports/XE/index.html#sub-9-10-1" target="_blank" rel="noopener noreferrer">Sin capacidad · ver prueba</a></small>';
  else if(isDteEdition(v))content='<small class="thesis-quote-date"><a href="./reports/DTE/index.html#sub-9-10-1" target="_blank" rel="noopener noreferrer">Solo estrés · ver prueba</a></small>';
  else if(isMoogEdition(v))content='<small class="thesis-quote-date"><a href="./reports/MOG.A/index.html#sub-9-10-1" target="_blank" rel="noopener noreferrer">Solo estrés · ver prueba</a></small>';
  else if(isSymboticEdition(v))content+='<small class="thesis-quote-date"><a href="./reports/SYM/index.html#sub-9-10-1" target="_blank" rel="noopener noreferrer">Éxito extraordinario · ver prueba</a></small>';
  else if(v.extraordinaryNote)content+='<small class="thesis-quote-date"><a href="./index.html?view=theses&amp;panel=method#epigrafe-9-10-1" target="_blank" rel="noopener noreferrer" aria-label="Éxito extraordinario de '+esc(v.ticker)+'. '+esc(note)+' Ver criterio en 9.10.1">Ver criterio</a></small>';
 }
 return '<td class="number thesis-extraordinary" title="'+esc(note)+'">'+content+'</td>';
}
export function publicThesisTableRows(rows,records,local,selected,verifiedCloses=new Map(),officialDocuments=new Map(),{standaloneArchives=false}={}){
 return rows.map(row=>{
  const v=thesisValues(row,records,local);
  const q=observedPrice(v,verifiedCloses);
  const zegona=isZegonaEdition(v);
  const mpMaterials=isMpMaterialsEdition(v);
  const aep=isAepEdition(v);
  const cms=isCmsEdition(v);
  const xe=isXeEdition(v);
  const dte=isDteEdition(v);
  const moog=isMoogEdition(v);
  const firstEnergy=isFirstEnergyEdition(v);
  const vistra=isVistraEdition(v);
  const vista=isVistaEdition(v);
  const nabtesco=isNabtescoEdition(v);
  const harmonic=isHarmonicDriveEdition(v);
  const asts=isAstsEdition(v);
  const novanta=isNovantaEdition(v);
  const symbotic=isSymboticEdition(v);
  const acs=isAcsEdition(v);
  const caterpillar=isCaterpillarEdition(v);
  const cloudflare=isCloudflareEdition(v);
  const nvidia=isNvidiaEdition(v);
  const netflix=isNetflixEdition(v);
  const duol=isDuolEdition(v);
  const close=q?'<span class="thesis-close">'+money(q.close,q)+'</span><small class="thesis-quote-date">Cierre '+esc(q.session)+'</small>'+(q.kind==="reviewed"?'<small class="thesis-quote-date">Revisión manual '+esc(shortDate(q.reviewed))+(Date.now()-Date.parse(q.session+"T00:00:00Z")>7*86400000?" · histórico":"")+'</small>':q.reviewed?'<small class="thesis-quote-date">Revisión '+esc(shortDate(q.reviewed))+'</small>':''):'<span class="thesis-quote-date">Sin cierre verificado</span>';
  const pendingEarnings=v.record?.nextEarningsDate===null&&v.record?.nextEarningsReviewedDate&&v.record?.nextEarningsSource?"Sin fecha confirmada":"Por verificar";
  const valuationCell=(value,format)=>v.historicalReview?'<span class="thesis-valuation-review" title="Valoración bajo revisión. Escenarios históricos y cálculos disponibles en el análisis.">En revisión</span>':format(value);
  const start=row.pendingStudy?'<tr data-study-ticker="'+esc(v.ticker)+'">':
   '<tr class="interactive-table-row '+(selected===v.ticker?"is-selected":"")+'" data-issuer-id="'+esc(v.ticker)+'" tabindex="0">';
  return start+
   '<td class="thesis-issuer-cell">'+thesisIssuerIdentity(v)+'</td><td>'+esc(v.market||"N/D")+'</td><td class="number thesis-current-price"'+(q?.source?' title="'+esc(q.source)+'"':'')+'>'+close+'</td>'+
   '<td class="thesis-next-results" title="'+esc(v.record?.nextEarningsSource||"Sin fuente verificada")+'">'+(v.nextEarnings?'<time datetime="'+esc(v.nextEarnings)+'">'+esc(shortDate(v.nextEarnings))+'</time><small class="thesis-quote-date">'+(v.record?.nextEarningsStatus==="estimated"?"Estimada · no confirmada":"Confirmada")+'</small>':pendingEarnings)+(v.record?.nextEarningsReviewedDate?'<small class="thesis-quote-date">Revisión '+esc(shortDate(v.record.nextEarningsReviewedDate))+'</small>':'')+'</td>'+
   '<td class="number">'+valuationCell(v.bear,percent)+'</td><td class="number">'+valuationCell(v.base,percent)+'</td><td class="number">'+valuationCell(v.bull,percent)+'</td>'+
   extraordinaryCell(v)+
   '<td class="number">'+valuationCell(v.entry,value=>money(value,v))+(xe?'<small class="thesis-quote-date">Solo aritmético</small>':"")+'</td><td class="number">'+valuationCell(v.target,value=>money(value,v))+(xe?'<small class="thesis-quote-date">Simulación condicionada</small>':"") +(moog?'<small class="thesis-quote-date">27/09/2031</small>':"")+(zegona?'<small class="thesis-quote-date">31/03/2032</small>':"")+(nvidia?'<small class="thesis-quote-date">FY32 · 25/01/2032</small>':"")+(isAmazonEdition(v)?'<small class="thesis-quote-date">15× flujo operativo ajustado</small>':"")+((v.ticker==="HIMS"||zegona||aep||cms||xe||dte||moog||firstEnergy||vistra||mpMaterials||vista||nabtesco||harmonic||asts||novanta||symbotic||acs||caterpillar||cloudflare||nvidia||netflix||duol||isAmazonEdition(v)||isPltrEdition(v)||isRklbEdition(v)||isAdobeEdition(v)||isMicrosoftEdition(v)||isMetaEdition(v))&&standaloneArchives&&v.record?.referenceDate&&num(v.target)&&v.record.referencePrice>0?'<small class="thesis-quote-date">Ref. '+money(v.record.referencePrice,v)+' · '+esc(shortDate(v.record.referenceDate))+'</small><small class="thesis-quote-date">5 años exactos · '+percent(((v.target/v.record.referencePrice)**.2-1)*100)+'</small>':"")+'</td>'+
   '<td class="thesis-classification">'+esc(v.classification)+'</td><td class="thesis-brief-comment">'+esc(v.comment||"Sin comentario")+'</td>'+
   '<td><span class="thesis-earnings" title="'+esc(v.earnings||"N/D")+'">'+esc(v.earnings||"N/D")+'</span></td>'+
   '<td class="thesis-document-cell">'+(zegona?zegonaDownloads():mpMaterials?mpMaterialsDownloads():aep?aepDownloads():cms?cmsDownloads():xe?xeDownloads():dte?dteDownloads():moog?moogDownloads():firstEnergy?firstEnergyDownloads():vistra?vistraDownloads():vista?vistaDownloads():nabtesco?nabtescoDownloads():harmonic?harmonicDriveDownloads():asts?astsDownloads():novanta?novantaDownloads():symbotic?symboticDownloads():acs?acsDownloads():caterpillar?caterpillarDownloads():cloudflare?cloudflareDownloads():nvidia?nvidiaDownloads():netflix?netflixDownloads():duol?duolDownloads():isAmazonEdition(v)?amazonDownloads():isMetaEdition(v)?metaDownloads():isMicrosoftEdition(v)?microsoftDownloads():isAdobeEdition(v)?adobeDownloads():isRklbEdition(v)?rklbDownloads():isPltrEdition(v)?nativeValuationLink({"id":"1bbB0MzILhyvPLfA0OcbNEsFV6P3IxHxSJj1uxvHJqGw","gid":226671723,"mime":"application/vnd.google-apps.spreadsheet"})+'<br><a data-private-file="pdf" href="https://drive.google.com/file/d/1oeSddkRl7wuj7ZgNxsDxUUIAQmSOAbyH/view" target="_blank" rel="noopener noreferrer">PDF privado ↗</a><br>':"")+(zegona?'<a href="./reports/ZEG.L/index.html#report-documents" target="_blank" rel="noopener noreferrer">Fuentes de Zegona ↗</a>':mpMaterials?'<a href="./reports/MP/index.html#report-documents" target="_blank" rel="noopener noreferrer">Fuentes de MP Materials ↗</a>':aep?'<a href="./reports/AEP/index.html#report-documents" target="_blank" rel="noopener noreferrer">Fuentes de AEP ↗</a>':cms?'<a href="./reports/CMS/index.html#report-documents" target="_blank" rel="noopener noreferrer">Fuentes de CMS Energy ↗</a>':xe?'<a href="./reports/XE/index.html#report-documents" target="_blank" rel="noopener noreferrer">Fuentes de XE ↗</a>':dte?'<a href="./reports/DTE/index.html#report-documents" target="_blank" rel="noopener noreferrer">Fuentes de DTE ↗</a>':moog?'<a href="./reports/MOG.A/index.html#report-documents" target="_blank" rel="noopener noreferrer">Fuentes de Moog ↗</a>':firstEnergy?'<a href="./reports/FE/index.html#report-documents" target="_blank" rel="noopener noreferrer">Fuentes de FE ↗</a>':vistra?'<a href="./reports/VST/index.html#report-documents" target="_blank" rel="noopener noreferrer">Fuentes de Vistra ↗</a>':vista?'<a href="./reports/VIST/index.html#report-documents" target="_blank" rel="noopener noreferrer">Fuentes de Vista Energy ↗</a>':nabtesco?'<a href="./reports/6268/index.html#report-documents" target="_blank" rel="noopener noreferrer">Fuentes de Nabtesco ↗</a>':harmonic?'<a href="./reports/6324/index.html#report-documents" target="_blank" rel="noopener noreferrer">Fuentes de Harmonic Drive ↗</a>':asts?'<a href="./reports/ASTS/index.html#report-documents" target="_blank" rel="noopener noreferrer">Fuentes de ASTS ↗</a>':novanta?'<a href="./reports/NOVT/index.html#report-documents" target="_blank" rel="noopener noreferrer">Fuentes de Novanta ↗</a>':symbotic?'<a href="./reports/SYM/index.html#report-documents" target="_blank" rel="noopener noreferrer">Fuentes de Symbotic ↗</a>':acs?'<a href="./reports/ACS.MC/index.html#report-documents" target="_blank" rel="noopener noreferrer">Fuentes de ACS ↗</a>':caterpillar?'<a href="./reports/CAT/index.html#report-documents" target="_blank" rel="noopener noreferrer">Fuentes de Caterpillar ↗</a>':cloudflare?'<a href="./reports/NET/index.html#report-documents" target="_blank" rel="noopener noreferrer">Fuentes de Cloudflare ↗</a>':nvidia?'<a href="./reports/NVDA/index.html#report-documents" target="_blank" rel="noopener noreferrer">Fuentes de NVIDIA ↗</a>':netflix?'<a href="./reports/NFLX/index.html#report-documents" target="_blank" rel="noopener noreferrer">Fuentes de Netflix ↗</a>':duol?'<a href="./reports/DUOL/index.html#report-documents" target="_blank" rel="noopener noreferrer">Fuentes de Duolingo ↗</a>':standaloneArchives&&isAmazonEdition(v)?'<a href="./reports/AMZN/index.html#report-documents" target="_blank" rel="noopener noreferrer">Fuentes de Amazon ↗</a>':thesisDocumentList(v.ticker,officialDocuments.get(v.ticker),standaloneArchives))+'</td>'+
   '<td>'+(row.pendingStudy?"":'<a class="smallbtn" href="'+(zegona?'./reports/ZEG.L/index.html':mpMaterials?'./reports/MP/index.html':aep?'./reports/AEP/index.html':cms?'./reports/CMS/index.html':xe?'./reports/XE/index.html':dte?'./reports/DTE/index.html':moog?'./reports/MOG.A/index.html':firstEnergy?'./reports/FE/index.html':vistra?'./reports/VST/index.html':vista?'./reports/VIST/index.html':nabtesco?'./reports/6268/index.html':harmonic?'./reports/6324/index.html':asts?'./reports/ASTS/index.html':novanta?'./reports/NOVT/index.html':symbotic?'./reports/SYM/index.html':acs?'./reports/ACS.MC/index.html':caterpillar?'./reports/CAT/index.html':cloudflare?'./reports/NET/index.html':nvidia?'./reports/NVDA/index.html':netflix?'./reports/NFLX/index.html':duol?'./reports/DUOL/index.html':isAmazonEdition(v)?'./reports/AMZN/index.html':isMetaEdition(v)?'./reports/META/index.html':isMicrosoftEdition(v)?'./reports/MSFT/index.html':isAdobeEdition(v)?'./reports/ADBE/index.html':isRklbEdition(v)?'./reports/RKLB/index.html':isPltrEdition(v)?'./reports/PLTR/index.html':'./index.html?view=thesis&amp;ticker='+encodeURIComponent(v.ticker))+'" target="_blank" rel="noopener noreferrer" aria-label="Abrir análisis de '+esc(v.ticker)+' en nueva pestaña">'+(v.record?"Abrir análisis":row.screen?"Ver modelo":"Ver ficha")+'</a>')+
   '<small class="smallline" title="'+esc(v.status)+'">'+esc(v.status)+'</small></td></tr>';
 }).join("");
}
export function publicThesisDetail(r,l){
 const horizon=esc(l?"2031":r.targetDate?.slice(0,4)||"2031");
 const historicalReview=isValuationUnderReview(r);
 const local=k=>historicalReview?r[k+"Cagr"]:l?.[k]??r[k+"Cagr"];
 const scenarios=["bear","base","bull"].map((key,index)=>
  '<div class="scenario-tile"><span class="label">'+["Bajista","Central","Alcista"][index]+'</span>'+
  '<strong>'+money(r[key+"Target"],r)+'</strong><span>CAGR '+percent(local(key))+'</span></div>').join("");
 return '<article class="panel"><div class="panel-top"><div><span class="label">'+esc(r.ticker)+' · '+esc(r.market||"Mercado sin verificar")+'</span><h3>'+esc(r.company)+'</h3></div>'+
  '<span class="status-chip">Ficha pública · '+esc(publicValuationLabel(r))+'</span></div>'+
  (r.businessActivity?'<p>'+esc(r.businessActivity)+'</p>':"")+
  '<p>'+esc(r.theme)+'</p><div class="metric-strip">'+
  '<div class="metric"><span>CAGR central '+horizon+'</span><strong>'+(historicalReview?'En revisión':percent(local("base")))+'</strong></div>'+
  '<div class="metric"><span>Precio registrado</span><strong>'+money(r.recordedPrice,r)+'</strong><small>'+esc(r.priceDate||"Sin fecha")+'</small></div>'+
  '<div class="metric"><span>Precio referencia estudio</span><strong>'+money(r.referencePrice,r)+'</strong><small>'+esc(r.referenceDate||r.priceDate||"Sin fecha")+'</small></div>'+
  '<div class="metric"><span>Precio para generar 15 % anual</span><strong>'+(historicalReview?'En revisión':money(r.priceFor15,r))+'</strong></div></div>'+
  '<p><strong>Estado de la tesis:</strong> '+esc(r.thesisStatus)+' · <strong>Revisión:</strong> '+esc(r.lastReview||"N/D")+' · <strong>Fecha del escenario:</strong> '+esc(r.studyDate||"N/D")+'</p>'+
  '<h3>Resumen del análisis</h3><p>'+esc(r.summary||"Sin resumen")+'</p></article>'+
  '<article class="panel"><h3>'+(historicalReview?'Escenarios históricos a 2031 · bajo revisión':'Escenarios documentados a '+horizon)+'</h3>'+(historicalReview?'<p>La valoración está bajo revisión. Estos escenarios se conservan como antecedentes y no son objetivos vigentes.</p>':'')+'<div class="scenario-grid">'+scenarios+'</div>'+
  (r.drivers?'<h3>Hipótesis y catalizadores</h3><p>'+esc(r.drivers)+'</p>':"")+
  (r.risks?'<h3>Riesgos</h3><p>'+esc(r.risks)+'</p>':"")+
  '<p><strong>Resultados (registro documental):</strong> '+esc(r.earningsRecord||"No documentados")+'</p>'+
  (isVistaEdition({ticker:r.ticker,record:r}) ?
   '<p class="small-note"><a href="./reports/VIST/index.html">Tesis completa de Vista Energy</a> · <a href="./reports/VIST/index.html#report-documents">Archivo documental</a>. Los precios, supuestos y tasas de retorno conservan la fecha de referencia del estudio.</p></article>' :
   '<p class="small-note">Esta vista es un extracto de la tesis original. El informe ejecutivo completo, con sus gráficas y anexos, todavía no está incorporado a esta web. CAGR, hipótesis y precios conservan sus fechas históricas; no hay actualización bursátil en tiempo real.</p></article>');
}
export function publicThesisCsv(rows,records,local,verifiedCloses=new Map()){
 // Preserve the original CSV for 2031-only views. Mixed exports identify each target date.
 const dates=rows.map(({issuer})=>local.has(issuer.ticker)?null:records.get(issuer.ticker)?.targetDate);
 const years=new Set(dates.map(date=>date?.slice(0,4)||"2031"));
 const dated=Array.from(years).some(y=>y!=="2031");
 const suffix=years.size>1?"":"_"+(years.values().next().value||"2031");
 return [["ticker","empresa","mercado","precio_registrado","fecha_precio","divisa","precio_referencia_estudio","bear"+suffix+"_cagr","central"+suffix+"_cagr","bull"+suffix+"_cagr","cagr_exito_extraordinario","precio_15pct","objetivo_central"+suffix,"estado","fecha_estudio","resultados_registrados","clasificacion","comentario_breve","ultimo_cierre_verificado","fecha_cierre_verificado","divisa_cierre","proximos_resultados_fecha","objetivo_exito_extraordinario","revision_precio","revision_resultados","estado_fecha_resultados","tipo_observacion_precio","estado_exito_extraordinario","motivo_exito_extraordinario",...(dated?["fecha_objetivo"]:[])],
  ...rows.map((row,index)=>{const v=thesisValues(row,records,local),q=observedPrice(v,verifiedCloses);
   return [v.ticker,v.company,v.market,v.price??"N/D",v.priceDate||"N/D",v.currency||"N/D",v.reference??"N/D",v.bear??"N/D",v.base??"N/D",v.bull??"N/D",v.extraordinary??"N/D",v.entry??"N/D",v.target??"N/D",v.status,v.date||"N/D",v.earnings||"N/D",v.classification,v.comment||"N/D",q?.close??"N/D",q?.session||"N/D",q?.currency||"N/D",v.nextEarnings||"N/D",v.historicalReview?"N/D":v.record?.extraordinaryTarget??"N/D",q?.reviewed||"N/D",v.record?.nextEarningsReviewedDate||"N/D",v.nextEarnings?(v.record?.nextEarningsStatus||"confirmed"):"N/D",q?.kind||"N/D",num(v.extraordinary)?"Sensibilidad":v.extraordinaryLabel||"N/D",v.extraordinaryNote||"N/D",...(dated?[dates[index]||"N/D"]:[])];
  })];
}

export function publicResearchRows(catalogRows,records,{query="",sort="base",ascending=false,studyList=[],onlyStudy=false,onlyDossiers=false}={}){
 const all=new Map(catalogRows.map(row=>[row.issuer.ticker,row]));
 for(const r of records.values())if(!all.has(r.ticker))all.set(r.ticker,{issuer:{ticker:r.ticker,company:r.company,market:r.market,currency:r.currency,sector:r.theme},screen:null});
 const members=new Set();
 for(const issuer of studyList){
  members.add(issuer.ticker);
  if(!all.has(issuer.ticker))all.set(issuer.ticker,{issuer,screen:null,pendingStudy:true});
 }
 if(onlyStudy)for(const ticker of all.keys())if(!members.has(ticker))all.delete(ticker);
 if(onlyDossiers)for(const ticker of all.keys())if(!records.has(ticker))all.delete(ticker);
 const q=String(query).trim().toUpperCase();
 // Prefer an exact symbol within the active list (e.g. NET vs Netflix).
 if(q&&all.has(q))return [all.get(q)];
 const rows=[...all.values()].filter(({issuer})=>{
  if(!q||issuer.ticker.includes(q))return true;
  const name=records.get(issuer.ticker)?.company||issuer.company||"";
  return name.toUpperCase().includes(q);
 });
 return orderedThesisRows(rows,records,new Map(),sort,ascending);
}
