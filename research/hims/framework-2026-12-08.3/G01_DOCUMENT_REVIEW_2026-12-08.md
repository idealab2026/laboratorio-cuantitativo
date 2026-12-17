# HIMS · G01 · Revisión documental técnica (8 de diciembre de 2026)

**Resultado: cobertura del núcleo documental acreditada; G01 pendiente de ratificación independiente y de las reservas documentales indicadas.** No es un acta de aprobación independiente. Esta revisión está fijada al candidato `269b15d4764bec5cb6bb14788e2a7d15c76cd88d` (MD `7c21b1aaea440233ccdfb84aae39c882ea0601d7`, HTML `93b93211cb29bfd092e5bffba2fdb0d937985468`). No se modifican el informe, la valoración QA11, las aprobaciones, el portal ni el estado de las cinco puertas.

## Identidad y alcance

Hims & Hers Health, Inc.; CIK 0001773751; NYSE, acciones ordinarias clase A; ejercicio cerrado el 31 de diciembre; último ejercicio completo FY2025; último período publicado Q3 2026, cerrado 30/09/2026. La cotización congelada del modelo es el cierre 04/12/2026, 14,87 USD, horizonte 31/12/2031. No es el precio de hoy. Las cifras del emisor se leen en la escala declarada en cada tabla (USD, miles, millones, acciones o porcentaje); no confundir EBITDA ajustado con GAAP ni ARPU con ingresos.

## Evidencia ejecutada

El [registro documental G01](G01_DOCUMENT_REGISTER.json) identifica los archivos, enlaces públicos, SHA-256 de los bytes de archivo abiertos, períodos y localizadores. No se vuelcan identificadores privados de Drive ni textos de terceros. La consulta recuperó los originales desde el archivo histórico existente, no desde un supuesto corpus nuevo de IDEA LAB. El catálogo del repositorio contiene 277 entradas incluidas representaciones alternativas; ese número no significa documentos únicos.

| Familia | Esperado | Localizado | Comprobación realizada |
|---|---:|---:|---|
| 10-K FY2021–FY2025 | 5 | 5 | HTML original, iXBRL CIK/formulario/período, presencia de estados de resultados, balance y flujos |
| 10-Q Q1–Q3 de 2021–2026 | 18 | 18 | Igual comprobación en HTML original |
| DEF 14A 2021–2026 | 6 | 6 | HTML original; compensación y propiedad; primeros dos sin etiquetas iXBRL detectadas, fechas del archivo |
| Transcripciones Q4 2020–Q3 2026 | 24 | 24 | PDF de cada período abierto, páginas y texto extraído, Q&A presente; no lectura semántica exhaustiva de todas |
| Presentación o carta trimestral Q4 2020–Q3 2026 | 24 períodos | 24 períodos | 31 archivos incluidos dos presentaciones generales; cobertura por metadatos contrastada con el índice oficial; deck más reciente abierto |
| Comparables TDOC, LFMD, GDRX, DOCS | 8 estados | 8 | Originales HTML/PDF abiertos; períodos y emisores identificados, Doximity FY marzo y semestre septiembre |
| Precio congelado HIMS | 2 fuentes archivadas | 2 | Nasdaq 14,87 USD y archivo IR 14,87 USD, mismo cierre 04/12/2026 |
| Contratos materiales | Cadena base y modificaciones | Localizada | Anexos de Eucalyptus, RCF/RPA y convertibles 2030/2032; sin asumir acceso a términos redactados |
| Reguladores | FTC y DEA, FDA/Novo | Localizados | Originales FTC/DEA abiertos; FDA/Novo referencias anteriores, nueva comprobación integral pendiente |

