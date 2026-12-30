# MIDAS · protocolo institucional de investigación de empresas

Versión procedimental 9.4.7 · 21/12/2026. Base metodológica 2026-12-14.2. Contrato de archivo compatible con 2026-12-08. Ámbito: tesis fundamentales publicadas por MIDAS / IDEA LAB. Redacción institucional original. Este protocolo gobierna el trabajo en `idealab2026/laboratorio-cuantitativo` junto con `THESIS_REPORT_STANDARD.md` y `THESIS_ARTIFACT_TEMPLATE.md`.

## Control editorial de portada y gráficas

G05 contrasta la portada ejecutiva de una página con las mismas fuentes, decisión, precisión, fechas y flujos de la tesis aprobada. Verifica los enlaces internos y la numeración del PDF, el texto y las ecuaciones del cuerpo, los dos Sankey y las series históricas. En todas las páginas, incluida la portada, exige el logotipo de IDEA LAB en cabecera, cuatro marcas de agua diagonales de @IdeaLabES y el usuario legible en el pie junto a la paginación. Comprueba por separado la firma de cada gráfica y cada panel, también en móvil. Revisar visualmente al menos portada, páginas de texto, tablas densas, Sankey, paneles múltiples y fuentes finales. Conservar evidencia de cobertura y privacidad. Una revisión puramente editorial conserva los dictámenes analíticos previos en su alcance y se registra mediante adenda de G05. Cambiar una cifra económica exige reabrir la puerta correspondiente.

## 9.4.5 · Algoritmo y pruebas de aceptación

1. **G01.** Por magnitud y ejercicio, enlazar publicación, banda inicial y última, previsión anterior a la salida a bolsa cuando sea útil, fecha límite y resultado comparable. Medir desviaciones firmadas y absolutas, mínimos alcanzados y aciertos en la banda. Separar años completos de periodos abiertos. Identificar cambios de divisa, perímetro y definición. Conservar reservas sobre la muestra.
2. **G02.** Cerrar 6.6 con `direction_verdict`. Documentar cumplimiento anual y plurianual, sesgo conservador, neutral, optimista o no identificable, credibilidad vigente, evidencia favorable y adversa, reservas y efecto concreto. Cada fila remite a la variable y decisión de 9.1, incluso si se mantiene el objetivo. Un historial favorable convierte los últimos objetivos comparables de todos los plazos en el punto de partida. Para cada desviación en ambos sentidos identificar unidad, cuantía, fórmula, fuente, evidencia opuesta y condición de revisión.
3. **G03.** Descomponer el objetivo en volumen, ingreso unitario, coste, capacidad y gastos. Construir un escenario que retire solo la información cuyo efecto se quiere medir. Explicitar qué se mantiene constante y por qué. En `direction_effect` y `direction_path`, incorporar un supuesto cada vez y repetir las proyecciones, la financiación por fechas, el número de acciones, el múltiplo por reinversión y los derechos. Expresar precio, CAGR entre fechas y entrada para el 15 %. Mostrar también cinco años exactos cuando corresponda. Nunca sumar una prima reputacional por una mejora ya incluida. Aclarar por qué la diferencia depende del orden y no mide causalidad estadística.
4. **G04.** Repetir en el motor y en la copia nativa con ingresos, coste, margen y tasa movidos en cada sentido. Cambiar la referencia y el múltiplo de contraste por separado. Vaciar tanto el múltiplo como su denominador en ensayos distintos. Probar un flujo nulo, uno negativo y una sustitución positiva. La tesis debe conservar su precio con el mismo flujo oficial. Cortar financiación y elegibilidad. Distinguir «Sin fondos», «Revisar plan» y «N/M». No restar precios ni publicar retornos si falta alguna salida. Restaurar los valores y las fórmulas y exigir que la lectura posterior reproduzca la inicial.
5. **G05.** Comparar la hoja oficial con el motor, `official_exit`, `price_reconciliation`, ficha, web y PDF en idénticas fechas, unidades y base accionarial. Abrir la hoja nativa en Drive institucional, verificar el tipo, la cuenta propietaria exclusiva y la denegación sin sesión. Leer valores efectivos tras editar y restaurar. Verificar los datos de las series, los formatos condicionales y los vínculos entre pestañas. Enlazar la hoja al mismo identificador y pestaña desde ficha y tesis. Preservar el anterior. Tras el despliegue repetir las comprobaciones en la URL publicada.

La evidencia de cada puerta se registra en `framework_coverage.direction_review`. Los expedientes anteriores conservan la versión que se les aplicó. La edición de HIMS documenta el caso concreto en `THESIS_94_REVIEWS.json`.


## 1. Qué acredita una tesis

Una tesis explica un negocio, una oportunidad bursátil y las condiciones bajo las cuales su valoración podría cumplirse o fallar. No se acredita por extensión, por número de archivos ni por reproducir aritméticamente un precio. Debe demostrar cobertura de los asuntos materiales, procedencia de los hechos, coherencia económica de las hipótesis, cálculos reproducibles y una publicación que conserve todo ello.

Los datos observados, las declaraciones de la dirección, las hipótesis del analista y los resultados de cálculo son categorías diferentes. Deben reconocerse como tales en el informe. Un supuesto razonado puede ser útil sin estar probado; una fórmula correcta no prueba el supuesto al que se aplica.

## 2. Gobierno, fuentes y continuidad

El método y la publicación institucional viven en este repositorio. Drive conserva originales y corpus de investigación por empresa cuando estén disponibles. El trabajo privado puede mantener actas, copias, exploraciones y controles internos, pero una tesis pública no puede depender de una consulta privada para justificar sus cifras.

Antes de investigar, localizar la tesis vigente, sus modelos y versiones anteriores. Preparar un registro de afirmaciones históricas que identifique qué se conserva, cambia, invalida o continúa sin verificar. No repetir toda la investigación cuando existe evidencia reutilizable. La revisión de un resultado nuevo, un comentario externo o un error material puede reabrir solo las puertas afectadas y las posteriores.

Identificar de forma inequívoca:

| Campo | Contenido necesario |
|---|---|
| Empresa e instrumento | Nombre legal, ticker, mercado y clase de acciones |
| Corte | Fecha de investigación y último período financiero publicado |
| Modelo | Año base estimado o realizado, horizonte, método y versión |
| Convenciones | Moneda, unidad, calendario fiscal, split y acciones básicas/diluidas |
| Referencia bursátil | Precio, fecha, fuente y ajuste pertinente |
| Evidencia | Fuentes primarias identificadas y fechas de acceso |

El precio de referencia de la tesis y la última cotización de seguimiento son objetos distintos. Actualizar una cotización no recalcula silenciosamente los CAGR de un modelo histórico.

### Jerarquía documental

Preferir estados oficiales y documentos del regulador; después relaciones con inversores, comunicados, llamadas de resultados, documentación contractual y de producto. Las fuentes secundarias sirven para localizar o cuestionar afirmaciones. Una publicación en redes sociales es una señal a investigar, no una prueba financiera.

Leer primero los originales archivados en el corpus. Las actualizaciones autorizadas se contrastan con sus fuentes oficiales y se incorporan al índice con fecha y localizador. Una captura, resultado de buscador o resumen no sustituye el documento que contiene el dato. Si falta evidencia, registrar la laguna y su materialidad. No inventar una precisión que la fuente no ofrece.

## 3. Cinco puertas secuenciales e independientes

El analista produce un candidato; otro revisor comprueba el contenido y registra un dictamen sobre una versión exacta. La investigación puede avanzar en paralelo, pero la ratificación y la promoción siguen el orden G01 → G02 → G03 → G04 → G05. Los revisores deben poder acceder a la evidencia, reproducir los cálculos materiales y cuestionar las hipótesis, no limitarse a aceptar el resumen del autor.

Cada dictamen incluye alcance, versión del informe/modelo, fuentes consultadas, comprobaciones realizadas, hallazgos, reservas, estado y motivo de la decisión. Estados de puerta: pendiente; rechazada; aprobada con reservas delimitadas; aprobada. Una reserva no dispensa de una omisión material sin explicar por qué su resolución es compatible con el dictamen.

### G01 · Documentación

Comprobar identidad y corpus suficiente para el negocio analizado: historia anual, trimestres recientes, llamadas relevantes, presentaciones, gobierno y compensación, estructura de capital y contratos materiales. La cobertura se evalúa por relevancia y períodos, no por contar archivos duplicados.

Todo dato publicado tendrá una fuente localizable. Registrar denominación, período, unidad, página, tabla o sección, URL pública y fecha de acceso; conservar hash cuando se archive una copia. Para una serie calculada, conservar además transformación y observaciones de partida. La falta de un documento crítico impide cerrar la puerta; una ausencia no crítica se documenta con su efecto.

#### G01 · Desglose operativo para seguimiento

Los doce apartados concretan la ejecución documental y el seguimiento por empresa; no constituyen nuevas puertas ni sustituyen el criterio de materialidad y el dictamen independiente.

| ID | Apartado | Evidencia y criterio de trabajo |
|---|---|---|
| G01.01 | Identificación y perímetro | Fijar emisor, ticker, mercado, clase de acción, moneda, cierre fiscal, fecha de corte, último período, año base, horizonte y referencia bursátil fechada o su laguna explícita. |
| G01.02 | Recuperación de tesis anteriores | Inventariar tesis, modelos y originales previos; registrar afirmaciones conservadas, corregidas, invalidadas o pendientes de verificar. No heredar automáticamente conclusiones. |
| G01.03 | Informes anuales (10-K) | Localizar, archivar y revisar los informes anuales y sus enmiendas materiales; cubrir hasta cinco ejercicios cuando estén disponibles y justificar las lagunas. |
| G01.04 | Informes trimestrales (10-Q) | Localizar, archivar y revisar los trimestres pertinentes, incluido el último publicado; conciliar períodos, definiciones y posibles reexpresiones. |
| G01.05 | Comunicados de resultados (8-K) | Recuperar comunicaciones de resultados y anexos materiales; contrastar estados, cifras, fechas y previsiones con los informes oficiales. |
| G01.06 | Presentaciones a inversores | Recopilar presentaciones de resultados, estrategia y acontecimientos materiales; identificar su fecha, versión, diapositivas y afirmaciones relevantes. |
| G01.07 | Transcripciones de resultados y Q&A | Recuperar llamadas relevantes, incluidas preguntas y respuestas; identificar procedencia y contrastar con el audio oficial cuando sea necesario. Registrar ausencias y alcance. |
| G01.08 | Guidance y cumplimiento histórico | Registrar metas iniciales, revisadas, vigentes y vencidas, y resultados comparables por período, unidad y perímetro; cuantificar desviaciones y dejar constancia de las limitaciones. |
| G01.09 | Gobierno corporativo y directivos | Recopilar proxies, información de cargos, trayectoria, propiedad, derechos de voto, remuneración e incentivos. La evaluación cualitativa se desarrolla en G02. |
| G01.10 | Estructura de capital y financiación | Reunir documentación de caja, deuda, vencimientos, ampliaciones, recompras, preferentes, convertibles, opciones y otros derechos; conciliar sus fechas y perímetros. |
| G01.11 | Adquisiciones, contratos y hechos relevantes | Recuperar acuerdos, documentación regulatoria, contratos y acontecimientos materiales, incluidas novedades hasta la fecha de corte; distinguir anuncios, condiciones y hechos consumados. Reunir también series históricas y previsiones externas por mercado, con fecha de disponibilidad, unidad, cobertura y evidencia contraria. |
| G01.12 | Auditoría documental independiente | Verificar suficiencia, materialidad, cobertura y trazabilidad del corpus; resolver omisiones críticas y registrar reservas delimitadas y dictamen independiente vinculado a la versión exacta. |

Distinguir documentación localizada, archivada, revisada y ratificada. La cobertura se evalúa por relevancia y períodos, sin duplicar documentos. No convertir la proporción de apartados avanzados en un porcentaje de completitud certificado. La ausencia crítica impide el cierre; las reservas no críticas deben quedar delimitadas y sometidas a revisión independiente. El análisis económico y cualitativo de la evidencia se desarrolla en G02 y G03 según corresponda.

### G02 · Negocio, equipo directivo y competencia

Explicar clientes, productos, cobro, recurrencia, segmentos, geografías, precios y volúmenes, adquisición de clientes y uso de capital, distinguiendo lo divulgado de lo inferido. Cada motor material debe conectar una causa observable con ingresos, márgenes, reinversión, financiación o valor por acción.

**Equipo directivo y gobierno son obligatorios:** nombres y cargos actuales con fecha; antigüedad y experiencia verificable; responsabilidades; control accionarial y derechos de voto; compensación e incentivos; dilución; historial de guidance frente a resultados; decisiones de inversión, adquisiciones, recompras y financiación; sucesión y riesgos de gobierno. Comparar incentivos con creación de valor por acción, sin asumir que una participación elevada garantiza buena gestión. Distinguir valor de concesión, remuneración realizada, opciones no ejercidas, participación económica y poder de voto. No fabricar puntuaciones personales ni deducir fraude de una acusación no probada.

**Mercado y competidores son obligatorios:** identificar rivales y sustitutos pertinentes por producto, cliente, geografía y canal; comparar propuesta, distribución, acceso a insumos, precio cuando sea comparable, integración, escala y ventajas demostradas. Separar proveedores, distribuidores y competidores; una empresa puede desempeñar varios papeles. No sumar mercados que se solapan ni confundir ventas del fabricante con ingresos del intermediario. Las cuotas, TAM, márgenes y unit economics solo se cuantifican con una definición y evidencia adecuadas. Cuando no se publiquen, explicar la limitación y qué señal observable permite evaluar la posición competitiva.

Entregables mínimos: mapa causal del negocio, matriz de competidores, evaluación del equipo directivo, historial de guidance, mapa de asignación de capital y registro de drivers/limitaciones. Un apartado genérico que solo enumere sectores o nombres no cumple el requisito.

#### Cobertura mínima explícita, transversal a los trece capítulos

- Marco estratégico: PESTEL y cinco fuerzas de Porter para el entorno externo; Canvas y Sankey de actividad (2.1) para comprender el modelo; MOAT y VRIO para el análisis interno; DAFO y CAME como síntesis que conecte los hallazgos materiales con las hipótesis financieras. Evaluar la estrategia real de la dirección sin atribuirle propuestas del analista. Exigir tabla por directivo (6.1) y tabla por empresa/directivo comparable (6.2) para los rivales materiales, con fuentes, fechas y N/D cuando corresponda. En 9.11 calcular alfa de Jensen, beta y exceso de rentabilidad histórica con benchmark y tasa libre de riesgo compatibles; en 9.12 evaluar la fuente de alfa potencial sin convertir el retorno absoluto en alfa.

