# MIDAS · estructura fija y evidencia del informe público

Versión metodológica 2026-12-14.2. Contrato de archivo compatible con 2026-12-08. Se aplica a todas las tesis de empresas, completas o parciales, y a sus representaciones web y PDF. La profundidad depende del negocio y la evidencia; los capítulos y su orden permanecen fijos.

## Portada ejecutiva e identidad de publicación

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

## 1. Marco común de la tesis maestra · 2026-12-14.2

El catálogo mínimo reúne 13 capítulos, 99 subepígrafes, 93 tablas de datos y 39 familias de gráficas y herramientas visuales. La numeración siguiente indica el lugar exacto de cada entrega. Metodología de MIDAS muestra la misma lista, tomada de `THESIS_FRAMEWORK` en `src/thesis-report.mjs`.

El Sankey de modelo de negocio va en **2.1**, inmediatamente después del resumen ejecutivo. Es diferente del Sankey de cuenta de resultados en **5.1**, al inicio del análisis económico-financiero. Los dos tienen su propia tabla de conciliación o evidencia. No utilizar anchos monetarios inventados: si no existe desglose monetario, el esquema de actividad de 2.1 es no cuantitativo y se rotula como tal. El Sankey financiero exige datos contables conciliados.

El MOAT se analiza en **4.5**, con matriz comparativa y evidencia de duración y erosión. Las tablas de equipo directivo se sitúan en **6.1** (emisor, una fila por directivo material) y **6.2** (emisor y competidores materiales, por directivo y cargo equivalente). Para los pares privados, conservar las filas y declarar explícitamente qué información no se divulga; no simular comparabilidad.

El alfa se estudia en **9.11** y **9.12**. El histórico usa retornos totales mensuales coincidentes, en la misma moneda, con dividendos reinvertidos, índice de mercado pertinente y tasa libre de riesgo compatible; contraste sectorial cuando haya datos. Estimar por MCO (R_{acción,t}-R_{f,t}=α_m+β(R_{índice,t}-R_{f,t})+ε_t), anualizar el intercepto como (12α_m), indicar frecuencia, muestra, beta, R², intervalo de confianza y convención. Cinco años de referencia y mínimo 36 meses para una regresión interpretable; usar menos de cinco años solo con período explícito y reserva de muestra, sin inventar historial pre-IPO. Alfa móvil: ventana de 36 meses, con historia suficiente para una serie útil. El exceso de CAGR de la acción frente al índice no es el alfa de Jensen. El alfa potencial es la hipótesis diferencial de la tesis frente a las expectativas de mercado, no una rentabilidad futura garantizada. No extrapolar el alfa histórico a los escenarios.

### Reglas del catálogo

- Incorporar siempre las dos gráficas de ventas y mercado y su serie reproducible en 9.4; desde 2026-12-11.1 son entregas obligatorias. La versión 2026-12-08.3 conserva su auditoría histórica, no acredita estas familias nuevas.
- Tablas y gráficas adicionales se admiten siempre que aporten evidencia relevante y se ubiquen en el capítulo correspondiente. No sustituyen ni eliminan las obligatorias.
- Las columnas son mínimas; se pueden añadir columnas y paneles por legibilidad. Cuando proceda, separar una familia de tabla en paneles con claves comunes explícitas. No inventar datos. N/D significa no divulgado o no verificable, N/M no significativo; justificar cada laguna material. Adaptar métricas financieras al sector sin perder su finalidad.
- Series históricas: al menos cinco ejercicios cuando se disponga de ellos, preferiblemente diez cuando sean relevantes para ciclos; hasta ocho trimestres recientes comparables. Fechas, moneda, perímetro, unidades y definiciones explícitas; fuentes y fórmulas precisas. Evitar extrapolaciones de precios o métricas privadas.
- El marco rige la tesis completa, no una segunda versión resumida. Actualizaciones integradas; historial editorial solo al final de 13.4. Las versiones y evidencias se archivan fuera del cuerpo.
- Migrar HIMS primero y conservar su análisis y cifras hasta que la evidencia justifique un cambio. Tras validarla, migrar las demás. No convertir una edición existente en conforme al nuevo marco por herencia o por añadir encabezados.

### 1. Resumen ejecutivo (`summary`)

**1.1. Descripción breve de la empresa**

**1.2. Principales magnitudes financieras**

- **Tabla: Ficha financiera y bursátil** (`summary_metrics`). Columnas mínimas: Métrica · Valor · Unidad o moneda · Período o fecha · Fuente. Alcance: Último ejercicio, TTM y fecha de referencia según métrica: ventas, EBITDA, EBIT, beneficio neto, FCF, caja, deuda, ROIC, acciones, precio, capitalización, EV y múltiplos.

**1.3. Precio, valoración y rentabilidad esperada**

- **Tabla: Resumen de valoración** (`summary_cases`). Columnas mínimas: Escenario · Precio objetivo · Fecha objetivo · CAGR precio · P15 · Supuestos decisivos. Alcance: Bear, Base y Bull; exactamente los resultados de 9.8–9.9.

**1.4. Conclusión preliminar**

### 2. Descripción y modelo de negocio (`business`)

**2.1. Diagrama Sankey del modelo de negocio**

- **Tabla: Flujos del modelo de negocio** (`business_flows`). Columnas mínimas: Origen · Destino · Actividad o flujo monetario · Valor · Unidad · Período · Fuente · Límite. Alcance: Todas las conexiones representadas; distinguir flujos de actividad de ingresos; N/D si no se publica el importe.
- **Gráfica: Diagrama Sankey del modelo de negocio: clientes, productos, segmentos y monetización** (`business_sankey`). Formato: Sankey de izquierda a derecha. Series y contenido: Clientes → productos/servicios → monetización → ingresos. Anchos monetarios solo con desglose verificable; de lo contrario esquema explícitamente no cuantitativo.

**2.2. Historia y evolución de la compañía**

- **Tabla: Hitos corporativos** (`company_milestones`). Columnas mínimas: Fecha · Hito · Tipo · Impacto en el negocio · Fuente. Alcance: Fundación, salida a bolsa, expansiones, adquisiciones y cambios estratégicos materiales.

**2.3. Productos y servicios**

- **Tabla: Productos y servicios** (`products_economics`). Columnas mínimas: Producto o servicio · Segmento · Cliente · Necesidad · Precio y condiciones · Monetización · Ingreso o contribución publicada · Fuente. Alcance: Ofertas materiales; no inventar ingresos por producto cuando no se desglosen.

**2.4. Segmentos de actividad y distribución geográfica**

- **Tabla: Ingresos y resultados por segmento** (`segment_mix`). Columnas mínimas: Ejercicio o trimestre · Segmento · Ingresos · Peso en ventas · Crecimiento · Margen o beneficio segmentario · Fuente. Alcance: Cinco ejercicios y ocho trimestres si existen; conciliación con el consolidado.
- **Tabla: Ingresos por geografía** (`geography_mix`). Columnas mínimas: Ejercicio o trimestre · País o región · Ingresos · Peso en ventas · Crecimiento · Fuente. Alcance: Último desglose oficial y evolución comparable; separar geografía de segmento, sin doble conteo.
- **Gráfica: Distribución de ingresos por segmentos y geografías** (`revenue_mix`). Formato: Barras apiladas o paneles de composición. Series y contenido: Ingresos y peso por segmento y geografía, en paneles separados; serie comparable.

**2.5. Business Model Canvas**

