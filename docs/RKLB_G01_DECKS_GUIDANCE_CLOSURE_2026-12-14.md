# RKLB — G01, cierre documental dirigido de presentaciones y guidance multivariable (14/12/2026)

Candidato, no auditoría independiente ni ratificación. Continuación del PR #288 desde 9153f856add6361376178d7e0368a0469351fbc1. Se aplica el criterio de materialidad de G01, sin ampliar indiscriminadamente el corpus. Último trimestre realizado Q3 2026; corte 14/12/2026. USD. No se modifican valoración, publicación, modelos, metodología ni otras empresas.

## 1. G01.06 — Integridad y lectura dirigida de presentaciones

Se recuperaron de Drive las 13 presentaciones de resultados FY2021Q4–FY2024Q4 ya archivadas por Codex; son lecturas de copias existentes, no nuevas altas ni redescargas del portal IR. Se reutilizaron los cuatro PDF FY2025 del ZIP legacy, previamente individualizados en Drive, y los tres PDF FY2026 y cuatro estratégicos ya recuperados. Se abrió cada PDF con PyMuPDF y se comprobó su SHA-256 y número de páginas frente a RKLB_G01_CORPUS_MANIFEST_2026-12-14.json. Resultado: 24/24 hashes y paginaciones coincidentes, 831 páginas en los 24 archivos. Las páginas no equivalen a páginas leídas exhaustivamente. Se extrajo texto cuando era posible, se renderizaron índices y diapositivas seleccionadas de los PDF rasterizados; no se usó OCR para simular una lectura. Se contrastó la diapositiva de guidance del trimestre siguiente con la guía del comunicado archivado, usando las versiones de la fecha de resultados.

Tabla de localizadores, fecha del evento/comunicado (no fecha de carga de Drive), páginas totales y página de guidance (1-indexada):

