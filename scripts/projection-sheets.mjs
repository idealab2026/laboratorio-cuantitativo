// Build Sheets API requests for NEW tabs on a private copy. No network, ACL or ledger writes.
import {evaluateCohort} from "../src/thesis-projection.mjs";
import {readFileSync} from "node:fs";
import {pathToFileURL} from "node:url";

const number=(pattern,type="NUMBER")=>({type,pattern});
const pct=number("0.00%;[Red](0.00%);0.00%","PERCENT"), usd=number("#,##0.00;[Red](#,##0.00);0.00");
const mult=number('0.00"×"'), day=number("dd mmm yy","DATE"), years=number("0.000");
const dateValue=iso=>Date.parse(iso+"T00:00:00Z")/86400000+25569;
const color=hex=>Object.fromEntries(["red","green","blue"].map((k,i)=>[k,parseInt(hex.slice(i*2,i*2+2),16)/255]));
const styles={title:["102C42","FFFFFF",14],band:["175463","FFFFFF",10],
  label:["DBE9EE","19394E",10],note:["EDF5F6","315967",10],
  editable:["E8F0FE","0B5197",10],result:["E0F3EC","075748",10]};
function cell(value,kind,format) {
  const numeric=typeof value==="number";
  const formula=typeof value==="string"&&value.startsWith("=");
  const [bg,ink,size]=styles[kind]??[null,"1A344A",10];
  const f={verticalAlignment:"MIDDLE",wrapStrategy:"WRAP",
    textFormat:{fontFamily:"Arial",fontSize:size,bold:["title","band","result","label"].includes(kind),foregroundColor:color(ink)}};
  if(bg)f.backgroundColor=color(bg);
  if(format)f.numberFormat=format;
  if(value==null)return {userEnteredFormat:f};
  if(numeric&&!Number.isFinite(value))throw Error("Non-finite cell");
  return {userEnteredFormat:f,userEnteredValue:numeric?{numberValue:value}:formula?{formulaValue:value}:{stringValue:String(value)}};
}
function tab(id,title,widths,freeze=1) {
  const rows=[],heights=[],merges=[];
  function add(data,formats=[],kind="",height=32){
    const values=Array.from({length:widths.length},(_,j)=>{
      const v=data[j];
      return v&&typeof v==="object"?v:cell(v,kind,formats[j]);
    });
    rows.push({values});heights.push(height);
  }
  function line(text,kind="note",height=36) {
    // Merged headers never cross a frozen column.
    const pos=rows.length;
    add([text],[],kind,height);
    merges.push({mergeCells:{range:{sheetId:id,startRowIndex:pos,endRowIndex:pos+1,
      startColumnIndex:0,endColumnIndex:widths.length},mergeType:"MERGE_ALL"}});
  }
  function build(index){
    const dimension=(dimension,startIndex,endIndex,pixelSize)=>({updateDimensionProperties:{
      range:{sheetId:id,dimension,startIndex,endIndex},properties:{pixelSize},fields:"pixelSize"}});
    const requests=[{addSheet:{properties:{sheetId:id,title,index,gridProperties:{
      rowCount:rows.length+3,columnCount:widths.length,hideGridlines:true,frozenRowCount:freeze}}}},
      {updateCells:{start:{sheetId:id,rowIndex:0,columnIndex:0},rows,fields:"userEnteredValue,userEnteredFormat"}},
      ...merges,...widths.map((w,j)=>dimension("COLUMNS",j,j+1,w))];
    for(let i=0;i<heights.length;){
      let j=i+1;
      while(j<heights.length&&heights[j]===heights[i])j++;
      requests.push(dimension("ROWS",i,j,heights[i])); i=j;
    }
    return requests;
  }
  return {add,line,build};
}
const input=(value,nf)=>cell(value,"editable",nf);
const result=(formula,nf)=>cell(formula,"result",nf);
const ifNum=(addr,expr)=>'=IF(ISNUMBER('+addr+');'+expr+';"")';
const labels=["Bajista","Central","Alcista","Extraordinario"];
const fmtTests=["Último","Media","Mediana","Mediana 4T"];
const col=i=>String.fromCharCode(65+i);
function safeText(value){
  if(typeof value!=="string"||/^\s*[=+@-]/.test(value))throw Error("Texto no válido");
  return value;
}
function auditSheet(records, id){
  const sheet=tab(id,"Contraste",[119,165,112,117,118,124,120,128,119,127],2);
  sheet.line("07     /     Contraste de mercado y expectativas implícitas","title",46);
  sheet.line("Cada bloque mantiene constantes el precio inicial y el plazo. Las equivalencias usan el balance y las acciones del escenario central del piloto. Las tasas excluyen dividendos.","note",42);
  let base=6, row=3;
  const links=[];
  for(const [i,r] of records.entries()){
    const n=base, f=i+4, b=r.benchmark, s=r.cases[1];
    links.push({n,f,s,r});
    base+=r.cases.length;
    if(!b)continue;
    if(![b.price,b.target,b.multiple,b.amount].every(x=>Number.isFinite(x)&&x>0) ||
       s.rights?.length || !s.viable || !(s.metric>0))throw Error("Revisar el contraste externo");
    const url=new URL(b.url);
    if(url.protocol!=="https:"||!["docs.google.com","drive.google.com","github.com","www.sec.gov"].includes(url.hostname))
      throw Error("Falta la fuente del contraste");
    const label=safeText(b.label), metric=safeText(b.metric), first=row+2;
    sheet.line(r.ticker+"     /     "+label+" frente a MIDAS     ·     Cinco años exactos en "+r.currency,"band");
    sheet.add(["Fuente","Criterio","Inicio","Objetivo","CAGR 5 años","EV equivalente","EV / "+r.metric,"EV / "+metric,"Entrada exigida","Δ objetivo¹"],[],"label",45);
    const indicator="Escenarios!C"+n,cash="Escenarios!D"+n,shares="Escenarios!E"+n,ref="C"+(first+6);
    const options=[
      [label,"Objetivo publicado",b.target],
      ["MIDAS","Mismo EV / "+metric,"=("+ref+"*E"+(first+6)+"+"+cash+")/"+shares],
      ["MIDAS","Mercado",ifNum("Escenarios!H"+n,"Escenarios!H"+n)],
      ["MIDAS","Múltiplo de prueba",ifNum("Escenarios!P"+n,"Escenarios!P"+n)],
      ["MIDAS","Flujos descontados",ifNum("Escenarios!I"+n,"Escenarios!I"+n)]
    ];
    for(const [k,[origin,method,target]] of options.entries()){
      const a=first+k, value=expr=>ifNum("D"+a,expr);
      sheet.add([origin,method,k?"=C"+first:input(b.price,usd),target,
        value("(D"+a+"/C"+a+")^(1/5)-1"),value("D"+a+"*"+shares+"-"+cash),
        value("F"+a+"/"+indicator),value("F"+a+"/"+ref),
        value("D"+a+"/(1+Comparativa!B3)^5"),value("D"+a+"-D"+first)],
        [,,usd,usd,pct,usd,mult,mult,usd,usd],k===2?"result":"",35);
    }
    sheet.line("¹ Diferencia por acción respecto al objetivo externo. Su múltiplo equivalente con cifras de MIDAS puede diferir del publicado. Mantener el múltiplo sobre otro indicador cambia la valoración.","note",43);
    sheet.add([r.ticker,"Plan central · "+metric,b.amount,"EV / "+metric+" externo",b.multiple,"Cuentas en M","Divisa",r.currency,
      '=HYPERLINK("'+url.href.replaceAll('"','%22')+'";"Ver fuente")'],[,,usd,,mult],"label",41);
    sheet.line(r.ticker+"     /     "+safeText(b.source),"note",42);
    row=first+8;
  }
  sheet.line("Valor económico al inicio y DCF inverso     /     Escenario central","band");
  sheet.line("El cálculo utiliza el balance inicial y los flujos fechados hasta la salida. Se despeja el primer flujo perpetuo compatible con el cierre, manteniendo el WACC, el crecimiento y los flujos explícitos. Un blanco indica datos insuficientes.","note",46);
  sheet.add(["Empresa","Cierre de partida","Caja neta hoy","Títulos hoy","VA intermedio","EV hoy · DCF","DCF por acción","EV salida exigido","FCFF exigido","Exigido / plan"],[],"label",48);
  row+=3;
  const series=[];
  let next=row+records.length+2;
  for(const {n,f,s,r} of links){
    const t=s.today, a=row++, start="Fuentes!C"+f, years="Fuentes!F"+f, w="Continuidad!C"+n;
    if(!t||!s.dcf||!s.viable){sheet.add([r.ticker,"=Fuentes!E"+f],[,usd]);continue;}
    if(t.rights?.length)throw Error("Usar el motor para los derechos de hoy");
    const begin=next;
    for(const [date,amount] of t.flows){
      const k=next++;
      series.push([r.ticker,dateValue(date),amount,"=(B"+k+"-"+start+")*4/1461","=C"+k+"/(1+"+w+")^D"+k]);
    }
    const factor="(1+"+w+")^"+years, ev="Escenarios!G"+n;
    const valid=expr=>ifNum(ev,expr);
    const requested="(H"+a+"-Continuidad!Q"+n+")*(1+"+w+")^Continuidad!E"+n+"*("+w+"-Continuidad!D"+n+")";
    sheet.add([r.ticker,"=Fuentes!E"+f,t.netCash,t.shares,"=SUM(E"+begin+":E"+(next-1)+")",
      valid("E"+a+"+"+ev+"/"+factor),valid("IF(F"+a+"+C"+a+">0;(F"+a+"+C"+a+")/D"+a+';"")'),
      valid("(B"+a+"*D"+a+"-C"+a+"-E"+a+")*"+factor),valid("IF("+requested+">0;"+requested+';"")'),
      ifNum("I"+a,"I"+a+"/Continuidad!P"+n)],[,usd,usd,usd,usd,usd,usd,usd,usd,pct],"result",38);
  }
  sheet.line("Flujos intermedios utilizados     /     Millones de la divisa del expediente","band");
  sheet.add(["Empresa","Fecha","FCFF","Años","Valor actual"],[],"label",34);
  for(const line of series)sheet.add(line,[,day,usd,years,usd]);
  for(const {r,s} of links)if(!s.today||!s.dcf||!s.viable)
    sheet.line(r.ticker+"     /     "+(r.gap||"Pendiente de conciliar los flujos intermedios y el balance de partida."),"note",42);
  return sheet;
}