Antes de ratificar G02 y volver a comprobar en G04, el revisor deja constancia de la cobertura material de los siguientes puntos. La profundidad se adapta al sector y a la antigüedad de cotización, no se elimina un punto sin explicar su inaplicabilidad o laguna.

- Negocio e ingresos: historia y modelo, crecimiento comparable y adquirido (incluidas aperturas cuando sean materiales), precios frente a volúmenes, mix de productos/geografías, recurrencia, estacionalidad, sensibilidad al ciclo y episodios de deterioro histórico. Diferenciar crecimiento orgánico publicado de estimaciones de analista y conciliar adquisiciones y moneda.
- Rentabilidad y caja: evolución de márgenes y apalancamiento operativo; causas de contracción relevante; comparación sectorial sobre denominadores compatibles; rentabilidad por segmento si se divulga; conversión de caja, capital circulante, mantenimiento frente a expansión, ROIC y retorno incremental del capital. Analizar deterioros contables materiales e inversiones que no han alcanzado su objetivo.
- Fortaleza financiera: caja disponible y restringida, deuda neta, apalancamiento, coste y tipo de interés, vencimientos, covenants, finalidad de deuda y capacidad de cubrir obligaciones con caja y flujos. No calcular ratios sin significado económico cuando el denominador sea negativo o inapropiado.
- Dirección: evaluar ejecutivos y consejo materialmente relevantes, verificando trayectoria, decisiones anteriores, rotación, sucesión, operaciones vinculadas y posibles conflictos. Contrastar registros públicos de sanciones, fraude, litigios o insolvencias de compañías anteriormente gestionadas; distinguir acusación, hecho probado, responsabilidad individual y resultado. Registrar fuentes y límites de búsqueda, no inferir ausencia absoluta de antecedentes. Comparar remuneración anual, valor de participación económica, derechos de voto e incentivos de largo plazo cuando existan datos compatibles; explicitar fecha, precio, acciones y tratamiento de opciones. Evaluar estrategia y ejecución contra resultados.
- Mercado: definir perímetro y crecimiento histórico/esperado de cada mercado pertinente, concentración, cuotas y su evolución cuando haya evidencia comparable. Separar mercado total, mercado accesible y captura económica de la empresa; no fabricar cuotas de rivales privados. Comparar crecimiento, márgenes, retorno sobre capital, deuda, múltiplos y capacidades de distribución cuando la contabilidad y el período sean comparables. Evaluar durabilidad de intangibles, costes, escala, costes de cambio, efecto red y posibilidad de sustitución o réplica.
- Riesgos: concentración de clientes y proveedores, regulación, disrupción, litigios, fraude y calidad contable, exposición geográfica y de divisas, incluida hiperinflación si procede. Conectar riesgos con variables del modelo y condiciones verificables de invalidación.

Cada punto debe llevar evidencia localizada, una conclusión condicionada o una declaración de ausencia con efecto sobre la confianza. La etiqueta «no disponible» no acredita automáticamente la cobertura de una cuestión material. Ninguna omisión material puede aprobarse por el mero hecho de aparecer en un índice.

#### G02 · Desglose operativo para seguimiento

Este índice agrupa obligaciones ya definidas en la puerta y en las reglas transversales. No altera los criterios de decisión, la versión analítica ni la independencia del revisor.

| ID | Apartado | Evidencia y criterio de trabajo |
|---|---|---|
| G02.01 | Modelo de negocio y clientes | Describir productos, clientes, precios, volúmenes, recurrencia, segmentos, geografías y motores causales; incluir Canvas y Sankey de actividad. |
| G02.02 | Mercado y análisis externo | Identificar la fase del sector, los cambios tecnológicos o regulatorios y su efecto en volumen, precios y márgenes. Separar demanda total, accesible y capturable por negocio y documentar rivales, concentración, PESTEL y Porter. Proyectar hasta la salida o acotar la laguna. Estimar antes de valorar tres múltiplos sectoriales al horizonte por mercado y explicar su diferencia frente a la historia y al nivel actual. |
| G02.03 | Competidores y sustitutos | Construir la matriz por vertical, cliente y canal; comparar capacidades, precio, escala, márgenes y equipos directivos cuando sean comparables. |
| G02.04 | Ventajas competitivas y análisis interno | Evaluar MOAT y VRIO, activos, escala, intangibles, costes de cambio, efecto red y posibilidad de sustitución o réplica. |
| G02.05 | Economía histórica y fortaleza financiera | Explicar ingresos orgánicos y adquiridos, precios y volúmenes, márgenes, caja, ROIC, deuda, vencimientos y necesidades de capital. |
| G02.06 | Equipo directivo, gobierno e incentivos | Evaluar trayectoria, responsabilidades, propiedad y voto, remuneración, sucesión, antecedentes verificables, conflictos y decisiones de los responsables. |
| G02.07 | Ejecución del plan y asignación de capital | Contrastar el guidance anual y plurianual, inversión y adquisiciones con resultados; cerrar 6.6 con direction_verdict y vincular cada conclusión a 9.1. |
| G02.08 | Síntesis estratégica, drivers y riesgos | Integrar DAFO y CAME; conectar evidencia, limitaciones, catalizadores y riesgos materiales con las variables de la valoración. |
| G02.09 | Revisión cualitativa independiente | Comprobar el mapa causal, matriz competitiva, evaluación directiva, asignación de capital y cobertura material; registrar dictamen, argumentos contrarios y reservas. |

### G03 · Valoración, financiación y trazabilidad numérica

Para cada hipótesis anual, explicar historia, guidance o consenso si existe, criterio causal, rango defendible, valor elegido y sensibilidad. Una extrapolación no se convierte en hecho por figurar en una hoja de cálculo.

G02 fija por idoneidad económica el método principal. G03 concilia flujo normalizado, múltiplo equivalente, puente de valor de empresa a capital y valor por acción. Bancos, aseguradoras, REITs u otros sectores con una estructura económica diferente requieren adaptación explícita antes de aplicar fórmulas industriales.

Controles obligatorios:

- Reconstruir ingresos, EBIT, impuestos, amortización, inversión, capital circulante, FCF y financiación con tablas anuales y fórmulas explícitas.
- Conciliar FCF normalizado MIDAS, flujo de caja operativo menos inversión en efectivo y FCFF económico, indicando diferencias de definición y alcance.
- Separar coste de SBC, emisión de acciones, recompra y liquidación de instrumentos. No aplicar dos veces el mismo coste o contabilizar simultáneamente deuda y conversión de una obligación.
- Cuando sea material, proyectar caja, vencimientos, restricciones, nueva deuda, capital, comisiones y acciones por fecha. Un déficit sin financiación disponible es una trayectoria no financiada; una pérdida total exige una hipótesis específica sobre reestructuración y recuperación del accionista.
- En 9.4 conservar las dos gráficas obligatorias `sales_price_indexed` y `sales_multiple_overlay` y la tabla `sales_market_history`, con la misma serie trimestral LTM y cierres posteriores a cada publicación, cinco años cuando sea posible, cálculos, fechas y fuentes reproducibles. Evaluar divergencia ventas/precio, variación por acción, P/S y EV/ventas, dispersión y múltiplo implícito de cada escenario; ligar la explicación a 9.5–9.7, MIDAS y DCF. Una compresión no acredita infravaloración ni reversión a la media. No anticipar datos, mezclar divisas, sumar derechos dos veces ni esconder lagunas.
- Mostrar los datos históricos de múltiplos sobre denominadores homogéneos, observaciones válidas y excluidas, dispersión y limitaciones. Las anclas estadísticas son una referencia, no probabilidades ni escenarios completos. Una muestra de dos años no permite fingir calibración robusta.
- Contrastar pares realmente comparables. Si no existen datos homogéneos, documentar una excepción limitada y sostener el juicio económico; no rellenar comparables ficticios.
- Justificar cada ajuste desde el ancla histórica o sectorial hasta el múltiplo terminal; no retrocalcularlo desde el precio deseado. Separar sensibilidad del múltiplo y escenarios operativos completos.
- Contrastar con descuento de flujos u otro control independiente. Comparar métodos en la misma fecha y con caja/deuda/acciones coherentes; no promediar precios presentes y futuros. Una discrepancia material permanece visible.
- Reproducir resultados con precisión completa y redondeo de presentación separado. Comprobar moneda, unidad, fiscalidad, split, acciones, fecha y horizonte efectivo.

Fórmulas mínimas, adaptadas a la convención explícita del modelo:

`Ingresos_t = Ingresos_(t−1) × (1 + crecimiento_t)`

`EBIT_t = Ingresos_t × margen_EBIT_t`

`Valor_capital = Valor_empresa + caja_excedentaria − deuda − otros_derechos_prioritarios`

`Precio_objetivo = Valor_capital / acciones_compatibles_con_el_escenario`

`CAGR = (Precio_objetivo / precio_referencia)^(1/N) − 1`

`Precio_para_r = Precio_objetivo_base / (1 + r)^N`

En la comparación homogénea de Google Sheets utilizar N = 5 tanto para cada método como para el objetivo de la tesis a cinco años. En el informe y la entrada por fechas definir N mediante las fechas y la convención temporal. Mostrar ambas lecturas juntas si el intervalo difiere y comprobar que con el mismo precio inicial, objetivo y plazo el retorno coincide antes de redondear. Explicar dividendos y distribuciones si forman parte del retorno. Los cálculos de capitalización y descuento no sustituyen un modelo de caja si hay restricciones de liquidez.

Todos los resultados públicos deben formar parte de un modelo o registro reproducible accesible públicamente. Incluye inputs y cálculos intermedios suficientes, no solo el target final. Cada número del informe debe quedar clasificado y localizado conforme al estándar editorial.

#### G03 · Desglose operativo para seguimiento

Este índice agrupa obligaciones ya definidas en la puerta y en las reglas transversales. No altera los criterios de decisión, la versión analítica ni la independencia del revisor.

| ID | Apartado | Evidencia y criterio de trabajo |
|---|---|---|
| G03.01 | Base económica y supuestos | Fijar sector, método, año base, horizonte, unidades y fuente de cada input. Justificar rango, valor elegido y sensibilidad; no partir de un precio deseado. |
| G03.02 | Proyecciones de actividad y resultados | Proyectar volumen, precios, ingresos, EBIT, impuestos, costes y amortización; enlazar el plan vigente y sus desviaciones justificadas. Conciliar cada año y negocio con 3.7, 3.8 y 3.15. Separar el efecto del mercado a cuota constante de la captura adicional y contrastar capacidad, precios, mezcla e inversión. |
| G03.03 | Flujos de caja y reinversión | Conciliar FCF normalizado MIDAS, CFO menos CapEx y FCFF económico; separar mantenimiento, crecimiento, circulante y retorno del capital. |
| G03.04 | Financiación, continuidad y derechos | Proyectar liquidez, vencimientos, restricciones, nueva deuda y emisiones por fecha; conciliar SBC, recompras, convertibles, dilución y derechos sin doble conteo. |
| G03.05 | Historia de mercado y divergencia | Construir series y gráficos de ventas LTM, precio, múltiplos y caja de 9.4 con fechas y denominadores homogéneos; medir divergencia y dispersión sin anticipar información. |
| G03.06 | Método económico y múltiplo de salida | Seleccionar la ruta económica con evidencia previa al resultado; justificar comparables, anclas, ajustes, reinversión y duración. Adaptar el método al sector. Separar la ejecución de la prima de salida. Identificar qué ventaja puede persistir y evitar computarla dos veces. Derivar el múltiplo del emisor desde cada referencia sectorial futura y justificar también una prima nula o un descuento. |
| G03.07 | Escenarios y efecto de la dirección | Construir Bear, Base y Bull operativos, financiables o con estrés explícito. Calcular direction_effect y direction_path con un contrafactual controlado. En 9.10.1, distinguir el éxito extraordinario del Bull y del plan, y documentar sus condiciones o el motivo para dejarlo sin cifra. |
| G03.08 | Contraste independiente de valoración | Aplicar DCF u otro contraste adecuado; conciliar fechas, flujos, caja, deuda y derechos, manteniendo visibles discrepancias materiales. |
| G03.09 | Precio por acción, CAGR y entrada | Conciliar EV/equity y derechos; calcular precio objetivo, retorno por fechas, lectura a cinco años y entrada al 15 %; distinguir dividendos cuando correspondan. |
| G03.10 | Trazabilidad y revisión cuantitativa independiente | Publicar datos, hipótesis, fórmulas, cálculos intermedios y unidades de todas las cifras; reproducirlos y registrar el dictamen independiente. |

#### 9.10.1. Éxito extraordinario

En cada alta o revisión, G03.07 estudia por separado cómo podría la empresa superar el escenario alcista. Definir primero el mecanismo económico, su escala, la evidencia y el plazo. Contrastar límites de mercado, capacidad, competencia y coste de adquisición o prestación. Recalcular la reinversión, los flujos y los derechos del accionista antes del precio. Un plan de la dirección, un máximo de la matriz de sensibilidad o una prima arbitraria sobre Bull no acreditan el caso.

G04.04 busca evidencia contraria, retira la mejora decisiva y prueba la falta de capital. G05.03 reproduce precio y CAGR con la misma referencia y horizonte que 9.8, comprueba los datos sin redondear y coteja el motivo o el resultado en todas las salidas. Se registra una conclusión explícita incluso cuando el caso carece de base. Las cinco puertas y la independencia del revisor se mantienen. El nuevo requisito no amplía el alcance de dictámenes históricos.

### G04 · Revisión adversarial y omisiones

Un revisor independiente intenta refutar la tesis: comprueba omisiones de productos, competidores, directivos, riesgos, contratos y capital; contrasta afirmaciones antiguas; busca doble conteo, mezcla de períodos, comparables sesgados y supuestos que sostengan artificialmente el resultado. Revisa expresamente las diferencias entre valoración principal y controles, la viabilidad financiera y las reservas de las puertas anteriores.

Verificar en G04 la identidad ventas × P/S ÷ acciones cuando sea aplicable, el puente EV/equity, alineación publicación/cotización, las hipótesis de márgenes y dilución, y que las gráficas de 9.4 informen realmente la elección de múltiplos sin sesgo de retrospectiva ni extrapolación mecánica.

Clasificar cada hallazgo como material pendiente, limitación explícita de seguimiento, no material con motivo o ya cubierto. Una omisión material sin resolver impide certificar completitud. La falta de datos privados que la empresa no publica no exige inventarlos: puede resolverse mediante una limitación transparente, un rango o una conclusión más restringida si el juicio resultante es defendible.

#### G04 · Desglose operativo para seguimiento

Este índice agrupa obligaciones ya definidas en la puerta y en las reglas transversales. No altera los criterios de decisión, la versión analítica ni la independencia del revisor.