- **Tabla: Canvas documentado** (`canvas_evidence`). Columnas mínimas: Bloque Canvas · Contenido específico de la empresa · Evidencia · Implicación económica. Alcance: Nueve bloques del Canvas.
- **Gráfica: Business Model Canvas — nueve bloques** (`business_canvas`). Formato: Lienzo de nueve bloques. Series y contenido: Socios, actividades, recursos, propuesta, clientes, relaciones, canales, ingresos y costes; hechos y referencias.

**2.6. Canvas — Alianzas y socios clave**

**2.7. Canvas — Segmentos de clientes**

**2.8. Canvas — Propuesta de valor**

**2.9. Canvas — Canales**

**2.10. Canvas — Relaciones con los clientes**

**2.11. Canvas — Fuentes de ingresos**

**2.12. Canvas — Recursos clave**

**2.13. Canvas — Actividades clave**

**2.14. Canvas — Estructura de costes**

**2.15. Misión, visión y valores**

### 3. Análisis externo (`competition`)

Desarrollar las seis dimensiones antes de la matriz. Para cada una explicar con un ejemplo de la empresa qué hecho se observa, a quién afecta, por qué cambia una decisión de compra o de operación, cómo se transmite a ventas, costes, caja o riesgo y qué indicador obligaría a revisar el escenario. Enlazar la fuente y el epígrafe financiero. Diferenciar hechos, mecanismos hipotéticos y decisiones del modelo. Si falta evidencia, concretar el dato ausente y evitar cuantificarlo. La tabla y la figura resumen el análisis desarrollado.

**3.1. PESTEL — entorno político**

**3.2. PESTEL — entorno económico**

**3.3. PESTEL — entorno sociocultural**

**3.4. PESTEL — entorno tecnológico**

**3.5. PESTEL — entorno ecológico**

**3.6. PESTEL — entorno legal**

- **Tabla: Matriz de factores PESTEL** (`pestel_factors`). Columnas mínimas: Dimensión · Hecho o tendencia · Exposición · Impacto potencial · Horizonte · Variable afectada · Fuente. Alcance: Las seis dimensiones; separar hechos, escenarios y juicios.
- **Gráfica: Matriz PESTEL — seis dimensiones y efectos materiales** (`pestel`). Formato: Matriz de seis dimensiones. Series y contenido: Factor, evidencia, exposición y consecuencia económica; sin scores artificiales.

**3.7. Tamaño de mercado: TAM, SAM y SOM**

- **Tabla: Mercado total, accesible y obtenible** (`market_sizing`). Columnas mínimas: Mercado y geografía · Período · TAM · SAM · SOM o cuota actual · Unidad · Método y supuestos · Fuente. Alcance: Separar tamaño observado, estimación y capacidad de captura; SOM no se presupone.

**3.8. Evolución y perspectivas del sector**

- **Tabla: Historia y previsión sectorial** (`industry_history`). Columnas mínimas: Período · Mercado · Tamaño · Crecimiento · Concentración · Observado o estimado · Fuente. Alcance: Serie histórica y proyección sectorial verificable; rangos si procede.

**3.9. Porter — rivalidad entre competidores**

**3.10. Porter — poder de negociación de los clientes**

**3.11. Porter — amenaza de nuevos competidores**

**3.12. Porter — amenaza de productos sustitutivos**

**3.13. Porter — poder de negociación de los proveedores**

- **Tabla: Cinco fuerzas de Porter** (`porter_forces`). Columnas mínimas: Fuerza · Agentes o mecanismo · Evidencia · Intensidad cualitativa · Efecto sobre márgenes o crecimiento · Fuente. Alcance: Cinco fuerzas; justificar intensidad sin asignar puntuación arbitraria.
- **Gráfica: Diagrama de las cinco fuerzas de Porter** (`porter`). Formato: Diagrama de cinco fuerzas. Series y contenido: Rivalidad, clientes, entrantes, sustitutos y proveedores con intensidad cualitativa justificada.

**3.14. Análisis individualizado de competidores**

- **Tabla: Comparativa de competidores** (`peer_comparison`). Columnas mínimas: Empresa o ticker · Mercado y segmento · Productos y canales · Precio comparable · Ingresos · Crecimiento · Margen EBIT · FCF · ROIC · EV y múltiplos · Período · Fuente. Alcance: Emisor y todos los rivales materiales, pares financieros diferenciados de competidores comerciales; comparabilidad explícita.

**3.15. Cuotas de mercado y posicionamiento competitivo**

- **Tabla: Cuotas y posicionamiento** (`market_share`). Columnas mínimas: Empresa · Mercado delimitado · Período · Cuota o posición documentada · Variación · Unidad · Fuente. Alcance: Denominador común; N/D cuando no haya cuota verificable.
- **Gráfica: Cuotas de mercado y comparativa de competidores** (`competitive_position`). Formato: Barras comparativas. Series y contenido: Cuotas en el mismo mercado y período; si faltan, posición documentada no cuantificada.

### 4. Análisis interno (`internal`)

**4.1. Capacidades comerciales**

- **Tabla: Capacidad comercial y economía unitaria** (`commercial_kpis`). Columnas mínimas: Período · Segmento · Clientes o usuarios · Retención o churn · ARPU o ticket · CAC · LTV · Canal · Fuente. Alcance: KPIs publicados o calculables según sector; separar CAC/LTV de proxies.

**4.2. Capacidades técnicas y productivas**

- **Tabla: Capacidades técnicas y productivas** (`productive_capacity`). Columnas mínimas: Activo o proceso · Capacidad · Utilización · Coste unitario · Dependencia o cuello de botella · Período · Fuente. Alcance: Instalaciones, tecnología, escala y calidad materialmente relevantes.

**4.3. Capacidad de innovación e I+D**

- **Tabla: Innovación e I+D** (`innovation_investment`). Columnas mínimas: Período · Gasto I+D · I+D sobre ventas · Proyecto o producto · Hito · Resultado o monetización · Fuente. Alcance: Serie anual y proyectos materiales; no confundir anuncios con ejecución.

**4.4. Recursos humanos y organizativos**

- **Tabla: Recursos humanos y organizativos** (`human_capital`). Columnas mínimas: Período · Plantilla · Función o geografía · Rotación publicada · Productividad · Dependencia crítica · Fuente. Alcance: Datos disponibles y riesgos de organización; métricas sectoriales equivalentes.

**4.5. Ventajas competitivas (MOAT)**

- **Tabla: MOAT: evidencia, resistencia y comparación** (`moat_evidence`). Columnas mínimas: Mecanismo de ventaja · Evidencia y KPI · Emisor · Competidor de referencia · Diferencial observable · Durabilidad y erosión · Prueba de invalidación · Fuente. Alcance: Marca, costes, escala, intangibles, red, costes de cambio, barreras regulatorias y distribución según aplicabilidad. Separar ausencia de evidencia de ausencia de moat.
- **Gráfica: Mapa comparativo de ventajas competitivas (MOAT)** (`moat_map`). Formato: Matriz cualitativa comparada. Series y contenido: Mecanismos de moat del emisor y competidores con evidencia, límites y señales de erosión; sin ratings inventados.

**4.6. Escalabilidad y poder de fijación de precios**

- **Tabla: Escala y poder de fijación de precios** (`pricing_power`). Columnas mínimas: Período · Producto o segmento · Precio o mix · Volumen · Margen o coste unitario · Retención · Evidencia de elasticidad · Fuente. Alcance: Comparaciones homogéneas; no inferir causalidad de una sola correlación.

**4.7. Análisis VRIO**

