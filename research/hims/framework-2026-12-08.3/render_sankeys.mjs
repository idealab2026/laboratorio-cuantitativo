// Reproducible HIMS SVG from exact GAAP integers. No network.
import {readFileSync,writeFileSync} from "node:fs";
import assert from "node:assert/strict";
function renderSankeys(p){
 const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&apos;"}[c]));
 const sum=xs=>xs.reduce((a,x)=>a+x.value,0),check=(v,m)=>{if(!v)throw Error(m)};
 check(p.sources.length===2&&p.opex.length===4,"HIMS layout requires 2 sources and 4 expenses");
 check([p.revenue,p.prior_revenue,p.cogs,p.gross,p.opex_total,p.other_income,p.tax_benefit,...p.sources.flatMap(x=>[x.value,x.prior]),...p.opex.flatMap(x=>[x.value,x.prior])].every(x=>Number.isSafeInteger(x)&&x>0),"invalid raw input");
 check(sum(p.sources)===p.revenue&&p.sources.reduce((a,x)=>a+x.prior,0)===p.prior_revenue,"revenue sources");
 check(p.revenue-p.cogs===p.gross&&sum(p.opex)===p.opex_total&&p.gross-p.opex_total===p.ebit,"operating bridge");
 check(p.ebit+p.other_income===p.pretax&&p.pretax+p.tax_benefit===p.net,"net bridge");
 check(p.ebit<0&&p.pretax<0&&p.net<0,"loss layout only");
 const C={navy:"#0B2447",blue:"#28558C",blue2:"#538CB2",bf:"#6685B5",green:"#167A50",gf:"#67AE8A",red:"#B42534",rf:"#DA8991",muted:"#52677A",gold:"#AA8544",line:"#D8E1EA",ink:"#253B52"};
 const fmt=n=>n.toFixed(1).replace(".",","),money=v=>(v<0?"−":"")+fmt(Math.abs(v)/1000),share=v=>fmt(v/p.revenue*100)+" %",yoy=(v,o)=>(v>=o?"+":"−")+fmt(Math.abs(v/o-1)*100)+" % interanual",N=x=>String(+x.toFixed(5));
 const T=(x,y,s,o={})=>`<text x="${N(x)}" y="${N(y)}" text-anchor="${o.anchor||"start"}" font-size="${o.size||20}" font-weight="${o.bold?700:400}" fill="${o.color||C.ink}">${esc(s)}</text>`;
 const rect=(x,y,w,h,color,rx=0)=>`<rect x="${N(x)}" y="${N(y)}" width="${N(w)}" height="${N(h)}" rx="${rx}" fill="${color}"/>`;
 const rule=y=>`<path d="M24 ${y}H1176" stroke="${C.line}" stroke-width="1.5"/>`;
 const svg=(h,title,desc,body)=>`<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="${h}" viewBox="0 0 1200 ${h}" role="img" aria-label="${esc(title)}" font-family="Arial, Helvetica, sans-serif"><title>${esc(title)}</title><desc>${esc(desc)}</desc><rect width="1200" height="${h}" fill="#FFFFFF"/>${body}</svg>`;
 const band=(x1,y1,x2,y2,v,k,color,label,shortfall=false)=>{
  const h=v*k,mid=(x1+x2)/2;check(v>0&&x2>x1&&h>0,"invalid ribbon");
  return `<path data-amount-thousands="${v}" data-scale="${k}" data-thickness="${N(h)}" d="M${N(x1)} ${N(y1)} C${N(mid)} ${N(y1)},${N(mid)} ${N(y2)},${N(x2)} ${N(y2)} L${N(x2)} ${N(y2+h)} C${N(mid)} ${N(y2+h)},${N(mid)} ${N(y1+h)},${N(x1)} ${N(y1+h)} Z" fill="${color}" fill-opacity="${shortfall?".40":".58"}"${shortfall?` stroke="${C.red}" stroke-width="1.2" stroke-dasharray="5 3"`:""}><title>${esc(label+" · "+money(v)+" MUSD")}</title></path>`;
 };
 const node=(x,y,v,k,color)=>rect(x,y,18,v*k,color,1);
 const header=(name,sub)=>T(24,43,name,{size:35,bold:true,color:C.navy})+T(26,74,sub,{size:18,color:C.muted})+`<path d="M24 91H1176" stroke="${C.gold}" stroke-width="2"/>`;
 const label=(x,y,name,value,detail,o={})=>T(x,y,name,{...o,bold:true,size:o.size||20})+T(x,y+24,value,{...o,bold:true,size:o.vsize||22})+(detail?T(x,y+45,detail,{anchor:o.anchor,size:17,color:C.muted}):"");
 // Use a single monetary scale for the operating panel. The explicitly identified
 // shortfall enters the aggregate, never an invented attribution to expenses.
 const k=.00032,sx=204,rx=365,gx=562,ox=787,tx=961,ry=174,gy=165,cy=434,dy=355;
 let b=header(`${p.company} · ${p.period}`,"Cuenta de resultados GAAP · millones de USD · trimestre, no anualizado");
 b+=T(24,119,"ORIGEN DE INGRESOS",{size:16,bold:true,color:C.muted})+T(1190,119,"DESTINO DEL INGRESO Y GASTOS",{size:16,bold:true,color:C.muted,anchor:"end"});
 let paths="",nodes="",labels="",cursor=ry;
 p.sources.forEach((s,i)=>{const y=i===0?ry:ry+p.sources[0].value*k+34;
  paths+=band(sx+18,y,rx,cursor,s.value,k,C.bf,s.label);nodes+=node(sx,y,s.value,k,i?C.blue2:C.blue);
  labels+=label(sx-13,y+s.value*k/2-22,s.label,money(s.value)+" · "+share(s.value),yoy(s.value,s.prior),{anchor:"end",color:C.navy,size:19,vsize:21});cursor+=s.value*k;
 });
 paths+=band(rx+18,ry,gx,gy,p.gross,k,C.gf,"Beneficio bruto")+band(rx+18,ry+p.gross*k,gx,cy,p.cogs,k,C.rf,"Coste de ventas")+band(gx+18,gy,ox,gy,p.gross,k,C.rf,"Beneficio bruto consumido por gastos")+band(gx+18,dy,ox,gy+p.gross*k,-p.ebit,k,C.rf,"Déficit contable (no financiación)",true);
 nodes+=node(rx,ry,p.revenue,k,C.navy)+node(gx,gy,p.gross,k,C.green)+node(gx,cy,p.cogs,k,C.red)+node(gx,dy,-p.ebit,k,C.red)+node(ox,gy,p.opex_total,k,C.red);
 labels+=label(rx+9,136,"Ingresos",money(p.revenue),null,{anchor:"middle",color:C.navy,vsize:24})+label(gx+9,111,"Beneficio bruto",money(p.gross)+" · "+share(p.gross),null,{anchor:"middle",color:C.green})+T(rx+9,ry+p.revenue*k+28,yoy(p.revenue,p.prior_revenue),{anchor:"middle",size:17,color:C.muted});
 labels+=label(gx+30,cy+p.cogs*k/2-6,"Coste de ventas",money(p.cogs)+" · "+share(p.cogs),null,{color:C.red})+label(gx+3,dy+(-p.ebit)*k+24,"Déficit operativo",money(p.ebit)+" · −"+share(-p.ebit),null,{color:C.red,size:18,vsize:20})+label(ox+9,111,"Gastos operativos",money(p.opex_total)+" · "+share(p.opex_total),null,{anchor:"middle",color:C.red});
 let ty=160,oc=gy;
 p.opex.forEach(e=>{const h=e.value*k;paths+=band(ox+18,oc,tx,ty,e.value,k,C.rf,e.label);nodes+=node(tx,ty,e.value,k,C.red);labels+=label(tx+29,ty+h/2-8,e.label,money(e.value)+" · "+share(e.value),null,{color:C.red,size:18,vsize:20});oc+=h;ty+=h+32;});
 b+=paths+nodes+labels+T(24,572,"El déficit es un ajuste contable para conciliar los gastos, no una fuente de financiación.",{size:18,color:C.muted});
 b+=rule(588)+T(24,620,"DEL RESULTADO OPERATIVO AL RESULTADO NETO",{size:20,bold:true,color:C.navy})+T(24,646,"Puente de reducción de la pérdida · escala ampliada independiente",{size:17,color:C.muted});
 const k2=.00135,lx=204,px=513,nx=916,ly=681,py=731,oy=664,ty2=705,ny=759;
 b+=band(lx+18,ly,px,oy,p.other_income,k2,C.gf,"Otros ingresos netos: reducción de la pérdida")+band(lx+18,ly+p.other_income*k2,px,py,-p.pretax,k2,C.rf,"Pérdida antes de impuestos")+band(px+18,py,nx,ty2,p.tax_benefit,k2,C.gf,"Beneficio fiscal: reducción de la pérdida")+band(px+18,py+p.tax_benefit*k2,nx,ny,-p.net,k2,C.rf,"Pérdida neta");
 b+=node(lx,ly,-p.ebit,k2,C.red)+node(px,oy,p.other_income,k2,C.green)+node(px,py,-p.pretax,k2,C.red)+node(nx,ty2,p.tax_benefit,k2,C.green)+node(nx,ny,-p.net,k2,C.red);
 b+=label(lx-13,ly+(-p.ebit)*k2/2-16,"Pérdida operativa",money(p.ebit)+" · −"+share(-p.ebit),null,{anchor:"end",color:C.red,size:19,vsize:20})+label(px+29,oy+3,"Otros ingresos netos","+"+money(p.other_income),null,{color:C.green,size:19,vsize:21})+label(px+9,py+(-p.pretax)*k2+25,"Pérdida antes de impuestos",money(p.pretax),null,{anchor:"middle",color:C.red,size:19})+label(nx+28,ty2+4,"Beneficio fiscal","+"+money(p.tax_benefit),null,{color:C.green,size:19,vsize:21})+label(nx+28,ny+(-p.net)*k2/2-8,"Pérdida neta",money(p.net)+" · −"+share(-p.net),null,{color:C.red,size:21,vsize:23});
 b+=rule(861)+T(24,887,"Fuente: 10-Q Q3 2026 · estados consolidados y geografía · cifras redondeadas; conciliación exacta en 5.1.",{size:16,color:C.muted});
 const income=svg(908,"Hims & Hers · Q3 2026: ingresos, gastos y pérdida neta","Origen geográfico, ingresos, coste de ventas, beneficio bruto, gastos operativos y déficit. Segundo puente de reducción de la pérdida; escala propia.",b);
 let c=header(`${p.company} · Modelo de negocio`,"Actividad y monetización · no se divulga un reparto completo de ingresos por especialidad")+T(24,125,"CÓMO SE GENERAN LOS INGRESOS",{size:17,bold:true,color:C.muted});
 const card=(x,y,w,h,title,lines)=>{let v=rect(x,y,w,h,"#F1F5F9",10)+rect(x,y,w,6,C.blue,2)+T(x+15,y+35,title,{size:21,bold:true,color:C.navy});lines.forEach((s,i)=>v+=T(x+15,y+67+i*28,s,{size:19,color:C.ink}));return v;};
 const arrow=(x1,x2,y)=>`<path d="M${x1} ${y}H${x2-10}" stroke="${C.blue}" stroke-width="3" stroke-dasharray="5 4"/><path d="M${x2-10} ${y-7}L${x2} ${y}L${x2-10} ${y+7}Z" fill="${C.blue}"/>`;
 c+=card(24,147,225,199,"Clientes",["Pacientes directos","Hims / Hers","Canal digital"])+card(286,147,320,199,"Oferta clínica",["Salud sexual y capilar","Dermatología, salud mental","Peso y otras especialidades","Evaluación y tratamiento"])+card(643,147,264,199,"Prestación y cobro",["Farmacia y entrega","Seguimiento","Suscripciones","Compras puntuales"])+card(944,147,232,199,"Monetización",["Productos y servicios","Ingresos reconocidos","Sin desglose completo","por especialidad"])+arrow(251,282,248)+arrow(608,639,248)+arrow(909,940,248);
 c+=T(24,378,"Conexiones cualitativas: no representan importes ni número de pacientes.",{size:18,color:C.muted})+rule(397)+T(24,428,"DE DÓNDE PROCEDEN LOS INGRESOS PUBLICADOS",{size:20,bold:true,color:C.navy});
 const bk=.00018,bl=407,br=866,by=471;let bc=by;
 p.sources.forEach((s,i)=>{const y=i===0?by:by+p.sources[0].value*bk+26;c+=band(bl+18,y,br,bc,s.value,bk,C.bf,s.label)+node(bl,y,s.value,bk,i?C.blue2:C.blue)+label(bl-13,y+s.value*bk/2-21,s.label,money(s.value)+" MUSD · "+share(s.value),yoy(s.value,s.prior),{anchor:"end",color:C.navy,size:20,vsize:21});bc+=s.value*bk;});
 c+=node(br,by,p.revenue,bk,C.navy)+label(br+29,by+p.revenue*bk/2-15,"Ingresos Q3 2026",money(p.revenue)+" MUSD",yoy(p.revenue,p.prior_revenue),{color:C.navy,size:22,vsize:26})+rule(677)+T(24,704,"Fuentes: 10-K FY2025 (negocio) y 10-Q Q3 2026 (geografía); no se estiman ventas por tratamiento.",{size:16,color:C.muted});
 return {income,business:svg(724,"Hims & Hers: modelo de negocio y monetización","Cadena cualitativa y desglose geográfico monetario proporcional.",c)};
}
const input=JSON.parse(readFileSync(new URL("./sankey_inputs.json",import.meta.url),"utf8"));
const result=renderSankeys(input);
for(const key of ["income","business"]){const target=new URL("./figures/"+key+"_sankey.svg",import.meta.url);if(process.argv.includes("--check"))assert.equal(readFileSync(target,"utf8"),result[key]);else writeFileSync(target,result[key],"utf8");}
if(process.argv.includes("--check")){for(const key of ["revenue","ebit","net","opex_total"]){const bad=structuredClone(input);bad[key]++;assert.throws(()=>renderSankeys(bad));}console.log("Sankey source reconciliation, deterministic assets and negative mutation tests passed");}
