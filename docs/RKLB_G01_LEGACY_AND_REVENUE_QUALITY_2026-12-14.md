# RKLB — G01, recuperación del modelo anterior y calidad contable de los ingresos (14/12/2026)

Candidato, no auditoría independiente. Continuación del PR #288 desde be3979bfb1082fa5d6a604a8592f1b15025f857d. Corte 14/12/2026, último período financiero 30/09/2026. Se trabaja sobre los originales ya archivados y el manifiesto definitivo de 158 objetos; no se amplía de nuevo la recopilación. Sin cambios de valoración, publicación, algoritmos, otras tesis ni estado de aprobación.

## 1. G01.02 — Recuperación y contraste del legado

Se reabrió MIGRACION_PERSONAL_RKLB_2026-12-13.zip, 35.260.475 bytes. Se comprobaron los 16 miembros fuente frente a __MANIFEST_SHA256.json: 16/16 coincidencias. Inventario: seis documentos regulatorios históricos (un proxy DOCX y cinco PDF financieros), cinco transcripciones (tres DOCX y dos HTML), cuatro PDF de presentaciones FY2025 y un modelo XLSX. Las cuatro presentaciones y cinco transcripciones ya se individualizaron en la pasada de Codex; no son nuevos documentos económicos. No hay un documento de tesis narrativa separado en esos 16 miembros. No se afirma que no exista en otros archivos privados: se delimita el paquete efectivamente examinado.

Modelo: 05_MODELS_AND_LEGACY/Plantilla RKLB.xlsx, 621.824 bytes, SHA-256 804bff57c96168091f0f72226bcef87bda6e9c257d8cbd7c1bbc7fb6ff21f296. Se inspeccionaron hojas, valores y fórmulas mediante artifact_tool y se comprobó directamente el XML interno de las celdas materiales y sus resultados almacenados. No se recalculó ni guardó la hoja original; las cifras siguientes describen el legado, no una valoración vigente. Hojas: Instrucciones, 1.IS, 2.FCF, 3.ROIC, 4.Valoracion, 5.Red Flags, 6.Graficos, 7.TIKR_IS, 8.TIKR_BS, 9.TIKR_CF, 10.TIKR_Val, 11.Glosario, TIKR_Cálculos.

Matriz de continuidad, expresada en MUSD excepto acciones, precios y ratios:

