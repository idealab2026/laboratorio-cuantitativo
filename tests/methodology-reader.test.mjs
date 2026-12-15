import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
const read=p=>readFileSync(new URL("../"+p,import.meta.url),"utf8");
const site=read("src/site.mjs"),css=read("styles.css"),html=read("index.html");
test("Methodology shows the five global gates before the detailed framework",()=>{
 const page=site.slice(site.indexOf("function methodology(){"),site.indexOf("function mountMethodIndex"));
 const gates=page.indexOf('id="method-gates"'),diagram=page.indexOf("renderThesisFramework()");
 assert.ok(gates>=0&&diagram>gates);
 assert.ok(page.includes('id="method-standard"'));
});
test("Methodology navigation is generated from the existing framework and retains the graph",()=>{
 const nav=site.slice(site.indexOf("function mountMethodIndex"),site.indexOf("function svgEl"));
 assert.ok(nav.includes('framework.querySelectorAll("[data-framework-section]")'));
 assert.ok(nav.includes('chapter.querySelectorAll("[data-framework-subsection]")'));
 assert.ok(nav.includes("history.pushState(history.state"));
 assert.ok(nav.includes("updateValuationSearch(main)"));
 assert.ok(nav.includes('setAttribute("aria-current","location")'));
 assert.ok(site.includes('const stopIndex=mountMethodIndex($("app"))'));
 assert.ok(css.includes("#app.method-reader[hidden]{display:none!important}"));
 assert.ok(css.includes("@media(max-width:1039px)"));
});
test("Methodology presentation assets use matching cache versions",()=>{
 for(const path of ["src/site.mjs","styles.css"]){
  const prefix=createHash("sha256").update(read(path)).digest("hex").slice(0,12);
  assert.ok(html.includes(path+"?v="+prefix));
 }
});


// Execute only the pure registry and relationship renderers, not the site boot.
import {runInNewContext} from "node:vm";
import {THESIS_FRAMEWORK} from "../src/thesis-report.mjs";
import {MARKET_94_OUTLINE} from "../src/thesis-reader.mjs";
const relationCode=site.slice(site.indexOf("const METHOD_G01_PARTS="),site.indexOf("function methodology(){"));
const relationApi=runInNewContext(relationCode+"\n({METHOD_EPIGRAPH_MAP,METHOD_EPIGRAPH_TITLES,METHOD_STEP_TITLES,METHOD_RELATION_ROLES,methodGateRelations,methodEpigraphRelations,decorateMethodEpigraphs,methodStepAnchor,methodEpigraphAnchor})",{THESIS_FRAMEWORK,MARKET_94_OUTLINE,esc:s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))});
test("Every canonical epigraph and 9.4 child has exactly one creation step; every relation is reciprocal",()=>{
 const {byStep,byEpigraph}=relationApi.METHOD_EPIGRAPH_MAP;
 assert.equal(byStep.size,47);assert.equal(byEpigraph.size,99+Object.keys(THESIS_FRAMEWORK.parts).length);
 for(const [number,links] of byEpigraph){
  assert.equal(links.create.length,1,number);
  for(const role of relationApi.METHOD_RELATION_ROLES)for(const step of links[role])
   assert.ok(byStep.get(step)[role].includes(number),step+" "+number+" "+role);
 }
 for(const [step,links] of byStep){
  const flat=Object.values(links).flat();
  assert.equal(new Set(flat).size,flat.length,step);
  for(const role of relationApi.METHOD_RELATION_ROLES)for(const number of links[role])
   assert.ok(byEpigraph.get(number)[role].includes(step));
 }
 assert.equal(byEpigraph.get("6.1").create[0],"G02.06");
 assert.equal(byEpigraph.get("6.6").create[0],"G02.07");
 assert.equal(byEpigraph.get("9.4.6").create[0],"G03.06");
 assert.equal(byEpigraph.get("11.2").create[0],"G04.01");
 assert.equal(byEpigraph.get("13.3").create[0],"G05.06");
 assert.equal(byStep.get("G05.01").create.length,0);
 assert.equal(byStep.get("G05.01").review.length,99+Object.keys(THESIS_FRAMEWORK.parts).length);
});
test("Both methodology views expose clickable exact anchors and distinguish creation, evidence and review",()=>{
 const api=relationApi,{byStep,byEpigraph}=api.METHOD_EPIGRAPH_MAP;
 for(const [step,links] of byStep){const markup=api.methodGateRelations(step);
  for(const role of api.METHOD_RELATION_ROLES)for(const number of links[role])
   assert.ok(markup.includes('data-method-relation="'+role+'" href="#'+api.methodEpigraphAnchor(number)+'"'),step+" "+number);
 }
 for(const [number,links] of byEpigraph){const markup=api.methodEpigraphRelations(number);
  assert.match(markup,/Se crea en/);
  for(const role of api.METHOD_RELATION_ROLES)for(const step of links[role])
   assert.ok(markup.includes('data-method-relation="'+role+'" href="#'+api.methodStepAnchor(step)+'"'),number+" "+step);
 }
 const placed=new Map();
 api.decorateMethodEpigraphs({querySelector(selector){
  const number=selector.slice("#epigrafe-".length).replaceAll("-",".");
  if(!byEpigraph.has(number))return null;
  const insert=(where,markup)=>placed.set(number,markup);
  return {querySelector:s=>s.includes("framework-subtitle")&&number.split(".").length===2?{insertAdjacentHTML:insert}:null,insertAdjacentHTML:insert};
 }});
 assert.equal(placed.size,99+Object.keys(THESIS_FRAMEWORK.parts).length);
 for(const [number,markup] of placed)assert.equal(markup,api.methodEpigraphRelations(number));
 assert.ok(site.includes('on(nav,"click",followMethodLink)'));
 assert.ok(site.includes('on(main,"click",followMethodLink)'));
 assert.ok(site.includes('decorateMethodEpigraphs(framework)'));
 assert.ok(site.includes('methodGateRelations(id)'));
 assert.ok(site.includes('methodGateRelations(part)'));
});
test("Protocol and thesis standard mirror the canonical relationship register",()=>{
 const api=relationApi,{byStep,byEpigraph}=api.METHOD_EPIGRAPH_MAP;
 const p=read("docs/THESIS_RESEARCH_PROTOCOL.md"),s=read("docs/THESIS_REPORT_STANDARD.md");
 const fmt=ids=>ids.length===99+Object.keys(THESIS_FRAMEWORK.parts).length?"Todos (99 + "+Object.keys(THESIS_FRAMEWORK.parts).length+")":ids.length?ids.join(", "):"—";
 const steps=[...byStep].map(([id,links])=>"| **"+id+"** | "+api.METHOD_RELATION_ROLES.map(role=>fmt(links[role])).join(" | ")+" |");
 const numbers=[...byEpigraph].map(([id,links])=>"| "+id+" · "+api.METHOD_EPIGRAPH_TITLES.get(id)+" | "+api.METHOD_RELATION_ROLES.map(role=>fmt(links[role])).join(" | ")+" |");
 assert.equal(p.split("<!-- BEGIN METHOD_EPIGRAPH_BY_STEP -->")[1].split("<!-- END METHOD_EPIGRAPH_BY_STEP -->")[0].trim().split("\n").slice(2).join("\n"),steps.join("\n"));
 assert.equal(s.split("<!-- BEGIN METHOD_EPIGRAPH_BY_NUMBER -->")[1].split("<!-- END METHOD_EPIGRAPH_BY_NUMBER -->")[0].trim().split("\n").slice(2).join("\n"),numbers.join("\n"));
});
