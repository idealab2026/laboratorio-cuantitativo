# MIDAS · estructura fija y evidencia del informe público

Versión estructural 2026-12-15.1. Versión procedimental 9.4.7 · 21/12/2026. Base de valoración 9.4.5. Contrato de archivo compatible con 2026-12-08. Se aplica a todas las tesis de empresas, completas o parciales, y a sus representaciones web y PDF. La profundidad depende del negocio y la evidencia; los capítulos y su orden permanecen fijos.

## Portada ejecutiva e identidad de publicación

**Control de presentación G05.04 · 16/12/2026.** Toda nueva edición completa se compone con la plantilla de HIMS, la misma base de estilo, el lector común y las funciones de portada e identidad de scripts/thesis_identity.py. Se adaptan los datos, el sector, las notas de lectura y la conclusión a cada empresa. La portada impresa enlaza 6.6, 9.1, 9.5, 9.10.1 y 11.4. Las tablas auxiliares deben alinear cada dato con su encabezado en los tres formatos. La coincidencia entre web y PDF por sí sola resulta insuficiente para autorizar el pase.

En 9.5 conservar las columnas del catálogo. Si el método acordado parte de otro indicador, exponerlo y calcular el EV / FCF equivalente a partir del mismo valor de empresa. Precisar qué flujo se utiliza, evitar la circularidad y señalar si un denominador no permite la equivalencia. Conciliar ambos métodos hasta el valor por acción con sus derechos y residual. Una comparación externa se presenta por separado.

Toda tesis que se cree o revise comienza en PDF con una página ejecutiva numerada. La portada precede al capítulo 1 y queda fuera de los 99 epígrafes. Su diseño combina la marca institucional, azul marino y dorado, una jerarquía clara de cifras y suficiente espacio en blanco. La versión web mantiene sus accesos directos y su índice.

- **Identificación.** Incluir compañía, ticker, mercado, sector, divisa, fecha de edición, referencia con su fecha y horizonte.
- **Decisión y contraste.** Destacar la conclusión, objetivo central, CAGR entre fechas y entrada para el 15 % anual. Representar los escenarios comparables y distinguir una meta directiva de un escenario de valoración. Explicar en lenguaje sencillo qué sostiene el caso y qué lo invalidaría. Si la continuidad o los datos fallan, mostrar la limitación en vez de asignar un precio. Usar solo datos de la edición revisada.
- **Accesos.** Vincular los apartados de dirección, hipótesis, valoración e invalidación. Mantener las fuentes al final y recalcular la paginación de todas las referencias.
- **Cabecera y pie.** Colocar el logotipo vectorial de IDEA LAB arriba a la izquierda en todas las páginas, incluida la portada, que usa la versión de mayor tamaño. En el pie, incluir @IdeaLabES a la izquierda y la numeración de página y total en el centro.
- **Marca de agua.** Repetir @IdeaLabES cuatro veces en cada página del PDF, desde la portada hasta la última fuente. Distribuir las marcas en dos filas de dos, con inclinación diagonal y baja opacidad. Conservar la legibilidad de cifras y ecuaciones y el funcionamiento de los enlaces.
- **Gráficas.** Cada gráfica de la web y del PDF lleva su propia marca dentro del área visual. Incluye la portada, los Sankey, sus ampliaciones, diagramas, paneles independientes y figuras de barras. Si varias barras construyen una misma gráfica, se firma el conjunto una sola vez. Comprobar que la marca se conserva al consultar una gráfica aislada.

La firma identifica la autoría editorial y no sustituye la atribución de datos ni los permisos privados. El caso piloto es HIMS. La adopción por otro emisor se hará al crear o revisar su tesis.

## 9.4.5 · De la evidencia directiva al valor por acción

La tabla final de 6.6 es obligatoria incluso cuando falta un plan comparable. En ese caso debe quedar escrito qué se desconoce, qué referencia operativa lo sustituye y qué permitiría reabrir el juicio. La fiabilidad anual y la plurianual se examinan por separado. Un mínimo cumplido no equivale a acertar una banda.

| Apartado | Entrega obligatoria | Contenido que el lector debe poder comprobar |
|---|---|---|
| 6.6 | Tabla `direction_verdict` | Fiabilidad anual, planes vencidos, sesgo, plan vigente, evidencia de ambos signos, reservas e implicación. Cierra la sección tanto en el HTML como en el PDF. |
| 9.1 | Tabla `direction_effect` | Estado sin incorporar el historial, etapas intermedias, Base y plan completo. Cada cambio tiene una razón económica y conserva el resto de supuestos independientes. |
| 9.1 | Gráfica `direction_path` | Precio por acción en cada paso, desde el contrafactual hasta el plan. Marcar los casos sin salida elegible. El mapa permite seleccionar cada paso y muestra 6.6, 9.1, proyecciones y valoración. |
| 9.5 | Tabla `official_exit` | Valoración oficial MIDAS por escenario, fecha, referencia, divisa, estado financiero, múltiplo, objetivo, ambos CAGR y entrada al 15 %. |
| 9.5 | Tabla `price_reconciliation` | Del contraste al resultado de la tesis por flujo, múltiplo, deuda y liquidez, opciones, conversión y acciones. Exponer la diferencia residual. |

La barra de cada etapa representa un escenario completo. El orden de incorporación condiciona las diferencias marginales. Mantener los Sankey y las series históricas de 9.4, las dos columnas justificadas en página ancha, las ecuaciones en LaTeX y el archivo de fuentes al principio de la web y al final del PDF.


## Método 2026-12-14.2 · Cómo se fija la Base

Con un historial favorable, resolver primero los últimos objetivos comparables a corto y largo plazo. Explicar por separado cada diferencia al alza y a la baja. Conservar visibles las metas simultáneas y los límites del cálculo. El precio antiguo solo interviene al conciliar el resultado. La revisión de esta edición corresponde exclusivamente a HIMS.

| Apartado | Cuadro obligatorio | Qué debe poder comprobar el lector |
|---|---|---|
| 5.3 | `gross_evidence` | Deterioro comparable, efecto transitorio atribuible, límites, residuo sin identificar y persistencia estimada |
| 9.1 | `goal_landing` | Meta vigente, cada ajuste con signo, resultado central y diferencia sin explicar igual a cero |
| 9.1 | `cost_path` | Presupuesto unitario o capacidad exigida por el plan, dato observado y proyección de costes |
| 9.10 | `plan_refutation` | Cómo cambian caja, fondos, títulos y salida al cumplir, mejorar o empeorar la hipótesis |

Las fechas, los importes, el nombre de la unidad y la definición de beneficio de los cuadros de HIMS corresponden a su propio plan. Para otra empresa se conservan los identificadores y las comprobaciones y se adaptan los periodos y las magnitudes al emisor. Si no hay objetivo comparable, se explica el motivo y se desglosa cómo se estima la Base con datos de actividad.

## Antecedente 2026-12-13.3 · Aplicación inicial a HIMS

La edición 9.4.3 mantiene los trece capítulos, sus 99 epígrafes, los dos Sankey y el catálogo previo. Revisa solo HIMS. Las otras siete valoraciones completas conservan la edición de selección 2026-12-13.2. El historial de versiones y los cálculos sustituidos son evidencia de conciliación. El resultado vigente debe estar identificado antes de cualquier cifra anterior. No trasladar aprobaciones entre versiones.

### Ampliación obligatoria del catálogo

- **9.4 · Gráfica · Clientes, ventas, beneficio bruto y precio** (`operating_scale`). Índice común por trimestre. Adaptar unidad operativa al sector. Fechar el primer dato homogéneo y separar series reexpresadas.
- **9.4 · Gráfica · Del beneficio bruto a la caja económica** (`operating_conversion`). Margen sobre ventas LTM. Mostrar EBIT, FCF normalizado y económico junto al bruto con signo y política de reinversión.
- **9.4 · Gráfica · Precio pagado por la actividad** (`operating_market`). Múltiplos simultáneos. Contrastar EV por ventas y bruto frente a capitalización por ventas o equivalentes sectoriales.
- **6.6 · Tabla · Ejecución de ingresos** (`credibility_sales`). Publicado · Ejercicio · Mín. · Centro · Máx. · Real · Δ mín. · Δ centro · Δ máx.. Guía inicial, revisiones y cierre. Documentar adquisiciones, cambios de definición y explicación verificable.
- **6.6 · Tabla · Ejecución de rentabilidad** (`credibility_profit`). Publicado · Ejercicio · Mín. · Centro · Máx. · Real · Δ mín. · Δ centro · Δ máx.. Separar indicador ajustado y contabilizado. Medir errores con signo y sesgo, sin probabilidades.
- **9.1 · Tabla · Credibilidad y presupuesto** (`guide_link`). Ventas 4T · Aj. 4T · Ventas FY · Aj. FY. Adaptar trimestre o periodo. Conciliar previsión reciente, histórico, metas de largo plazo y desviaciones.
- **9.2 · Tabla · Factores comerciales** (`operating_path`). Caso · Año · Media · Ventas · Δ ventas. Unidades operativas, volumen, precio, mezcla y perímetro. Adaptar al negocio.
- **9.2 · Tabla · Costes y persistencia** (`margin_drivers`). Caso · Año · Bruto · EBIT. Identificar costes por función, temporalidad, evidencia rival y palanca cuantitativa.
- **9.2 · Tabla · Del resultado ajustado al operativo** (`earnings_bridge`). Caso · Año · Ajustado · Acciones · Otros · EBITDA · D&A · EBIT · NOPAT. Separar ajustes excepcionales y desembolsos de remuneración.
- **9.3 · Tabla · Calendario de tesorería y dilución** (`funding_path`). Caso · Año · Pagos · Emisión · Liquidez. Ensayar ruptura intermedia, límites finitos, precio de emisión y derechos.
- **9.4 · Tabla · Histórico operativo trimestral** (`operating_kpis`). Periodo · Cierre · Ventas · Bruto · Captación · Dato posterior. Usuarios activos o unidad equivalente, ARPU, adquisición, retención y bajas. Explicar ausencias.
- **9.4 · Tabla · Fundamentales y precio tras resultados** (`operating_ltm`). Periodo · Bruto · EBIT · FCF norm. · FCFF econ. · Acc. M · Capitaliz.. Precio tras publicación y múltiplos de idéntica fecha con deuda y acciones conocidas.
- **9.4 · Tabla · Reinversión y duración** (`terminal_evidence`). Caso · Capital · R · g final · FCF norm. · EV / N. Histórico y pares admisibles, transición, tasa, rentas defendibles y riesgos sin duplicar.
- **9.4 · Tabla · Transición de crecimiento** (`terminal_path`). Caso · Año · Ventas · NOPAT · Reinv. · FCFF. Convergencia por escenario y rendimiento incremental contrastado.
- **9.5 · Tabla · Atribución de cambios de valor** (`value_bridge`). Paso · Cambio. Pasos ordenados de ventas, margen, caja, financiación y múltiplo. En alta nueva comparar sensibilidad definida.
- **9.7 · Tabla · Cumplimiento del plan estratégico de la dirección** (`plan_test`). Caso · Ventas · EBIT · Ajustado · FCFF. Resolver los requisitos económicos de las metas sin asignar un peso al cuarto caso. Acotar si faltan metas.

## Historial del marco · 13 de diciembre de 2026

La edición 2026-12-13.2 conserva los trece capítulos y las dos gráficas iniciales de 9.4. Añade tres figuras, dos tablas y una hoja de cálculo por emisor. El [registro de revisiones](THESIS_94_REVIEWS.json) vincula las series, el contenido de 9.4, las páginas y los dictámenes con las huellas de los PDF y libros privados. La investigación anterior mantiene su fecha, precio y alcance de aprobación.

| Emisor | Qué condiciona la comparación |
|---|---|
| HIMS | Sin múltiplo normalizado actual. El puente de opciones y prima de conversión se resuelve en cada precio. |
| ADBE | La hipótesis de octubre continúa bajo revisión. La sensibilidad se lee con la referencia del 7 de diciembre. |
| MSFT y META | Las salidas provienen del DCF al horizonte. Distinguir precio de estudio y cierre observado. |
| PLTR | Se conserva la salida de 25 veces. Los flujos cercanos a cero distorsionan la media. |
| CAT | Se aísla la actividad industrial y se valora aparte la financiación cautiva. |
| SYM | Faltan dos circulantes comparables. Los cobros sin facturar requieren un contraste separado. |
| NAUT | Sin flujo positivo. Se distingue subvención de ingreso comercial y se contrasta la perpetuidad del DCF. |

Las veinte fichas de seguimiento tienen archivo documental. Recibirán el modelo de valoración cuando exista una tesis completa. La web muestra el inventario bajo la portada y ofrece acceso directo a los informes regulatorios de 9.4. La copia impresa cierra con el inventario desplegado.

## 1. Marco común de la tesis maestra

<!-- BEGIN FRAMEWORK_COUNTS -->
**2026-12-15.1** · 13 capítulos, 99 epígrafes, 88 subepígrafes, 154 tablas y 48 gráficas y herramientas visuales.
<!-- END FRAMEWORK_COUNTS -->

La versión activa de `THESIS_FRAMEWORK` en `src/thesis-report.mjs` define los identificadores, el orden intercalado, los títulos, la jerarquía, los cálculos, las columnas y las series. La portada y los índices son navegación. Una figura de varios paneles se cuenta una vez. Un panel que repite columnas para imprimir se concilia con la tabla de origen. Los cinco apartados de desarrollo del 9.10.1 se cuentan dentro del total de subdivisiones.

El Sankey de modelo de negocio va en **2.1**, inmediatamente después del resumen ejecutivo. Es diferente del Sankey de cuenta de resultados en **5.1**, al inicio del análisis económico-financiero. Los dos tienen su propia tabla de conciliación o evidencia. No utilizar anchos monetarios inventados: si no existe desglose monetario, el esquema de actividad de 2.1 es no cuantitativo y se rotula como tal. El Sankey financiero exige datos contables conciliados.

El MOAT se analiza en **4.5**, con matriz comparativa y evidencia de duración y erosión. Las tablas de equipo directivo se sitúan en **6.1** (emisor, una fila por directivo material) y **6.2** (emisor y competidores materiales, por directivo y cargo equivalente). Para los pares privados, conservar las filas y declarar explícitamente qué información no se divulga; no simular comparabilidad.

El alfa se estudia en **9.11** y **9.12**. El histórico usa retornos totales mensuales coincidentes, en la misma moneda, con dividendos reinvertidos, índice de mercado pertinente y tasa libre de riesgo compatible; contraste sectorial cuando haya datos. Estimar por MCO (R_{acción,t}-R_{f,t}=α_m+β(R_{índice,t}-R_{f,t})+ε_t), anualizar el intercepto como (12α_m), indicar frecuencia, muestra, beta, R², intervalo de confianza y convención. Cinco años de referencia y mínimo 36 meses para una regresión interpretable; usar menos de cinco años solo con período explícito y reserva de muestra, sin inventar historial pre-IPO. Alfa móvil: ventana de 36 meses, con historia suficiente para una serie útil. El exceso de CAGR de la acción frente al índice no es el alfa de Jensen. El alfa potencial es la hipótesis diferencial de la tesis frente a las expectativas de mercado, no una rentabilidad futura garantizada. No extrapolar el alfa histórico a los escenarios.

### Reglas del catálogo

- Incorporar siempre las dos gráficas de ventas y mercado y su serie reproducible en 9.4; desde 2026-12-11.1 son entregas obligatorias. La versión 2026-12-08.3 conserva su auditoría histórica, no acredita estas familias nuevas.
- Registrar primero toda mejora en el contrato común, cambiar la versión y migrar expresamente cada tesis. G05 rechaza elementos sin registrar.
- Respetar los campos semánticos en su orden. El nombre local puede precisar unidad, periodo o variable sectorial mediante una correspondencia explícita. Si no aplica, conservar la posición con motivo y fuente. N/D indica un dato no divulgado o verificable y N/M una magnitud no significativa.
- Series históricas: al menos cinco ejercicios cuando se disponga de ellos, preferiblemente diez cuando sean relevantes para ciclos; hasta ocho trimestres recientes comparables. Fechas, moneda, perímetro, unidades y definiciones explícitas; fuentes y fórmulas precisas. Evitar extrapolaciones de precios o métricas privadas.
- El marco rige la tesis completa, no una segunda versión resumida. Actualizaciones integradas; historial editorial solo al final de 13.4. Las versiones y evidencias se archivan fuera del cuerpo.
- Migrar HIMS primero y conservar su análisis y cifras hasta que la evidencia justifique un cambio. Tras validarla, migrar las demás. No convertir una edición existente en conforme al nuevo marco por herencia o por añadir encabezados.

<!-- BEGIN FRAMEWORK_CATALOG -->
### 1. Resumen ejecutivo (`summary`)


**1.1. Descripción breve de la empresa**

Lectura · Negocio · Explica quién paga, qué compra y por qué vuelve. Delimita el negocio que se proyecta.


**1.2. Principales magnitudes financieras**

Control · Punto de partida · Contrasta periodo, moneda y perímetro de ventas, deuda y beneficio antes de proyectar.

- Cálculos y contrastes · LTM = último ejercicio + acumulado − acumulado comparable · EBITDA, flujo de caja, deuda neta, capitalización y EV


- **Tabla · Ficha financiera y bursátil** (`summary_metrics`). Columnas · Métrica · Valor · Unidad o moneda · Período o fecha · Fuente. Último ejercicio, TTM y fecha de referencia según métrica: ventas, EBITDA, EBIT, beneficio neto, FCF, caja, deuda, ROIC, acciones, precio, capitalización, EV y múltiplos.

**1.3. Precio, valoración y rentabilidad esperada**

Lectura · Retorno · Recoge el precio por acción del modelo y lo compara con la referencia fechada.

- Cálculos y contrastes · Precio a salida, CAGR por fechas y umbral de entrada


- **Tabla · Resumen operativo y umbrales de salida** (`scenario_snapshot`). Columnas · Caso · Ventas · EBIT · FCF norm. · Múltiplo · Precio por acción · CAGR · Entrada 15 %. Declarar periodo, fuente y unidad comparable.

- **Tabla · Resumen de valoración** (`summary_cases`). Columnas · Escenario · Precio objetivo · Fecha objetivo · CAGR precio · P15 · Supuestos decisivos. Bear, Base y Bull; exactamente los resultados de 9.8–9.9.

**1.4. Conclusión preliminar**

Decisión · Postura inicial · Resume qué tendría que ocurrir para invertir. Se contrasta de nuevo al final.


### 2. Descripción y modelo de negocio (`business`)


**2.1. Diagrama Sankey del modelo de negocio**

Control · Flujo del negocio · Sigue cliente, proveedor y cobro hasta la venta reconocida. Evita sumar dos veces el mismo ingreso.

- Cálculos y contrastes · Peso = importe / ventas · Crecimiento interanual sobre base comparable


- **Tabla · Flujos del modelo de negocio** (`business_flows`). Columnas · Origen · Destino · Actividad o flujo monetario · Valor · Unidad · Período · Fuente · Límite. Todas las conexiones representadas; distinguir flujos de actividad de ingresos; N/D si no se publica el importe.

- **Gráfica · Diagrama Sankey del modelo de negocio: clientes, productos, segmentos y monetización** (`business_sankey`). Formato · Sankey de izquierda a derecha. Series o dimensiones · Clientes · Producto o servicio · Canal de monetización · Ingresos. Clientes → productos/servicios → monetización → ingresos. Anchos monetarios solo con desglose verificable; de lo contrario esquema explícitamente no cuantitativo.

- **Tabla · Desglose de ingresos por dimensión** (`sankey_revenue`). Columnas · Período · Criterio · Origen · importe · Peso · YoY. Declarar periodo, fuente y unidad comparable.

- **Tabla · Evidencia comercial por línea de producto** (`sankey_commercial`). Columnas · Período o fecha · Dimensión · Importe o proporción publicada · Fuente. Declarar periodo, fuente y unidad comparable.

- **Gráfica · Desglose de ingresos por canal, geografía y evidencia comercial** (`business_sankey_detail`). Formato · Sankey de ingresos. Series o dimensiones · Origen comercial · Geografía · Mezcla y cobertura. Indicar unidad, periodo, alcance y fuente.

**2.2. Historia y evolución de la compañía**

Supuesto · Ciclo · Separa adquisiciones y cambios de perímetro para estimar un crecimiento repetible.


- **Tabla · Hitos corporativos** (`company_milestones`). Columnas · Fecha · Hito · Tipo · Impacto en el negocio · Fuente. Fundación, salida a bolsa, expansiones, adquisiciones y cambios estratégicos materiales.

**2.3. Productos y servicios**

Supuesto · Volumen y precio · Proyecta unidades por producto y precio neto de descuentos y devoluciones.


