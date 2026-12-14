# RKLB — G01, revisión material tras el relevo de Codex (14-12-2026)

Candidato, no auditoría independiente ni ratificación. Continuación del PR #288 desde 9c4aa151cd1f563ab8aea854699806e979162e8b y del anexo RKLB_G01_CORPUS_RECONCILIATION_2026-12-14.md. Protocolo institucional 2026-12-14.2. Fecha de corte y de consulta: 14/12/2026. No se repite la recopilación ni se crean nuevas copias en Drive. Se recuperan para lectura las piezas existentes en IDEA LAB, sin modificar permisos. No se publica valoración ni se cambia el estado de ninguna otra tesis.

## 1. Recepción y control del corpus

Se leyó el manifiesto definitivo de Codex, RKLB_G01_CORPUS_MANIFEST_2026-12-14.json, cuyo SHA-256 recalculado es 41685476681c4ee540cb8c3968a266992f86379f0e84f13d9749e4b57c9c68d3. Contiene 158 registros, 158 IDs y 158 hashes distintos. 100 anteriores + 58 altas = 158; 1 paquete de gráficos derivado, 157 piezas fuente, sin identificar esa cifra con 157 hechos económicos independientes. Se verificaron 31 archivos directamente recuperados del Drive institucional en esta pasada: 17 nuevas transcripciones Stock Analysis, 3 EX-99.1 antes ausentes, 3 presentaciones trimestrales 2026, 4 presentaciones estratégicas y 4 documentos FCC. Los 31 SHA-256 coinciden con el manifiesto; no se afirma haber recalculado los 158 por lectura remota en esta ejecución.

Se comprobó además la identidad de bytes con el manifiesto definitivo de 19 EX-99.1 y 5 transcripciones contenidos en ZIP institucional previamente recuperado. Las declaraciones de integridad del informe de Codex se conservan como evidencia del recolector, no como una auditoría independiente. Estado de archivo y estado de lectura material se mantienen separados. Las 73 fechas de publicación nulas del manifiesto no se rellenan por inferencia: cuando la fecha del evento o llamada consta en el texto, se registra como tal y se distingue de la fecha de publicación de la transcripción secundaria.

## 2. G01.05 — Comunicados de resultados: control de cierre del universo definido

El universo consta de 22 EX-99.1: tres de 2021 (el de 8/9 es una actualización semestral, no una publicación autónoma de Q2), 16 de FY2022–25 y 3 de FY2026. Se abrieron los 22 originales exactos, con SHA-256 coincidente (19 miembros del ZIP de anexos + 3 recuperados hoy). Se inspeccionaron encabezado, período y tabla de resultados o texto de titulares. Los tres huecos anteriormente abiertos quedan resueltos en archivo y revisión de sus magnitudes principales:

- [Q3 2021, 15/11/2021, accession 0001193125-21-329944](https://www.sec.gov/Archives/edgar/data/1819994/000119312521329944/d263351dex991.htm): ventas 5.3 MUSD redondeados; guía Q4 23–25 MUSD; expresamente excluía determinadas adquisiciones y efectos de warrants. No comparar como perímetro idéntico sin explicar exclusiones.
- [Q4 FY2022, 28/02/2023, accession 0000950170-23-005103](https://www.sec.gov/Archives/edgar/data/1819994/000095017023005103/rklb-ex99_1.htm): ventas Q4 51.762 MUSD y FY 210.996 MUSD; nueve lanzamientos en FY2022.
- [Q1 2023, 09/05/2023, accession 0000950170-23-019699](https://www.sec.gov/Archives/edgar/data/1819994/000095017023019699/rklb-ex99_1.htm): ventas 54.895 MUSD y tres lanzamientos.

Control de ingresos: en cada uno de los 19 EX-99.1 de FY2022 a Q3 FY2026 se extrajo la primera cifra de la fila consolidada Revenues/Total revenues de la tabla de resultados (miles USD, sin redondeo) y se contrastó con la serie ya conciliada de 10-K/10-Q en RKLB_G01_CORE_RECONCILIATION_AND_TRACKER_2026-12-14.md. Resultado 19/19 coincidencias. Q4 de cada ejercicio se había obtenido por diferencia de FY menos Q1–Q3. El registro reproducible en MUSD es:

| FY | Q1 | Q2 | Q3 | Q4 | Fechas de comunicado (Q1/Q2/Q3/Q4) |
|---|---:|---:|---:|---:|---|
| 2022 | 40.703 | 55.474 | 63.057 | 51.762 | 16/05/22; 11/08/22; 09/11/22; 28/02/23 |
| 2023 | 54.895 | 62.045 | 67.661 | 59.991 | 09/05/23; 08/08/23; 08/11/23; 27/02/24 |
| 2024 | 92.767 | 106.251 | 104.808 | 132.388 | 06/05/24; 08/08/24; 12/11/24; 27/02/25 |
| 2025 | 122.569 | 144.498 | 155.080 | 179.652 | 08/05/25; 07/08/25; 10/11/25; 26/02/26 |
| 2026 | 200.348 | 234.066 | 267.834 | abierto | 07/05/26; 10/08/26; 09/11/26; pendiente |

2021: [EX-99.1 de 08/09/21](https://www.sec.gov/Archives/edgar/data/1819994/000119312521267875/d203150dex991.htm) publica ingresos H1 29.5 MUSD redondeados; 15/11 publica Q3 5.3; [28/02/22](https://www.sec.gov/Archives/edgar/data/1819994/000119312522057939/d263047dex991.htm) publica Q4 27.5 y FY 62.2. Cifras exactas de comparativos 2022: H1 29.472, Q3 5.287, Q4 27.478; suma 62.237 MUSD = 10-K FY2021. No contar H1 como Q2 ni sumar los titulares redondeados para una conciliación exacta. La banda Q4 2021 publicada 23–25 queda por debajo de los ingresos reportados; diferencia de 27.478-25=2.478 MUSD, con reserva de perímetro.

Propuesta G01.05: **listo para revisión** en el universo de 22 comunicados financieros, sin reservar una omisión por los tres anexos anteriormente ausentes. No constituye certificación de todas las notas ni de todos los anexos de eventos; estos se revisan también en G01.09–11.

## 3. G01.06 y G01.08 — Presentaciones: evidencia nueva material

Los 19 PDF trimestrales FY2022–Q3 FY2026, un PDF FY2021Q4 y cuatro estratégicos están en el manifiesto. En esta pasada se abrieron los tres PDF trimestrales 2026 y cuatro estratégicos, con 7/7 coincidencias de SHA-256. Los PDF Q1–Q3 2026 son diapositivas rasterizadas (sin texto extraíble): se renderizó el índice de las 100 diapositivas y se revisaron las páginas seleccionadas a mayor tamaño; no se usó OCR para simular lectura. Los cuatro estratégicos tienen texto extraíble y se consultaron sus secciones materiales; la revisión visual de Investor Day se centró en pp.80, 89–91. No se afirma lectura visual integral de los siete decks.

| Fecha y fuente primaria | Localizador | Evidencia y control |
|---|---|---|
| [Investor Day 21/09/2022](https://investors.rocketlabcorp.com/static-files/4f404f84-0b99-43d9-8442-31a740f7983f) | pp.80,89–91 | Plan histórico de eficiencia, hitos de Neutron, recuperación de Electron y margen SolAero; comparar con resultados sin atribuir vencimiento al objetivo sin fecha. |
| [Q1 2026, 07/05](https://investors.rocketlabcorp.com/static-files/c0bd4327-c3ff-4843-8eae-8b0d8a4d4b82) | pp.6,18,26,29 | Cinco nuevos Neutron dedicados hasta 2029; acceso a liquidez de 2.000 MUSD según definición de la diapositiva, no saldo de caja. 36% de backlog esperado en doce meses. Guía Q2 225–240 MUSD, margen GAAP 33–35%, no GAAP 38–40%, opex GAAP 138–144 MUSD y EBITDA aj. -26 a -20. Cuadra con EX-99.1 y registro. |
| [Q2 2026, 10/08](https://investors.rocketlabcorp.com/static-files/3dde8e68-7ce6-4685-8c0b-17afc94dbb86) | pp.3,21,26,30,33 | Las adjudicaciones de la portada incluyen acontecimientos posteriores al cierre, por lo que no se imputan íntegramente al trimestre. Se mantenía entrega de Neutron a la plataforma Q4 2026, superada por el retraso de octubre. 45.5% de backlog esperado en doce meses; 2.36 mil MUSD redondeados. Guía Q3 coincide con registro: ingresos 250–265, margen GAAP 29–31%, opex 143–149 y EBITDA aj. -23 a -17 MUSD. |
| [Q3 2026, 09/11](https://investors.rocketlabcorp.com/static-files/211ee3e7-2c43-4f30-bca9-f7b8969a8ff3) | pp.5,6,9,15,23,26–29 | Backlog de 3.57 mil MUSD, 117 lanzamientos contratados y 55+ spacecraft en desarrollo/fabricación; no son vuelos realizados. La compañía indica financiación completada y aprobación accionarial de Iridium, quedando aprobaciones regulatorias. Cadencia de fabricación de un vehículo cada ocho días es distinta de cadencia de lanzamiento. |
| [GEOST 27/05/2025](https://investors.rocketlabcorp.com/static-files/709908de-eb38-4668-8c7a-08afe5a59d86) | p.8 | Términos iniciales de la compra, no PPA definitiva; conciliación histórica ya registrada. |
| [SDA T3 19/12/2025](https://investors.rocketlabcorp.com/static-files/d896f69a-3b84-4f0d-aa30-ad7d5475d01b) | pp.3–4 | Adjudicación anunciada 816 MUSD, distinguir posibilidades adicionales y acumulado SDA. |
| [Iridium 29/06/2026](https://investors.rocketlabcorp.com/static-files/70a090f6-58db-4893-bfc0-c31396b152b1) | pp.6,9,11 | 871 MUSD de ingresos, OEBITDA 495, TAM y términos de junio; financiación inicial sustituida, no sumar al puente vigente. |

Q3 2026 p.23 confirma que varias misiones Neutron se vendieron a nuevo precio base 70 MUSD frente a 55 MUSD anterior: (70/55-1) × 100 = +27.2727%. Esto no es precio medio de todo el backlog, ni margen, ni guía de todos los contratos. La diapositiva p.26 confirma 32.9% de la cartera de Q3 esperada dentro de doce meses. Q2 p.30 45.5%, Q3 p.26 32.9%: cambio -12.6 puntos porcentuales. Magnitud orientativa con totales redondeados de las presentaciones: Q2 2.36 × 0.455 = 1.0738 mil MUSD; Q3 3.57 × 0.329 = 1.17453 mil MUSD; aumento aproximado 9.38%, frente al fuerte aumento del total. Ventanas móviles diferentes y cifras redondeadas; no son una guía FY2027, no sumar al modelo como flujo adicional. Con el total exacto Q3 de 3572.965 MUSD de la adenda previa, la estimación de doce meses es 1175.505485 MUSD. Q3 p.28 corrobora que CFO positivo se atribuye a calendario de cobros de hitos; no implica FCF positivo. P.29 reproduce guía Q4 270–290 MUSD, margen GAAP 34–36%, opex GAAP 162–168, EBITDA aj. -20 a -14. No clasificar como resultados.

### Plan de márgenes del Investor Day 2022

Se recuperó la fuente original del Investor Day (93 páginas). P.89: objetivos de largo plazo expresados en proporción a ingresos; el documento no fija fecha de llegada en esa página. Comparación descriptiva, no incumplimiento de una meta vencida; se contrastan con GAAP FY2025, sin asegurar que ajustes contables históricos coincidan. Fuente de realizados: [10-K FY2025](https://www.sec.gov/Archives/edgar/data/1819994/000181999426000013/rklb-20251231.htm), estados consolidados y MD&A, en millones USD. Cada ratio realizado = partida/601.799 × 100.

| Magnitud | Objetivo 2022 | FY2025 MUSD | Ratio FY2025 | Distancia al límite menos exigente |
|---|---:|---:|---:|---:|
| Coste de ventas | 45–50% | 394.618 | 65.5731% | +15.5731 pp |
| Margen bruto derivado | 50–55% | 207.181 | 34.4269% | -15.5731 pp |
| I+D | 15–18% | 270.716 | 44.9845% | +26.9845 pp |
| SG&A | 10–12% | 165.303 | 27.4681% | +15.4681 pp |
| Margen operativo ilustrativo | 20–30% | -228.838 | -38.0257% | -58.0257 pp |

Margen bruto objetivo = 100%-coste de ventas. Margen operativo ilustrativo por combinación de extremos = 100-50-18-12=20% y 100-45-15-10=30%; no presentar como guidance de EBIT publicado ni suponer que los extremos se producen a la vez. P.90 supone 24 misiones anuales en lugar de 12, 50% recuperadas/50% expendables, para un ahorro ponderado de 42%; no usar como reducción de costes observada. P.91 plantea elevar margen SolAero desde ~10% a 30% para Q1 2024: no hay desagregación pública de margen de SolAero validada en esta pasada; no sustituirlo por margen de Space Systems. Se conserva como objetivo fechado no comprobable con los datos agregados disponibles.

Propuesta G01.06: **avanzado**. Quedan lectura dirigida del resto de decks históricos y la fuente de actualización Neutron 14/10/26, que Codex identifica como replay, no PDF oficial. No reabrir búsqueda indiscriminada de PDF; usar comunicado SEC y contrastar el replay si material.

## 4. G01.07 — Control real de transcripciones, no solo número de ficheros

Se recuperaron los 17 HTML Stock Analysis/Quartr nuevos, se recalculó su SHA-256 (17/17), y se extrajeron los bloques de locutor y texto (.transcript-sentence, sin contar navegación o scripts). Se inspeccionaron los pasajes de dirección sobre ejecución, fechas, ingresos y rentabilidad, y los límites del documento. Los cinco legacy se abrieron desde el ZIP, se compararon sus hashes (5/5) y se verificó la existencia aparente de cierre. No se certifica fidelidad al audio, ni se afirma lectura humana exhaustiva de cada línea. Turnos se refieren a los bloques HTML, no a intervenciones oficiales estandarizadas. Fecha = fecha de llamada indicada por la ficha y contrastada con el EX99.1; no fecha de edición de la página.

| FY/Q | Fecha | Bloques | Control de cierre | Ejemplo de evidencia material examinada |
|---|---|---:|---|---|
| 2021Q2/H1 | 08/09/21 | 59 | Sí | Contrato Kinéis de cinco lanzamientos previsto desde 2023; alcance semestral. |
| 2021Q3 | 15/11/21 | 81 | Sí | Objetivo ESCAPADE 2024; expectativa de LC-2 en 1H2022. |
| 2021Q4 | 28/02/22 | 71 | Sí | Guía Q1 2022 42–47 MUSD. |
| 2022Q1 | 16/05/22 | 79 | Sí | Revisión de ingreso por desplazamiento del segundo lanzamiento; incremento de I+D Neutron. |
| 2022Q2 | 11/08/22 | 81 | Sí | Mix de lanzamientos y variabilidad de margen; no extrapolar precio medio. |
| 2022Q3 | 09/11/22 | 96 | Cierre CEO | Condiciona rentabilidad sostenible al descenso del desarrollo de Neutron. |
| 2022Q4 | 28/02/23 | 78 | Sí | Programa inicial Neutron estimado ~250 MUSD hasta llevarlo a plataforma, entonces fin 2024. |
| 2023Q1 | 09/05/23 | 66 | Sí | Meta 15 lanzamientos en 2023. |
| 2023Q2 | 08/08/23 | 79 | Sí | Mantiene 15 lanzamientos; liberación de reserva influye en margen. |
| 2023Q3 | 08/11/23 | 20 | **NO: truncado** | Revisión a 11 lanzamientos en 2023 y expectativa 22 en 2024; falta el final de Q&A. |
| 2023Q4 | 27/02/24 | 87 | Sí | Efecto del retraso de lanzamiento en ingresos Q4 y objetivo Neutron fin 2024. |
| 2024Q1 | 06/05/24 | 93 | Sí | 22 misiones vendidas con advertencia de desplazamientos; Neutron no antes de mitad de 2025. |
| 2024Q2 | 08/08/24 | 84 | Sí | CFO estima intervalo 15–18 lanzamientos del año en Q&A. |
| 2024Q3 | 12/11/24 | 93 | Sí | Inversión Neutron y cobros por hitos condicionan caja. |
| 2024Q4 | 27/02/25 | 74 | Sí | Más de 20 misiones 2025 en manifiesto, uno y tres vuelos Neutron aspirados en 2025 y 2026. |
| 2025Q1 | 08/05/25 | 108 | Sí | Precio medio esperado al alza y CapEx previo al vuelo Neutron. |
| 2026Q3 | 09/11/26 | 105 | Sí | Retraso Neutron 2027, reserva de pérdida en misión inicial, aclaración EBITDA frente a caja. |

Localizadores exactos de las 17 llamadas: registro de URLs y fechas de RKLB_G01_LONG_RANGE_GUIDANCE_AND_CALL_REGISTER_2026-12-14.md, ahora asociados a los originales del manifiesto. Las cinco legacy son Q2–Q4 2025 y Q1–Q2 2026; cierres identificados en el texto, no en la publicidad posterior. La llamada de GEOST no forma parte del denominador trimestral.

**Hallazgo de calidad nuevo G01.07-E01:** el HTML de [Q3 2023 Stock Analysis](https://stockanalysis.com/stocks/rklb/transcripts/87838-q3-2023/) archivado tiene 6.965 palabras en 20 bloques, termina durante la pregunta de Cai von Rumohr sobre precio medio, sin respuesta ni cierre. Se localizó la continuación en [ROIC.ai](https://www.roic.ai/quote/RKLB/transcripts/2023-year/3-quarter), que incluye respuesta sobre precios y otras preguntas de analistas. [Alpha Spread](https://www.alphaspread.com/security/nasdaq/rklb/earnings-calls/q3-2023) identifica 66 turnos, 10.996 palabras y nueve analistas; la métrica de bloques no es comparable literalmente entre proveedores. [Ficha oficial de la llamada](https://investors.rocketlabcorp.com/events/event-details/third-quarter-2023-financial-results-update-and-conference-call) confirma fecha y webcast. Se consultó el pasaje alternativo; no se ha archivado una copia alternativa íntegra, ni contrastado con audio. La coincidencia de hash demuestra que el archivo no cambió, no que la llamada esté completa. Cobertura de copia = 22/22; con cierre textual aparente = 21/22; contraste de audio = 0/22. No marcar 22/22 como transcripciones íntegras. No eliminar el original incompleto: preservar su huella y añadir suplemento legítimo si se consigue. No redistribuir texto de proveedor.

### Cadencia histórica: nuevos controles de cumplimiento

[10-K FY2023](https://www.sec.gov/Archives/edgar/data/1819994/000095017024022160/rklb-20231231.htm), [FY2024](https://www.sec.gov/Archives/edgar/data/1819994/000162828025008724/rklb-20241231.htm) y [FY2025](https://www.sec.gov/Archives/edgar/data/1819994/000181999426000013/rklb-20251231.htm), sección Key Metrics and Select Financial Data / Launch Vehicle Build-Rate and Launch Cadence, reportan 6, 9, 10, 16, 21 lanzamientos FY2021–25, respectivamente. Aproximadamente 8, 12, 11, 14, 24 vehículos fabricados; no sumar fabricación y lanzamientos. Se contrastaron expectativas de la dirección, no el número de contratos firmados:

| FY | Expectativa a fecha de emisión | Realizado | Desviación |
|---|---|---:|---|
| 2023 | 15 en Q1 y Q2 2023 | 10 | -5; -33.3333% |
| 2023 | Revisión a 11 en Q3 2023 | 10 | -1; -9.0909% |
| 2024 | Expectativa de 22 en Q3 2023; 22 vendidas en Q1 2024 con advertencias de retrasos del cliente | 16 | -6 respecto a 22; -27.2727%, no equiparar ventas con compromiso incondicional |
| 2024 | Intervalo revisado 15–18 en Q2 2024 | 16 | Dentro |
| 2025 | Más de 20 misiones en manifiesto Q4 2024 | 21 | Supera el umbral; no es guía puntual |

Cada diferencia porcentual = realizado/objetivo -1. Explicar causas y cambios de fecha en G02; no sumar todas las revisiones como predicciones independientes. La cadencia observada 21/10 -1 = +110% de 2023 a 2025; avance real, aunque no cumple toda meta histórica. Los retrasos de clientes y anomalías pueden afectar ejecución, sin asignar toda desviación a la dirección. No mezclar HASTE y Electron si una fuente separa ambos; los 10-K dan las cifras de vehículos lanzados según su propia definición. Propuesta G01.07: mantener **parcial** por la excepción concreta de Q3 2023, ausencia de audio y revisión material aún selectiva. G01.08: avanzado, con nuevas observaciones verificables del plan 2022 y cadencia.

## 5. G01.11 — FCC e Iridium: control documental de los cuatro escritos

Se recuperaron 4/4 PDF de Drive y se comprobó su hash frente al manifiesto. Lectura material de aviso, cartas y cláusulas relevantes de acuerdos; no dictamen jurídico. Todos pertenecen a GN 26-257.

| Documento | Páginas | Hecho y alcance |
|---|---:|---|
| [DA-26-985, 15/09/2026](https://docs.fcc.gov/public/attachments/DA-26-985A1.pdf) | 5 | pp.1,3: solicitudes aceptadas a trámite; plazos de comentarios 15/10, respuestas 30/10 y réplicas 09/11. Su aceptación no es aprobación. Notificación Team Telecom según NSA y continuidad del acuerdo tras consumación, tal como declaran solicitantes. |
| [Iridium, 09/12/26, ECFS 26110086940](https://www.fcc.gov/ecfs/document/26110086940/1) | 19 | pp.1–2: reenvío a petición del personal FCC del acuerdo DOJ/FBI de 17/08/2001 previamente presentado en septiembre; pp.3–19 anexo histórico. Secciones 3.13 y 7.10: obligaciones de cumplimiento de contratistas y sucesores/afiliadas. No autorización de fusión 2026. |
| [Iridium, 09/12/26, ECFS 26110086941](https://www.fcc.gov/ecfs/document/26110086941/1) | 4 | pp.1,3–4: reenvío de carta 04/10/2011 que extiende a DHS derechos del acuerdo anterior. No aprobación de 2026. |
| [Rocket Lab, 09/12/26, ECFS 26110086945](https://www.fcc.gov/ecfs/document/26110086945/1) | 11 | pp.1–2,4,6–8,10: petición de aprobación, estrategia RL Space, ~2.7M suscriptores, NTN Direct activado 17/11 según empresa y mejoras futuras de capacidad; afirma no oposición. Es posición de solicitante, no fallo de FCC. |

La carta p.6 da 48 haces actuales frente a más de 1.000 futuros: 1.000/48 = 20.8333 veces como mínimo de la cifra ilustrada. Mejora de reutilización 12:1 a 3:1 = cuatro veces; no multiplicar estos factores para obtener ingresos ni afirmar rendimiento técnico probado, ni extraer una cuota de mercado del TAM. P.4 indica activación NTN Direct el 17/11/26 y más de 500 socios; son afirmaciones de la empresa remitidas a otras fuentes, pendientes de verificar en el análisis del negocio. La carta diferencia operación actual de la red y nueva constelación condicionada. El expediente no acredita aprobación definitiva ni cierre consumado. La financiación y previsiones de Iridium siguen siendo hipótesis condicionadas. Los acuerdos de seguridad son restricciones documentales relevantes para futura integración y cumplimiento; costes incrementales no divulgados, no estimar. No se ha hecho búsqueda exhaustiva adicional de todos los escritos nuevos posteriores a las fechas archivadas.

Se cierra la laguna de archivo y lectura de los cuatro documentos concretos FCC; G01.11 permanece avanzado por otras reservas del expediente de adquisiciones. La ausencia de una resolución futura no es un documento crítico ausente al corte: es una condición abierta que se vigila y no se presume resuelta.

## 6. Estado operativo consolidado después del relevo

| ID | Estado operativo | Control y reserva |
|---|---|---|
| G01.01 | Listo para revisión | Identidad, base y horizonte fijados; referencia histórica fechada se revalida en G03. |
| G01.02 | Avanzado | Legado archivado; falta matriz afirmaciones históricas vs evidencia y fórmulas. |
| G01.03 | Avanzado | 5 10-K + 10-K/A íntegros por controles previos; lectura de notas materiales aún no certificada. |
| G01.04 | Avanzado | 16 10-Q y reconciliaciones previas; revisión material de notas restantes. |
| G01.05 | Listo para revisión | 22/22 EX-99.1, 19/19 ventas exactas conciliadas y control 2021 H1/Q3/Q4; anexos de eventos en G01.11. |
| G01.06 | Avanzado | 20 PDF trimestrales (19 + FY2021Q4), 4 estratégicos archivados; 7 nuevos originales contrastados y revisión dirigida de páginas. Faltan restantes decks y replay Neutron según relevancia. |
| G01.07 | Parcial | 22/22 archivos, 21 con cierre aparente; Q3 2023 truncado, alternativa localizada; 0/22 contrastes de audio. |
| G01.08 | Avanzado | Plan 2021, nuevo Investor Day 2022, cadencia 2023–25, guidance trimestral y revisión de métricas. Falta contraste restante de metas relevantes y distinción de horizontes. |
| G01.09 | Avanzado | Proxies verificados; falta cierre de registro de compensación y capital directivo. |
| G01.10 | Avanzado | Puente previo, pendiente conciliación de vencimientos, derechos y caja. |
| G01.11 | Avanzado | 4/4 escritos FCC recuperados y revisados; estado regulatorio y condiciones explícitas. Resto de notas de adquisiciones y contratos materiales. |
| G01.12 | Pendiente | No se ha obtenido revisión independiente de la versión exacta ni se autootorga aprobación. |

2 listos para revisión, 8 avanzados, 1 parcial, 1 pendiente. No es un porcentaje certificado de completitud. Próximo trabajo dirigido: resolver G01.07-E01, terminar notas materiales de capital/proxies y matriz de compromisos; decidir materialidad del contraste de audio y del replay con el revisor, no fabricar aprobación. Se mantiene G01 sin ratificar, 0/5 puertas ratificadas. No se modifican valoración, publicación, modelos ni algoritmos.