| ID | Elemento anterior, localizador exacto | Contraste / decisión |
|---|---|---|
| L01 | 1.IS!I3:K3 ventas 244,59; 436,21; 601,80 como texto | Conservar únicamente como aproximaciones de FY2023–25, reemplazar entradas numéricas por SEC 244.592,436.214,601.799. |
| L02 | 1.IS!G3:H3, años 2021–22, resultado almacenado vacío | Completar con 62.237 y 210.996 MUSD del corpus. Ausencia de datos no equivale a cero. |
| L03 | TIKR_Cálculos!B86=TRUE, 1.IS!G1 error de separador decimal | Invalidar uso automático del modelo. Los ingresos I3:K3 y las acciones K25 son texto con coma; reconstruir tipos y verificar resultados, no solo cambiar presentación. |
| L04 | 1.IS!L3=884.646, FY2026E, crecimiento L4=47% | Supuesto histórico superado por 9M2026 702.248 más guía Q4 270–290 = 972.248–992.248 MUSD (9.90–12.16% superior a L3); aún no realizado. |
| L05 | 1.IS!P3=2866.71164, FY2030E; P10=18% EBIT; P9=516.0080953 | Hipótesis no ratificada. Rehacer por segmentos, Neutron, adquisición Iridium condicionada, plazos y costes. No adoptar por herencia ni confundir 2030 con nuevo horizonte FY2031. |
| L06 | 1.IS!K25=530,66 millones como texto; denominador de Diluted Shares Outstanding | No es cap table puntual. Base económica GAAP+preferentes FY2025 589.525802 millones, Q3 2026 680.114963 millones (incluye garantía forward). No mezclar EPS ponderado con acciones en fecha de valoración. |
| L07 | 1.IS!L25=557.0395498; P25=608.8688714; P26=2% | El saldo Q3 2026 supera ya el supuesto terminal por 680.114963/608.8688714−1=11.7014%. No proyectar dilución desde denominador vencido. El puente de emisiones y derechos del anexo previo es la base documental, no todavía el pronóstico. |
| L08 | 2.FCF!K14=-201.71; P14=510.6244132; P22=4.317048853% de ventas | Distinguir FCF normalizado de CFO−CapEx realizado FY2025=-321.806 (diferencia -120.096 MUSD, definiciones distintas); 2.FCF!P22 es solo mantenimiento, no reinversión total. Recalcular flujos, no tomar el valor P14 como evidencia de rentabilidad. |
| L09 | 2.FCF!P28:P32 sin asignaciones informadas, P33=0; B36:B38 sin datos | No existe demostración de financiación de expansión, adquisiciones, amortizaciones o distribuciones. Modelar separadamente, sin asumir expansión cero. |
| L10 | 4.Valoracion!K4=-862.47, P4=-1944.669674; deuda neta con signo negativo | K4 emplea convención propia, no coincide por definición con -944.713 MUSD de caja neta contable FY2025 del anexo de capital. P4 depende de caja futura y FCF sin puente de financiación completo. Sustituir por EV/equity coherente, no corregir simplemente la diferencia. |
| L11 | TIKR_Cálculos!B28=0; 1.IS!L12:P12=0 intereses previstos | Invalida el supuesto de coste financiero nulo automático. Reconstruir por instrumento y escenario, en especial si cierra Iridium. No sumar deuda que ya se convirtió. |
| L12 | 4.Valoracion!B22:B25 30x PER, 25x EV/FCF, 15x EV/EBITDA, 20x EV/EBIT | Múltiplos manuales sin justificación económica suficiente en la hoja examinada. No reutilizar como anclas vigentes; seguir protocolo G03. |
| L13 | 4.Valoracion!B19=79.68, F29=24.16001325, K29=-21.23204532%, C52=12.01179651 | Resultados históricos de fórmulas, no precios actuales. Fecha del precio de 79.68 no acreditada en celdas consultadas. Reproducción algebraica: (510.6244132×25−(-1944.669674))/608.8688714≈24.16001325; (24.16001325/79.68)^(1/5)−1 y 24.16001325/1.15^5. Aritmética reproducible no valida los inputs ni los múltiplos. |
| L14 | 4.Valoracion!B29=-4.082398681, F32=22.16143348 media de cuatro métodos | Una capitalización de FCF negativo por múltiplo positivo puede dar precio negativo, económicamente inválido para una acción ordinaria. No equivale a recuperación cero: usar N/M y un método elegible o escenario de continuidad/liquidación explícito. No promediar métodos sin reconciliar definiciones y fechas. |

Conclusión de G01.02: **listo para revisión** del universo histórico definido. Recuperación preservada; 14 controles de continuidad, sin aceptar valoración anterior. No se modificó el XLSX ni se utilizaron sus resultados como tesis nueva. El resto de hipótesis futuras se construye en G02/G03 y se audita allí.

## 2. G01.03–04 — Registro completo de períodos de ingresos y RPO

Se reabrieron los 21 10-K/10-Q (5 anuales y 16 trimestrales), recuperados previamente; los 21 SHA-256 de originales coinciden con el manifiesto (incluida la copia exacta Q3 2021 dentro del ZIP, no la normalizada). No se vuelven a computar como altas de archivo. Extracción iXBRL por contexto, escala y signo. Se seleccionaron contextos consolidados exactos, sin dimensiones excepto las dos dimensiones de transferencia temporal. Tags: us-gaap:RevenueRemainingPerformanceObligation; us-gaap:RevenueFromContractWithCustomerExcludingAssessedTax con TransferredAtPointInTimeMember o TransferredOverTimeMember y período de 1 de enero al cierre indicado. Identidad de ingresos: punto en el tiempo + durante ejecución = ingresos totales. Todos los valores de la tabla son MUSD; ingresos trimestrales se presentan acumulados YTD para comparar con el año correspondiente. RPO es saldo al cierre, no un flujo. Q4 denota cierre anual y no trimestre aislado.