- **Tabla · Productos y servicios** (`products_economics`). Columnas · Producto o servicio · Segmento · Cliente · Necesidad · Precio y condiciones · Monetización · Ingreso o contribución publicada · Fuente. Ofertas materiales; no inventar ingresos por producto cuando no se desglosen.

**2.4. Segmentos de actividad y distribución geográfica**

Supuesto · Mezcla · Pondera márgenes y crecimiento por el peso de cada área y su moneda.

- Cálculos y contrastes · Cierre parcial por diferencia · Conciliación de ingresos residuales


- **Tabla · Ingresos por geografía** (`geography_mix`). Columnas · Ejercicio o trimestre · País o región · Ingresos · Peso en ventas · Crecimiento · Fuente. Último desglose oficial y evolución comparable; separar geografía de segmento, sin doble conteo.

- **Tabla · Ingresos y resultados por segmento** (`segment_mix`). Columnas · Ejercicio o trimestre · Segmento · Ingresos · Peso en ventas · Crecimiento · Margen o beneficio segmentario · Fuente. Cinco ejercicios y ocho trimestres si existen; conciliación con el consolidado.

- **Gráfica · Distribución de ingresos por segmentos y geografías** (`revenue_mix`). Formato · Barras apiladas o paneles de composición. Series o dimensiones · Ventas por segmento · Peso por geografía. Ingresos y peso por segmento y geografía, en paneles separados; serie comparable.

**2.5. Business Model Canvas**

Control · Coherencia · Contrasta que los recursos y costes permitan atender a los clientes proyectados.


- **Tabla · Canvas documentado** (`canvas_evidence`). Columnas · Bloque Canvas · Contenido específico de la empresa · Evidencia · Implicación económica. Nueve bloques del Canvas.

- **Gráfica · Business Model Canvas — nueve bloques** (`business_canvas`). Formato · Lienzo de nueve bloques. Series o dimensiones · Socios · Actividades · Recursos · Valor · Relaciones · Canales · Clientes · Costes · Ingresos. Socios, actividades, recursos, propuesta, clientes, relaciones, canales, ingresos y costes; hechos y referencias.

**2.6. Canvas — Alianzas y socios clave**

Riesgo · Dependencia · Simula sustitución del socio y revisa coste, tiempo y volumen expuestos.


**2.7. Canvas — Segmentos de clientes**

Supuesto · Clientes · Distingue cohortes y concentración para estimar altas, bajas e ingresos por cliente.


**2.8. Canvas — Propuesta de valor**

Supuesto · Precio neto · Exige evidencia de disposición a pagar antes de elevar precio o retención.


**2.9. Canvas — Canales**

Supuesto · Distribución · Resta comisiones y coste de captación por canal al margen de contribución.


**2.10. Canvas — Relaciones con los clientes**

Supuesto · Recurrencia · Usa renovaciones y bajas observadas para limitar los ingresos recurrentes.


**2.11. Canvas — Fuentes de ingresos**

Cálculo · Ventas · Suma las líneas de ingreso después de eliminar operaciones internas.


**2.12. Canvas — Recursos clave**

Supuesto · Capital · Estima capacidad, activos y licencias que hay que renovar para sostener ventas.


**2.13. Canvas — Actividades clave**

Supuesto · Productividad · Traduce actividad en personal, producción y gasto necesario por unidad.


**2.14. Canvas — Estructura de costes**

Cálculo · Costes · Separa fijos y variables para calcular el margen a cada escala.


**2.15. Misión, visión y valores**

Control · Ejecución · Contrasta la misión con decisiones de inversión. El discurso por sí solo no genera una prima.


### 3. Análisis externo (`competition`)


**3.1. PESTEL — entorno político**

Riesgo · Política · Acota ventas afectadas por permisos, contratación pública o aranceles.


**3.2. PESTEL — entorno económico**

Supuesto · Ciclo y tipos · Estresa demanda, inflación y refinanciación con hipótesis compatibles.


**3.3. PESTEL — entorno sociocultural**

Supuesto · Penetración · Contrasta adopción y frecuencia por población y cohorte.


**3.4. PESTEL — entorno tecnológico**

Riesgo · Obsolescencia · Acorta la vida útil o eleva inversión de reposición si cambia la tecnología.


**3.5. PESTEL — entorno ecológico**

Supuesto · Inversión obligatoria · Cuantifica costes ambientales y adaptación cuando existen obligaciones concretas.


**3.6. PESTEL — entorno legal**

Riesgo · Regulación · Modela el impacto de una restricción o litigio una vez, en flujo o en pasivo.


**3.6.1. Actualizaciones regulatorias materiales**


- **Tabla · Matriz de factores PESTEL** (`pestel_factors`). Columnas · Dimensión · Hecho o tendencia · Exposición · Impacto potencial · Horizonte · Variable afectada · Fuente. Las seis dimensiones; separar hechos, escenarios y juicios.

- **Gráfica · Matriz PESTEL — seis dimensiones y efectos materiales** (`pestel`). Formato · Matriz de seis dimensiones. Series o dimensiones · Política · Economía · Sociedad · Tecnología · Medio ambiente · Marco legal. Factor, evidencia, exposición y consecuencia económica; sin scores artificiales.

**3.7. Tamaño de mercado: TAM, SAM y SOM**

Control · Mercado alcanzable · Divide ventas proyectadas entre mercado accesible y comprueba la cuota exigida.

- Cálculos y contrastes · Población × penetración × gasto · TAM, SAM y SOM sin sumar cohortes solapadas


- **Tabla · Universo elegible y penetración** (`market_population`). Columnas · Área · Periodo · Cohorte · Método · Población objetivo · Subgrupo elegible. Declarar periodo, fuente y unidad comparable.

- **Tabla · Conciliación de estimaciones de mercado** (`market_crosscheck`). Columnas · Comparación · Cifra reproducida · Naturaleza y cálculo. Declarar periodo, fuente y unidad comparable.

- **Tabla · Mercado total, accesible y obtenible** (`market_sizing`). Columnas · Mercado y geografía · Período · TAM · SAM · SOM o cuota actual · Unidad · Método y supuestos · Fuente. Separar tamaño observado, estimación y capacidad de captura; SOM no se presupone.

**3.8. Evolución y perspectivas del sector**

Supuesto · Crecimiento sectorial · Separa expansión del mercado de ganancia de cuota y normaliza el ciclo.


- **Tabla · Historia y previsión sectorial** (`industry_history`). Columnas · Período · Mercado · Tamaño · Crecimiento · Concentración · Observado o estimado · Fuente. Serie histórica y proyección sectorial verificable; rangos si procede.

**3.9. Porter — rivalidad entre competidores**

Supuesto · Competencia · Comprueba cuánto descuento o promoción exige mantener el volumen.


**3.9.1. Competencia y creación de valor**


**3.10. Porter — poder de negociación de los clientes**

Supuesto · Cliente · Ajusta precio y plazos de cobro ante concentración o presión negociadora.


**3.11. Porter — amenaza de nuevos competidores**

Supuesto · Duración · Reduce los años de rentabilidad extraordinaria si la entrada es barata.


**3.12. Porter — amenaza de productos sustitutivos**

Riesgo · Sustitución · Evalúa pérdida de unidades y precio frente a una alternativa viable.


**3.13. Porter — poder de negociación de los proveedores**

Supuesto · Compras · Traslada costes de insumos y días de pago al margen y al circulante.


- **Tabla · Cinco fuerzas de Porter** (`porter_forces`). Columnas · Fuerza · Agentes o mecanismo · Evidencia · Intensidad cualitativa · Efecto sobre márgenes o crecimiento · Fuente. Cinco fuerzas; justificar intensidad sin asignar puntuación arbitraria.

- **Gráfica · Diagrama de las cinco fuerzas de Porter** (`porter`). Formato · Diagrama de cinco fuerzas. Series o dimensiones · Rivalidad · Poder de clientes · Poder de proveedores · Sustitutos · Entrantes. Rivalidad, clientes, entrantes, sustitutos y proveedores con intensidad cualitativa justificada.

**3.14. Análisis individualizado de competidores**

Control · Comparables · Iguala contabilidad, geografía y crecimiento antes de contrastar márgenes o múltiplos.


- **Tabla · Acceso a mercados y financiación** (`market_access`). Columnas · Mercado · Rivales y sustitutos · Acceso y financiación · Transmisión económica. Declarar periodo, fuente y unidad comparable.

**3.14.1. Posición en la cadena de valor**


- **Tabla · Presión competitiva por alternativa** (`value_chain`). Columnas · Ámbito · Rival o sustituto · Mecanismo de presión · Prueba de ventaja. Declarar periodo, fuente y unidad comparable.

- **Tabla · Comparativa de competidores** (`peer_comparison`). Columnas · Empresa o ticker · Mercado y segmento · Productos y canales · Precio comparable · Ingresos · Crecimiento · Margen EBIT · FCF · ROIC · EV y múltiplos · Período · Fuente. Emisor y todos los rivales materiales, pares financieros diferenciados de competidores comerciales; comparabilidad explícita.

**3.15. Cuotas de mercado y posicionamiento competitivo**

Control · Cuota · Contrasta la cuota implícita con capacidad e historial de los rivales.

- Cálculos y contrastes · Cuota de muestra y límites de extrapolación


- **Tabla · Posición en una muestra comparable** (`market_sample`). Columnas · Año · Ventas del emisor en la muestra · Ventas del comparable · Clientes del emisor · Clientes del comparable. Declarar periodo, fuente y unidad comparable.

**3.15.1. Límites de comparabilidad**


- **Tabla · Cuotas y posicionamiento** (`market_share`). Columnas · Empresa · Mercado delimitado · Período · Cuota o posición documentada · Variación · Unidad · Fuente. Denominador común; N/D cuando no haya cuota verificable.

- **Gráfica · Cuotas de mercado y comparativa de competidores** (`competitive_position`). Formato · Barras comparativas. Series o dimensiones · Emisor · Pares de mercado · Cuota o posición. Cuotas en el mismo mercado y período; si faltan, posición documentada no cuantificada.

### 4. Análisis interno (`internal`)


**4.1. Capacidades comerciales**

Supuesto · Captación · Relaciona gasto comercial con altas netas y tiempo de recuperación.

- Cálculos y contrastes · Retención, coste de adquisición e ingreso por unidad compatible


- **Tabla · Métricas comerciales en ventanas equivalentes** (`unit_compare`). Columnas · Magnitud · Periodo comparable · Periodo actual. Declarar periodo, fuente y unidad comparable.

**4.1.1. Límites de las métricas por unidad**


- **Tabla · Capacidad comercial y economía unitaria** (`commercial_kpis`). Columnas · Período · Segmento · Clientes o usuarios · Retención o churn · ARPU o ticket · CAC · LTV · Canal · Fuente. KPIs publicados o calculables según sector; separar CAC/LTV de proxies.

**4.2. Capacidades técnicas y productivas**

Control · Capacidad · Compara demanda con capacidad instalada y plazo de ampliación.


- **Tabla · Capacidades técnicas y productivas** (`productive_capacity`). Columnas · Activo o proceso · Capacidad · Utilización · Coste unitario · Dependencia o cuello de botella · Período · Fuente. Instalaciones, tecnología, escala y calidad materialmente relevantes.

**4.3. Capacidad de innovación e I+D**

Supuesto · Innovación · Vincula inversión en desarrollo a hitos, probabilidad y ventas incrementales.


- **Tabla · Innovación e I+D** (`innovation_investment`). Columnas · Período · Gasto I+D · I+D sobre ventas · Proyecto o producto · Hito · Resultado o monetización · Fuente. Serie anual y proyectos materiales; no confundir anuncios con ejecución.

**4.4. Recursos humanos y organizativos**

Supuesto · Personal · Presupuesta salarios y remuneración en acciones sin duplicar la dilución.


- **Tabla · Recursos humanos y organizativos** (`human_capital`). Columnas · Período · Plantilla · Función o geografía · Rotación publicada · Productividad · Dependencia crítica · Fuente. Datos disponibles y riesgos de organización; métricas sectoriales equivalentes.

**4.5. Ventajas competitivas (MOAT)**

Supuesto · Ventaja duradera · Retención, costes de cambio y retorno incremental determinan cuánto dura la ventaja.


**4.5.1. Prueba de durabilidad de la ventaja**


- **Tabla · MOAT: evidencia, resistencia y comparación** (`moat_evidence`). Columnas · Mecanismo de ventaja · Evidencia y KPI · Emisor · Competidor de referencia · Diferencial observable · Durabilidad y erosión · Prueba de invalidación · Fuente. Marca, costes, escala, intangibles, red, costes de cambio, barreras regulatorias y distribución según aplicabilidad. Separar ausencia de evidencia de ausencia de moat.

- **Gráfica · Mapa comparativo de ventajas competitivas (MOAT)** (`moat_map`). Formato · Matriz cualitativa comparada. Series o dimensiones · Mecanismo · Duración · Comparables · Erosión. Mecanismos de moat del emisor y competidores con evidencia, límites y señales de erosión; sin ratings inventados.

**4.6. Escalabilidad y poder de fijación de precios**

Supuesto · Margen operativo · Compara el beneficio incremental con las ventas adicionales y la reacción a subidas de precio.


- **Tabla · Escala y poder de fijación de precios** (`pricing_power`). Columnas · Período · Producto o segmento · Precio o mix · Volumen · Margen o coste unitario · Retención · Evidencia de elasticidad · Fuente. Comparaciones homogéneas; no inferir causalidad de una sola correlación.

**4.7. Análisis VRIO**

Control · Persistencia · Comprueba que los recursos difíciles de imitar están organizados para generar caja.


- **Tabla · Recursos y capacidades VRIO** (`vrio_resources`). Columnas · Recurso · Valioso · Raro · Difícil de imitar · Organización para explotarlo · Conclusión · Evidencia. Una fila por recurso material, juicio cualitativo sustentado.

- **Gráfica · Matriz VRIO de recursos y capacidades** (`vrio`). Formato · Matriz cualitativa. Series o dimensiones · Valor · Rareza · Imitabilidad · Organización. Recursos frente a V/R/I/O con conclusión y evidencia.

### 5. Análisis económico-financiero (`financial`)


**5.1. Diagrama Sankey de la cuenta de resultados**

Control · Conciliación · Reconcilia ventas, costes y beneficio con la cuenta publicada antes de normalizar.

- Cálculos y contrastes · Peso sobre ventas y gastos · Remuneración, costes residuales y puente firmado de EBIT a neto


- **Tabla · Conciliación de la cuenta de resultados** (`income_bridge`). Columnas · Partida · Importe · Signo · Porcentaje de ingresos · Período · Moneda · Fuente. Último ejercicio y/o TTM homogéneo; cada flujo del Sankey conciliado con estados oficiales.

- **Gráfica · Diagrama Sankey de la cuenta de resultados** (`income_sankey`). Formato · Sankey financiero. Series o dimensiones · Ingresos por origen · Coste de ventas · Bruto · Gastos por función · EBIT · Resultado. Ingresos → coste de ventas → beneficio bruto → gastos operativos → EBIT → resultado financiero e impuestos → beneficio neto; mismo período, signos y conciliación.

- **Tabla · Comparación de la cuenta anual y el último periodo** (`income_compare`). Columnas · Partida · Importe anual · Peso anual en ventas · Importe intermedio · Peso intermedio en ventas. Declarar periodo, fuente y unidad comparable.

- **Gráfica · Cuenta de resultados del último ejercicio completo** (`income_sankey_annual`). Formato · Sankey financiero anual. Series o dimensiones · Ingresos · Costes · Gastos · Resultado operativo · Resultado neto anual. Indicar unidad, periodo, alcance y fuente.

- **Tabla · Gastos por naturaleza** (`expenses_nature`). Columnas · Partida · Importe anual · Peso anual en gastos · Importe intermedio · Peso intermedio en gastos. Declarar periodo, fuente y unidad comparable.

- **Tabla · Remuneración y pagos en acciones por función** (`payroll_function`). Columnas · Función · Retribución anual · SBC anual · Retribución intermedia · SBC intermedia. Declarar periodo, fuente y unidad comparable.

- **Gráfica · Gastos operativos por naturaleza y periodo** (`income_sankey_nature`). Formato · Desglose comparado. Series o dimensiones · Remuneración · Marketing · Otros gastos · Periodo anual e intermedio. Indicar unidad, periodo, alcance y fuente.

- **Tabla · Factores del coste de ventas** (`cost_drivers`). Columnas · Componente · Variación anual · Variación intermedia · Importe absoluto. Declarar periodo, fuente y unidad comparable.

- **Gráfica · Del EBIT al resultado neto** (`income_sankey_nonop`). Formato · Puente con signos. Series o dimensiones · EBIT · Resultado financiero · Impuestos · Resultado neto. Indicar unidad, periodo, alcance y fuente.

**5.2. Evolución histórica de ingresos y beneficios**

Supuesto · Año de partida · Elimina picos de ciclo y separa ajustes extraordinarios realmente no recurrentes.

- Cálculos y contrastes · EBITDA operativo, estacionalidad y LTM


- **Tabla · Cuenta de resultados histórica** (`income_history`). Columnas · Período · Ingresos · Crecimiento interanual · Coste de ventas · Beneficio bruto · EBITDA · D&A · EBIT · Resultado financiero · Impuestos · Beneficio neto · Fuente. Cinco a diez ejercicios según disponibilidad y ocho trimestres; reportado frente a ajustado separado.

- **Gráfica · Evolución de ingresos y crecimiento interanual** (`revenue_growth`). Formato · Barras y línea en paneles. Series o dimensiones · Ventas anuales · Variación anual · Ventas intermedias · Variación interanual. Ventas nominales y crecimiento interanual, cinco a diez ejercicios y últimos trimestres disponibles.

**5.3. Estructura de costes y márgenes**

Cálculo · EBIT · Aplica el margen operativo a ventas y comprueba los gastos que lo explican.

- Cálculos y contrastes · Efectos temporales, mezcla y margen normalizado


**5.3.1. Calidad del resultado y recuperación necesaria**


- **Gráfica · Evolución histórica de márgenes** (`margin_history`). Formato · Líneas temporales. Series o dimensiones · Márgenes históricos comparables · Cambio de régimen. Indicar unidad, periodo, alcance y fuente.

- **Tabla · Puente de beneficio bruto comparable** (`gross_bridge`). Columnas · Componente del puente entre periodos · Variación monetaria. Declarar periodo, fuente y unidad comparable.

**5.3.2. Efectos del calendario y normalización**


- **Tabla · Deterioro del margen bruto por ventana** (`gross_evidence`). Columnas · Ventana · Anterior · Actual · Caída · Temporal · Resto. Mostrar ajustes observados, efectos condicionales y magnitud sin identificar. No sumar periodos solapados.

- **Gráfica · Puente del margen bruto al operativo central** (`margin_bridge`). Formato · Barras por función. Series o dimensiones · Bruto · Costes comerciales · Prestación · Tecnología · Administración · EBIT. Indicar unidad, periodo, alcance y fuente.

- **Tabla · Costes y márgenes históricos** (`margin_cost_history`). Columnas · Período · Margen bruto · Margen EBITDA · Margen EBIT · Margen neto · I+D · Ventas y marketing · G&A · Otros costes · Fuente. Costes absolutos y sobre ventas; explicar variaciones y reclasificaciones.

- **Gráfica · Evolución de beneficios y márgenes bruto, EBITDA, EBIT y neto** (`profit_margins`). Formato · Líneas y barras. Series o dimensiones · Bruto · EBITDA · EBIT · Neto · Márgenes sobre ventas. Beneficios absolutos y márgenes bruto, EBITDA, EBIT y neto; evitar doble eje confuso.

**5.4. Generación de flujo de caja libre**

Cálculo · Caja · Concilia caja operativa menos inversión total, flujo de mantenimiento y flujo económico.

- Cálculos y contrastes · CFO − inversión total · FCF equivalente, normalizado y económico


- **Tabla · Conversión a efectivo en periodos comparables** (`cash_compare`). Columnas · Magnitud · Acumulado anterior · Acumulado actual. Declarar periodo, fuente y unidad comparable.

- **Tabla · Flujos de caja y conciliación FCF** (`cash_flow_history`). Columnas · Período · CFO · CapEx total · CapEx mantenimiento · CapEx crecimiento · FCF de caja · FCF normalizado · FCFF · SBC · Ajustes · Fuente. Separar definiciones y conciliarlas; no estimar mantenimiento como hecho.

- **Gráfica · Flujo operativo, CapEx, FCF de caja y FCF normalizado** (`cash_conversion`). Formato · Barras agrupadas y puente. Series o dimensiones · CFO · CapEx · FCF de caja · FCF normalizado. CFO, CapEx total/mantenimiento/crecimiento, FCF de caja, FCF normalizado y FCFF.

**5.4.1. Conciliación de flujo equivalente y efectivo**


