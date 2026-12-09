# MIDAS · estructura fija y evidencia del informe público

Versión: 2026-12-08. Se aplica a todas las tesis de empresas, completas o parciales, y a sus representaciones web y PDF. La profundidad depende del negocio y la evidencia; los capítulos y su orden permanecen fijos.

## 1. Marco común de la tesis maestra · 2026-12-08.3

Catálogo mínimo autorizado: 13 capítulos, 99 subepígrafes, 69 tablas de datos y 30 familias de gráficas y herramientas visuales. La numeración siguiente indica el lugar exacto de cada entrega. Metodología de MIDAS muestra la misma lista, tomada de `THESIS_FRAMEWORK` en `src/thesis-report.mjs`.

El Sankey de modelo de negocio va en **2.1**, inmediatamente después del resumen ejecutivo. Es diferente del Sankey de cuenta de resultados en **5.1**, al inicio del análisis económico-financiero. Los dos tienen su propia tabla de conciliación o evidencia. No utilizar anchos monetarios inventados: si no existe desglose monetario, el esquema de actividad de 2.1 es no cuantitativo y se rotula como tal. El Sankey financiero exige datos contables conciliados.

### Estándar visual obligatorio para diagramas de flujos (Sankey)

Referencia editorial: composición horizontal de estados de resultados al estilo del ejemplo de Berkshire Hathaway aportado por el propietario; MIDAS mantiene identidad visual y datos propios. Objetivo: el lector debe identificar inmediatamente de dónde vienen los ingresos, a qué partidas se destinan y cuánto queda como resultado. La estética nunca prevalece sobre la conciliación.

**2.1 · Modelo de negocio.** Representar clientes, ofertas, canal, prestación y mecanismo de cobro. Separar visualmente el esquema cualitativo (flechas de grosor constante, sin significado monetario) del Sankey cuantitativo de ingresos. Usar un desglose mutuamente excluyente y exhaustivo, preferentemente líneas de actividad o producto; si no está publicado, utilizar geografía o canal reportado y rotular el criterio. No sumar marcas, geografías y productos que se solapan. Si no existe desglose monetario fiable, no inventar bandas: declarar N/D y ofrecer el esquema cualitativo.

**5.1 · Cuenta de resultados.** En el mismo período fiscal y perímetro, disponer de izquierda a derecha: orígenes oficiales → ingresos consolidados → coste de ventas y beneficio bruto (cuando aplique) → gastos operativos por partida y EBIT → partidas no operativas, resultado antes de impuestos, impuesto y beneficio/pérdida neta. Los componentes materiales del resultado no operativo se desglosan cuando la fuente lo permite. Distinguir neto consolidado, atribuible y otras partidas según su definición; nunca imputar margen de grupo a un segmento. Si el desglose de origen está incompleto, mostrar solamente el tramo conciliado y explicar la excepción. Adaptar la cascada contable a bancos, aseguradoras y otros sectores sin inventar coste de ventas ni EBIT.

