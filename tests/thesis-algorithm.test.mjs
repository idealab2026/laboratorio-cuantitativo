import {series94} from "../src/thesis-cash.mjs";
import {himsCases} from "../src/thesis-choice.mjs";
const priorPaths = himsCases(series94.HIMS.rows,series94.HIMS.operating.options);
import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {createHash} from "node:crypto";
import {sectionRoutes,thesisScenario,valuationExample} from "../src/thesis-algorithm.mjs";
import {THESIS_IMPACT,renderThesisFramework} from "../src/thesis-report.mjs";

const read=path=>readFileSync(new URL("../"+path,import.meta.url),"utf8");
const report=read("research/hims/framework-2026-12-08.3/edition/evidence/HIMS.md");
const reviewed=JSON.parse(read("research/hims/framework-2026-12-08.3/edition/EDITION_FILES.json"));
const close=(actual,expected,tol=1e-8)=>assert.ok(Math.abs(actual-expected)<tol,`${actual} vs ${expected}`);
const rows=report.split("\n").filter(l=>l.startsWith("| ")).map(l=>l.split("|").slice(1,-1).map(s=>s.trim()));
const num=x=>Number(x.split(" ")[0].replaceAll(".","").replace(",","."));

test("The three paths reconcile to the independently reviewed price, dates, DCF and entry limits",()=>{
 const file="evidence/HIMS.md";
 assert.equal(createHash("sha256").update(report).digest("hex"),reviewed.files[file].sha256);
 for(const key of ["bear","base","bull"]){
  const scenario=key[0].toUpperCase()+key.slice(1);
  const x=thesisScenario(key);
  const equity=rows.find(r=>r[0]===scenario&&r[1].includes("FCF normalizado")&&r[4].includes("deuda neta económica"));
  const dcf=rows.find(r=>r[0]===scenario&&r[1]==="31/12/2031 (total)");
  const entries=rows.find(r=>r[0]===scenario&&r[6]==="14,87"&&r[7]?.includes("%")&&r.length===9);
  assert.ok(equity&&dcf&&entries,scenario);
  // The signed study is a baseline for reconciliation, not an instruction to select its price.
  const legacy=reviewed.valuation[key+"Target"];
  close(num(equity[8]),legacy,.00000051);
  close(100*((legacy/14.87)**(365.25/1853)-1),reviewed.valuation[key+"Cagr"]);
  const former=priorPaths.find(z=>z.key===key);
  close(former.flow,num(equity[1]),.00000051);
  const updated={bear:.8998170170356976,base:5.823171104136107,bull:23.88056644100114};
  close(former.price,updated[key]);
  close(x.exit,{bear:2.0718892805778655,base:32.01323734050795,bull:51.217068913893165}[key]);
  close(x.enterprise,x.near+x.far);
  close(x.c.dcf,{bear:2.419455886214098,base:32.5269826613323,bull:50.05120531016}[key],.001);
  close(x.cagr,100*((x.exit/14.87)**(365.25/1853)-1));
  close(former.ev,former.recurrent/.12);
  close(x.enterprise,x.flow*x.multiple);
  close(former.recurrent,former.flow+former.working-5);
  close({bear:.655898,base:8.610842,bull:35.344837}[key],num(dcf.at(-1)),.00000051);
  assert.equal(x.path.length,6);
  close(x.economic,x.flow-x.expansion);
  close(x.economic,x.ebit-x.tax+x.c.da-x.sales*x.c.capex-x.stock-x.working);
  close(x.equity,x.enterprise-x.debt+x.c.proceeds-x.premium);
  close(x.shares*x.exit,x.equity);
  for(const [i,rate] of [10,12,15,20].entries()){
   const alternate=thesisScenario(key,rate);
   close(legacy/(1+rate/100)**(1853/365.25),num(entries[2+i]),.00000051);
   close(alternate.entry*(1+rate/100)**(1853/365.25),x.exit);
   assert.equal(alternate.exit,x.exit);
   assert.equal(alternate.cagr,x.cagr);
  }
 }
});

test("The multiple, financing, options and convertible are applied once, after solving the rights for each scenario",()=>{
 const [lo,mid,hi]=["bear","base","bull"].map(k=>thesisScenario(k));
 assert.equal(lo.c.options,0);
 close(mid.premium,mid.exit*402.5*33.859/1000-402.5);
 close(hi.premium,hi.exit*402.5*33.859/1000-402.5);
 close(mid.claims,-15.117978161822293-mid.premium+1.640075*2.43+2.08564*5.01+4.001*6.21);
 close(mid.c.options,7.726715);
 close(mid.shares+402.5*33.859/1000,mid.titles);
 close((mid.enterprise-mid.debt+mid.paid)/mid.titles,mid.exit);
 close(hi.c.options,7.726715);
 assert.ok(hi.exit>402.5/(402.5*33.859/1000));
 for(const x of priorPaths)close(x.ev,x.e.mean*x.persistence*x.economic);
 for(const x of [lo,mid,hi,thesisScenario("plan")])close(x.multiple,(x.near+x.far)/x.flow);
 assert.notEqual(hi.multiple,mid.multiple);
 assert.equal(valuationExample().exit,mid.exit);
 assert.throws(()=>thesisScenario("typo"));
 assert.throws(()=>thesisScenario("base",0));
});