- **Tabla · Flujo equivalente y efectivo por acción** (`equivalent_cash`). Columnas · Cierre · CFO equivalente · FCF equivalente · FCF efectivo · FCF equivalente por acción. Declarar periodo, fuente y unidad comparable.

**5.5. Balance y endeudamiento**

Cálculo · Deuda neta · Resta deuda y obligaciones y añade solo caja disponible para el accionista.


**5.5.1. Compromisos, arrendamientos y divisas**


- **Tabla · Balance y endeudamiento histórico** (`balance_history`). Columnas · Período · Activos · Caja e inversiones líquidas · Deuda financiera · Arrendamientos · Deuda neta · Patrimonio · Deuda neta sobre EBITDA · Fuente. Último balance y serie histórica; definición de deuda coherente con EV.

- **Tabla · Calendario de deuda y compromisos** (`debt_schedule`). Columnas · Instrumento · Principal · Moneda · Tipo de interés · Vencimiento · Garantías o covenants · Conversión o dilución · Fuente. Todos los vencimientos y obligaciones materiales; liquidez y límites de refinanciación.

- **Gráfica · Caja, deuda neta, deuda neta/EBITDA y vencimientos** (`leverage`). Formato · Barras y líneas en paneles. Series o dimensiones · Caja · Deuda · Deuda neta · Deuda neta sobre EBITDA · Vencimientos. Caja, deuda, deuda neta, deuda neta/EBITDA y vencimientos por año.

**5.6. ROIC y tasa de reinversión**

Cálculo · Reinversión · Contrasta crecimiento con retorno incremental y el capital adicional que requiere.

- Cálculos y contrastes · NOPAT / capital medio · Reinversión y retorno incremental con y sin obligaciones


- **Tabla · ROIC antes y después de obligaciones de adquisición** (`capital_adjustment`). Columnas · Periodo · NOPAT · ROIC inicial · ROIC con compromisos. Declarar periodo, fuente y unidad comparable.

- **Tabla · Rentabilidad del capital y reinversión** (`roic_history`). Columnas · Período · NOPAT · Capital invertido medio · ROIC · Reinversión · Tasa de reinversión · ROIC incremental · Definición y ajustes · Fuente. Series homogéneas; distinguir ROIC histórico de retorno incremental supuesto.

- **Gráfica · ROIC y tasa de reinversión** (`roic_reinvestment`). Formato · Líneas en paneles. Series o dimensiones · ROIC · Reinversión · Tasa de reinversión. ROIC, tasa de reinversión y ROIC incremental cuando sea calculable.

**5.7. Capital circulante**

Cálculo · Circulante · Resta el aumento de inventario y cobros pendientes netos de financiación operativa.

- Cálculos y contrastes · Circulante operativo y variación


- **Tabla · Capital circulante y conversión** (`working_capital`). Columnas · Período · Clientes · Inventarios · Proveedores · Otros saldos operativos · Capital circulante · Variación · DSO · DIO · DPO · Fuente. Separar efectivo operativo de pasivos financieros; métricas equivalentes por sector.

**5.8. Dilución y evolución del beneficio por acción**

Cálculo · Acciones · Incluye emisiones, conversión y recompras financiadas. Divide por las acciones de salida.

- Cálculos y contrastes · FCF por acción antes y después de SBC


**5.8.1. Ejecución financiera por acción y remuneración en acciones**


- **Tabla · Flujo por acción antes y después de remuneración en acciones** (`cash_per_share`). Columnas · Periodo · CFO · CapEx total · FCF · SBC · Acciones medias equivalentes · FCF por acción · Flujo neto de SBC por acción. Declarar periodo, fuente y unidad comparable.

- **Tabla · Acciones, BPA y FCF por acción** (`per_share_history`). Columnas · Período · Acciones básicas · Acciones diluidas · Acciones al cierre · SBC · Emisiones · Recompras · BPA diluido · FCF por acción · Fuente. Conciliar acciones de fin de período con medias ponderadas; splits y derechos de conversión.

- **Gráfica · Evolución de acciones diluidas, SBC y recompras** (`dilution`). Formato · Barras y línea. Series o dimensiones · Acciones medias · Acciones al cierre · SBC · Recompras. SBC, emisiones, recompras y evolución del número de acciones, en paneles separados.

- **Gráfica · Evolución del BPA y FCF por acción** (`per_share`). Formato · Líneas. Series o dimensiones · BPA · FCF por acción. BPA diluido y FCF por acción, histórico comparable y ajustado por splits.

**5.9. Banderas rojas contables**

Riesgo · Calidad contable · Investiga ajustes repetidos, deterioros y brechas entre beneficios y caja antes de aceptar el caso.


- **Tabla · Banderas rojas contables** (`accounting_flags`). Columnas · Hallazgo · Período · Importe o métrica · Conciliación · Materialidad · Explicación alternativa · Fuente · Estado. Devengos, ajustes no GAAP, SBC, partes relacionadas, auditor, capitalización y demás señales materiales.

### 6. Equipo directivo y gobierno corporativo (`management`)


**6.1. Análisis individual de los principales directivos**

Control · Responsabilidad · Relaciona cada decisión clave con el historial verificable del responsable.


- **Tabla · Composición e independencia del consejo** (`board_composition`). Columnas · Consejero · Desde · Independencia al documento · Comité/función · Experiencia · Prueba. Declarar periodo, fuente y unidad comparable.

**6.1.1. Dirección e incentivos**


**6.1.2. Capacidades y pruebas pendientes**


- **Tabla · Capacidad directiva y prueba pendiente** (`management_evidence`). Columnas · Responsable · Hecho documentado · Evaluación y criterio para contrastarla. Declarar periodo, fuente y unidad comparable.

- **Tabla · Equipo directivo de la empresa** (`management_individual`). Columnas · Directivo · Cargo · Fecha de nombramiento · Antigüedad · Trayectoria y empresas anteriores · Experiencia sectorial · Responsabilidades · Hitos y resultados verificables · Riesgos o incidencias acreditadas · Fuente y fecha. Una fila por CEO, CFO, COO, CTO y restantes cargos materiales; fundador, presidente o consejeros clave cuando proceda.

**6.2. Comparación de equipos directivos con competidores**

Control · Gestión relativa · Compara retornos y gasto por unidad con rivales en el mismo ciclo.


- **Tabla · Comparación de equipos directivos de competidores** (`management_peers`). Columnas · Empresa · Directivo · Cargo equivalente · Fecha de nombramiento y antigüedad · Experiencia sectorial y trayectoria · Resultados durante su mandato · Incentivos y propiedad divulgados · Fortalezas y riesgos comparables · Fuente y fecha. Emisor y todos los competidores materiales de 3.14; una fila por directivo/función equivalente. Distinguir N/D y cargos no equivalentes; no inventar retribución privada ni ratings.

**6.3. Trayectoria profesional y reputación**

Riesgo · Credibilidad · Reduce el peso de objetivos sin respaldo y documenta incidentes de gobierno.


**6.3.1. Resultados en mandatos previos**


- **Tabla · Antecedentes de las organizaciones dirigidas** (`prior_mandates`). Columnas · Responsable · Organización · Mandato · Evento · Resultado documentado · Prueba en el emisor. Declarar periodo, fuente y unidad comparable.

**6.3.2. Evidencia adversa de ejecución**


- **Tabla · Trayectoria y ejecución directiva** (`executive_track_record`). Columnas · Directivo · Empresa o mandato · Período · Decisión o hito · Resultado verificable · Contexto y atribución · Fuente. Logros, fallos y cambios de rol materiales; no atribuir resultados de empresa sin evidencia.

**6.4. Remuneración e incentivos**

Supuesto · Incentivos · Incluye el coste del plan retributivo y contrasta sus metas con creación de valor por acción.


**6.4.1. Conflictos y operaciones vinculadas**


**6.4.2. Exposición económica de los directivos**


- **Tabla · Retribución y derechos de participación** (`pay_exposure`). Columnas · Ejecutivo · Salario divisa de valoración · Acciones/opciones concedidas divisa de valoración · Remuneración total divisa de valoración · Acciones existentes atribuidas · Derechos adquiribles · Participación económica existente. Declarar periodo, fuente y unidad comparable.

- **Tabla · Remuneración e incentivos** (`executive_pay`). Columnas · Empresa · Directivo · Ejercicio · Salario · Bonus · Equity y opciones · Retribución total · KPIs y condiciones · Vesting · Fuente. Emisor y pares cuando se divulgue; misma moneda y convención o señalar diferencias.

**6.5. Skin in the game y estructura accionarial**

Riesgo · Gobierno · Evalúa control, vinculadas y derechos minoritarios antes de aceptar una posición.

- Cálculos y contrastes · Valor económico / remuneración y diferencia frente a voto


**6.5.1. Incentivos y control**


**6.5.2. Contrapesos y sucesión**


- **Tabla · Propiedad, voto y gobierno** (`ownership_governance`). Columnas · Titular · Cargo o tipo de accionista · Acciones económicas · Porcentaje económico · Derechos de voto · Opciones o instrumentos · Fecha · Fuente. Insiders, titulares relevantes y clases de acción; distinguir beneficiario y poder de voto.

**6.5.3. Participación frente a retribución**


- **Tabla · Valor de la participación sobre remuneración** (`stake_pay`). Columnas · Ejecutivo · Acciones emitidas atribuidas · Derechos excluidos · Valor atribuido · Remuneración anual · Valor sobre remuneración. Declarar periodo, fuente y unidad comparable.

**6.6. Cumplimiento histórico de objetivos y guidance**

Control · Fiabilidad · Distingue precisión anual, sesgo y planes plurianuales. Cada conclusión modifica o mantiene una hipótesis explícita de 9.1. Contrasta el precio con y sin esa información y explica el efecto en cada magnitud.

- Cálculos y contrastes · Desviación frente a mínimo, centro y máximo por objetivo


- **Tabla · Cronología de previsiones y alcance** (`guidance_timeline`). Columnas · Fecha · Ventas · Métrica de beneficio · Margen implícito · Alcance. Declarar periodo, fuente y unidad comparable.

**6.6.1. Cronología y evaluación de previsiones**


- **Tabla · Desviación frente al punto medio** (`guidance_midpoints`). Columnas · Ejercicio · Guía anual de referencia y fecha, importe · Punto medio, importe · Realizado, importe · Realizado menos punto medio, importe · Fuentes. Declarar periodo, fuente y unidad comparable.

- **Tabla · Guidance frente a ejecución** (`guidance_record`). Columnas · Fecha del anuncio · Ejercicio objetivo · Métrica · Guía inicial · Revisiones · Resultado · Desviación · Fuente. Al menos cinco ejercicios cuando haya guidance; mismo denominador GAAP/no GAAP.

- **Gráfica · Guidance de la dirección frente a resultados realizados** (`guidance_actual`). Formato · Barras comparativas o puntos con rangos. Series o dimensiones · Objetivo · Resultado realizado · Periodo. Guía inicial/revisada frente a resultado, por ejercicio y métrica.

**6.6.2. Previsión y resultado**


**6.6.3. Revisión del plan estratégico**


**6.6.4. Desviaciones y excepciones**


- **Tabla · Ejecución de ingresos** (`credibility_sales`). Columnas · Publicado · Ejercicio · Mín. · Centro · Máx. · Real · Δ mín. · Δ centro · Δ máx.. Guía inicial, revisiones y cierre. Documentar adquisiciones, cambios de definición y explicación verificable.

- **Tabla · Ejecución de rentabilidad** (`credibility_profit`). Columnas · Publicado · Ejercicio · Mín. · Centro · Máx. · Real · Δ mín. · Δ centro · Δ máx.. Separar indicador ajustado y contabilizado. Medir errores con signo y sesgo, sin probabilidades.

**6.6.5. Política de ejecución y dictamen**


- **Tabla · Dictamen de fiabilidad de la dirección** (`direction_verdict`). Columnas · Aspecto · Dictamen · Evidencia favorable y adversa · Implicación para 9.1. Cierre obligatorio de 6.6. Siete conclusiones documentadas por horizonte, sesgo, plan vigente, evidencia, reservas y consecuencias.

**6.7. Política de asignación de capital**

Cálculo · Destino de caja · Asigna efectivo a inversión, adquisiciones, dividendos, deuda o recompras una sola vez.

- Cálculos y contrastes · Crecimiento orgánico neto de adquisiciones · Fuentes y usos, flujo de inversión y financiación


**6.7.1. Ejecución y asignación**


**6.7.2. Caso de inversión material**


**6.7.3. Evaluación conjunta y diligencia pendiente**


- **Tabla · Adquisiciones e inversiones materiales** (`acquisition_returns`). Columnas · Operación · Fecha · Capital comprometido · Objetivo declarado · Retorno o resultado observado · Deterioro o desviación · Fuente. Operaciones materiales, compromisos pendientes y seguimiento de retorno cuando se divulgue.

- **Tabla · Asignación de capital** (`capital_allocation`). Columnas · Período · FCF de caja · CapEx crecimiento · Adquisiciones · Recompras netas · Dividendos · Amortización de deuda · Financiación o emisión · Variación de caja · Fuente. Cinco ejercicios y últimos trimestres; conciliación de fuentes y usos sin doble contar.

- **Gráfica · Asignación de capital: reinversión, adquisiciones, recompras, deuda y dividendos** (`capital_allocation`). Formato · Barras apiladas o puente. Series o dimensiones · Inversión · Adquisiciones · Retornos al accionista · Variación de caja. Fuentes y usos de capital, CapEx expansión, M&A, recompras, deuda y dividendos, sin doble conteo.

### 7. Síntesis y análisis estratégico (`strategy`)


**7.1. Debilidades**

Riesgo · Fragilidad · Asocia cada debilidad a un coste o una menor productividad en el escenario adverso.


**7.2. Amenazas**

Riesgo · Choques · Delimita intensidad y duración de un evento externo y el efectivo necesario para resistirlo.


**7.3. Fortalezas**

Supuesto · Fortalezas · Mantén ventajas solo mientras se observen en margen, retención o rentabilidad del capital.


**7.4. Oportunidades**

Supuesto · Expansión · Exige demanda, plazo y coste de entrada antes de añadir ventas.


**7.5. Matriz DAFO**

Control · Síntesis · Agrupa riesgos correlacionados para evitar descontar dos veces el mismo problema.


- **Tabla · DAFO: síntesis documentada** (`swot_evidence`). Columnas · Cuadrante · Factor · Evidencia · Impacto · Variable financiera · Fuente. Los cuatro cuadrantes, factores concretos y trazables.

- **Gráfica · Matriz gráfica DAFO — cuatro cuadrantes** (`swot`). Formato · Matriz 2 × 2. Series o dimensiones · Debilidades · Amenazas · Fortalezas · Oportunidades. Debilidades, amenazas, fortalezas y oportunidades; factores priorizados y referencias.

**7.6. Matriz CAME — corregir, afrontar, mantener y explotar**

Decisión · Respuesta · Estima plazo, desembolso y efecto de cada medida correctora.


- **Tabla · CAME: acciones estratégicas** (`came_actions`). Columnas · Categoría CAME · Factor DAFO · Acción · Dirección o propuesta del analista · Estado · KPI · Impacto · Fuente. Corregir, afrontar, mantener y explotar; distinguir acciones reales de recomendaciones analíticas.

- **Gráfica · Matriz CAME — respuestas estratégicas** (`came`). Formato · Matriz 2 × 2. Series o dimensiones · Corregir · Afrontar · Mantener · Explotar. Corregir, afrontar, mantener, explotar; separar acciones observadas y propuestas.

**7.7. Estrategia empresarial y objetivos**

Supuesto · Estrategia · Convierte objetivos en unidades, precios, capacidad y necesidades financieras.


**7.8. Evaluación crítica de la estrategia de la dirección**

Control · Factibilidad · Descarta planes incompatibles con balance, capacidad o historial de ejecución.


- **Tabla · Estrategia y objetivos frente a ejecución** (`strategic_execution`). Columnas · Objetivo · Fecha y horizonte · KPI objetivo · Ejecución observada · Desviación · Implicación · Fuente. Objetivos materiales publicados y análisis crítico.

### 8. Hipótesis, crecimiento y catalizadores (`drivers`)


**8.1. Motores de crecimiento**

Cálculo · Crecimiento · Descompone ventas en clientes, frecuencia y precio para proyectar cada año.


**8.1.1. Precio, captación e inversión**


**8.1.2. Integración y ventaja competitiva**


- **Tabla · Evidencia y prueba de los motores** (`driver_tests`). Columnas · Motor · Evidencia actual y mecanismo · Papel en los escenarios y prueba siguiente. Declarar periodo, fuente y unidad comparable.

- **Tabla · Motores de crecimiento** (`growth_drivers`). Columnas · Driver · Segmento · Mecanismo · Base observada · Hipótesis · Capital requerido · Riesgo · Fuente. Motores actuales y futuros, sin doble contar ingresos.

**8.2. Crecimiento orgánico e inorgánico**

Control · Perímetro · Separa compras de crecimiento orgánico e incorpora contraprestación, deuda y acciones.

- Cálculos y contrastes · Atribución por precio, volumen, adquisición y perímetro


**8.2.1. Cambios de perímetro**


**8.2.2. Mezcla de productos y precios**


**8.2.3. Mejora regional y evidencia**


**8.2.4. Puente orgánico y adquirido**


- **Tabla · Puente de crecimiento orgánico e inorgánico** (`growth_bridge`). Columnas · Período · Crecimiento reportado · Volumen · Precio y mix · Adquisiciones · Divisas · Residual · Fuente. Conciliar con ventas reportadas; N/D si no hay descomposición.

**8.3. Nuevas oportunidades de negocio**

Supuesto · Nuevas líneas · Incluye lanzamientos con inversión inicial y curva de adopción explícitas.


**8.4. Opcionalidades futuras**

Riesgo · Opciones · Deja hitos sin validar en un escenario condicionado y evita sumarlos al central.


- **Tabla · Opcionalidades y nuevos negocios** (`optionality`). Columnas · Oportunidad · Evidencia · TAM accesible · Hitos · Inversión requerida · Escenario que la incorpora · Límite · Fuente. Separar opciones no incorporadas de flujos ya proyectados.

**8.5. Catalizadores e indicadores de seguimiento**

Decisión · Seguimiento · Fija indicador, fecha y umbral que obligan a revisar una hipótesis.


**8.5.1. Calendario de reconocimiento**


**8.5.2. Competencia y coste**


**8.5.3. Extraordinarios y acciones**


**8.5.4. Calidad de caja**


**8.5.5. Traducción a escenarios**


**8.5.6. Resultados que cambiarían la decisión**


- **Tabla · KPIs, catalizadores e hitos** (`operating_kpi_watch`). Columnas · KPI o evento · Último dato · Período · Objetivo o umbral · Próxima fecha · Escenario afectado · Fuente. Seguimiento verificable y condiciones de cambio de tesis.

- **Gráfica · Evolución de los principales indicadores operativos del negocio** (`operating_kpis`). Formato · Series temporales por KPI. Series o dimensiones · Unidades activas · Ingreso por unidad · Trayectoria reciente. Clientes, retención, ARPU, volumen, ARR, backlog u otros indicadores sectoriales publicados.

### 9. Proyecciones financieras y valoración (`valuation`)


**9.1. Hipótesis de partida**

Supuesto · Entradas · Fija fecha, unidades, ejercicio inicial y supuestos por escenario.

- Cálculos y contrastes · Margen exigido por el plan · Efecto de cambios de coste y capacidad


**9.1.1. Alcance del cierre**


**9.1.2. Ingresos y unidades**


**9.1.3. Gastos exigidos por el plan**


**9.1.4. Del compromiso a la base**


**9.1.5. Inversión, escala y calidad de caja**


**9.1.6. Presupuesto de coste en el año del plan**


**9.1.7. Horizonte de salida**


**9.1.8. Conciliación de objetivos y escenario central**


- **Tabla · Conciliación de los dos mínimos de dirección** (`goal_landing`). Columnas · Magnitud · Objetivo · Ajuste firmado · Base · Sin explicar. Por cada objetivo vigente o ausencia justificada. Una fila por magnitud con los movimientos explicados.

**9.1.9. Margen requerido y coste por unidad**


- **Tabla · Coste de ventas por abonado equivalente y margen de 2030** (`cost_path`). Columnas · Hipótesis · Coste de referencia · Coste adicional · Bruto · EBIT · Ajustado. Comparar coste requerido, observado y capacidad necesaria para cerrar la diferencia en la unidad operativa del sector.

- **Tabla · Credibilidad y presupuesto** (`guide_link`). Columnas · Caso · Ventas del periodo de enlace · Beneficio ajustado del periodo · Ventas anuales · Beneficio ajustado anual · Unidades · Ingreso unitario · EBIT anual. Adaptar trimestre o periodo. Conciliar previsión reciente, histórico, metas de largo plazo y desviaciones.

