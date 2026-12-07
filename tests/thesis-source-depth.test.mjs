import test from "node:test";
import assert from "node:assert/strict";
import {readFileSync} from "node:fs";
import {renderCanonicalSource} from "../src/thesis-insights.mjs";
import {semanticBlock,semanticHeading} from "../src/thesis-source-structure.mjs";
const published=JSON.parse(readFileSync(new URL("../data/thesis-reports.json",import.meta.url),"utf8"));
const full=new Map(published.reports.map(d=>[d.ticker,d]));
const record=ticker=>({ticker});
const html=ticker=>renderCanonicalSource(full.get(ticker).source_text,record(ticker));

test("Full-report editorial quality is checked at the end, not just on the first page",()=>{
 assert.deepEqual([...full.keys()].sort(),["ADBE","CAT","HIMS","META","MSFT","NAUT","PLTR","SYM"]);
 for(const ticker of full.keys()){
  const source=full.get(ticker).source_text;
  const output=html(ticker);
  assert.ok(output.length>source.length*.74,ticker+" appears truncated");
  assert.doesNotMatch(output,/NaN|Infinity|undefined/);
  assert.match(output,/class="thesis-source-heading"/);
  assert.match(output,/class="thesis-source-paragraph"/);
  assert.match(output,/class="thesis-source-body"/);
 }
});
test("ADBE late historical archive and approved target matrices remain distinct tables",()=>{
 const output=html("ADBE");
 assert.match(output,/7A\. ARCHIVO DE LA REVISIÓN IA v1\.2/);
 assert.match(output,/7B\. ESCENARIOS FY2031 v1\.3\.4/);
 assert.match(output,/7C\. SERIE FY2021–FY2025 REEXPRESADA/);
 const series=output.match(/<caption>Serie FY2021–FY2025 auditada · QA-09<\/caption>[\s\S]*?<\/table>/)?.[0];
 assert.ok(series,"the audited series should render as a table");
 const rows=[...series.matchAll(/<tr><th scope="row">(FY202[1-5])<\/th><td>([^<]+)<\/td><td>([^<]+)<\/td><td>([^<]+)<\/td><\/tr>/g)]
  .map(([,year,ev,fcf,multiple])=>[year,ev,fcf,multiple]);
 assert.deepEqual(rows,[
  ["FY2021","291.176,75","5.031,68","57,868694×"],
  ["FY2022","155.819,86","5.383,66","28,943109×"],
  ["FY2023","274.465,85","5.945,68","46,162230×"],
  ["FY2024","225.267,13","6.790,14","33,175624×"],
  ["FY2025","131.828,69","7.373,46","17,878810×"]
 ]);
 assert.doesNotMatch(output,/<p[^>]*>FY202[1-5] · EV /);
 assert.match(output,/Archivo v1\.2 · LEGACY, no valoración vigente/);
 assert.match(output,/Escenarios canónicos FY2031 · v1\.3\.4/);
 assert.match(output,/<td>386,86 USD<\/td>/);
 assert.match(output,/<td>534,36 USD<\/td>/);
 assert.match(output,/<td>265,67 USD<\/td>/);
 assert.match(output,/FUENTES PRINCIPALES Y WORKPAPERS/);
});
test("META late source matrices are converted into 6 legible tables with original values",()=>{
 const output=html("META");
 assert.equal((output.match(/thesis-source-semantic-table/g)||[]).length,6);
 assert.match(output,/Escenarios económicos FY2031/);
 assert.match(output,/Puente de caja FY2031/);
 assert.match(output,/Sensibilidades económicas Base/);
 assert.match(output,/Rutas de invalidación/);
 assert.match(output,/Indicadores de seguimiento/);
 assert.match(output,/Thesis Delta · histórica frente a canónica/);
 assert.match(output,/<td>−141,01<\/td>/);
 assert.match(output,/<td>1.250,24 USD<\/td>/);
 assert.match(output,/<td>−44,36%<\/td>/);
 assert.match(output,/class="thesis-source-risk-set"/);
 assert.equal((output.match(/<li><strong>/g)||[]).length,8);
 assert.match(output,/<h4 class="thesis-source-subheading">Por qué el valor terminal domina<\/h4>/);
 assert.match(output,/Fuentes y trazabilidad principal/);
});
test("PLTR final investment conclusion becomes a seven-factor executive grid",()=>{
 const output=html("PLTR");
 assert.match(output,/class="thesis-source-verdict-grid"/);
 assert.equal((output.match(/<dt>/g)||[]).length,7);
 assert.match(output,/<dt>Calidad del negocio<\/dt>/);
 assert.match(output,/<dt>Postura MIDAS<\/dt>/);
 assert.match(output,/62,52 USD/);
 assert.match(output,/Principal razón por la que podríamos estar equivocados/);
 assert.match(output,/FUENTES PRIMARIAS Y TRAZABILIDAD/);
});
test("CAT retains chapter subheads and converts late risk table to seven distinct cards",()=>{
 const output=html("CAT");
 assert.match(output,/<h4 class="thesis-source-subheading">Conversión de beneficios en caja<\/h4>/);
 assert.match(output,/<h4 class="thesis-source-subheading">Riesgos y señales que cambiarían la tesis<\/h4>/);
 assert.match(output,/class="thesis-source-risk-cards"/);
 assert.equal((output.match(/thesis-source-risk-cards[\s\S]*?<\/div>/g)||[]).length,1);
 assert.equal((output.match(/<article><h5>/g)||[]).length,7);
 assert.match(output,/Tecnología y competencia/);
});
test("MSFT heading hierarchy reaches section 10, while approving no fabricated values",()=>{
 const output=html("MSFT");
 assert.match(output,/<h3 class="thesis-source-heading">10\. Fuentes primarias y workpapers separados<\/h3>/);
 assert.match(output,/503,14 USD/);
 assert.match(output,/thesis-source-reference/);
 assert.equal(semanticHeading("7A. ARCHIVO DE LA REVISIÓN IA v1.2","ADBE"),3);
 assert.equal(semanticHeading("Por qué el valor terminal domina","META"),4);
 assert.equal(semanticHeading("La valorización no es una serie anual completa.","META"),0);
});
test("No part of the source matrix is reconstructed when a required cell is missing",()=>{
 const broken=["Proyección/escenario","Bear C","Base B","Bull A","Ingresos FY2031 · BUSD","488,61","","580,62"];
 assert.equal(semanticBlock(broken,0,"META"),null);
});

test("NAUT preserves the four original tables and distinguishes continuity from liquidation",()=>{
 const output=html("NAUT");
 assert.equal((output.match(/thesis-source-semantic-table/g)||[]).length,14);
 for(const label of ["Alcance","Magnitud en MUSD","Salida FY2031, USD por acción","Riesgo material","Alternativa","Directivo (DEF 14A 2026)","Inversor NAUT","Capital institucional observado","Ventas extraordinarias (MUSD)","FCFF económico (MUSD)","Puente de valor al 31/12/2031","Ventas equivalentes (MUSD)","Prueba sobre Bull original","Evidencia que debe obtenerse"])assert.ok(output.includes(label),label);
 assert.match(output,/<th scope="row">Liquidación<\/th><td>0,000<\/td><td>−100,00 %<\/td><td>0,000<\/td>/);
 assert.match(output,/<th scope="row">Central<\/th><td>0,276<\/td><td>−35,16 %<\/td><td>0,151<\/td>/);
 assert.match(output,/<td>1,022<\/td>/);
 assert.match(output,/Tecnología|Capacidad de suministro/);
});
