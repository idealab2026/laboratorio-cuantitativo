// Generate the handbook and the two directions of the method map from the portal.
import {readFileSync,writeFileSync} from "node:fs";
import {runInNewContext} from "node:vm";
import {THESIS_FRAMEWORK as f,THESIS_IMPACT as impact} from "../src/thesis-report.mjs";
const path=name=>new URL("../"+name,import.meta.url);
const read=name=>readFileSync(path(name),"utf8");
const site=read("src/site.mjs");
const context=site.slice(site.indexOf("const METHOD_G01_PARTS="),site.indexOf("function methodology(){"));
const {map,titles,roles}=runInNewContext(context+"\n({map:METHOD_EPIGRAPH_MAP,titles:METHOD_EPIGRAPH_TITLES,roles:METHOD_RELATION_ROLES})",{THESIS_FRAMEWORK:f});
const parts=Object.keys(f.parts).length;
const fmt=ids=>ids.length===titles.size?"Todos ("+(titles.size-parts)+" + "+parts+")":ids.join(", ")||"—";
const lines=(data,name)=>[...data].map(([id,node])=>"| "+name(id)+" | "+roles.map(k=>fmt(node[k])).join(" | ")+" |").join("\n");
const lookup=new Map(["table","chart"].flatMap(kind=>f[kind+"s"].map(row=>[kind+":"+row[0],row])));
const summary=f.sections.length+" capítulos, "+Object.keys(f.plan).length+" epígrafes, "+parts+" subepígrafes, "+f.tables.length+" tablas y "+f.charts.length+" gráficas y herramientas visuales";
function section(key){
 const [kind,id]=key.split(":");
 if(kind==="part"||kind==="main"){
  const description=kind==="main"?impact[id].slice(1).join(" · "):f.notes[id];
  return "**"+id+". "+titles.get(id)+"**\n"+(description?"\n"+description+"\n":"")+
   (f.checks[id]?"\n- Análisis · "+f.checks[id].join(" · ")+"\n":"")+
  (f.calculations[id]?"\n- Cálculos y contrastes · "+f.calculations[id].join(" · ")+"\n":"");
 }
 const [,,name,,spec,scope]=lookup.get(key);
 return "- **"+(kind==="table"?"Tabla":"Gráfica")+" · "+name+"** (`"+id+"`). "+
  (kind==="table"?"Columnas · "+spec.join(" · "):"Formato · "+spec+". Series o dimensiones · "+f.series[id].join(" · "))+". "+scope;
}
const catalog=f.sections.flatMap(([id,title],i)=>["### "+(i+1)+". "+title+" (`"+id+"`)\n",
 ...f.subsections[id].flatMap((_,j)=>{const key=(i+1)+"."+(j+1);return ["main:"+key,...f.plan[key]].map(section)})]).join("\n\n");
const skeleton=[...titles].map(([n,name])=>"| "+n+" · "+name+" | "+map.byEpigraph.get(n).create[0]+" | "+
 (f.plan[n.split(".").slice(0,2).join(".")].filter((key,i,arr)=>{
    if(key.startsWith("part:"))return false;
    const prev=arr.slice(0,i).reverse().find(e=>e.startsWith("part:"));
    return (prev?prev.slice(5):n.split(".").slice(0,2).join("."))===n;
 }).map(k=>"`"+k+"`").join(" · ")||"Análisis")+" | | |").join("\n");
function block(source,label,value){
 const start="<!-- BEGIN "+label+" -->",end="<!-- END "+label+" -->";
 if(source.split(start).length!==2||source.split(end).length!==2)throw Error(label);
 return source.slice(0,source.indexOf(start)+start.length)+"\n"+value.trim()+"\n"+source.slice(source.indexOf(end));
}
function sync(name,regions){
 const file="docs/THESIS_"+name+".md";
 let before=read(file),after=before;
 for(const [key,value]of Object.entries(regions))after=block(after,key,value);
 if(after===before)return;
 if(!process.argv.includes("--write"))throw Error("Falta sincronizar "+file);
 writeFileSync(path(file),after);
}
sync("REPORT_STANDARD",{
 FRAMEWORK_COUNTS:"**"+f.version+"** · "+summary+".",
 FRAMEWORK_CATALOG:catalog,
 METHOD_EPIGRAPH_BY_NUMBER:"| Epígrafe | Se crea en | Se completa en | Evidencia de | Revisión en |\n|---|---|---|---|---|\n"+lines(map.byEpigraph,id=>id+" · "+titles.get(id))
});
sync("RESEARCH_PROTOCOL",{METHOD_EPIGRAPH_BY_STEP:"| Paso | Crea | Completa o actualiza | Aporta evidencia | Revisa |\n|---|---|---|---|---|\n"+lines(map.byStep,id=>"**"+id+"**")});
sync("ARTIFACT_TEMPLATE",{FRAMEWORK_SLOTS:"**"+f.version+"** · "+summary+".\n\n| Posición | Creación | Entregas en orden | Evidencia y resultado o motivo | Web y PDF |\n|---|---|---|---|---|\n"+skeleton});
if(process.argv.includes("--skeleton")){
 const slots=[];
 for(const [main,items] of Object.entries(f.plan)){
  let parent=main;
  for(const key of ["main:"+main,...items]){
   const [kind,id]=key.split(":");
   if(kind==="part")parent=id;
   const obj=lookup.get(key);
   slots.push({key,at:parent,title:obj?.[2]??titles.get(id),fields:kind==="chart"?f.series[id]:obj?.[4],
     checks:!obj?f.checks[id]:undefined,calculations:!obj?f.calculations[id]:undefined,
     responsibility:map.byEpigraph.get(parent),status:"pending",reason:"",source_refs:[],record_ids:[]});
  }
 }
 process.stdout.write(JSON.stringify({version:f.version,slots},null,2)+"\n");
}else console.log(f.version,summary,"·",map.byStep.size,"pasos");