| ID | Apartado | Evidencia y criterio de trabajo |
|---|---|---|
| G04.01 | Omisiones y evidencia contraria | Buscar riesgos, catalizadores, productos, contratos, competidores y directivos omitidos; contrastar afirmaciones históricas, fuentes y reservas. |
| G04.02 | Coherencia de datos y cálculos | Comprobar períodos, monedas, unidades, derechos, doble conteo y puente EV/equity; reproducir identidades económicas y cifras materiales. |
| G04.03 | Hipótesis, mercado y múltiplos | Refutar crecimiento, márgenes, comparables, divergencias, duración y selección de múltiplos; detectar sesgos retrospectivos y supuestos orientados al precio. Cuestionar tanto la aceleración como el frenazo. Probar pérdida de cuota en un mercado alcista, nueva demanda accesible y múltiplo distinto a ventas constantes. Comprobar si se perdió evidencia entre revisiones. Recalcular sin prima propia y sin cambio de múltiplo sectorial. Contrastar la selección de pares y la persistencia. |
| G04.04 | Estrés operativo y financiero | Perturbar ingresos, costes, margen y tasa en ambos sentidos. Probar continuidad, liquidez, financiación y derechos. En 9.10.1, retirar la mejora decisiva, contrastar sus límites y repetir el cálculo sin financiación adicional. |
| G04.05 | Pruebas de límites y elegibilidad | Probar datos ausentes, denominadores o flujos nulos y negativos, pérdida de financiación y cambios independientes del contraste; bloquear salidas sin continuidad. |
| G04.06 | Reproducción en motor y hoja nativa | Repetir pruebas en ambos, restaurar inputs y fórmulas y verificar que se reproduce el resultado inicial; contrastar dirección y valoración. |
| G04.07 | Resolución de hallazgos | Clasificar material pendiente, limitación explícita, no material justificado o cubierto; corregir y volver a comprobar omisiones críticas. |
| G04.08 | Dictamen adversarial independiente | Registrar alcance, versión, pruebas, hallazgos y reservas. Ninguna omisión material sin resolver permite certificar completitud. |

### G05 · Informe y publicación

Comprobar los trece capítulos fijos y sus subepígrafes, todas las tablas con las columnas mínimas, las gráficas y su ubicación exacta conforme a Metodología, contenido sustantivo, legibilidad, fuentes, registro numérico íntegro, modelo reproducible público y equivalencia de web/PDF. Auditar todas las apariciones de cifras, incluidos gráficos y destacados, contra el registro de evidencia y cálculo. No basta verificar los tres precios objetivo.

Revisar el documento renderizado completo, sus tablas, fórmulas, escalas, cortes, enlaces y advertencias. El dictamen identifica los archivos aprobados. Tras publicar con la autorización aplicable, comprobar los bytes/datos servidos y la navegación del lector. Un despliegue exitoso no sustituye esa comprobación.

#### G05 · Desglose operativo para seguimiento

Este índice agrupa obligaciones ya definidas en la puerta y en las reglas transversales. No altera los criterios de decisión, la versión analítica ni la independencia del revisor.

| ID | Apartado | Evidencia y criterio de trabajo |
|---|---|---|
| G05.01 | Estructura y cobertura de la tesis | Cotejar en ambos sentidos el orden y la jerarquía del contrato con la web y el PDF. Verificar columnas, series, fórmulas, fuentes, localizadores, motivos de no aplicación y autorizaciones. Bloquear toda diferencia sin resolver. |
| G05.02 | Trazabilidad de cifras y referencias | Auditar todas las apariciones numéricas, incluidos destacados y gráficas, frente a datos, hipótesis, fórmulas, fuentes y registro reproducible público. |
| G05.03 | Modelo nativo y paridad de resultados | Verificar recálculo y restauración en Google Sheets. Comparar motor, official_exit, price_reconciliation, fechas, unidades y derechos con la ficha y los informes. Comprobar el epígrafe 9.10.1 entre 9.10 y 9.11 en la web y el PDF, su cálculo en la hoja oficial y el enlace directo desde la tabla. Conciliar la fila y el CSV, incluido el motivo si falta una cifra. Cotejar la previsión de mercado y las ventas de cada negocio con 9.1, 9.4, la ficha y los modelos. Una laguna material sin acotar impide publicar. Verificar el sector futuro de 3.8, el ajuste propio de 9.4.6 y su efecto aislado por acción. |
| G05.04 | Edición, identidad y legibilidad | Bloquear toda tesis nueva o revisada que se aparte de la plantilla de HIMS. Comprobar la portada de una página, sus cinco accesos, el índice, las dos columnas justificadas en los trece capítulos, el medianil de 6 mm en A4, las cabeceras, las marcas y la paginación. Verificar tablas y fórmulas, gráficos, escalas, advertencias y fuentes. Probar escritorio, móvil e impresión. Vincular el dictamen independiente a los archivos exactos y comprobar de nuevo el paquete final. |
| G05.05 | Privacidad y archivo de entregas | Comprobar la cuenta propietaria institucional, formato nativo, permisos, denegación anónima y enlaces privados correctos; conservar versiones anteriores. |
| G05.06 | Dictamen independiente y autorización | Identificar versión exacta, reservas y aprobación de puertas secuenciales; publicar solo tras autorización aplicable. No convertir revisión editorial en aprobación analítica. |
| G05.07 | Verificación en producción | Contrastar los datos y archivos realmente servidos, enlaces, rutas, navegación y equivalencia de ficha, web, PDF y hoja; un despliegue verde no basta. |
| G05.08 | Registro de cambios y seguimiento | Conservar historial, evidencias de publicación, límites y próxima revisión; reabrir puertas afectadas por resultados nuevos o errores materiales. |

## 4. Estados y revisiones

La investigación iniciada, una valoración reproducible, la ratificación de cinco puertas y una publicación verificada son estados distintos. Toda etiqueta debe indicar versión, fecha y reservas. Completa no significa compra, acierto futuro ni ausencia de incertidumbre.

Una tesis histórica conserva su fecha y su auditoría anterior. Al adoptar este estándar, evaluar de nuevo su cobertura: pendiente de evaluar, con lagunas o conforme a la nueva versión. Un encabezado añadido, un campo booleano o un test de estructura no certifican contenido. Cuando falte un capítulo, conservar el epígrafe con una explicación visible y el estado pendiente; no otorgar cumplimiento nuevo por herencia.

Reabrir G02 si aparece una omisión material de dirección o competencia; G03 si faltan cálculos o cambia una hipótesis decisiva; G04 y G05 cuando el cambio afecte sus conclusiones o la entrega. Conservar actas previas como historia, sin reescribir lo que se conocía entonces.

## 5. Qué puede automatizarse

Un validador puede comprobar IDs y orden de capítulos, campos requeridos, existencia de fuentes y fórmulas, integridad de referencias, unidades, reproducción de resultados, tolerancias de redondeo y correspondencia de tablas/gráficas. No puede decidir por sí solo si un competidor es pertinente, una directiva ejecuta bien o una hipótesis es económicamente razonable.

El contrato de validación descrito debe implementarse y probarse en código. Hasta que exista esa evidencia, se trata de un requisito metodológico y una revisión manual; no afirmar que un bloqueo automático está operativo por haber escrito estas reglas.

## Entrega privada y mapa de valoración

