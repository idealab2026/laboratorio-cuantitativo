# RKLB — G01, conciliación SEC y seguimiento por 12 apartados (2026-12-14)

Candidato, no dictamen independiente. Continuación del PR #288 y de los dos anexos previos. Protocolo institucional 2026-12-14.2 y desglose de G01 publicado mediante PR #290. Corte 14-12-2026; último ejercicio cerrado 2025, último trimestre Q3 2026. USD. No fijar precio objetivo, ni ratificar G01 por integridad técnica. No se altera ninguna otra tesis.

## 1. Control de integridad del corpus SEC principal

Fuente del universo: [SEC submissions CIK 0001819994](https://data.sec.gov/submissions/CIK0001819994.json) y manifiesto institucional RKLB_SEC_CORE_MANIFEST_2026-12-14.json. Se recuperaron los 24 originales no verificados individualmente en las dos iteraciones previas; se recalculó SHA-256 de los 27 expedientes (el 10-Q Q3 2021 desde su ZIP exacto). Resultado 27/27 coincidentes, desglosado en 5/5 10-K, 16/16 10-Q, 1/1 10-K/A y 5/5 DEF14A. No se cuenta el PDF y HTML de la misma accession dos veces. El hash acredita igualdad de bytes con manifiesto, no lectura exhaustiva ni verificación independiente.

| Forma | Período | Accession | SHA-256 del original, coincide |
|---|---|---|---|
| 10-Q | 2021Q3 | 0001193125-21-330184 | 363b85c5bc39be4386dbbe2ee22efd1831a30cc4d4a963cdc29fa38734a5e051 |
| 10-K | 2021 | 0000950170-22-004458 | a59cabc7b8802fd041c661dda395f5882246da5852ec24feabc6fe48ca310eea |
| 10-Q | 2022Q1 | 0000950170-22-010114 | 2b2d2944f7e10113416696996bb93fd4c22d23029616c518a14be898d498c99a |
| DEF14A | 2022 | 0001193125-22-136760 | 3ad389cd198b4c987632e3563fca8219b19f45a21261bf1516163a75794b931e |
| 10-Q | 2022Q2 | 0000950170-22-016921 | b1070b98e3b157875aee7fb164a02a5444b70b01a9b71698aa6544f36c257bea |
| 10-Q | 2022Q3 | 0000950170-22-023923 | 9c60a8585d9d3cae4f2d9fdc02f9811f535b69e3b5deb7eb1044431b49d03d52 |
| 10-K | 2022 | 0000950170-23-006499 | 9c7fda5428ac90c76b29a78669c07f5a3a75cb6e03f122ed77297d2f90a12b67 |
| DEF14A | 2023 | 0001193125-23-127526 | 6ba65c85b07d76b48ead40bdba4da0f41c130399f73f05aa0d017992723b262b |
| 10-Q | 2023Q1 | 0000950170-23-019756 | 7fd846e25bb19a0b6dfe2cdf5aec8f0e29f7e28bc3458c908bc5fbacac24b8dd |
| 10-Q | 2023Q2 | 0000950170-23-039896 | 1abc29f57b8fc232e565798cacd1945b6a122bb3a13420e3f1e5488d896e2429 |
| 10-Q | 2023Q3 | 0000950170-23-061189 | 0e7fa1d13ebd18f204b042c90a0288adf2ef765e998912dcb9ce23ba49473559 |
| 10-K | 2023 | 0000950170-24-022160 | 3c1ae390b4a199e3768c0160cc327485db8b2f63fb24d24607cd181d68159325 |
| 10-Q | 2024Q1 | 0000950170-24-053646 | 35bbb79c7efa27f0265450f5b66255771bcdc51a1feb09241ca90e8e92d3af3c |
| DEF14A | 2024 | 0000950170-24-047569 | 3a99f7a33636fd64bd8f3e47be277856b9df3979e3e78628f1808c6180d12b06 |
| 10-Q | 2024Q2 | 0000950170-24-094122 | 2bc2418eb7ff7751d077428e76ff7db522642755f95d37819e708061452566f5 |
| 10-Q | 2024Q3 | 0000950170-24-125529 | 153a6363343b986fe4e239b4da17e228e27978f316cc8e58d84a001f0c4f0a38 |
| 10-K | 2024 | 0001628280-25-008724 | 8da71d71ef4402c7a3c5b8d51157b4085b914638688f295d8737faa9fecd1907 |
| 10-K/A | 2024 | 0001628280-25-021054 | fe87fcf36d847de3b975ed2865ed01c0cb5371c793a934a9c590503905b49c6f |
| 10-Q | 2025Q1 | 0001628280-25-023857 | 18898fede752ed252902aceadbf78f5ed2dfc765f0a302b13232c7938380e70a |
| 10-Q | 2025Q2 | 0001628280-25-038936 | 22581a06c8c489a83c747205d979737b16764eb9ef09464fe2a08c95eca86024 |
| DEF14A | 2025 | 0001628280-25-034791 | 0401dc8e48c12c40ad717593db490c6ffc5b9bcbffab5927bffbece739fb6e9d |
| 10-Q | 2025Q3 | 0001819994-25-000021 | 60d2c688ed3e24e772868db47da06ee1cf0bb9c8045f41b7ca40ceb9f7afaa56 |
| 10-K | 2025 | 0001819994-26-000013 | af2bfc1083a8434bc8af43a92af45b0e953c799db20ae28f754f7173577194f8 |
| 10-Q | 2026Q1 | 0001819994-26-000028 | bd4d0660352b09cb57c323a11119a05f8c7b9851bd636820ae0f916db381595e |
| DEF14A | 2026 | 0001628280-26-023922 | 01b2c77f1465fc8681348d9641c7417dadfd5a1a82529162c842d393fc0365b5 |
| 10-Q | 2026Q2 | 0001819994-26-000062 | 4bbd2f9db078029c20cf13d3bd7b47b413dc0378cffe3aadc0e6e77c490aa31b |
| 10-Q | 2026Q3 | 0001819994-26-000074 | a95d7cf673c04696ffc81133f772950c4eb40dc5b851df94edf24b9c5319be49 |

Localizador SEC público para cada accession: https://www.sec.gov/Archives/edgar/data/1819994/ seguido de la accession sin guiones y de /<accession con guiones>-index.htm. El [10-K/A 2024, Explanatory Note](https://www.sec.gov/Archives/edgar/data/1819994/000162828025021054/rklb-20241231.htm) incorpora Items 10–14 de Part III de gobierno y compensación por no poder publicar el proxy en el plazo de 120 días, sin reexpresar estados financieros. Leer conjuntamente con original.

## 2. Conciliación de estados históricos

Extracción de los 21 10-K/10-Q originales, sin sumar documentos modificados o versiones de la misma fecha. Se filtraron contextos iXBRL sin dimensión, con inicio y fin exactos, y se aplicaron scale y sign. Magnitudes comparadas: RevenueFromContractWithCustomerExcludingAssessedTax, GrossProfit, OperatingIncomeLoss, NetIncomeLoss, NetCashProvidedByUsedInOperatingActivities, PaymentsToAcquirePropertyPlantAndEquipment, ResearchAndDevelopmentExpense y ShareBasedCompensation. Para cada (tag, inicio, fin) con observación única en al menos dos informes, desde 2021, se contrastaron los importes USD sin redondeo. Resultado: 185 grupos repetidos, cero discrepancias; incluye 32 grupos comparativos del control exclusivamente anual. No mide la corrección de toda la contabilidad ni cubre todas las notas.

MUSD, de los estados consolidados y notas de segmentos de cada 10-K. R&D y SBC son conceptos distintos, no sumar SBC a R&D.

| FY | Ingresos | Launch | Space Systems | Beneficio bruto | GP Launch | GP Space | EBIT | Neto | CFO | CapEx | FCF de caja | R&D | SBC |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2021 | 62.237 | 38.971 | 23.266 | -1.893 | -14.856 | 12.963 | -102.053 | -117.320 | -71.791 | 25.699 | -97.490 | 41.765 | 32.557 |
| 2022 | 210.996 | 60.685 | 150.311 | 18.990 | -6.954 | 25.944 | -135.204 | -135.944 | -106.538 | 42.412 | -148.950 | 65.168 | 55.649 |
| 2023 | 244.592 | 71.894 | 172.698 | 51.409 | 8.067 | 43.342 | -177.918 | -182.571 | -98.867 | 54.707 | -153.574 | 119.054 | 53.461 |
| 2024 | 436.214 | 125.376 | 310.838 | 116.149 | 34.590 | 81.559 | -189.801 | -190.175 | -48.890 | 67.093 | -115.983 | 174.394 | 56.816 |
| 2025 | 601.799 | 199.042 | 402.757 | 207.181 | 81.270 | 125.911 | -228.838 | -198.209 | -165.521 | 156.285 | -321.806 | 270.716 | 71.099 |

FCF caja = CFO - CapEx total reportado. Los ingresos y beneficios brutos de segmentos suman el consolidado en los cinco ejercicios. El crecimiento incluye cambios de perímetro; no atribuirlo a crecimiento orgánico. Fuentes: [FY21](https://www.sec.gov/Archives/edgar/data/1819994/000095017022004458/rklb-20211231.htm), [FY22](https://www.sec.gov/Archives/edgar/data/1819994/000095017023006499/rklb-20221231.htm), [FY23](https://www.sec.gov/Archives/edgar/data/1819994/000095017024022160/rklb-20231231.htm), [FY24](https://www.sec.gov/Archives/edgar/data/1819994/000162828025008724/rklb-20241231.htm), [FY25](https://www.sec.gov/Archives/edgar/data/1819994/000181999426000013/rklb-20251231.htm).

## 3. Control trimestral reproducible

Los ingresos Q1–Q3 de cada año son del 10-Q (período de tres meses). Q4 = ingresos 10-K - Q1 - Q2 - Q3. Los cuatro Q4 obtenidos coinciden con los resultados incluidos en la serie de guidance anterior. Toda la serie de 19 ingresos 2022Q1–2026Q3 coincide con los valores de la adenda.

| FY | Q1 | Q2 | Q3 | Q4 derivado | Total FY / 9M |
|---|---:|---:|---:|---:|---:|
| 2022 | 40.703 | 55.474 | 63.057 | 51.762 | 210.996 |
| 2023 | 54.895 | 62.045 | 67.661 | 59.991 | 244.592 |
| 2024 | 92.767 | 106.251 | 104.808 | 132.388 | 436.214 |
| 2025 | 122.569 | 144.498 | 155.080 | 179.652 | 601.799 |
| 2026 | 200.348 | 234.066 | 267.834 | abierto | 702.248 |

CFO y CapEx del 10-Q son YTD; para Q2/Q3 restar el acumulado anterior. No usar la magnitud YTD como trimestre independiente.

| Período | CFO YTD | CapEx YTD | CFO del trimestre | CapEx del trimestre | FCF de caja trimestral |
|---|---:|---:|---:|---:|---:|
| 2026Q1 | -50.332 | 27.065 | -50.332 | 27.065 | -77.397 |
| 2026Q2 | -134.407 | 53.112 | -84.075 | 26.047 | -110.122 |
| 2026Q3 | -127.254 | 84.185 | 7.153 | 31.073 | -23.920 |

Total 9M = -211.439. CFO positivo de Q3 no equivale a FCF positivo. La explicación del CFO sobre cobros de hitos de programas es una declaración de la dirección pendiente de contraste audio. No inferir FCF recurrente positivo.

## 4. Guidance 2026: ampliación multivariable (15 comparaciones nuevas respecto a ingresos)

Banda de referencia del EX99.1 precedente; resultados del EX99.1 correspondiente y 10-Q para GAAP. MUSD salvo márgenes %. Gastos expresados positivos; EBITDA como resultado firmado (menos negativo es favorable).

| Métrica | Q1 guía | Q1 real | Q2 guía | Q2 real | Q3 guía | Q3 real | Q4 guía pendiente |
|---|---|---:|---|---:|---|---:|---|
| Margen bruto GAAP | 34–36 | 38.18 | 33–35 | 36.13 | 29–31 | 33.63 | 34–36 |
| Margen bruto no GAAP | 39–41 | 43.0 | 38–40 | 41.5 | 35–37 | 38.4 | 39–41 |
| Opex GAAP | 120–126 | 132.462 | 138–144 | 142.090 | 143–149 | 169.260 | 162–168 |
| Opex no GAAP | 106–112 | 105.079 | 120–126 | 115.741 | 121–127 | 130.177 | 136–142 |
| EBITDA ajustado | -27 a -21 | -11.751 | -26 a -20 | -8.833 | -23 a -17 | -18.047 | -20 a -14 |

Fuentes: [25Q4](https://www.sec.gov/Archives/edgar/data/1819994/000181999426000012/rklb-02262026ex991.htm), [26Q1](https://www.sec.gov/Archives/edgar/data/1819994/000181999426000027/rklb-05072026ex991.htm), [26Q2](https://www.sec.gov/Archives/edgar/data/1819994/000181999426000061/rklb-08102026ex991.htm), [26Q3](https://www.sec.gov/Archives/edgar/data/1819994/000181999426000073/rklb-11092026ex991.htm): Guidance, Statements of Operations y reconciliaciones no GAAP. 10-Q: mismos localizadores de sección de los estados.

Cálculos margen GAAP = GP/revenue: Q1 76.493/200.348, Q2 84.576/234.066, Q3 90.071/267.834. Opex GAAP = GP - EBIT: Q1 76.493-(-55.969), Q2 84.576-(-57.514), Q3 90.071-(-79.189). Desviación Opex GAAP por encima del techo Q1 = 132.462-126 = 6.462, Q3 = 169.260-149 = 20.260; Q3 no GAAP = 130.177-127 = 3.177. EBITDA ajustado supera la banda Q1/Q2 y queda dentro Q3. Tres márgenes GAAP y tres no GAAP sobre el techo; 2 incumplimientos de gasto GAAP, 1 no GAAP. No extrapolar la tasa histórica de acierto de ingresos como fiabilidad general. Las explicaciones de SBC y costes de transacción se deben contrastar con notas y no dar por hecho que todo gasto extraordinario desaparece. El margen no GAAP y el EBITDA ajustado provienen de conciliación de la dirección, no equivalen a caja.

## 5. G01.06 presentaciones: fuentes primarias y alcance real

Consulta 14/12. El índice de [presentaciones oficiales](https://investors.rocketlabcorp.com/events-presentations/presentations) y [resultados](https://investors.rocketlabcorp.com/financial-information/quarterly-results) identifica materiales trimestrales y especiales; la apertura de la versión indexada es anterior a la ficha reciente de Q3 2026. Los subdirectorios institucionales FY2024, FY2025 y FY2026 se inspeccionaron y están vacíos; hay 4 presentaciones históricas en el ZIP legacy y 4 anexos EX99.2 en el ZIP de resultados. Estos últimos pueden depender de imágenes separadas, no se equiparan automáticamente a PDF completo.

| Documento | Fecha | Páginas | Estado de lectura / localizador |
|---|---|---:|---|
| [SDA Tranche 3](https://investors.rocketlabcorp.com/static-files/d896f69a-3b84-4f0d-aa30-ad7d5475d01b) | 2025-12-19 | 10 | Texto pp. 3–4 y 6–7; captura no disponible |
| [Q4 FY2025](https://investors.rocketlabcorp.com/static-files/be9441ad-c07f-49c2-ad50-531fd77180ee) | 2026-02-26 | 36 | Texto consultado; inspección visual pp. 3 y 10 |
| [Q1 2026](https://investors.rocketlabcorp.com/static-files/c0bd4327-c3ff-4843-8eae-8b0d8a4d4b82) | 2026-05-07 | 32 | PDF localizado, texto no extraíble; página 3 vista |
| [Iridium](https://investors.rocketlabcorp.com/static-files/70a090f6-58db-4893-bfc0-c31396b152b1) | 2026-06-29 | 12 | Texto completo disponible; páginas 6 y 11 vistas |
| [Q2 2026](https://investors.rocketlabcorp.com/static-files/3dde8e68-7ce6-4685-8c0b-17afc94dbb86) | 2026-08-10 | 36 | PDF identificado; texto y captura no disponibles |
| Neutron update | 2026-10-14 | N/D | Ficha IR localizada, PDF original sin acceso directo |
| Q3 2026 | 2026-11-09 | N/D | Ficha IR localizada, PDF original sin acceso directo |

En esta ejecución 5 enlaces PDF directos resueltos, 3 documentos con texto y una revisión visual adicional limitada. Descarga directa desde el entorno falló por resolución de dominio; no se han archivado copias nuevas ni hashes PDF. No confundir fichas localizadas con lectura completa.

Evidencia material:
- SDA, 19/12/2025: adjudicación de 816 MUSD comunicada por RKLB, 18 satélites; potencial cercano a 1.000 MUSD incluye oportunidades adicionales, no adjudicación de 1.000 MUSD. La [SDA, anuncio de 19/12/2025](https://www.sda.mil/space-development-agency-makes-awards-to-build-72-tracking-layer-satellites-for-tranche-3/) corrobora cuatro adjudicatarios, 18 unidades cada uno, total del programa ~3.500 MUSD y lanzamiento FY2029. No adjudicar a RKLB el total del programa.
- Iridium, p.6: 871 MUSD de ingresos FY2025 y 495 MUSD de OEBITDA; margen 495/871=56.83%, redondeado al 57% por la dirección. 2,55 M de suscriptores a 31/03/26. P.9: TAM de >100.000 MUSD basado en Novaspace, no ventas ni cuota de mercado; requiere contraste de definición en G02. P.11: financiación puente 3.600 MUSD histórica, sustituida en septiembre (ver adendas). No usar como deuda vigente ni duplicar caja.

## 6. G01.07: contraste selectivo de transcripciones y Q&A

Las llamadas oficiales están listadas en [eventos IR](https://investors.rocketlabcorp.com/events-presentations/events), pero no se reprodujo el audio ni se descargaron sus originales. Se localizaron transcripciones de terceros y se examinaron extractos con preguntas y respuestas de Q1–Q3 2026. Son evidencia secundaria de declaraciones; no se certifica una lectura completa, archivo individual ni audio.

| Llamada | Fuente secundaria | Hallazgo / control |
|---|---|---|
| 2026-05-07 Q1 | [Motley Fool](https://www.fool.com/earnings/call-transcripts/2026/05/08/rocket-lab-rklb-q1-2026-earnings-transcript/) | Q&A: Beck describe capacidad de diseño de fábrica de 52 Electron/año con inversión incremental; no equivale a producción alcanzada. Spice atribuye a programas SDA un perfil de margen menor que otras líneas; verificar. |
| 2026-08-10 Q2 | [StockAnalysis](https://stockanalysis.com/stocks/rklb/transcripts/662835-q2-2026/) | Spice: previsión de EBITDA ajustado positivo tras primer vuelo exitoso, y caja positiva 18–24 meses después del cambio de EBITDA, condicionada a inversión en flota. La transcripción etiqueta erróneamente como segundo trimestre la guía 250–265, que el EX99.1 fecha para Q3. |
| 2026-11-09 Q3 | [StockAnalysis](https://stockanalysis.com/stocks/rklb/transcripts/729286-q3-2026/), [MarketBeat](https://www.marketbeat.com/earnings/reports/11-9-2026-rocketlab-stock/) | CFO explica CFO positivo por cobros de hitos (aprox. 00:20:21 en segunda fuente); continúa consumo por inversión. Discrepancias de locutor/plazo de EBITDA y caja en transcripciones secundarias: no fijar plazo numérico Q3 sin audio. |
| 2026-02-26 Q4 2025 | [StockAnalysis](https://stockanalysis.com/stocks/rklb/transcripts/402485-q4-2025/) | Ficha y extracto inicial de segmentos localizado; lectura integral pendiente. |

La fuente [EX99.1 Q3](https://www.sec.gov/Archives/edgar/data/1819994/000181999426000073/rklb-11092026ex991.htm) confirma 16 misiones Neutron contratadas y precio base de 70 MUSD para varias misiones, no el precio medio ni precio de todas. Separar backlog contratado y fechas de realización, coste marginal, capacidad y cash; no multiplicar mecánicamente todo el backlog por ese precio.

## 7. Seguimiento G01.01–G01.12 (no constituye ratificación)

| ID | Estado operativo | Evidencia verificable | Pendiente |
|---|---|---|---|
| G01.01 | Avanzado | Emisor, CIK, Nasdaq, USD, corte 14/12, cierre fiscal 31/12, horizonte 2031 | Precio de referencia fechado no fijado, convención del año base y derechos a completar |
| G01.02 | Avanzado | 16/16 legacy verificados en iteración previa | Registro de afirmaciones históricas y revisión de fórmulas |
| G01.03 | Avanzado | 5/5 10-K + 1/1 10-K/A íntegros, serie anual y segmentos conciliados | Lectura material de notas, riesgos y adquisiciones no cubierta completamente |
| G01.04 | Avanzado | 16/16 10-Q íntegros; 19 ingresos trimestrales y 185 grupos comparativos de 21 estados | Resto de notas materiales y comparabilidad de perímetro |
| G01.05 | Avanzado | 29/29 anexos del paquete anterior; 3 lagunas de contenido abordadas en adendas | Completar archivo individual exacto de los anexos ausentes |
| G01.06 | Parcial | 5 enlaces PDF directos, 3 textos y revisión visual parcial; legado y anexos ya localizados | Originales individuales, inspección de PDF restantes, cobertura histórica |
| G01.07 | Parcial | Extractos de Q&A Q1–Q3 2026 y fuente Q4 FY2025 localizada; 5 legacy | Archivar/contrastar audio y transcripciones por período; resolver discrepancias |
| G01.08 | Avanzado | 19/19 ingresos comparables reconciliados; 15 observaciones de otras métricas en 2026 (3 de margen GAAP ya tratadas en adenda); cronología Neutron | Histórico de restantes métricas, revisiones y metas plurianuales |
| G01.09 | Avanzado | 5/5 DEF14A íntegros; proxy 2026 y voto de mayo tratados | Lectura de proxies anteriores, Forms 4 y acuerdos de incentivos |
| G01.10 | Avanzado | Puente de capital de septiembre y financiación Iridium; CFO y CapEx conciliados | Vencimientos, caja restringida, opciones y futuras necesidades; no duplicar emisiones |
| G01.11 | Parcial | Presentación y prospecto Iridium; SDA contrastado con organismo; contrato NASA previo | Originales regulatorios recientes, documentación histórica de otras adquisiciones |
| G01.12 | Pendiente | PR #288 abierto, sin comentarios ni revisión independiente al inicio de esta ejecución | Dictamen sobre versión exacta una vez resueltas omisiones materiales |

8 avanzados, 3 parciales, 1 pendiente. No se atribuye un porcentaje global. El avance material de esta pasada es la verificación completa del corpus SEC identificado, los estados históricos reconciliados y el contraste de nuevos aspectos de guidance y Q&A. El registro no implica G01 PASS ni autorización de valoración/publicación. Las fuentes secundarias no se sustituyen por hechos primarios. No se ha modificado Drive salvo lectura de originales existentes; no hay nuevas copias archivadas de materiales IR.
