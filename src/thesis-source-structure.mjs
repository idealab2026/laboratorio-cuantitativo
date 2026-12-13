import {renderThesisLatex} from "./thesis-latex.mjs?v=8409af78cfed";
/* MIDAS · Recover semantic structure from approved source_text.
   All financial cells below are transcribed from the original source, not inferred. */
const esc=x=>String(x??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const val=x=>String(x??"").trim();
const num=x=>/^[+−\-±()]?[\d.,]+\s*(?:%|USD|BUSD|MUSD|B|M|×|x)?\)?$/iu.test(val(x));
const layouts=[
 ["ADBE","Concepto|Bear|Base|Bull","Archivo v1.2 · LEGACY, no valoración vigente",5,15,"numbers"],
 ["ADBE","Escenario|EV/FCF IDC|Target FY2031|CAGR 5a|P15 entrada","Escenarios canónicos FY2031 · v1.3.4",3,3,"numbers"],
 ["META","Proyección/escenario|Bear C|Base B|Bull A","Escenarios económicos FY2031",5,16,"numbers"],
 ["META","Puente FY2031 Base · BUSD|Importe","Puente de caja FY2031 · Base",7,15,"numbers"],
 ["META","Sensibilidad Base|Resultado FY2031","Sensibilidades económicas Base",5,12,"numbers"],
 ["META","Ruta de invalidación|Cambio adversarial|Precio FY2031","Rutas de invalidación",3,8,"risk"],
 ["META","Indicador tras nuevos resultados|Por qué importa / vínculo con modelo","Indicadores de seguimiento",5,12,"prose"],
 ["META","Estado/modelo|Base FY2031|CAGR precio|Interpretación","Thesis Delta · histórica frente a canónica",3,8,"history"]
];
function table(title,heads,rows,editorial=false){
 if(editorial)return editorialTable(title,heads,rows);
 return '<div class="thesis-source-table-wrap thesis-source-semantic-table"><table class="thesis-source-table">'+
 '<caption>'+esc(title)+'</caption><thead><tr>'+heads.map(h=>'<th scope="col">'+esc(h)+'</th>').join("")+'</tr></thead><tbody>'+
 rows.map(row=>'<tr>'+row.map((x,i)=>i?'<td>'+esc(x)+'</td>':'<th scope="row">'+esc(x)+'</th>').join("")+'</tr>').join("")+'</tbody></table></div>';
}
function editorialTable(title,heads,rows){
 const indices=heads.map((_,i)=>i);
 const numericColumns=indices.map(i=>
   rows.some(row=>num(row[i]))&&rows.every(row=>num(row[i])||/^(?:N\/D|N\/M|—)$/.test(row[i]))
 );
 const render=(columns,kind,heading=title)=>{
  const printOnly=kind===" thesis-table-print";
  const attrs=printOnly?"":' tabindex="0" role="region" aria-label="'+esc(heading)+'"';
  const cells=columns.map(i=>'<th scope="col">'+esc(heads[i])+'</th>').join("");
  const headingRow='<tr class="thesis-table-print-title"><th scope="colgroup" colspan="'+columns.length+'">'+esc(heading)+'</th></tr>';
  const content=rows.map(row=>'<tr>'+columns.map(i=>{
   const value=editorialInline(row[i]);
   if(i===0)return '<th scope="row">'+value+'</th>';
   return numericColumns[i]?'<td class="thesis-source-number">'+value+'</td>':'<td>'+value+'</td>';
  }).join("")+'</tr>').join("");
  return '<div class="thesis-source-table-wrap thesis-source-semantic-table'+kind+'"'+attrs+'><table class="thesis-source-table">'+
   '<thead>'+headingRow+'<tr>'+cells+'</tr></thead><tbody>'+content+'</tbody></table></div>';
 };
 const label='<h4 class="thesis-table-heading">'+esc(title)+'</h4>';
 if(indices.length<=6)return label+render(indices,"");
 const values=indices.slice(1);
 const pages=[];
 for(let start=0;start<values.length;start+=5){
  const heading=title+" · panel "+(pages.length+1)+" de "+Math.ceil(values.length/5);
  pages.push(render([0,...values.slice(start,start+5)]," thesis-table-print",heading));
 }
 return label+render(indices," thesis-table-screen")+pages.join("");
}
function matrix(lines,i,ticker){
 for(const [issuer,header,title,min,max,kind] of layouts){
  if(ticker!==issuer)continue;
  const heads=header.split("|"),w=heads.length;
  if(!heads.every((h,k)=>val(lines[i+k])===h))continue;
  const rows=[];let j=i+w;
  while(j+w<=lines.length&&rows.length<max){
   const cells=lines.slice(j,j+w).map(val),others=cells.slice(1);
   if(cells.some(x=>!x)||cells[0].length>105||others.some(x=>x.length>190))break;
   const ok=kind==="numbers"?others.every(num):
    kind==="risk"?/USD/.test(others[1]):
    kind==="prose"?others[0].length>12:
    num(others[0])&&/%/.test(others[1])&&others[2].length>5;
   if(!ok)break;rows.push(cells);j+=w;
  }
  if(rows.length>=min)return {next:j,kind:"matrix",rows:rows.length,html:table(title,heads,rows)};
 }
 return null;
}
function pltrConclusion(lines,i,ticker){
 if(ticker!=="PLTR"||val(lines[i])!=="Calidad del negocio")return null;
 const labels=["Calidad del negocio","Calidad de la acción al precio de referencia","Target Base","CAGR Base","P15","Postura MIDAS","Principal razón por la que podríamos estar equivocados"];
 const rows=[];let j=i;
 for(const label of labels){
  while(j<lines.length&&!val(lines[j]))j++;
  if(val(lines[j])!==label)return null;
  j++;while(j<lines.length&&!val(lines[j]))j++;
  const t=val(lines[j]);if(!t||t.length>2000)return null;
  rows.push([label,t]);j++;
 }
 return {next:j,kind:"definition",html:'<dl class="thesis-source-verdict-grid">'+
 rows.map(([a,b])=>'<div><dt>'+esc(a)+'</dt><dd>'+esc(b)+'</dd></div>').join("")+'</dl>'};
}
function metaRisks(lines,i,ticker){
 if(ticker!=="META"||val(lines[i])!=="Ocho riesgos que condicionan el valor")return null;
 const rows=lines.slice(i+1,i+9).map(val);
 if(rows.length!==8||!rows.every((x,k)=>x.startsWith((k+1)+". ")))return null;
 return {next:i+9,kind:"risks",html:'<section class="thesis-source-risk-set"><h4>Ocho riesgos que condicionan el valor</h4><ol>'+
 rows.map(t=>{const m=t.match(/^\d+\.\s+(.+?)\s{2,}(.+)$/u);
 return '<li><strong>'+esc(m?.[1]||t.replace(/^\d+\.\s*/,""))+'</strong>'+(m?'<p>'+esc(m[2])+'</p>':"")+'</li>';}).join("")+'</ol></section>'};
}
function catRisks(lines,i,ticker){
 if(ticker!=="CAT"||val(lines[i])!=="Riesgo Valoración cualitativa Señal y respuesta")return null;
 let j=i+1;while(j<lines.length&&j<i+35&&!/^Los compromisos también pueden consumir liquidez:/iu.test(val(lines[j])))j++;
 if(j===lines.length||j>=i+35)return null;
 const body=lines.slice(i+1,j).map(val).filter(Boolean).join(" ");
 const labels=["Conversión de backlog","Ciclo y canal","Capacidad e inversión","Precio y múltiplo","Crédito y financiación","Tarifas y ejecución","Tecnología y competencia"];
 const positions=labels.map(x=>body.indexOf(x));
 if(positions.some((v,k)=>v<0||(k&&v<=positions[k-1])))return null;
 return {next:j,kind:"risks",html:'<section class="thesis-source-risk-set"><h4>Riesgos y señales de invalidación</h4><div class="thesis-source-risk-cards">'+
 labels.map((label,k)=>'<article><h5>'+esc(label)+'</h5><p>'+esc(val(body.slice(positions[k]+label.length,positions[k+1])))+'</p></article>').join("")+
 '</div><small>Transcripción de la tabla del documento original, con celdas partidas entre líneas.</small></section>'};
}
function adobeAuditedSeries(lines,i,ticker){
 if(ticker!=="ADBE"||!val(lines[i]).startsWith("FY2021 · EV "))return null;
 const pattern=/^(FY202[1-5]) · EV ([\d.]+,\d+) MUSD · FCF IDC ([\d.]+,\d+) MUSD · EV\/FCF IDC (\d+,\d+×)\.$/u;
 const rows=[];
 for(const year of ["FY2021","FY2022","FY2023","FY2024","FY2025"]){
  const match=val(lines[i+rows.length]).match(pattern);
  if(match?.[1]!==year)return null;
  rows.push(match.slice(1));
 }
 return {next:i+rows.length,kind:"matrix",rows:rows.length,html:table(
  "Serie FY2021–FY2025 auditada · QA-09",["Ejercicio","EV (MUSD)","FCF IDC (MUSD)","EV/FCF IDC"],rows)};
}
function pipeTable(lines,i,ticker,editorial=false,caption=null){
 // The two reviewed HIMS management matrices require 7/8 columns.
 // Do not widen unrelated source tables or infer cells.
 const managementWide=ticker==="HIMS"&&(/^\| Ejecutivo \| Salario USD \| Acciones\/opciones concedidas USD \|/.test(val(lines[i]))||/^\| Período \| CFO MUSD \| CapEx total MUSD \|/.test(val(lines[i])));
 const maxCols=editorial?Infinity:managementWide?8:6;
 const rows=[];
 let j=i;
 while(j<lines.length&&(editorial||rows.length<30)){
  const line=val(lines[j]);
  if(!line.startsWith("|")||!line.endsWith("|"))break;
  const body=line.slice(1,-1);
  const cells=editorial?body.split(/(?<!\\)\|/u).map(cell=>val(cell.replace(/\\\|/gu,"|"))):body.split("|").map(val);
  if(cells.length<2||cells.length>maxCols||((!editorial||!rows.length)&&cells.some(cell=>!cell))||(rows.length&&cells.length!==rows[0].length))break;
  rows.push(cells);
  j++;
 }
 if(rows.length<2)return null;
 const firstData=editorial&&rows[1].every(cell=>/^:?-{3,}:?$/.test(cell))?2:1;
 if(rows.length<=firstData)return null;
 const [first,second]=rows[0];
 const titles={
  "Escenario|Valor por acción en 2031":"Valoración por escenarios",
  "Entrada compatible con el escenario central|P10":"Precios de entrada por retorno exigido",
  "Motor|Evidencia actual y mecanismo":"Motores de crecimiento y evidencia",
  "Ámbito|Alternativa documentada":"Comparación competitiva",
  "ID|Naturaleza, dato y cálculo":"Datos, cálculos y fuentes",
  "Comparación|Cifra reproducida":"Comparación de tamaño de mercado",
  "Puente Q3 2025 a Q3 2026|Cambio, MUSD":"Variación interanual de resultados",
  "Responsable|Hecho documentado":"Equipo directivo y criterios de evaluación",
  "Ejercicio|Guía anual de referencia y fecha, MUSD":"Cumplimiento histórico del guidance de EBITDA ajustado",
  "Ejecutivo|Salario USD":"Remuneración y propiedad accionarial",
  "Período|CFO MUSD":"Conversión de caja y remuneración por acción",
  "Caja mínima supuesta|Financiación bruta Base/A en 2027":"Liquidez y financiación",
  "Hipótesis o resultado en 2031|Bajista condicionado":"Hipótesis y resultados por escenario",
  "Puente central a 2031|MUSD, salvo precio":"Puente de valoración central",
  "Puente del múltiplo central|Veces":"Construcción del múltiplo central",
  "Escenario|Precio 2031 USD":"Objetivos, rentabilidad y precio de entrada",
  "Año|Crecimiento":"Trayectoria operativa",
  "Año|Ventas":"Proyección de resultados y flujos",
  "Año|CapEx total":"Inversión y flujo de caja",
  "Año|Caja final":"Caja, deuda y acciones",
  "Año|Equity bruto":"Financiación mediante capital",
  "Año|Deuda nueva bruta":"Financiación mediante deuda",
  "Año|EBIT":"Conciliación del flujo normalizado",
  "Año|D&A":"Flujo histórico y múltiplos",
  "Escenario|Ancla":"Múltiplos por escenario",
  "Escenario|EV":"Puente de valor de empresa a precio por acción",
  "Escenario|P10":"Precios de entrada",
  "WACC|g":"Sensibilidad del DCF",
  "Escenario|PV transición":"Contraste DCF por escenario",
  "Política|Suelo caja":"Estrés de reestructuración",
  "Caso|Estado":"Sensibilidad de financiación",
  "Mes|Caja cierre":"Calendario mensual de liquidez",
  "Riesgo material|Probabilidad cualitativa / severidad":"Riesgos e indicadores de invalidación",
  "Grupo|Documentos principales":"Fuentes documentales"
 };
 const title=caption||(ticker==="HIMS"?titles[first+"|"+second]:null)||"Datos y métricas";
 return {next:j,kind:"matrix",rows:rows.length-firstData,html:table(title,rows[0],rows.slice(firstData),editorial)};
}
function himsMonitoring(lines,i,ticker){
 if(ticker!=="HIMS"||!val(lines[i]).startsWith("1. Margen y mezcla:"))return null;
 const labels=["Margen y mezcla:","G&A:","Clientes:","Liquidez:","Capital productivo:","Regulador y proveedores:"];
 const items=lines.slice(i,i+labels.length).map(val);
 if(items.length!==labels.length||items.some((line,k)=>!line.startsWith((k+1)+". "+labels[k])))return null;
 return {next:i+items.length,kind:"sequence",html:'<ol class="thesis-source-list">'+items.map(line=>'<li>'+esc(line.replace(/^\d+\.\s+/,""))+'</li>').join("")+'</ol>'};
}
export const semanticBlock=(lines,i,ticker,editorial=false)=>himsMonitoring(lines,i,ticker)||pipeTable(lines,i,ticker,editorial)||matrix(lines,i,ticker)||adobeAuditedSeries(lines,i,ticker)||pltrConclusion(lines,i,ticker)||metaRisks(lines,i,ticker)||catRisks(lines,i,ticker);