- **Tabla: Recursos y capacidades VRIO** (`vrio_resources`). Columnas mínimas: Recurso · Valioso · Raro · Difícil de imitar · Organización para explotarlo · Conclusión · Evidencia. Alcance: Una fila por recurso material, juicio cualitativo sustentado.
- **Gráfica: Matriz VRIO de recursos y capacidades** (`vrio`). Formato: Matriz cualitativa. Series y contenido: Recursos frente a V/R/I/O con conclusión y evidencia.

### 5. Análisis económico-financiero (`financial`)

**5.1. Diagrama Sankey de la cuenta de resultados**

- **Tabla: Conciliación de la cuenta de resultados** (`income_bridge`). Columnas mínimas: Partida · Importe · Signo · Porcentaje de ingresos · Período · Moneda · Fuente. Alcance: Último ejercicio y/o TTM homogéneo; cada flujo del Sankey conciliado con estados oficiales.
- **Gráfica: Diagrama Sankey de la cuenta de resultados** (`income_sankey`). Formato: Sankey financiero. Series y contenido: Ingresos → coste de ventas → beneficio bruto → gastos operativos → EBIT → resultado financiero e impuestos → beneficio neto; mismo período, signos y conciliación.

**5.2. Evolución histórica de ingresos y beneficios**

- **Tabla: Cuenta de resultados histórica** (`income_history`). Columnas mínimas: Período · Ingresos · Crecimiento interanual · Coste de ventas · Beneficio bruto · EBITDA · D&A · EBIT · Resultado financiero · Impuestos · Beneficio neto · Fuente. Alcance: Cinco a diez ejercicios según disponibilidad y ocho trimestres; reportado frente a ajustado separado.
- **Gráfica: Evolución de ingresos y crecimiento interanual** (`revenue_growth`). Formato: Barras y línea en paneles. Series y contenido: Ventas nominales y crecimiento interanual, cinco a diez ejercicios y últimos trimestres disponibles.

**5.3. Estructura de costes y márgenes**

- **Tabla: Costes y márgenes históricos** (`margin_cost_history`). Columnas mínimas: Período · Margen bruto · Margen EBITDA · Margen EBIT · Margen neto · I+D · Ventas y marketing · G&A · Otros costes · Fuente. Alcance: Costes absolutos y sobre ventas; explicar variaciones y reclasificaciones.
- **Gráfica: Evolución de beneficios y márgenes bruto, EBITDA, EBIT y neto** (`profit_margins`). Formato: Líneas y barras. Series y contenido: Beneficios absolutos y márgenes bruto, EBITDA, EBIT y neto; evitar doble eje confuso.

**5.4. Generación de flujo de caja libre**

- **Tabla: Flujos de caja y conciliación FCF** (`cash_flow_history`). Columnas mínimas: Período · CFO · CapEx total · CapEx mantenimiento · CapEx crecimiento · FCF de caja · FCF normalizado · FCFF · SBC · Ajustes · Fuente. Alcance: Separar definiciones y conciliarlas; no estimar mantenimiento como hecho.
- **Gráfica: Flujo operativo, CapEx, FCF de caja y FCF normalizado** (`cash_conversion`). Formato: Barras agrupadas y puente. Series y contenido: CFO, CapEx total/mantenimiento/crecimiento, FCF de caja, FCF normalizado y FCFF.

**5.5. Balance y endeudamiento**

- **Tabla: Balance y endeudamiento histórico** (`balance_history`). Columnas mínimas: Período · Activos · Caja e inversiones líquidas · Deuda financiera · Arrendamientos · Deuda neta · Patrimonio · Deuda neta sobre EBITDA · Fuente. Alcance: Último balance y serie histórica; definición de deuda coherente con EV.
- **Tabla: Calendario de deuda y compromisos** (`debt_schedule`). Columnas mínimas: Instrumento · Principal · Moneda · Tipo de interés · Vencimiento · Garantías o covenants · Conversión o dilución · Fuente. Alcance: Todos los vencimientos y obligaciones materiales; liquidez y límites de refinanciación.
- **Gráfica: Caja, deuda neta, deuda neta/EBITDA y vencimientos** (`leverage`). Formato: Barras y líneas en paneles. Series y contenido: Caja, deuda, deuda neta, deuda neta/EBITDA y vencimientos por año.

**5.6. ROIC y tasa de reinversión**

- **Tabla: Rentabilidad del capital y reinversión** (`roic_history`). Columnas mínimas: Período · NOPAT · Capital invertido medio · ROIC · Reinversión · Tasa de reinversión · ROIC incremental · Definición y ajustes · Fuente. Alcance: Series homogéneas; distinguir ROIC histórico de retorno incremental supuesto.
- **Gráfica: ROIC y tasa de reinversión** (`roic_reinvestment`). Formato: Líneas en paneles. Series y contenido: ROIC, tasa de reinversión y ROIC incremental cuando sea calculable.

**5.7. Capital circulante**

- **Tabla: Capital circulante y conversión** (`working_capital`). Columnas mínimas: Período · Clientes · Inventarios · Proveedores · Otros saldos operativos · Capital circulante · Variación · DSO · DIO · DPO · Fuente. Alcance: Separar efectivo operativo de pasivos financieros; métricas equivalentes por sector.

**5.8. Dilución y evolución del beneficio por acción**

- **Tabla: Acciones, BPA y FCF por acción** (`per_share_history`). Columnas mínimas: Período · Acciones básicas · Acciones diluidas · Acciones al cierre · SBC · Emisiones · Recompras · BPA diluido · FCF por acción · Fuente. Alcance: Conciliar acciones de fin de período con medias ponderadas; splits y derechos de conversión.
- **Gráfica: Evolución del BPA y FCF por acción** (`per_share`). Formato: Líneas. Series y contenido: BPA diluido y FCF por acción, histórico comparable y ajustado por splits.
- **Gráfica: Evolución de acciones diluidas, SBC y recompras** (`dilution`). Formato: Barras y línea. Series y contenido: SBC, emisiones, recompras y evolución del número de acciones, en paneles separados.

**5.9. Banderas rojas contables**

- **Tabla: Banderas rojas contables** (`accounting_flags`). Columnas mínimas: Hallazgo · Período · Importe o métrica · Conciliación · Materialidad · Explicación alternativa · Fuente · Estado. Alcance: Devengos, ajustes no GAAP, SBC, partes relacionadas, auditor, capitalización y demás señales materiales.

### 6. Equipo directivo y gobierno corporativo (`management`)

**6.1. Análisis individual de los principales directivos**

- **Tabla: Equipo directivo de la empresa** (`management_individual`). Columnas mínimas: Directivo · Cargo · Fecha de nombramiento · Antigüedad · Trayectoria y empresas anteriores · Experiencia sectorial · Responsabilidades · Hitos y resultados verificables · Riesgos o incidencias acreditadas · Fuente y fecha. Alcance: Una fila por CEO, CFO, COO, CTO y restantes cargos materiales; fundador, presidente o consejeros clave cuando proceda.

**6.2. Comparación de equipos directivos con competidores**

- **Tabla: Comparación de equipos directivos de competidores** (`management_peers`). Columnas mínimas: Empresa · Directivo · Cargo equivalente · Fecha de nombramiento y antigüedad · Experiencia sectorial y trayectoria · Resultados durante su mandato · Incentivos y propiedad divulgados · Fortalezas y riesgos comparables · Fuente y fecha. Alcance: Emisor y todos los competidores materiales de 3.14; una fila por directivo/función equivalente. Distinguir N/D y cargos no equivalentes; no inventar retribución privada ni ratings.

