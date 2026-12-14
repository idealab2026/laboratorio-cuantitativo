# RKLB — G01, expediente consolidado para revisión independiente (14/12/2026)

**Estado: CANDIDATO A REVISIÓN; G01 NO RATIFICADA.** Relevo del analista, no acta de aprobación. Protocolo institucional 2026-12-14.2 y AGENTS.md. Corte documental 14/12/2026. Base del expediente: commit 0af9f0557586352a5eebbc420e67c6ad3e6812b6, PR #288. El dictamen deberá identificar el SHA final examinado, no únicamente la fecha ni la rama. No publicar ni fusionar como tesis ratificada. No se modifican modelos, valoraciones, otras empresas ni motores.

## 1. Alcance y regla de cierre

Se conserva el corpus de 158 objetos de IDEA LAB, 157 piezas fuente y un paquete derivado, según manifiesto RKLB_G01_CORPUS_MANIFEST_2026-12-14.json (SHA-256 41685476681c4ee540cb8c3968a266992f86379f0e84f13d9749e4b57c9c68d3). El conjunto acordado por Codex está recopilado. No se vuelve a descargar la serie ni se añaden copias Drive en esta iteración. El registro de revisión no prueba que cada página de cada original haya sido leída íntegramente, ni que todas las 158 huellas hayan sido recalculadas de nuevo por el analista. La cobertura se evalúa por relevancia, fecha y fuente. Las reservas se someten al revisor para determinar cuáles son críticas y cuáles pueden trasladarse a G02/G03. No se reduce una obligación metodológica mediante un cambio de nombre del estado.

## 2. G01.07 — Tratamiento de la llamada Q3 2023 truncada