- **Tabla · Hipótesis del modelo por escenario** (`valuation_inputs`). Columnas · Escenario · Ejercicio · Variable · Hipótesis · Unidad · Dato ancla · Justificación · Rango o sensibilidad · Fuente. Bear, Base y Bull año a año; distinguir estimación propia, consenso y dato.

- **Tabla · Del dictamen a las hipótesis y al valor** (`direction_effect`). Columnas · Magnitud · Sin historial · + Ingreso · + Eficiencia · Base · Plan. Aislar cada mecanismo frente al contrafactual y conciliar ventas, márgenes, FCF, emisión, acciones, múltiplo, precio y CAGR. Adaptar los pasos al emisor.

- **Gráfica · Cómo cambian las hipótesis el precio de salida** (`direction_path`). Formato · Precio por acción en la divisa del emisor. Series o dimensiones · Contrafactual · Cambios sucesivos · Base · Plan. Contrafactual operativo, cambios sucesivos, Base y plan. Mostrar solo precios elegibles y evitar una prima de credibilidad duplicada.

**9.2. Proyecciones financieras a cinco años**

Cálculo · Proyección · Encadena ventas, resultados, impuestos, caja y acciones durante el periodo explícito.

- Cálculos y contrastes · Volumen medio × ingreso unitario × periodos · Conciliación a NOPAT y FCFF


- **Tabla · Unidades, ingreso unitario y ventas por escenario** (`operating_path`). Columnas · Caso · Año · Variación de unidades · Cierre · Media · Variación del ingreso unitario · Ingreso por unidad y periodo · Ventas · Variación de ventas. Unidades operativas, volumen, precio, mezcla y perímetro. Adaptar al negocio.

- **Tabla · Costes y persistencia** (`margin_drivers`). Columnas · Caso · Año · Margen bruto · Comercial · Prestación · Tecnología · Administración · EBIT · Administración en importe. Identificar costes por función, temporalidad, evidencia rival y palanca cuantitativa.

**9.2.1. Del resultado ajustado a efectivo**


**9.2.2. Periodo de enlace**


**9.2.3. Criterio contable y proyección**


- **Tabla · Del resultado ajustado al operativo** (`earnings_bridge`). Columnas · Caso · Año · Ajustado · Acciones · Otros · EBITDA · D&A · EBIT · NOPAT. Separar ajustes excepcionales y desembolsos de remuneración.

- **Tabla · Inversión, circulante y retorno incremental** (`investment_bridge`). Columnas · Caso · Año · CapEx · Mant. · Acc. cap. · ΔCC · FCF norm. · FCFF · R. incr.. Declarar periodo, fuente y unidad comparable.

- **Tabla · Cuenta de resultados proyectada** (`projected_income`). Columnas · Escenario · Ejercicio · Ingresos · Crecimiento · Beneficio bruto · EBITDA · D&A · EBIT · Intereses · Impuestos · Beneficio neto · BPA. Cinco ejercicios por escenario, conectados al último dato observado.

- **Tabla · Flujo de caja y balance proyectados** (`projected_cash_balance`). Columnas · Escenario · Ejercicio · CFO · CapEx mantenimiento · CapEx crecimiento · Variación circulante · FCF · Caja · Deuda · Acciones diluidas · Acciones ordinarias al cierre. Cinco ejercicios por escenario; conciliación de FCF y financiación.

- **Gráfica · Ingresos proyectados por escenario** (`scenario_fundamentals`). Formato · Líneas por escenario. Series o dimensiones · Ventas por periodo y escenario. Mismo horizonte y perímetro que el margen y el flujo proyectados.

- **Gráfica · Margen operativo proyectado** (`scenario_margin`). Formato · Líneas por escenario. Series o dimensiones · Margen EBIT por periodo y escenario. Mismos escenarios, periodos y perímetro que las ventas.

- **Gráfica · Flujo económico proyectado** (`scenario_fcff`). Formato · Líneas por escenario. Series o dimensiones · FCFF por periodo y escenario. Mismos escenarios, periodos y perímetro que las ventas.

**9.3. Necesidades de inversión y financiación**

Cálculo · Financiación · Cubre déficits, respeta caja mínima y refleja el coste del capital captado.

- Cálculos y contrastes · Saldo antes y después de pagos, comisiones y dilución


**9.3.1. Calendario de obligaciones**


**9.3.2. Otros compromisos**


**9.3.3. Capital externo condicionado**


**9.3.4. Coste y dilución**


**9.3.5. Límite de continuidad**


- **Tabla · Calendario de tesorería y dilución** (`funding_path`). Columnas · Caso · Año · Pagos · Flujo disponible · Emisión · Acciones nuevas · Retribución en acciones · Liquidez · Títulos. Ensayar ruptura intermedia, límites finitos, precio de emisión y derechos.

- **Tabla · Límites de financiación y holgura** (`funding_caps`). Columnas · Caso · Renovación · Emisión bruta · Títulos · Margen en títulos · Deuda final. Declarar periodo, fuente y unidad comparable.

- **Tabla · Inversión, financiación y dilución** (`financing_projection`). Columnas · Escenario · Período · Caja inicial · Flujo disponible · Inversión · Vencimientos · Deuda nueva · Emisión · Recompras · Caja final · Acciones finales. Anual o mensual cuando el riesgo de liquidez lo exija; comprobar capacidad de financiación.

- **Tabla · Primera ruptura de liquidez** (`first_shortfall`). Columnas · Caso · Mes · Inicio · Pagos · Tras pagos · Fin de mes. Declarar periodo, fuente y unidad comparable.

**9.4. Análisis histórico de múltiplos**

Decisión · Múltiplo · Selecciona desde los cierres posteriores y la economía terminal sin leer el objetivo anterior. Si falta evidencia de duración, reconstruye la caja sostenible. Calcula la persistencia implícita al final y refuta la decisión en G04.


**9.4.1. Divergencia entre negocio y cotización**

Fechar el primer dato común y medir la diferencia de crecimiento.

- Análisis · Ventas LTM, cotización y múltiplos: lectura conjunta · ¿Cuánta caja respalda la cotización? · Divergencia entre clientes, caja y precio

- Cálculos y contrastes · Ventas LTM y cambio indexado con fecha común


- **Gráfica · Ventas LTM frente a cotización indexada** (`sales_price_indexed`). Formato · Barras de ventas y línea de precio, eje porcentual común. Series o dimensiones · Ventas LTM indexadas · Cotización comparable indexada. Cinco años, frecuencia trimestral, base 0 % común; cierres ajustados por splits, sin dividendos. Datos conocidos a cada fecha, fechas de publicación y de mercado; no unir datos futuros ni rellenar huecos.

- **Gráfica · Clientes, ventas, beneficio bruto y precio** (`operating_scale`). Formato · Índice común por trimestre. Series o dimensiones · Volumen · Ventas · Cotización indexada. Adaptar unidad operativa al sector. Fechar el primer dato homogéneo y separar series reexpresadas.

**9.4.2. Evolución histórica de múltiplos**

Contrastar múltiplos de ventas, beneficio y caja con el mismo calendario.


- **Gráfica · Ventas LTM frente a múltiplos de valoración** (`sales_multiple_overlay`). Formato · Barras de ventas LTM absolutas y líneas de múltiplos en doble eje rotulado. Series o dimensiones · Ventas LTM · Precio sobre ventas · EV sobre ventas. Cinco años, mismo calendario; EV/ventas LTM como referencia industrial y P/S como contraste cuando sea calculable; alternativa sectorial justificada. Compresión/expansión, rango histórico, puente a valoración; sin retorno automático al múltiplo medio.

- **Gráfica · Precio pagado por la actividad** (`operating_market`). Formato · Múltiplos simultáneos. Series o dimensiones · EV sobre ventas · EV sobre bruto · Capitalización. Contrastar EV por ventas y bruto frente a capitalización por ventas o equivalentes sectoriales.

- **Gráfica · Ventas LTM y EV sobre las dos medidas de caja** (`sales_cash_ltm`). Formato · Doble eje trimestral. Series o dimensiones · Ventas LTM · EV sobre FCF normalizado. Barras de ventas y líneas de EV/FCF normalizado continua y convencional discontinua. Mostrar por separado el corte de valoración.

**9.4.3. Justificación económica de la divergencia**

Separar demanda, coste, capital y efecto del denominador.

- Análisis · Qué explica la divergencia

- Cálculos y contrastes · Descomposición de la divergencia entre precio y negocio


- **Gráfica · Del beneficio bruto a la caja económica** (`operating_conversion`). Formato · Margen sobre ventas LTM. Series o dimensiones · Bruto · EBIT · FCF normalizado · FCFF económico. Mostrar EBIT, FCF normalizado y económico junto al bruto con signo y política de reinversión.

- **Gráfica · Caja LTM y sus múltiplos** (`cash_multiple_ltm`). Formato · Barras agrupadas y líneas en doble eje. Series o dimensiones · FCF normalizado · FCF de caja · Múltiplos respectivos. FCF normalizado y CFO menos CapEx total con sus respectivos múltiplos. Mismos cierres y leyenda que el gráfico de ventas.

- **Gráfica · Divergencia de ventas, caja y precio** (`cash_price_divergence`). Formato · Tres series en porcentaje. Series o dimensiones · Ventas · Flujo normalizado · Cotización con base común. Base común de 0 % con FCF normalizado inicial positivo. Identificar fecha y recorte o separar serie sin base válida.

**9.4.4. Referencias de valoración**

Comparar historia, observación actual y pares con perímetros homogéneos.

- Cálculos y contrastes · EV, múltiplos, distribución y elegibilidad


- **Tabla · Serie histórica reproducible de ventas, precio y múltiplos** (`sales_market_history`). Columnas · Período fiscal · Fecha de publicación · Fecha de mercado · Ventas LTM · Precio ajustado por splits · Acciones compatibles · Capitalización · EV · P/S LTM · EV/ventas LTM · Ventas indexadas · Precio indexado · Fuente y ajuste. Mismos puntos y moneda de los dos gráficos; registrar componentes EV, precio sin ajuste y base común en el registro numérico; N/D y motivo, sin datos futuros.

- **Tabla · Distribución y contraste de múltiplos** (`multiple_distribution`). Columnas · Múltiplo · Observaciones · Mínimo · Mediana · Media · Máximo · Desviación muestral · Referencia fechada · Diferencia frente a mediana. Excluir denominadores no significativos. Identificar muestra, posición actual y sesgos.

- **Tabla · Múltiplos históricos, actuales y pares** (`multiples_history`). Columnas · Empresa · Fecha o ejercicio · Precio · Capitalización · EV · BPA · EBITDA · EBIT · FCF pertinente · PER · EV/EBITDA · EV/EBIT · EV/FCF · Fuente. Cinco a diez ejercicios y múltiplo actual; períodos homogéneos, denominadores negativos N/M, comparables sectoriales.

- **Gráfica · Múltiplos históricos, actuales y comparables** (`historical_multiples`). Formato · Líneas y barras comparativas. Series o dimensiones · Múltiplos válidos · Referencia histórica · Pares. Múltiplos históricos, actuales y pares, con denominadores coherentes.

- **Tabla · Histórico operativo trimestral** (`operating_kpis`). Columnas · Periodo · Cierre · Unidades activas · Canal principal · Total por unidad · Ventas · Bruto · Captación · Dato posterior. Usuarios activos o unidad equivalente, ARPU, adquisición, retención y bajas. Explicar ausencias.

- **Tabla · Fundamentales y precio tras resultados** (`operating_ltm`). Columnas · Periodo · Bruto · EBIT · FCF normalizado · FCFF económico · Acciones · Capitalización · EV sobre bruto · EV sobre ventas. Precio tras publicación y múltiplos de idéntica fecha con deuda y acciones conocidas.

- **Tabla · Caja y múltiplos después de resultados** (`cash_market_history`). Columnas · Periodo · Publicación · Cierre · Precio · Ventas · EV · FCF norm. · FCF conv. · EV / N · EV / C. Alinear cierre fiscal y fecha de publicación con la observación de mercado posterior.

- **Tabla · Comparación de flujos y múltiplos de pares** (`peer_context`). Columnas · Par · EV · FCF norm. FY · EV / N · FCF caja LTM · EV / caja. Declarar periodo, fuente y unidad comparable.

**9.4.5. Dictamen sobre el gap**

Clasificar la divergencia y explicar su efecto sobre la valoración.

- Cálculos y contrastes · Conciliación de múltiplos financieros y económicos


- **Tabla · Dictamen de divergencia y valoración** (`market_verdict`). Columnas · Indicador · Resultado. Distinguir divergencia observada, explicación económica y efecto sobre la selección del múltiplo.

**9.4.6. Selección del múltiplo terminal**

Justificar la tasa, madurez, retorno y duración de la ventaja. Elegir el múltiplo desde el flujo.

- Análisis · G03 · Elección del múltiplo · Evidencia para el múltiplo · Tasa y madurez · Rentabilidad y transición · Duración

- Cálculos y contrastes · FCFF = NOPAT × (1 − g / retorno incremental) · Transición descontada y EV / FCF


- **Tabla · Reinversión y duración** (`terminal_evidence`). Columnas · Caso · Capital · Retorno incremental · Crecimiento de salida · Crecimiento perpetuo · Valor de la transición · Valor de continuidad · FCF normalizado · EV sobre flujo normalizado. Histórico y pares admisibles, transición, tasa, rentas defendibles y riesgos sin duplicar.

- **Tabla · Transición de crecimiento** (`terminal_path`). Columnas · Caso · Año · Crecimiento · Ventas · NOPAT · Reinversión · FCFF · Valor al horizonte. Convergencia por escenario y rendimiento incremental contrastado.

- **Tabla · Flujo de continuidad y múltiplo resultante** (`cash_choice`). Columnas · Caso · Flujo posterior a la transición · Valor de continuidad · EV en la salida · EV sobre FCF · Precio por acción. Declarar periodo, fuente y unidad comparable.

**9.4.7. Sensibilidad y condiciones de invalidación**

Identificar qué invalidaría la elección y conservar la conciliación de fuentes.

- Análisis · G04 · Qué invalidaría la elección

- Cálculos y contrastes · Recalcular bajo referencias alternativas y suspender múltiplos sin denominador válido


- **Tabla · Sensibilidad estática del múltiplo de salida** (`cash_exit_sensitivity`). Columnas · Referencia · EV / FCF · Precio por acción · CAGR · Entrada 15 %. Elegido, actual, mediana, media, pares y actual ±20 %. Documentar cada N/M o N/D y el puente de derechos.

- **Tabla · Conciliación de caja observada** (`cash_trace`). Columnas · Periodo · CFO · CapEx · EBIT · D&A · Mant. · ΔCC · Ajuste · Fuente. Declarar periodo, fuente y unidad comparable.

- **Tabla · Puente de capitalización y valor de empresa** (`cash_ev`). Columnas · Periodo · Fecha títulos · Acciones · Deuda · Caja · Inversiones · Ventas Δ · FCF Δ · Precio Δ. Declarar periodo, fuente y unidad comparable.

**9.5. Valoración por múltiplos**

Cálculo · Valor del negocio · Multiplica el flujo sostenible por un múltiplo compatible, o usa beneficio por acción con PER.

- Cálculos y contrastes · Financiación neta, ejercicio de derechos, conversión y precio por acción · Atribución secuencial de cambios de valor


- **Tabla · Derechos y puente al precio** (`price_claims`). Columnas · Caso · EV · Deuda neta · Cobros · Acc. previas · Ejercicio · Finales · Precio por acción. Declarar periodo, fuente y unidad comparable.

**9.5.1. Derechos, financiación y precio**


- **Tabla · Efecto de cambios en títulos** (`dilution_alternative`). Columnas · Caso · Δ títulos netos · Precio base del caso · Precio alternativo. Declarar periodo, fuente y unidad comparable.

- **Tabla · Cobros y cobertura de convertibles** (`rights_cover`). Columnas · Caso · Precio sin cobro · Cobro por cobertura · Precio cubierto · Precio DCF · Cobro en DCF · Precio DCF cubierto. Declarar periodo, fuente y unidad comparable.

- **Tabla · Atribución de cambios de valor** (`value_bridge`). Columnas · Paso · Primera base de comparación · Variación frente a la primera · Segunda base de comparación · Variación frente a la segunda. Pasos ordenados de ventas, margen, caja, financiación y múltiplo. En alta nueva comparar sensibilidad definida.

- **Tabla · Variación frente a la edición anterior** (`revision_comparison`). Columnas · Magnitud · Edición de referencia · Edición revisada. Declarar periodo, fuente y unidad comparable.

- **Tabla · Puente al accionista y valoración por múltiplos** (`multiple_valuation`). Columnas · Escenario · Métrica terminal · Múltiplo terminal · EV · Caja y deuda · Otros derechos · Equity · Acciones diluidas · Precio por acción · Justificación. Tres escenarios; cálculo completo y múltiplo sustentado.

- **Tabla · Contraste por valor de empresa sobre ventas** (`sales_crosscheck`). Columnas · Caso · EV / ventas · FCFF / ventas · EV modelo / FCFF · Precio por acción · CAGR · EV / FCFF exigido. Declarar periodo, fuente y unidad comparable.

- **Tabla · Valoración oficial MIDAS** (`official_exit`). Columnas · Caso · EV / FCF · Precio por acción · CAGR fechas · CAGR 5 años · Entrada 15 % · Viabilidad. Por escenario y en la divisa del emisor. Referencia y fecha, múltiplo, objetivo, ambos horizontes, entrada y continuidad.

- **Tabla · Del cálculo de contraste al valor por acción** (`price_reconciliation`). Columnas · Concepto · Unidad · Contraste · MIDAS · Explicación económica. Conciliar definiciones de flujo, múltiplo, deuda y liquidez, efectivo de ejercicio, opciones, convertibles, títulos y retorno.

**9.6. Descuento de flujos de caja (DCF)**

Cálculo · Valor descontado · Descuenta flujos y residual a la misma fecha. Contrasta reinversión, crecimiento y coste del capital.

- Cálculos y contrastes · Valor de continuidad = FCFF siguiente / (WACC − g) · Descuento a fecha común y conciliación con el valor por múltiplos


**9.6.1. Contraste independiente por activos**


- **Tabla · Descuento anual del flujo económico** (`dcf_path`). Columnas · Caso · Año · Ventas · EBIT · D&A · Inversión · FCFF · Valor al horizonte. Declarar periodo, fuente y unidad comparable.

- **Tabla · Contraste de valor de empresa y precio mediante DCF** (`dcf_check`). Columnas · Caso · EV principal · EV por DCF · divisa de valoración principal · divisa de valoración DCF · Diferencia. Declarar periodo, fuente y unidad comparable.

- **Tabla · Descuento de flujos de caja** (`dcf_valuation`). Columnas · Escenario · Ejercicio · FCFF o FCFE · Tasa de descuento · Factor descuento · Valor presente · Valor terminal · EV o equity · Precio por acción. WACC o coste del equity, crecimiento terminal, reinversión y fecha de valoración explícitos.

- **Tabla · Comprobación del flujo normalizado de comparables** (`peer_cash_check`). Columnas · Empresa · EV · FCF normalizado · CFO menos CapEx · EV / FCF norm.. Declarar periodo, fuente y unidad comparable.

**9.7. Escenarios Bear, Base y Bull**

Control · Escenarios · Compara los tres escenarios financiados y despeja las condiciones que exige cumplir el plan comunicado.


- **Tabla · Cumplimiento del plan estratégico de la dirección** (`plan_test`). Columnas · Caso · Volumen · Ingreso por unidad · Ventas · Margen bruto · EBIT · Resultado ajustado · FCFF. Resolver los requisitos económicos de las metas sin asignar un peso al cuarto caso. Acotar si faltan metas.

- **Tabla · Contraste económico de escenarios** (`scenario_comparison`). Columnas · Escenario · Crecimiento · Margen · Reinversión · Financiación · Múltiplo · Supuestos diferenciadores · Condiciones de invalidación. Bear, Base y Bull; estrés separado cuando corresponda; sin probabilidades inventadas.

**9.8. Precios objetivos y CAGR**

Cálculo · Precio y CAGR · Pasa del valor del negocio al accionista y anualiza respecto al precio observado.

- Cálculos y contrastes · CAGR = (precio final / referencia) elevado al inverso del plazo en años, menos uno


- **Tabla · Retorno y umbral por escenario** (`return_bridge`). Columnas · Caso · Ventas · EBIT · FCF norm. · Múltiplo · Precio por acción · CAGR · Entrada 15 %. Declarar periodo, fuente y unidad comparable.

- **Tabla · Trayectoria ilustrativa por fracción de horizonte** (`path_steps`). Columnas · Caso · Inicio · Primer tramo · Segundo tramo · Tercer tramo · Cuarto tramo · Final. Declarar periodo, fuente y unidad comparable.