**6.3. Trayectoria profesional y reputación**

- **Tabla: Trayectoria y ejecución directiva** (`executive_track_record`). Columnas mínimas: Directivo · Empresa o mandato · Período · Decisión o hito · Resultado verificable · Contexto y atribución · Fuente. Alcance: Logros, fallos y cambios de rol materiales; no atribuir resultados de empresa sin evidencia.

**6.4. Remuneración e incentivos**

- **Tabla: Remuneración e incentivos** (`executive_pay`). Columnas mínimas: Empresa · Directivo · Ejercicio · Salario · Bonus · Equity y opciones · Retribución total · KPIs y condiciones · Vesting · Fuente. Alcance: Emisor y pares cuando se divulgue; misma moneda y convención o señalar diferencias.

**6.5. Skin in the game y estructura accionarial**

- **Tabla: Propiedad, voto y gobierno** (`ownership_governance`). Columnas mínimas: Titular · Cargo o tipo de accionista · Acciones económicas · Porcentaje económico · Derechos de voto · Opciones o instrumentos · Fecha · Fuente. Alcance: Insiders, titulares relevantes y clases de acción; distinguir beneficiario y poder de voto.

**6.6. Cumplimiento histórico de objetivos y guidance**

- **Tabla: Guidance frente a ejecución** (`guidance_record`). Columnas mínimas: Fecha del anuncio · Ejercicio objetivo · Métrica · Guía inicial · Revisiones · Resultado · Desviación · Fuente. Alcance: Al menos cinco ejercicios cuando haya guidance; mismo denominador GAAP/no GAAP.
- **Gráfica: Guidance de la dirección frente a resultados realizados** (`guidance_actual`). Formato: Barras comparativas o puntos con rangos. Series y contenido: Guía inicial/revisada frente a resultado, por ejercicio y métrica.

**6.7. Política de asignación de capital**

- **Tabla: Asignación de capital** (`capital_allocation`). Columnas mínimas: Período · FCF de caja · CapEx crecimiento · Adquisiciones · Recompras netas · Dividendos · Amortización de deuda · Financiación o emisión · Variación de caja · Fuente. Alcance: Cinco ejercicios y últimos trimestres; conciliación de fuentes y usos sin doble contar.
- **Tabla: Adquisiciones e inversiones materiales** (`acquisition_returns`). Columnas mínimas: Operación · Fecha · Capital comprometido · Objetivo declarado · Retorno o resultado observado · Deterioro o desviación · Fuente. Alcance: Operaciones materiales, compromisos pendientes y seguimiento de retorno cuando se divulgue.
- **Gráfica: Asignación de capital: reinversión, adquisiciones, recompras, deuda y dividendos** (`capital_allocation`). Formato: Barras apiladas o puente. Series y contenido: Fuentes y usos de capital, CapEx expansión, M&A, recompras, deuda y dividendos, sin doble conteo.

### 7. Síntesis y análisis estratégico (`strategy`)

**7.1. Debilidades**

**7.2. Amenazas**

**7.3. Fortalezas**

**7.4. Oportunidades**

**7.5. Matriz DAFO**

- **Tabla: DAFO: síntesis documentada** (`swot_evidence`). Columnas mínimas: Cuadrante · Factor · Evidencia · Impacto · Variable financiera · Fuente. Alcance: Los cuatro cuadrantes, factores concretos y trazables.
- **Gráfica: Matriz gráfica DAFO — cuatro cuadrantes** (`swot`). Formato: Matriz 2 × 2. Series y contenido: Debilidades, amenazas, fortalezas y oportunidades; factores priorizados y referencias.

**7.6. Matriz CAME — corregir, afrontar, mantener y explotar**

- **Tabla: CAME: acciones estratégicas** (`came_actions`). Columnas mínimas: Categoría CAME · Factor DAFO · Acción · Dirección o propuesta del analista · Estado · KPI · Impacto · Fuente. Alcance: Corregir, afrontar, mantener y explotar; distinguir acciones reales de recomendaciones analíticas.
- **Gráfica: Matriz CAME — respuestas estratégicas** (`came`). Formato: Matriz 2 × 2. Series y contenido: Corregir, afrontar, mantener, explotar; separar acciones observadas y propuestas.

**7.7. Estrategia empresarial y objetivos**

**7.8. Evaluación crítica de la estrategia de la dirección**

- **Tabla: Estrategia y objetivos frente a ejecución** (`strategic_execution`). Columnas mínimas: Objetivo · Fecha y horizonte · KPI objetivo · Ejecución observada · Desviación · Implicación · Fuente. Alcance: Objetivos materiales publicados y análisis crítico.

### 8. Hipótesis, crecimiento y catalizadores (`drivers`)

**8.1. Motores de crecimiento**

- **Tabla: Motores de crecimiento** (`growth_drivers`). Columnas mínimas: Driver · Segmento · Mecanismo · Base observada · Hipótesis · Capital requerido · Riesgo · Fuente. Alcance: Motores actuales y futuros, sin doble contar ingresos.

**8.2. Crecimiento orgánico e inorgánico**

- **Tabla: Puente de crecimiento orgánico e inorgánico** (`growth_bridge`). Columnas mínimas: Período · Crecimiento reportado · Volumen · Precio y mix · Adquisiciones · Divisas · Residual · Fuente. Alcance: Conciliar con ventas reportadas; N/D si no hay descomposición.

**8.3. Nuevas oportunidades de negocio**

**8.4. Opcionalidades futuras**

- **Tabla: Opcionalidades y nuevos negocios** (`optionality`). Columnas mínimas: Oportunidad · Evidencia · TAM accesible · Hitos · Inversión requerida · Escenario que la incorpora · Límite · Fuente. Alcance: Separar opciones no incorporadas de flujos ya proyectados.

**8.5. Catalizadores e indicadores de seguimiento**

- **Tabla: KPIs, catalizadores e hitos** (`operating_kpi_watch`). Columnas mínimas: KPI o evento · Último dato · Período · Objetivo o umbral · Próxima fecha · Escenario afectado · Fuente. Alcance: Seguimiento verificable y condiciones de cambio de tesis.
- **Gráfica: Evolución de los principales indicadores operativos del negocio** (`operating_kpis`). Formato: Series temporales por KPI. Series y contenido: Clientes, retención, ARPU, volumen, ARR, backlog u otros indicadores sectoriales publicados.

### 9. Proyecciones financieras y valoración (`valuation`)

**9.1. Hipótesis de partida**

- **Tabla: Hipótesis del modelo por escenario** (`valuation_inputs`). Columnas mínimas: Escenario · Ejercicio · Variable · Hipótesis · Unidad · Dato ancla · Justificación · Rango o sensibilidad · Fuente. Alcance: Bear, Base y Bull año a año; distinguir estimación propia, consenso y dato.

**9.2. Proyecciones financieras a cinco años**

- **Tabla: Cuenta de resultados proyectada** (`projected_income`). Columnas mínimas: Escenario · Ejercicio · Ingresos · Crecimiento · Beneficio bruto · EBITDA · D&A · EBIT · Intereses · Impuestos · Beneficio neto · BPA. Alcance: Cinco ejercicios por escenario, conectados al último dato observado.
- **Tabla: Flujo de caja y balance proyectados** (`projected_cash_balance`). Columnas mínimas: Escenario · Ejercicio · CFO · CapEx mantenimiento · CapEx crecimiento · Variación circulante · FCF · Caja · Deuda · Acciones diluidas. Alcance: Cinco ejercicios por escenario; conciliación de FCF y financiación.
- **Gráfica: Proyección de ingresos, márgenes y FCF por escenario a cinco años** (`scenario_fundamentals`). Formato: Líneas por escenario. Series y contenido: Ingresos, margen EBIT y FCF, un panel por magnitud; observar frontera histórico/proyección.