- **Composición:** fondo claro; título de empresa y período; rótulos externos y cerca de sus nodos; alineación consistente, espacio suficiente entre ramas, lectura sin pasar el cursor. Importes y peso sobre ingresos junto a cada rama, crecimiento interanual por origen y márgenes donde exista un denominador comparable; etiquetar los porcentajes. Tipografía mínima legible en web y PDF al tamaño efectivo de lectura (objetivo 9 pt para valores y rótulos; excepción justificada y versión ampliada). Dividir en paneles si no cabe. No reducir toda la figura hasta hacer ilegible el texto. Mantener acceso a la figura vectorial y una tabla accesible con los importes exactos.
- **Paleta semántica:** azul marino y variaciones de azul para ingresos; verde oscuro para beneficio y partidas que mejoran el resultado; rojo oscuro para costes, gastos y pérdidas; tonos translúcidos de la misma familia para las cintas, dorado únicamente para detalles editoriales. El signo y el rótulo deben comunicar también el sentido, sin depender solo del color.
- **Proporcionalidad:** usar bandas Bézier cerradas cuyos extremos tienen exactamente la misma anchura proporcional al importe. Una escala monetaria común dentro de cada panel; evitar mínimos artificiales, cruces, cintas superpuestas, textos sobre bandas y rótulos recortados. Para flujos diminutos, usar llamada externa o panel ampliado cuya escala diferente esté declarada. Las entradas y salidas de cada nodo cuantitativo deben conciliar con la fuente antes del redondeo. Mostrar ajuste de redondeo si es necesario, no alterar importes para hacerlos encajar. Los subtotales no son nuevos ingresos ni nuevos gastos.
- **Pérdidas y signos:** no utilizar anchuras negativas ni presentar un déficit como caja, ingresos o financiación. Cuando los gastos superen el bruto, mostrar el déficit contable explícito únicamente en el agregado que reconcilia el gasto, sin repartirlo ficticiamente entre partidas. Mostrar el resultado operativo con su signo y explicar mediante un puente de reducción/ampliación de pérdidas la transición por partidas no operativas e impuesto hasta el resultado neto. Si hay cambio de signo, usar un puente firmado o panel diferenciado; no forzar un flujo negativo. Beneficio fiscal no es necesariamente cobro. Toda escala independiente se identifica. Si faltan partidas para llegar al neto, mostrar el último subtotal conciliado y señalar la laguna; no atribuir un residual a una causa no documentada.
- **Trazabilidad:** conservar entradas sin redondear, período, escala, fuente primaria, tabla o localizador, fórmulas de sumas, pesos y crecimiento. Generar los SVG de forma determinista; igual representación lógica en Markdown, web y PDF. Pruebas que fallen ante descuadres y datos faltantes; verificar anchos, etiquetas dentro del lienzo, ausencia de solapamiento y correspondencia gráfica-tabla. Revisar visualmente las figuras a tamaño PDF real y en escritorio/móvil. Una captura bonita no sustituye la evidencia ni G05.

**Extracción documental obligatoria antes de dibujar.** No limitarse a la cuenta de resultados principal ni a los segmentos del proveedor de datos. Leer para el último ejercicio completo y último período publicado las notas de ingresos y segmentos (incluidas las revelaciones de gastos significativos del segmento y su conciliación), MD&A, cartas a accionistas, presentación de resultados y llamadas relevantes. Registrar cada desglose adicional material con fecha, período, moneda, unidad, localizador exacto y categoría de evidencia: importe observado, aproximación, umbral, tasa de crecimiento, guidance, cálculo o no divulgado. Un umbral anual comunicado por la dirección, un run-rate, una cuota aproximada de marca y una previsión no son ventas exactas de un ejercicio. No convertirlas en bandas monetarias ni asumir exhaustividad. Incorporarlas en un panel informativo separado si aportan comprensión económica.

Cuando existan varios desgloses completos de ingresos (producto/actividad, canal o geografía), representar los relevantes como **particiones alternativas del mismo total**, no como orígenes aditivos. No inventar intersecciones entre dimensiones. Usar al menos un Sankey para último ejercicio y otro para el último trimestre/semestre reportado cuando sean materialmente distintos y exista evidencia suficiente. Si cambia el reporting, rotular el cambio y no prolongar series inexistentes. Para gastos, mantener la clasificación funcional oficial y mostrar adicionalmente por naturaleza los componentes publicados (captación, remuneraciones, SBC, amortización, logística, etc.), como desglose alternativo y no acumulable; conservar cruces función-naturaleza solo cuando los publique el emisor. Si se deriva un residual, documentar fórmula exacta, alcance y conciliación con la nota, evitando que un residual del segmento que contiene partidas no operativas se utilice como gasto operativo. Las tasas de crecimiento de componentes cuyos importes no se revelan se presentan por separado, sin asignarles un peso supuesto. Desglosar también el resultado financiero, cambios de valor razonable, otros no operativos e impuesto, respetando signos. Incorporar tabla de evidencia, datos de partida, sumas exactas antes de redondear y pruebas de no doble cómputo y consistencia de todos los paneles. Esta extracción forma parte de G01 y su interpretación de G02; comprobar la representación en G05.