- **Gráfica · Precios objetivo y CAGR de los escenarios bajista, central y alcista** (`scenario_targets`). Formato · Barras horizontales. Series o dimensiones · Referencia · Precio objetivo · CAGR por escenario. Precios objetivo Bear/Base/Bull, referencia y CAGR; sin mezclar escalas.

- **Gráfica · Rentabilidad acumulada por escenario** (`scenario_total_return`). Formato · Barras divergentes. Series o dimensiones · Variación acumulada por escenario. Retorno acumulado por escenario y horizonte; distinguir precio y total return.

- **Tabla · Objetivos y CAGR** (`price_cagr`). Columnas · Escenario · Precio de referencia · Fecha de referencia · Precio objetivo · Fecha objetivo · Años efectivos · CAGR precio · Retorno total si procede. Tres escenarios; dividendos, divisa e impuestos tratados explícitamente.

- **Gráfica · Trayectorias ilustrativas del precio por escenario** (`scenario_paths`). Formato · Trayectorias ilustrativas. Series o dimensiones · Referencia · Tramos del horizonte · Precio final por escenario. Interpolación geométrica entre referencia y objetivos; no predicciones intermedias.

**9.9. Margen de seguridad y precios de entrada**

Cálculo · Entrada · Trae el precio de salida al presente con la rentabilidad exigida. Separa el descuento adicional.

- Cálculos y contrastes · Entrada = precio final / (1 + retorno exigido) elevado al plazo


- **Tabla · Umbrales de rentabilidad exigida** (`entry_grid`). Columnas · Caso · Umbral inferior · Umbral intermedio · Umbral de referencia · Umbral superior. Declarar periodo, fuente y unidad comparable.

- **Gráfica · Precio de referencia frente al precio de entrada para obtener un 15 % anual** (`entry_price`). Formato · Barras o umbrales. Series o dimensiones · Referencia · Entradas por escenario y rentabilidad exigida. Precio de referencia frente a P15 y, si procede, P10/P12/P20.

- **Tabla · Precios de entrada y margen de seguridad** (`entry_thresholds`). Columnas · Escenario · Objetivo · P10 · P12 · P15 · P20 · Precio de referencia · Margen de seguridad · Fórmula. Retornos anuales requeridos; comparar precios de la misma fecha y moneda.

**9.10. Análisis de sensibilidad**

Control · Sensibilidad · Cambia una variable cada vez y combina tensiones para localizar el punto de ruptura. Evalúa por separado qué permitiría superar el caso alcista y qué lo impediría.


**9.10.1. Éxito extraordinario**

Separar la vía de éxito del alcista y del plan. No ponderar en el caso central.


- **Tabla · Comparación con el alcista y el plan** (`success_cases`). Columnas · Escenario · Ventas al horizonte · Margen EBIT · EV sobre FCF · Precio por acción · CAGR por fechas. Comparar alcista, plan y éxito extraordinario a la misma fecha, sin asignar probabilidad ni cambiar la entrada central.

**9.10.1.1. Qué tendría que ocurrir**

Demostrar escala, capacidad y coste con evidencia favorable y adversa.


- **Tabla · Trayectoria operativa extraordinaria** (`success_operations`). Columnas · Periodo · Unidades al cierre · Unidades medias · Ingreso unitario · Ventas · Margen bruto · Margen EBIT · FCFF. Identificar el mecanismo que permite superar el alcista y las pruebas observables de capacidad y coste.

**9.10.1.2. Cómo se financia el crecimiento**

Proyectar inversiones, obligaciones y dilución antes del precio.


- **Tabla · Puente de EBIT a flujo económico** (`success_cash`). Columnas · Partida · Alcista · Éxito extraordinario. Conciliar impuestos, amortización, circulante, mantenimiento, remuneración capitalizada y expansión sin duplicarlos.

- **Tabla · Liquidez, derechos y dilución** (`success_funding`). Columnas · Periodo · Pagos · Caja tras intereses · Emisión bruta · Caja final · Deuda · Acciones. Reconciliar caja mínima, obligaciones, coste de emisión y acciones resultantes.

**9.10.1.3. Del flujo al precio de salida**

Conciliar valor del negocio y valor por acción. Comparar por fechas reales.

- Cálculos y contrastes · Precio extraordinario tras deuda y dilución · CAGR por días reales, con las fechas del caso central


**9.10.1.4. Qué puede hacer fallar el escenario**

Retirar cada mejora y probar continuidad sin financiación adicional.


- **Tabla · Contrapruebas de éxito extraordinario** (`success_stress`). Columnas · Supuesto retirado o choque · Precio por acción o suspensión. Retirar cada mejora, aislar el múltiplo y comprobar la continuidad sin fondos. Indicar qué refutaría el resultado.

**9.10.1.5. Fuentes y reproducción**

Referenciar el cálculo, sus celdas, las fuentes y las condiciones de reapertura.


**9.10.2. Sensibilidad operativa y alternativas frente al plan directivo**

Contrastar el plan vigente con alternativas de ejecución sin imponer un descuento genérico.

- Cálculos y contrastes · Aislar el efecto de volumen, coste y plazo frente al plan


- **Tabla · Alternativas operativas frente al plan** (`plan_refutation`). Columnas · Prueba · Ingresos al año del plan · Beneficio al año del plan · FCFF al horizonte · Financiación · Títulos emitidos · Precio por acción. Variar la senda de actividad, el coste y el momento de cumplimiento del plan por separado. Conciliar financiación y dilución.

**9.10.3. Sensibilidad al rendimiento de la reinversión**

Aislar el efecto de la productividad del capital sobre el precio.

- Cálculos y contrastes · Retorno limitado → reinversión → FCFF → múltiplo → precio


- **Tabla · Límite del retorno incremental y precio** (`ronic_test`). Columnas · Caso · Retorno de partida · Retorno limitado · Múltiplo limitado · Precio limitado · Retorno adverso · Precio adverso. Mantener las demás variables, limitar el retorno incremental y calcular el nuevo múltiplo y precio.

- **Gráfica · Efecto de la madurez y la reinversión sobre el precio** (`reinvestment_sensitivity`). Formato · Barras por retorno incremental. Series o dimensiones · Retorno histórico · Retorno limitado · Retorno central · Precio por acción. Indicar unidad, periodo, alcance y fuente.

**9.10.4. Pruebas de resistencia operativa y financiera**

Medir el primer déficit y el efecto por acción de cada tensión.

- Cálculos y contrastes · Choques operativos y de financiación, ruptura de liquidez


- **Tabla · Tensiones operativas, financieras y de descuento** (`resilience_cases`). Columnas · Prueba · Tasa · Múltiplo central · Bajista · Central · Alcista · Plan de la dirección. Separar choques operativos y financieros, cuantificar la pérdida de continuidad e indicar el supuesto que se mantiene fijo.

**9.10.5. Sensibilidad al FCF y al múltiplo de salida**

Distinguir la contribución del flujo de la del múltiplo.

- Cálculos y contrastes · Precio de cada combinación de FCF y múltiplo tras el puente al accionista


- **Tabla · Sensibilidades de valoración** (`sensitivity_grid`). Columnas · Escenario · Variable A · Variable B · Rango A · Rango B · Precio o CAGR resultante · Supuestos fijos. Cruzar FCF normalizado y múltiplo por escenario. Mostrar el resultado por acción y los derechos que permanecen fijos.

- **Gráfica · Sensibilidad de la valoración a las hipótesis y al múltiplo de salida** (`valuation_sensitivity`). Formato · Curvas por escenario. Series o dimensiones · Choque inferior · Punto central · Choque superior · Precio por escenario. Respuesta del precio al variar el flujo o el múltiplo de salida, con la matriz de valoración adyacente.

**9.10.6. Sensibilidad del DCF al WACC y al crecimiento perpetuo**

Mantener fijos los flujos explícitos y excluir los pares incompatibles.

- Cálculos y contrastes · DCF por combinación admisible de WACC y g


- **Tabla · Matriz de coste de capital y crecimiento perpetuo** (`dcf_grid`). Columnas · Caso · WACC · Precio con crecimiento bajo · Precio con crecimiento central · Precio con crecimiento alto. Cruzar tasas y crecimiento estable por escenario con flujos explícitos fijos. Exigir WACC superior a g y suspender combinaciones inválidas.

**9.10.7. Implicaciones para la tesis y condiciones que modificarían la conclusión**

Identificar la variable decisiva, su umbral, evidencia de refutación y acción de seguimiento.

- Análisis · Qué haría cambiar la conclusión

- Cálculos y contrastes · Separar efecto operativo y financiero, identificar umbral de revisión y suspensión


**9.11. Alfa histórico y rentabilidad relativa**

Control · Referencia relativa · Compara con el índice en igual plazo y moneda. La rentabilidad pasada no se suma al objetivo.

- Cálculos y contrastes · Alfa anualizado, beta, rentabilidad total y ventanas comunes


- **Tabla · Rentabilidad relativa, alfa y riesgo** (`alpha_history`). Columnas · Ventana y frecuencia · Índice de referencia · Moneda · Observaciones · Rentabilidad total anualizada acción · Rentabilidad total anualizada índice · Exceso anualizado · Beta · Alfa Jensen anualizado · R · Intervalo de confianza del alfa · Fuente. Ventana objetivo cinco años, retornos mensuales coincidentes, dividendos y splits; índice principal de mercado y contraste sectorial; mínimo 36 meses para regresión, tasa libre de riesgo compatible; no confundir exceso con alfa.

- **Gráfica · Rentabilidad total histórica frente al benchmark** (`relative_total_return`). Formato · Líneas de rentabilidad total indexada. Series o dimensiones · Retorno total del emisor · Índice de mercado · Referencia sectorial. Acción e índice de mercado y sectorial cuando haya datos, base 100 en fecha común, misma moneda y dividendos.

- **Gráfica · Evolución histórica del alfa y la beta** (`rolling_alpha_beta`). Formato · Líneas en paneles. Series o dimensiones · Alfa móvil · Beta móvil · Ventana y referencia. Alfa de Jensen anualizado y beta móvil sobre 36 meses si hay historia suficiente; mostrar período, incertidumbre y tasa libre de riesgo.

**9.12. Fuentes de alfa potencial**

Decisión · Expectativas · Identifica qué presupone el precio y qué evidencia justificaría una visión diferente.

- Cálculos y contrastes · CAGR diferencial frente al índice


- **Tabla · Exceso esperado frente a la referencia** (`excess_return`). Columnas · Caso · CAGR · Exceso en pp · Entrada divisa de valoración. Declarar periodo, fuente y unidad comparable.

- **Tabla · Fuentes de alfa potencial** (`alpha_thesis`). Columnas · Expectativa del mercado y evidencia · Hipótesis propia · Diferencia · Mecanismo de reconocimiento · Efecto en flujo o múltiplo · Catalizador · Riesgo e invalidación · Fuente. Identificar la visión diferencial verificable; no prometer alfa ni atribuir probabilidad; retorno futuro relativo solo si se modela benchmark comparable.

### 10. Cálculos y trazabilidad numérica (`calculations`)


**10.1. Datos de partida y fuentes**

Control · Origen · Vincula cada dato con documento, fecha, unidad y localizador verificable.

- Cálculos y contrastes · Registro de cálculos auxiliares de precios, comparables, retribución y propiedad


- **Tabla · Registro numérico de datos e hipótesis** (`input_registry`). Columnas · ID · Variable · Valor · Unidad · Período · Tipo de dato · Fuente y localizador · Limitación. Todas las magnitudes económicas materiales, sin números huérfanos.

**10.1.1. Cálculos y alcance de comparaciones de precios**


- **Tabla · Comparaciones de precios y límites de cálculo** (`price_inputs`). Columnas · ID · Naturaleza, dato y cálculo · Fuente, periodo y límite. Declarar periodo, fuente y unidad comparable.

**10.1.2. Cálculos de dirección e incentivos**


- **Tabla · Registro de cálculos directivos** (`management_inputs`). Columnas · ID · Naturaleza, dato y cálculo · Fuente, periodo y límite. Declarar periodo, fuente y unidad comparable.

**10.2. Fórmulas utilizadas**

Control · Fórmulas · Documenta signos y denominadores. Usa flujos y tasas coherentes con el titular del valor.

- Cálculos y contrastes · Identidades del motor, definiciones de flujo, derechos, precio y CAGR


- **Tabla · Registro de fórmulas** (`formula_registry`). Columnas · ID · Resultado · Fórmula · Operandos con ID · Convención · Unidad · Resultado reproducido. Fórmulas de históricos, proyecciones, valoración y alfa.

**10.3. Justificación de hipótesis**

Control · Hipótesis · Distingue datos publicados, estimaciones y decisiones de valoración con intervalos defendibles.


- **Tabla · Justificación de hipótesis** (`assumption_register`). Columnas · ID · Hipótesis · Ancla · Evidencia favorable · Evidencia contraria · Sensibilidad · Juicio. Cada hipótesis material.

**10.4. Desarrollo reproducible de los cálculos**

Control · Reproducción · Recalcula por separado precio, CAGR y entradas. Detén la entrega si la diferencia excede el redondeo.

- Cálculos y contrastes · Conciliar motor, hoja, web, PDF y ficha antes del redondeo


- **Tabla · Conciliación de valor de empresa y capital** (`equity_audit`). Columnas · Caso · FCF · EV / FCF · EV · Deuda neta · Acciones · Precio por acción. Declarar periodo, fuente y unidad comparable.

- **Tabla · Contraste del modelo nativo** (`native_comparison`). Columnas · Ruta · Flujo · Deuda neta · Acciones · Precio por acción · CAGR 5 años. Declarar periodo, fuente y unidad comparable.

- **Tabla · Conciliación de cálculos y modelo** (`calculation_reconciliation`). Columnas · ID · Resultado publicado · Resultado reproducido · Diferencia · Tolerancia · Ruta del modelo · Estado. Incluir resultados intermedios y control de todos los outputs.

### 11. Riesgos e invalidación de la tesis (`risks`)


**11.1. Riesgos estructurales y coyunturales**

Riesgo · Exposición · Distingue daño estructural de tensión temporal para revisar duración o nivel de los flujos.


**11.1.1. Riesgos materiales y condiciones de revisión**


- **Tabla · Señal, gravedad y efecto sobre la valoración** (`risk_review`). Columnas · Riesgo material · Probabilidad cualitativa / severidad · Señal de alerta y efecto sobre la valoración. Declarar periodo, fuente y unidad comparable.

- **Tabla · Matriz de riesgos** (`risk_register`). Columnas · Riesgo · Origen · Impacto · Horizonte · Probabilidad cualitativa justificada · Escenario o variable · Mitigación · Fuente. Riesgos específicos y materiales; no inventar probabilidades.

**11.2. Tesis bajista y argumentos contrarios**

Riesgo · Caso adverso · Construye la mejor objeción al caso central y comprueba solvencia y pérdidas.


- **Tabla · Argumentos contrarios a la tesis** (`contrarian_case`). Columnas · Afirmación · Evidencia contraria · Mecanismo · Implicación · Respuesta o reserva · Fuente. Principal caso contrario y escenarios de deterioro.

**11.3. Indicadores de alerta**

Decisión · Alertas · Relaciona un umbral observado con la revisión de la celda o hipótesis afectada.


**11.4. Condiciones de invalidación**

Decisión · Invalidación · Especifica qué hecho obliga a abandonar la tesis aunque el precio parezca atractivo.

- Cálculos y contrastes · Umbral de invalidación y acción procedente


- **Tabla · Condiciones de invalidación** (`invalidation_rules`). Columnas · Hipótesis · Indicador · Umbral o condición verificable · Fuente · Acción analítica · Puerta afectada. Distinguir alerta, revisión e invalidación.

### 12. Fuentes y seguimiento documental (`monitoring`)


**12.1. Informes oficiales**

Control · Estados oficiales · Prioriza cuentas depositadas y notas para cifras históricas, obligaciones y acciones.


**12.1.1. Estudios de negocio**


**12.1.2. Fuentes públicas primarias**


**12.1.3. Reproducción de la valoración vigente**


**12.1.4. Reproducción de ediciones anteriores**


**12.1.5. Fuentes y evidencias reproducibles**


- **Tabla · Fuentes por familia y consulta archivada** (`source_groups`). Columnas · Grupo · Documentos principales · Consulta archivada. Declarar periodo, fuente y unidad comparable.

**12.1.6. Referencias**


- **Tabla · Índice documental y de fuentes** (`document_index`). Columnas · ID · Documento o fuente · Tipo · Ejercicio o fecha · Localizador · Estado de revisión · Enlace. Incluir informes, llamadas, presentaciones y estudios sectoriales; conciliar corpus.

**12.2. Conferencias de resultados**

Control · Declaraciones · Contrasta comentarios de dirección con resultados y fechas de cumplimiento.


**12.2.1. Evidencia histórica adicional**


**12.3. Presentaciones a inversores**

Control · Ajustes · Reconcilia métricas ajustadas con las contables antes de usarlas.


**12.4. Fuentes sectoriales**

Control · Mercado · Contrasta unidades, precios y cuotas con fuentes independientes.


**12.5. Calendario de próximos acontecimientos**

Decisión · Calendario · Programa la próxima comprobación del supuesto más sensible.


- **Tabla · Calendario de seguimiento** (`event_calendar`). Columnas · Fecha · Evento · Confirmado o estimado · KPI o documento esperado · Implicación · Fuente. Resultados, vencimientos, decisiones regulatorias y otros hitos.

### 13. Conclusión de inversión (`conclusion`)


**13.1. Evaluación de la calidad del negocio**

Decisión · Calidad · Exige caja repetible, balance resistente y reinversión rentable para considerar una posición pilar.

- Cálculos y contrastes · Evaluar evidencia, retorno y riesgo frente al umbral de decisión


**13.2. Evaluación de la oportunidad bursátil**

Decisión · Precio · Compara retorno exigido, escenario desfavorable y alternativas por separado de la calidad.


**13.3. Conclusión definitiva**

Decisión · Actuación · Documenta decisión, condiciones de entrada y motivo para revisar o descartar.


**13.4. Historial de actualizaciones**

Control · Historial · Conserva la versión previa y atribuye cada cambio de valor a datos, hipótesis o precio de referencia.


- **Tabla · Historial de actualizaciones** (`revision_history`). Columnas · Fecha · Cambio material · Evidencia o motivo · Efecto en supuestos o conclusión. Únicamente al final; no reproducir informes anteriores.
<!-- END FRAMEWORK_CATALOG -->

### Criterios de desarrollo y continuidad

Desarrollar las seis dimensiones antes de la matriz. Para cada una explicar con un ejemplo de la empresa qué hecho se observa, a quién afecta, por qué cambia una decisión de compra o de operación, cómo se transmite a ventas, costes, caja o riesgo y qué indicador obligaría a revisar el escenario. Enlazar la fuente y el epígrafe financiero. Diferenciar hechos, mecanismos hipotéticos y decisiones del modelo. Si falta evidencia, concretar el dato ausente y evitar cuantificarlo. La tabla y la figura resumen el análisis desarrollado.

**Extensión de caja y decisión de salida · 2026-12-13.2**

Usar los mismos eventos y unidades en las cinco representaciones. La referencia comparte el último balance conocido y se distingue del histórico en los dos ejes y en la tabla. El cierre debe ser estrictamente posterior a la divulgación. Evitar precios ex ante combinados con información posterior. Si una corrección cambia el perímetro, mostrar ambos cálculos e identificar los periodos afectados.

El flujo normalizado de salida parte del EBIT después del impuesto normalizado, añade la depreciación y amortización y resta inversión de mantenimiento, aumento de circulante y costes capitalizados pendientes. Conciliar con el cálculo contable de la hoja de valoración, incluida financiación, fiscalidad y límites de mantenimiento. El FCFF económico descuenta también la inversión para crecer. La caja convencional descuenta todo el CapEx pagado del CFO. Conciliar deuda, intereses, acciones y derechos antes de transferir un múltiplo. Interrumpir las líneas en los huecos. Usar N/M con flujo no positivo y N/D con ausencia de datos o perímetros incompatibles. Registrar una cota solo cuando ambas puntas demuestren la misma conclusión.

La muestra debe indicar tamaño, dispersión, solapamiento de ventanas, cambios de régimen y sensibilidad a valores cercanos a cero. Cuantificar si la salida exige expansión o compresión y explicar por qué. Identificar qué variable recoge cada causa económica y qué dato refutaría la interpretación de ineficiencia. Rehacer cada puente estático conservando flujos y calendario. Calcular el CAGR con precio final sobre inicial elevado al inverso del plazo menos uno y la entrada dividiendo la salida por 1,15 elevado al plazo. No mezclar un valor presente con una salida futura. Contrastar por separado los escenarios completos.