**9.3. Necesidades de inversión y financiación**

- **Tabla: Inversión, financiación y dilución** (`financing_projection`). Columnas mínimas: Escenario · Período · Caja inicial · Flujo disponible · Inversión · Vencimientos · Deuda nueva · Emisión · Recompras · Caja final · Acciones finales. Alcance: Anual o mensual cuando el riesgo de liquidez lo exija; comprobar capacidad de financiación.

**9.4. Análisis histórico de múltiplos**

- **Tabla: Múltiplos históricos, actuales y pares** (`multiples_history`). Columnas mínimas: Empresa · Fecha o ejercicio · Precio · Capitalización · EV · BPA · EBITDA · EBIT · FCF pertinente · PER · EV/EBITDA · EV/EBIT · EV/FCF · Fuente. Alcance: Cinco a diez ejercicios y múltiplo actual; períodos homogéneos, denominadores negativos N/M, comparables sectoriales.
- **Gráfica: Múltiplos históricos, actuales y comparables** (`historical_multiples`). Formato: Líneas y barras comparativas. Series y contenido: Múltiplos históricos, actuales y pares, con denominadores coherentes.

- **Tabla: Serie histórica reproducible de ventas, precio y múltiplos** (`sales_market_history`). Columnas mínimas: Período fiscal · Fecha de publicación · Fecha de mercado · Ventas LTM · Precio ajustado por splits · Acciones compatibles · Capitalización · EV · P/S LTM · EV/ventas LTM · Ventas indexadas · Precio indexado · Fuente y ajuste. Alcance: Mismos puntos y moneda de los dos gráficos; registrar componentes EV, precio sin ajuste y base común en el registro numérico; N/D y motivo, sin datos futuros.
- **Gráfica: Ventas LTM frente a cotización indexada** (`sales_price_indexed`). Formato: Barras de ventas y línea de precio, eje porcentual común. Series y contenido: Cinco años, frecuencia trimestral, base 0 % común; cierres ajustados por splits, sin dividendos. Datos conocidos a cada fecha, fechas de publicación y de mercado; no unir datos futuros ni rellenar huecos.
- **Gráfica: Ventas LTM frente a múltiplos de valoración** (`sales_multiple_overlay`). Formato: Barras de ventas LTM absolutas y líneas de múltiplos en doble eje rotulado. Series y contenido: Cinco años, mismo calendario; EV/ventas LTM como referencia industrial y P/S como contraste cuando sea calculable; alternativa sectorial justificada. Compresión/expansión, rango histórico, puente a valoración; sin retorno automático al múltiplo medio.

**Extensión de caja y decisión de salida · 2026-12-13.2**

- **Gráfica · Ventas LTM y EV sobre las dos medidas de caja** (`sales_cash_ltm`). Doble eje trimestral. Barras de ventas y líneas de EV/FCF normalizado continua y convencional discontinua. Mostrar por separado el corte de valoración.
- **Gráfica · Caja LTM y sus múltiplos** (`cash_multiple_ltm`). Barras agrupadas y líneas en doble eje. FCF normalizado y CFO menos CapEx total con sus respectivos múltiplos. Mismos cierres y leyenda que el gráfico de ventas.
- **Gráfica · Divergencia de ventas, caja y precio** (`cash_price_divergence`). Tres series en porcentaje. Base común de 0 % con FCF normalizado inicial positivo. Identificar fecha y recorte o separar serie sin base válida.
- **Tabla · Caja y múltiplos después de resultados** (`cash_market_history`). Periodo · Publicación · Cierre · Precio · Ventas · EV · FCF norm. · FCF conv. · EV / N · EV / C. Enlazar a CFO, CapEx, componentes del flujo, impuestos, ajustes, FCFF económico, acciones, deuda, caja, cotizaciones y fuentes.
- **Tabla · Sensibilidad estática del múltiplo de salida** (`cash_exit_sensitivity`). Referencia · EV / FCF · Precio USD · CAGR · Entrada 15 %. Elegido, actual, mediana, media, pares y actual ±20 %. Documentar cada N/M o N/D y el puente de derechos.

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

**9.5. Valoración por múltiplos**

- **Tabla: Puente al accionista y valoración por múltiplos** (`multiple_valuation`). Columnas mínimas: Escenario · Métrica terminal · Múltiplo terminal · EV · Caja y deuda · Otros derechos · Equity · Acciones diluidas · Precio por acción · Justificación. Alcance: Tres escenarios; cálculo completo y múltiplo sustentado.

**9.6. Descuento de flujos de caja (DCF)**

- **Tabla: Descuento de flujos de caja** (`dcf_valuation`). Columnas mínimas: Escenario · Ejercicio · FCFF o FCFE · Tasa de descuento · Factor descuento · Valor presente · Valor terminal · EV o equity · Precio por acción. Alcance: WACC o coste del equity, crecimiento terminal, reinversión y fecha de valoración explícitos.

**9.7. Escenarios Bear, Base y Bull**

- **Tabla: Contraste económico de escenarios** (`scenario_comparison`). Columnas mínimas: Escenario · Crecimiento · Margen · Reinversión · Financiación · Múltiplo · Supuestos diferenciadores · Condiciones de invalidación. Alcance: Bear, Base y Bull; estrés separado cuando corresponda; sin probabilidades inventadas.

**9.8. Precios objetivos y CAGR**

- **Tabla: Objetivos y CAGR** (`price_cagr`). Columnas mínimas: Escenario · Precio de referencia · Fecha de referencia · Precio objetivo · Fecha objetivo · Años efectivos · CAGR precio · Retorno total si procede. Alcance: Tres escenarios; dividendos, divisa e impuestos tratados explícitamente.
- **Gráfica: Precios objetivo y CAGR de los escenarios bajista, central y alcista** (`scenario_targets`). Formato: Barras horizontales. Series y contenido: Precios objetivo Bear/Base/Bull, referencia y CAGR; sin mezclar escalas.
- **Gráfica: Trayectorias ilustrativas del precio por escenario** (`scenario_paths`). Formato: Trayectorias ilustrativas. Series y contenido: Interpolación geométrica entre referencia y objetivos; no predicciones intermedias.
- **Gráfica: Rentabilidad acumulada por escenario** (`scenario_total_return`). Formato: Barras divergentes. Series y contenido: Retorno acumulado por escenario y horizonte; distinguir precio y total return.

**9.9. Margen de seguridad y precios de entrada**

- **Tabla: Precios de entrada y margen de seguridad** (`entry_thresholds`). Columnas mínimas: Escenario · Objetivo · P10 · P12 · P15 · P20 · Precio de referencia · Margen de seguridad · Fórmula. Alcance: Retornos anuales requeridos; comparar precios de la misma fecha y moneda.
- **Gráfica: Precio de referencia frente al precio de entrada para obtener un 15 % anual** (`entry_price`). Formato: Barras o umbrales. Series y contenido: Precio de referencia frente a P15 y, si procede, P10/P12/P20.

**9.10. Análisis de sensibilidad**