**Patrón visual aprobado el 09/12/2026:** [Sankey principal HIMS Q3 2026](https://github.com/idealab2026/laboratorio-cuantitativo/blob/3a0ee32fb425f3e8b84d2be365f58779bb8d1e6d/research/hims/framework-2026-12-08.3/figures/income_sankey.svg). La plantilla `THESIS_ARTIFACT_TEMPLATE.md`, apartado B1, fija paleta, jerarquía, figura principal y apoyos, registro de flujos y controles verificables. El puente firmado inferior pertenece a la misma figura principal cuando el resultado es negativo; no forzar un Sankey monetario de anchuras negativas. La vista anual y las particiones alternativas permanecen como apoyo. Esta aprobación de estilo no ratifica una puerta de HIMS.

La migración se realiza tesis por tesis con evidencia disponible. El renderer previo que solo llega a EBIT o no admite pérdidas no certifica cumplimiento de esta norma; debe adaptarse antes de presentar la nueva edición como conforme. HIMS es el caso piloto de pérdida operativa y neta; no se modifican hipótesis de valoración ni publicaciones previamente autorizadas por un cambio de estilo.

El MOAT se analiza en **4.5**, con matriz comparativa y evidencia de duración y erosión. Las tablas de equipo directivo se sitúan en **6.1** (emisor, una fila por directivo material) y **6.2** (emisor y competidores materiales, por directivo y cargo equivalente). Para los pares privados, conservar las filas y declarar explícitamente qué información no se divulga; no simular comparabilidad.

El alfa se estudia en **9.11** y **9.12**. El histórico usa retornos totales mensuales coincidentes, en la misma moneda, con dividendos reinvertidos, índice de mercado pertinente y tasa libre de riesgo compatible; contraste sectorial cuando haya datos. Estimar por MCO (R_{acción,t}-R_{f,t}=α_m+β(R_{índice,t}-R_{f,t})+ε_t), anualizar el intercepto como (12α_m), indicar frecuencia, muestra, beta, R², intervalo de confianza y convención. Cinco años de referencia y mínimo 36 meses para una regresión interpretable; usar menos de cinco años solo con período explícito y reserva de muestra, sin inventar historial pre-IPO. Alfa móvil: ventana de 36 meses, con historia suficiente para una serie útil. El exceso de CAGR de la acción frente al índice no es el alfa de Jensen. El alfa potencial es la hipótesis diferencial de la tesis frente a las expectativas de mercado, no una rentabilidad futura garantizada. No extrapolar el alfa histórico a los escenarios.

### Reglas del catálogo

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

**9.5. Valoración por múltiplos**

- **Tabla: Puente IDC y valoración por múltiplos** (`multiple_valuation`). Columnas mínimas: Escenario · Métrica terminal · Múltiplo terminal · EV · Caja y deuda · Otros derechos · Equity · Acciones diluidas · Precio por acción · Justificación. Alcance: Tres escenarios; cálculo completo y múltiplo sustentado.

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

Una tesis migrada declara `framework_version: "2026-12-08.3"`. El mapa `section_layout` identifica los doce capítulos posteriores al resumen, en el orden fijo, mediante anclas exactas y únicas del texto. Los subepígrafes se escriben como líneas `### Título exacto` dentro de su capítulo; subniveles adicionales pueden documentarse sin alterar el índice obligatorio. Los PDF migrados usan el mismo render que la web.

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

## 5. Estándar editorial y visual obligatorio · 2026-12-08.1

La tesis es un único informe vigente; la identidad visual de MIDAS se aplica en todas las empresas, sin alterar sus datos, modelos ni dictámenes. El catálogo de epígrafes, tablas y gráficas conserva su versión analítica. La revisión editorial es transversal e independiente.

### Identidad institucional

Azul marino #0B2447 y #193F65, acento dorado #AA8544, fondo blanco y grises azulados. Verde y rojo únicamente con significado financiero; leyendas y etiquetas no dependen solo del color.

### Tipografía y composición

Párrafos narrativos siempre justificados, última línea a la izquierda; jerarquía clara, márgenes y espaciado uniformes. Títulos, tablas y etiquetas mantienen alineación semántica. Evitar encabezados huérfanos y texto sin estructura.

### Tablas de datos

Markdown GFM válido: encabezado, separador de tres guiones por columna, filas de igual anchura; sin tuberías visibles ni datos truncados. Cabecera azul, detalle dorado, filas alternas suaves, cifras comparables alineadas y unidades visibles. Web: desplazamiento horizontal solo dentro de tablas o gráficas anchas en pantallas pequeñas; nunca en la página completa. PDF: paneles de hasta cinco columnas, claves y cabeceras repetidas, saltos entre filas.

### Gráficas y Sankey

SVG reales trazables e insertados como imágenes en su subepígrafe. Archivos locales versionados; mismas figuras en GitHub, web y PDF. Título, leyenda, período, unidades, fuente y límites; sin referencias vacías, ejes solapados, leyendas cortadas ni ancho cuantitativo inventado.

### Control de publicación G05

Revisar Markdown renderizado, navegador de escritorio y móvil, y todas las páginas del PDF generado. Verificar tablas, gráficos, enlaces, márgenes, legibilidad, cortes y paridad. Conservar evidencia visual y hashes; un test de presencia no equivale a revisión visual.

#### Contrato de archivos y renderizado

- Fuente maestra Markdown con tablas GitHub Flavored Markdown (GFM). Toda tabla, incluida una tabla recuperada de otro formato, empieza en un bloque independiente, con encabezado, línea separadora de tres guiones por columna, filas del mismo número de celdas y pipes literales escapados. No truncar filas o columnas, no introducir celdas ni separadores como datos. Tablas de más de cinco columnas se presentan completas en web y por paneles de hasta cinco columnas en PDF, repitiendo las claves y manteniendo todos los datos. No partir una fila salvo imposibilidad material que deba resolverse editorialmente. Las unidades y períodos se explicitan; enlaces largos se envuelven sin recortes.
- Cada panel gráfico se conserva como SVG local versionado con viewBox y dimensiones intrínsecas, título/alternativa, datos y pie. En GitHub el Markdown usa `![Título](figures/identificador.svg)` (no solo enlace a HTML). No se emplean capturas de gráficas ajenas como sustituto de datos. El informe institucional migrado incorpora exactamente estos SVG por ruta en `framework_figures` (mapa ruta → contenido SVG); el renderizador los resuelve como imágenes autocontenidas y falla si falta un activo. En conjuntos de varios paneles se conserva cada uno en su ubicación y se puede imprimir por separado. Sin descargas remotas necesarias para ver o imprimir una figura.
- Párrafos de narrativa justificados siempre en las representaciones propias web y PDF; GitHub controla su propio CSS y no se puede obligar a justificar allí. En tablas, texto a izquierda, cifras comparables a derecha; no justificar títulos, rótulos ni celdas. A4 con márgenes consistentes, paginación, cabeceras repetidas, control de viudas/huérfanas. La legibilidad prima sobre el número de páginas. No reducir texto indiscriminadamente para encajar. Usar notas y subtítulos de capítulo, no bloques de versiones superadas.
- La vista de revisión, la web y el PDF comparten fuente y datos/figuras. En cada entrega comprobar dimensiones y legibilidad de SVG, cabeceras y filas visibles, ausencia de barras de tubería, desbordes horizontales de página y recortes, y equivalencia de texto y números. Guardar previsualización PDF real y capturas representativas más revisión visual de todas sus páginas. No afirmar que una figura está bien renderizada solo porque existe un elemento SVG. Un estado de autor no ratifica G05.
- En `editorial_review` del acta de calidad G05 se registran versión editorial exacta, un revisor independiente, los ocho controles `markdown_tables`, `figures_visible`, `justified_prose`, `navy_gold`, `responsive_web`, `pdf_pagination`, `web_pdf_parity` y `visual_review` y referencias de evidencia, incluyendo HTML, PDF y revisión/capturas asociados a la edición exacta. La validación automática verifica que la declaración exista y el formato de la fuente; no sustituye al examen visual ni a la verificación económica.

## 6. Migración de tesis existentes

Las empresas migradas muestran los mismos trece capítulos; las anteriores conservan su estructura de publicación hasta su revisión. Un capítulo sin análisis suficiente conserva el título y declara la carencia concreta y el estado pendiente. No rellenarlo con una descripción genérica para pasar un test.

Registrar separadamente la versión y ratificación históricas y la cobertura del estándar vigente. «Cinco puertas ratificadas» en una versión anterior no equivale automáticamente a auditoría de todos los requisitos nuevos. La migración de estructura, la incorporación de contenido, la revisión independiente y la publicación comprobada son hitos diferentes.

## 7. Aceptación editorial

G05 debe comprobar contenido sustantivo de los trece capítulos; correspondencia de todas las cifras con fuentes o fórmulas; modelo público ejecutable o equivalente; consistencia de redondeo; ausencia de inputs ocultos; paridad web/PDF; revisión completa del render y enlaces; y estado honesto de las lagunas. Las comprobaciones automáticas que implemente el repositorio apoyan estas tareas, sin sustituir el dictamen independiente.