En bancos y aseguradoras, el pasivo financia el negocio. Documentar el capital exigible y usar valor contable tangible, retorno sobre capital o flujos al accionista. En REIT conciliar AFFO, mantenimiento, ocupación y apalancamiento. Para conglomerados aislar los segmentos operativos. Conservar los tres gráficos adaptados y la sensibilidad cuando sea posible. Toda omisión precisa método alternativo, evidencia de la incompatibilidad, revisión y excepción expresa del propietario.

En web, colocar el archivo de fuentes en un desplegable tras la portada y antes del texto. Agrupar por tipo y formato e incluir enlaces y alcance de permisos. En PDF expandirlo al final como anexo de fuentes del capítulo 12 después de la conclusión, manteniendo el orden de los trece capítulos. Recalcular y comprobar la hoja privada 9.4 con el mismo libro de datos y el mismo corte.

**Protocolo de las dos gráficas originales y sus tres ampliaciones.** Usar cinco años de referencia, puntos trimestrales y un origen común (objetivo: 21 observaciones con extremos separados por cinco años); si hay menos historia tras IPO o faltan datos comparables, usar toda la disponible y explicar la limitación. Registrar trimestre fiscal y fecha efectiva de publicación; asociar el cierre de la primera sesión completa posterior a la divulgación (si la publicación es antes de la apertura se admite el cierre de esa sesión con hora verificada). No usar cotización previa a la disponibilidad del dato. Cada observación usa exclusivamente cifras conocidas entonces, incluida la información de balance y acciones; conservar fecha de corte y de mercado, fuente y revisiones. Un punto adicional a fecha de valoración, si está sustentado, se identifica como tal y utiliza los últimos LTM y balance publicados entonces. No mezclar precios de fechas diferentes, ni interpolar ventas/múltiplos faltantes ni anticipar resultados. Mantener el calendario común en ambas figuras; huecos visibles, no ceros ficticios.

- Ventas LTM = suma de los cuatro trimestres fiscales realizados consecutivos de un mismo perímetro contable/moneda; si hay semestres, usar el último año móvil calculable y declarar frecuencia adaptada. Ajustar divisiones de acciones en precio y acciones compatibles, no dividendos: la línea representa **precio**, no rentabilidad total (que se estudia separadamente en 9.11). Si hay cambio de moneda, perímetro, ADR o clases, documentar conversiones, efectos y comparabilidad; no empalmar bases incoherentes.

- Gráfica `sales_price_indexed`: barras doradas = `100 × (Ventas_LTM_t / Ventas_LTM_0 − 1)`; línea azul marino = `100 × (Precio_ajustado_t / Precio_ajustado_0 − 1)`. Un único eje Y en %, cero visible, escala que incluya los valores negativos y los dos máximos. Ambos denominadores positivos, misma fecha inicial con datos válidos. Sin reindexar cada serie por separado. Mostrar inicio, final, cambio acumulado, CAGR con fechas efectivas, y divergencias relevantes, no correlación causal.

- Gráfica `sales_multiple_overlay`: barras doradas = ventas LTM absolutas en millones de moneda declarada, eje izquierdo desde cero; línea azul marino = EV/ventas LTM, eje derecho en veces (x); incluir P/S LTM como línea secundaria discontinua con leyenda cuando sea calculable, reproduciendo también la comparación de capitalización de mercado con ventas. `P/S_t = Capitalización_t / Ventas_LTM_t`; `EV/ventas_t = EV_t / Ventas_LTM_t`; `Capitalización_t = Σ(precio_clase_t × acciones_en_circulación_clase_t)` en base compatible, no usar media ponderada de BPA ni capitalización actual retroactiva. `EV_t = Capitalización_t + deuda financiera + preferentes + participaciones no controladoras − caja/inversiones financieras no operativas elegibles`, conciliando otras obligaciones y arrendamientos según política consistente, sin duplicar convertibles ni derechos. Las ventas y EV/capitalización se expresan en la misma moneda. Denominadores nulos/negativos: N/M; falta de operandos: N/D. Para sectores financieros u otros donde EV/ventas no sea económico, conservar la familia y justificar una métrica/múltiplo sectorial coherente y denominador; distinguir el contraste P/S si es significativo. No llamar EV/ventas a una métrica distinta. Nunca fabricar serie.

- Presentación en web y PDF: SVG autocontenido, identidad editorial azul marino/dorado, títulos, leyendas, unidades, fechas inicial/final y fuentes públicas localizables; mostrar valores extremos y actual sin solapamientos, no recortar ejes para exagerar divergencias. Los dos gráficos y la tabla comparten datos sin redondear; los redondeos son solo de presentación. La tabla y registro numérico incluyen precio sin ajuste cuando proceda, acciones por clase, deuda, caja, preferentes, minoritarios, otros ajustes, FX, fuente/localizador y fecha de cada operando; registrar fórmulas, exclusiones y cada valor trazable. Conservar serie en el modelo público. Si una familia no se puede producir, mostrar laguna y tramitar excepción explícita; no certificar un marcador vacío.

**Lectura obligatoria para valoración (9.4 → 9.5–9.7).** Cuantificar ventas y precio acumulados, CAGR, ventas por acción y cambio del múltiplo (actual, mediana, dispersión, mínimo/máximo, n válido y, si n permite, percentiles; fechas de extremos). Para una clase equivalente con capitalización y acciones compatibles, descomponer el cambio de precio sin dividendos por identidad `P_t/P_0 = (Ventas_t/Ventas_0) × [(P/S)_t/(P/S)_0] × (Acciones_0/Acciones_t)`; para varias clases no equivalentes o cambios de instrumento, reconciliar por clase o declarar no aplicable. EV/ventas no es P/S: su puente a equity debe incorporar cambios de deuda, caja, otros derechos y acciones. En cada escenario explicar qué parte del valor procede de crecimiento, margen/flujo y múltiplo, y si el múltiplo elegido supone mantenimiento, expansión o compresión respecto al actual y al rango histórico. Cuando sea significativo calcular `EV/ventas implícito = EV objetivo / ventas LTM proyectadas` y P/S implícito compatible a la fecha objetivo. Explicar el desacople frente a márgenes, ROIC, dilución, adquisiciones, apalancamiento, regulación y cambios contables; contrastar con múltiplos/DCF. La caída de P/S o EV/ventas no prueba infravaloración ni obliga a reversión a la media. No sustituir MIDAS, fijar un múltiplo por el gráfico ni calibrarlo al precio deseado.

Epígrafe obligatorio dentro de 9.10, antes de 9.11, en tesis nuevas y revisiones. Incluirlo en el índice y el cuerpo de la web, en el mismo lugar del PDF y en el resumen y las fórmulas del Google Sheets oficial. La tabla debe enlazar a la sección de la propia tesis. Se mantienen los trece capítulos y los 99 epígrafes principales. Explicar la diferencia frente a Bull y, cuando exista, frente al plan de dirección. Identificar un mecanismo observable, umbrales, plazos, evidencias en ambos sentidos y condiciones de invalidación. Separar cuánto aporta la operación y cuánto el múltiplo. Mostrar la inversión exigida, la capacidad de financiarla y el efecto por acción tras deuda y dilución.

Si la sensibilidad es defendible y se ha validado, publicar el precio con su moneda, el CAGR por fechas de 9.8 y la nota de supuestos. El cálculo usa el precio sin redondear y el mismo plazo efectivo. No asignar probabilidad ni incluir la sensibilidad en la Base, la entrada al 15 % o el retorno esperado. Si faltan datos o validación, indicar el estado, el motivo y qué permitiría reabrir el caso. Las salidas numéricas quedan sin valor. Comprobar la concordancia entre web, PDF, hoja nativa, tabla de seguimiento y CSV.

### Contrato de migración y revisión

Cada edición declara la versión exacta. La versión histórica firmada sigue su contrato archivado. Solo el expediente de entrega revisado puede acreditar una migración.

G05 coteja la secuencia completa real de ambos formatos con el contrato. Las posiciones llevan identificadores tipados, anclas, localizadores del PDF, registro numérico y referencia de evidencia. Un campo adicional o una entrega fuera de lugar también bloquean. Las excepciones requieren razón, alcance, evidencia y autorización expresa del propietario para emisor, posición y versión. No alteran el orden. Las fuentes permanecen al inicio de la web y al cierre del PDF.

## 2. Cobertura sustantiva

### Mercado y competidores

Incluir una matriz nominal y razonada. Identificar dónde compite cada empresa, qué ofrece, cómo llega al cliente, qué recursos o permisos controla y qué evidencia respalda una diferencia. Considerar alternativas fuera de la misma etiqueta sectorial cuando puedan sustituir el producto. Explicar cómo la presión competitiva entra en crecimiento, margen, marketing, reinversión, financiación o múltiplo.

Las comparaciones de precios especifican fecha, mercado, producto/dosis, duración, servicios incluidos y descuentos cuando correspondan. Una comparación de márgenes requiere períodos y definiciones contables compatibles. Una cifra global de categoría no se atribuye a un intermediario ni se usa como TAM accesible sin explicar participación, ingresos reconocidos y contribución económica. Las ausencias de cuota, retención, CAC o márgenes se declaran con precisión.

### Equipo directivo, gobierno y asignación de capital

Incluir personas, cargos y vigencia; trayectoria relevante con evidencia; responsabilidad sobre resultados; estructura de propiedad y voto; componentes y condiciones de remuneración; vesting y dilución; historial de guidance y decisiones de capital. Evaluar la coherencia entre incentivos, rentabilidad del capital y valor por acción. Separar hechos de juicio del analista.

No equiparar patrimonio accionarial con buena gestión ni una biografía con un análisis. No publicar una puntuación numérica del equipo sin una metodología explícita, observable y defendible. Si la experiencia, compensación o propiedad no está disponible, marcar el dato ausente y limitar la conclusión.

### Valoración y cálculos

La narración de Valoración explica la lógica económica y los puentes principales. Cálculos y trazabilidad numérica contiene la reproducción íntegra de cifras y referencias; ambas partes pertenecen al mismo informe visible. Una hoja descargable complementa la explicación, no la reemplaza por una caja negra.

## 3. Ninguna cifra sin procedencia

Toda afirmación numérica económica, financiera o estadística del informe se clasifica como una de las siguientes:

| Tipo | Qué debe constar |
|---|---|
| Dato observado | Valor, unidad, moneda si aplica, período, definición, entidad/alcance, fuente pública y localizador preciso |
| Guidance o estimación de un tercero | Los campos del dato, más emisor de la estimación, fecha, horizonte y estado previsto; nunca presentarla como resultado realizado |
| Hipótesis del analista | Valor o rango, unidad/período, criterio causal, evidencia que lo informa, razón de selección, alternativas y sensibilidad |
| Resultado calculado | Fórmula, inputs identificados con valores completos, unidad/período, resultados intermedios necesarios, convención de precisión/redondeo y referencia al modelo reproducible |

Una misma cifra puede repetirse en la síntesis, una tabla y un gráfico; todas sus apariciones deben apuntar al mismo registro o explicar por qué cambian definición o período. No crear justificaciones incompatibles para números idénticos.

El control abarca porcentajes de crecimiento, márgenes, múltiplos, tasas, capital, deuda, acciones, remuneración, propiedad, cuotas, tamaños de mercado, fechas de previsión, intervalos y objetivos. También abarca las series y escalas de gráficas, etiquetas de Sankey, tarjetas, pies y tablas. Numeración de secciones, IDs, números de página y fechas meramente editoriales no son magnitudes económicas; su inventario técnico puede distinguirlos para evitar falsos positivos, sin eximir una fecha que sí define un cálculo.

### Información para reproducir un resultado

Mostrar la ecuación general y la sustitución numérica al menos una vez por cada familia de cálculo. Publicar todos los inputs anuales y resultados intermedios en tablas o registros legibles. Las repeticiones de una misma fórmula pueden referirse a su identificador, siempre que los inputs de cada año y escenario estén disponibles.

Ejemplo de formato, sin cifras ficticias atribuibles a una empresa:

`Precio2031 = (EV2031 − deuda2031 + caja_excedentaria2031 − otros_derechos2031) / acciones2031`

El informe debe acompañar esa fórmula con los valores concretos, sus referencias, unidades y resultado sin redondear. Indicar si la caja mínima operativa no es excedentaria. Una nota que solo diga «modelo del analista» no permite reproducirlo.

Si una hipótesis se apoya en una serie corta, explicar esa limitación. Una media y una desviación calculadas correctamente con dos observaciones no prueban una distribución estable. Si no puede justificarse la magnitud seleccionada, mostrar un rango o declarar la limitación; no inventar una probabilidad ni presentar el juicio como estimación calibrada.

### Reproducción pública y fuentes

Proporcionar enlace accesible a un modelo con inputs y fórmulas, código con dependencias y comando de ejecución, o un registro de cálculo equivalente que permita obtener los mismos resultados. Indicar versión y fecha. Los resultados del informe deben coincidir con esa versión y con las fuentes. Los controles privados pueden ampliarla, pero no contener un input indispensable ausente de la entrega pública.

Usar fuentes públicas primarias y localizadores legibles. Enlazar la página oficial o documento exacto, indicando tabla/sección/página y fecha. Conservar referencias entre el registro de cifras y el índice de fuentes. No publicar documentos protegidos íntegros por el mero hecho de estar archivados en un corpus privado; citar los hechos y enlazar el original autorizado.

## 4. Escenarios y límites de interpretación

El escenario bajista de continuidad y el estrés de pérdida total se separan si responden a trayectorias distintas. Explicar financiación, emisión de acciones, restricciones y recuperaciones. No llamar suelo a un precio de escenario, ni presentar Bear/Base/Bull como percentiles sin un método probabilístico.

Distinguir precio futuro, valor presente, retorno anual y pérdida acumulada. Conservar la fecha de referencia del modelo aunque el tablero muestre un cierre posterior. Citar las fechas y el número de años efectivo en cada cálculo de rentabilidad. Los umbrales de entrada son resultados condicionados al escenario, no garantías.

## 5. Presentación

Usar prosa profesional y directa, encabezados consistentes, unidades visibles, redondeo homogéneo y tablas que permitan comparar. Los gráficos deben aportar información, partir de datos trazables y declarar unidad, período, fuente y transformación. No fabricar imágenes de gráficos para representar cifras exactas.

La prosa se justifica en móvil, escritorio y PDF, con la última línea alineada a la izquierda. Esto incluye los párrafos que contienen citas, código o fórmulas en línea. Declarar el idioma español para que el navegador pueda separar sílabas cuando disponga de diccionario. Mantener el interlineado y el contraste de lectura. Las listas y los bloques independientes de referencias y ecuaciones se alinean a la izquierda. Conservar juntos el signo, la cifra y su unidad en los cálculos.

Distinguir capítulo, epígrafe y subtítulo con encabezados reales. Escribir las fórmulas en LaTeX y componerlas desde la misma fuente para web y PDF. Usar una ecuación por línea, fracciones, raíces, subíndices para fechas o periodos y potencias cuando correspondan. Dividir las ecuaciones largas en líneas que se puedan leer completas al imprimir. Indicar la moneda, las unidades y la fecha de valoración junto a cada tabla o bloque de fórmulas. En el DCF, identificar la fecha del valor estimado, los flujos explícitos y el valor terminal. Usar nombres de fuentes comprensibles y sus identificadores trazables.

En web, permitir desplazamiento dentro de las tablas anchas con las cabeceras legibles. En PDF, mantener el título junto a la cabecera, repetir ambos al continuar una tabla y dividir las tablas anchas en paneles con las mismas claves. Mantener la figura con su pie, leyenda, unidades y fuente. Comprobar la legibilidad en móvil y escritorio y revisar el PDF descargable en los trece capítulos. Verificar los márgenes de los párrafos en pantalla y en el archivo final. Las líneas completas deben llegar al mismo margen derecho sin estirar la última línea. En pantalla, si una expresión indivisible deja huecos excesivos entre palabras, cerrar esa línea de forma natural antes de la expresión. Comprobar que esos saltos se ajusten al girar el móvil y no se trasladen al PDF.