| Período del deck | Fecha | Páginas | Diapositiva de guía siguiente | Fuente original |
|---|---|---:|---:|---|
| 2021Q4 | 28/02/2022 | 37 | 34 | [IR](https://investors.rocketlabcorp.com/static-files/2ee82be1-772b-4102-91ec-552be234ab78) |
| 2022Q1 | 16/05/2022 | 40 | 37 | [IR](https://investors.rocketlabcorp.com/static-files/36bda1d4-c842-457e-8c82-20b142a68ba0) |
| 2022Q2 | 11/08/2022 | 39 | 36 | [IR](https://investors.rocketlabcorp.com/static-files/74d6dbd0-0069-4993-af7c-c2bdbac08685) |
| 2022Q3 | 09/11/2022 | 39 | 36 | [IR](https://investors.rocketlabcorp.com/static-files/aa442cbe-641f-43be-a98b-9600507e81df) |
| 2022Q4 | 28/02/2023 | 46 | 43 | [IR](https://investors.rocketlabcorp.com/static-files/3c318a3d-234c-4747-8605-e4d6531dfabb) |
| 2023Q1 | 09/05/2023 | 31 | 28 | [IR](https://investors.rocketlabcorp.com/static-files/cf036ce1-29cd-46aa-a855-3278d6abacdf) |
| 2023Q2 | 08/08/2023 | 26 | 23 | [IR](https://investors.rocketlabcorp.com/static-files/4f67d91f-0b79-4e45-b0db-91848d471b23) |
| 2023Q3 | 08/11/2023 | 33 | 30 | [IR](https://investors.rocketlabcorp.com/static-files/61eda582-cbe9-4346-8600-89def8aba7e9) |
| 2023Q4 | 27/02/2024 | 36 | 33 | [IR](https://investors.rocketlabcorp.com/static-files/f4062822-f8f6-47f4-99c2-58296c742465) |
| 2024Q1 | 06/05/2024 | 34 | 31 | [IR](https://investors.rocketlabcorp.com/static-files/12d3a9c0-e0f7-4a9c-ae23-af38bdc585ed) |
| 2024Q2 | 08/08/2024 | 41 | 38 | [IR](https://investors.rocketlabcorp.com/static-files/2f602d69-9670-4cb2-ac2a-a22813a1f165) |
| 2024Q3 | 12/11/2024 | 42 | 39 | [IR](https://investors.rocketlabcorp.com/static-files/fd3767d3-f83b-4255-ae34-dedfdbe7fe89) |
| 2024Q4 | 27/02/2025 | 33 | 30 | [IR](https://investors.rocketlabcorp.com/static-files/16817498-fc1c-4f35-903e-7bdd7d421d8e) |
| 2025Q1 | 08/05/2025 | 32 | 29 | [IR](https://investors.rocketlabcorp.com/static-files/bbf2962a-dc50-4fe1-90e9-75caa0b8e68d) |
| 2025Q2 | 07/08/2025 | 30 | 27 | [IR](https://investors.rocketlabcorp.com/static-files/815a4786-20f5-4f20-be8a-2bbfc8d75449) |
| 2025Q3 | 10/11/2025 | 32 | 28 | [IR](https://investors.rocketlabcorp.com/static-files/f2e2847c-5660-4b81-8bf7-709f61289898) |
| 2025Q4 | 26/02/2026 | 36 | 33 | [IR](https://investors.rocketlabcorp.com/static-files/be9441ad-c07f-49c2-ad50-531fd77180ee) |
| 2026Q1 | 07/05/2026 | 32 | 29 | [IR](https://investors.rocketlabcorp.com/static-files/c0bd4327-c3ff-4843-8eae-8b0d8a4d4b82) |
| 2026Q2 | 10/08/2026 | 36 | 33 | [IR](https://investors.rocketlabcorp.com/static-files/3dde8e68-7ce6-4685-8c0b-17afc94dbb86) |
| 2026Q3 | 09/11/2026 | 32 | 29 | [IR](https://investors.rocketlabcorp.com/static-files/211ee3e7-2c43-4f30-bca9-f7b8969a8ff3) |

Las ocho diapositivas de guía en decks rasterizados se inspeccionaron visualmente: 2022Q1/Q3, 2023Q2, 2025Q2/Q3, 2026Q1/Q2/Q3. Los otros doce localizadores se leyeron mediante texto del PDF. Los rangos de ingresos, margen GAAP/no GAAP, OpEx GAAP/no GAAP y EBITDA ajustado se contrastan con los EX99.1; fuente de cálculo principal = EX99.1, PDF como control de consistencia. 2025Q3 p.28 tiene una nota al pie que llama Q3 al período previsto de SBC aunque el título y las cuatro columnas son Q4. No usar esa nota como otra guía Q3 ni corregir por suposición: el comunicado Q3 identifica explícitamente el período Q4.

### Materialidad de los decks estratégicos

Los cuatro PDF estratégicos también coinciden con el manifiesto: Investor Day 21/09/2022 (93 pp.), GEOST 27/05/2025 (9 pp.), SDA T3 19/12/2025 (10 pp.), Iridium 29/06/2026 (12 pp.). Las cifras y condiciones relevantes están tratadas en RKLB_G01_ACQUISITIONS_IR_AND_CALLS y RKLB_G01_MATERIAL_REVIEW_AFTER_CORPUS. No se consideran 24 fuentes económicas independientes cuando coinciden con EX99.1 y 8-K. La actualización Neutron del 14/10/26 es replay, no PDF oficial localizado; su fecha de primer vuelo se documenta mediante el [8-K](https://www.sec.gov/Archives/edgar/data/1819994/000181999426000067/rklb-20261014.htm) y [EX99.1](https://www.sec.gov/Archives/edgar/data/1819994/000181999426000067/rklb-10142026ex991.htm). El replay se mantiene como reserva de contraste de declaraciones no recogidas en texto, no laguna de la serie de PDF. No se acredita escucha.

Propuesta G01.06: **listo para revisión del alcance documental material definido**: todas las presentaciones del conjunto acordado están verificadas y la serie trimestral de guidance tiene localizador y control; hechos estratégicos principales cruzados con documentos anteriores. No se afirma que todas las diapositivas se hayan leído individualmente ni que toda afirmación de dirección haya sido verificada como hecho. La suficiencia de la selección corresponde al revisor independiente.

## 2. G01.08 — Matriz de previsiones multivariable 2022Q1–2026Q3

Se amplía el registro de los 19 ingresos trimestrales con 95 observaciones de otras cinco métricas (19×5; las 15 de 2026 ya figuraban en una adenda, aquí se integran sin duplicarlas). Universo cerrado y sin Q4 2026 aún abierto. Se compara la guía emitida en el comunicado del trimestre anterior con la cifra publicada del trimestre objetivo, usando tablas de reconciliación de cada EX99.1. No se sustituyen los resultados por versiones ajustadas posteriores. Datos originales en miles USD: se convierten a millones dividiendo por 1.000. Márgenes = beneficio bruto de la métrica / ingresos GAAP ×100, antes de redondear. OpEx positivo, EBITDA negativo si pérdida. La guía inicial de Q1 2022 de 17% y 30% son puntos, no bandas; se tratan como umbrales de punto (inferior, igual, superior). La comparación de Opex es descriptiva de gasto publicado frente a guía: varios decks excluyen cambios de valor razonable de contraprestaciones contingentes (y FY2021Q4 advierte PPA SolAero no completada). Por tanto no representa una medición homogénea de control de costes recurrentes, y las desviaciones por adquisiciones o extraordinarios no se imputan automáticamente a ineficiencia. En Q3 2023 p.23, la guía considera 14 MUSD de créditos contra I+D. No descontarlos dos veces.

### 2.1. Datos de partida publicados

MUSD. Fuente: EX99.1, reconciliaciones de beneficio bruto, gastos y EBITDA. Los ingresos ya conciliados 19/19 con SEC en anexo material anterior.

| Trimestre | Ingresos | GP GAAP | GP no GAAP | OpEx GAAP | OpEx no GAAP | EBITDA ajustado |
|---|---:|---:|---:|---:|---:|---:|
| 2022Q1 | 40.703 | 3.735 | 9.751 | 36.555 | 21.046 | -7.976 |
| 2022Q2 | 55.474 | 4.958 | 12.231 | 38.117 | 25.191 | -8.557 |
| 2022Q3 | 63.057 | 8.467 | 15.301 | 40.469 | 27.395 | -6.914 |
| 2022Q4 | 51.762 | 1.830 | 7.511 | 39.053 | 27.346 | -14.506 |
| 2023Q1 | 54.895 | 6.357 | 9.807 | 52.374 | 40.173 | -26.169 |
| 2023Q2 | 62.045 | 14.593 | 19.708 | 59.752 | 43.398 | -20.152 |
| 2023Q3 | 67.661 | 14.967 | 19.935 | 53.826 | 39.813 | -15.547 |
| 2023Q4 | 59.991 | 15.492 | 19.399 | 63.375 | 53.551 | -28.989 |
| 2024Q1 | 92.767 | 24.174 | 29.420 | 67.253 | 56.401 | -21.670 |
| 2024Q2 | 106.251 | 27.162 | 32.576 | 70.436 | 58.552 | -21.212 |
| 2024Q3 | 104.808 | 27.996 | 32.788 | 79.895 | 68.743 | -30.867 |
| 2024Q4 | 132.388 | 36.817 | 45.020 | 88.366 | 74.487 | -23.194 |
| 2025Q1 | 122.569 | 35.247 | 40.990 | 94.435 | 76.802 | -29.962 |
| 2025Q2 | 144.498 | 46.388 | 53.381 | 106.027 | 86.949 | -27.584 |
| 2025Q3 | 155.080 | 57.314 | 64.979 | 116.283 | 98.131 | -26.275 |
| 2025Q4 | 179.652 | 68.232 | 79.583 | 119.274 | 104.488 | -17.369 |
| 2026Q1 | 200.348 | 76.493 | 86.093 | 132.462 | 105.079 | -11.751 |
| 2026Q2 | 234.066 | 84.576 | 97.033 | 142.090 | 115.741 | -8.833 |
| 2026Q3 | 267.834 | 90.071 | 102.752 | 169.260 | 130.177 | -18.047 |

### 2.2. Guía publicada / realizado / clasificación

S = favorable fuera de banda, D = dentro (incluye límites), I = desfavorable fuera de banda. Para margen y EBITDA es favorable mayor valor (menor pérdida); para gastos es favorable menor. Comparaciones realizadas sin redondear; los ratios se presentan con 4 decimales. GAAP y no GAAP no se mezclan.

| Trimestre | Margen bruto GAAP (%) | Margen bruto no GAAP (%) | OpEx GAAP (MUSD) | OpEx no GAAP (MUSD) | EBITDA ajustado (MUSD) |
|---|---|---|---|---|---|
| 2022Q1 | 17 / 9.1762 I | 30 / 23.9565 I | 38–40 / 36.555 S | 21–23 / 21.046 D | -5 a -3 / -7.976 I |
| 2022Q2 | 11–13 / 8.9375 I | 26–28 / 22.0482 I | 39–41 / 38.117 S | 23–25 / 25.191 I | -5.5 a -3.5 / -8.557 I |
| 2022Q3 | 12–15 / 13.4275 D | 22–25 / 24.2653 D | 41–43 / 40.469 S | 27–29 / 27.395 D | -12 a -8 / -6.914 S |
| 2022Q4 | 5–7 / 3.5354 I | 16–18 / 14.5106 I | 39–41 / 39.053 D | 28–30 / 27.346 S | -16 a -12 / -14.506 D |
| 2023Q1 | -5 a -3 / 11.5803 S | 7–9 / 17.8650 S | 44–46 / 52.374 I | 33–35 / 40.173 I | -30 a -28 / -26.169 S |
| 2023Q2 | 14–16 / 23.5200 S | 22–24 / 31.7640 S | 55–57 / 59.752 I | 41–43 / 43.398 I | -24 a -22 / -20.152 S |
| 2023Q3 | 21–23 / 22.1206 D | 28–30 / 29.4631 D | 51–53 / 53.826 I | 38–40 / 39.813 D | -14 a -10 / -15.547 I |
| 2023Q4 | 24–26 / 25.8239 D | 30–32 / 32.3365 S | 61–63 / 63.375 I | 50–52 / 53.551 I | -27 a -23 / -28.989 I |
| 2024Q1 | 24–26 / 26.0588 S | 29–31 / 31.7139 S | 73–75 / 67.253 S | 62–64 / 56.401 S | -30 a -28 / -21.670 S |
| 2024Q2 | 24–26 / 25.5640 D | 30–32 / 30.6595 D | 74–76 / 70.436 S | 62–64 / 58.552 S | -25 a -23 / -21.212 S |
| 2024Q3 | 25–27 / 26.7117 D | 30–32 / 31.2839 D | 80–82 / 79.895 S | 69–71 / 68.743 S | -33 a -31 / -30.867 S |
| 2024Q4 | 26–28 / 27.8099 D | 32–34 / 34.0061 S | 84–86 / 88.366 I | 75–77 / 74.487 S | -29 a -27 / -23.194 S |
| 2025Q1 | 25–27 / 28.7569 S | 30–32 / 33.4424 S | 93–95 / 94.435 D | 77–79 / 76.802 S | -35 a -33 / -29.962 S |
| 2025Q2 | 30–32 / 32.1029 S | 34–36 / 36.9424 S | 96–98 / 106.027 I | 82–84 / 86.949 I | -30 a -28 / -27.584 S |
| 2025Q3 | 35–37 / 36.9577 D | 39–41 / 41.9003 S | 104–109 / 116.283 I | 86–91 / 98.131 I | -23 a -21 / -26.275 I |
| 2025Q4 | 37–39 / 37.9801 D | 43–45 / 44.2984 D | 122–128 / 119.274 S | 107–113 / 104.488 S | -29 a -23 / -17.369 S |
| 2026Q1 | 34–36 / 38.1801 S | 39–41 / 42.9717 S | 120–126 / 132.462 I | 106–112 / 105.079 S | -27 a -21 / -11.751 S |
| 2026Q2 | 33–35 / 36.1334 S | 38–40 / 41.4554 S | 138–144 / 142.090 D | 120–126 / 115.741 S | -26 a -20 / -8.833 S |
| 2026Q3 | 29–31 / 33.6294 S | 35–37 / 38.3641 S | 143–149 / 169.260 I | 121–127 / 130.177 I | -23 a -17 / -18.047 D |

Ejemplo: 2026Q3 margen GAAP=90.071/267.834×100=33.6294%, superior a 31%; gasto GAAP 169.260−149=20.260 MUSD sobre techo; EBITDA -18.047 dentro de [-23,-17]. 2024Q4 margen no GAAP 34.0061% es S sin redondeo, pero 34.0% en la presentación es D a la precisión comunicada; no cambia el número de resultados no adversos. Los pequeños desvíos cerca de límites no prueban habilidad o fallo material. Los porcentajes de GAAP y no GAAP se derivan de GP/ventas, no de promedios anuales.

| Métrica | S | D | I | S+D / 19 | MAE vs punto medio | Error medio firmado real−centro |
|---|---:|---:|---:|---:|---:|---:|
| Ingresos (registro anterior) | 7 | 9 | 3 | 84.21% | Ver anexo de guidance: MAPE 3.9692% | Ver anexo anterior |
| Margen GAAP | 8 | 8 | 3 | 84.21% | 2.9154 pp | +1.5003 pp |
| Margen no GAAP | 11 | 5 | 3 | 84.21% | 2.7578 pp | +1.3025 pp |
| OpEx GAAP | 7 | 3 | 9 | 52.63% | 5.0367 MUSD | +2.4106 MUSD |
| OpEx no GAAP | 9 | 3 | 7 | 63.16% | 3.5159 MUSD | -0.1598 MUSD |
| EBITDA ajustado | 12 | 2 | 5 | 73.68% | 4.6119 MUSD | +2.4698 MUSD |

MAE = suma(abs(real−(mínimo+máximo)/2))/19. Error medio firmado = suma(real−centro)/19. No mezclar errores en dólares y pp ni agregar 114 observaciones correlacionadas para fingir fiabilidad global. Se usa la cifra contemporánea de cada EX99.1: el EBITDA de algunos comparativos de 2022 cambia unos miles de USD en la versión publicada en 2023 (por ejemplo Q1 -7.976 frente a -7.971). Se preserva la fecha de observación; no son estados contables GAAP reexpresados por este solo hecho. Las cifras no GAAP de EBITDA de años distintos pueden cambiar por ajustes de definición. No confundir la mejora de margen con caja libre, ni la mejora de EBITDA ajustado con beneficio atribuible a accionistas.

La discrepancia de gastos es en parte no comparable por ajustes excluidos del guidance. Ejemplo Q2 2022: gasto GAAP reportado 38.117 incluye ganancia 2.500 por contraprestación contingente; sin esa partida 40.617, dentro de 39–41 en vez de favorable. No modifica la clasificación del cuadro publicado (que compara las cifras comunicadas) ni justifica aplicar una corrección general sin fuente de cada período. G02 deberá distinguir efectos recurrentes, cambios de alcance, gastos transaccionales y créditos de I+D antes de inferir calidad de ejecución.

### 2.3. Fuentes SEC exactas (fecha de guía y resultado)

Cada fila de realizado se obtiene del EX99.1 del período; su guía del EX99.1 anterior. Localizadores de las tablas: GAAP Gross profit, Non-GAAP Gross profit, GAAP Operating expenses, Non-GAAP Operating expenses y ADJUSTED EBITDA de las reconciliaciones, primera columna del trimestre actual; sección Guidance del período siguiente. Las series y los 22 originales se han verificado en anexos anteriores. Se enumeran para que la matriz sea reproducible sin usar transcripciones:

- [2021Q4](https://www.sec.gov/Archives/edgar/data/1819994/000119312522057939/d263047dex991.htm)
- 2022 [Q1](https://www.sec.gov/Archives/edgar/data/1819994/000119312522151833/d342077dex991.htm), [Q2](https://www.sec.gov/Archives/edgar/data/1819994/000119312522218581/d297956dex991.htm), [Q3](https://www.sec.gov/Archives/edgar/data/1819994/000095017022023906/rklb-ex99_1.htm), [Q4](https://www.sec.gov/Archives/edgar/data/1819994/000095017023005103/rklb-ex99_1.htm)
- 2023 [Q1](https://www.sec.gov/Archives/edgar/data/1819994/000095017023019699/rklb-ex99_1.htm), [Q2](https://www.sec.gov/Archives/edgar/data/1819994/000095017023039844/rklb-ex99_1.htm), [Q3](https://www.sec.gov/Archives/edgar/data/1819994/000095017023061155/rklb-ex99_1.htm), [Q4](https://www.sec.gov/Archives/edgar/data/1819994/000095017024021114/rklb-ex99_1.htm)
- 2024 [Q1](https://www.sec.gov/Archives/edgar/data/1819994/000095017024053620/rklb-ex99_1.htm), [Q2](https://www.sec.gov/Archives/edgar/data/1819994/000095017024094034/rklb-ex99_1.htm), [Q3](https://www.sec.gov/Archives/edgar/data/1819994/000095017024125448/rklb-ex99_1.htm), [Q4](https://www.sec.gov/Archives/edgar/data/1819994/000162828025008658/rklb-ex99_1.htm)
- 2025 [Q1](https://www.sec.gov/Archives/edgar/data/1819994/000162828025023816/rklb-05082025ex991.htm), [Q2](https://www.sec.gov/Archives/edgar/data/1819994/000162828025038900/rklb-08072025ex991.htm), [Q3](https://www.sec.gov/Archives/edgar/data/1819994/000181999425000020/rklb-11102025ex991.htm), [Q4](https://www.sec.gov/Archives/edgar/data/1819994/000181999426000012/rklb-02262026ex991.htm)
- 2026 [Q1](https://www.sec.gov/Archives/edgar/data/1819994/000181999426000027/rklb-05072026ex991.htm), [Q2](https://www.sec.gov/Archives/edgar/data/1819994/000181999426000061/rklb-08102026ex991.htm), [Q3](https://www.sec.gov/Archives/edgar/data/1819994/000181999426000073/rklb-11092026ex991.htm).

Q4 2026 guía vigente a corte: ingresos 270–290 MUSD, margen GAAP 34–36%, no GAAP 39–41%, OpEx 162–168, no GAAP 136–142 y EBITDA ajustado -20 a -14. Resultado aún no publicado. No contar como acierto o error.

### 2.4. Criterio consolidado de interpretación

Horizontes distintos: previsiones trimestrales (19 períodos, seis magnitudes); previsiones plurianuales de 2021 (cinco años cerrados, cuatro EBITDA contrastados); objetivos de margen del Investor Day 2022 sin fecha de consecución; hitos tecnológicos y cadencia de lanzamiento (documentados en anexos de guidance/calls y material review). No sumar revisiones de la misma meta como observaciones independientes. Ejemplo Q1 2024: banda inicial ventas 95–105 frente a posterior 92–98; 92.767 cumple la segunda pero no la primera. La serie de 19 compara la guía del comunicado inmediatamente anterior; no pretende ser una búsqueda de toda revisión intratrimestral. Estado de cada meta: vencida/comprobada, sustituida, abierta, condicionada o no comprobable por perímetro. Tratar FY2026 y 2027 abiertos como previsiones, no realizados. Trasladar a G02 la evaluación de credibilidad, y a G03 las hipótesis con rangos y sensibilidades; no usar recuentos como probabilidades ni asignar penalización automática de múltiplo.

Propuesta G01.08: **listo para revisión del registro documental material definido**. Quedan como reservas explícitas la comparabilidad de exclusiones de guía, las fechas exactas de metas no fechadas y el contraste de declaraciones orales materiales (G01.07). No se declara cumplido el guidance plurianual, ni se adopta un plan de dirección como caso base.

## 3. Registro único de reservas para el siguiente control

Este apartado consolida y delimita las reservas existentes; no pretende sustituir el dictamen independiente. No se añade documentación general de otras empresas. Se priorizan únicamente las cuestiones capaces de alterar el juicio material de la tesis.

| Reserva | Puerta y efecto | Tratamiento concreto |
|---|---|---|
| R01 | G01.07: Q3 2023 truncado, riesgo de omitir respuestas | Preservar el original y contrastar el tramo faltante con fuente alternativa ya localizada; archivar suplemento si acceso legítimo. No atribuir el contenido ausente al HTML incompleto. |
| R02 | G01.07: audio 0/22, posible error de transcripción o atribución | Seleccionar pasajes materiales (especialmente calendario/EBITDA/caja Neutron y Q3 2023), comprobar con grabación oficial cuando sea necesario; si no es posible, excluir afirmaciones no corroboradas y someter reserva de suficiencia al revisor. No hacer de 22 descargas de audio un requisito mecánico sin materialidad. |
| R03 | G01.06/08: replay Neutron no contrastado; cifras de guía y perímetro | El 8-K/EX99.1 documenta calendario actualizado; no utilizar declaraciones no corroboradas. Registrar diferencias GAAP/no GAAP, adquisiciones y revisiones. Evaluación en G02. |
| R04 | G01.09: titularidad y voto después del proxy | No trasladar participaciones del 30/03 a diciembre. Actualizar con Forms 4 pertinentes antes de G02; no afirmar que todos los cambios fueron ventas. |
| R05 | G01.10/11: obligaciones de Iridium/Aireon y cierre pendiente | Mantener autónomos ambos perímetros. La deuda publicada de Iridium 2.139.328 MUSD a septiembre incluye obligaciones adicionales respecto al préstamo principal; completar nominales/calendario y revisión del 10-Q específico antes de valorar combinación. No asumir desembolso o refinanciación futura. |
| R06 | G01.03/04/11: riesgos de estimación contractual, MDA, leases, fiscalidad | Fuentes materiales ya registradas; importes no divulgados N/D. Evaluar materialidad, actualización y modelización en G02/G03. |
| R07 | G01.12: ausencia de dictamen independiente | Revisar versión exacta y manifiesto, muestras de fuentes y cálculos; resolver omisiones críticas o aceptar reservas delimitadas con justificación. No autoaprobar por número de archivos. |

## 4. Estado de cierre operativo

| ID | Estado | Evidencia |
|---|---|---|
| G01.01 | Listo para revisión | Identidad, base, horizonte y referencia fechada. |
| G01.02 | Listo para revisión | 16 legacy, matriz de continuidad de 14 controles. |
| G01.03 | Listo para revisión | 5 10-K + 10-K/A; notas materiales y controles históricos. |
| G01.04 | Listo para revisión | 16 10-Q, conciliaciones financieras y riesgos. |
| G01.05 | Listo para revisión | 22 EX99.1; 19 ingresos exactos reconciliados. |
| G01.06 | Listo para revisión | 24/24 PDF íntegros, 20 páginas de guidance contrastadas, cuatro decks estratégicos tratados; R03. |
| G01.07 | Parcial | 22 copias, una truncada y ausencia de contraste audio material (R01–R02). |
| G01.08 | Listo para revisión | 114 observaciones trimestrales (19 ventas +95 otras métricas); histórico plurianual, cadencia y metas; R03. |
| G01.09 | Listo para revisión | 5 proxies, registro NEO, propiedad y derechos; R04. |
| G01.10 | Avanzado | Puente propio de capital/efectivo; R05 y R06. |
| G01.11 | Avanzado | Adquisiciones, contratos y documentos FCC revisados; R05 y R06. |
| G01.12 | Pendiente | Dictamen independiente; R07. |

8 listos para revisión, 2 avanzados, 1 parcial y 1 pendiente. Se han preparado dos subapartados adicionales para el control independiente. No es un porcentaje certificado de completitud, ni se modifica el estado formal: G01 no ratificada, 0/5. No se han añadido copias a Drive ni se ha publicado una valoración. Próximo trabajo dirigido únicamente a R01/R02 y R05; consolidar después el relevo de auditoría, sin volver a recopilar la serie trimestral.
