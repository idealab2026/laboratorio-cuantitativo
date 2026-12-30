import {verifyFullRoster} from "./competition-roster.mjs";

const CENTRAL = "/idealab-data/v1/midas/coverage/";
const ORIGIN = "./data/competition-roster.json";
const CANONICAL = "https://raw.githubusercontent.com/idealab2026/laboratorio-cuantitativo/main/data/competition-roster.json";
const CACHE_KEY = "idealab.midas.roster.verified.v1";
const MAX = 2_000_000;
const HEX = /^[a-f0-9]{64}$/;

async function digest(bytes, subtle){
 if(!subtle)throw Error("SHA-256 no disponible");
 return [...new Uint8Array(await subtle.digest("SHA-256",bytes))].map(b=>b.toString(16).padStart(2,"0")).join("");
}

async function getBytes(url, fetcher){
 const controller=new AbortController(), timer=setTimeout(()=>controller.abort(),4000);
 try{
  const response=await fetcher(url,{cache:"no-store",signal:controller.signal});
  if(!response.ok)throw Error("Fuente no disponible");
  const length=response.headers?.get("content-length");
  if(length&&Number(length)>MAX)throw Error("Archivo demasiado grande");
  const bytes=await response.arrayBuffer();
  if(bytes.byteLength>MAX)throw Error("Archivo demasiado grande");
  return bytes;
 }finally{clearTimeout(timer)}
}

function parse(bytes){
 const text=new TextDecoder("utf-8",{fatal:true}).decode(bytes);
 const doc=JSON.parse(text);
 if(verifyFullRoster(doc).count!==64)throw Error("El catálogo base requiere 64 registros");
 return {doc,text};
}

async function origin(fetcher,subtle){
 const bytes=await getBytes(ORIGIN,fetcher), parsed=parse(bytes);
 let sha=null;try{sha=await digest(bytes,subtle)}catch{}
 return {...parsed,sha,origin:"project"};
}

async function central(fetcher,subtle){
 const mb=await getBytes(CENTRAL+"manifest.json",fetcher);
 if(mb.byteLength>20_000)throw Error("Manifiesto demasiado grande");
 const manifest=JSON.parse(new TextDecoder("utf-8",{fatal:true}).decode(mb));
 if(manifest?.schema!=="idealab.dataset.snapshot.v1"||manifest.dataset_id!=="midas.algorithms.coverage"||
    manifest.canonical_source!==CANONICAL||!HEX.test(manifest.sha256||"")||manifest.records!==64||
    manifest.snapshot!==`snapshots/${manifest.sha256}.json`)throw Error("Manifiesto inválido");
 const bytes=await getBytes(CENTRAL+manifest.snapshot,fetcher), sha=await digest(bytes,subtle);
 if(sha!==manifest.sha256)throw Error("Huella de snapshot no coincide");
 return {...parse(bytes),sha,origin:"central",sourceRetrievedAt:manifest.retrieved_at??null};
}

function save(storage,selected,now){
 if(!storage||!selected.sha)return;
 try{storage.setItem(CACHE_KEY,JSON.stringify({text:selected.text,sha:selected.sha,savedAt:now()}))}catch{}
}

async function cached(storage,subtle){
 try{
  const record=JSON.parse(storage?.getItem(CACHE_KEY)||"null");
  if(!record||typeof record.text!=="string"||!HEX.test(record.sha||"")||
     !Number.isFinite(record.savedAt)||record.savedAt<=0)throw Error("Copia no válida");
  const bytes=new TextEncoder().encode(record.text);
  if(bytes.byteLength>MAX||await digest(bytes,subtle)!==record.sha)throw Error("Copia alterada");
  return {...parse(bytes),sha:record.sha,origin:"cache",savedAt:record.savedAt};
 }catch{return null}
}

/** No confundir fecha de captura local con fecha de publicación del dato. */
export async function loadRoster({fetcher=globalThis.fetch,storage=null,subtle=globalThis.crypto?.subtle,now=Date.now}={}){
 const [a,b]=await Promise.allSettled([origin(fetcher,subtle),central(fetcher,subtle)]);
 const direct=a.status==="fulfilled"?a.value:null, copy=b.status==="fulfilled"?b.value:null;
 let chosen;
 if(direct&&copy&&direct.sha&&direct.sha===copy.sha)chosen={...copy,status:"central_verified"};
 else if(direct)chosen={...direct,status:copy?"source_differs":"origin_only"};
 else if(copy)chosen={...copy,status:"central_unconfirmed"};
 else{const saved=await cached(storage,subtle);if(!saved)throw Error("Catálogo no verificable");return {...saved,status:"offline_cache"}}
 save(storage,chosen,now);
 return chosen;
}
