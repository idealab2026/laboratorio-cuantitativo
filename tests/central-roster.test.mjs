import test from "node:test";
import assert from "node:assert/strict";
import {readFile} from "node:fs/promises";
import {createHash,webcrypto} from "node:crypto";
import {loadRoster} from "../src/central-roster.mjs";

const data=await readFile(new URL("../data/competition-roster.json",import.meta.url));
const sha=b=>createHash("sha256").update(b).digest("hex");
const digest=sha(data);
const canonical="https://raw.githubusercontent.com/idealab2026/laboratorio-cuantitativo/main/data/competition-roster.json";
const manifest={schema:"idealab.dataset.snapshot.v1",dataset_id:"midas.algorithms.coverage",canonical_source:canonical,
 sha256:digest,records:64,snapshot:`snapshots/${digest}.json`,retrieved_at:null};
const store=()=>{let x=null;return {getItem:()=>x,setItem:(_k,v)=>{x=v},corrupt:()=>{let j=JSON.parse(x);j.text+=" ";x=JSON.stringify(j)}}};
const mocks=({local=data,remote=data,meta=manifest}={})=>async url=>{
 let body=url.includes("manifest.json")?meta:url.includes("snapshots/")?remote:local;
 return body===null?new Response("",{status:503}):new Response(Buffer.isBuffer(body)?body:JSON.stringify(body),{status:200});
};
const run=(fetcher,storage)=>loadRoster({fetcher,storage,subtle:webcrypto.subtle,now:()=>1795946400000});

test("Usa el snapshot central solo cuando coincide con la fuente activa",async()=>{
 const r=await run(mocks(),store());assert.equal(r.status,"central_verified");assert.equal(r.doc.entries.length,64);
});
test("Prefiere la fuente si el snapshot central está desactualizado",async()=>{
 const changed=JSON.parse(data);changed.entries[0].name+=" revisión";
 const r=await run(mocks({local:Buffer.from(JSON.stringify(changed))}),store());
 assert.equal(r.status,"source_differs");assert.equal(r.doc.entries[0].name,changed.entries[0].name);
});
test("Utiliza central verificada si el origen no responde y señala falta de contraste",async()=>{
 const r=await run(mocks({local:null}),store());assert.equal(r.status,"central_unconfirmed");
});
test("Rechaza snapshot alterado y conserva copia local verificable sin red",async()=>{
 const storage=store();await run(mocks(),storage);
 const r=await run(mocks({local:null,meta:null,remote:null}),storage);
 assert.equal(r.status,"offline_cache");assert.equal(r.savedAt,1795946400000);
 storage.corrupt();await assert.rejects(()=>run(mocks({local:null,meta:null,remote:null}),storage));
 const bad=await run(mocks({remote:Buffer.from("{}")}),store());assert.equal(bad.status,"origin_only");
});