El archivo de Stock Analysis archivado por Codex de Q3 2023 termina durante la pregunta de Cai von Rumohr; se preserva el original y su huella. Se abrió la [versión alternativa de ROIC.ai](https://www.roic.ai/quote/RKLB/transcripts/2023-year/3-quarter), que incluye el tramo de respuesta a Cai, preguntas posteriores y cierre explícito del operador. El proveedor muestra fecha 09/11/2023; la fecha de la llamada se fija por el [EX99.1 del 08/11/2023](https://www.sec.gov/Archives/edgar/data/1819994/000095017023061155/rklb-ex99_1.htm) y la [ficha de la conferencia del emisor](https://investors.rocketlabcorp.com/events/event-details/third-quarter-2023-financial-results-update-and-conference-call). No se declara que las dos transcripciones procedan de audios independientes. No se ha archivado una copia íntegra alternativa ni reproducido el audio oficial.

Nuevos controles del tramo que faltaba, con localizador por interlocutor y referencia escrita:

| Tema | Pasaje secundario consultado | Contraste primario y decisión |
|---|---|---|
| Precio Electron | Cai von Rumohr / Spice y Beck: expectativa de mejora del precio de futuras contrataciones, variación por tipo de misión y escalación | [Presentación Q3 2024](https://investors.rocketlabcorp.com/static-files/fd3767d3-f83b-4255-ae34-dedfdbe7fe89), p.7, publica precio comercial de referencia de 8.4 MUSD frente a 5 MUSD al debut; no convertirlo en ASP contable de cada vuelo ni extrapolar subida de precio universal. |
| MDA/Globalstar | Suji Desilva / Spice: principal motor del crecimiento inicialmente previsto para Q1 2024 y visibilidad del reconocimiento conforme avanza producción | [Presentación Q1 2024](https://investors.rocketlabcorp.com/static-files/12d3a9c0-e0f7-4a9c-ae23-af38bdc585ed), pp.16,26: identifica entregas de estructuras, dependencia de payload del cliente y contribución MDA; 10-Q Q3 2026 confirma contingencia de posibles penalizaciones. Conservar ambos hechos; no proyectar calendario original como vigente. |
| SolAero | Kristine Liwag / Spice: objetivo no GAAP de margen del 30%, con demora de algunos trimestres estimada entonces | Investor Day 2022 p.91 documenta la meta histórica. El cumplimiento exacto por filial no es identificable en datos segmentarios; no usar margen de Space Systems como sustituto. La fecha revisada oral es orientación secundaria, no prueba de ejecución. |
| Cierre | Erik Rasmussen, respuesta del CEO y cierre del operador | La versión alternativa llega al final de Q&A. No usar inferencias de capacidad industrial derivadas de expresiones cualitativas como cifras realizadas. |

Se resuelve la laguna de acceso al contenido de Q3 2023 en fuente secundaria; no se convierte en cierre de archivo exacto o contraste de audio. Cobertura: 22/22 copias de llamadas en corpus; 21/22 copias con cierre aparente; 22/22 con texto de cierre localizable contando la alternativa; 0/22 comparadas con audio. Las decisiones de inversión no se apoyarán en una cifra exclusivamente oral, ambigua o sin corroboración hasta validarla. En particular, el plazo de caja positiva de Neutron se conserva como no fijado; el primer vuelo en 2027 tiene respaldo escrito en EX99.1 de 14/10/26 y 10-Q Q3. La aclaración sobre EBITDA tras primer vuelo se identifica como declaración secundaria, no guía financiera oficial a una fecha fija.

**Propuesta G01.07: presentado para revisión con reserva explícita de fidelidad al audio y de archivo de la alternativa.** No es una certificación de integridad integral. El protocolo exige contrastar con audio cuando sea necesario, no una descarga mecánica de todas las grabaciones. El revisor decide si alguna afirmación material exige audio y, si falta, ordena excluirla o recuperar el pasaje concreto antes de aprobar.

## 3. G01.10 — Actualización y separación de deuda Iridium/Aireon

Se volvió a consultar el [10-Q Iridium Q3 2026, accession 0001418819-26-000052, 20/10/26](https://www.sec.gov/Archives/edgar/data/1418819/000141881926000052/irdm-20260930.htm), mediante extractos indexados SEC (nota 5 y MD&A) y [representación de relaciones con inversores](https://investor.iridium.com/sec-filings?action=view&filer=Ticker%3AIRDM&item=1030901&pagetemplate=basic), balance, notas de deuda y adquisición. El acceso directo al HTML SEC completo volvió a fallar. No se dispone de bytes del original para nuevo hash ni copia Drive; se conserva localizador primario y reserva. El [EX99.1 Iridium, 20/10/26](https://www.sec.gov/Archives/edgar/data/1418819/000141881926000053/pressreleaseq32026.htm) y [comunicado IR](https://investor.iridium.com/2026-10-20-Iridium-Announces-Third-Quarter-2026-Results) corroboran el perímetro y principales obligaciones. Consulta 14/12/26.

| Instrumento | Importe de referencia MUSD | Base/fecha | Vencimiento | Condición |
|---|---:|---|---|---|
| Term Loan Iridium | ~1775 | Referencia del acuerdo RKLB/Iridium de septiembre, redondeada | Sep 2030 | Permanece sujeto a las condiciones de la modificación; nuevo margen tras cierre, no antes. |
| Revolving | 50 | Dispuesto 30/09/26 | Sep 2028 | Capacidad total 100, no confundir con saldo dispuesto. |
| Aireon Term Loan | 154.7 | Principal al cierre de Aireon 02/07/26; no se presenta como principal puntual 30/09 | 10/10/28 | Principal original 175; amortización trimestral contractual 1.875%, sube a 3.125% desde cierre 31/12/26; 175×0.03125=5.46875 MUSD por trimestre, más saldo a vencimiento. |
| Aireon Closing Loan | 183.4 | Principal contractual 02/07/26 | 02/07/27 | Sin cupón; descuento inicial 10.6, reconocimiento inicial 172.8. No supone ausencia de coste económico o pago. |

No sumar nominales de fechas distintas como si fueran balance de septiembre. A 30/09/26, nota 5: borrowings bajo Term Loan + Aireon Loans ~2109.5; más revolving 50 = ~2159.5 MUSD antes de costes financieros diferidos según base de la nota (no necesariamente nominal contractual puro). Deuda financiera contable exacta de balance = 214.346 corriente +1924.982 no corriente = 2139.328 MUSD. Diferencia frente a total aproximado anterior: 20.172 MUSD, compatible con costes no amortizados publicados ~20.1 y redondeo, sin forzar igualdad exacta. Caja 97.853; deuda neta aritmética contable 2041.475. No usar esa deuda neta como nominal que se amortiza; el pago aplazado de Aireon debe modelarse por principal contractual. Queda pendiente importe puntual desagregado de préstamo Aireon y actualización de financiación antes de cierre. No se presenta la suma 1775+154.7+183.4+50 como saldo realizado; tampoco se suma el préstamo puente de 3600 cancelado.

### Derechos económicos de la adquisición, sin valoración

Se reabrió el original archivado 424B3, 26/08/26, accession 0001753926-26-001639, sección Merger Consideration y tabla Estimated Purchase Price pp.46–47. [Original SEC](https://www.sec.gov/Archives/edgar/data/1819994/000175392626001639/g085904_424b3.htm). El contrato estipula 27 USD en efectivo por acción IRDM elegible y una relación de canje:
- VWAP RKLB ≤67.50 USD: 0.4000.
- 67.50 < VWAP <112.50: 27 / VWAP, redondeado a cuatro decimales.
- VWAP ≥112.50: 0.2400.

VWAP de las diez sesiones que terminan en la segunda sesión completa anterior a la efectividad, según contrato, no la cotización de referencia al corte. El prospecto usa 105,956,272 acciones IRDM a junio 2026 y VWAP ilustrativo 69.3305. Para esa base histórica, efectivo = 105956272×27/1e6=2860.819344 MUSD. Variación de los derechos bajo términos del contrato (no escenario de precio objetivo):

| VWAP hipotético USD | Canje | Acciones nuevas RKLB, millones |
|---:|---:|---:|
| 55.84 | 0.4000 | 42.382509 |
| 69.3305 | 0.3894 | 41.259372 |
| 90.00 | 0.3000 | 31.786882 |
| 112.50 | 0.2400 | 25.429505 |

Fórmula: N_IRDM×canje/1e6. No sustituir N_IRDM de junio por EPS ponderado ni por un número de septiembre sin aclarar clases, fecha, exclusiones y derechos de empleados. El balance de IRDM Q3 identifica aproximadamente 106.154 millones emitidas/circulantes (presentación en miles); el total elegible de cierre aún no se conoce. No confundir la contraprestación contable preliminar del prospecto, que incluía el repago de deuda, con desembolso posterior a la modificación de septiembre. La valoración futura debe incorporar el pago en efectivo, deuda que permanece, premios/awards, costes de transacción y nuevos títulos una sola vez. No se estima un precio objetivo ni se introduce hipótesis de VWAP terminal.

## 4. G01.11 — Hechos relevantes y condición de perímetro

Aireon fue adquirida por Iridium el 02/07/26; Iridium todavía no está consolidada por Rocket Lab. El comunicado de Iridium de 20/10/26 confirma aprobación accionarial de septiembre y cierre previsto sujeto a condiciones. La búsqueda de actualización a corte, incluidas las cartas FCC de diciembre ya archivadas, no identificó resolución definitiva ni consumación posterior. No se interpreta ausencia de hallazgo como verificación exhaustiva de todas las autoridades.

Importancia de utilizar el perímetro correcto: nota 11 de Iridium Q3 2026, representación IR citada arriba, pro forma no auditado de adquisición Aireon desde 01/01/25. Ventas Q3 2026 245.733 MUSD vs Q3 2025 pro forma 249.317 MUSD: (245.733/249.317−1)×100=−1.4375%. Es comparación pro forma, no crecimiento orgánico puro. La cifra reportada de crecimiento interanual ~8% incluye cambio de perímetro. En Q3 2026 la ganancia por revalorización de la participación anterior en Aireon fue 103.9 MUSD según comunicado; no extrapolar el resultado neto de 106.9 MUSD como beneficio recurrente. Estos datos se registran para evitar doble conteo de adquisición y de ingresos. No se construye una segunda tesis independiente de IRDM.

Los contratos principales de RKLB (SDA, MDA, Neutron, etc.) y PPA históricas se conservan en anexos previos. La expectativa de renovar EMSS en 2027 no es contrato nuevo firmado: el comunicado 20/10/26 acredita extensión del contrato existente hasta marzo 2027. La resolución regulatoria, refinanciación y sucesivas fechas de adquisición no son hechos realizados al corte. No trasladar sinergias o previsiones de constelación a históricos.

**Propuesta G01.10/G01.11: presentados para revisión con reserva de acceso al original íntegro del 10-Q de Iridium, actualización de derechos y condiciones de cierre.** La revisión del saldo actual y calendario de deuda de Rocket Lab autónoma está en GOVERNANCE_CAPITAL_RECONCILIATION. No existe aún dictamen independiente sobre si la reserva del 10-Q es crítica para G01. Si el revisor la considera crítica, no ratificar hasta recuperar el original o resolver el alcance. No reabrir recopilación general.

## 5. Índice de evidencia y estado de los doce bloques

Los nombres se refieren a los archivos Markdown de este mismo PR (todos con sufijo _2026-12-14.md). Consultar el contenido, no sólo el nombre, para reproducir los cálculos. Las cifras de anexos más recientes corrigen o amplían las versiones anteriores de manera explícita.

| ID | Estado del analista | Localizador principal | Reserva/condición a evaluar |
|---|---|---|---|
| G01.01 | Listo para revisión | LONG_RANGE_GUIDANCE_AND_CALL_REGISTER §1 | Revalidar referencia bursátil antes de G03. |
| G01.02 | Listo para revisión | LEGACY_AND_REVENUE_QUALITY §1 | Modelo histórico inválido como valoración vigente; conservación. |
| G01.03 | Listo para revisión | CORE_RECONCILIATION_AND_TRACKER, LEGACY_AND_REVENUE_QUALITY §§2–3 | Suficiencia material de notas, no lectura exhaustiva certificada. |
| G01.04 | Listo para revisión | CORE_RECONCILIATION_AND_TRACKER, LEGACY_AND_REVENUE_QUALITY §§2–3 | Reconciliación de períodos, no mezclar YTD/standalone. |
| G01.05 | Listo para revisión | MATERIAL_REVIEW_AFTER_CORPUS §2 | 22/22 EX99.1 y 19/19 ventas; H1 2021 no es Q2 autónomo. |
| G01.06 | Listo para revisión | DECKS_GUIDANCE_CLOSURE §1 | 24/24 PDF íntegros, selección dirigida; replay Neutron no escuchado. |
| G01.07 | Presentado con reserva | MATERIAL_REVIEW_AFTER_CORPUS §4, presente §2 | Alternativa Q3 2023 accesible, no copia íntegra archivada ni audio. |
| G01.08 | Listo para revisión | DECKS_GUIDANCE_CLOSURE §2 y LONG_RANGE_GUIDANCE | 114 observaciones (19×6), exclusiones de guía, metas revisadas y horizontes. |
| G01.09 | Listo para revisión | GOVERNANCE_CAPITAL_RECONCILIATION §2 | Propiedad posterior al proxy; no sustituir G02. |
| G01.10 | Presentado con reserva | GOVERNANCE_CAPITAL_RECONCILIATION §§3–4, presente §3 | Original IRDM íntegro no obtenido; nominales y cierre pendientes de actualización. |
| G01.11 | Presentado con reserva | ACQUISITIONS_IR_AND_CALLS §1, MATERIAL_REVIEW_AFTER_CORPUS §5, presente §4 | Condiciones regulatorias, financiación y contratos materiales; no consolidar antes del cierre. |
| G01.12 | Pendiente de dictamen | Presente §6 | Revisión independiente de versión exacta. |

8 listos para revisión, 3 presentados con reservas, 1 pendiente de dictamen. Once apartados remitidos como candidato, **no once aprobaciones ni porcentaje de completitud certificado**. El revisor puede exigir trabajo adicional sobre cualquier punto. El corpus previsto sigue siendo 158 objetos, sin nuevas altas; las dos fuentes adicionales se referencian públicamente y se registran sus límites.

## 6. Solicitud de auditoría G01.12

El analista entrega este índice y los diez anexos precedentes. La revisión debe realizarla un agente/persona diferente de quien produjo el análisis, con acceso a los originales institucionales, no mediante una aprobación del autor ni simulación de independencia. Antes de emitir el dictamen:

1. Identificar HEAD exacto, versión del protocolo y manifiesto. Confirmar que las modificaciones del PR son exclusivamente documentos de evidencia RKLB.
2. Contrastar cobertura por período y materialidad: 5 10-K, 16 10-Q, 1 enmienda, 5 proxies, 22 comunicados, 24 presentaciones PDF, 22 llamadas, documentos de adquisiciones y 4 escritos FCC. Distinguir las copias derivadas de fuentes independientes.
3. Reproducir con originales las series de ventas, 19 comparaciones de guía, muestra estratificada de otras cinco métricas, puentes de acciones/caja, PPA y derechos de Iridium. Comprobar denominadores, signos, escalas, fechas y definiciones. Revisar las discrepancias de versiones y datos no GAAP.
4. Resolver explícitamente materialidad de las reservas R01–R07 del anexo DECKS_GUIDANCE_CLOSURE, actualizadas aquí. Prioridad: audio de declaraciones materiales no corroboradas, acceso íntegro IRDM, alcance de contratos y capital. Para cada reserva: resuelta / no material justificada / pendiente crítica. Si existe pendiente crítica, no aprobar. La incertidumbre de un hecho futuro no se presenta como ausencia de documento actual, pero se registra su efecto.
5. Emitir dictamen con fecha, identidad del revisor, SHA examinado, fuentes reabiertas, cálculos reproducidos, errores, reservas, decisión y razones. No se permite dictamen basado solo en conteo de archivos o pruebas automáticas.

Se solicita decisión de suficiencia documental, no evaluación competitiva ni aprobación de hipótesis futuras. No iniciar formalmente G02 hasta ratificación válida de G01. Mantener el PR sin merge ni publicación de valoración. El analista no se atribuye el resultado del futuro dictamen.

**Estado formal a esta fecha: 0/5 puertas ratificadas.**