- **Tabla: Sensibilidades de valoración** (`sensitivity_grid`). Columnas mínimas: Escenario · Variable A · Variable B · Rango A · Rango B · Precio o CAGR resultante · Supuestos fijos. Alcance: Matriz de múltiplo/métrica terminal; WACC/g para DCF y variables operativas o financiación materiales.
- **Gráfica: Sensibilidad de la valoración a las hipótesis y al múltiplo de salida** (`valuation_sensitivity`). Formato: Mapa de calor y tornado. Series y contenido: Precio o CAGR en rejilla de múltiplo y métrica; DCF WACC/g y variables materiales.

**9.10.1. Éxito extraordinario**

Epígrafe obligatorio dentro de 9.10, antes de 9.11, en tesis nuevas y revisiones. Incluirlo en el índice y el cuerpo de la web, en el mismo lugar del PDF y en el resumen y las fórmulas del Google Sheets oficial. La tabla debe enlazar a la sección de la propia tesis. Se mantienen los trece capítulos y los 99 epígrafes principales. Explicar la diferencia frente a Bull y, cuando exista, frente al plan de dirección. Identificar un mecanismo observable, umbrales, plazos, evidencias en ambos sentidos y condiciones de invalidación. Separar cuánto aporta la operación y cuánto el múltiplo. Mostrar la inversión exigida, la capacidad de financiarla y el efecto por acción tras deuda y dilución.

Si la sensibilidad es defendible y se ha validado, publicar el precio con su moneda, el CAGR por fechas de 9.8 y la nota de supuestos. El cálculo usa el precio sin redondear y el mismo plazo efectivo. No asignar probabilidad ni incluir la sensibilidad en la Base, la entrada al 15 % o el retorno esperado. Si faltan datos o validación, indicar el estado, el motivo y qué permitiría reabrir el caso. Las salidas numéricas quedan sin valor. Comprobar la concordancia entre web, PDF, hoja nativa, tabla de seguimiento y CSV.

**9.11. Alfa histórico y rentabilidad relativa**

- **Tabla: Rentabilidad relativa, alfa y riesgo** (`alpha_history`). Columnas mínimas: Ventana y frecuencia · Índice de referencia · Moneda · Observaciones · Rentabilidad total anualizada acción · Rentabilidad total anualizada índice · Exceso anualizado · Beta · Alfa Jensen anualizado · R² · Intervalo de confianza del alfa · Fuente. Alcance: Ventana objetivo cinco años, retornos mensuales coincidentes, dividendos y splits; índice principal de mercado y contraste sectorial; mínimo 36 meses para regresión, tasa libre de riesgo compatible; no confundir exceso con alfa.
- **Gráfica: Rentabilidad total histórica frente al benchmark** (`relative_total_return`). Formato: Líneas de rentabilidad total indexada. Series y contenido: Acción e índice de mercado y sectorial cuando haya datos, base 100 en fecha común, misma moneda y dividendos.
- **Gráfica: Evolución histórica del alfa y la beta** (`rolling_alpha_beta`). Formato: Líneas en paneles. Series y contenido: Alfa de Jensen anualizado y beta móvil sobre 36 meses si hay historia suficiente; mostrar período, incertidumbre y tasa libre de riesgo.

**9.12. Fuentes de alfa potencial**

- **Tabla: Fuentes de alfa potencial** (`alpha_thesis`). Columnas mínimas: Expectativa del mercado y evidencia · Hipótesis propia · Diferencia · Mecanismo de reconocimiento · Efecto en flujo o múltiplo · Catalizador · Riesgo e invalidación · Fuente. Alcance: Identificar la visión diferencial verificable; no prometer alfa ni atribuir probabilidad; retorno futuro relativo solo si se modela benchmark comparable.

### 10. Cálculos y trazabilidad numérica (`calculations`)

**10.1. Datos de partida y fuentes**

- **Tabla: Registro numérico de datos e hipótesis** (`input_registry`). Columnas mínimas: ID · Variable · Valor · Unidad · Período · Tipo de dato · Fuente y localizador · Limitación. Alcance: Todas las magnitudes económicas materiales, sin números huérfanos.

**10.2. Fórmulas utilizadas**

- **Tabla: Registro de fórmulas** (`formula_registry`). Columnas mínimas: ID · Resultado · Fórmula · Operandos con ID · Convención · Unidad · Resultado reproducido. Alcance: Fórmulas de históricos, proyecciones, valoración y alfa.

**10.3. Justificación de hipótesis**

- **Tabla: Justificación de hipótesis** (`assumption_register`). Columnas mínimas: ID · Hipótesis · Ancla · Evidencia favorable · Evidencia contraria · Sensibilidad · Juicio. Alcance: Cada hipótesis material.

**10.4. Desarrollo reproducible de los cálculos**

- **Tabla: Conciliación de cálculos y modelo** (`calculation_reconciliation`). Columnas mínimas: ID · Resultado publicado · Resultado reproducido · Diferencia · Tolerancia · Ruta del modelo · Estado. Alcance: Incluir resultados intermedios y control de todos los outputs.

### 11. Riesgos e invalidación de la tesis (`risks`)

**11.1. Riesgos estructurales y coyunturales**

- **Tabla: Matriz de riesgos** (`risk_register`). Columnas mínimas: Riesgo · Origen · Impacto · Horizonte · Probabilidad cualitativa justificada · Escenario o variable · Mitigación · Fuente. Alcance: Riesgos específicos y materiales; no inventar probabilidades.

**11.2. Tesis bajista y argumentos contrarios**

- **Tabla: Argumentos contrarios a la tesis** (`contrarian_case`). Columnas mínimas: Afirmación · Evidencia contraria · Mecanismo · Implicación · Respuesta o reserva · Fuente. Alcance: Principal caso contrario y escenarios de deterioro.

**11.3. Indicadores de alerta**

**11.4. Condiciones de invalidación**

- **Tabla: Condiciones de invalidación** (`invalidation_rules`). Columnas mínimas: Hipótesis · Indicador · Umbral o condición verificable · Fuente · Acción analítica · Puerta afectada. Alcance: Distinguir alerta, revisión e invalidación.

### 12. Fuentes y seguimiento documental (`monitoring`)

**12.1. Informes oficiales**

- **Tabla: Índice documental y de fuentes** (`document_index`). Columnas mínimas: ID · Documento o fuente · Tipo · Ejercicio o fecha · Localizador · Estado de revisión · Enlace. Alcance: Incluir informes, llamadas, presentaciones y estudios sectoriales; conciliar corpus.

**12.2. Conferencias de resultados**

**12.3. Presentaciones a inversores**

**12.4. Fuentes sectoriales**

**12.5. Calendario de próximos acontecimientos**

- **Tabla: Calendario de seguimiento** (`event_calendar`). Columnas mínimas: Fecha · Evento · Confirmado o estimado · KPI o documento esperado · Implicación · Fuente. Alcance: Resultados, vencimientos, decisiones regulatorias y otros hitos.

### 13. Conclusión de inversión (`conclusion`)

**13.1. Evaluación de la calidad del negocio**

**13.2. Evaluación de la oportunidad bursátil**

**13.3. Conclusión definitiva**

**13.4. Historial de actualizaciones**

- **Tabla: Historial de actualizaciones** (`revision_history`). Columnas mínimas: Fecha · Cambio material · Evidencia o motivo · Efecto en supuestos o conclusión. Alcance: Únicamente al final; no reproducir informes anteriores.

### Contrato de migración y revisión

Cada tesis que se migre declara la versión vigente de `THESIS_FRAMEWORK` en `framework_version`. En esta revisión es 2026-12-14.2. Las ediciones históricas conservan su propia versión. El mapa `section_layout` identifica los doce capítulos posteriores al resumen, en el orden fijo, mediante anclas exactas y únicas del texto. Los subepígrafes se escriben como líneas `### Título exacto` dentro de su capítulo; subniveles adicionales pueden documentarse sin alterar el índice obligatorio. Los PDF migrados usan el mismo render que la web.

