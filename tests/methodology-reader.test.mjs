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
