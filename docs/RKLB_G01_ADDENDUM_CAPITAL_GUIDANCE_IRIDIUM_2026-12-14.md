# RKLB — G01, adenda de documentación y perímetro (14-12-2026)

Candidato, no dictamen independiente. Continúa el PR #288 y el anexo G01 anterior; no sustituye sus fuentes ni publica una valoración. Método institucional 2026-12-14.2. Corte de información 14-12-2026; último ejercicio realizado FY2025 y trimestre Q3 2026. USD, millones salvo acciones y remuneración. Horizonte FY2031. Referencia bursátil no fijada en esta puerta.

## 1. Evidencia primaria recuperada y control de integridad

Se descargaron del corpus de IDEA LAB tres documentos existentes, y se calcularon los SHA-256 de los bytes recibidos, comparados con los manifiestos del 13/14 de diciembre. Los tres coinciden:
- [DEF14A 2026, 6 abril](https://www.sec.gov/Archives/edgar/data/1819994/000162828026023922/rklb-20260406.htm), 783332 bytes, SHA256 01b2c77f1465fc8681348d9641c7417dadfd5a1a82529162c842d393fc0365b5. Lectura material pp. 19, 31–34, 36, 44–47, 50–52: remuneración, propiedad, derechos, propuesta de gobierno.
- [10-Q 30 septiembre 2026, 9 noviembre](https://www.sec.gov/Archives/edgar/data/1819994/000181999426000074/rklb-20260930.htm), 1821853 bytes, SHA256 a95d7cf673c04696ffc81133f772950c4eb40dc5b851df94edf24b9c5319be49. Portada, balance, estado de patrimonio, notas 12, 13, 17 y 18; cifras de acciones y forwards.
- [Submission 8-K resultados Q1 2023, 9 mayo](https://www.sec.gov/Archives/edgar/data/1819994/000095017023019699/0000950170-23-019699.txt), 1233378 bytes, SHA256 684feae1b9a367eec399e91fe8f4421352e1c3090e8a6320060b169e14742d57. El documento embebido rklb-ex99_1.htm está etiquetado EX-99 en el SGML, pero su cabecera dice Exhibit 99.1; leído efectivamente. Cierra la laguna de contenido, no acredita una copia individual nueva de ese HTML.
- Dos anexos ausentes del ZIP exacto anterior se localizaron y abrieron en SEC: [Q3 2021 EX99.1](https://www.sec.gov/Archives/edgar/data/1819994/000119312521329944/d263351dex991.htm) y [Q4 2022 EX99.1](https://www.sec.gov/Archives/edgar/data/1819994/000095017023005103/rklb-ex99_1.htm). Leídas secciones de resultados y guía; no se han archivado bytes nuevos en Drive ni calculado hashes de esos dos documentos en esta ejecución.
- Se contrastó la serie de ingresos y guía en los EX99.1 del ZIP de resultados ya archivado. No se repite el cómputo de 27 expedientes como lecturas completas. Cada representación HTML/PDF de una misma accession no cuenta como otra fuente.

## 2. Ejecución: muestra ampliada, 19 trimestres comparables

Fuente: comunicado precedente y estados de resultados de cada trimestre. Clasificación frente a la banda de referencia, no necesariamente guía inicial o revisión intratrimestral. Importes en MUSD. Error = realizado - (mínimo + máximo)/2; error % = realizado / punto medio - 1.

| Periodo | Banda | Real | Error MUSD | Error % | Banda |
|---|---:|---:|---:|---:|---|
| 2022Q1 | 42–47 | 40.703 | -3.797 | -8.53% | Inferior |
| 2022Q2 | 51–54 | 55.474 | +2.974 | +5.66% | Superior |
| 2022Q3 | 60–63 | 63.057 | +1.557 | +2.53% | Superior |
| 2022Q4 | 51–54 | 51.762 | -0.738 | -1.41% | Dentro |
| 2023Q1 | 51–54 | 54.895 | +2.395 | +4.56% | Superior |
| 2023Q2 | 60–63 | 62.045 | +0.545 | +0.89% | Dentro |
| 2023Q3 | 73–77 | 67.661 | -7.339 | -9.79% | Inferior |
| 2023Q4 | 65–69 | 59.991 | -7.009 | -10.46% | Inferior |
| 2024Q1 | 92–98 | 92.767 | -2.233 | -2.35% | Dentro |
| 2024Q2 | 105–110 | 106.251 | -1.249 | -1.16% | Dentro |
| 2024Q3 | 100–105 | 104.808 | +2.308 | +2.25% | Dentro |
| 2024Q4 | 125–135 | 132.388 | +2.388 | +1.84% | Dentro |
| 2025Q1 | 117–123 | 122.569 | +2.569 | +2.14% | Dentro |
| 2025Q2 | 130–140 | 144.498 | +9.498 | +7.04% | Superior |
| 2025Q3 | 145–155 | 155.080 | +5.080 | +3.39% | Superior |
| 2025Q4 | 170–180 | 179.652 | +4.652 | +2.66% | Dentro |
| 2026Q1 | 185–200 | 200.348 | +7.848 | +4.08% | Superior |
| 2026Q2 | 225–240 | 234.066 | +1.566 | +0.67% | Dentro |
| 2026Q3 | 250–265 | 267.834 | +10.334 | +4.01% | Superior |

Resultado calculado con precisión completa: dentro 9, superior 7, inferior 3. Cumplimiento del mínimo 16/19 = 84.2105%; acierto de banda 9/19 = 47.3684%; error medio firmado +0.4222%, error absoluto medio 3.9692%; mediana del error firmado +2.1408%. La selección de muestra comienza en 2022Q1: no clasificar Q4 2021 como comparable sin ajustar adquisiciones, pues la guía previa 23–25 excluía ASI y PSC; el resultado publicado fue 27.478. Q4 2026 todavía abierto. Mantener advertencia de la guía inicial Q1 2024 (95–105) rebajada después a 92–98. No deducir probabilidades futuras a partir de 19 observaciones.

Fuentes adicionales para las seis filas nuevas (guía siguiente / estado realizado): [2021Q4](https://www.sec.gov/Archives/edgar/data/1819994/000119312522057939/d263047dex991.htm), [2022Q1](https://www.sec.gov/Archives/edgar/data/1819994/000119312522151833/d342077dex991.htm), [2022Q2](https://www.sec.gov/Archives/edgar/data/1819994/000119312522218581/d297956dex991.htm), [2022Q3](https://www.sec.gov/Archives/edgar/data/1819994/000095017022023906/rklb-ex99_1.htm), [2022Q4](https://www.sec.gov/Archives/edgar/data/1819994/000095017023005103/rklb-ex99_1.htm), [2023Q1](https://www.sec.gov/Archives/edgar/data/1819994/000095017023019699/rklb-ex99_1.htm), [2023Q2](https://www.sec.gov/Archives/edgar/data/1819994/000095017023039844/rklb-ex99_1.htm). Fuentes 2023Q3–2026Q3: anexo anterior del PR. Para Neutron, la cronología de anuncios difiere del cumplimiento de ventas: 08-08-2023 el CEO apuntaba al año siguiente; 27-02-2025 a 2H2025; 10-11-2025 preveía llegada a plataforma en Q1 2026 y lanzamiento después (no confundir entrega con vuelo); 26-02-2026 debut objetivo Q4 2026; [14-10-2026](https://investors.rocketlabcorp.com/news-releases/news-release-details/rocket-lab-provides-update-neutron-development-and-adjusts) lo desplaza a 2027, confirmado en 10-Q Q3. Distinguir planes y capacidad realizada.

## 3. Puente de capital a 30 septiembre y noviembre

10-Q Q3, portada, balance p. 5, patrimonio p. 7, nota 12 (pp. 26–29) y nota 17 (pp. 31–32).

| Concepto | 31-12-2025 | 30-09-2026 |
|---|---:|---:|
| Ordinarias emitidas | 589525802 | 680114963 |
| Acciones en tesorería | 45951250 | 40951250 |
| Ordinarias en circulación (GAAP) | 543574552 | 639163713 |
| Preferentes Serie A en circulación | 45951250 | 40951250 |
| Ordinarias GAAP + preferentes, equivalente 1:1 | 589525802 | 680114963 |

Cálculos: ordinarias en circulación = emitidas - tesorería; aumento ordinarias GAAP = 639163713/543574552-1 = 17.5853%; cambio del total económico básico al incluir las preferentes = 680114963/589525802-1 = 15.3664%. Esta segunda base incluye los títulos forward en garantía en septiembre; no es una base completamente diluida. Conversión de preferentes en ordinarias no crea por sí misma una nueva participación económica.

Conciliación de emitidas Q3 = 639131688 (30/06) + 1867611 (planes de capital) + 36763508 (ATM, incluida entrega de acciones en garantía) + 2352156 (convertibles) = 680114963 (30/09). Las preferentes no variaron en Q3. No duplicar emisión ATM de septiembre.
- El forward: 7451200 acciones en garantía, prepagos por 437.853 MUSD en septiembre, potencial adicional de hasta aproximadamente 168 MUSD sujeto a liquidación en abril 2028. El máximo no constituye efectivo disponible ni ingreso garantizado. No sumar de nuevo el prepago a la caja reportada. Nota 12.
- Portada 04-11-2026: 632020915 ordinarias en circulación, excluye 7451200 acciones en garantía. Comparación aritmética: base GAAP septiembre excluyendo garantía = 639163713 - 7451200 = 631712513, diferencia de fechas de 308402 respecto a portada. No es un error contable ni se atribuye a un evento específico sin evidencia. No utilizar preferentes de septiembre como observación noviembre sin confirmar.
- EPS Q3: promedio básico/diluido 652263684, incluye preferentes como ordinarias por sus características. Opciones/RSUs excluidas por antidilución 11169834 y acciones de convertibles 255585. La pérdida impide que la cifra GAAP de EPS sea una medida de dilución terminal; en G03 usar puente de derechos con fecha, caja, precio de ejercicio y tratamiento de convertibles.
- [8-K financiación 15-09-2026](https://www.sec.gov/Archives/edgar/data/1819994/000175392626001769/g085951_8k.htm) Item 8.01: ATM completado 1944 MUSD brutos, aproximadamente 29.3 M de acciones; préstamo Iridium 1775 MUSD permanece condicionado a cierre; interés SOFR + 2.50–3.00% o base + 1.50–2.00%, dependiente de rating; comisiones/prepagos según términos. No proyectar puente cancelado ni volver a emitir las acciones captadas.

## 4. Gobierno: extracción proxy y contraste del voto

DEF14A 06-04-2026, 2025 Summary Compensation Table p. 31. USD; acciones no son dinero cobrado, ni se confunde remuneración de 2025 con la de 2026.

| Ejecutivo | Salario | Bono | Stock awards (valor concesión) | Otros | Total |
|---|---:|---:|---:|---:|---:|
| Peter Beck, CEO | 800000 | 0 | 6030680 | 0 | 6830680 |
| Adam Spice, CFO | 443630 | 0 | 0 | 11460 | 455090 |
| Arjun Kampani, legal | 436000 | 0 | 0 | 11460 | 447460 |
| Frank Klein, COO | 400000 | 0 | 0 | 26025 | 426025 |

CD&A p. 19: no se aprobaron incrementos de salario base ni bonos discrecionales por desempeño de FY2025; solo el CEO recibió una concesión de RSU basada en permanencia, según el acuerdo laboral de diciembre 2024. Los restantes ejecutivos tenían concesiones previas pendientes de consolidar. No equivale a incentivo explícito ligado a FCF o ROIC.
Beneficial ownership p. 46 a 30-03-2026: Peter Beck 46443180 títulos (incluye 45951250 preferentes del trust), poder de voto declarado 7.5%; Adam Spice 3818092; Kampani 315264; Klein 356987; conjunto dirección/consejo 52394596 y 8.4%. No comparar directamente con acciones de septiembre ni interpretar los derechos contingentes como propiedad económica libre.
[8-K de junta del 20 de mayo, presentado 21 mayo](https://www.sec.gov/Archives/edgar/data/1819994/000181999426000048/rklb-20260520.htm) Item 5.07: aprobó la propuesta de eliminar el voto pasante en determinadas decisiones de la filial (351162616 a favor, 1863925 en contra, 543592 abstenciones y 116546800 broker non-votes). A favor entre votos y abstenciones = 351162616/(351162616+1863925+543592)=99.3191%. No es porcentaje del capital total ni acredita por sí mismo fecha de ejecución de la fusión de filiales. La propuesta fue aprobada; verificar ejecución jurídica y cambios posteriores en G02. El mismo 8-K ratifica a Deloitte y registra el voto consultivo de remuneraciones.

## 5. Omisión material encontrada: plan de inversión de Iridium 2031–2035

[424B3 definitivo, 26-08-2026](https://www.sec.gov/Archives/edgar/data/1819994/000175392626001639/g085904_424b3.htm), sección Certain Iridium Unaudited Prospective Financial Information, tablas pp. 80–81. Lectura de ambas tablas del documento completo previamente archivado. Proyecciones de la dirección de Iridium, no realizadas, no modelo MIDAS, no consenso, no garantía. La versión inicial no incluye Aireon. La extendida contempla su adquisición y la inversión de actualización de constelación; fue preparada para Evercore y el consejo de Iridium, y según prospecto la extensión 2031–2035 no fue entregada a Rocket Lab durante la due diligence. No atribuirla al plan formal de RKLB.

| Periodo | Ventas plan inicial | Adj. OEBITDA inicial | FCF no apalancado inicial | Ventas plan con Aireon | Adj. OEBITDA con Aireon | FCF no apalancado con Aireon |
|---|---:|---:|---:|---:|---:|---:|
| 2026 | 892 | 475 | 383 | N/D anual | N/D anual | N/D anual |
| 2026 2H | N/D | N/D | N/D | 505 | 269 | 196 |
| 2027 | 896 | 509 | 430 | 1039 | 577 | 395 |
| 2028 | 929 | 540 | 614 | 1099 | 633 | 444 |
| 2029 | 972 | 570 | 415 | 1167 | 687 | 484 |
| 2030 | 1016 | 603 | 427 | 1242 | 748 | 529 |
| 2031 | N/D | N/D | N/D | 1323 | 814 | -21 |
| 2032 | N/D | N/D | N/D | 1405 | 880 | 28 |
| 2033 | N/D | N/D | N/D | 1466 | 928 | 66 |
| 2034 | N/D | N/D | N/D | 1531 | 977 | 103 |
| 2035 | N/D | N/D | N/D | 1594 | 1024 | 135 |

Importes MUSD. OEBITDA ajustado excluye, entre otros, remuneración en acciones y gastos transaccionales. FCF no apalancado = NOPAT + D&A - capex - variación de circulante según definición de la fuente. No confundir con flujo distribuible a accionistas.
- Cambio 2030–2031 FCF = -21 - 529 = -550 MUSD; aunque OEBITDA ajustado aumenta 814-748 = 66 MUSD. La tabla no permite atribuir los 550 MUSD íntegramente a capex sin desglose. El propio prospecto explica el propósito de extender el horizonte para recoger inversión de renovación de constelación.
- G03 deberá valorar el ciclo de sustitución de activos y los flujos normalizados, con control explícito de financiación y cash FCF 2031; no capitalizar mecánicamente un año excepcional ni omitir la reinversión. Prever escenario sin fusión, incorporar Aireon una sola vez, contrastar resultados autónomos de Iridium y documentación posterior. Estos datos no constituyen una aprobación de hipótesis.

## 6. Actualización material a fecha de corte

- [FCC, DA 26-985, 15-09-2026](https://docs.fcc.gov/public/attachments/DA-26-985A1.pdf#page=1): expediente GN 26-257, aceptación inicial para trámite, plazos 15/10, 30/10 y 09/11. Consulta textual del aviso; intento de captura de página no disponible. El 10-Q Q3 confirma HSR vencido 12/08, S-4 efectivo 26/08, aprobación de accionistas 24/09 y FCC/ciertas aprobaciones extranjeras pendientes. No se localizó resolución definitiva posterior en las búsquedas realizadas.
- Alertas secundarias de cartas al expediente del 9 diciembre, difundidas 10 diciembre: [Rocket Lab](https://newsfilter.io/articles/letter-by-rocket-lab-corporation-in-26-257-300b3f0efeb25b5a9dc152d63509f2c3), [Iridium](https://newsfilter.io/articles/letter-by-iridium-communications-inc-in-26-257-dc983974255a56ce897032a53399e468). Las páginas no se pudieron abrir íntegramente y los originales ECFS no se obtuvieron. SOLO PISTA, no fuente de cifras ni autorización. Revisar directamente expediente FCC y autoridades extranjeras. Estado de cierre sigue sin confirmación posterior.
- [NASA, release 26-102, 08-12-2026](https://www.nasa.gov/news-release/nasa-selects-first-vendors-for-space-weather-constellation/) y [comunicado RKLB misma fecha](https://investors.rocketlabcorp.com/news-releases/news-release-details/nasa-selects-rocket-lab-build-launch-and-operate-gdc-spacecraft): contrato GDC, importe máximo comunicado por RKLB 36.8 MUSD; NASA estima 31–36 MUSD dependiendo de entregables y opciones. No son ingresos del trimestre ni compromiso de comprar toda la futura constelación. NASA decidirá asignación Sword/Shield a comienzos de 2027, con lanzamiento inicial no antes de finales de 2027.
- [Noticias IR a corte](https://investors.rocketlabcorp.com/news?_correlationId=1&page=0): recoge el anuncio de misión HASTE para Lockheed Martin (10/12); sin precio/ingresos ni ejecución verificados aquí; no incorporar importe. Otros hitos posteriores al último 10-Q: Electron número 100 (14/11) y anuncio número 101 (27/11). El texto del anuncio 101 recuperado contiene una fecha de misión incongruente (septiembre), por lo que conservar solo fecha de publicación y dejar fecha exacta de ejecución pendiente de contraste.

## 7. Presentaciones y llamadas

[Archivo de resultados IR](https://investors.rocketlabcorp.com/financial-information/quarterly-results) identifica materiales de resultados, webcast y presentaciones para FY2022–FY2025 y Q1–Q3 2026 (19 trimestres). La versión accesible por apertura muestra caché anterior a Q3 2026; la ficha reciente de búsqueda y el [archivo de eventos](https://investors.rocketlabcorp.com/events-presentations/events) sí identifican Q3. [Presentaciones IR](https://investors.rocketlabcorp.com/events-presentations/presentations) identifica además Iridium 29/06/2026, actualización Neutron 14/10/2026 y SDA 19/12/2025. En esta pasada se verificó la existencia de las fichas y no la reproducción/descarga de todos los webcasts ni PDF. No declarar transcripciones leídas. La documentación oficial escrita sobre esas materias se usa para los hechos arriba; sigue pendiente incorporar archivos individuales, conciliar grabaciones y transcripciones por trimestre, y documentar excepciones de disponibilidad de Q&A. No se han subido originales externos a Drive en esta iteración.

## 8. Estado y revisión

Delta: +6 filas de guía contrastadas, 3 comprobaciones de integridad de archivos, puente de acciones Q3, primer extracto de gobierno y compensación, actualización regulatoria y de contratos, y detección de proyecciones plurianuales de Iridium con Aireon hasta 2035. El registro previo permanece válido para su alcance y se amplía aquí. G01 todavía PENDIENTE: originales de FCC/Iridium posteriores, materiales IR individuales y audio, lectura de restantes documentos materiales y revisión independiente. El PR no tiene aún dictamen independiente; no ratificar trabajo propio. G02–G05 permanecen no ratificadas. No se cambia watchlist, modelo, publicación ni ninguna otra empresa.