G05 requiere `framework_coverage` con versión, capítulos, subepígrafes, `tables` y `charts`. Cada entrega obligatoria registra ID, capítulo (`section`), subepígrafe exacto (`subsection`), estado, localizador web y PDF y referencias a los datos (`source_refs`); cada tabla añade `columns` con todas las columnas mínimas. Una entrega adicional puede registrarse con ID distinto y ubicación, fuentes y localizadores. Una excepción requiere autorización explícita del propietario y evidencia. El control automático comprueba el contrato declarado y el índice del texto; el revisor verifica que cada entrega realmente exista en el lugar indicado en ambos formatos, con los datos, columnas, figuras y reconciliaciones exigidos. El registro no sustituye la comprobación de contenido.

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

Usar los SVG originales dorado/azul marino de HIMS como referencia de estilo y mantener una paleta semántica homogénea: ventas doradas, cotización azul marino, series de caja o clientes diferenciadas, líneas secundarias discontinuas, ejes y unidades explícitos, fechas comunes, N/M sin unir huecos. No modificar datos ni escalas por razones decorativas. Las tablas de síntesis no sustituyen los registros ni cambian el mínimo de familias del marco.

La primera aplicación de este orden es una capa editorial web de HIMS 9.4.5, sin cambiar su motor, precio, actas ni Google Sheets. La síntesis se deriva de las cifras vigentes, no recibe una nueva aprobación independiente por este cambio de presentación. El PDF privado de 214 páginas conserva la maquetación revisada; identificar esta diferencia y llevar el orden a las nuevas entregas web/PDF cuando corresponda su revisión y regeneración autorizada. Las otras tesis conservan resultados y documentos.

## Correspondencia bidireccional entre puertas y epígrafes

Mapa operativo de responsabilidades (47 pasos, 99 epígrafes y siete subdivisiones de 9.4, sin añadir capítulos). Cada epígrafe tiene un único paso de creación. Los pasos de complemento completan o actualizan su contenido; los de evidencia suministran datos o fuentes; los de revisión comprueban o refutan, no crean por defecto. Cuando un mismo paso tiene varias funciones sobre un epígrafe se registra la más directa en el orden creación, complemento, evidencia y revisión. Las revisiones globales incluyen los 99 epígrafes y las siete subdivisiones. Esta asignación no modifica los criterios de ratificación ni acredita el progreso de ningún emisor. En cada investigación se documentan el contenido y la evidencia en el epígrafe correspondiente y se conserva la distinción entre avance de redacción y aprobación de puertas.

La fuente de la correspondencia es `METHOD_EPIGRAPH_PLAN` en `src/site.mjs`; las dos vistas de Metodología y las tablas de referencia se derivan de ella. Los enlaces de la web permiten saltar del paso al epígrafe y viceversa. No se asigna una segunda creación por una revisión o por una actualización.