Usar los SVG ratificados de HIMS como referencia visual. Los Sankey de 2.1 y 5.1 mantienen el sentido de izquierda a derecha, los flujos rotulados y sus conciliaciones. La representación cualitativa y la monetaria se identifican en el gráfico. Las dos gráficas de 9.4 conservan la paleta dorada y azul marino, el eje común en la comparación indexada y las barras con líneas y doble escala rotulada en la comparación de múltiplos. Web y PDF usan la misma figura y la misma serie. [Sankey de negocio](https://idealab2026.github.io/laboratorio-cuantitativo/reports/HIMS/index.html#chart-business_sankey) · [Sankey financiero](https://idealab2026.github.io/laboratorio-cuantitativo/reports/HIMS/index.html#chart-income_sankey) · [Ventas y cotización](https://idealab2026.github.io/laboratorio-cuantitativo/reports/HIMS/index.html#chart-sales_price_indexed) · [Ventas y múltiplos](https://idealab2026.github.io/laboratorio-cuantitativo/reports/HIMS/index.html#chart-sales_multiple_overlay)

No incluir en el cuerpo etiquetas internas de auditoría, instrucciones a agentes o logs. Las reservas analíticas sí deben aparecer donde afecten a la decisión. Los identificadores de fuente y cálculo pueden usarse como referencias legibles.

## 6. Migración de tesis existentes

Las empresas migradas muestran los mismos trece capítulos; las anteriores conservan su estructura de publicación hasta su revisión. Un capítulo sin análisis suficiente conserva el título y declara la carencia concreta y el estado pendiente. No rellenarlo con una descripción genérica para pasar un test.

Registrar separadamente la versión y ratificación históricas y la cobertura del estándar vigente. «Cinco puertas ratificadas» en una versión anterior no equivale automáticamente a auditoría de todos los requisitos nuevos. La migración de estructura, la incorporación de contenido, la revisión independiente y la publicación comprobada son hitos diferentes.

## 7. Aceptación editorial

G05 debe comprobar contenido sustantivo de los trece capítulos; correspondencia de todas las cifras con fuentes o fórmulas; modelo público ejecutable o equivalente; consistencia de redondeo; ausencia de inputs ocultos; paridad web/PDF; revisión completa del render y enlaces; y estado honesto de las lagunas. Las comprobaciones automáticas que implemente el repositorio apoyan estas tareas, sin sustituir el dictamen independiente.

## Entrega privada y mapa de valoración

Aplicar la sección «Entrega de la valoración por empresa» de [la plantilla de evidencia](THESIS_ARTIFACT_TEMPLATE.md#entrega-de-la-valoración-por-empresa) en cada nueva edición. Conservar la tesis pública íntegra en HTML y enlazar su PDF y hoja nativa de Google Sheets de valoración de acceso exclusivo de la cuenta propietaria en Drive. En caso de conflicto con una referencia anterior a la distribución de archivos, prevalece esta forma de entrega. Una ficha de seguimiento sin tesis completa no lleva hoja de valoración. En cada entrega distinguir qué se ha podido reproducir y qué permanece como dato de una edición histórica.

## Lectura en pantalla e impresión

Índice jerárquico lateral con capítulos y epígrafes reales, búsqueda, enlace directo y resaltado de posición. El texto se justifica y fluye en dos columnas equilibradas a lo ancho del área de lectura desde 820 px. En pantallas estrechas el índice se abre por demanda y el texto fluye en una columna. Tablas, fórmulas independientes, esquemas y gráficos usan todo el ancho. Verificar anclas, impresión, zoom, cambios de tamaño y retorno en móvil. El PDF A4 comparte la misma prosa en dos columnas justificadas con una separación de 6 mm, también dentro de los bloques de cálculo. La última línea de cada párrafo queda alineada a la izquierda. Los controles del lector son exclusivos de la pantalla.

Las seis dimensiones del PESTEL deben desarrollarse íntegramente en ambos formatos. La explicación de cada factor, su transmisión a las variables del modelo y el indicador que se vigilará forman parte de la tesis. Mantener el título con su explicación. La matriz y su gráfico sirven de resumen.

Antes de publicar, comparar el PDF descargable con la vista web, comprobar en el documento impreso ambos márgenes de las dos columnas en los trece capítulos y actualizar los localizadores de secciones, tablas y gráficos. Revisar la composición de las páginas, conservar el dictamen anterior con sus huellas y registrar la nueva revisión de presentación. Al sustituir el PDF en Drive, mantener su identificador y los permisos privados, volver a descargarlo y verificar contenido y acceso.

## Decisión de salida de la edición 2026-12-13.2 · Historial

La decisión de 9.4 precede a la sensibilidad. El registro de figuras mantiene los cinco gráficos y los dos Sankey. Las curvas de ventas, caja y precio deben identificar qué parte del histórico se utiliza o rechaza y el efecto sobre la valoración. La tabla de decisión <code>cash_choice</code> identifica el método, muestra utilizable, denominador y definición, múltiplo seleccionado o implícito, EV, derechos, títulos, plazo y comparación de precios. En una excepción por descuento de flujos comprobar también los componentes del EV. En todos los formatos se distingue una referencia bajo revisión del objetivo central.

Separar visualmente cada cifra retirada de la decisión que la reemplaza. Reservar la edición anterior para conciliaciones. Vincular el mapa metodológico y el libro a la misma regla. La entrada para el 15 % se obtiene al final. No utilizarla para calibrar múltiplos. La hoja nativa distingue CAGR por fechas y cinco años exactos y conserva las fórmulas originales de comparación.

### Edición operativa y pruebas de impresión

Mantener una única proyección activa por escenario. Conservar la evidencia factual y reconstruir desde el mismo cálculo los cuadros y las figuras que dependían de valores sustituidos. Vincular el expediente previo desde el historial y mostrar los precios retirados solo como antecedentes identificados. En papel cada figura corta debe mantener título, leyenda, trazado y pie en la misma página. Si hay paneles extensos, separar por magnitud con su título, unidad y claves propios. Comprobar las páginas del archivo final y los destinos del índice.

## Método 2026-12-14.2 · Evidencia de la dirección y puente del caso central

Mantener los trece capítulos y el catálogo íntegro. Incluir en 6.6 el último plan aplicable y el criterio de elegibilidad. En 5.3 conciliar la variación de margen por ventana, efecto temporal identificado, intervalo condicional y persistencia estimada. En 8 y 9.1 explicar volumen, precio y coste implícitos y los argumentos de ambos signos. Mostrar en 9.1 un registro firmado por objetivo que reconcilie el compromiso con la Base y en 9.2 y 9.3 traducirlo a caja, financiación y dilución. El mapa debe mostrar cómo se llega a esa desviación antes del múltiplo.

En 9.4–9.10 mantener el contraste de cumplimiento, las alternativas de signo opuesto y la atribución contra la última edición sin alterar el cálculo por el precio anterior. En 10 registrar ecuaciones, entradas y celdas que activan cada movimiento. En 11–13 indicar qué observación invalida el supuesto y fecha de revisión. Web, PDF, hoja y ficha deben compartir edición, precio y advertencias. El control de escenarios debe detectar si una meta solo alimenta el caso Plan. Cualquier diferencia sin evidencia bloquea la publicación.


## Orden editorial del análisis de múltiplos y estructura de lectura (14/12/2026)

La estructura de lectura no acredita progreso ni ratificación. Toda ficha web, desde la apertura del expediente documental, muestra los 13 capítulos y los 99 epígrafes del marco vigente, con índice navegable. Cada epígrafe no integrado se identifica como pendiente y enumera sus tablas y gráficas previstas. El contenido documental o de versiones anteriores permanece disponible bajo su capítulo y conserva su alcance; no se inventan cifras, conclusiones ni aprobaciones. No se regeneran los informes privados históricos sin autorización.

Dentro de 9.4, conservar los 99 epígrafes canónicos (los siguientes son subdivisiones de lectura de un único epígrafe):
1. **9.4.1 Divergencia entre negocio y cotización**: ventas LTM y precio, unidades comerciales y beneficio bruto, con base común.
2. **9.4.2 Evolución histórica de múltiplos**: ventas frente a P/S, EV/ventas, EV/FCF y múltiplos por actividad.
3. **9.4.3 Justificación económica de la divergencia**: caja normalizada y económica, márgenes y conversión, dilución y cambio de perímetro.
4. **9.4.4 Referencias de valoración**: series, muestras positivas, mediana, dispersión, comparables y límites; conservar las trazas.
5. **9.4.5 Dictamen sobre el gap**: sintetizar evidencia a favor y en contra, descomponer crecimiento, múltiplo y acciones; identificar si la divergencia está explicada, no identificada o condiciona una oportunidad. Mostrar EV/ventas histórico, actual e implícito terminal sobre perímetro comparable (o alternativa justificada), distinguiendo el EV económico. Explicar el efecto en G03 o la razón de no trasladarlo. No sumar una prima mecánica, no forzar reversión ni repetir castigos de los flujos.
6. **9.4.6 Selección del múltiplo terminal**: evidencia, crecimiento, rentabilidad, reinversión y duración por escenario; conectar el dictamen con la elección y el contraste DCF.
7. **9.4.7 Sensibilidad y condiciones de invalidación**: escenarios, referencias alternativas y condiciones para reabrir el cálculo, con fuentes y fórmulas intermedias.

Usar los SVG originales dorado/azul marino de HIMS como referencia de estilo y mantener una paleta semántica homogénea: ventas doradas, cotización azul marino, series de caja o clientes diferenciadas, líneas secundarias discontinuas, ejes y unidades explícitos, fechas comunes, N/M sin unir huecos. No modificar datos ni escalas por razones decorativas. Las tablas de síntesis no sustituyen los registros y deben ocupar las posiciones definidas por el contrato.

El marco 2026-12-15.1 integra la lectura completa de 9.4 en la web y el PDF. La matriz activa de 9.4.4 es la única fuente de sus paneles impresos. Se preserva la fecha anterior de recuento en el expediente firmado. El dictamen de 9.4.5 utiliza el mismo cálculo en ambos medios. Las revisiones económicas históricas conservan su propio alcance.

## Correspondencia bidireccional entre puertas y epígrafes

Mapa operativo de responsabilidades (47 pasos y todas las posiciones del contrato activo, incluidas las subdivisiones). Cada epígrafe tiene un único paso de creación. Los pasos de complemento completan o actualizan su contenido; los de evidencia suministran datos o fuentes; los de revisión comprueban o refutan, no crean por defecto. Cuando un mismo paso tiene varias funciones sobre un epígrafe se registra la más directa en el orden creación, complemento, evidencia y revisión. Las revisiones globales incluyen los 99 epígrafes y las siete subdivisiones. Esta asignación no modifica los criterios de ratificación ni acredita el progreso de ningún emisor. En cada investigación se documentan el contenido y la evidencia en el epígrafe correspondiente y se conserva la distinción entre avance de redacción y aprobación de puertas.

La fuente de la correspondencia es `METHOD_EPIGRAPH_PLAN` en `src/site.mjs`; las dos vistas de Metodología y las tablas de referencia se derivan de ella. Los enlaces de la web permiten saltar del paso al epígrafe y viceversa. No se asigna una segunda creación por una revisión o por una actualización.

Vista por epígrafe. Véase la vista por paso en `THESIS_RESEARCH_PROTOCOL.md`. Las subdivisiones de todos los capítulos se enumeran aparte de los 99 epígrafes principales.

<!-- BEGIN METHOD_EPIGRAPH_BY_NUMBER -->
| Epígrafe | Se crea en | Se completa en | Evidencia de | Revisión en |
|---|---|---|---|---|
| 1.1 · Descripción breve de la empresa | G02.01 | — | G01.01, G01.03 | G02.09, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 1.2 · Principales magnitudes financieras | G02.05 | G03.01, G03.05, G03.09 | G01.01, G01.03, G01.04, G01.05 | G02.09, G03.10, G04.02, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 1.3 · Precio, valoración y rentabilidad esperada | G03.09 | — | — | G03.10, G04.02, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 1.4 · Conclusión preliminar | G02.08 | G03.09, G05.06 | — | G02.09, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.07 |
| 2.1 · Diagrama Sankey del modelo de negocio | G02.01 | — | G01.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 2.2 · Historia y evolución de la compañía | G02.01 | — | G01.02, G01.03, G01.06, G01.11 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 2.3 · Productos y servicios | G02.01 | — | G01.03, G01.06, G01.07 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 2.4 · Segmentos de actividad y distribución geográfica | G02.01 | G02.05 | G01.03, G01.04, G01.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 2.5 · Business Model Canvas | G02.01 | — | G01.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 2.6 · Canvas — Alianzas y socios clave | G02.01 | — | G01.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 2.7 · Canvas — Segmentos de clientes | G02.01 | — | G01.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 2.8 · Canvas — Propuesta de valor | G02.01 | — | G01.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 2.9 · Canvas — Canales | G02.01 | — | G01.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 2.10 · Canvas — Relaciones con los clientes | G02.01 | — | G01.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 2.11 · Canvas — Fuentes de ingresos | G02.01 | — | G01.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 2.12 · Canvas — Recursos clave | G02.01 | — | G01.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 2.13 · Canvas — Actividades clave | G02.01 | — | G01.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 2.14 · Canvas — Estructura de costes | G02.01 | — | G01.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 2.15 · Misión, visión y valores | G02.01 | — | G01.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 3.1 · PESTEL — entorno político | G02.02 | — | — | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 3.2 · PESTEL — entorno económico | G02.02 | — | — | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 3.3 · PESTEL — entorno sociocultural | G02.02 | — | — | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 3.4 · PESTEL — entorno tecnológico | G02.02 | — | — | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 3.5 · PESTEL — entorno ecológico | G02.02 | — | — | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 3.6 · PESTEL — entorno legal | G02.02 | — | — | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 3.6.1 · Actualizaciones regulatorias materiales | G02.02 | — | — | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 3.7 · Tamaño de mercado: TAM, SAM y SOM | G02.02 | G03.02 | G01.11 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 3.8 · Evolución y perspectivas del sector | G02.02 | G03.02 | G01.11 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 3.9 · Porter — rivalidad entre competidores | G02.02 | G02.03 | — | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 3.9.1 · Competencia y creación de valor | G02.02 | G02.03 | — | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 3.10 · Porter — poder de negociación de los clientes | G02.02 | G02.03 | — | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 3.11 · Porter — amenaza de nuevos competidores | G02.02 | G02.03 | — | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 3.12 · Porter — amenaza de productos sustitutivos | G02.02 | G02.03 | — | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 3.13 · Porter — poder de negociación de los proveedores | G02.02 | G02.03 | — | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 3.14 · Análisis individualizado de competidores | G02.03 | G03.05 | G02.02 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 3.14.1 · Posición en la cadena de valor | G02.03 | G03.05 | G02.02 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 3.15 · Cuotas de mercado y posicionamiento competitivo | G02.03 | G03.02 | G02.02 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 3.15.1 · Límites de comparabilidad | G02.03 | G03.02 | G02.02 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 4.1 · Capacidades comerciales | G02.04 | — | G01.03, G02.01 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 4.1.1 · Límites de las métricas por unidad | G02.04 | — | G01.03, G02.01 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 4.2 · Capacidades técnicas y productivas | G02.04 | — | G01.03, G01.06, G02.01 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 4.3 · Capacidad de innovación e I+D | G02.04 | — | G01.03, G01.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 4.4 · Recursos humanos y organizativos | G02.04 | G02.06 | G01.03, G01.09 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 4.5 · Ventajas competitivas (MOAT) | G02.04 | — | G02.02, G02.03 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 4.5.1 · Prueba de durabilidad de la ventaja | G02.04 | — | G02.02, G02.03 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 4.6 · Escalabilidad y poder de fijación de precios | G02.04 | G02.05 | G02.01, G02.03 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 4.7 · Análisis VRIO | G02.04 | — | — | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 5.1 · Diagrama Sankey de la cuenta de resultados | G02.05 | — | G01.03, G01.04 | G02.09, G03.10, G04.01, G04.02, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 5.2 · Evolución histórica de ingresos y beneficios | G02.05 | — | G01.03, G01.04, G01.05 | G02.09, G03.10, G04.01, G04.02, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 5.3 · Estructura de costes y márgenes | G02.05 | — | G01.03, G01.04, G01.05 | G02.09, G03.10, G04.01, G04.02, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 5.3.1 · Calidad del resultado y recuperación necesaria | G02.05 | — | G01.03, G01.04, G01.05 | G02.09, G03.10, G04.01, G04.02, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 5.3.2 · Efectos del calendario y normalización | G02.05 | — | G01.03, G01.04, G01.05 | G02.09, G03.10, G04.01, G04.02, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 5.4 · Generación de flujo de caja libre | G02.05 | G03.03 | G01.03, G01.04, G01.05 | G02.09, G03.10, G04.01, G04.02, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 5.4.1 · Conciliación de flujo equivalente y efectivo | G02.05 | G03.03 | G01.03, G01.04, G01.05 | G02.09, G03.10, G04.01, G04.02, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 5.5 · Balance y endeudamiento | G02.05 | G03.04 | G01.03, G01.04, G01.10 | G02.09, G03.10, G04.01, G04.02, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 5.5.1 · Compromisos, arrendamientos y divisas | G02.05 | G03.04 | G01.03, G01.04, G01.10 | G02.09, G03.10, G04.01, G04.02, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 5.6 · ROIC y tasa de reinversión | G02.05 | G02.07, G03.03 | G01.03, G01.04 | G02.09, G03.10, G04.01, G04.02, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 5.7 · Capital circulante | G02.05 | G03.03 | G01.03, G01.04 | G02.09, G03.10, G04.01, G04.02, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 5.8 · Dilución y evolución del beneficio por acción | G02.05 | G03.04 | G01.03, G01.04, G01.10 | G02.09, G03.10, G04.01, G04.02, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 5.8.1 · Ejecución financiera por acción y remuneración en acciones | G02.05 | G03.04 | G01.03, G01.04, G01.10 | G02.09, G03.10, G04.01, G04.02, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 5.9 · Banderas rojas contables | G02.05 | — | G01.03, G01.04 | G02.09, G03.10, G04.01, G04.02, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.1 · Análisis individual de los principales directivos | G02.06 | — | G01.09 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.1.1 · Dirección e incentivos | G02.06 | — | G01.09 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.1.2 · Capacidades y pruebas pendientes | G02.06 | — | G01.09 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.2 · Comparación de equipos directivos con competidores | G02.03 | G02.06 | — | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.3 · Trayectoria profesional y reputación | G02.06 | — | G01.09 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.3.1 · Resultados en mandatos previos | G02.06 | — | G01.09 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.3.2 · Evidencia adversa de ejecución | G02.06 | — | G01.09 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.4 · Remuneración e incentivos | G02.06 | — | G01.09 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.4.1 · Conflictos y operaciones vinculadas | G02.06 | — | G01.09 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.4.2 · Exposición económica de los directivos | G02.06 | — | G01.09 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.5 · Skin in the game y estructura accionarial | G02.06 | — | G01.09 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.5.1 · Incentivos y control | G02.06 | — | G01.09 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.5.2 · Contrapesos y sucesión | G02.06 | — | G01.09 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.5.3 · Participación frente a retribución | G02.06 | — | G01.09 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.6 · Cumplimiento histórico de objetivos y guidance | G02.07 | — | G01.03, G01.04, G01.05, G01.06, G01.07, G01.08, G02.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.6.1 · Cronología y evaluación de previsiones | G02.07 | — | G01.03, G01.04, G01.05, G01.06, G01.07, G01.08, G02.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.6.2 · Previsión y resultado | G02.07 | — | G01.03, G01.04, G01.05, G01.06, G01.07, G01.08, G02.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.6.3 · Revisión del plan estratégico | G02.07 | — | G01.03, G01.04, G01.05, G01.06, G01.07, G01.08, G02.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.6.4 · Desviaciones y excepciones | G02.07 | — | G01.03, G01.04, G01.05, G01.06, G01.07, G01.08, G02.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.6.5 · Política de ejecución y dictamen | G02.07 | — | G01.03, G01.04, G01.05, G01.06, G01.07, G01.08, G02.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.7 · Política de asignación de capital | G02.07 | — | G01.10, G01.11, G02.05, G02.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.7.1 · Ejecución y asignación | G02.07 | — | G01.10, G01.11, G02.05, G02.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.7.2 · Caso de inversión material | G02.07 | — | G01.10, G01.11, G02.05, G02.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.7.3 · Evaluación conjunta y diligencia pendiente | G02.07 | — | G01.10, G01.11, G02.05, G02.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 7.1 · Debilidades | G02.08 | — | G02.04 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 7.2 · Amenazas | G02.08 | — | G02.02, G02.03 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 7.3 · Fortalezas | G02.08 | — | G02.04 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 7.4 · Oportunidades | G02.08 | — | G02.02, G02.03 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 7.5 · Matriz DAFO | G02.08 | — | — | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 7.6 · Matriz CAME — corregir, afrontar, mantener y explotar | G02.08 | — | — | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 7.7 · Estrategia empresarial y objetivos | G02.07 | G02.08 | G01.06, G01.07, G01.08, G01.11 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 7.8 · Evaluación crítica de la estrategia de la dirección | G02.07 | G02.08 | G01.07, G01.08, G02.06 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 8.1 · Motores de crecimiento | G02.08 | — | G01.06, G02.01, G02.02, G02.04 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 8.1.1 · Precio, captación e inversión | G02.08 | — | G01.06, G02.01, G02.02, G02.04 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 8.1.2 · Integración y ventaja competitiva | G02.08 | — | G01.06, G02.01, G02.02, G02.04 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 8.2 · Crecimiento orgánico e inorgánico | G02.05 | G02.07, G02.08 | G01.03, G01.06, G01.11, G02.01 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 8.2.1 · Cambios de perímetro | G02.05 | G02.07, G02.08 | G01.03, G01.06, G01.11, G02.01 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 8.2.2 · Mezcla de productos y precios | G02.05 | G02.07, G02.08 | G01.03, G01.06, G01.11, G02.01 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 8.2.3 · Mejora regional y evidencia | G02.05 | G02.07, G02.08 | G01.03, G01.06, G01.11, G02.01 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 8.2.4 · Puente orgánico y adquirido | G02.05 | G02.07, G02.08 | G01.03, G01.06, G01.11, G02.01 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 8.3 · Nuevas oportunidades de negocio | G02.08 | — | G01.06, G01.11, G02.01, G02.02 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 8.4 · Opcionalidades futuras | G02.08 | — | G01.06, G01.11 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 8.5 · Catalizadores e indicadores de seguimiento | G02.08 | — | G01.06, G01.07, G01.08, G01.11 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 8.5.1 · Calendario de reconocimiento | G02.08 | — | G01.06, G01.07, G01.08, G01.11 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 8.5.2 · Competencia y coste | G02.08 | — | G01.06, G01.07, G01.08, G01.11 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 8.5.3 · Extraordinarios y acciones | G02.08 | — | G01.06, G01.07, G01.08, G01.11 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 8.5.4 · Calidad de caja | G02.08 | — | G01.06, G01.07, G01.08, G01.11 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 8.5.5 · Traducción a escenarios | G02.08 | — | G01.06, G01.07, G01.08, G01.11 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 8.5.6 · Resultados que cambiarían la decisión | G02.08 | — | G01.06, G01.07, G01.08, G01.11 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 9.1 · Hipótesis de partida | G03.01 | G03.02, G03.07 | G01.01, G01.06, G01.07, G01.08, G02.02, G02.05, G02.07, G02.08 | G03.10, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.1.1 · Alcance del cierre | G03.01 | G03.02, G03.07 | G01.01, G01.06, G01.07, G01.08, G02.02, G02.05, G02.07, G02.08 | G03.10, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.1.2 · Ingresos y unidades | G03.01 | G03.02, G03.07 | G01.01, G01.06, G01.07, G01.08, G02.02, G02.05, G02.07, G02.08 | G03.10, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.1.3 · Gastos exigidos por el plan | G03.01 | G03.02, G03.07 | G01.01, G01.06, G01.07, G01.08, G02.02, G02.05, G02.07, G02.08 | G03.10, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.1.4 · Del compromiso a la base | G03.01 | G03.02, G03.07 | G01.01, G01.06, G01.07, G01.08, G02.02, G02.05, G02.07, G02.08 | G03.10, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.1.5 · Inversión, escala y calidad de caja | G03.01 | G03.02, G03.07 | G01.01, G01.06, G01.07, G01.08, G02.02, G02.05, G02.07, G02.08 | G03.10, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.1.6 · Presupuesto de coste en el año del plan | G03.01 | G03.02, G03.07 | G01.01, G01.06, G01.07, G01.08, G02.02, G02.05, G02.07, G02.08 | G03.10, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.1.7 · Horizonte de salida | G03.01 | G03.02, G03.07 | G01.01, G01.06, G01.07, G01.08, G02.02, G02.05, G02.07, G02.08 | G03.10, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.1.8 · Conciliación de objetivos y escenario central | G03.01 | G03.02, G03.07 | G01.01, G01.06, G01.07, G01.08, G02.02, G02.05, G02.07, G02.08 | G03.10, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.1.9 · Margen requerido y coste por unidad | G03.01 | G03.02, G03.07 | G01.01, G01.06, G01.07, G01.08, G02.02, G02.05, G02.07, G02.08 | G03.10, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.2 · Proyecciones financieras a cinco años | G03.02 | G03.03, G03.04, G03.07 | G02.05, G03.01 | G03.10, G04.02, G04.03, G04.04, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.2.1 · Del resultado ajustado a efectivo | G03.02 | G03.03, G03.04, G03.07 | G02.05, G03.01 | G03.10, G04.02, G04.03, G04.04, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.2.2 · Periodo de enlace | G03.02 | G03.03, G03.04, G03.07 | G02.05, G03.01 | G03.10, G04.02, G04.03, G04.04, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.2.3 · Criterio contable y proyección | G03.02 | G03.03, G03.04, G03.07 | G02.05, G03.01 | G03.10, G04.02, G04.03, G04.04, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.3 · Necesidades de inversión y financiación | G03.04 | G03.07 | G01.10, G01.11, G02.05, G02.07, G03.01, G03.02, G03.03 | G03.10, G04.02, G04.03, G04.04, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.3.1 · Calendario de obligaciones | G03.04 | G03.07 | G01.10, G01.11, G02.05, G02.07, G03.01, G03.02, G03.03 | G03.10, G04.02, G04.03, G04.04, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.3.2 · Otros compromisos | G03.04 | G03.07 | G01.10, G01.11, G02.05, G02.07, G03.01, G03.02, G03.03 | G03.10, G04.02, G04.03, G04.04, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.3.3 · Capital externo condicionado | G03.04 | G03.07 | G01.10, G01.11, G02.05, G02.07, G03.01, G03.02, G03.03 | G03.10, G04.02, G04.03, G04.04, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.3.4 · Coste y dilución | G03.04 | G03.07 | G01.10, G01.11, G02.05, G02.07, G03.01, G03.02, G03.03 | G03.10, G04.02, G04.03, G04.04, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.3.5 · Límite de continuidad | G03.04 | G03.07 | G01.10, G01.11, G02.05, G02.07, G03.01, G03.02, G03.03 | G03.10, G04.02, G04.03, G04.04, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.4 · Análisis histórico de múltiplos | G03.05 | — | G01.01, G01.03, G01.04, G01.05, G02.05 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.4.1 · Divergencia entre negocio y cotización | G03.05 | — | G01.04, G01.05 | G03.10, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.4.2 · Evolución histórica de múltiplos | G03.05 | — | G01.04, G01.05 | G03.10, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.4.3 · Justificación económica de la divergencia | G03.05 | — | G01.04, G01.05, G01.10, G02.05, G03.03, G03.04 | G03.10, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.4.4 · Referencias de valoración | G03.05 | — | G01.04, G01.05, G02.03 | G03.10, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.4.5 · Dictamen sobre el gap | G03.05 | G03.06 | — | G03.10, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.4.6 · Selección del múltiplo terminal | G03.06 | G03.07, G03.08 | G02.02, G03.05 | G03.10, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.4.7 · Sensibilidad y condiciones de invalidación | G03.07 | G03.09, G04.04 | G03.06 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.5 · Valoración por múltiplos | G03.06 | G03.09 | G03.02, G03.03, G03.04, G03.05 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.5.1 · Derechos, financiación y precio | G03.06 | G03.09 | G03.02, G03.03, G03.04, G03.05 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.6 · Descuento de flujos de caja (DCF) | G03.08 | G03.09 | G03.02, G03.03, G03.04, G03.06 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.6.1 · Contraste independiente por activos | G03.08 | G03.09 | G03.02, G03.03, G03.04, G03.06 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.7 · Escenarios Bear, Base y Bull | G03.07 | G03.09 | G01.08, G02.07, G02.08, G03.01, G03.02, G03.04, G03.06, G03.08 | G03.10, G04.02, G04.03, G04.04, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.8 · Precios objetivos y CAGR | G03.09 | — | G03.04, G03.07, G03.08 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.9 · Margen de seguridad y precios de entrada | G03.09 | — | G03.07 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.10 · Análisis de sensibilidad | G03.07 | G03.08, G03.09, G04.04 | G02.08 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.10.1 · Éxito extraordinario | G03.07 | G03.08, G03.09, G04.04 | G02.08 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.10.1.1 · Qué tendría que ocurrir | G03.07 | G03.08, G03.09, G04.04 | G02.08 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.10.1.2 · Cómo se financia el crecimiento | G03.07 | G03.08, G03.09, G04.04 | G02.08 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.10.1.3 · Del flujo al precio de salida | G03.07 | G03.08, G03.09, G04.04 | G02.08 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.10.1.4 · Qué puede hacer fallar el escenario | G03.07 | G03.08, G03.09, G04.04 | G02.08 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.10.1.5 · Fuentes y reproducción | G03.07 | G03.08, G03.09, G04.04 | G02.08 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.10.2 · Sensibilidad operativa y alternativas frente al plan directivo | G03.07 | G03.08, G03.09, G04.04 | G02.08 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.10.3 · Sensibilidad al rendimiento de la reinversión | G03.07 | G03.08, G03.09, G04.04 | G02.08 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.10.4 · Pruebas de resistencia operativa y financiera | G03.07 | G03.08, G03.09, G04.04 | G02.08 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.10.5 · Sensibilidad al FCF y al múltiplo de salida | G03.07 | G03.08, G03.09, G04.04 | G02.08 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.10.6 · Sensibilidad del DCF al WACC y al crecimiento perpetuo | G03.07 | G03.08, G03.09, G04.04 | G02.08 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.10.7 · Implicaciones para la tesis y condiciones que modificarían la conclusión | G03.07 | G03.08, G03.09, G04.04 | G02.08 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.11 · Alfa histórico y rentabilidad relativa | G03.05 | — | G01.01 | G03.10, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.12 · Fuentes de alfa potencial | G02.08 | G03.06, G03.09 | G02.03, G02.04, G03.05 | G02.09, G03.10, G04.01, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 10.1 · Datos de partida y fuentes | G01.01 | G01.03, G01.04, G01.05, G01.06, G01.07, G01.10, G01.11, G03.01, G03.05, G03.10 | G01.02 | G01.12, G04.02, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 10.1.1 · Cálculos y alcance de comparaciones de precios | G01.01 | G01.03, G01.04, G01.05, G01.06, G01.07, G01.10, G01.11, G03.01, G03.05, G03.10 | G01.02 | G01.12, G04.02, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 10.1.2 · Cálculos de dirección e incentivos | G01.01 | G01.03, G01.04, G01.05, G01.06, G01.07, G01.10, G01.11, G03.01, G03.05, G03.10 | G01.02 | G01.12, G04.02, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 10.2 · Fórmulas utilizadas | G03.10 | — | — | G04.02, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 10.3 · Justificación de hipótesis | G03.01 | G03.02, G03.07, G03.10 | G01.02, G02.07 | G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 10.4 · Desarrollo reproducible de los cálculos | G03.10 | — | — | G04.02, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 11.1 · Riesgos estructurales y coyunturales | G02.08 | G04.01 | G01.03, G01.04, G01.07, G01.09, G01.10, G01.11, G02.01, G02.02, G02.05, G02.06 | G02.09, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 11.1.1 · Riesgos materiales y condiciones de revisión | G02.08 | G04.01 | G01.03, G01.04, G01.07, G01.09, G01.10, G01.11, G02.01, G02.02, G02.05, G02.06 | G02.09, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 11.2 · Tesis bajista y argumentos contrarios | G04.01 | — | G02.08 | G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 11.3 · Indicadores de alerta | G02.08 | G04.01 | G02.04 | G02.09, G04.04, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 11.4 · Condiciones de invalidación | G02.08 | G03.07, G04.04 | — | G02.09, G04.05, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 12.1 · Informes oficiales | G01.03 | G01.04, G01.05, G01.09, G01.11, G05.05 | — | G01.12, G04.07, G04.08, G05.01, G05.02, G05.04, G05.06, G05.07, G05.08 |
| 12.1.1 · Estudios de negocio | G01.03 | G01.04, G01.05, G01.09, G01.11, G05.05 | — | G01.12, G04.07, G04.08, G05.01, G05.02, G05.04, G05.06, G05.07, G05.08 |
| 12.1.2 · Fuentes públicas primarias | G01.03 | G01.04, G01.05, G01.09, G01.11, G05.05 | — | G01.12, G04.07, G04.08, G05.01, G05.02, G05.04, G05.06, G05.07, G05.08 |
| 12.1.3 · Reproducción de la valoración vigente | G01.03 | G01.04, G01.05, G01.09, G01.11, G05.05 | — | G01.12, G04.07, G04.08, G05.01, G05.02, G05.04, G05.06, G05.07, G05.08 |
| 12.1.4 · Reproducción de ediciones anteriores | G01.03 | G01.04, G01.05, G01.09, G01.11, G05.05 | — | G01.12, G04.07, G04.08, G05.01, G05.02, G05.04, G05.06, G05.07, G05.08 |
| 12.1.5 · Fuentes y evidencias reproducibles | G01.03 | G01.04, G01.05, G01.09, G01.11, G05.05 | — | G01.12, G04.07, G04.08, G05.01, G05.02, G05.04, G05.06, G05.07, G05.08 |
| 12.1.6 · Referencias | G01.03 | G01.04, G01.05, G01.09, G01.11, G05.05 | — | G01.12, G04.07, G04.08, G05.01, G05.02, G05.04, G05.06, G05.07, G05.08 |
| 12.2 · Conferencias de resultados | G01.07 | G05.05 | — | G01.12, G04.07, G04.08, G05.01, G05.02, G05.04, G05.06, G05.07, G05.08 |
| 12.2.1 · Evidencia histórica adicional | G01.07 | G05.05 | — | G01.12, G04.07, G04.08, G05.01, G05.02, G05.04, G05.06, G05.07, G05.08 |
| 12.3 · Presentaciones a inversores | G01.06 | G05.05 | — | G01.12, G04.07, G04.08, G05.01, G05.02, G05.04, G05.06, G05.07, G05.08 |
| 12.4 · Fuentes sectoriales | G02.02 | G02.03, G05.05 | G01.11 | G02.09, G04.07, G04.08, G05.01, G05.02, G05.04, G05.06, G05.07, G05.08 |
| 12.5 · Calendario de próximos acontecimientos | G01.11 | G02.08, G05.08 | G01.05 | G01.12, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 13.1 · Evaluación de la calidad del negocio | G02.08 | G05.06 | — | G02.09, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.07 |
| 13.2 · Evaluación de la oportunidad bursátil | G03.09 | G05.06 | G03.07 | G03.10, G04.02, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.07 |
| 13.3 · Conclusión definitiva | G05.06 | — | G03.09 | G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.07 |
| 13.4 · Historial de actualizaciones | G01.02 | G05.08 | — | G01.12, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
<!-- END METHOD_EPIGRAPH_BY_NUMBER -->

## Publicación progresiva por epígrafe (instrucción del propietario, 14/12/2026)

La tesis web es el documento en construcción desde la investigación. Integrar cada contenido sustantivo en el epígrafe que le corresponde según el mapa de puertas; publicar las entregas parciales expresamente autorizadas, con fecha, fuentes públicas, cálculos, limitaciones y estado de cada epígrafe. Los epígrafes aún no desarrollados permanecen visibles como pendientes. Distinguir redacción disponible, en desarrollo y ratificación formal. El formato `epigraph_progress_v1` del catálogo provisional es exclusivamente web, sin objetivos ni CAGR oficiales mientras la publicación siga pendiente. No transferir expedientes privados, datos personales ni enlaces privados de trabajo a la web. El registro de investigación y sus revisiones se conservan en el archivo institucional.

El PDF definitivo y la plantilla nativa de valoración cumplimentada son los últimos entregables: no se generan ni se enlazan para una tesis en construcción. Se cierran en G05 tras los análisis y revisiones anteriores, con la paridad y los controles exigidos por el protocolo. La publicación parcial no modifica los dictámenes ni supone ratificación de una puerta, certificación del estándar o autorización de una conclusión de inversión. El contrato de las tesis completas y sus controles permanece intacto.

### G05.04 · Paridad de componentes gráficos con HIMS

Comprobar el resultado visible, no solo el catálogo ni la firma. Los seis paneles de 2.1 y 5.1 se generan mediante scripts/midas_sankey.py, con datos trazables y la geometría, tipografía y semántica cromática comunes de HIMS. HIMS fija identidad visual (paleta, tipografía, proporciones, jerarquía y legibilidad), no categorías, número de ramas ni topología. Elegir por período el desglose económico publicado más informativo, granular, mutuamente excluyente y conciliable (productos o servicios antes que geografía cuando exista suficiente detalle); justificar base, cobertura y residuales, sin inventar datos. Mantener clientes, oferta, distribución y monetización separados de flujos monetarios y desgloses geográficos/segmentos como vistas alternativas. En 5.1 representar en un mismo flujo continuo ingresos por origen, bruto, coste de ventas, EBIT, gastos funcionales, resultados no operativos, impuestos y neto cuando los signos lo permitan; usar conciliación firmada separada si hay pérdidas, saldos negativos o créditos fiscales que impidan bandas no negativas. La vista complementaria del puente no sustituye al flujo integral cuando sea posible. No sumar gastos por naturaleza y por función, no convertir pérdidas en ingresos ni inventar desgloses. Las bandas mantienen una escala lineal por panel. El contrato rechaza cualquier SVG alternativo o alterado, aun cuando conserve la firma y posición correctas. Comprobar texto, escalas, cortes, contraste y legibilidad en pantalla y en el PDF final. Para cada otra familia gráfica cotejar explícitamente con su posición HIMS, documentar las diferencias necesarias por datos o sector y guardar la inspección comparativa independiente. Una diferencia editorial injustificada obliga a corregir antes de publicar; no basta con copiar CSS o cabecera. La comprobación contractual automática de Sankeys no equivale por sí sola a una inspección visual de las demás familias.

Una adenda limitada a un componente conserva los demás dictámenes y declara el alcance y las lagunas concretas; no se confunde con una homologación de todas las figuras de la edición.

## 9.4.7 · Simetría del crecimiento

En cada alta y revisión, dentro de los apartados existentes, presentar la última observación comparable y la guía, las unidades y porcentajes por año y el puente hasta el beneficio por acción. En 8 y 9.1–9.3 explicar cada aceleración, desaceleración o persistencia material, incluyendo margen y dilución. Mostrar qué parte es efecto de la base y qué parte depende de captar, vender, invertir o retener más o menos. En 9.4–9.10 comparar mantener unidades incrementales y mantener tasas, cuantificar la alternativa opuesta y someter a prueba la duración terminal. Identificar qué dato y en qué fecha haría cambiar la hipótesis. Si la evidencia solo admite una valoración condicionada, indicarlo desde la conclusión. El lector ha de poder reproducir el recorrido en el registro público. Conservar las 389 posiciones del contrato.

## G05.04 · Archivo documental común de HIMS · 21/12/2026

Requisito de publicación para toda tesis nueva o revisada. Enlazar «Documentación oficial» desde la cabecera y la ficha al desplegable situado tras la portada y antes del capítulo 1. Los títulos del archivo quedan fuera de la numeración de los trece capítulos.

- **Fuentes de la valoración.** Agrupar por uso los originales decisivos para el apartado 9.4 y facilitar el acceso al índice 12.1 y a los cálculos. Hacer visible qué materiales son públicos y cuáles requieren permiso.
- **Archivo por tipo de documento.** Usar las mismas funciones, orden de lectura, controles nativos, identidad y buscador que HIMS. Adaptar las familias al emisor. Incluir títulos inteligibles, períodos o fechas aplicables, códigos, formato visible y enlace directo. Mostrar el recuento de cada categoría. Agrupar alias del mismo destino. Separar e identificar las fuentes suplementarias. No mezclar documentos privados con originales públicos.
- **Buscador.** Filtrar por título, código, fecha o período, categoría y formato, con varias palabras, sin distinguir acentos ni mayúsculas. Actualizar recuentos, mostrar el estado sin resultados y restaurar la apertura previa al limpiar. Los enlaces y grupos seguirán siendo accesibles sin búsqueda.
- **Anexo impreso.** Tras la conclusión, mostrar enteras las fuentes de valoración y todas las familias con la misma clasificación, permisos, títulos, formatos, códigos y enlaces. Conservar legibilidad, numeración y marcadores. Un listado plano de códigos o una remisión al índice no cumplen el estándar.
- **Control de salida.** Reutilizar `scripts/thesis_archive.py` y `scripts/thesis_archive.mjs`, que comparten lector con `scripts/hims_sources.mjs`. Comparar visualmente ambas salidas y verificar la ficha servida. Cualquier omisión detiene la publicación.

## G02.02 · Del mercado a las ventas · G02.02/2026-12-26.2

En toda tesis nueva o revisada, conservar las posiciones del catálogo y completar el contraste dentro de ellas. El lector ha de poder reconstruir la respuesta a esta pregunta antes de ver la valoración. ¿Cuánto crecería cada negocio si mantuviera su posición y qué debe ocurrir para superar o quedar por debajo de ese crecimiento?

- **3.7.** Publicar por negocio el mercado total, las exclusiones, el importe o volumen accesible y la cuota necesaria. Homogeneizar unidades, moneda y universo de clientes. Documentar la alternativa acotada cuando falte un denominador.
- **3.8.** Combinar en la tabla de historia y previsión observaciones previas y una estimación a la salida para cada actividad. Indicar fase, cambios estructurales, competencia y efecto en volumen y precio. Distinguir horizonte externo, interpolación y supuestos propios. En la vía acotada identificar en la fila que se trata de un intervalo de ventas obtenibles y explicar su cálculo. Un historial aislado o una cifra global acumulada en prosa son insuficientes.
- **3.15.** Comparar la posición resultante con las capacidades de la empresa y las de rivales y sustitutos. Mostrar límites ante denominadores incompatibles y evidencia contraria. Un concurso no fija por sí solo la cuota de toda la industria.
- **9.1.2, 9.1.4 y 9.1.5.** Conciliar las series de 3.7–3.8 y 3.15 con las unidades, precios, ingresos externos, márgenes y capital necesarios. Explicar la diferencia frente al caso de cuota constante o a los límites reproducibles.
- **9.4.3–9.4.7 y 9.5.** Separar ejecución y expectativas del comprador. Mostrar el escenario de menor y mayor actividad con múltiplo fijo, y el cambio de múltiplo con idéntico negocio. Identificar la causa de la prima, su posible duración y qué hecho la invalidaría. Si la financiación falla, explicar el déficit y suspender el precio.
- **12.1, 12.4 y 13.** Conservar fuentes y localizadores verificables, límites de los datos y eventos de seguimiento. El historial de cambios indica si se revisaron las conclusiones de mercado y qué cambió en la valoración.

Usar los identificadores de la plantilla en la web. Cotejar también el contenido legible del PDF y la hoja privada con el modelo. Mantener los 13 capítulos y las 389 posiciones, sin añadir tablas independientes.

### Pautas de lectura de la valoración sectorial a cinco años

- En **3.8** identificar por mercado los pares, ausencias, cobertura, fuente, fecha, unidad, base temporal y ejercicios observados. Presentar juntos la mediana histórica, la actual y los tres múltiplos previstos al horizonte. Explicar cuánto de la diferencia procede del denominador, tecnología, márgenes, inversión y coste del capital. Conservar la previsión de actividad junto a este contraste.
- En **9.4.6** presentar, para cada supuesto de mercado, la referencia sectorial, la prima o descuento porcentual, el múltiplo de la empresa y el precio resultante con negocio central constante. Desglosar por actividad cuando las referencias difieran. Justificar el ajuste, incluido cero, y mostrar por separado el precio sin prima y el precio si el sector mantiene su múltiplo actual. Aclarar las condiciones que harían abandonar la hipótesis. No confundir estas sensibilidades con el escenario bajista o alcista completo.
- En **9.5** conciliar el caso central con el precio de la ficha. En **12.1 y 12.4** identificar evidencia y limitaciones. El lector debe poder reconstruir los importes sin consultar el código. Usar texto o celdas dentro de las posiciones existentes en la web y el PDF. Conservar las 389 posiciones del catálogo y los dictámenes históricos.

## Continuidad después de la salida · G02.02/2026-12-29.1

Obligatoria y bloqueante desde G02 para toda tesis nueva, revisión, reedición o sustitución, en cualquier industria. Abarca también las rutas por flujos, suma de partes y métricas especiales. Mantener el horizonte de inversión. Estudiar por separado qué crecimiento, reinversión y riesgos podría esperar el comprador al terminar ese horizonte. Las entregas intactas identificadas por ruta y huella conservan su dictamen histórico. Cualquier alteración exige la prueba vigente.

- En **3.8** hacer visibles el horizonte posventa y dos duraciones alternativas, la evidencia y sus fechas, incluidas las observaciones desfavorables. Diferenciar estimación propia de previsión externa.
- En **9.4.6** explicar la misma regla en las dos partes, sus excepciones, el capital comprometido, la prima propia y los resultados en moneda por acción de mover sector y empresa por separado, con prima recalculada y congelada. Mostrar duración, cantidades y convergencia. Identificar cuándo se anularía o cambiaría de signo el canal.
- En **9.5 y 9.6** conciliar el horizonte del descuento y el de los múltiplos. Separar todo contraste con calendario distinto. En **12.1, 12.4 y 13** vincular la evidencia, límites y cambios. Mantener el inventario editorial vigente.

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