| Período | RPO | Ingreso YTD punto | Ingreso YTD durante ejecución | Total YTD |
|---|---:|---:|---:|---:|
| 2021Q3 | 183.068 | 28.802 | 5.957 | 34.759 |
| 2021 FY | 241.463 | 49.154 | 13.083 | 62.237 |
| 2022Q1 | 545.914 | 28.237 | 12.466 | 40.703 |
| 2022Q2 | 531.370 | 65.344 | 30.833 | 96.177 |
| 2022Q3 | 520.627 | 96.656 | 62.578 | 159.234 |
| 2022 FY | 503.600 | 121.341 | 89.655 | 210.996 |
| 2023Q1 | 494.175 | 28.662 | 26.233 | 54.895 |
| 2023Q2 | 534.312 | 64.332 | 52.608 | 116.940 |
| 2023Q3 | 582.442 | 94.558 | 90.043 | 184.601 |
| 2023 FY | 1046.126 | 117.835 | 126.757 | 244.592 |
| 2024Q1 | 1015.339 | 44.109 | 48.658 | 92.767 |
| 2024Q2 | 1066.627 | 89.962 | 109.056 | 199.018 |
| 2024Q3 | 1047.555 | 134.497 | 169.329 | 303.826 |
| 2024 FY | 1067.037 | 199.974 | 236.240 | 436.214 |
| 2025Q1 | 1066.946 | 54.739 | 67.830 | 122.569 |
| 2025Q2 | 995.410 | 125.065 | 142.002 | 267.067 |
| 2025Q3 | 1095.977 | 174.401 | 247.746 | 422.147 |
| 2025 FY | 1847.322 | 266.740 | 335.059 | 601.799 |
| 2026Q1 | 2219.756 | 87.714 | 112.634 | 200.348 |
| 2026Q2 | 2355.949 | 182.040 | 252.374 | 434.414 |
| 2026Q3 | 3572.965 | 295.310 | 406.938 | 702.248 |