Vista por epígrafe. Véase la vista por paso en `THESIS_RESEARCH_PROTOCOL.md`. Las subdivisiones 9.4.1–9.4.7 no incrementan el recuento oficial de 99.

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
| 3.7 · Tamaño de mercado: TAM, SAM y SOM | G02.02 | — | — | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 3.8 · Evolución y perspectivas del sector | G02.02 | — | — | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 3.9 · Porter — rivalidad entre competidores | G02.02 | G02.03 | — | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 3.10 · Porter — poder de negociación de los clientes | G02.02 | G02.03 | — | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 3.11 · Porter — amenaza de nuevos competidores | G02.02 | G02.03 | — | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 3.12 · Porter — amenaza de productos sustitutivos | G02.02 | G02.03 | — | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 3.13 · Porter — poder de negociación de los proveedores | G02.02 | G02.03 | — | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 3.14 · Análisis individualizado de competidores | G02.03 | G03.05 | G02.02 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 3.15 · Cuotas de mercado y posicionamiento competitivo | G02.03 | — | G02.02 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 4.1 · Capacidades comerciales | G02.04 | — | G01.03, G02.01 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 4.2 · Capacidades técnicas y productivas | G02.04 | — | G01.03, G01.06, G02.01 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 4.3 · Capacidad de innovación e I+D | G02.04 | — | G01.03, G01.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 4.4 · Recursos humanos y organizativos | G02.04 | G02.06 | G01.03, G01.09 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 4.5 · Ventajas competitivas (MOAT) | G02.04 | — | G02.02, G02.03 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 4.6 · Escalabilidad y poder de fijación de precios | G02.04 | G02.05 | G02.01, G02.03 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 4.7 · Análisis VRIO | G02.04 | — | — | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 5.1 · Diagrama Sankey de la cuenta de resultados | G02.05 | — | G01.03, G01.04 | G02.09, G03.10, G04.01, G04.02, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 5.2 · Evolución histórica de ingresos y beneficios | G02.05 | — | G01.03, G01.04, G01.05 | G02.09, G03.10, G04.01, G04.02, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 5.3 · Estructura de costes y márgenes | G02.05 | — | G01.03, G01.04, G01.05 | G02.09, G03.10, G04.01, G04.02, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 5.4 · Generación de flujo de caja libre | G02.05 | G03.03 | G01.03, G01.04, G01.05 | G02.09, G03.10, G04.01, G04.02, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 5.5 · Balance y endeudamiento | G02.05 | G03.04 | G01.03, G01.04, G01.10 | G02.09, G03.10, G04.01, G04.02, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 5.6 · ROIC y tasa de reinversión | G02.05 | G02.07, G03.03 | G01.03, G01.04 | G02.09, G03.10, G04.01, G04.02, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 5.7 · Capital circulante | G02.05 | G03.03 | G01.03, G01.04 | G02.09, G03.10, G04.01, G04.02, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 5.8 · Dilución y evolución del beneficio por acción | G02.05 | G03.04 | G01.03, G01.04, G01.10 | G02.09, G03.10, G04.01, G04.02, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 5.9 · Banderas rojas contables | G02.05 | — | G01.03, G01.04 | G02.09, G03.10, G04.01, G04.02, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.1 · Análisis individual de los principales directivos | G02.06 | — | G01.09 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.2 · Comparación de equipos directivos con competidores | G02.03 | G02.06 | — | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.3 · Trayectoria profesional y reputación | G02.06 | — | G01.09 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.4 · Remuneración e incentivos | G02.06 | — | G01.09 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.5 · Skin in the game y estructura accionarial | G02.06 | — | G01.09 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.6 · Cumplimiento histórico de objetivos y guidance | G02.07 | — | G01.03, G01.04, G01.05, G01.06, G01.07, G01.08, G02.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 6.7 · Política de asignación de capital | G02.07 | — | G01.10, G01.11, G02.05, G02.06 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 7.1 · Debilidades | G02.08 | — | G02.04 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 7.2 · Amenazas | G02.08 | — | G02.02, G02.03 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 7.3 · Fortalezas | G02.08 | — | G02.04 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 7.4 · Oportunidades | G02.08 | — | G02.02, G02.03 | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 7.5 · Matriz DAFO | G02.08 | — | — | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 7.6 · Matriz CAME — corregir, afrontar, mantener y explotar | G02.08 | — | — | G02.09, G04.01, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 7.7 · Estrategia empresarial y objetivos | G02.07 | G02.08 | G01.06, G01.07, G01.08, G01.11 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 7.8 · Evaluación crítica de la estrategia de la dirección | G02.07 | G02.08 | G01.07, G01.08, G02.06 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 8.1 · Motores de crecimiento | G02.08 | — | G01.06, G02.01, G02.02, G02.04 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 8.2 · Crecimiento orgánico e inorgánico | G02.05 | G02.07, G02.08 | G01.03, G01.06, G01.11, G02.01 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 8.3 · Nuevas oportunidades de negocio | G02.08 | — | G01.06, G01.11, G02.01, G02.02 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 8.4 · Opcionalidades futuras | G02.08 | — | G01.06, G01.11 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 8.5 · Catalizadores e indicadores de seguimiento | G02.08 | — | G01.06, G01.07, G01.08, G01.11 | G02.09, G04.01, G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 9.1 · Hipótesis de partida | G03.01 | G03.02, G03.07 | G01.01, G01.06, G01.07, G01.08, G02.05, G02.07, G02.08 | G03.10, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.2 · Proyecciones financieras a cinco años | G03.02 | G03.03, G03.04, G03.07 | G02.05, G03.01 | G03.10, G04.02, G04.03, G04.04, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.3 · Necesidades de inversión y financiación | G03.04 | G03.07 | G01.10, G01.11, G02.05, G02.07, G03.01, G03.02, G03.03 | G03.10, G04.02, G04.03, G04.04, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.4 · Análisis histórico de múltiplos | G03.05 | — | G01.01, G01.03, G01.04, G01.05, G02.05 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.4.1 · Divergencia entre negocio y cotización | G03.05 | — | G01.04, G01.05 | G03.10, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.4.2 · Evolución histórica de múltiplos | G03.05 | — | G01.04, G01.05 | G03.10, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.4.3 · Justificación económica de la divergencia | G03.05 | — | G01.04, G01.05, G01.10, G02.05, G03.03, G03.04 | G03.10, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.4.4 · Referencias de valoración | G03.05 | — | G01.04, G01.05, G02.03 | G03.10, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.4.5 · Dictamen sobre el gap | G03.05 | G03.06 | — | G03.10, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.4.6 · Selección del múltiplo terminal | G03.06 | G03.07, G03.08 | G03.05 | G03.10, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.4.7 · Sensibilidad y condiciones de invalidación | G03.07 | G03.09, G04.04 | G03.06 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.5 · Valoración por múltiplos | G03.06 | G03.09 | G03.02, G03.03, G03.04, G03.05 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.6 · Descuento de flujos de caja (DCF) | G03.08 | G03.09 | G03.02, G03.03, G03.04, G03.06 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.7 · Escenarios Bear, Base y Bull | G03.07 | G03.09 | G01.08, G02.07, G02.08, G03.01, G03.02, G03.04, G03.06, G03.08 | G03.10, G04.02, G04.03, G04.04, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.8 · Precios objetivos y CAGR | G03.09 | — | G03.04, G03.07, G03.08 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.9 · Margen de seguridad y precios de entrada | G03.09 | — | G03.07 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.10 · Análisis de sensibilidad | G03.07 | G03.08, G03.09, G04.04 | G02.08 | G03.10, G04.02, G04.03, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.11 · Alfa histórico y rentabilidad relativa | G03.05 | — | G01.01 | G03.10, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 9.12 · Fuentes de alfa potencial | G02.08 | G03.06, G03.09 | G02.03, G02.04, G03.05 | G02.09, G03.10, G04.01, G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 10.1 · Datos de partida y fuentes | G01.01 | G01.03, G01.04, G01.05, G01.06, G01.07, G01.10, G01.11, G03.01, G03.05, G03.10 | G01.02 | G01.12, G04.02, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 10.2 · Fórmulas utilizadas | G03.10 | — | — | G04.02, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 10.3 · Justificación de hipótesis | G03.01 | G03.02, G03.07, G03.10 | G01.02, G02.07 | G04.02, G04.03, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 10.4 · Desarrollo reproducible de los cálculos | G03.10 | — | — | G04.02, G04.05, G04.06, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.06, G05.07 |
| 11.1 · Riesgos estructurales y coyunturales | G02.08 | G04.01 | G01.03, G01.04, G01.07, G01.09, G01.10, G01.11, G02.01, G02.02, G02.05, G02.06 | G02.09, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 11.2 · Tesis bajista y argumentos contrarios | G04.01 | — | G02.08 | G04.03, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 11.3 · Indicadores de alerta | G02.08 | G04.01 | G02.04 | G02.09, G04.04, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 11.4 · Condiciones de invalidación | G02.08 | G03.07, G04.04 | — | G02.09, G04.05, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 12.1 · Informes oficiales | G01.03 | G01.04, G01.05, G01.09, G01.11, G05.05 | — | G01.12, G04.07, G04.08, G05.01, G05.02, G05.04, G05.06, G05.07, G05.08 |
| 12.2 · Conferencias de resultados | G01.07 | G05.05 | — | G01.12, G04.07, G04.08, G05.01, G05.02, G05.04, G05.06, G05.07, G05.08 |
| 12.3 · Presentaciones a inversores | G01.06 | G05.05 | — | G01.12, G04.07, G04.08, G05.01, G05.02, G05.04, G05.06, G05.07, G05.08 |
| 12.4 · Fuentes sectoriales | G02.02 | G02.03, G05.05 | — | G02.09, G04.07, G04.08, G05.01, G05.02, G05.04, G05.06, G05.07, G05.08 |
| 12.5 · Calendario de próximos acontecimientos | G01.11 | G02.08, G05.08 | G01.05 | G01.12, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
| 13.1 · Evaluación de la calidad del negocio | G02.08 | G05.06 | — | G02.09, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.07 |
| 13.2 · Evaluación de la oportunidad bursátil | G03.09 | G05.06 | G03.07 | G03.10, G04.02, G04.07, G04.08, G05.01, G05.02, G05.03, G05.04, G05.05, G05.07 |
| 13.3 · Conclusión definitiva | G05.06 | — | G03.09 | G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.07 |
| 13.4 · Historial de actualizaciones | G01.02 | G05.08 | — | G01.12, G04.07, G04.08, G05.01, G05.02, G05.04, G05.05, G05.06, G05.07 |
<!-- END METHOD_EPIGRAPH_BY_NUMBER -->

## Publicación progresiva por epígrafe (instrucción del propietario, 14/12/2026)

La tesis web es el documento en construcción desde la investigación. Integrar cada contenido sustantivo en el epígrafe que le corresponde según el mapa de puertas; publicar las entregas parciales expresamente autorizadas, con fecha, fuentes públicas, cálculos, limitaciones y estado de cada epígrafe. Los epígrafes aún no desarrollados permanecen visibles como pendientes. Distinguir redacción disponible, en desarrollo y ratificación formal. El formato `epigraph_progress_v1` del catálogo provisional es exclusivamente web, sin objetivos ni CAGR oficiales mientras la publicación siga pendiente. No transferir expedientes privados, datos personales ni enlaces privados de trabajo a la web. El registro de investigación y sus revisiones se conservan en el archivo institucional.

El PDF definitivo y la plantilla nativa de valoración cumplimentada son los últimos entregables: no se generan ni se enlazan para una tesis en construcción. Se cierran en G05 tras los análisis y revisiones anteriores, con la paridad y los controles exigidos por el protocolo. La publicación parcial no modifica los dictámenes ni supone ratificación de una puerta, certificación del estándar o autorización de una conclusión de inversión. El contrato de las tesis completas y sus controles permanece intacto.
