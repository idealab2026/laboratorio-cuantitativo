// HIMS financial disclosure figures; deterministic, no network.
import {readFileSync,writeFileSync} from "node:fs";
import assert from "node:assert/strict";
function renderDetails(doc){
 const E=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&apos;"}[c])),N=x=>String(+x.toFixed(5)),f=x=>Math.abs(x).toFixed(1).replace(".",","),m=x=>(x<0?"−":"")+f(x/1000),sg=x=>(x<0?"−":x>0?"+":"")+f(x/1000),pc=(a,b)=>f(a/b*100)+"%",yoy=(a,b)=>(a<b?"−":"+")+f((a/b-1)*100)+"% interanual";
 const sum=(arr,key="value")=>arr.reduce((s,x)=>s+x[key],0),req=(ok,msg)=>{if(!ok)throw Error(msg)};
 const [a,q]=doc.periods;
 for(const p of doc.periods){
  req(p.revenue>0&&p.opex>0&&p.gross>0,"invalid positive subtotal");
  for(const rows of [p.channel,p.geography].filter(Boolean)){req(sum(rows)===p.revenue&&sum(rows,"prior")===p.prior_revenue,"revenue mix");req(rows.every(x=>Number.isSafeInteger(x.value)&&x.value>0&&Number.isSafeInteger(x.prior)&&x.prior>0),"mix values");}
  req(p.revenue-p.cogs===p.gross&&sum(p.functions)===p.opex&&p.gross-p.opex===p.ebit,"operating reconciliation");
  req(sum(p.nonop)===p.other_total&&p.ebit+p.other_total===p.pretax&&p.pretax+p.tax_benefit===p.net,"net reconciliation");
  const residual=p.opex-p.cac-sum(p.functions,"employee")-sum(p.functions,"sbc")-p.da_opex;
  req(residual>=0&&p.functions.every((x,i)=>x.value-x.employee-x.sbc-(i===0?p.cac:0)>=0),"nature reconciliation");
  req(residual+p.note18.interest_income_net-(p.other_total-p.note18.nonop_explicit)===p.note18.other_segment_items,"Note 18 other segment items bridge");
 }
 req(a.id==="FY2025"&&q.id==="2026Q3"&&a.ebit>0&&a.net>0&&q.ebit<0&&q.net<0,"period scope");
 const C={navy:"#0B2447",blue:"#28558C",blue2:"#538CB2",bf:"#849BC1",green:"#167A50",gf:"#83BC9C",red:"#B42534",rf:"#D9949C",muted:"#52677A",line:"#D8E1EA",gold:"#AA8544",ink:"#253B52"};
 const T=(x,y,s,o={})=>`<text x="${N(x)}" y="${N(y)}" font-size="${o.size||20}" font-weight="${o.bold?700:400}" text-anchor="${o.anchor||"start"}" fill="${o.color||C.ink}">${E(s)}</text>`;
 const R=(x,y,w,h,fill,rx=0)=>`<rect x="${N(x)}" y="${N(y)}" width="${N(w)}" height="${N(h)}" fill="${fill}" rx="${rx}"/>`;
 const rule=y=>`<path d="M24 ${y}H1176" stroke="${C.line}" stroke-width="1.5"/>`;
 const node=(x,y,v,k,color)=>R(x,y,18,v*k,color,1);
 const band=(x1,y1,x2,y2,v,k,color,name)=>{const h=v*k,b=(x1+x2)/2;req(v>0&&x2>x1&&h>0,"ribbon");return `<path data-amount-thousands="${v}" data-scale="${k}" data-thickness="${N(h)}" d="M${N(x1)} ${N(y1)} C${N(b)} ${N(y1)},${N(b)} ${N(y2)},${N(x2)} ${N(y2)} L${N(x2)} ${N(y2+h)} C${N(b)} ${N(y2+h)},${N(b)} ${N(y1+h)},${N(x1)} ${N(y1+h)} Z" fill="${color}" fill-opacity=".72"><title>${E(name+" · "+m(v)+" MUSD")}</title></path>`;};
 const label=(x,y,name,value,detail,o={})=>T(x,y,name,{...o,bold:true,size:o.size||20})+T(x,y+29,value,{...o,bold:true,size:o.vsize||22})+(detail?T(x,y+54,detail,{anchor:o.anchor,size:17,color:C.muted}):"");
 const header=(name,sub)=>T(24,43,name,{size:35,bold:true,color:C.navy})+T(26,74,sub,{size:18,color:C.muted})+`<path d="M24 91H1176" stroke="${C.gold}" stroke-width="2"/>`;
 const svg=(h,title,body)=>`<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="${h}" viewBox="0 0 1200 ${h}" role="img" aria-label="${E(title)}" font-family="Arial, Helvetica, sans-serif"><title>${E(title)}</title>${R(0,0,1200,h,"#FFFFFF")}${body}</svg>`;
 // Two independent revenue partitions, with the same scale within each.
 let mix=header("Hims & Hers · De dónde proceden los ingresos","FY2025 · millones de USD · dos dimensiones distintas de las mismas ventas");
 for(const [idx,rows,title] of [[0,a.channel,"CANAL DE VENTA"],[1,a.geography,"GEOGRAFÍA"]]){
  const off=idx*600,sx=off+193,rx=off+405,y=175,k=155/a.revenue;
  mix+=T(off+24,130,title,{size:21,bold:true,color:C.navy});
  let cursor=y;
  for(let i=0;i<rows.length;i++){const z=rows[i],sy=i===0?y:y+rows[0].value*k+48;
   mix+=band(sx+18,sy,rx,cursor,z.value,k,i?C.blue2:C.bf,z.label)+node(sx,sy,z.value,k,i?C.blue2:C.blue);
   mix+=label(sx-13,sy+z.value*k/2-18,z.label,m(z.value)+" · "+pc(z.value,a.revenue),yoy(z.value,z.prior),{anchor:"end",color:C.navy,size:19,vsize:19});
   cursor+=z.value*k;
  }
  mix+=node(rx,y,a.revenue,k,C.navy)+label(rx+30,y+48,"Total FY2025",m(a.revenue),yoy(a.revenue,a.prior_revenue),{color:C.navy,size:19,vsize:22});
 }
 mix+=T(24,441,"Canal y geografía no se suman entre sí. Desde 2026, el desglose por canal deja de publicarse.",{size:18,color:C.muted})+rule(462);
 mix+=T(24,494,"ESPECIALIDADES CON ESCALA COMERCIAL CONFIRMADA",{size:22,bold:true,color:C.navy})+T(24,521,"Umbrales anuales comunicados el 23/02/2026; no son ventas exactas FY2025 ni un reparto del total.",{size:18,color:C.muted});
 for(let i=0;i<doc.commercial.specialties.length;i++){const item=doc.commercial.specialties[i],x=24+i*292;
  mix+=R(x,540,276,88,"#F0F5FA",6)+T(x+13,568,item.label,{size:19,bold:true,color:C.navy})+T(x+13,606,"> "+item.annual_threshold_musd+" MUSD/año",{size:25,bold:true,color:C.blue});
 }
 mix+=T(24,661,"Hers en EE.UU.: cerca del 40% FY2025 y ≈45% Q3 2026. Personalizados: >70% de EE.UU. FY2025.",{size:19,color:C.ink})+T(24,690,"No GLP-1: mayoría de ventas en EE.UU. en ambos períodos. Marca, tratamiento y personalización se solapan.",{size:18,color:C.muted})+rule(708)+T(24,735,"Fuentes: 10-K FY2025, MD&A; 10-Q Q3 2026, MD&A; carta a accionistas FY2025, sección de especialidades.",{size:16,color:C.muted});
 // Annual operating flow, explicitly proportionate; the annual net bridge is shown in a separate panel.
 let op=header("Hims & Hers · FY2025","Cuenta de resultados GAAP · millones de USD · ejercicio completo");
 const k=270/a.revenue,sx=211,rx=364,gx=537,ox=760,tx=952,ry=176,gy=168,cy=445,ey=407;
 let paths="",nodes="",labels="",cursor=ry;
 a.channel.forEach((s,i)=>{const sy=i?ry+a.channel[0].value*k+42:ry;paths+=band(sx+18,sy,rx,cursor,s.value,k,i?C.blue2:C.bf,s.label);nodes+=node(sx,sy,s.value,k,i?C.blue2:C.blue);labels+=label(sx-13,sy+s.value*k/2-20,s.label,m(s.value)+" · "+pc(s.value,a.revenue),yoy(s.value,s.prior),{anchor:"end",color:C.navy,size:19,vsize:20});cursor+=s.value*k;});
 paths+=band(rx+18,ry,gx,gy,a.gross,k,C.gf,"Beneficio bruto")+band(rx+18,ry+a.gross*k,gx,cy,a.cogs,k,C.rf,"Coste de ventas")+band(gx+18,gy,ox,gy,a.opex,k,C.rf,"Gastos operativos")+band(gx+18,gy+a.opex*k,ox,ey,a.ebit,k,C.gf,"Beneficio operativo");
 nodes+=node(rx,ry,a.revenue,k,C.navy)+node(gx,gy,a.gross,k,C.green)+node(gx,cy,a.cogs,k,C.red)+node(ox,gy,a.opex,k,C.red)+node(ox,ey,a.ebit,k,C.green);
 labels+=label(rx+9,122,"Ingresos",m(a.revenue),null,{anchor:"middle",color:C.navy,vsize:24})+label(gx+9,115,"Beneficio bruto",m(a.gross)+" · "+pc(a.gross,a.revenue),null,{anchor:"middle",color:C.green,size:20,vsize:21})+label(ox+9,115,"Gastos operativos",m(a.opex)+" · "+pc(a.opex,a.revenue),null,{anchor:"middle",color:C.red,size:20,vsize:20});
 labels+=T(rx+9,ry+270+32,yoy(a.revenue,a.prior_revenue),{anchor:"middle",size:17,color:C.muted})+label(gx+30,cy+21,"Coste de ventas",m(a.cogs)+" · "+pc(a.cogs,a.revenue),null,{color:C.red,size:20,vsize:21})+label(ox+52,ey+47,"Beneficio operativo",m(a.ebit)+" · "+pc(a.ebit,a.revenue),null,{anchor:"middle",color:C.green,size:19,vsize:21});
 let ty=158,oc=gy;
 for(const z of a.functions){const h=z.value*k;paths+=band(ox+18,oc,tx,ty,z.value,k,C.rf,z.label);nodes+=node(tx,ty,z.value,k,C.red);labels+=label(tx+28,ty+Math.max(3,h/2-12),z.label,m(z.value)+" · "+pc(z.value,a.revenue),null,{color:C.red,size:18,vsize:19});oc+=h;ty+=h+43;}
 op+=paths+nodes+labels+rule(557)+T(24,588,"DEL EBIT AL RESULTADO NETO · PUENTE RESUMIDO",{size:21,bold:true,color:C.navy});
 const bridge=[["Beneficio operativo",m(a.ebit),C.green],["Otros ingresos netos",sg(a.other_total),C.green],["Resultado antes de impuestos",m(a.pretax),C.green],["Beneficio fiscal",sg(a.tax_benefit),C.green],["Beneficio neto",m(a.net),C.green]];
 bridge.forEach(([n,v,c],i)=>{const x=24+i*233;op+=R(x,610,219,80,"#F1F6F4",5)+T(x+11,635,n==="Resultado antes de impuestos"?"Antes de impuestos":n,{size:18,bold:true,color:c})+T(x+11,668,v,{size:25,bold:true,color:c});});
 op+=T(24,718,"Margen neto "+pc(a.net,a.revenue)+" · detalle firmado de las partidas no operativas en el panel siguiente.",{size:18,color:C.muted})+rule(735)+T(24,760,"Fuente: 10-K FY2025, estados consolidados y MD&A · cifras exactas en las tablas de 5.1.",{size:16,color:C.muted});
 // Alternative operating-expense breakdown, independent of functional P&L.
 const nature=p=>[{label:"Captación de clientes",value:p.cac},{label:"Remuneraciones",value:sum(p.functions,"employee")},{label:"Compensación en acciones",value:sum(p.functions,"sbc")},{label:"Depreciación y amortización",value:p.da_opex},{label:"Otros gastos operativos*",value:p.opex-p.cac-sum(p.functions,"employee")-sum(p.functions,"sbc")-p.da_opex}];
 let nat=header("Hims & Hers · En qué se gasta","Gastos operativos por naturaleza · MUSD · alternativa al desglose funcional, no adicional");
 const reds=["#BD4653","#D57A82","#AA687B","#B78570","#9A7780"];
 for(const [i,p] of doc.periods.entries()){
  const off=i*600,x=off+32,tx=off+239,y=176,k=285/p.opex;
  nat+=T(off+24,126,p.label+" · "+m(p.opex)+" MUSD",{size:23,bold:true,color:C.navy})+T(off+24,151,pc(p.opex,p.revenue)+" de los ingresos",{size:17,color:C.muted});
  let from=y,to=y;
  const rows=nature(p);req(sum(rows)===p.opex,"nature sum");
  for(let j=0;j<rows.length;j++){let v=rows[j].value,h=v*k;nat+=band(x+18,from,tx,to,v,k,reds[j],rows[j].label)+node(tx,to,v,k,reds[j]);nat+=label(tx+29,to+Math.max(7,h/2-10),rows[j].label,m(v)+" · "+pc(v,p.opex),null,{color:C.red,size:19,vsize:21});from+=h;to+=h+37;}
  nat+=node(x,y,p.opex,k,C.red);
 }
 nat+=rule(646)+T(24,674,"* Otros gastos operativos = total − captación − remuneraciones − SBC − D&A; residual calculado.",{size:18,color:C.muted})+T(24,701,"Las participaciones son sobre los gastos operativos de cada período. Escalas independientes entre períodos.",{size:18,color:C.muted})+T(24,728,"Fuente: 10-K FY2025 y 10-Q Q3 2026, nota 18. Excluye coste de ventas y partidas no operativas.",{size:16,color:C.muted});
 // Signed accounting waterfall: one common scale per period, with exact inputs and visible signs.
 let net=header("Hims & Hers · Del EBIT al beneficio neto","Puentes firmados GAAP · MUSD · valores razonables, otros resultados e impuestos");
 for(const [i,p] of doc.periods.entries()){
  const top=117+i*310,base=top+44,chartH=158,vals=[{n:["EBIT"],v:p.ebit,s:0,e:p.ebit,total:true}];
  let cum=p.ebit;
  const ns=[["Valor razonable","inversiones"],["Valor razonable","pasivos"],["Otros resultados","netos"]];
  p.nonop.forEach((z,j)=>{vals.push({n:ns[j],v:z.value,s:cum,e:cum+z.value});cum+=z.value;});
  vals.push({n:["Antes de","impuestos"],v:p.pretax,s:0,e:p.pretax,total:true});vals.push({n:["Beneficio","fiscal"],v:p.tax_benefit,s:p.pretax,e:p.net});vals.push({n:["Resultado","neto"],v:p.net,s:0,e:p.net,total:true});
  const min=Math.min(0,...vals.flatMap(v=>[v.s,v.e])),max=Math.max(0,...vals.flatMap(v=>[v.s,v.e])),scale=chartH/(max-min),Y=v=>base+(max-v)*scale;
  net+=T(24,top+14,p.label,{size:24,bold:true,color:C.navy})+T(1176,top+14,"Margen neto "+(p.net<0?"−":"")+pc(p.net,p.revenue),{size:19,anchor:"end",color:p.net<0?C.red:C.green});
  net+=`<path d="M40 ${N(Y(0))}H1160" stroke="${C.muted}" stroke-width="1.5" stroke-dasharray="4 4"/>`;
  vals.forEach((v,j)=>{const x=40+j*162,bar=112,color=v.v<0?C.red:C.green;
   net+=R(x+25,Math.min(Y(v.s),Y(v.e)),bar,Math.abs(Y(v.s)-Y(v.e)),color,1);
   if(j<vals.length-1)net+=`<path d="M${x+25+bar} ${N(Y(v.e))}H${x+162+25}" stroke="${C.muted}" stroke-width="1.3" stroke-dasharray="4 3"/>`;
   net+=T(x+81,base+chartH+34,v.total?m(v.v):sg(v.v),{anchor:"middle",size:23,bold:true,color});v.n.forEach((z,k)=>net+=T(x+81,base+chartH+61+k*23,z,{anchor:"middle",size:18,color:C.ink}));
  });
  if(i===0)net+=rule(416);
 }
 net+=rule(733)+T(24,760,"Fuente: estados consolidados FY2025 y Q3 2026. El beneficio fiscal y el valor razonable no son cobros de caja.",{size:16,color:C.muted});
 return {"business_revenue_detail":svg(754,"Hims & Hers · fuentes de ingresos y evidencia comercial FY2025",mix),"income_sankey_fy2025":svg(780,"Hims & Hers · cuenta de resultados FY2025",op),"income_sankey_nature":svg(748,"Hims & Hers · gastos operativos por naturaleza",nat),"income_sankey_nonop":svg(780,"Hims & Hers · conciliación firmada del resultado neto",net)};
}
const doc=JSON.parse(readFileSync(new URL("./sankey_detail_inputs.json",import.meta.url),"utf8"));
for(const [id,svg] of Object.entries(renderDetails(doc))){const f=new URL("./figures/"+id+".svg",import.meta.url);if(process.argv.includes("--check"))assert.equal(readFileSync(f,"utf8"),svg);else writeFileSync(f,svg,"utf8");}
if(process.argv.includes("--check")){for(const key of ["revenue","opex","net","cac","da_opex"]){const bad=structuredClone(doc);bad.periods[0][key]++;assert.throws(()=>renderDetails(bad));}console.log("FY2025/Q3 sources, functional and nature expenses, Note 18 residual, signed nonoperating bridge and deterministic SVG passed");}