21/21 identidades aritméticas verificables en tabla. Localizador de cada documento: nota Revenues, apartado de disaggregation of revenue y Backlog/Remaining unsatisfied performance obligations; las 21 URL exactas están en el manifiesto definitivo y el anexo CORE_RECONCILIATION_AND_TRACKER. Para reproducir con fuente primaria:
- FY [2021](https://www.sec.gov/Archives/edgar/data/1819994/000095017022004458/rklb-20211231.htm), [2022](https://www.sec.gov/Archives/edgar/data/1819994/000095017023006499/rklb-20221231.htm), [2023](https://www.sec.gov/Archives/edgar/data/1819994/000095017024022160/rklb-20231231.htm), [2024](https://www.sec.gov/Archives/edgar/data/1819994/000162828025008724/rklb-20241231.htm), [2025](https://www.sec.gov/Archives/edgar/data/1819994/000181999426000013/rklb-20251231.htm).
- [2021Q3](https://www.sec.gov/Archives/edgar/data/1819994/000119312521330184/d164324d10q.htm); 2022 [Q1](https://www.sec.gov/Archives/edgar/data/1819994/000095017022010114/rklb-20220331.htm), [Q2](https://www.sec.gov/Archives/edgar/data/1819994/000095017022016921/rklb-20220630.htm), [Q3](https://www.sec.gov/Archives/edgar/data/1819994/000095017022023923/rklb-20220930.htm); 2023 [Q1](https://www.sec.gov/Archives/edgar/data/1819994/000095017023019756/rklb-20230331.htm), [Q2](https://www.sec.gov/Archives/edgar/data/1819994/000095017023039896/rklb-20230630.htm), [Q3](https://www.sec.gov/Archives/edgar/data/1819994/000095017023061189/rklb-20230930.htm); 2024 [Q1](https://www.sec.gov/Archives/edgar/data/1819994/000095017024053646/rklb-20240331.htm), [Q2](https://www.sec.gov/Archives/edgar/data/1819994/000095017024094122/rklb-20240630.htm), [Q3](https://www.sec.gov/Archives/edgar/data/1819994/000095017024125529/rklb-20240930.htm); 2025 [Q1](https://www.sec.gov/Archives/edgar/data/1819994/000162828025023857/rklb-20250331.htm), [Q2](https://www.sec.gov/Archives/edgar/data/1819994/000162828025038936/rklb-20250630.htm), [Q3](https://www.sec.gov/Archives/edgar/data/1819994/000181999425000021/rklb-20250930.htm); 2026 [Q1](https://www.sec.gov/Archives/edgar/data/1819994/000181999426000028/rklb-20260331.htm), [Q2](https://www.sec.gov/Archives/edgar/data/1819994/000181999426000062/rklb-20260630.htm), [Q3](https://www.sec.gov/Archives/edgar/data/1819994/000181999426000074/rklb-20260930.htm).

### 2.1. Calidad y concentración del backlog

| Cierre | Ingresos over-time / ventas (YTD) | RPO dentro 12m, % publicado en 10-K/Q | RPO estimado dentro 12m (MUSD) | Top 5 ventas | Top 5 backlog |
|---|---:|---:|---:|---:|---:|
| 2021 | 21.02% | ~60% | ~144.878 | 69% | 47% |
| 2022 | 42.49% | ~61% | ~307.196 | 37% | 62% |
| 2023 | 51.82% | ~41% | ~428.912 | 46% | 73% |
| 2024 | 54.16% | ~50% | ~533.519 | 51% | 69% |
| 2025 | 55.68% | ~37% | ~683.509 | 49% | 77% |
| 2026Q3 | 57.95% | ~33% | ~1179.078 | N/D | N/D |

Fuente: nota de ingresos y texto de Backlog/RPO, Item 1A Risk Factors de cada 10-K (top cinco). Los porcentajes de backlog son aproximados y se aplican al saldo exacto: RPO×porcentaje. El deck y llamada Q3 2026 publican 32.9%, que implica 1175.505485 MUSD; diferencia por precisión de redondeo, no otra cartera. En junio 2026: 45% aproximado según 10-Q y 45.5% según deck; mantener la fuente y el grado de precisión. El porcentaje de over-time resulta de los datos de tabla anterior. No interpretar ingresos en ejecución como ingresos recurrentes de suscripción. El backlog excluye opciones no ejercidas; puede verse afectado por terminaciones, financiación gubernamental, cambios de alcance y revisiones. Top cinco de ventas y top cinco de backlog no necesariamente son los mismos clientes. 77% × 1847.322≈1422.43794 MUSD de cartera de cinco mayores clientes FY2025; no afirmar que todo ese importe pertenece a SDA.

Q3 2026, nota 3, pp.12–13: un cliente gubernamental constituye 42% de ingresos de nueve meses (~294.94416 MUSD = 702.248×0.42), no se identifica inequívocamente su nombre en esa tabla. Synspective y Muon Space representan cada uno ~11% del saldo de cuentas a cobrar netas 118.311 MUSD (~13.01421 MUSD por cliente); no confundir con concentración de ventas. No rellenar top cinco 2026 con 2025.

### 2.2. ASC 606, cambios de estimaciones y ejecución

K25 notas 2–3, MD&A y Q3 2026 nota 3. Para contratos reconocidos durante la ejecución, cambios del precio de transacción o costes estimados a completar afectan acumulativamente ingresos y margen. El coste estimado de una pérdida contractual se registra cuando se identifica. En 2025, la mayoría de ventas fueron a precio fijo según Risk Factors; el exceso de costes puede no recuperarse del cliente. El aumento de RPO no demuestra un margen contratado homogéneo. Registro de ajustes divulgados en MUSD:
- FY2025: disminuciones 15.055, aumentos 7.140; neto -7.915, incluyendo -12.818 de un contrato. Para FY2023–24 el impacto se describe como no material, no necesariamente cero.
- Q3 2025: +10.302 netos, incluido +13.269 de un contrato por estimación fiable de costes de misión; MD&A Q3 2026 lo vincula a HASTE. 9M2025: -4.712 netos. No sumar trimestre y acumulado.
- H1 2026: +6.967 netos, Q2 +8.089. 9M2026 +7.279, incluido +7.267 de un contrato. Diferencia H1→9M = +0.312; la nota califica Q3 2026 como no material. No afirmar que todo sea crecimiento orgánico; tampoco eliminar ajustes automáticamente para construir un GAAP alternativo.
- 9M2026: ajuste de inventarios a menor coste/valor de mercado 7.462 MUSD en cash flows; saldo de provisión de pérdidas en contratos 4.638 MUSD (31/12/25 4.999). Diferencia del saldo no equivale al coste anual ni al total de exposición contractual.

Nota 3 Q3 2026: contrato MDA para 17 plataformas de satélites firmado en febrero 2022, entregas previstas después de fechas iniciales; el cliente podría reclamar penalizaciones y RKLB tiene derecho a reclamar a ciertos proveedores. La compañía no puede determinar con certeza el importe neto eventual. N/D no es cero ni una pérdida ya contabilizada íntegramente. No asociar este riesgo de forma automática a otro contrato. Conectar con hipótesis de márgenes, circulante, calendario y riesgos en G02/G03.

### 2.3. Circulante y anticipos

Q3 2026, balance y nota 3, MUSD. Conciliación de pasivos contractuales: 195.438 apertura +76.015 asumidos al adquirir negocios +300.326 anticipos recibidos **o facturados** netos −148.199 reconocimiento de ingresos =423.580 cierre. Q3 aislado:351.193+94.042−21.655=423.580. No considerar 300.326 íntegramente efectivo ni sumar los 76.015 como flujo generado orgánicamente.

| Partida | 31/12/2025 | 30/09/2026 |
|---|---:|---:|
| Cuentas a cobrar netas | 39.001 | 118.311 |
| Activos contractuales (no facturados) | 61.606 | 124.361 |
| Pasivos contractuales | 195.438 | 423.580 |
| Inventario | 158.407 | 280.885 |
| Pasivo contractual menos cuentas a cobrar y activo contractual (métrica descriptiva) | 94.831 | 180.908 |
| Financiación a clientes (corriente + no corriente) | 6.750+16.138=22.888 | 11.550+29.400=40.950 |

La métrica descriptiva aumenta 86.077 MUSD, no es capital circulante total, ni cash flow. Efecto de cambios de esas tres partidas contractuales en CFO 9M, tal como figuran en estado de flujos = +144.485−68.468−60.769=+15.248 MUSD. El inventario consume además 83.731 MUSD de caja operativa (no igual al cambio de saldo por adquisiciones y ajustes). Los cobros por hitos pueden hacer positivo un trimestre sin que exista FCF sostenible. Financiación a clientes sube 40.950/22.888−1≈78.91%; cuatro acuerdos de financiación subordinada de pagos de clientes, tipos nominales 9.1%,9.5%,10.8%,12.6% desde fecha de lanzamiento inicial si corresponde y doce pagos trimestrales; uno fue liquidado en julio 2025 según nota. No identificar la tasa de cada cliente ni agregar todos como nuevos contratos activos. Separar el crédito comercial de caja disponible y de ventas. Interés reconocido 9M26 1.848 MUSD, no ingresos operativos de lanzamiento.

## 3. Controles de auditoría, fiscalidad y límites de la información

K21 Item 9A: controles de divulgación no efectivos a 31/12/21 por debilidades materiales, vinculadas a recursos contables, revisiones y segregación de funciones. K22 Item 9A: dirección los considera efectivos a 31/12/22; auditor emite opinión favorable de ICFR. K23–25: dirección declara efectividad al cierre y Deloitte opina favorablemente sobre ICFR. No confundir esas opiniones con ausencia de riesgo contable o dictamen MIDAS G01. K22–24: cuestión crítica de auditoría de obligaciones de desempeño y momento de reconocimiento de contratos de productos/servicios. K22 añade valoración de tecnología desarrollada SolAero. K25: cuestión crítica centrada en estimaciones de ingresos y costes a completar de contratos over-time (informe auditor, notas 2–3). El riesgo coincide con los ajustes observados; no constituye prueba de fraude. Item 3/notas de compromisos anuales: la dirección afirma no conocer litigios probablemente materiales en las fechas examinadas; no equivale a ausencia de litigios, ni cubre eventos posteriores. MDA queda expresamente registrado como contingencia contractual de importe no determinable.

K25 nota 18, activos fiscales diferidos: bruto 384.694 MUSD, allowance 304.106 (79.0514% del bruto), neto antes de pasivos 80.588; pasivos diferidos 79.935; neto agregado 0.653 = 384.694−304.106−79.935. DTA atribuible a NOL 210.532, no nominal de pérdidas utilizables ni ahorro de caja inmediato. La dirección registra allowance íntegro para DTA estadounidenses por historia de pérdidas, advierte restricciones por cambios de propiedad (Section 382 y equivalentes); no asumir tipo fiscal cero indefinido ni sumar los NOL a caja. Nuevas reglas fiscales y alcance por jurisdicción se tratarán en G03, sin pretender dictamen fiscal.

Revisión acumulada de 21 estados: series GAAP, ingresos, segmentos, adquisiciones, capital, deuda, SBC, circulante, backlog, concentración y principales riesgos contables. Los nuevos controles se suman a los anexos previos, no reemplazan las fuentes. Se han consultado pasajes y tablas relevantes de la serie; no se certifica lectura humana íntegra de todas las páginas y notas. Propuesta G01.03–04: **listos para revisión del alcance documental material definido** (no aprobados). Reservas precisas: impuestos jurisdiccionales/leases se mantienen como inputs pendientes de valoración; el revisor comprueba suficiencia de la lectura de notas materiales y solicita ampliación concreta si la detecta. No es requisito inventar todos los datos privados ni agotar indefinidamente cada apartado no material.

## 4. Seguimiento consolidado

| ID | Estado operativo | Evidencia y reserva |
|---|---|---|
| G01.01 | Listo para revisión | Identidad, base, horizonte y referencia fechada. |
| G01.02 | Listo para revisión | 16/16 legacy íntegros, 14 controles de continuidad de modelo; no heredar valoración. |
| G01.03 | Listo para revisión del alcance definido | 5 anuales + enmienda, nuevas notas de riesgos, ASC606, auditor, fiscalidad y concentración; sujeto a prueba de suficiencia independiente. |
| G01.04 | Listo para revisión del alcance definido | 16 trimestrales, series y notas materiales del último período; reconciliación de 21 contextos de RPO/ventas y pasivos contractuales. |
| G01.05 | Listo para revisión | 22/22 EX-99.1, 19 ingresos conciliados. |
| G01.06 | Avanzado | 24 PDF archivados (20 trimestrales +4 estratégicos); revisión dirigida previa, falta terminar las presentaciones materiales restantes/replay Neutron. |
| G01.07 | Parcial | 22/22 copias secundarias; Q3 2023 truncado, alternativa localizada, sin audio oficial contrastado. No volver a descargar toda la serie. |
| G01.08 | Avanzado | Matriz de previsiones y cadencia, nuevos riesgos de estimación contractual; falta consolidar criterios de revisión de compromisos. |
| G01.09 | Listo para revisión | Cinco proxies, derechos y remuneración; Forms 4 posteriores y evaluación G02 delimitados. |
| G01.10 | Avanzado | Puente caja/capital anterior; deuda Iridium y refinanciaciones condicionadas al cierre; nuevo 10-Q Iridium localizado en anterior pasada, no se reabre recopilación general. |
| G01.11 | Avanzado | FCC, PPA, SDA, MDA y riesgos contractuales; actualizar solo hechos materiales. |
| G01.12 | Pendiente | Dictamen independiente de versión exacta no obtenido. |

6 listos para revisión, 4 avanzados, 1 parcial y 1 pendiente. Este conteo es de estados operativos, no porcentaje certificado ni ratificación. Próximo paso dirigido: cerrar reservas de presentaciones, Q3 2023 y guidance, consolidar expediente de auditoría; las cuestiones de valoración y juicio económico se trasladan a las puertas correspondientes con sus reservas. No se han añadido objetos a Drive, modificado modelos ni cambiado estados de publicación. G01 sigue sin ratificar, 0/5 puertas ratificadas.
