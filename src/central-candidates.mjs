import {verifyStrategyCandidates} from "./competition-roster.mjs?v=20261206-ilr003";

const CENTRAL="/idealab-data/v1/midas/candidates/";
const ORIGIN="./data/strategy-candidates.json";
const CANONICAL="https://idealab2026.github.io/laboratorio-cuantitativo/data/strategy-candidates.json";
const HEX=/^[a-f0-9]{64}$/;
const MAX=100_000;

async function bytes(url,fetcher){
 const controller=new AbortController(),timer=setTimeout(()=>controller.abort(),4000);
 try{
  const response=await fetcher(url,{cache:"no-store",signal:controller.signal});
  if(!response.ok)throw Error("Fuente no disponible");
  const length=response.headers?.get("content-length");
  if(length&&Number(length)>MAX)throw Error("Archivo demasiado grande");
  const value=await response.arrayBuffer();
  if(value.byteLength>MAX)throw Error("Archivo demasiado grande");
  return value;
 }finally{clearTimeout(timer)}
}
async function digest(raw,subtle){
 if(!subtle)throw Error("SHA-256 no disponible");
 return [...new Uint8Array(await subtle.digest("SHA-256",raw))].map(b=>b.toString(16).padStart(2,"0")).join("");
}
function parse(raw){
 const doc=JSON.parse(new TextDecoder("utf-8",{fatal:true}).decode(raw));
 verifyStrategyCandidates(doc);
 return doc;
}
async function source(fetcher,subtle){
 const raw=await bytes(ORIGIN,fetcher),doc=parse(raw);
 let sha=null;
 try{sha=await digest(raw,subtle)}catch{}
 return {doc,sha};
}
async function central(fetcher,subtle){
 const raw=await bytes(CENTRAL+"manifest.json",fetcher);
 if(raw.byteLength>20_000)throw Error("Manifiesto demasiado grande");
 const m=JSON.parse(new TextDecoder("utf-8",{fatal:true}).decode(raw));
 if(m?.schema!=="idealab.dataset.snapshot.v1"||m.dataset_id!=="midas.research.candidates"||
    m.owner_project!=="MIDAS"||m.canonical_source!==CANONICAL||
    m.source_schema!=="idea_lab_research_candidate_register_v1"||
    m.quality!=="proposals_without_verified_results"||![2,3].includes(m.records)||
    !HEX.test(m.sha256||"")||m.snapshot!==`snapshots/${m.sha256}.json`)throw Error("Manifiesto inválido");
 const snapshot=await bytes(CENTRAL+m.snapshot,fetcher),sha=await digest(snapshot,subtle);
 if(sha!==m.sha256)throw Error("Huella incorrecta");
 const doc=parse(snapshot);
 if(doc.candidates.length!==m.records)throw Error("Conteo incorrecto");
 return {doc,sha};
}

/** Solo se usa el catálogo central cuando coincide con el archivo vigente. */
export async function loadCandidates({fetcher=globalThis.fetch,subtle=globalThis.crypto?.subtle}={}){
 const [a,b]=await Promise.allSettled([source(fetcher,subtle),central(fetcher,subtle)]);
 if(a.status!=="fulfilled")throw Error("Registro de propuestas del proyecto no disponible");
 const direct=a.value,copy=b.status==="fulfilled"?b.value:null;
 if(copy&&direct.sha&&direct.sha===copy.sha)return {...copy,status:"central_verified"};
 return {...direct,status:copy?"source_differs":"origin_only"};
}
