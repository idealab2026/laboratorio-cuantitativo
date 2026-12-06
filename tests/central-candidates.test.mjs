import test from "node:test";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
import {createHash,webcrypto} from "node:crypto";
import {loadCandidates} from "../src/central-candidates.mjs";

const data=await readFile(new URL("../data/strategy-candidates.json",import.meta.url));
const sha=b=>createHash("sha256").update(b).digest("hex");
const hash=sha(data);
const manifest={schema:"idealab.dataset.snapshot.v1",dataset_id:"midas.research.candidates",
 owner_project:"MIDAS",canonical_source:"https://idealab2026.github.io/laboratorio-cuantitativo/data/strategy-candidates.json",
 source_schema:"idea_lab_research_candidate_register_v1",quality:"proposals_without_verified_results",
 sha256:hash,records:3,snapshot:`snapshots/${hash}.json`};
const mock=({local=data,remote=data,meta=manifest}={})=>async url=>{
 const body=url.includes("manifest.json")?meta:url.includes("snapshots/")?remote:local;
 return body===null?new Response("",{status:503}):new Response(Buffer.isBuffer(body)?body:JSON.stringify(body),{status:200});
};
const run=fetcher=>loadCandidates({fetcher,subtle:webcrypto.subtle});

test("Selecciona copia central idéntica sin atribuir resultados",async()=>{
 const result=await run(mock());
 assert.equal(result.status,"central_verified");
 assert.equal(result.doc.candidates.length,3);
 assert.ok(result.doc.candidates.every(c=>c.return_pct===null&&c.positions===null));
});
test("Prefiere el productor ante discrepancia o error central",async()=>{
 const changed=JSON.parse(data);changed.candidates[0].status+=" revisión";
 const other=Buffer.from(JSON.stringify(changed));
 assert.equal((await run(mock({local:other}))).status,"source_differs");
 assert.equal((await run(mock({remote:Buffer.from("{}")}))).status,"origin_only");
 assert.equal((await run(mock({meta:null}))).status,"origin_only");
});
test("No muestra una copia central antigua si falta el productor",async()=>{
 await assert.rejects(()=>run(mock({local:null})));
 const changed=JSON.parse(data);changed.candidates[0].return_pct=2;
 await assert.rejects(()=>run(mock({local:Buffer.from(JSON.stringify(changed))})));
});

test("Manifest count must equal snapshot and old central catalog falls back to current source",async()=>{
 const old=JSON.parse(data);old.candidates.pop();
 const remote=Buffer.from(JSON.stringify(old)),oldHash=sha(remote);
 const result=await run(mock({remote,meta:{...manifest,records:2,sha256:oldHash,snapshot:`snapshots/${oldHash}.json`}}));
 assert.equal(result.status,"source_differs");
 assert.equal(result.doc.candidates.length,3);
 assert.equal((await run(mock({meta:{...manifest,records:2}}))).status,"origin_only");
});