export function buildTabs(records,firstId=946100){
  const checked=evaluateCohort(records);
  if(!records.length||!Number.isSafeInteger(firstId)||firstId<1)throw Error("Faltan datos o identificador");
  const board=tab(firstId,"Comparativa",[100,116,111,113,106,108,116,105,110,110,113,120],5);
  const plans=tab(firstId+1,"Escenarios",[95,125,108,111,112,114,106,112,116,110,108,121,112,110,116,112],4);
  const flows=tab(firstId+2,"Continuidad",[95,125,91,92,90,...Array(10).fill(107),117,130,128,119,108],4);
  const history=tab(firstId+3,"Muestras",[103,122,135,105,114,100,103,103,101,108,101],3);
  const checks=tab(firstId+4,"Validacion",[110,116,97,...Array(8).fill(112)],4);
  const assumptions=tab(firstId+5,"Fuentes",[104,160,119,115,110,102,108,116,113,111,112],3);
  board.line("MIDAS     /     9.4.6     ·     Cotización y valor económico", "title",48);
  board.line("Piloto privado   ·   Escenarios del modelo, sin ratificación. Las pestañas desde Instrucciones conservan la plantilla de origen. Importes por acción en la divisa de cada ficha.", "note",40);
  board.add(["Exigencia",input(.15,pct),"Horizonte","Fechas reales","Retorno","Sin dividendos","Versión","9.4.6","Datos","Congelados","Revisión","Pendiente"],[],"label",36);
  board.line("01     /     Escenarios de cotización al horizonte     ·     El múltiplo de referencia se mantiene en los cuatro planes para aislar el efecto operativo.","band");
  board.add(["Empresa","Bajista","Central bolsa","Alcista","Extraord.","Central DCF","Múltiplo fijo¹","Objetivo bolsa","Valor DCF","Entrada exigida","Múltiplo base","Necesario"],[],"label",43);
  plans.line("02     /     Del negocio al precio por acción", "title",46);
  plans.line("Unidades en millones. Sumar caja excedentaria o restar deuda neta. Derechos adicionales por cantidad y precio de ejercicio en Fuentes. En azul, hipótesis editables de la copia.", "note",38);
  plans.line("La última columna modifica exclusivamente el múltiplo de prueba de Fuentes. El precio central queda intacto. Los planes se importan ya financiados.","band",36);
  plans.add(["Empresa","Escenario","Indicador","Caja neta","Acciones","EV mercado","EV por DCF","Precio bolsa","Precio DCF","CAGR bolsa","CAGR DCF","CAGR fijo¹","5 años bolsa","5 años DCF","EV a múltiplo fijo","Precio prueba"],[],"label",48);
  flows.line("03     /     Flujos descontados al cierre del horizonte","title",46);
  flows.line("Años posteriores a la salida. El primer flujo perpetuo se descuenta una sola vez. Las celdas vacías corresponden a años fuera de la transición.", "note",38);
  flows.line("La última columna compara el flujo perpetuo necesario para justificar el precio bursátil de salida con el presupuestado, con WACC y crecimiento estables.","band",38);
  flows.add(["Empresa","Escenario","WACC","g estable","Años",...Array.from({length:10},(_,i)=>"FCFF +"+(i+1)),"Primer FCFF perpetuo","VA explícito","VA residual","EV salida","FCFF exigido / plan"],[],"label",48);
  history.line("04     /     Múltiplos observados por publicación","title",45);
  history.line("Una fila por cierre. Se excluyen múltiplos sin denominador positivo. La columna de intensidad muestra CapEx pagado / flujo de operación cuando interviene en la regla.","note",40);
  history.add(["Empresa","Fecha","Indicador","Múltiplo","Intensidad","Comparable","P10","P25","Mediana","P75","P90"],[],"label",42);
  checks.line("05     /     Validación temporal del múltiplo", "title",45);
  checks.line("Resultados del corte importado, independientes de las pruebas manuales. Error absoluto medio (EAM) y sesgo en veces. Sesgo negativo significa infrapredicción. Los periodos se solapan.","note",44);
  checks.line("Cada cálculo usa el historial acumulado hasta el origen, con cuatro datos iniciales. Sin observaciones válidas se deja el resultado vacío. No mide la precisión del CAGR a cinco años.","band",40);
  checks.add(["Empresa","Trimestres","Pruebas",...fmtTests.flatMap(t=>["EAM · "+t,"Sesgo · "+t])],[],"label",44);
  assumptions.line("06     /     Referencias, reglas y derechos","title",45);
  assumptions.line("Cambiar el cierre en azul afecta a retornos y requisitos. La columna Prueba solo alimenta la sensibilidad. Los múltiplos de referencia conservan el cierre de la fuente.","note",38);
  assumptions.add(["Empresa","Indicador","Inicio","Salida","Cierre","Años","Múltiplo inicio","Múltiplo base","Prueba","Divisa","Fuente"],[],"label",43);
  let base=5,h=4;
  const details=[],awards=[],comments=[];
  for(const [i,r] of records.entries()){
    if(!r.history.length || r.cases.some(x=>x.dcf?.flows?.length>10))throw Error("Serie fuera de formato");
    const f=i+4, b=base+1, end=base+r.cases.length-1, hEnd=h+r.history.length-1;
    const a=records.length+6+i;
    const range="D"+h+":D"+hEnd;
    const rr=r.rule;
    const m=rr.type==="recent"&&rr.count>r.history.length?null:rr.type==="recent"?'=IF(COUNT(Muestras!D'+(hEnd-rr.count+1)+':D'+hEnd+')='+rr.count+';MEDIAN(Muestras!D'+(hEnd-rr.count+1)+':D'+hEnd+');"")':
      rr.type==="regime"?'=IF(COUNT(Muestras!F'+h+':F'+hEnd+')>='+rr.minimum+';MEDIAN(Muestras!F'+h+':F'+hEnd+');"")':rr.type==="documented"?rr.value:null;
    const url=new URL(r.source);
    if(url.protocol!=="https:"||!["docs.google.com","drive.google.com","github.com","www.sec.gov"].includes(url.hostname))throw Error("Origen no admitido");
    assumptions.add([r.ticker,safeText(r.metric),dateValue(r.start),dateValue(r.end),input(r.price,usd),
      '=(D'+f+'-C'+f+')*4/1461',r.currentMultiple,m,input(r.stress??null,mult),r.currency,
      '=HYPERLINK("'+url.href.replaceAll('"','%22')+'";"Abrir fuente")'],[,,day,day,,years,mult,mult]);
    for(const [j,x] of r.history.entries()){
      const line=h+j;
      const condition=rr.type==="regime"?'=IF(AND(ISNUMBER(E'+line+');E'+line+'>='+Math.round(rr.cutoff*1e6)+'/1000000;D'+line+'>0);D'+line+';"")':
        rr.type==="recent"&&line>hEnd-rr.count?'=D'+line:null;
      const stats=j===0?[10,25,50,75,90].map(t=>'=IF(COUNT('+range+')>0;PERCENTILE('+range+';'+t+'/100);"")'):[];
      history.add([r.ticker,dateValue(x.date),r.metric,x.multiple>0?x.multiple:null,x.intensity,condition,...stats],
        [,day,,mult,pct,mult,mult,mult,mult,mult,mult],j===0?"label":"",27);
    }
    for(const x of checked[i].tests){
      checks.add([r.ticker,x.lag,x.n,...Object.values(x.scores).flatMap(v=>[v.mae,v.bias])],
        [,,, ...Array(8).fill(mult)],x.n?"":"note");
    }
    const rights=(r.cases[1].rights??[]).slice().sort((x,y)=>x[1]-y[1]);
    if(rights.length>2||r.cases.some(x=>JSON.stringify(x.rights??[])!==JSON.stringify(rights)))throw Error("Revisar derechos por escenario");
    awards.push([r.ticker,...[0,1].flatMap(k=>rights[k]??[0,0])]);
    comments.push([r.ticker,r.rule.reason,r.note,r.locator]);
    const q1='Fuentes!B'+a,k1='Fuentes!C'+a,q2='Fuentes!D'+a,k2='Fuentes!E'+a;
    for(const [j,p] of r.cases.entries()){
      const n=base+j, d=p.dcf;
      function settle(ev){
        const eq='('+ev+'+D'+n+')',s='E'+n;
        const x=eq+'/'+s, y='('+eq+'+'+q1+'*'+k1+')/('+s+'+'+q1+')';
        const z='('+eq+'+'+q1+'*'+k1+'+'+q2+'*'+k2+')/('+s+'+'+q1+'+'+q2+')';
        return '=IF(AND(ISNUMBER('+ev+');'+eq+'>0;'+s+'>0);IF('+x+'<='+k1+';'+x+';IF('+y+'<='+k2+';'+y+';'+z+'));"")';
      }
      const rate=(p0,term)=>ifNum(p0,'('+p0+'/Fuentes!E'+f+')^(1/'+term+')-1');
      const ev=mc=>p.viable?'=IF(AND(ISNUMBER('+mc+');'+mc+'>0;C'+n+'>0);C'+n+'*'+mc+';"")':null;
      const path=Array(10).fill(null);
      if(d)d.flows.forEach((v,j)=>path[j]=input(v,usd));
      const explicit=path.map((_,k)=>'IF(E'+n+'>='+ (k+1)+';'+col(5+k)+n+'/(1+C'+n+')^'+(k+1)+';0)').join('+');
      const inverse='=IF(AND(ISNUMBER(Escenarios!F'+n+');ISNUMBER(S'+n+');Escenarios!F'+n+'>Q'+n+');(Escenarios!F'+n+'-Q'+n+')/R'+n+';"")';
      flows.add([r.ticker,labels[j],input(d?.wacc,pct),input(d?.g,pct),d?.flows.length,...path,
        input(d?.terminalFlow,usd),d?'='+explicit:null,d?'=IF(AND(ISNUMBER(C'+n+');ISNUMBER(D'+n+');D'+n+'>-1;C'+n+'>D'+n+';P'+n+'>0;COUNT(F'+n+':O'+n+')=E'+n+');P'+n+'/(C'+n+'-D'+n+')/(1+C'+n+')^E'+n+';"")':null,
        '=IF(AND(ISNUMBER(R'+n+');Q'+n+'+R'+n+'>0);Q'+n+'+R'+n+';"")',inverse],[...Array(16),usd,usd,usd,mult]);
      const trial=ev('Fuentes!I'+f);
      const stress=trial?'=IF(AND(ISNUMBER(Fuentes!I'+f+');Fuentes!I'+f+'>0;C'+n+'>0);'+settle('(C'+n+'*Fuentes!I'+f+')').slice(1)+';"")':null;
      plans.add([r.ticker,labels[j],input(p.metric,usd),input(p.netCash,usd),input(p.shares,usd),
        ev("Fuentes!H"+f),p.viable?ifNum('Continuidad!S'+n,'Continuidad!S'+n):null,settle('F'+n),settle('G'+n),
        rate('H'+n,'Fuentes!F'+f),rate('I'+n,'Fuentes!F'+f),
        ifNum('O'+n,'IFERROR(('+settle('O'+n).slice(1)+'/Fuentes!E'+f+')^(1/Fuentes!F'+f+')-1;"")'),
        rate('H'+n,5),rate('I'+n,5),ev('Fuentes!G'+f),stress],
        [,,,,,usd,usd,usd,usd,pct,pct,pct,pct,pct,usd,usd],j===1?"result":"");
    }
    const ref=addr=>ifNum(addr,addr);
    const req='(Fuentes!E'+f+'*(1+$B$3)^Fuentes!F'+f+')';
    const needed='('+req+'*Escenarios!E'+b+'+'+q1+'*MAX(0;'+req+'-'+k1+')+'+q2+'*MAX(0;'+req+'-'+k2+')-Escenarios!D'+b+')/Escenarios!C'+b;
    board.add([r.ticker,ref('Escenarios!J'+base),result(ref('Escenarios!J'+b),pct),ref('Escenarios!J'+(base+2)),end===base+3?ref('Escenarios!J'+end):null,
      ref('Escenarios!K'+b),ref('Escenarios!L'+b),ref('Escenarios!H'+b),ref('Escenarios!I'+b),
      ifNum('H'+(i+6),'H'+(i+6)+'/(1+$B$3)^Fuentes!F'+f),ref('Fuentes!H'+f),
      r.cases[1].viable?'=IFERROR(IF('+needed+'>0;'+needed+';"");"")':null],
      [,pct,pct,pct,pct,pct,pct,usd,usd,usd,mult,mult],"",39);
    details.push([r.ticker,'=Fuentes!E'+f,'=Fuentes!C'+f,'=Fuentes!D'+f,'=Fuentes!F'+f,ref('Escenarios!M'+b),ref('Escenarios!N'+b),
      '=Fuentes!E'+f+'*(1+$B$3)^5',ref('Escenarios!P'+b),ref('Fuentes!I'+f),'=IF(COUNT(Muestras!'+range+')>0;AVERAGE(Muestras!'+range+');"")','=IF(COUNT(Muestras!'+range+')>0;MEDIAN(Muestras!'+range+');"")']);
    base=end+1;h=hEnd+1;
  }
  assumptions.line("Derechos adicionales por tramo · cantidades en millones. El ejercicio de las opciones se liquida al precio final.","band");
  assumptions.add(["Empresa","Cantidad 1","Ejercicio 1","Cantidad 2","Ejercicio 2"],[],"label");
  for(const row of awards)assumptions.add(row,[,usd,usd,usd,usd]);
  board.line("02     /     Mismo objetivo con cinco años exactos y prueba de un múltiplo alternativo","band");
  board.add(["Empresa","Referencia","Inicio","Salida","Años reales","Bolsa 5 años","DCF 5 años","Exigido 5 años","Precio prueba","Prueba ×","Media histórica","Mediana"],[],"label",48);
  for(const row of details)board.add(row,[,usd,day,day,years,pct,pct,usd,usd,mult,mult,mult]);
  board.line("¹ Se aplica el múltiplo del cierre inicial al indicador proyectado. Los precios de entrada y múltiplos necesarios usan las fechas reales. Un blanco indica falta de estimación defendible.","note",44);
  board.line("03     /     Criterio y límites de cada estimación     ·     El contraste de caja es independiente del múltiplo de mercado.","band",36);
  for(const [ticker,reason,note,locator] of comments){
    board.line(ticker+"     /     "+reason,"note",52);
    board.line(note||"Ver hipótesis en Fuentes.","",40);
    assumptions.line(ticker+"     /     "+locator,"note",42);
  }
  return [board,plans,flows,assumptions,history,checks,auditSheet(records,firstId+6)].flatMap((t,i)=>t.build(i));
}
if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href){
  const records=JSON.parse(readFileSync(process.argv[2],"utf8"));
  process.stdout.write(JSON.stringify(buildTabs(records)));
}