Aplicar la sección «Entrega de la valoración por empresa» de [la plantilla de evidencia](THESIS_ARTIFACT_TEMPLATE.md#entrega-de-la-valoración-por-empresa) en cada nueva edición. Conservar la tesis pública íntegra en HTML y enlazar su PDF y hoja nativa de Google Sheets de valoración de acceso exclusivo de la cuenta propietaria en Drive. En caso de conflicto con una referencia anterior a la distribución de archivos, prevalece esta forma de entrega. Una ficha de seguimiento sin tesis completa no lleva hoja de valoración. En cada entrega distinguir qué se ha podido reproducir y qué permanece como dato de una edición histórica.

## Decisión de salida en 9.4 · 2026-12-13.1

1. G01 y G02. Archivar el original institucional, formulario, localizador, cifras, unidad, corte, fecha de divulgación y cierre posterior con acciones compatibles. Reconstruir ejercicio más acumulado menos comparable. Documentar cada ajuste y conciliar los tres flujos según el estándar.
2. G03. Antes de fijar la salida, contrastar gráficas A, B y C, mediana y media válidas, actual, pares y dos bandas del 20 %. Cuantificar ventas, caja, cotización y deuda por separado. Entregar la sensibilidad y su efecto en la decisión con un motivo para cada exclusión. Las discrepancias sustanciales reabren G03 y quedan registradas con ambos resultados.
3. G04. Otro revisor debe reproducir el puente de acciones, opciones y convertibles, buscar adelanto de información, sesgos de supervivencia, outliers, distorsión fiscal y concentración en pocos ejercicios. Debe proponer y probar una hipótesis rival y comprobar que el mismo factor no reduce tres veces la valoración.
4. G05. En framework_coverage.cash_review declarar timing, reconciliation, sample, divergence, terminal_choice, countercase, double_count y delivery como observaciones verificables. Incluir sensitivity_refs con selected, current, median, mean, peers, down20 y up20. Validar fuentes agrupadas al principio y al final respectivamente, gráficos, cálculos, permisos privados y localizadores de web, PDF y hoja 9.4. Un dato ausente se explica. Para omitir un elemento obligatorio por incompatibilidad sectorial aplicar la excepción del estándar.

## Selección de la salida sin objetivo previo · Archivo 2026-12-13.2

Esta regla sustituye el uso de factores fijos de persistencia. El esquema de 9.4 se conserva. El algoritmo y sus pruebas están en [la selección](../src/thesis-choice.mjs) y [el control de independencia](../tests/thesis-cash.test.mjs).

1. G01 reconstruye a cada publicación las cuentas disponibles, el primer cierre posterior, títulos y deuda. La fila REF sirve para comparar. Se excluye de la estimación. Se declaran las definiciones de impuestos, SBC, circulante, mantenimiento, perímetro, divisa y fecha fiscal.
2. G02 identifica qué puede persistir. Los capítulos 2 a 4 determinan comparabilidad, ventaja y competencia. Los capítulos 5 y 6 aportan márgenes, conversión, retorno incremental y asignación del capital. Los capítulos 7 y 8 especifican qué evidencia invalida la hipótesis. No asignar pesos automáticos al PESTEL ni a una ventaja sin contrastar.
3. G02 registra régimen, justificación causal, hipótesis, horizonte y regla de selección. G03 comprueba su huella antes de calcular y declara el conocimiento previo en revisiones. Aceptar solo datos operativos, series y supuestos identificables. El selector desconoce el coste de entrada del inversor, el objetivo, el precio anterior de salida y la rentabilidad deseada. La cotización de cada cierre histórico forma parte del EV de esa observación. En 9.4 se resuelve el múltiplo o el valor del negocio. En 9.5 se saldan deuda y derechos al precio resultante. Después se calculan CAGR, entradas, contraste entre métodos, sensibilidad y conciliación con la edición previa.
4. Si se estima persistencia histórica utilizar parejas positivas y homogéneas con la misma distancia temporal que la proyección. Separar el efecto del EV del efecto del denominador. Informar número de parejas, independencia, solapamiento, dispersión, cambio de régimen, exclusiones y prueba fuera de muestra si existe. Una sola pareja a un año no permite extrapolar cinco años. Si la evidencia falla, omitir la prima no demostrada y exponer el supuesto alternativo con su rango. No confundir retención de clientes con retención del múltiplo.
5. G04 recalcula sin conocer el resultado, excluye extremos, comprueba cambio de régimen, sensibilidad de tipos, vida económica, financiación, derechos y comparabilidad. Evalúa el precio de equivocarse y qué flujo o rentabilidad exigiría la regla retirada. Las sensibilidades estáticas mantienen la financiación, por lo que un cambio en capex que genere déficit requiere una trayectoria financiera completa. Donde no exista continuidad se deja sin precio. No se penaliza dos veces el mismo riesgo.
6. G05 verifica que borrar o alterar el valor previo deja el resultado invariante y que variar una entrada pertinente sí afecta a la decisión. Conciliar 9.4, puente, resumen, seguimiento, conclusión, libro y PDF. Verificar los bytes privados y su titular. Conservar actas y versiones anteriores, con sus alcances y reservas. Los resultados son escenarios al corte, sin cotizaciones nuevas ni garantías de retorno.

### Regla documentada por emisor

| Caso y evidencia | Regla y límite |
|---|---|
| HIMS. Última caja negativa, ningún par positivo a cinco años, retorno incremental FY25 del 7,52 % sobre capital estrecho. | Se conserva el modelo operativo y de financiación hasta 2031. A partir de 2032 se capitaliza la capacidad estacionaria de un negocio en continuidad. Se reabre si las cohortes y la remuneración de capital nuevo acreditan una ventaja sostenible. |
| ADBE. Los cuatro últimos cierres tras resultados quedan bajo la mediana de los cuatro ejercicios anteriores a FY25. | Mediana de un año de publicaciones para cubrir estacionalidad con el nuevo régimen. Quitar el efecto del interés antes de aplicar EV. Contraste condicionado por financiación y recompras. |
| CAT. Cinco intervalos fiscales industriales positivos con oscilación de pedidos. | Mediana de cierres fiscales, una observación por año. Filial a libros una sola vez. No sumar recorte discrecional por inversión. Cinco años no garantizan cubrir un ciclo. |
| PLTR. Margen previsto superior al historial y varios flujos no positivos. | Descontar cinco años de caja por título con transición de crecimiento y margen, más residual. La SBC permanece en EBIT. El 1 % anual de emisión adicional es un estrés alternativo, separado de esa compensación. Se mantiene la conversión y se somete a estrés. La persistencia implícita exige ejecución comercial. |
| MSFT y META. Inversión superior a reposición, con infraestructura y compromisos de varios años. | Separar flujos explícitos y residual descontados al horizonte. EV sobre flujo normalizado es un resultado. Revisar ambas partes si cambian vida útil o rendimientos. |
| SYM. Anticipos de proyectos y aceptación industrial. | Conservar el descuento con reinversión mínima. Separar caja, derechos y warrant al precio implícito. |
| NAUT. Lanzamiento condicionado, sin observaciones positivas. | Flujo posterior a la transición sobre tasa menos crecimiento, menos inversión de transición, más caja y menos derechos. No atribuirle un múltiplo comercial de FCF de 2031. |

Son políticas específicas de los cortes indicados. Una empresa nueva requiere justificar su ruta y sus límites. Una regla que pierde validez exige una nueva decisión, no una vuelta automática al múltiplo previo.

### HIMS · trazabilidad del supuesto retirado

En [los datos históricos](../research/hims/framework-2026-12-08.3/edition/evidence/workpapers/historical_extension_inputs.json), derivación anual de FY24 y FY25, el NOPAT pasa de 46,42725 a 79,20975 y el capital invertido de 176,465 a 612,173 MUSD. La variación de NOPAT dividida entre capital añadido mide un único intervalo y es sensible a adquisiciones. A cierre del último LTM el flujo normalizado vuelve a ser negativo. No existe calibración quinquenal.

Usar los [inputs operativos](../research/hims/framework-2026-12-08.3/edition/evidence/workpapers/G03_IDC_DCF_RECONSTRUCTION_2026-12-10.json) y el calendario de deuda de 9.3. El flujo estacionario conserva reposición y SBC. Sin expansión tampoco aumenta el circulante. Se elimina el ahorro fiscal temporal de amortización adquirida. No se libera capital de golpe ni se perpetúa la deducción. En millones de USD,

$$F_* = F_N+\Delta CC-\tau A,\qquad M=\frac{F_*}{r F_N},\qquad EV=M F_N.$$

La tasa del activo de 12 % procede del centro del contraste de 9.6. Es una hipótesis preexistente. Mostrar 10 % y 14 %, además del DCF con transición. La continuidad nominal desde 2032 es un caso condicionado de madurez. La persistencia equivalente se calcula al final,

$$p_{\rm equiv}= \frac{EV}{\overline{M}_{\rm FY}\,FCFF_{2031}}.$$

No introducir ese cociente de vuelta en la valoración. La prueba inversa del 50 % exige un EV de 5.450,08 MUSD y 654,01 MUSD anuales al 12 %, frente a 340,97 MUSD sostenibles en el caso central. La alternativa con crecimiento requiere reconstruir inversión y financiación antes de acreditar una prima.

## Edición 2026-12-13.3 · De la evidencia al valor

Este apartado rige los nuevos análisis y sustituye los atajos incompatibles de las versiones anteriores. El expediente de 9.4.2 se conserva por fecha. Solo HIMS se reabre. La empresa es la unidad de aprobación y publicación.

### G01 · A qué fecha podía conocerse cada dato

Recuperar comunicados, llamadas, presentaciones, cuentas y anexos. Crear un registro por versión de guía y objetivo estratégico, desde el primer rango hasta el cierre. Separar previsiones previas a cotizar, definiciones de ajustes, moneda, cambios de perímetro y fechas de reconocimiento. Conservar periodo, publicación, primer cierre posterior, versión original y fecha de cada comparativo reexpresado. Excluir información posterior de comparaciones que afirmen reproducir lo conocido por el mercado. No confundir contratos firmados con importes liquidados.

### G02 · Por qué la evidencia cambia una hipótesis

1. Calcular realizado menos mínimo, punto medio y máximo, tanto en ingresos como en rentabilidad. Examinar signo, dispersión, revisiones intermedias, errores recientes, planes vencidos y explicaciones contrastadas con resultados, precios y caja. Separar ejecución, cambios de definición y adquisiciones.
2. Con historial favorable de ejecución, partir de los objetivos vigentes de la dirección, incluidos los plurianuales. Usar el último intervalo conciliado con acumulados a corto plazo y el plan estratégico comparable a largo plazo. Explicar cada desviación en ambos sentidos, identificar el mecanismo económico y mostrar qué observación haría cambiarla. Con sesgo, construir un contraste con errores comparables. Si la definición se rompe, detener la extrapolación y rehacer el puente. No convertir la proporción de aciertos en probabilidad ni aplicar pesos discrecionales.
3. Elegir la unidad económica del sector antes de buscar divergencias. En suscripciones, clientes medios, altas, bajas, permanencia, ARPU y coste por alta bruta. En industria, unidades, precio, capacidad y pedidos. En finanzas, saldos, diferencial y pérdidas. Separar orgánico, adquiridos, precio, volumen, divisa y mezcla. Una cifra neta no identifica altas brutas. Documentar N/D, sustituto y consecuencia.
4. Cuantificar el paso del bruto al EBIT y asignar cada hecho a una causa primaria entre diferimientos contables, extraordinarios, inversión, mezcla, presión competitiva o cambio de ventaja. Especificar cuenta, calendario, reversión, evidencia rival, indicador y activación. Conservar el resto sin atribuir si el emisor no lo cuantifica. Evitar duplicar la misma recuperación.

### G03 · Construir antes de comparar

Partir de cero. Proyectar volumen y precio por separado, márgenes por función, EBITDA ajustado, EBITDA contable, EBIT, NOPAT, amortización finita, inversión de reposición y expansión, capital circulante, FCF normalizado, económico y efectivo financiable. Conciliar acciones como gasto económico o como dilución, por periodo. Simular compromisos, coste de deuda, refinanciación, reserva, recompras financiables, emisiones, opciones y cobertura. Parar ante financiación imposible y separar la reestructuración. Construir Bear, Base, Bull y «Cumplimiento del plan estratégico de la dirección». El cuarto caso despeja las condiciones de las metas. Documentar la imposibilidad de resolverlas cuando falten objetivos verificables.

En 9.4 cruzar el historial operativo trimestral con beneficio bruto, ventas, EBIT y flujos LTM, acciones, capitalización, precio y múltiplos fechados. Explicar si el mercado refleja daño realizado, anticipación de riesgo o una posible ineficiencia. Especificar la condición que distinguiría esas lecturas.

Dar prioridad al múltiplo de flujo normalizado aplicable al negocio. Admitir referencias solo con base económica, periodo y derechos compatibles. Confrontar histórico y pares con reinversión, ROIC incremental, poder de precio, duración, ejecución y riesgos. Una serie corta no fija crecimiento cero. Cuando no exista ancla trasladable, documentar por qué, desarrollar la transición por escenario, justificar r, g, inversión y asignación única de cada riesgo. El múltiplo se obtiene antes de conocer la salida previa. Contrastar con un DCF que reconstruya sus propios flujos. No promediar resultados ni calibrar la persistencia a una rentabilidad deseada.

### G04 · Intentos de refutación

Alterar guía, entradas comerciales, contribución por unidad, mix, productividad, financiación y fecha de tipos. Comprobar la caja dentro de cada ejercicio, la pérdida de continuidad y el rendimiento exigido. Repetir con una tesis rival de duración y comparar los dos métodos a la misma fecha. Detectar doble castigo, reexpresiones retrospectivas, circularidad y precios implícitos. Atribuir la variación por ventas, margen, conversión, capital y múltiplo en ese orden, indicando dependencias e interacciones.

### G05 · Pruebas que deben cambiar el resultado

Verificar las tres perturbaciones independientes de guía, unidad operativa y costes en el motor y recalcular la hoja. Exigir variación de la cuenta afectada y del valor o rechazo justificado del dominio. Al alterar el precio anterior el resultado debe permanecer idéntico. Comprobar vínculos de versión, supuestos, filas, gráficos, fecha, fuentes agrupadas, localizadores web/PDF, archivos privados, estado de seguimiento y dictámenes. Conservar versiones previas sin promoción implícita. El libro nativo se preserva y se concilia con el modelo operativo, el puente a capital y el CAGR de cinco años frente al fechado.

Reducir la capacidad de financiación en el libro hasta cruzar su límite. Verificar por escenario que las salidas dependientes de la continuidad se suspenden, que los casos financiables permanecen operativos y que se mantiene la comparación nativa. Repetir con capacidad nula. Verificar resultados y tipos de caché después de un recálculo completo. Validar en el PDF final que los gráficos se leen completos y que las tablas de la decisión contienen solo los escenarios vigentes. Conservar las fechas y los identificadores de los archivos verificados en el expediente.

## 9.4.4 · Del objetivo a la estimación central · 2026-12-14.1

### G01 · Congelar el plan antes de elegir el resultado

Identificar la última comunicación, su vigencia, moneda, ejercicio, definición contable, perímetro, adquisiciones pendientes y cada mínimo, intervalo o cifra puntual. Un cociente de dos suelos simultáneos describe esa combinación concreta. No tratarlo como compromiso de margen. Comprobar el primer rango, revisiones y cierres, sesgo firmado por horizonte, al menos los ciclos estratégicos disponibles y errores de explicación. Distinguir cumplimiento consolidado de crecimiento comparable. Registrar las excepciones incluso cuando favorecen al equipo. Si hay evidencia favorable comparable, el plan vigente inicia la estimación central de cada horizonte. No relegarlo al cuarto escenario.

### G02 · Explicar ambas direcciones con el mismo criterio

1. Despejar actividad, precios, ingresos, estructura de costes, circulante, reinversión y capacidad requeridos para cumplir cada objetivo. Separar previsiones originales de hipótesis de conversión propias. Si hay varios caminos compatibles, justificar el elegido y ensayar otro.
2. Registrar una fila por movimiento firmado con periodo, unidad, ecuación, cuantía, denominador, evidencia primaria, objeción, grado de observabilidad, evento de reversión y celda. Explicar también por qué se mantiene una meta sin diferencia. Admitir mejoras y recortes por el mismo estándar de prueba. Descartar conservadurismo genérico, bonificaciones por reputación y ajustes hacia un precio deseado.
3. Separar el efecto contabilizado, el intervalo condicionado y la parte sin identificar. Para deterioro persistente distinguir el residuo histórico de una hipótesis de coste futuro. Exigir comparaciones homogéneas y evitar sumar ventanas que se solapan. Vincular cada hecho a una sola cuenta primaria.
4. Si el historial es escaso, contradictorio o ha cambiado el perímetro, indicar el motivo y estimar desde las operaciones. Una previsión retirada exige sustitución o decisión explícita de falta de base. Mantener el plan como contraste cuando corresponda.

### G03 · Conciliación firmada

Para cada variable y año objetivo, Base = referencia vigente + suma de desviaciones documentadas. La diferencia sin explicar debe ser cero con precisión completa. Conservar una estimación de cumplimiento independiente como control. Despejar primero las unidades económicas y la senda completa. Convertir después el beneficio objetivo en EBITDA contable, EBIT, caja operativa, FCFF económico y caja de financiación. Simular pagos, coste de deuda, emisiones, ejercicio de opciones, conversión y reservas antes de concluir. Distinguir CAGR entre fechas y a cinco años. Aislar objetivos previos y referencias de valoración del motor que decide el valor.

### G04 · Refutación

Probar cumplimiento íntegro, persistencia total de la presión y mejora favorable de magnitud equivalente. Modificar el volumen sin compensarlo con el precio. Comprobar calendario de cobros, guía de caja, coste y capacidad de financiación, retorno del capital, coste de activos y deuda. Contrastar la conclusión con un escenario combinado. Documentar la dependencia del orden de atribución. No penalizar de nuevo en el múltiplo una causa absorbida en márgenes.

### G05 · Pruebas sobre la entrega real

Mover arriba y abajo cada objetivo por separado y comprobar la transmisión hasta el caso central. Repetir tras restaurar la copia nativa en Google Sheets, verificar el signo y cuantía del movimiento y el recálculo de todas las fórmulas. Alterar historial y comparar con el resultado sin corrección histórica. Invalidar la elegibilidad y agotar la capacidad financiera de uno y de todos los casos. Un ajuste de valoración heredada debe dejar el valor vigente intacto. Comprobar anclas, tablas, gráfica del algoritmo, escenarios, versiones, permisos y ficha pública. Mantener todas las comprobaciones anteriores y los dictámenes con su alcance.

### Adaptador HIMS

La prueba de este emisor se apoya en cinco cierres, un ciclo estratégico anterior ya cubierto y la vigencia explícita de los mínimos para 2030. La desviación corta usa la mediana firmada de la última guía anual dentro del intervalo conciliado. La diferencia larga se obtiene del coste de ventas del volumen de referencia frente al permitido por ambos objetivos. No trasladar a otro negocio los umbrales, el calendario o la unidad de HIMS.


### Presentación y dictamen del 9.4 (14/12/2026)

Aplicar el orden de todas las unidades de lectura de `THESIS_REPORT_STANDARD.md` sin alterar los 99 epígrafes. G02 y G03 deben distinguir el gap comercial/bursátil del cambio de caja, capital y financiación; la conclusión de 9.4.5 explicita el efecto en la ruta y múltiplo de G03 (o por qué solo es contraste), con G04 de refutación. Una reorganización editorial no autoriza una valoración nueva ni una nueva ratificación. Las fichas documentales muestran el marco completo, sin presentar un hueco como investigación terminada.

## Correspondencia bidireccional entre puertas y epígrafes

Mapa operativo de responsabilidades (47 pasos y todas las posiciones del contrato activo, incluidas las subdivisiones). Cada epígrafe tiene un único paso de creación. Los pasos de complemento completan o actualizan su contenido; los de evidencia suministran datos o fuentes; los de revisión comprueban o refutan, no crean por defecto. Cuando un mismo paso tiene varias funciones sobre un epígrafe se registra la más directa en el orden creación, complemento, evidencia y revisión. Las revisiones globales incluyen los 99 epígrafes y las siete subdivisiones. Esta asignación no modifica los criterios de ratificación ni acredita el progreso de ningún emisor. En cada investigación se documentan el contenido y la evidencia en el epígrafe correspondiente y se conserva la distinción entre avance de redacción y aprobación de puertas.

La fuente de la correspondencia es `METHOD_EPIGRAPH_PLAN` en `src/site.mjs`; las dos vistas de Metodología y las tablas de referencia se derivan de ella. Los enlaces de la web permiten saltar del paso al epígrafe y viceversa. No se asigna una segunda creación por una revisión o por una actualización.

Vista por paso. Véase la vista inversa en `THESIS_REPORT_STANDARD.md`.

<!-- BEGIN METHOD_EPIGRAPH_BY_STEP -->
| Paso | Crea | Completa o actualiza | Aporta evidencia | Revisa |
|---|---|---|---|---|
| **G01.01** | 10.1, 10.1.1, 10.1.2 | — | 1.1, 1.2, 9.1, 9.1.1, 9.1.2, 9.1.3, 9.1.4, 9.1.5, 9.1.6, 9.1.7, 9.1.8, 9.1.9, 9.4, 9.11 | — |
| **G01.02** | 13.4 | — | 2.2, 10.1, 10.1.1, 10.1.2, 10.3 | — |
| **G01.03** | 12.1, 12.1.1, 12.1.2, 12.1.3, 12.1.4, 12.1.5, 12.1.6 | 10.1, 10.1.1, 10.1.2 | 1.1, 1.2, 2.2, 2.3, 2.4, 4.1, 4.1.1, 4.2, 4.3, 4.4, 5.1, 5.2, 5.3, 5.3.1, 5.3.2, 5.4, 5.4.1, 5.5, 5.5.1, 5.6, 5.7, 5.8, 5.8.1, 5.9, 6.6, 6.6.1, 6.6.2, 6.6.3, 6.6.4, 6.6.5, 8.2, 8.2.1, 8.2.2, 8.2.3, 8.2.4, 9.4, 11.1, 11.1.1 | — |
| **G01.04** | — | 10.1, 10.1.1, 10.1.2, 12.1, 12.1.1, 12.1.2, 12.1.3, 12.1.4, 12.1.5, 12.1.6 | 1.2, 2.4, 5.1, 5.2, 5.3, 5.3.1, 5.3.2, 5.4, 5.4.1, 5.5, 5.5.1, 5.6, 5.7, 5.8, 5.8.1, 5.9, 6.6, 6.6.1, 6.6.2, 6.6.3, 6.6.4, 6.6.5, 9.4, 9.4.1, 9.4.2, 9.4.3, 9.4.4, 11.1, 11.1.1 | — |
| **G01.05** | — | 10.1, 10.1.1, 10.1.2, 12.1, 12.1.1, 12.1.2, 12.1.3, 12.1.4, 12.1.5, 12.1.6 | 1.2, 5.2, 5.3, 5.3.1, 5.3.2, 5.4, 5.4.1, 6.6, 6.6.1, 6.6.2, 6.6.3, 6.6.4, 6.6.5, 9.4, 9.4.1, 9.4.2, 9.4.3, 9.4.4, 12.5 | — |
| **G01.06** | 12.3 | 10.1, 10.1.1, 10.1.2 | 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8, 2.9, 2.10, 2.11, 2.12, 2.13, 2.14, 2.15, 4.2, 4.3, 6.6, 6.6.1, 6.6.2, 6.6.3, 6.6.4, 6.6.5, 7.7, 8.1, 8.1.1, 8.1.2, 8.2, 8.2.1, 8.2.2, 8.2.3, 8.2.4, 8.3, 8.4, 8.5, 8.5.1, 8.5.2, 8.5.3, 8.5.4, 8.5.5, 8.5.6, 9.1, 9.1.1, 9.1.2, 9.1.3, 9.1.4, 9.1.5, 9.1.6, 9.1.7, 9.1.8, 9.1.9 | — |
| **G01.07** | 12.2, 12.2.1 | 10.1, 10.1.1, 10.1.2 | 2.3, 6.6, 6.6.1, 6.6.2, 6.6.3, 6.6.4, 6.6.5, 7.7, 7.8, 8.5, 8.5.1, 8.5.2, 8.5.3, 8.5.4, 8.5.5, 8.5.6, 9.1, 9.1.1, 9.1.2, 9.1.3, 9.1.4, 9.1.5, 9.1.6, 9.1.7, 9.1.8, 9.1.9, 11.1, 11.1.1 | — |
| **G01.08** | — | — | 6.6, 6.6.1, 6.6.2, 6.6.3, 6.6.4, 6.6.5, 7.7, 7.8, 8.5, 8.5.1, 8.5.2, 8.5.3, 8.5.4, 8.5.5, 8.5.6, 9.1, 9.1.1, 9.1.2, 9.1.3, 9.1.4, 9.1.5, 9.1.6, 9.1.7, 9.1.8, 9.1.9, 9.7 | — |
| **G01.09** | — | 12.1, 12.1.1, 12.1.2, 12.1.3, 12.1.4, 12.1.5, 12.1.6 | 4.4, 6.1, 6.1.1, 6.1.2, 6.3, 6.3.1, 6.3.2, 6.4, 6.4.1, 6.4.2, 6.5, 6.5.1, 6.5.2, 6.5.3, 11.1, 11.1.1 | — |
| **G01.10** | — | 10.1, 10.1.1, 10.1.2 | 5.5, 5.5.1, 5.8, 5.8.1, 6.7, 6.7.1, 6.7.2, 6.7.3, 9.3, 9.3.1, 9.3.2, 9.3.3, 9.3.4, 9.3.5, 9.4.3, 11.1, 11.1.1 | — |
| **G01.11** | 12.5 | 10.1, 10.1.1, 10.1.2, 12.1, 12.1.1, 12.1.2, 12.1.3, 12.1.4, 12.1.5, 12.1.6 | 2.2, 3.7, 3.8, 6.7, 6.7.1, 6.7.2, 6.7.3, 7.7, 8.2, 8.2.1, 8.2.2, 8.2.3, 8.2.4, 8.3, 8.4, 8.5, 8.5.1, 8.5.2, 8.5.3, 8.5.4, 8.5.5, 8.5.6, 9.3, 9.3.1, 9.3.2, 9.3.3, 9.3.4, 9.3.5, 11.1, 11.1.1, 12.4 | — |
| **G01.12** | — | — | — | 10.1, 10.1.1, 10.1.2, 12.1, 12.1.1, 12.1.2, 12.1.3, 12.1.4, 12.1.5, 12.1.6, 12.2, 12.2.1, 12.3, 12.5, 13.4 |
| **G02.01** | 1.1, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8, 2.9, 2.10, 2.11, 2.12, 2.13, 2.14, 2.15 | — | 4.1, 4.1.1, 4.2, 4.6, 8.1, 8.1.1, 8.1.2, 8.2, 8.2.1, 8.2.2, 8.2.3, 8.2.4, 8.3, 11.1, 11.1.1 | — |
| **G02.02** | 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.6.1, 3.7, 3.8, 3.9, 3.9.1, 3.10, 3.11, 3.12, 3.13, 12.4 | — | 3.14, 3.14.1, 3.15, 3.15.1, 4.5, 4.5.1, 7.2, 7.4, 8.1, 8.1.1, 8.1.2, 8.3, 9.1, 9.1.1, 9.1.2, 9.1.3, 9.1.4, 9.1.5, 9.1.6, 9.1.7, 9.1.8, 9.1.9, 9.4.6, 11.1, 11.1.1 | — |
| **G02.03** | 3.14, 3.14.1, 3.15, 3.15.1, 6.2 | 3.9, 3.9.1, 3.10, 3.11, 3.12, 3.13, 12.4 | 4.5, 4.5.1, 4.6, 7.2, 7.4, 9.4.4, 9.12 | — |
| **G02.04** | 4.1, 4.1.1, 4.2, 4.3, 4.4, 4.5, 4.5.1, 4.6, 4.7 | — | 7.1, 7.3, 8.1, 8.1.1, 8.1.2, 9.12, 11.3 | — |
| **G02.05** | 1.2, 5.1, 5.2, 5.3, 5.3.1, 5.3.2, 5.4, 5.4.1, 5.5, 5.5.1, 5.6, 5.7, 5.8, 5.8.1, 5.9, 8.2, 8.2.1, 8.2.2, 8.2.3, 8.2.4 | 2.4, 4.6 | 6.7, 6.7.1, 6.7.2, 6.7.3, 9.1, 9.1.1, 9.1.2, 9.1.3, 9.1.4, 9.1.5, 9.1.6, 9.1.7, 9.1.8, 9.1.9, 9.2, 9.2.1, 9.2.2, 9.2.3, 9.3, 9.3.1, 9.3.2, 9.3.3, 9.3.4, 9.3.5, 9.4, 9.4.3, 11.1, 11.1.1 | — |
| **G02.06** | 6.1, 6.1.1, 6.1.2, 6.3, 6.3.1, 6.3.2, 6.4, 6.4.1, 6.4.2, 6.5, 6.5.1, 6.5.2, 6.5.3 | 4.4, 6.2 | 6.6, 6.6.1, 6.6.2, 6.6.3, 6.6.4, 6.6.5, 6.7, 6.7.1, 6.7.2, 6.7.3, 7.8, 11.1, 11.1.1 | — |
| **G02.07** | 6.6, 6.6.1, 6.6.2, 6.6.3, 6.6.4, 6.6.5, 6.7, 6.7.1, 6.7.2, 6.7.3, 7.7, 7.8 | 5.6, 8.2, 8.2.1, 8.2.2, 8.2.3, 8.2.4 | 9.1, 9.1.1, 9.1.2, 9.1.3, 9.1.4, 9.1.5, 9.1.6, 9.1.7, 9.1.8, 9.1.9, 9.3, 9.3.1, 9.3.2, 9.3.3, 9.3.4, 9.3.5, 9.7, 10.3 | — |
| **G02.08** | 1.4, 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 8.1, 8.1.1, 8.1.2, 8.3, 8.4, 8.5, 8.5.1, 8.5.2, 8.5.3, 8.5.4, 8.5.5, 8.5.6, 9.12, 11.1, 11.1.1, 11.3, 11.4, 13.1 | 7.7, 7.8, 8.2, 8.2.1, 8.2.2, 8.2.3, 8.2.4, 12.5 | 9.1, 9.1.1, 9.1.2, 9.1.3, 9.1.4, 9.1.5, 9.1.6, 9.1.7, 9.1.8, 9.1.9, 9.7, 9.10, 9.10.1, 9.10.1.1, 9.10.1.2, 9.10.1.3, 9.10.1.4, 9.10.1.5, 9.10.2, 9.10.3, 9.10.4, 9.10.5, 9.10.6, 9.10.7, 11.2 | — |
| **G02.09** | — | — | — | 1.1, 1.2, 1.4, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8, 2.9, 2.10, 2.11, 2.12, 2.13, 2.14, 2.15, 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.6.1, 3.7, 3.8, 3.9, 3.9.1, 3.10, 3.11, 3.12, 3.13, 3.14, 3.14.1, 3.15, 3.15.1, 4.1, 4.1.1, 4.2, 4.3, 4.4, 4.5, 4.5.1, 4.6, 4.7, 5.1, 5.2, 5.3, 5.3.1, 5.3.2, 5.4, 5.4.1, 5.5, 5.5.1, 5.6, 5.7, 5.8, 5.8.1, 5.9, 6.1, 6.1.1, 6.1.2, 6.2, 6.3, 6.3.1, 6.3.2, 6.4, 6.4.1, 6.4.2, 6.5, 6.5.1, 6.5.2, 6.5.3, 6.6, 6.6.1, 6.6.2, 6.6.3, 6.6.4, 6.6.5, 6.7, 6.7.1, 6.7.2, 6.7.3, 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 7.7, 7.8, 8.1, 8.1.1, 8.1.2, 8.2, 8.2.1, 8.2.2, 8.2.3, 8.2.4, 8.3, 8.4, 8.5, 8.5.1, 8.5.2, 8.5.3, 8.5.4, 8.5.5, 8.5.6, 9.12, 11.1, 11.1.1, 11.3, 11.4, 12.4, 13.1 |
| **G03.01** | 9.1, 9.1.1, 9.1.2, 9.1.3, 9.1.4, 9.1.5, 9.1.6, 9.1.7, 9.1.8, 9.1.9, 10.3 | 1.2, 10.1, 10.1.1, 10.1.2 | 9.2, 9.2.1, 9.2.2, 9.2.3, 9.3, 9.3.1, 9.3.2, 9.3.3, 9.3.4, 9.3.5, 9.7 | — |
| **G03.02** | 9.2, 9.2.1, 9.2.2, 9.2.3 | 3.7, 3.8, 3.15, 3.15.1, 9.1, 9.1.1, 9.1.2, 9.1.3, 9.1.4, 9.1.5, 9.1.6, 9.1.7, 9.1.8, 9.1.9, 10.3 | 9.3, 9.3.1, 9.3.2, 9.3.3, 9.3.4, 9.3.5, 9.5, 9.5.1, 9.6, 9.6.1, 9.7 | — |
| **G03.03** | — | 5.4, 5.4.1, 5.6, 5.7, 9.2, 9.2.1, 9.2.2, 9.2.3 | 9.3, 9.3.1, 9.3.2, 9.3.3, 9.3.4, 9.3.5, 9.4.3, 9.5, 9.5.1, 9.6, 9.6.1 | — |
| **G03.04** | 9.3, 9.3.1, 9.3.2, 9.3.3, 9.3.4, 9.3.5 | 5.5, 5.5.1, 5.8, 5.8.1, 9.2, 9.2.1, 9.2.2, 9.2.3 | 9.4.3, 9.5, 9.5.1, 9.6, 9.6.1, 9.7, 9.8 | — |
| **G03.05** | 9.4, 9.4.1, 9.4.2, 9.4.3, 9.4.4, 9.4.5, 9.11 | 1.2, 3.14, 3.14.1, 10.1, 10.1.1, 10.1.2 | 9.4.6, 9.5, 9.5.1, 9.12 | — |
| **G03.06** | 9.4.6, 9.5, 9.5.1 | 9.4.5, 9.12 | 9.4.7, 9.6, 9.6.1, 9.7 | — |
| **G03.07** | 9.4.7, 9.7, 9.10, 9.10.1, 9.10.1.1, 9.10.1.2, 9.10.1.3, 9.10.1.4, 9.10.1.5, 9.10.2, 9.10.3, 9.10.4, 9.10.5, 9.10.6, 9.10.7 | 9.1, 9.1.1, 9.1.2, 9.1.3, 9.1.4, 9.1.5, 9.1.6, 9.1.7, 9.1.8, 9.1.9, 9.2, 9.2.1, 9.2.2, 9.2.3, 9.3, 9.3.1, 9.3.2, 9.3.3, 9.3.4, 9.3.5, 9.4.6, 10.3, 11.4 | 9.8, 9.9, 13.2 | — |
| **G03.08** | 9.6, 9.6.1 | 9.4.6, 9.10, 9.10.1, 9.10.1.1, 9.10.1.2, 9.10.1.3, 9.10.1.4, 9.10.1.5, 9.10.2, 9.10.3, 9.10.4, 9.10.5, 9.10.6, 9.10.7 | 9.7, 9.8 | — |
| **G03.09** | 1.3, 9.8, 9.9, 13.2 | 1.2, 1.4, 9.4.7, 9.5, 9.5.1, 9.6, 9.6.1, 9.7, 9.10, 9.10.1, 9.10.1.1, 9.10.1.2, 9.10.1.3, 9.10.1.4, 9.10.1.5, 9.10.2, 9.10.3, 9.10.4, 9.10.5, 9.10.6, 9.10.7, 9.12 | 13.3 | — |
| **G03.10** | 10.2, 10.4 | 10.1, 10.1.1, 10.1.2, 10.3 | — | 1.2, 1.3, 5.1, 5.2, 5.3, 5.3.1, 5.3.2, 5.4, 5.4.1, 5.5, 5.5.1, 5.6, 5.7, 5.8, 5.8.1, 5.9, 9.1, 9.1.1, 9.1.2, 9.1.3, 9.1.4, 9.1.5, 9.1.6, 9.1.7, 9.1.8, 9.1.9, 9.2, 9.2.1, 9.2.2, 9.2.3, 9.3, 9.3.1, 9.3.2, 9.3.3, 9.3.4, 9.3.5, 9.4, 9.4.1, 9.4.2, 9.4.3, 9.4.4, 9.4.5, 9.4.6, 9.4.7, 9.5, 9.5.1, 9.6, 9.6.1, 9.7, 9.8, 9.9, 9.10, 9.10.1, 9.10.1.1, 9.10.1.2, 9.10.1.3, 9.10.1.4, 9.10.1.5, 9.10.2, 9.10.3, 9.10.4, 9.10.5, 9.10.6, 9.10.7, 9.11, 9.12, 13.2 |
| **G04.01** | 11.2 | 11.1, 11.1.1, 11.3 | — | 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8, 2.9, 2.10, 2.11, 2.12, 2.13, 2.14, 2.15, 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.6.1, 3.7, 3.8, 3.9, 3.9.1, 3.10, 3.11, 3.12, 3.13, 3.14, 3.14.1, 3.15, 3.15.1, 4.1, 4.1.1, 4.2, 4.3, 4.4, 4.5, 4.5.1, 4.6, 4.7, 5.1, 5.2, 5.3, 5.3.1, 5.3.2, 5.4, 5.4.1, 5.5, 5.5.1, 5.6, 5.7, 5.8, 5.8.1, 5.9, 6.1, 6.1.1, 6.1.2, 6.2, 6.3, 6.3.1, 6.3.2, 6.4, 6.4.1, 6.4.2, 6.5, 6.5.1, 6.5.2, 6.5.3, 6.6, 6.6.1, 6.6.2, 6.6.3, 6.6.4, 6.6.5, 6.7, 6.7.1, 6.7.2, 6.7.3, 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 7.7, 7.8, 8.1, 8.1.1, 8.1.2, 8.2, 8.2.1, 8.2.2, 8.2.3, 8.2.4, 8.3, 8.4, 8.5, 8.5.1, 8.5.2, 8.5.3, 8.5.4, 8.5.5, 8.5.6, 9.12 |
| **G04.02** | — | — | — | 1.2, 1.3, 5.1, 5.2, 5.3, 5.3.1, 5.3.2, 5.4, 5.4.1, 5.5, 5.5.1, 5.6, 5.7, 5.8, 5.8.1, 5.9, 9.1, 9.1.1, 9.1.2, 9.1.3, 9.1.4, 9.1.5, 9.1.6, 9.1.7, 9.1.8, 9.1.9, 9.2, 9.2.1, 9.2.2, 9.2.3, 9.3, 9.3.1, 9.3.2, 9.3.3, 9.3.4, 9.3.5, 9.4, 9.4.1, 9.4.2, 9.4.3, 9.4.4, 9.4.5, 9.4.6, 9.4.7, 9.5, 9.5.1, 9.6, 9.6.1, 9.7, 9.8, 9.9, 9.10, 9.10.1, 9.10.1.1, 9.10.1.2, 9.10.1.3, 9.10.1.4, 9.10.1.5, 9.10.2, 9.10.3, 9.10.4, 9.10.5, 9.10.6, 9.10.7, 9.11, 9.12, 10.1, 10.1.1, 10.1.2, 10.2, 10.3, 10.4, 13.2 |
| **G04.03** | — | — | — | 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.6.1, 3.7, 3.8, 3.9, 3.9.1, 3.10, 3.11, 3.12, 3.13, 3.14, 3.14.1, 3.15, 3.15.1, 7.7, 7.8, 8.1, 8.1.1, 8.1.2, 8.2, 8.2.1, 8.2.2, 8.2.3, 8.2.4, 8.3, 8.4, 8.5, 8.5.1, 8.5.2, 8.5.3, 8.5.4, 8.5.5, 8.5.6, 9.1, 9.1.1, 9.1.2, 9.1.3, 9.1.4, 9.1.5, 9.1.6, 9.1.7, 9.1.8, 9.1.9, 9.2, 9.2.1, 9.2.2, 9.2.3, 9.3, 9.3.1, 9.3.2, 9.3.3, 9.3.4, 9.3.5, 9.4, 9.4.1, 9.4.2, 9.4.3, 9.4.4, 9.4.5, 9.4.6, 9.4.7, 9.5, 9.5.1, 9.6, 9.6.1, 9.7, 9.8, 9.9, 9.10, 9.10.1, 9.10.1.1, 9.10.1.2, 9.10.1.3, 9.10.1.4, 9.10.1.5, 9.10.2, 9.10.3, 9.10.4, 9.10.5, 9.10.6, 9.10.7, 9.11, 9.12, 10.3, 11.2 |
| **G04.04** | — | 9.4.7, 9.10, 9.10.1, 9.10.1.1, 9.10.1.2, 9.10.1.3, 9.10.1.4, 9.10.1.5, 9.10.2, 9.10.3, 9.10.4, 9.10.5, 9.10.6, 9.10.7, 11.4 | — | 9.2, 9.2.1, 9.2.2, 9.2.3, 9.3, 9.3.1, 9.3.2, 9.3.3, 9.3.4, 9.3.5, 9.7, 11.3 |
| **G04.05** | — | — | — | 9.4, 9.4.7, 9.5, 9.5.1, 9.6, 9.6.1, 9.7, 9.8, 9.9, 9.10, 9.10.1, 9.10.1.1, 9.10.1.2, 9.10.1.3, 9.10.1.4, 9.10.1.5, 9.10.2, 9.10.3, 9.10.4, 9.10.5, 9.10.6, 9.10.7, 10.4, 11.4 |
| **G04.06** | — | — | — | 9.1, 9.1.1, 9.1.2, 9.1.3, 9.1.4, 9.1.5, 9.1.6, 9.1.7, 9.1.8, 9.1.9, 9.2, 9.2.1, 9.2.2, 9.2.3, 9.3, 9.3.1, 9.3.2, 9.3.3, 9.3.4, 9.3.5, 9.4, 9.4.1, 9.4.2, 9.4.3, 9.4.4, 9.4.5, 9.4.6, 9.4.7, 9.5, 9.5.1, 9.6, 9.6.1, 9.7, 9.8, 9.9, 9.10, 9.10.1, 9.10.1.1, 9.10.1.2, 9.10.1.3, 9.10.1.4, 9.10.1.5, 9.10.2, 9.10.3, 9.10.4, 9.10.5, 9.10.6, 9.10.7, 9.11, 9.12, 10.2, 10.3, 10.4 |
| **G04.07** | — | — | — | Todos (99 + 88) |
| **G04.08** | — | — | — | Todos (99 + 88) |
| **G05.01** | — | — | — | Todos (99 + 88) |
| **G05.02** | — | — | — | Todos (99 + 88) |
| **G05.03** | — | — | — | 1.2, 1.3, 3.7, 3.8, 3.15, 3.15.1, 9.1, 9.1.1, 9.1.2, 9.1.3, 9.1.4, 9.1.5, 9.1.6, 9.1.7, 9.1.8, 9.1.9, 9.2, 9.2.1, 9.2.2, 9.2.3, 9.3, 9.3.1, 9.3.2, 9.3.3, 9.3.4, 9.3.5, 9.4, 9.4.1, 9.4.2, 9.4.3, 9.4.4, 9.4.5, 9.4.6, 9.4.7, 9.5, 9.5.1, 9.6, 9.6.1, 9.7, 9.8, 9.9, 9.10, 9.10.1, 9.10.1.1, 9.10.1.2, 9.10.1.3, 9.10.1.4, 9.10.1.5, 9.10.2, 9.10.3, 9.10.4, 9.10.5, 9.10.6, 9.10.7, 9.11, 9.12, 10.1, 10.1.1, 10.1.2, 10.2, 10.3, 10.4, 13.2 |
| **G05.04** | — | — | — | Todos (99 + 88) |
| **G05.05** | — | 12.1, 12.1.1, 12.1.2, 12.1.3, 12.1.4, 12.1.5, 12.1.6, 12.2, 12.2.1, 12.3, 12.4 | — | 1.1, 1.2, 1.3, 1.4, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8, 2.9, 2.10, 2.11, 2.12, 2.13, 2.14, 2.15, 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.6.1, 3.7, 3.8, 3.9, 3.9.1, 3.10, 3.11, 3.12, 3.13, 3.14, 3.14.1, 3.15, 3.15.1, 4.1, 4.1.1, 4.2, 4.3, 4.4, 4.5, 4.5.1, 4.6, 4.7, 5.1, 5.2, 5.3, 5.3.1, 5.3.2, 5.4, 5.4.1, 5.5, 5.5.1, 5.6, 5.7, 5.8, 5.8.1, 5.9, 6.1, 6.1.1, 6.1.2, 6.2, 6.3, 6.3.1, 6.3.2, 6.4, 6.4.1, 6.4.2, 6.5, 6.5.1, 6.5.2, 6.5.3, 6.6, 6.6.1, 6.6.2, 6.6.3, 6.6.4, 6.6.5, 6.7, 6.7.1, 6.7.2, 6.7.3, 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 7.7, 7.8, 8.1, 8.1.1, 8.1.2, 8.2, 8.2.1, 8.2.2, 8.2.3, 8.2.4, 8.3, 8.4, 8.5, 8.5.1, 8.5.2, 8.5.3, 8.5.4, 8.5.5, 8.5.6, 9.1, 9.1.1, 9.1.2, 9.1.3, 9.1.4, 9.1.5, 9.1.6, 9.1.7, 9.1.8, 9.1.9, 9.2, 9.2.1, 9.2.2, 9.2.3, 9.3, 9.3.1, 9.3.2, 9.3.3, 9.3.4, 9.3.5, 9.4, 9.4.1, 9.4.2, 9.4.3, 9.4.4, 9.4.5, 9.4.6, 9.4.7, 9.5, 9.5.1, 9.6, 9.6.1, 9.7, 9.8, 9.9, 9.10, 9.10.1, 9.10.1.1, 9.10.1.2, 9.10.1.3, 9.10.1.4, 9.10.1.5, 9.10.2, 9.10.3, 9.10.4, 9.10.5, 9.10.6, 9.10.7, 9.11, 9.12, 10.1, 10.1.1, 10.1.2, 10.2, 10.3, 10.4, 11.1, 11.1.1, 11.2, 11.3, 11.4, 12.5, 13.1, 13.2, 13.3, 13.4 |
| **G05.06** | 13.3 | 1.4, 13.1, 13.2 | — | 1.1, 1.2, 1.3, 2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7, 2.8, 2.9, 2.10, 2.11, 2.12, 2.13, 2.14, 2.15, 3.1, 3.2, 3.3, 3.4, 3.5, 3.6, 3.6.1, 3.7, 3.8, 3.9, 3.9.1, 3.10, 3.11, 3.12, 3.13, 3.14, 3.14.1, 3.15, 3.15.1, 4.1, 4.1.1, 4.2, 4.3, 4.4, 4.5, 4.5.1, 4.6, 4.7, 5.1, 5.2, 5.3, 5.3.1, 5.3.2, 5.4, 5.4.1, 5.5, 5.5.1, 5.6, 5.7, 5.8, 5.8.1, 5.9, 6.1, 6.1.1, 6.1.2, 6.2, 6.3, 6.3.1, 6.3.2, 6.4, 6.4.1, 6.4.2, 6.5, 6.5.1, 6.5.2, 6.5.3, 6.6, 6.6.1, 6.6.2, 6.6.3, 6.6.4, 6.6.5, 6.7, 6.7.1, 6.7.2, 6.7.3, 7.1, 7.2, 7.3, 7.4, 7.5, 7.6, 7.7, 7.8, 8.1, 8.1.1, 8.1.2, 8.2, 8.2.1, 8.2.2, 8.2.3, 8.2.4, 8.3, 8.4, 8.5, 8.5.1, 8.5.2, 8.5.3, 8.5.4, 8.5.5, 8.5.6, 9.1, 9.1.1, 9.1.2, 9.1.3, 9.1.4, 9.1.5, 9.1.6, 9.1.7, 9.1.8, 9.1.9, 9.2, 9.2.1, 9.2.2, 9.2.3, 9.3, 9.3.1, 9.3.2, 9.3.3, 9.3.4, 9.3.5, 9.4, 9.4.1, 9.4.2, 9.4.3, 9.4.4, 9.4.5, 9.4.6, 9.4.7, 9.5, 9.5.1, 9.6, 9.6.1, 9.7, 9.8, 9.9, 9.10, 9.10.1, 9.10.1.1, 9.10.1.2, 9.10.1.3, 9.10.1.4, 9.10.1.5, 9.10.2, 9.10.3, 9.10.4, 9.10.5, 9.10.6, 9.10.7, 9.11, 9.12, 10.1, 10.1.1, 10.1.2, 10.2, 10.3, 10.4, 11.1, 11.1.1, 11.2, 11.3, 11.4, 12.1, 12.1.1, 12.1.2, 12.1.3, 12.1.4, 12.1.5, 12.1.6, 12.2, 12.2.1, 12.3, 12.4, 12.5, 13.4 |
| **G05.07** | — | — | — | Todos (99 + 88) |
| **G05.08** | — | 12.5, 13.4 | — | 12.1, 12.1.1, 12.1.2, 12.1.3, 12.1.4, 12.1.5, 12.1.6, 12.2, 12.2.1, 12.3, 12.4 |
<!-- END METHOD_EPIGRAPH_BY_STEP -->

## Publicación progresiva por epígrafe (instrucción del propietario, 14/12/2026)

La tesis web es el documento en construcción desde la investigación. Integrar cada contenido sustantivo en el epígrafe que le corresponde según el mapa de puertas; publicar las entregas parciales expresamente autorizadas, con fecha, fuentes públicas, cálculos, limitaciones y estado de cada epígrafe. Los epígrafes aún no desarrollados permanecen visibles como pendientes. Distinguir redacción disponible, en desarrollo y ratificación formal. El formato `epigraph_progress_v1` del catálogo provisional es exclusivamente web, sin objetivos ni CAGR oficiales mientras la publicación siga pendiente. No transferir expedientes privados, datos personales ni enlaces privados de trabajo a la web. El registro de investigación y sus revisiones se conservan en el archivo institucional.

El PDF definitivo y la plantilla nativa de valoración cumplimentada son los últimos entregables: no se generan ni se enlazan para una tesis en construcción. Se cierran en G05 tras los análisis y revisiones anteriores, con la paridad y los controles exigidos por el protocolo. La publicación parcial no modifica los dictámenes ni supone ratificación de una puerta, certificación del estándar o autorización de una conclusión de inversión. El contrato de las tesis completas y sus controles permanece intacto.

## Ratificación estructural · 2026-12-15.1

`THESIS_FRAMEWORK` define el catálogo cerrado. `METHOD_EPIGRAPH_PLAN` asigna responsables. Los hijos heredan las funciones del epígrafe salvo las asignaciones expresas de 9.4. G01 registra evidencia y huecos. G02 sitúa el análisis en su posición. G03 enlaza cada cálculo a los datos y registra el alcance sectorial. G04 retira hipótesis y somete el plan a tensión. G05 inspecciona el resultado en ambos sentidos antes de la revisión independiente.

1. Al cambiar el método, versionar el contrato. Ejecutar `node scripts/sync_thesis_framework.mjs --write` para regenerar estándar, formulario y mapas. Sin la opción de escritura se detectan diferencias.
2. En `framework_coverage` declarar `parts`, `calculations`, las columnas y las series de cada entrega. Extraer de cada formato su registro ordenado en `rendered.web` y `rendered.pdf`, con huella del documento, páginas del PDF y la lista `elements`. Cada elemento registra clave tipada, posición, campos, estado, localizador inequívoco, huella del contenido común, registros de origen y recuento y valores numéricos. Todo cálculo identifica los operandos en el registro numérico. En la extracción, el revisor independiente usa `verified_extraction` de `scripts/thesis_contract.py` sobre el HTML y el PDF reales y conserva el recibo de lectura entre las evidencias del dictamen G05. Incluir su ruta y SHA-256 en `extraction`. El recibo vincula revisor, fecha, versión, ambos binarios e inventarios. Los formatos normalizados del registro se declaran en `display`.
3. HIMS conserva su maestro firmado. Se leen ambos HTML generados por separado y se cotejan los encabezados, fórmulas, valores, texto y paneles con el inventario revisado. El mapa de destinos procede del PDF privado real mediante `release_pdf_map`. La revisión vincula las huellas del PDF, su fuente de impresión, inventario, motor y registro. Nunca publicar binarios privados en el sitio.
4. Si una posición no es aplicable, mantener un bloque visible con motivo, fuente y estado `not_applicable`. Una excepción específica requiere un registro versionado en `exceptions` del contrato por empresa y clave con aprobación expresa del propietario, evidencia y motivo coincidente. Una URL declarada solo en la tesis es insuficiente. No hay dispensas activas por defecto.
5. Cualquier diferencia pendiente bloquea G05, incluso si la plantilla anterior la admitía. La aprobación previa solo ampara su alcance. El control de integridad no sustituye la revisión económica independiente ni acredita por sí solo la calidad de las fuentes.

## G05.04 · Prueba de presentación antes de publicar · 16/12/2026

Se aplica a cada emisor que se incorpore o cambie su edición completa. Se mantienen los requisitos de G05.01 a G05.08, el mapa de responsabilidades y la revisión económica. El registro de cambios sigue en G05.08.

1. Preparar web y PDF con la misma plantilla y las fuentes de la edición. Conservar en privado el PDF final, su extracción y las vistas revisadas. Ejecutar sobre el PDF real el control de geometría, paginación, marcas, enlaces y precios de portada. La salida de esta orden no constituye un dictamen.

   python3 -B scripts/g05_editorial.py --inspect RUTA/index.html --pdf ARCHIVO_PRIVADO.pdf --ticker SIMBOLO

2. El revisor independiente coteja cada posición del catálogo, el contenido de los cuadros y las referencias. Vuelve a leer los dos binarios, compara las cifras de 9.5 y su interpretación con la hoja, el motor, la ficha y el CSV. Comprueba visualmente la portada y los trece capítulos, las tablas más densas y sus auxiliares, los gráficos, los cortes de texto, las ecuaciones y las fuentes. Un cambio de magnitud o hipótesis reabre las puertas económicas afectadas.
3. Guardar la evidencia técnica en el campo editorial de la revisión. Vincular las huellas SHA-256 de los dos documentos, la lectura independiente, la ficha y la aprobación G05. Incluir en docs/G05_EDITIONS.json la ruta y la huella de la revisión. Las huellas identifican los archivos revisados. No sustituyen la comprobación de los contenidos ni la autorización del propietario.
4. Tras instalar todas las ediciones, Pages ejecuta el control de entrega sobre la carpeta final. Compara el catálogo, las versiones, el lector y las huellas. Abre las ediciones registradas sin red y verifica índice, columnas y alineación de tablas en escritorio, móvil e impresión. Una edición nueva sin registro, un archivo distinto o un fallo de lectura detienen el despliegue. Los informes históricos conservan su propio alcance hasta su revisión. La publicación efectiva se comprueba después en G05.07.

La comprobación privada del PDF usa PyMuPDF. La comprobación de la entrega usa Playwright y Chrome o Chromium. Las rutas privadas y las copias del PDF quedan fuera de la web pública.

### G05.04 · Paridad de componentes gráficos con HIMS

Comprobar el resultado visible, no solo el catálogo ni la firma. Los seis paneles de 2.1 y 5.1 se generan mediante scripts/midas_sankey.py, con datos trazables y la geometría, tipografía y semántica cromática comunes de HIMS. HIMS fija identidad visual (paleta, tipografía, proporciones, jerarquía y legibilidad), no categorías, número de ramas ni topología. Elegir por período el desglose económico publicado más informativo, granular, mutuamente excluyente y conciliable (productos o servicios antes que geografía cuando exista suficiente detalle); justificar base, cobertura y residuales, sin inventar datos. Mantener clientes, oferta, distribución y monetización separados de flujos monetarios y desgloses geográficos/segmentos como vistas alternativas. En 5.1 representar en un mismo flujo continuo ingresos por origen, bruto, coste de ventas, EBIT, gastos funcionales, resultados no operativos, impuestos y neto cuando los signos lo permitan; usar conciliación firmada separada si hay pérdidas, saldos negativos o créditos fiscales que impidan bandas no negativas. La vista complementaria del puente no sustituye al flujo integral cuando sea posible. No sumar gastos por naturaleza y por función, no convertir pérdidas en ingresos ni inventar desgloses. Las bandas mantienen una escala lineal por panel. El contrato rechaza cualquier SVG alternativo o alterado, aun cuando conserve la firma y posición correctas. Comprobar texto, escalas, cortes, contraste y legibilidad en pantalla y en el PDF final. Para cada otra familia gráfica cotejar explícitamente con su posición HIMS, documentar las diferencias necesarias por datos o sector y guardar la inspección comparativa independiente. Una diferencia editorial injustificada obliga a corregir antes de publicar; no basta con copiar CSS o cabecera. La comprobación contractual automática de Sankeys no equivale por sí sola a una inspección visual de las demás familias.

Una adenda limitada a un componente conserva los demás dictámenes y declara el alcance y las lagunas concretas; no se confunde con una homologación de todas las figuras de la edición.

## 9.4.7 · Simetría del crecimiento

Vigente desde el 21/12/2026 en todas las tesis nuevas y revisiones. Complementa las cinco puertas y prevalece sobre cualquier regla que acepte una desaceleración por defecto. Se conserva la estructura 2026-12-15.1. La versión procedimental es independiente de la numeración de epígrafes del informe.

1. **G01.** Para cada impulsor material y resultado por acción obtener niveles, variaciones absolutas y tasas sobre periodos comparables, con fuente primaria, fecha de disponibilidad y perímetro. Separar divisa, adquisiciones, mezcla, estacionalidad, cohortes, restricciones, contabilidad y dilución. Distinguir última observación, guía y estimación. Identificar historial faltante y denominadores de signo cambiante. Sin base positiva usar unidades o puntos de margen.
2. **G02.** Dar a aceleración, desaceleración y persistencia idéntica carga de prueba. Descomponer el cambio de tasa entre aritmética de la base y cambio efectivo de actividad. Conservar dos alternativas explícitas, incremento absoluto constante y tasa constante, o documentar por qué una carece de sentido. Defender también la elección del año de partida. Para cada tramo explicar causa, magnitud, inicio, duración, capacidad necesaria, evidencia favorable y rival, dato que lo refutaría, umbral y fecha de revisión. Validar por segmentos cuando los datos lo permitan. El tamaño, la prudencia, la madurez, la inercia, la dirección o el mercado potencial por sí solos no bastan. Una interpolación es un supuesto. Etiquetar pruebas de tensión y distinguirlas de previsiones.
3. **G03.** Congelar por fecha y huella la decisión operativa antes de recalcular el precio. Declarar si se conocía la valoración previa. Conciliar cada año desde el último real a la guía, el periodo explícito, la transición y la perpetuidad. Explicar cambios de margen, costes, reinversión, financiación, derechos y denominador por acción. Cuantificar efectos separados y conjuntos hasta caja, múltiplo comparable, valor y rentabilidad. Evitar duplicar la misma causa. Prohibido deducir una senda del precio deseado o de un PEG. Si faltan datos para inferir pendiente o duración, acotar y publicar solo condiciones, sin ponderaciones inventadas. Si falta una variable material sin límites defendibles, suspender la salida y devolver a G01 o G02.
4. **G04.** Revisor independiente desafía ambos signos con perturbaciones simétricas en unidades y fechas idénticas. Justificar asimetrías por límites físicos o jurídicos. Recalcular y restaurar el motor y la hoja nativa. Comparar contra ambas alternativas y una duración distinta, manteniendo aparte el cambio de múltiplo. Evaluar errores históricos de ambos signos con información disponible en cada origen, igual horizonte y muestra, explicando solapamientos, rupturas y huecos. Sin evidencia suficiente no atribuir sesgo ni declarar ganador.
5. **G05.** Cotejar hipótesis, niveles, tasas, márgenes, escenarios, contraste económico y resultados por acción en web, PDF, registro y hoja. Comprobar el registro de crecimiento de la plantilla y su huella en la edición entregada. El control automático comprueba cobertura y aritmética. Al revisor independiente le corresponde juzgar causalidad, selección de evidencia y suficiencia. Reabrir al cambiar la guía, el perímetro, el signo o un umbral predefinido y comparar cada realización con la previsión congelada. Mantener el histórico sin reescribirlo.

## G05.04 · Archivo documental obligatorio y bloqueante · 21/12/2026

Rige para todos los emisores y para cada alta, revisión o sustitución de una tesis, incluidas correcciones exclusivamente editoriales. Las cinco puertas y su independencia siguen vigentes. Una edición anterior congelada permanece con el alcance histórico de su dictamen. Si cambia un archivo revisado, se exige evidencia nueva. La ausencia de una prueba o el incumplimiento de un criterio bloquean G05 y la entrega, sin reserva que dispense de corregirlo.

1. **G01.** Inventariar por emisor, ejercicio y período. Conservar originales y distinguir copias, transcripciones, formatos derivados y permisos. Conciliar toda referencia con el índice 12.1 y los documentos que sustentan el modelo. Registrar también las fuentes complementarias y su uso. No contar como evidencia adicional dos códigos para el mismo destino. Mantener todos los códigos localizables.
2. **G05.01 y G05.02.** Cotejar las familias, títulos, formatos, fechas, localizadores, alias y destinos efectivos con el índice, el corpus y las fuentes de la valoración. Revisar la pertinencia económica de cada clasificación y contrastar el manifiesto con evidencia externa al generador. El mismo recuento puede ocultar un enlace sustituido.
3. **G05.04.** Aplicar el lector de HIMS y el anexo del estándar editorial. Inspeccionar a tamaño de escritorio y móvil la portada, la ficha, los grupos desplegados, los enlaces profundos y la búsqueda por título, período, código y formato. Probar también una consulta vacía, una sin resultados y la recuperación del estado al limpiar. Leer el PDF privado, con todas las categorías expandidas y destinos comprobados. Comparar visualmente con HIMS. Rechazar cualquier elemento ausente, inaccesible, fuera de pantalla o sin identificar.
4. **G05.05 y G05.06.** Verificar permisos de descargas y separación de materiales privados. El segundo revisor documenta cada resultado y firma el alcance documental con las huellas de HTML, PDF e índice. Conservar en privado las evidencias del formulario de THESIS_ARTIFACT_TEMPLATE. Los dictámenes económicos previos solo se conservan tras acreditar que sus fuentes, supuestos, series y cálculos no cambian.
5. **G05.07 y G05.08.** Comprobar el paquete final mediante `scripts/g05_editorial.py --dist` después de los instaladores. Tras publicar, abrir el enlace desde la ficha y repetir la comprobación en el sitio servido, cotejar huellas y registrar el resultado. Una divergencia impide cerrar la entrega. Corregir y volver a revisar la parte afectada antes de sustituirla.

El control privado `--inspect` lee el PDF y el HTML reales. La entrega vuelve a generar los dos bloques desde el índice y el manifiesto, verifica el recibo independiente y prueba el lector con navegador. Solo se conservan por huella exacta ediciones instaladas antes de la regla. No quedan homologadas con ella. Las fichas de seguimiento sin tesis se distinguen de las ediciones completas. Las lecturas provisionales no conceden aprobación ni permiten promover una tesis por otra ruta.

## G02.02 · Del mercado a las ventas · G02.02/2026-12-26.2

Adenda general de investigación y validación de 9.4.7. Rige para toda alta y revisión, en cualquier industria. Mantiene el catálogo 2026-12-15.1 y los cinco dictámenes. El control de archivo y los demás requisitos siguen vigentes.

1. **G01.11 · Evidencia.** Identificar mercados, compradores, geografías y sustitutos por actividad material. Archivar cada serie histórica y previsión externa con fuente, fecha de disponibilidad, unidad, perímetro, localizador y horizonte. Contrastar fuentes independientes. Ante una sola previsión aplicable, explicar el límite y buscar evidencia contraria. Distinguir guía, cumplimiento histórico de la dirección, dato observado e hipótesis. Una previsión acumulada no equivale al ingreso de un año.
2. **G02.02 · Hipótesis previa.** Describir la fase de adopción y los cambios tecnológicos, económicos o regulatorios capaces de modificar costes, capacidad, precios y demanda. Identificar qué queda reservado, contratado o cautivo. Estimar por año el mercado total y el accesible. Separar fabricación, actividad interna, distribución y servicios cuando se solapen. Congelar el plan antes de conocer el nuevo precio. Si falta un denominador comparable, documentar por qué y acotar con contratos, unidades, capacidad, tarifas y calendario. Esto también sirve para productos nuevos y empresas financieras con métricas propias. Una laguna material sin límites defendibles devuelve el expediente a G01 o G02 e impide publicar.
3. **G03.02 · Ventas.** Contestar cuánto crecería cada negocio a cuota constante. En valor, aplicar la cuota inicial al mercado accesible de cada ejercicio. En unidades, multiplicar además por el precio del ejercicio. Desglosar por separado efecto de volumen, precio, mezcla, adquisiciones y divisa. Explicar el residual antes de atribuirlo a cuota. Eliminar ventas intragrupo. Conciliar con márgenes, circulante, inversión, financiación, caja y acciones. En la vía acotada documentar la posición en el intervalo sin fabricar porcentajes.
4. **G03.06 · Salida.** Estimar qué expectativas podrían persistir al horizonte, con comparables pertinentes, rentabilidad de reinversión y duración. Medir por separado la variación del negocio a múltiplo fijo y la de la prima a negocio fijo. No remunerar por duplicado un mismo crecimiento. No imponer una subida ni un descuento automático por fase sectorial. En valoración por partes documentar cómo se obtiene el equivalente agregado.
5. **G04.03 · Refutación independiente.** Contrastar ambos signos, incluida una expansión con pérdida de cuota, presión de precios o más inversión, y una oportunidad nueva con mayor mercado accesible. Recalcular y restaurar el modelo y la hoja. Contrastar con la versión anterior las evidencias omitidas, contradicciones, márgenes y prima. Registrar hechos que invalidarían la conclusión y la próxima comprobación. El juicio de suficiencia sigue correspondiendo al revisor.
6. **G05.03 y G05.04 · Entrega.** Ejecutar los controles del registro y del paquete final, verificar tablas y modelo frente a la hoja nativa y a los localizadores del PDF, incluidas limitaciones y suspensión. El informe y el registro sectorial quedan vinculados a los dictámenes. Mantener el estado histórico de las versiones anteriores sin atribuirles esta comprobación.

**Reapertura.** Un contrato relevante, un cambio de perímetro, guía, posición competitiva, proyecciones, fuentes o prima exige volver a comprobar 3.7, 3.8 y 3.15 antes de aceptar 9.1 y 9.4. Es válido conservar texto si la revisión explica su vigencia. Registrar diferencias contra el expediente previo y conciliar toda fuente sustituida o retirada. Al siguiente resultado atribuir el error de previsión congelada a demanda, cuota, tarifa, ejecución, financiación o múltiplo. Conservar errores de ambos signos y revisar el método cuando se repitan.

### Múltiplo de mercado futuro y valoración propia

Se aplica en cualquier sector y en todas las altas y revisiones. El corte permanece a cinco años. La estimación describe expectativas de un comprador a esa fecha. Conservar el resto de 9.4.7 y la revisión independiente de cada puerta.

1. **G01.** Archivar también los precios, deuda, caja, acciones y denominadores, con divisa, perímetro, calendario y publicaciones disponibles en la fecha de cada observación. Identificar fuentes primarias y agregadores. Separar previsiones externas, cálculos, escenarios y datos efectivos. En retrospectivas contar bajas, supervivencia, ventanas solapadas y sesgo de selección.
2. **G02.02 y 3.8.** Antes de valorar al emisor definir la actividad comparable y el criterio de inclusión. Excluir al propio emisor y eliminar duplicidades. Separar negocios, incluido el cautivo. Estimar una referencia sectorial a la salida en presión, central y expansión. Reconciliar cada una con la observación actual y la historia, exponer la evidencia contraria y los cambios de régimen. Justificar el cambio o la permanencia a partir de adopción, tecnología, crecimiento que se esperaría a la salida, márgenes, inversión, rentabilidad incremental, competencia, duración y coste del capital. Contrastar con precedentes de industrias en fases parecidas. Separar crecimiento de la actividad y precio pagado por ella. Congelar la decisión y su fecha. El registro previo no puede contener una prima del emisor ni un objetivo de precio.
3. **G03.06 y 9.4.6.** Explicar por qué la empresa merecería prima, paridad o descuento respecto a su sector futuro. Cuantificarlo a partir de diferencias documentadas en economía, riesgos y financiación. Si se valora desde el flujo o por partes, reconstruir el múltiplo equivalente y el ajuste implícito. Identificar cuándo se usa como contraste. Conservar el método económico de cada sector y conciliar las diferencias. Cada ventaja solo puede reconocerse una vez. Escoger una métrica positiva y comparable adecuada al negocio, por ejemplo precio sobre valor contable en banca. Para un segmento sin pares suficientes usar un sustituto acotado y condicionado, explicar qué permite transferirlo y contrastar un sustituto alternativo. Cuando ninguna base sea defendible, mantener la valoración suspendida y volver a investigación.
4. **G04.03.** Un segundo revisor debe intentar refutar tanto una prima persistente como una contracción. Repetir con otra selección de pares, retirar los extremos, comprobar ceros y ausencias, calendario, costes del capital y duraciones. Contrastar el modelo con una regla sencilla y evaluar errores de ambos signos cuando haya observaciones independientes. Fijar primero la operación, la mezcla, la deuda, la caja y los derechos. Recalcular cambiando solo la prima a cero y, aparte, solo el sector al precio relativo actual. Comparar después con los escenarios operativos completos. Declarar límites, desencadenantes y fecha de revisión. Las comprobaciones aritméticas no acreditan causalidad ni independencia temporal.
5. **G05.** Conciliar 3.8, 9.4.6, 9.5 y 12.1 en web, hoja nativa, PDF y registro. Verificar los dos controles en hoja y restaurar el original. Conservar trazabilidad, anexos y revisión personal. Una alteración de universo, horizonte, fuente, prima o resultado requiere nuevo control sobre los archivos exactos. El seguimiento registrará por separado el error de ventas, del múltiplo sectorial y de la prima propia.

## Continuidad después de la salida · G02.02/2026-12-29.1

Obligatoria y bloqueante desde G02 para toda tesis nueva, revisión, reedición o sustitución, en cualquier industria. Abarca también las rutas por flujos, suma de partes y métricas especiales. Mantener el horizonte de inversión. Estudiar por separado qué crecimiento, reinversión y riesgos podría esperar el comprador al terminar ese horizonte. Las entregas intactas identificadas por ruta y huella conservan su dictamen histórico. Cualquier alteración exige la prueba vigente.

1. **G01 y G02. Evidencia y decisión previa.** Antes del precio, documentar por actividad la base de partida, el crecimiento de salida, la fuente, fecha y horizonte real de cada previsión. Explicar por qué se mantiene, aumenta o reduce cada impulsor, cuándo cambia y por qué cambia a ese ritmo, incluyendo el salto al estado estable. Comparar tasas, incrementos absolutos, convergencia gradual, aceleración, deterioro y horizontes más corto y más largo. Contrastar en ventanas históricas sin información futura, con errores, excepciones y muestra disponible. Si faltan observaciones, registrar el límite y el contraste sustituto. Una recta hacia la madurez, un contrato largo o un porcentaje constante no bastan como prueba. Cuando la duración sea una hipótesis, mostrar condiciones y suspender la previsión puntual.
2. **G02 y G03. Comparación simétrica.** Registrar un ensayo emparejado con igual reloj, método, reinversión, coste, tratamiento de la financiación y condición terminal en la empresa y su referencia. Distinguir las tasas de partida. Una diferencia de método o duración solo puede añadirse con evidencia propia, comparación a igualdad de condiciones e impacto separado. Si falta, bloquearla. Convertir la base económica a la unidad del múltiplo, incluida la variación de capital exigido en negocios regulados. Comprobar capacidad, caja, márgenes y duración implícitos. Evitar contar dos veces el desempeño previo al horizonte.
3. **G03 y G04. Independencia.** Separar precio sectorial, valor del incremento propio y prima porcentual efectiva. Mover en ambos sentidos solo el mercado, solo el emisor y ambos, con las cuentas de salida, derechos y puente constantes. Recalcular la prima desde los flujos y repetir con prima congelada. Medir el cambio en múltiplo y precio, compensación parcial y posibles inversiones de signo. Una identidad que cancela el efecto, cifras pegadas, señales sin efecto o controles que solo cambian la prima fija bloquean la valoración. No introducir una elasticidad arbitraria para superar el test. Omitir el sector como supuesto explicativo si no es identificable y reabrir el método antes de publicar.
4. **G04 y G05. Revisión independiente y publicación.** El segundo revisor reproduce las curvas y los contrastes, intenta anular los canales, varía comparables y comprueba la hoja nativa tras restaurar las entradas. Conciliar las pruebas visibles en 3.8, 9.4.6 y 9.5 con 9.6, 12.1, modelo, registro, hoja, PDF y ficha. La autorización se liga a las huellas exactas de G02 a G05, el plan y las pruebas. Un fallo obliga a corregir y repetir la fase afectada. Verificar de nuevo la publicación servida. Esta norma se suma a la simetría de 9.4.7 y al archivo documental. Se mantienen los trece capítulos y las 389 posiciones.

## G02.02/2026-12-30.1 · Madurez, capital y contraste externo

Obligatorio y bloqueante para toda tesis nueva, revisada, reeditada o sustituida, en cualquier industria y método. Aplicar desde G02 a G05, además de los requisitos anteriores. Solo se conserva la aprobación histórica para el archivo exacto por emisor, ruta y huella. Una omisión o una inconsistencia exige reabrir la fase afectada y repetir los controles posteriores. Las reservas delimitan la inferencia económica y nunca dispensan de la prueba.

1. **G02, antes de calcular el precio.** Separar por actividad los datos observados, las previsiones de gasto realmente accesible, los mercados adyacentes y la hipótesis propia. Registrar autor, fecha disponible, alcance, unidad, base, fin de cobertura, enlace y límite. Contrastar cada negocio material con investigación especializada, incluso si comparte producto con otro. Buscar y fechar el consenso de ventas y beneficio por acción, indicando proveedor, número de contribuyentes si se conoce, ajustes y revisiones. Separar las estimaciones individuales y medir el error o diferencia en unidades comparables. Si la cobertura es insuficiente exigir búsquedas identificables, sustituto cuantificado, prueba de sensibilidad y suspensión de la previsión puntual. Nunca extender una publicación más allá de su vigencia sin marcar el tramo propio.
2. **Dirección y comparables.** Reconciliar objetivos iniciales, revisados, último publicado y realizado, por año y trimestre cuando existan. Distinguir banda, suelo, métrica contable, ajustada, plan plurianual y periodo aún abierto. Medir sesgo y errores sin contar cada revisión como año independiente. Explicar el efecto en el presupuesto y contrastar sobrecumplimiento e incumplimiento. Antes del precio fijar la población, fecha, filtros de crecimiento, margen, financiación, reinversión y periodo de los múltiplos históricos. Mostrar aceptados, descartados, mediana, dispersión, dependencia, extracción y comparación con el elegido. No extrapolar un análogo sin justificar diferencias. Si faltan casos incluir el filtro próximo y una alternativa, mantener la suspensión si es material.
3. **G02 y G03, hasta el estado estable.** Justificar todos los cambios de pendiente, incluidos los posteriores al último año de ventaja. Mostrar año a año la llegada a madurez de la empresa y la referencia. Contrastar el salto directo con una transición gradual, otra más breve y otra más larga bajo la misma convención. Justificar fecha, plazo, aceleración, persistencia, reducción y crecimiento perpetuo. Si el salto es la base exigir un hecho fechado verificable. Una fecha elegida por comodidad no es evidencia.
4. **G03, capital y caja.** Enlazar el último año explícito, primero de continuidad, transición completa y perpetuidad. Conciliar beneficio después de impuestos, inversión bruta, depreciación, circulante, derechos y flujo disponible o equivalentes sectoriales. Localizar cada gasto de desarrollo, captación, nube, compensación y capital intangible exactamente una vez. Si se capitaliza, revertir el gasto y reconocer la amortización y el capital correspondiente. Separar rendimiento marginal y medio. Probar la carga de inversión implícita, el contrafactual del método alternativo y financiación de cualquier déficit. Un cambio de convención no justifica un salto. Mantener el mismo calendario y costes económicos en flujos y múltiplo o conciliar cuantitativamente cada diferencia. Mostrar peso residual, contribución de empresa y sector, sensibilidad de valoración y rentabilidad con derechos recalculados, umbrales inversos y fechas exactas.
5. **G04 y G05.** El segundo revisor reproduce las pruebas con datos fechados, intenta romperlas y coteja plan, cálculo, hoja recalculada y restaurada, informe, PDF, ficha y exportación. Comparar por escenario y año las hipótesis visibles de 3.8, 6.6, 9.1.9, 9.4.6, 9.4.7, 9.5, 9.6, 9.10, 12 y 13. Bloquear si se confunden el caso central, un contraste y un escenario extremo, si una etiqueta conserva la trayectoria anterior o si un importe no enlaza con el registro firmado. Volver a cotejar el contenido servido. La evidencia queda ligada a las huellas exactas de G02 a G05.

## G02.02/2026-12-30.2 · Contraste externo y elección de la valoración central

Obligatorio y bloqueante desde G02 para toda tesis nueva, reapertura, revisión, reedición o sustitución, en cualquier industria y método. Esta regla prevalece sobre cualquier jerarquía automática previa. Se conserva la evidencia de las ediciones intactas por ruta, recibo y huellas. No se renuevan sus dictámenes. Toda modificación exige cumplir la regla vigente.

1. G02 registra en `sector.plan.methodReview` el objetivo, moneda y fecha, los métodos admisibles, sus ventajas y fallos, el elegido por razones económicas y las condiciones concretas que lo invalidarían. Antes de calcular, fijar la decisión con el plan firmado. En una reapertura reconocer los resultados ya conocidos. No elegir por mínimo, máximo, media mecánica, rentabilidad deseada o mera costumbre. Distinguir estimación de valor económico, hipótesis de cotización y rendimiento exigido. Las primas, descuentos y persistencia requieren igual evidencia en ambos sentidos.
2. En 9.1 contrastar previsiones externas y análisis independiente identificable. Registrar proveedor, localizador, publicación o fecha de observación, unidad, periodo, recuento y definición de ventas, beneficio por acción y valoración. Comparar después de las últimas cuentas, ligar cada observación al presupuesto o justificar el descarte. Demostrar las búsquedas si falta cobertura, cuantificar la alternativa y suspender la previsión. Nunca sustituir una fuente por una cifra inventada. No acumular paneles duplicados ni convertir un objetivo de doce meses en precio de salida plurianual.
3. En G03 y 9.4.6 contrastar el resultado con sector y flujos o equivalentes económicos documentados. Registrar en `sector.methodResult` el sello de la regla, elección, diferencias, escenario externo, contrapruebas y puente cuantitativo en la misma fecha hasta el accionista. Conciliar actividad, margen, financiación, derechos, duración, reinversión, coste, residual, múltiplo y CAGR. Para otros métodos documentar cada componente antes del puente. El comparativo sectorial conserva su propio cálculo. Solo la selección justificada alimenta 9.5, 13.2, la ficha y las exportaciones.
4. G04 recalcula y trata de invalidar la selección con alternativas de ambos signos, la hipótesis externa y el cambio aislado del método. Si la evidencia material es insuficiente, declarar el resultado condicionado y suspender el pronóstico. G05 verifica datos mostrados y recalculados en HTML, PDF, hoja nativa restaurada, ficha, escenarios y exportación. El recibo `method_review` liga las huellas de G02–G05 al plan y los resultados. El revisor independiente comprueba también la suficiencia de los argumentos, la integridad de las fuentes y la ausencia de elección oportunista. Una omisión o un desacuerdo material reabre la fase y las siguientes. Repetir el control en producción.