export const editorialBoundary=line=>/^(?:####\s+|Tabla\s+—\s+|Fuentes\s+—\s+|```(?:latex|calculo)$)/u.test(line);

function equation(line){
 return line.split(/(_\{[^{}]+\}|\^\{[^{}]+\}|\[[A-Z][A-Z0-9_-]{1,39}\])/u).map((token,i)=>{
  if(i%2){
   if(token.startsWith("["))return esc(token);
   const tag=token.startsWith("_")?"sub":"sup";
   return "<"+tag+">"+esc(token.slice(2,-1))+"</"+tag+">";
  }
  return esc(token).replace(
   /(?<![\p{L}\d.,])[-−+]?\d+(?:[.,]\d+)*(?:[ \u00a0]*(?:%|MUSD|BUSD|USD|×))?(?![\p{L}\d.,])/gu,
   value=>'<span class="thesis-source-number">'+value+'</span>'
  );
 }).join("");
}
export function editorialBlock(lines,i,ticker){
 const line=lines[i];
 const heading=line.match(/^####\s+(.+)$/u);
 if(heading)return {next:i+1,html:'<h4 class="thesis-source-subheading">'+esc(heading[1])+'</h4>'};
 const caption=line.match(/^Tabla\s+—\s+(.+)$/u);
 if(caption)return pipeTable(lines,i+1,ticker,true,caption[1]);
 const sources=line.match(/^Fuentes\s+—\s+(.+)$/u);
 if(sources)return {next:i+1,html:'<p class="thesis-source-links">'+esc(sources[1])+'</p>'};
 const latex=line==="```latex";
 if(!latex&&line!=="```calculo")return null;
 const end=lines.indexOf("```",i+1);
 if(end<0){
  if(latex)throw Error("Falta el cierre de un bloque LaTeX de la tesis");
  return null;
 }
 const items=lines.slice(i+1,end).filter(Boolean).map(step=>latex
  ?'<li class="thesis-math-display"><div class="thesis-math-scroll" tabindex="0">'+renderThesisLatex(step,true)+'</div></li>'
  :"<li>"+equation(step)+"</li>"
 );
 return {next:end+1,html:items.length?'<ul class="thesis-equations">'+items.join("")+'</ul>':""};
}
const exact={
 HIMS:["Retribución comparada y exposición económica de la dirección","Trayectoria del CTO: comprobar también los resultados desfavorables","Contrapesos de gobierno y sucesión","Prueba de ejecución financiera: caja por acción antes y después de SBC","Asignación de capital: Eucalyptus como prueba verificable","Evaluación conjunta y diligencia pendiente","Equipo directivo: capacidad relevante y prueba pendiente", "Gobierno e incentivos", "Huberman: separar consejero, asesor y proveedor de publicidad", "Ejecución y asignación de capital", "Cálculos y datos del análisis directivo", "Cálculos y alcance de las comparaciones de precio", "Límites de comparabilidad", "Ventaja competitiva que debe demostrarse", "Competencia y motores que pueden crear valor", "Hormonas: actualización regulatoria del 2 de diciembre", "Lo que el ARPU no permite concluir", "G&A es la principal exigencia del escenario central", "Compromisos, arrendamientos y divisas", "Bajista: el residual requiere una trayectoria de financiación", "Definición del flujo y puente al valor del accionista", "Historia y comparables: dos observaciones no definen una normalidad", "Cómo se llega a aproximadamente 17 veces", "Derecho convertible y cobertura del alcista", "Contraste DCF: la discrepancia reduce la convicción", "Tesis contraria: qué tendría que demostrar el caso favorable", "Fuentes y evidencia reproducible"],
 META:["Publicidad como motor de caja","Opcionalidad, no flujo asegurado","Reality Labs y capacidad de reinversión","IDC: referencia histórica, no target automático","Por qué el valor terminal domina","Fuentes y trazabilidad principal"],
 PLTR:["U.S. Commercial","U.S. Government","Escenarios FY2031","Umbrales de precio desde el Target Base"],
 CAT:["Calidad financiera y ciclo industrial","Conversión de beneficios en caja","Management y asignación de capital","Valoración IDC y estructura financiera","Escenarios y control de reinversión","Riesgos y señales que cambiarían la tesis"],
 ADBE:["FUENTES PRINCIPALES Y WORKPAPERS","INTERPRETACIÓN PARA EL COMITÉ"]
};
export function semanticHeading(line,ticker){
 const t=val(line);if(!t||t.length>140)return 0;
 if(/^\d{1,2}[A-Z]?(?:\.\d+)?[.)]\s+\S/iu.test(t))return 3;
 if(t.length<115&&/^[A-ZÁÉÍÓÚÑ0-9\s·:—–/\-()]+$/u.test(t)&&t.split(/\s+/).length<=13&&!/\bUSD\b/.test(t))return 3;
 if((exact[ticker]||[]).includes(t))return 4;
 return 0;
}
export const runningHeader=(text,ticker)=>ticker==="CAT"&&/^Análisis 21 octubre 2026 \| Publicación 22 octubre 2026 \| Investigación privadaMIDAS \| CAT \| Investment Research$/.test(val(text));
const emphasis=/^(PUBLICACIÓN v[\d.]+|OMISIÓN MATERIAL CORREGIDA|INCENTIVOS 2026|BASE ÚNICO ECONÓMICO|BASE PRUDENTE[^:]{0,70}|BEAR CONDICIONADO[^:]{0,70}|BULL CONDICIONADO[^:]{0,70}|FÓRMULAS DE CONTROL[^:]{0,70}|DECISIÓN ECONÓMICA AUTORIZADA[^:]{0,75}|THESIS DELTA[^:]{0,55}|ESTADO FORMAL|CONCLUSIÓN PARA COMITÉ|Juicio para el Comité|Fuente[s]?|Riesgos prioritarios a monitorizar|Próximo punto de control|LÍMITES Y GOBIERNO|REPRODUCIBILIDAD \/ EVIDENCIA)\s*:\s*(.+)$/iu;
function editorialInline(text){
 const inline=/`([^`]+)`|\\\(([\s\S]+?)\\\)|\*\*([^*]+)\*\*/g;
 let end=0,output="";
 for(const token of text.matchAll(inline)){
  output+=esc(text.slice(end,token.index));
  const [whole,code,latex,strong]=token;
  if(code!==undefined)output+="<code>"+esc(code)+"</code>";
  else if(latex!==undefined)output+='<span class="thesis-math-inline">'+renderThesisLatex(latex)+"</span>";
  else output+="<strong>"+editorialInline(strong)+"</strong>";
  end=token.index+whole.length;
 }
 return output+esc(text.slice(end));
}
export function semanticParagraph(source,editorial=false){
 const t=val(source),m=t.match(emphasis);
 if(m)return '<p class="thesis-source-paragraph thesis-source-labelled"><strong>'+esc(m[1])+':</strong> '+(editorial?editorialInline(m[2]):esc(m[2]))+'</p>';
 if(t.includes("Referencia externa omitida en edición pública")&&t.length<210)return '<p class="thesis-source-reference">'+esc(t)+'</p>';
 return '<p class="thesis-source-paragraph">'+(editorial?editorialInline(t):esc(t))+'</p>';
}