La página oficial [Quarterly results](https://investors.hims.com/financials/quarterly-results/) confirma la serie de transcripciones, disponibilidad variable de presentaciones/cartas y último trimestre Q3 2026. La [portada IR](https://investors.hims.com/overview/default.aspx) no muestra Q4 publicado ni próximo evento confirmado. No se exige Q4 FY2026 como documento existente. El último deck archivado corresponde a la presentación suplementaria de noviembre de 2026 (39 páginas); se conserva su hash, pero gran parte de sus diapositivas son raster y no se presume extracción de todos sus datos.

## Incidencias y resoluciones

1. **EUC, RCF, RPA, convertibles.** El contrato original de Eucalyptus estaba en la presentación completa del 8-K de 19/02/2026 (Exhibit 2.1). Las dos enmiendas están en Q2/Q3. El RPA y Amendment 4 están en la presentación completa del 01/07/2026; Amendment 5 en Q3. Los dos indentures se localizan en los 8-K 13/05/2025 y 21/05/2026. Queda resuelta la localización documental de esos contratos, no su interpretación jurídica completa ni la financiación futura. Consultar Q3, Note 3 y Note 13, y los anexos enlazados en el registro; conservar redacciones y restricciones.
2. **Llamada Q2 FY2025.** La portada de la copia dice 08-04-2024. El título/contenido es Q2 2025 y el anuncio y 10-Q corresponden a 04/08/2025. El índice registra esa fecha; no se modifica el archivo original.
3. **GoodRx.** Se ha identificado y abierto la copia original del [10-K/A de 24/11/2026, accession 0001809519-26-000224](https://www.sec.gov/Archives/edgar/data/1809519/000180951926000224/0001809519-26-000224-index.htm), que resuelve el enlace pendiente del README de cálculo. La Explanatory Note indica que los errores de reconocimiento Pharma Direct afectaron Q1 y Q2 de 2026, no las cuentas anuales 2025 o anteriores. Modifica conclusiones de controles internos. Los 10-Q/A de esos trimestres (0001809519-26-000226 y 0001809519-26-000228) deben quedar vinculados si se usan sus series individuales; el Q3 de 2026 ya es la fuente trimestral del modelo TTM. No se recalculan pares en G01.
4. **Corte de actualidad.** El índice SEC archivado se recuperó el 07/12 y su cobertura anterior termina el 06/12. Se ha identificado un Form 144 del 07/12 (0001959173-26-008643) mediante dos índices secundarios actuales. El acceso directo al nuevo original SEC falló. No es evidencia de una venta efectuada; no confundirlo con Form 4. Sin el original no se ratifica que el índice vivo esté completamente actualizado. Añadir a seguimiento de gobierno sin cambiar acciones del modelo.
5. **FTC y DEA.** La demanda modificada de 10/11/2026 se conserva como alegaciones, no sentencia; el acto DEA de 02/12 está publicado y la copia de inspección pública tiene distinta paginación. Su entrada en vigor es 01/01/2027; la autoridad temporal referida termina 15/08/2027. Se preserva el límite de lectura declarado en la tesis, no se certifica el cumplimiento jurídico de HIMS.
6. **Precio.** Los dos archivos de HIMS coinciden en 14,87 USD; cuatro series de pares verificadas a 04/12. El precio de referencia no se actualiza al cierre de un día distinto. Los 1.476 registros reportados por Nasdaq son cierres históricos, no por sí solos serie de rentabilidad total ajustada. No acreditan automáticamente alfa de Jensen o comparabilidad.

## Reservas y condición de ratificación

- **G01-R1 (material):** incorporar la evidencia de origen, definición, fechas, ajustes y transformación de las series mensuales del alfa (HIMS, benchmark y libre de riesgo). La presencia de resultados calculados y de cierres HIMS no demuestra procedencia de todas las observaciones.
- **G01-R2:** obtener el Form 144 del 07/12 y completar contraste oficial SEC hasta el corte del día de revisión; el índice archivado no es vivo. No se ha identificado un resultado trimestral posterior a Q3 en el IR.
- **G01-R3:** completar lectura de diapositivas, anexos regulatorios y fuentes sectoriales/gobierno de pares que no se han reabierto íntegramente; precisar localizadores por dato material, fecha, unidad y fuente primaria o secundaria. Revisar las etiquetas internas TWEET-MATH y NUMERIC-REGISTER del índice: son cálculos/registros derivados, no fuentes corporativas primarias.
- **G01-R4:** asociar este registro documental al capítulo 12 y a las entradas de evidencia en la revisión de la tesis maestra. Evitar alterar la versión exacta bajo revisión sin nueva identificación; el registro complementa, no certifica, el índice parcial actual. Los 468 registros de autor y operandos congelados no prueban por sí solos cobertura semántica por ocurrencia.
- **G01-R5:** otro revisor debe emitir el dictamen formal sobre la versión identificada y la evidencia; quien ha preparado/revisado técnicamente este candidato no se autoaprueba. Los análisis de sostenibilidad del moat, rentabilidad, política de capital, guidance y comparabilidad son G02/G03; no se simula su cierre documental.

No queda acreditada la ratificación G01. Las siguientes puertas permanecen pendientes. Este acta sí demuestra ejecución verificable de la revisión del núcleo documental, distingue archivos abiertos de inventario y permite proseguir sin repetir la descarga de los informes históricos. La decisión no implica recomendación de inversión.