test("The map covers each canonical section without adding weights to qualitative controls",()=>{
 const html=renderThesisFramework();
 assert.match(html,/class="ta-mandate"/);assert.match(html,/63,07/);assert.match(html,/137,29/);
 assert.deepEqual(Object.keys(sectionRoutes).sort(),Object.keys(THESIS_IMPACT).sort());
 assert.equal((html.match(/data-gate="/g)??[]).length,5);
 assert.equal((html.match(/<optgroup /g)??[]).length,13);
 for(const [id,target] of Object.entries(sectionRoutes)){
  assert.ok(html.includes('id="epigrafe-'+id.replace(".","-")+'"'),id);
  assert.ok(html.includes('<option value="'+id+'">'),id);
  assert.ok(/^G0[1245]$/.test(target)||html.includes('data-node="'+target+'"'),id+" → "+target);
 }
 assert.equal(sectionRoutes["5.7"],"adjustments");
 assert.equal(sectionRoutes["9.6"],"G04");
 assert.equal(sectionRoutes["9.9"],"entry");
 assert.equal(sectionRoutes["12.1"],"G01");
 assert.equal(sectionRoutes["13.4"],"G05");
});

test("Pages ships both versioned diagram assets and no new private dependencies",()=>{
 const build=read(".github/workflows/pages.yml");
 for(const [asset,parent] of [["src/thesis-algorithm.mjs","src/thesis-report.mjs"],["src/thesis-algorithm.css","index.html"]]){
  const contents=read(asset);
  const version=createHash("sha256").update(contents).digest("hex").slice(0,12);
  assert.ok(read(parent).includes(asset.split("/")[1]+"?v="+version));
  assert.ok(build.includes(asset));
  assert.doesNotMatch(contents,/drive\.google\.com|\/Users\/|file:\/\/|fetch\(/);
 }
});

test("Each epigraph routes to documented drivers or a control. HIMS cost lines determine EBIT.",async()=>{
 const {sectionChannels,assumptionBridge}=await import("../src/thesis-algorithm.mjs");
 assert.deepEqual(Object.keys(sectionChannels),Object.keys(THESIS_IMPACT));
 assert.deepEqual(sectionChannels["5.3"],["m"]);
 assert.deepEqual(sectionChannels["9.4"],["x"]);
 assert.deepEqual(sectionChannels["8.1"],["v"]);
 assert.deepEqual(sectionChannels["13.4"],[]);
 for(const [key,expected] of [["base",12.573849673113757],["bear",4.484287767315942],["bull",14],["plan",14.686030769230773]]){
  const m=thesisScenario(key),d=assumptionBridge(m);
  close(d.currentMargin+d.rows.reduce((s,r)=>s+r.points,0),expected);
  close(m.c.margin*100,expected);
  close(m.c.sales*(1+d.growth)**5,m.sales);
  close(m.raw,(m.near+m.far)/m.flow);
 }
 const d=assumptionBridge(thesisScenario());
 close(d.currentMargin,-66.146/890.373*100);
 close(d.rows[4].points,151.482/890.373*100-8.3);
 close(d.weight,(151.482/890.373*100-8.3)/(12.573849673113757-d.currentMargin));
 close(d.stress,.12573849673113757+.083-272.724/2347.637);
 close(d.stressFlow,466.7460953398123+7554.965116279067*(d.stress-.12573849673113757)*.75);
});

test("Pages includes the same versioned notebook reader in the portal and the HIMS delivery",()=>{
 const build=read(".github/workflows/pages.yml");
 const packageScript=read("scripts/audit_hims_complete_release.py");
 for(const [ext,entry] of [["css","index.html"],["mjs","src/site.mjs"]]){
  const asset="src/thesis-reader."+ext;
  const version=createHash("sha256").update(read(asset)).digest("hex").slice(0,12);
  assert.ok(read(entry).includes(asset.split("/")[1]+"?v="+version));
  assert.ok(packageScript.includes("../../"+asset+"?v="));
  assert.ok(read("scripts/audit_public.py").includes('"'+asset+'"'));
  assert.ok(build.split("\n").some(s=>s.trim().startsWith("cp ")&&s.includes(asset)&&s.endsWith("dist/src/")));
  assert.ok(build.includes("test -s dist/"+asset));
 }
});
