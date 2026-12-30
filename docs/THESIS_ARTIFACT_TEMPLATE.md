# MIDAS · plantilla de evidencia y control de tesis

Versión procedimental 9.4.7 · 21/12/2026. Base metodológica 2026-12-14.2. Contrato de archivo compatible con 2026-12-08. Usar con el protocolo y el estándar editorial institucional. La plantilla especifica información necesaria; rellenar casillas no acredita aprobación. Las tablas públicas de cifras, fuentes y cálculos deben ser legibles dentro del informe o su modelo público vinculado. Actas, logs y exploraciones descartadas permanecen en el archivo de trabajo.

## Portada ejecutiva · registro obligatorio de entrega

Rellenar antes de la revisión editorial. Tomar los datos del escenario aprobado y registrar las cifras que estén suspendidas o no disponibles.

| Elemento | Evidencia a conservar |
|---|---|
| Identificación | Emisor, ticker, mercado, sector, moneda, fecha de edición y versión |
| Decisión | Conclusión, argumento central, condición a demostrar y principal riesgo |
| Valoración | Referencia y fecha, salida y fecha, CAGR entre fechas, umbral del 15 %, escenarios y límites de financiación |
| Portada | Una página, logotipo institucional, gráfico firmado y enlaces internos a 6.6, 9.1, 9.5 y 11.4 |
| Todas las páginas del PDF | Logotipo de IDEA LAB en la cabecera, cuatro marcas de agua diagonales de @IdeaLabES en dos filas de dos y @IdeaLabES junto a la numeración en el pie. Incluir portada, anexos y fuentes |
| Gráficas | Marca de agua propia de @IdeaLabES en cada gráfica y cada panel autónomo de la web y el PDF |
| Comprobaciones | Total de páginas, logotipos y pies, cuatro marcas por página, gráficas y grupos firmados, referencias de página y enlaces verificados, huellas del documento y de G05 |
| Publicación | Permiso exclusivo de la cuenta institucional, bloqueo anónimo, destino de la ficha y comprobación de la edición publicada |

Para autorizar una edición, preparar el perfil del emisor en `scripts/thesis_identity.py`, adaptar sus textos, escenarios y controles de elegibilidad a la empresa y comprobar ambos recorridos del generador. Preservar el resto de informes y sus archivos. La ejecución histórica de integración no activa otras empresas.

## 9.4.5 · Ficha de decisión y entrega en Google Sheets

Completar este cuadro al final de 6.6. Apuntar a celdas concretas del modelo y exponer el efecto en 9.1. Las reservas se convierten en condiciones verificables.

| Aspecto | Dictamen | Evidencia favorable y adversa | Implicación para 9.1 |
|---|---|---|---|
| Previsiones anuales | | | |
| Estrategia anterior | | | |
| Sesgo | | | |
| Plan vigente | | | |
| Evidencia favorable y adversa | | | |
| Reservas | | | |
| Decisión de valoración | | | |

Incluir las cinco piezas del catálogo 9.4.5 y guardar la evidencia de G01 a G05. En 9.1 presentar por etapas ventas, margen bruto y EBIT, FCF, financiación, acciones y derechos, múltiplo, precio, CAGR y entrada. Mostrar para cada meta la igualdad entre objetivo, cambios firmados y Base, además del caso completo que representa la dirección.

### Procedimiento para una nueva valoración

1. En Drive institucional de IDEA LAB, hacer una copia nativa de la maestra privada. Comprobar el tipo `application/vnd.google-apps.spreadsheet`, región es_ES, zona Europe/Madrid, recálculo al cambiar, titularidad exclusiva y ausencia de accesos compartidos. Conservar el diseño, las 14 pestañas, las siete gráficas, sus series, la paleta, validaciones y advertencias en intervalos protegidos. Registrar la procedencia en el expediente privado. El titular puede exportar XLSX manualmente.
2. La maestra contiene un ejemplo inactivo. Sustituir íntegramente datos y reglas del emisor antes de admitir un caso nuevo. Actualizar denominaciones, calendario fiscal y LTM, históricos, definiciones, derechos, modelo sectorial, escenarios, fuentes y controles. Confirmar el perímetro en Instrucciones y la comparabilidad en Operaciones únicamente después del dictamen. No reutilizar como universales las cifras, hipótesis o contratos de HIMS.
3. **4.Valoracion** empieza con «Valoración oficial MIDAS». Indicar moneda, precio, fechas de inicio y salida, precio objetivo, múltiplo, CAGR entre fechas y a cinco años exactos, entrada al 15 %, viabilidad, emisión y títulos por escenario. La referencia de contraste no puede cambiar la fila de tesis. En HIMS, F39 enlaza con E67 de 7.TIKR_IS y K39 anualiza la misma salida a cinco años. El flujo oficial de E62 procede de C327 de 9.4 Operaciones. Comprobar B92 y B93, el umbral de conversión y la equivalencia del método bruto y neto sin deducir dos veces el nominal.
4. Las filas de PER, EV/FCF, EV/OCF, EV/EBITDA y EV/EBIT sin múltiplo válido no emiten precio ni CAGR. Excluirlas del promedio y de los gráficos. Usar N/D si falta un dato de origen y N/M si el denominador o el precio no es positivo. Conservar los flujos negativos reales. Filtrar observaciones elegibles antes de agregar y representar. Identificar las distorsiones relevantes.
5. Anotar en la revisión independiente de G05 la prueba de recálculo nativo, controles de financiación, dilución y exclusiones, fórmulas restauradas, pruebas de acceso, cifra oficial, referencia del PDF y localizadores. Registrar los dos enlaces privados sin incluir binarios, credenciales ni el identificador de la maestra en la web. El archivo de contraste histórico permanece intacto.


### Diseño obligatorio de la maestra nativa

La maestra privada de IDEA LAB en Google Sheets es la referencia visual y funcional para cada nueva valoración. Generar el libro por copia completa. Mantener el ejemplo desactivado hasta completar el procedimiento anterior. Conservar en el expediente privado la identificación de la maestra, el patrón visual de origen y las capturas o el registro de la comparación. Los ficheros exportados se usan solo para consulta y verificación.

- Conservar la composición de las tablas, las combinaciones, los paneles inmovilizados, las anchuras, alturas y separadores de la maestra. Aplicar a las ampliaciones el mismo estilo de las hojas equivalentes. Respetar la presentación propia de los estados de entrada y de la hoja de cálculo auxiliar.
- Usar Ebrima de 12 pt en tablas de análisis, títulos azules de hasta 40 pt, cabeceras históricas en azul claro `#95B3D7`, proyecciones en azul oscuro `#366092`, texto `#1F497D` y bandas `#DBE5F1`. Señalar los controles manuales en naranja `#E36C09`. Mantener la precisión de las cifras oficiales, las unidades, la distinción entre porcentajes y múltiplos y las señales condicionales de disponibilidad. Solo ampliar una medida cuando el contenido lo requiera para leerse completo.
- Mantener las dos gráficas de valoración y las cinco históricas. Conservar fuentes, orden de series, ejes, leyendas y disposición. Verificar los picos sin recortes y la diferencia entre referencia y escenario. Si un método queda excluido, conservar su tratamiento en blanco o como no significativo. La maestra inactiva no muestra un precio objetivo de ejemplo.
- En G05 abrir el resultado en Google Sheets al 100 % y comparar las 14 pestañas y las siete gráficas con la referencia, incluida la hoja auxiliar, que debe recuperar su estado oculto. Registrar por pestaña los ajustes y límites de representación. Verificar la revisión en pantalla además de comprobar los rangos y estilos por API.
- En una revisión estética, cotejar antes y después cada entrada, fórmula y resultado efectivo, incluidos los vacíos. Verificar recálculo nativo, escenarios, conciliación, financiación y dilución, protecciones, validaciones, permisos y destinos. Las pruebas que necesiten intervenir en el cálculo se hacen en un entorno privado aislado. Conservar los valores económicos de los documentos de entrega.

## A. Identidad y versión

| Campo | Valor |
|---|---|
| Empresa / ticker / mercado / clase | Pendiente |
| Fecha de corte y de publicación | Pendiente |
| Último FY y trimestre realizado | Pendiente |
| Año base estimado y horizonte | Pendiente |
| Moneda y unidad de presentación | Pendiente |
| Precio y fecha de referencia / fuente | Pendiente |
| Convención temporal, split y acciones | Pendiente |
| Método principal y controles | Pendiente |
| Versión de informe / modelo / estándar | Pendiente |
| Modelo público reproducible | Pendiente |

## B. Cobertura del informe

| Orden | ID | Estado de cobertura | Evidencia concreta / laguna |
|---|---|---|---|
| 1 | summary | Pendiente | |
| 2 | business | Pendiente | |
| 3 | competition | Pendiente | |
| 4 | internal | Pendiente | |
| 5 | financial | Pendiente | |
| 6 | management | Pendiente | |
| 7 | strategy | Pendiente | |
| 8 | drivers | Pendiente | |
| 9 | valuation | Pendiente | |
| 10 | calculations | Pendiente | |
| 11 | risks | Pendiente | |
| 12 | monitoring | Pendiente | |
| 13 | conclusion | Pendiente | |

### B1. Presentación del informe maestro

Usar `###` en los epígrafes del marco y `####` para los subtítulos dentro de cada epígrafe. Escribir listas como listas Markdown. Para una tabla con título, colocar `Tabla — Título y unidades` inmediatamente antes de su cabecera Markdown. Conservar la primera columna como clave de lectura para que la impresión pueda repetirla en los paneles.

Escribir las fuentes al final del párrafo o en una línea `Fuentes — [Nombre público][ID-FUENTE]`. El identificador debe estar en el índice de evidencia público. Escribir las fórmulas en LaTeX. Usar `\(...\)` para una expresión breve en la prosa o en una celda. Para ecuaciones separadas, usar un bloque `latex` con una expresión por línea. Una ecuación larga admite `\begin{aligned} … \end{aligned}` en esa misma línea. En decimales, escribir la coma como `{,}` dentro de la expresión.

~~~markdown
#### Valoración por flujo descontado

```latex
\mathrm{EV}_{t} = \sum_k \frac{\mathrm{FCFF}_{t+k}}{(1+\mathrm{WACC})^{k}} + \frac{\mathrm{TV}_{T}}{(1+\mathrm{WACC})^{T-t}}
\mathrm{TV}_{T} = \frac{\mathrm{FCFF}_{T+1}}{\mathrm{WACC}-g}
```

Tabla — Flujos del escenario central en millones de USD
| Ejercicio | FCFF | Fuente |
| --- | ---: | --- |
| YYYY | N/D | [ESTADOS] |

Fuentes — [Estados financieros del emisor][ESTADOS]
~~~

Justificar los párrafos en móvil, escritorio y PDF. La última línea queda a la izquierda. Las fórmulas o referencias en línea conservan la alineación del párrafo. Las listas, los enlaces agrupados y las ecuaciones independientes se alinean a la izquierda. Comprobar que una fórmula o un identificador largo no deje huecos excesivos en la línea anterior al cambiar la anchura.

El informe y su PDF se cotejan con la misma fuente de datos. Para los dos Sankey y las gráficas de 9.4 aplicar la referencia visual indicada en la sección 5 del [estándar editorial](THESIS_REPORT_STANDARD.md#5-presentación).

## C. Índice de fuentes

| source_id | Emisor / documento | Período y publicación | URL pública | Página / tabla / sección | Fecha de acceso | Hash de copia, si existe | Limitaciones |
|---|---|---|---|---|---|---|---|

Registrar cobertura por períodos y documentos materiales, no por número bruto de archivos. Una representación HTML y una PDF del mismo documento no son dos evidencias independientes.

## D. Registro numérico público

| numeric_id | Afirmación / concepto | Tipo | Valor sin redondear | Valor mostrado | Unidad / moneda | Período / escenario | Evidencia o fórmula | Referencias a inputs | Apariciones en informe / tabla / gráfico |
|---|---|---|---:|---|---|---|---|---|---|

Tipos: dato observado; guidance/estimación externa; hipótesis del analista; resultado calculado. Cada fila debe remitir a los campos complementarios adecuados:

### D1. Dato o estimación externa

| numeric_id | Definición / alcance | source_id y localizador | Fecha / período | Realizado o previsto | Conversión / ajuste aplicado |
|---|---|---|---|---|---|

### D2. Hipótesis

| numeric_id | Criterio causal | Evidencia que informa | Rango defendible | Valor elegido y motivo | Alternativas | Sensibilidad | Limitación |
|---|---|---|---|---|---|---|---|

Una fuente que informa una hipótesis no afirma necesariamente el número elegido por el analista. Mantener la atribución correcta. Si no puede sostenerse un rango numérico, declarar que no está calibrado y mostrar sensibilidades como exploración condicionada.

### D3. Cálculo

| calc_id / numeric_id | Fórmula | Inputs con IDs y valores completos | Intermedios necesarios | Resultado | Unidad / período | Modelo, archivo y celda/ruta | Precisión y tolerancia |
|---|---|---|---|---|---|---|---|

La cadena de referencias debe cerrar en datos o hipótesis explicadas: ninguna variable sin origen, ciclo de cálculo no resuelto o constante escondida. Un intervalo de valores y un porcentaje de cambio también son resultados que requieren fórmula y base.

### D4. Cobertura de apariciones

| Ubicación | Número / serie visible | numeric_id o calc_id | Transformación / redondeo | Revisión |
|---|---|---|---|---|

Incluir texto, tablas, tarjetas, pies, gráficas y Sankey. Separar numeración editorial de cantidades económicas mediante una regla documentada. El conteo automático de dígitos puede detectar candidatos; no demuestra por sí solo trazabilidad semántica.

## E. Competidores

| Empresa / alternativa | Vertical, cliente y geografía | Oferta y canal | Precio comparable, si existe | Recurso o ventaja observable | Fuente y fecha | Efecto en hipótesis MIDAS | Dato no divulgado |
|---|---|---|---|---|---|---|---|

Explicar por qué cada comparación es pertinente. Separar fabricantes, plataformas, distribuidores y proveedores; no sumar ventas de una cadena de valor ni TAM superpuestos como mercados independientes.

## F. Equipo directivo y gobierno

| Persona / función | Vigencia y trayectoria verificada | Responsabilidad / evidencia de ejecución | Propiedad económica / voto | Remuneración e incentivos | Fuente y fecha | Juicio razonado / limitación |
|---|---|---|---|---|---|---|

Toda cifra de propiedad, remuneración y resultado remite al registro numérico. Indicar precio y fecha para valorar participaciones; distinguir concesión, vesting, ejercicio y acciones emitidas. No combinar períodos incompatibles al comparar patrimonio y salario.

### Guidance y capital

| Métrica / período | Guidance fechado | Resultado con misma definición | Diferencia y fórmula | Cambio de perímetro / definición | Lectura de ejecución |
|---|---|---|---|---|---|

| Decisión de capital | Importe y fecha | Financiación | Objetivo declarado | Resultado verificable | Efecto por acción / riesgo | Fuente |
|---|---|---|---|---|---|---|

## G. Drivers y modelo económico

| driver_id | Actividad y etapa | Evidencia actual | Mecanismo económico | Capital requerido | Dependencias | Escenario / variable afectada | Próxima prueba |
|---|---|---|---|---|---|---|---|

Para cada escenario, publicar tablas anuales suficientes de ingresos, márgenes, EBIT, impuestos, amortización, inversión, capital circulante, flujos, caja, deuda y acciones. Reconciliar entre sí las definiciones de FCF y los movimientos financieros. Cuando las fechas de vencimiento importen, publicar calendario y cálculo por evento o período pertinente.

## H. Valoración y controles

### H1. Ventas LTM, cotización y múltiplos (9.4; obligatorio)

| Período fiscal | Fecha publicación y hora/zona si conocida | Fecha cierre mercado | Ventas LTM y cuatro trimestres/semestres fuente | Moneda/FX | Precio sin ajuste y ajustado por splits | Acciones por clase compatibles | Capitalización | Deuda / caja / preferentes / minoritarios / otros | EV | P/S | EV/ventas | Base común y series indexadas | Referencias / exclusiones |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|

Conservar datos sin redondear, fechas efectivas y ajustes en el registro numérico público; aplicar las fórmulas y convención temporal de 9.4 del estándar. Identificar N/D o N/M sin rellenar huecos. Registrar en `framework_coverage` los IDs `sales_market_history`, `sales_price_indexed` y `sales_multiple_overlay`, capítulo `valuation`, subepígrafe `Análisis histórico de múltiplos`, con localizadores web/PDF y fuentes. Usar ambos gráficos en la decisión, no como anexos decorativos.

| Diagnóstico común a ambas figuras | Resultado y fórmula/IDs | Efecto o justificación en valoración |
|---|---|---|
| Crecimiento y CAGR ventas vs precio; ventas/acción; desacople | | |
| P/S y EV/ventas actual vs rango histórico, mediana, dispersión y n | | |
| Descomposición crecimiento × cambio P/S × dilución; puente EV a capital | | |
| Bear/Base/Bull: múltiplo actual → implícito terminal, drivers y justificación | | |
| Contraste múltiplos/DCF, márgenes, capital, riesgo y límites | | |

### H1.1. De la caja al múltiplo · 9.4

| Evidencia | Resultado y explicación | Localizador web, PDF y hoja |
|---|---|---|
| A · Ventas y EV sobre cada flujo, cierres posteriores y referencia | | |
| B · Dos flujos LTM y sus múltiplos, puente a FCFF económico | | |
| C · Divergencia, origen común positivo y cotización | | |
| Serie y exclusiones, n, media, mediana, dispersión y perímetro | | |
| G03 · Elegido, actual, mediana, media, sector y actual ±20 %, con precio, CAGR y entrada al 15 % | | |
| Expansión o compresión, racional económico y alternativa de mercado | | |
| G04 · Hipótesis rival, cambio de régimen, control de doble descuento | | |
| G05 · Archivo agrupado al inicio web y al final del PDF, libro privado recalculado y diferencias de versión | | |

### H2. Controles de valoración

| Elemento | Evidencia / cálculo público | Límite o juicio |
|---|---|---|
| Serie histórica homogénea, n, media, mediana y dispersión | | |
| Observaciones excluidas y motivo | | |
| Pares y conciliación de denominadores | | |
| Ancla → ajustes → múltiplo terminal | | |
| FCF normalizado vs flujo de caja efectivo vs FCFF | | |
| EV → capital → precio por acción | | |
| CAGR y P10/P12/P15/P20 con horizonte efectivo | | |
| DCF u otro control en fecha comparable | | |
| Sensibilidades y divergencias entre métodos | | |
| Continuidad y estrés separados, cuando proceda | | |

No asignar probabilidades de escenarios sin metodología validada. Una excepción sobre pares o historia insuficiente debe indicar alcance, motivo, alternativa y dictamen independiente; no omitir el puente económico.

### 9.10.1. Éxito extraordinario

Completar en cada nueva tesis o revisión dentro de 9.10, antes de 9.11. Incorporar el análisis al cuerpo de la web y el PDF. Incluir la fila de resumen y el cálculo en Google Sheets oficial. Enlazar la columna de la tabla directamente al epígrafe de la empresa. Esta sensibilidad sigue separada de Bear, Base, Bull y del plan de la dirección.

| Comprobación | Registro de la tesis |
|---|---|
| Diferencia frente al alcista y al plan | Variable, umbral, año, capacidad, fuente fechada y señal que refutaría la mejora |
| Mecanismo operativo | Volumen, precio, ingresos, márgenes y coste de servir la demanda adicional |
| Financiación y valor por acción | Reinversión, caja mínima, fondos, deuda, derechos, acciones diluidas y múltiplo justificado |
| Contraprueba | Retirar la mejora, mantener el múltiplo y limitar la financiación por separado. Registrar resultados y límites |
| Resultado por fechas | Referencia, divisa, fechas, años efectivos de 9.8, precio sin redondear, CAGR y nota. Sin ponderación |
| Si falta una cifra | Motivo concreto y evidencia que permitiría revisarlo |
| G05 | Celdas en la hoja nativa, web y página PDF, fila y CSV, dictamen y versión |

En el catálogo, una sensibilidad validada lleva juntos `extraordinaryTarget`, `extraordinaryCagr` y `extraordinaryNote`. Si no hay cifra publicable, usar `extraordinaryNote` y `extraordinaryStatus` con `not_modelled` (sin estimar), `pending_review` (sin validar) o `not_applicable` (no aplica). Omitir ambos campos numéricos. No publicar un cero, copiar el Bull ni tomar el extremo de una cuadrícula como sustituto.

### Matriz de entregas del contrato común

Para iniciar una empresa, ejecutar `node scripts/sync_thesis_framework.mjs --skeleton`. El generador devuelve todas las posiciones pendientes en secuencia, con sus responsables y campos. Completar todas las posiciones. Conservar columnas, series, figuras y cálculos según el estándar generado. Para cada posición incluir una referencia de evidencia, su estado, el localizador web y la página del PDF. Especificar el motivo de no aplicación o el registro de la excepción autorizada si procede.

<!-- BEGIN FRAMEWORK_SLOTS -->
**2026-12-15.1** · 13 capítulos, 99 epígrafes, 88 subepígrafes, 154 tablas y 48 gráficas y herramientas visuales.

| Posición | Creación | Entregas en orden | Evidencia y resultado o motivo | Web y PDF |
|---|---|---|---|---|
| 1.1 · Descripción breve de la empresa | G02.01 | Análisis | | |
| 1.2 · Principales magnitudes financieras | G02.05 | `table:summary_metrics` | | |
| 1.3 · Precio, valoración y rentabilidad esperada | G03.09 | `table:scenario_snapshot` · `table:summary_cases` | | |
| 1.4 · Conclusión preliminar | G02.08 | Análisis | | |
| 2.1 · Diagrama Sankey del modelo de negocio | G02.01 | `table:business_flows` · `chart:business_sankey` · `table:sankey_revenue` · `table:sankey_commercial` · `chart:business_sankey_detail` | | |
| 2.2 · Historia y evolución de la compañía | G02.01 | `table:company_milestones` | | |
| 2.3 · Productos y servicios | G02.01 | `table:products_economics` | | |
| 2.4 · Segmentos de actividad y distribución geográfica | G02.01 | `table:geography_mix` · `table:segment_mix` · `chart:revenue_mix` | | |
| 2.5 · Business Model Canvas | G02.01 | `table:canvas_evidence` · `chart:business_canvas` | | |
| 2.6 · Canvas — Alianzas y socios clave | G02.01 | Análisis | | |
| 2.7 · Canvas — Segmentos de clientes | G02.01 | Análisis | | |
| 2.8 · Canvas — Propuesta de valor | G02.01 | Análisis | | |
| 2.9 · Canvas — Canales | G02.01 | Análisis | | |
| 2.10 · Canvas — Relaciones con los clientes | G02.01 | Análisis | | |
| 2.11 · Canvas — Fuentes de ingresos | G02.01 | Análisis | | |
| 2.12 · Canvas — Recursos clave | G02.01 | Análisis | | |
| 2.13 · Canvas — Actividades clave | G02.01 | Análisis | | |
| 2.14 · Canvas — Estructura de costes | G02.01 | Análisis | | |
| 2.15 · Misión, visión y valores | G02.01 | Análisis | | |
| 3.1 · PESTEL — entorno político | G02.02 | Análisis | | |
| 3.2 · PESTEL — entorno económico | G02.02 | Análisis | | |
| 3.3 · PESTEL — entorno sociocultural | G02.02 | Análisis | | |
| 3.4 · PESTEL — entorno tecnológico | G02.02 | Análisis | | |
| 3.5 · PESTEL — entorno ecológico | G02.02 | Análisis | | |
| 3.6 · PESTEL — entorno legal | G02.02 | Análisis | | |
| 3.6.1 · Actualizaciones regulatorias materiales | G02.02 | `table:pestel_factors` · `chart:pestel` | | |
| 3.7 · Tamaño de mercado: TAM, SAM y SOM | G02.02 | `table:market_population` · `table:market_crosscheck` · `table:market_sizing` | | |
| 3.8 · Evolución y perspectivas del sector | G02.02 | `table:industry_history` | | |
| 3.9 · Porter — rivalidad entre competidores | G02.02 | Análisis | | |
| 3.9.1 · Competencia y creación de valor | G02.02 | Análisis | | |
| 3.10 · Porter — poder de negociación de los clientes | G02.02 | Análisis | | |
| 3.11 · Porter — amenaza de nuevos competidores | G02.02 | Análisis | | |
| 3.12 · Porter — amenaza de productos sustitutivos | G02.02 | Análisis | | |
| 3.13 · Porter — poder de negociación de los proveedores | G02.02 | `table:porter_forces` · `chart:porter` | | |
| 3.14 · Análisis individualizado de competidores | G02.03 | `table:market_access` | | |
| 3.14.1 · Posición en la cadena de valor | G02.03 | `table:value_chain` · `table:peer_comparison` | | |
| 3.15 · Cuotas de mercado y posicionamiento competitivo | G02.03 | `table:market_sample` | | |
| 3.15.1 · Límites de comparabilidad | G02.03 | `table:market_share` · `chart:competitive_position` | | |
| 4.1 · Capacidades comerciales | G02.04 | `table:unit_compare` | | |
| 4.1.1 · Límites de las métricas por unidad | G02.04 | `table:commercial_kpis` | | |
| 4.2 · Capacidades técnicas y productivas | G02.04 | `table:productive_capacity` | | |
| 4.3 · Capacidad de innovación e I+D | G02.04 | `table:innovation_investment` | | |
| 4.4 · Recursos humanos y organizativos | G02.04 | `table:human_capital` | | |
| 4.5 · Ventajas competitivas (MOAT) | G02.04 | Análisis | | |
| 4.5.1 · Prueba de durabilidad de la ventaja | G02.04 | `table:moat_evidence` · `chart:moat_map` | | |
| 4.6 · Escalabilidad y poder de fijación de precios | G02.04 | `table:pricing_power` | | |
| 4.7 · Análisis VRIO | G02.04 | `table:vrio_resources` · `chart:vrio` | | |
| 5.1 · Diagrama Sankey de la cuenta de resultados | G02.05 | `table:income_bridge` · `chart:income_sankey` · `table:income_compare` · `chart:income_sankey_annual` · `table:expenses_nature` · `table:payroll_function` · `chart:income_sankey_nature` · `table:cost_drivers` · `chart:income_sankey_nonop` | | |
| 5.2 · Evolución histórica de ingresos y beneficios | G02.05 | `table:income_history` · `chart:revenue_growth` | | |
| 5.3 · Estructura de costes y márgenes | G02.05 | Análisis | | |
| 5.3.1 · Calidad del resultado y recuperación necesaria | G02.05 | `chart:margin_history` · `table:gross_bridge` | | |
| 5.3.2 · Efectos del calendario y normalización | G02.05 | `table:gross_evidence` · `chart:margin_bridge` · `table:margin_cost_history` · `chart:profit_margins` | | |
| 5.4 · Generación de flujo de caja libre | G02.05 | `table:cash_compare` · `table:cash_flow_history` · `chart:cash_conversion` | | |
| 5.4.1 · Conciliación de flujo equivalente y efectivo | G02.05 | `table:equivalent_cash` | | |
| 5.5 · Balance y endeudamiento | G02.05 | Análisis | | |
| 5.5.1 · Compromisos, arrendamientos y divisas | G02.05 | `table:balance_history` · `table:debt_schedule` · `chart:leverage` | | |
| 5.6 · ROIC y tasa de reinversión | G02.05 | `table:capital_adjustment` · `table:roic_history` · `chart:roic_reinvestment` | | |
| 5.7 · Capital circulante | G02.05 | `table:working_capital` | | |
| 5.8 · Dilución y evolución del beneficio por acción | G02.05 | Análisis | | |
| 5.8.1 · Ejecución financiera por acción y remuneración en acciones | G02.05 | `table:cash_per_share` · `table:per_share_history` · `chart:dilution` · `chart:per_share` | | |
| 5.9 · Banderas rojas contables | G02.05 | `table:accounting_flags` | | |
| 6.1 · Análisis individual de los principales directivos | G02.06 | `table:board_composition` | | |
| 6.1.1 · Dirección e incentivos | G02.06 | Análisis | | |
| 6.1.2 · Capacidades y pruebas pendientes | G02.06 | `table:management_evidence` · `table:management_individual` | | |
| 6.2 · Comparación de equipos directivos con competidores | G02.03 | `table:management_peers` | | |
| 6.3 · Trayectoria profesional y reputación | G02.06 | Análisis | | |
| 6.3.1 · Resultados en mandatos previos | G02.06 | `table:prior_mandates` | | |
| 6.3.2 · Evidencia adversa de ejecución | G02.06 | `table:executive_track_record` | | |
| 6.4 · Remuneración e incentivos | G02.06 | Análisis | | |
| 6.4.1 · Conflictos y operaciones vinculadas | G02.06 | Análisis | | |
| 6.4.2 · Exposición económica de los directivos | G02.06 | `table:pay_exposure` · `table:executive_pay` | | |
| 6.5 · Skin in the game y estructura accionarial | G02.06 | Análisis | | |
| 6.5.1 · Incentivos y control | G02.06 | Análisis | | |
| 6.5.2 · Contrapesos y sucesión | G02.06 | `table:ownership_governance` | | |
| 6.5.3 · Participación frente a retribución | G02.06 | `table:stake_pay` | | |
| 6.6 · Cumplimiento histórico de objetivos y guidance | G02.07 | `table:guidance_timeline` | | |
| 6.6.1 · Cronología y evaluación de previsiones | G02.07 | `table:guidance_midpoints` · `table:guidance_record` · `chart:guidance_actual` | | |
| 6.6.2 · Previsión y resultado | G02.07 | Análisis | | |
| 6.6.3 · Revisión del plan estratégico | G02.07 | Análisis | | |
| 6.6.4 · Desviaciones y excepciones | G02.07 | `table:credibility_sales` · `table:credibility_profit` | | |
| 6.6.5 · Política de ejecución y dictamen | G02.07 | `table:direction_verdict` | | |
| 6.7 · Política de asignación de capital | G02.07 | Análisis | | |
| 6.7.1 · Ejecución y asignación | G02.07 | Análisis | | |
| 6.7.2 · Caso de inversión material | G02.07 | Análisis | | |
| 6.7.3 · Evaluación conjunta y diligencia pendiente | G02.07 | `table:acquisition_returns` · `table:capital_allocation` · `chart:capital_allocation` | | |
| 7.1 · Debilidades | G02.08 | Análisis | | |
| 7.2 · Amenazas | G02.08 | Análisis | | |
| 7.3 · Fortalezas | G02.08 | Análisis | | |
| 7.4 · Oportunidades | G02.08 | Análisis | | |
| 7.5 · Matriz DAFO | G02.08 | `table:swot_evidence` · `chart:swot` | | |
| 7.6 · Matriz CAME — corregir, afrontar, mantener y explotar | G02.08 | `table:came_actions` · `chart:came` | | |
| 7.7 · Estrategia empresarial y objetivos | G02.07 | Análisis | | |
| 7.8 · Evaluación crítica de la estrategia de la dirección | G02.07 | `table:strategic_execution` | | |
| 8.1 · Motores de crecimiento | G02.08 | Análisis | | |
| 8.1.1 · Precio, captación e inversión | G02.08 | Análisis | | |
| 8.1.2 · Integración y ventaja competitiva | G02.08 | `table:driver_tests` · `table:growth_drivers` | | |
| 8.2 · Crecimiento orgánico e inorgánico | G02.05 | Análisis | | |
| 8.2.1 · Cambios de perímetro | G02.05 | Análisis | | |
| 8.2.2 · Mezcla de productos y precios | G02.05 | Análisis | | |
| 8.2.3 · Mejora regional y evidencia | G02.05 | Análisis | | |
| 8.2.4 · Puente orgánico y adquirido | G02.05 | `table:growth_bridge` | | |
| 8.3 · Nuevas oportunidades de negocio | G02.08 | Análisis | | |
| 8.4 · Opcionalidades futuras | G02.08 | `table:optionality` | | |
| 8.5 · Catalizadores e indicadores de seguimiento | G02.08 | Análisis | | |
| 8.5.1 · Calendario de reconocimiento | G02.08 | Análisis | | |
| 8.5.2 · Competencia y coste | G02.08 | Análisis | | |
| 8.5.3 · Extraordinarios y acciones | G02.08 | Análisis | | |
| 8.5.4 · Calidad de caja | G02.08 | Análisis | | |
| 8.5.5 · Traducción a escenarios | G02.08 | Análisis | | |
| 8.5.6 · Resultados que cambiarían la decisión | G02.08 | `table:operating_kpi_watch` · `chart:operating_kpis` | | |
| 9.1 · Hipótesis de partida | G03.01 | Análisis | | |
| 9.1.1 · Alcance del cierre | G03.01 | Análisis | | |
| 9.1.2 · Ingresos y unidades | G03.01 | Análisis | | |
| 9.1.3 · Gastos exigidos por el plan | G03.01 | Análisis | | |
| 9.1.4 · Del compromiso a la base | G03.01 | Análisis | | |
| 9.1.5 · Inversión, escala y calidad de caja | G03.01 | Análisis | | |
| 9.1.6 · Presupuesto de coste en el año del plan | G03.01 | Análisis | | |
| 9.1.7 · Horizonte de salida | G03.01 | Análisis | | |
| 9.1.8 · Conciliación de objetivos y escenario central | G03.01 | `table:goal_landing` | | |
| 9.1.9 · Margen requerido y coste por unidad | G03.01 | `table:cost_path` · `table:guide_link` · `table:valuation_inputs` · `table:direction_effect` · `chart:direction_path` | | |
| 9.2 · Proyecciones financieras a cinco años | G03.02 | `table:operating_path` · `table:margin_drivers` | | |
| 9.2.1 · Del resultado ajustado a efectivo | G03.02 | Análisis | | |
| 9.2.2 · Periodo de enlace | G03.02 | Análisis | | |
| 9.2.3 · Criterio contable y proyección | G03.02 | `table:earnings_bridge` · `table:investment_bridge` · `table:projected_income` · `table:projected_cash_balance` · `chart:scenario_fundamentals` · `chart:scenario_margin` · `chart:scenario_fcff` | | |
| 9.3 · Necesidades de inversión y financiación | G03.04 | Análisis | | |
| 9.3.1 · Calendario de obligaciones | G03.04 | Análisis | | |
| 9.3.2 · Otros compromisos | G03.04 | Análisis | | |
| 9.3.3 · Capital externo condicionado | G03.04 | Análisis | | |
| 9.3.4 · Coste y dilución | G03.04 | Análisis | | |
| 9.3.5 · Límite de continuidad | G03.04 | `table:funding_path` · `table:funding_caps` · `table:financing_projection` · `table:first_shortfall` | | |
| 9.4 · Análisis histórico de múltiplos | G03.05 | Análisis | | |
| 9.4.1 · Divergencia entre negocio y cotización | G03.05 | `chart:sales_price_indexed` · `chart:operating_scale` | | |
| 9.4.2 · Evolución histórica de múltiplos | G03.05 | `chart:sales_multiple_overlay` · `chart:operating_market` · `chart:sales_cash_ltm` | | |
| 9.4.3 · Justificación económica de la divergencia | G03.05 | `chart:operating_conversion` · `chart:cash_multiple_ltm` · `chart:cash_price_divergence` | | |
| 9.4.4 · Referencias de valoración | G03.05 | `table:sales_market_history` · `table:multiple_distribution` · `table:multiples_history` · `chart:historical_multiples` · `table:operating_kpis` · `table:operating_ltm` · `table:cash_market_history` · `table:peer_context` | | |
| 9.4.5 · Dictamen sobre el gap | G03.05 | `table:market_verdict` | | |
| 9.4.6 · Selección del múltiplo terminal | G03.06 | `table:terminal_evidence` · `table:terminal_path` · `table:cash_choice` | | |
| 9.4.7 · Sensibilidad y condiciones de invalidación | G03.07 | `table:cash_exit_sensitivity` · `table:cash_trace` · `table:cash_ev` | | |
| 9.5 · Valoración por múltiplos | G03.06 | `table:price_claims` | | |
| 9.5.1 · Derechos, financiación y precio | G03.06 | `table:dilution_alternative` · `table:rights_cover` · `table:value_bridge` · `table:revision_comparison` · `table:multiple_valuation` · `table:sales_crosscheck` · `table:official_exit` · `table:price_reconciliation` | | |
| 9.6 · Descuento de flujos de caja (DCF) | G03.08 | Análisis | | |
| 9.6.1 · Contraste independiente por activos | G03.08 | `table:dcf_path` · `table:dcf_check` · `table:dcf_valuation` · `table:peer_cash_check` | | |
| 9.7 · Escenarios Bear, Base y Bull | G03.07 | `table:plan_test` · `table:scenario_comparison` | | |
| 9.8 · Precios objetivos y CAGR | G03.09 | `table:return_bridge` · `table:path_steps` · `chart:scenario_targets` · `chart:scenario_total_return` · `table:price_cagr` · `chart:scenario_paths` | | |
| 9.9 · Margen de seguridad y precios de entrada | G03.09 | `table:entry_grid` · `chart:entry_price` · `table:entry_thresholds` | | |
| 9.10 · Análisis de sensibilidad | G03.07 | Análisis | | |
| 9.10.1 · Éxito extraordinario | G03.07 | `table:success_cases` | | |
| 9.10.1.1 · Qué tendría que ocurrir | G03.07 | `table:success_operations` | | |
| 9.10.1.2 · Cómo se financia el crecimiento | G03.07 | `table:success_cash` · `table:success_funding` | | |
| 9.10.1.3 · Del flujo al precio de salida | G03.07 | Análisis | | |
| 9.10.1.4 · Qué puede hacer fallar el escenario | G03.07 | `table:success_stress` | | |
| 9.10.1.5 · Fuentes y reproducción | G03.07 | Análisis | | |
| 9.10.2 · Sensibilidad operativa y alternativas frente al plan directivo | G03.07 | `table:plan_refutation` | | |
| 9.10.3 · Sensibilidad al rendimiento de la reinversión | G03.07 | `table:ronic_test` · `chart:reinvestment_sensitivity` | | |
| 9.10.4 · Pruebas de resistencia operativa y financiera | G03.07 | `table:resilience_cases` | | |
| 9.10.5 · Sensibilidad al FCF y al múltiplo de salida | G03.07 | `table:sensitivity_grid` · `chart:valuation_sensitivity` | | |
| 9.10.6 · Sensibilidad del DCF al WACC y al crecimiento perpetuo | G03.07 | `table:dcf_grid` | | |
| 9.10.7 · Implicaciones para la tesis y condiciones que modificarían la conclusión | G03.07 | Análisis | | |
| 9.11 · Alfa histórico y rentabilidad relativa | G03.05 | `table:alpha_history` · `chart:relative_total_return` · `chart:rolling_alpha_beta` | | |
| 9.12 · Fuentes de alfa potencial | G02.08 | `table:excess_return` · `table:alpha_thesis` | | |
| 10.1 · Datos de partida y fuentes | G01.01 | `table:input_registry` | | |
| 10.1.1 · Cálculos y alcance de comparaciones de precios | G01.01 | `table:price_inputs` | | |
| 10.1.2 · Cálculos de dirección e incentivos | G01.01 | `table:management_inputs` | | |
| 10.2 · Fórmulas utilizadas | G03.10 | `table:formula_registry` | | |
| 10.3 · Justificación de hipótesis | G03.01 | `table:assumption_register` | | |
| 10.4 · Desarrollo reproducible de los cálculos | G03.10 | `table:equity_audit` · `table:native_comparison` · `table:calculation_reconciliation` | | |
| 11.1 · Riesgos estructurales y coyunturales | G02.08 | Análisis | | |
| 11.1.1 · Riesgos materiales y condiciones de revisión | G02.08 | `table:risk_review` · `table:risk_register` | | |
| 11.2 · Tesis bajista y argumentos contrarios | G04.01 | `table:contrarian_case` | | |
| 11.3 · Indicadores de alerta | G02.08 | Análisis | | |
| 11.4 · Condiciones de invalidación | G02.08 | `table:invalidation_rules` | | |
| 12.1 · Informes oficiales | G01.03 | Análisis | | |
| 12.1.1 · Estudios de negocio | G01.03 | Análisis | | |
| 12.1.2 · Fuentes públicas primarias | G01.03 | Análisis | | |
| 12.1.3 · Reproducción de la valoración vigente | G01.03 | Análisis | | |
| 12.1.4 · Reproducción de ediciones anteriores | G01.03 | Análisis | | |
| 12.1.5 · Fuentes y evidencias reproducibles | G01.03 | `table:source_groups` | | |
| 12.1.6 · Referencias | G01.03 | `table:document_index` | | |
| 12.2 · Conferencias de resultados | G01.07 | Análisis | | |
| 12.2.1 · Evidencia histórica adicional | G01.07 | Análisis | | |
| 12.3 · Presentaciones a inversores | G01.06 | Análisis | | |
| 12.4 · Fuentes sectoriales | G02.02 | Análisis | | |
| 12.5 · Calendario de próximos acontecimientos | G01.11 | `table:event_calendar` | | |
| 13.1 · Evaluación de la calidad del negocio | G02.08 | Análisis | | |
| 13.2 · Evaluación de la oportunidad bursátil | G03.09 | Análisis | | |
| 13.3 · Conclusión definitiva | G05.06 | Análisis | | |
| 13.4 · Historial de actualizaciones | G01.02 | `table:revision_history` | | |
<!-- END FRAMEWORK_SLOTS -->

## I. Omisiones y cambios

| issue_id | Hallazgo | Evidencia | Materialidad / motivo | Acción | Puerta afectada | Estado |
|---|---|---|---|---|---|---|

| Afirmación o cálculo anterior | Nueva versión | Evidencia / motivo | Efecto en conclusión | Fecha |
|---|---|---|---|---|

## J. Dictámenes independientes

| Puerta | Versión revisada | Revisor independiente | Pruebas y evidencia | Reservas delimitadas | Dictamen y fecha |
|---|---|---|---|---|---|
| G01 Documentación | | | | | Pendiente |
| G02 Negocio, dirección y competencia | | | | | Pendiente |
| G03 Valoración y números | | | | | Pendiente |
| G04 Omisiones y revisión adversarial | | | | | Pendiente |
| G05 Informe y publicación | | | | | Pendiente |

La ratificación debe ser secuencial y estar vinculada a contenido concreto. Un agente autor no completa la columna de dictamen como aprobador de su propio análisis.

## K. Recibo de publicación

| Comprobación | Resultado observado / evidencia |
|---|---|
| Versión aprobada y versión servida | |
| Datos / modelo público accesibles | |
| Trece capítulos y subepígrafes, orden y contenido | |
| Marco común: dos Sankey, herramientas estratégicas, MOAT, alfa, cinco gráficas de ventas, precio, múltiplos y caja con datos y sensibilidades (9.4), tablas mínimas (incluidas las dos de dirección), gráficas, ubicación exacta, columnas, localizadores web/PDF, datos y excepciones autorizadas (`framework_coverage`) | |
| Registro numérico y apariciones conciliados | |
| Prosa justificada en móvil, escritorio y PDF descargado, con la última línea libre. Comprobar ambos márgenes de cada una de las dos columnas en los trece capítulos impresos y en web de escritorio y distinguir las referencias y los cálculos separados | |
| Los seis desarrollos PESTEL incluyen transmisión al negocio e indicadores de seguimiento tanto en web como en PDF | |
| Prosa de los bloques de cálculo en dos columnas y LaTeX, tablas y figuras de ancho completo sin recortes | |
| PDF completo revisado, títulos con sus tablas y figuras con sus pies, y paridad con web | |
| Enlaces de fuentes y descargas | |
| Fecha, reservas y estado visibles | |
| Navegación desde tabla a tesis | |

## L. Migración de versiones anteriores

| Tesis / versión histórica | Dictamen anterior y alcance | Estándar ahora evaluado | Cobertura nueva | Lagunas | Revisión necesaria |
|---|---|---|---|---|---|

Conservar los capítulos vacíos con un aviso preciso. Registrar una aprobación histórica sin transformarla en aprobación del nuevo estándar. La aplicación automática del contrato debe acreditarse por código y pruebas observadas; esta plantilla no la activa por sí sola.

## Entrega de la valoración por empresa

La lectura HTML es pública. Cada tesis completa tiene dos enlaces privados en Drive con permiso exclusivo de la cuenta propietaria de IDEA LAB. La web muestra el PDF y el libro de valoración de la misma empresa. Una ficha de seguimiento sin modelo dispone de su PDF. Se conserva el corte original, la unidad y el estado de revisión. Las copias históricas no adquieren la certificación de un marco posterior.

1. En G01 registrar la fecha de estudio y los periodos contables, las fuentes primarias y la unidad de cada magnitud. En G02 relacionar cada hipótesis material con una sección del mapa de Metodología y con la celda, el control o la decisión a la que afecta.
2. En G03 entregar la hoja nativa de Google Sheets cumplimentada. Incluir resultados históricos, acciones, tres definiciones de flujo, deuda, capital, retorno incremental, cinco ejercicios proyectados, escenarios adverso, central y favorable, múltiplos comparables, contraste por descuento de flujos, paso al accionista y sensibilidad. Explicar cada excepción sectorial y toda ausencia material. No importar el objetivo como si fuera el resultado de una fórmula.
3. Utilizar la base privada de cálculo de IDEA LAB. Usar sus mismas fórmulas de referencia para resultados, flujo, múltiplos y rentabilidad. Conservar los archivos fuente de aprendizaje por separado. La entrega de MIDAS está libre de referencias formativas de terceros en instrucciones, propiedades, mensajes de validación, hojas ocultas, imágenes, fondos y notas. Conservar las fuentes financieras. Mantener el orden de las catorce hojas, los siete gráficos, la protección y los cálculos nativos. Rellenar los estados y las hipótesis editables por empresa. Identificar LTM, históricos y proyecciones, alcance y fuente. En 4.Valoracion distinguir el contraste EV/FCF (fila 32), el promedio (36) y el valor de tesis (39). Conciliar este último, mediante fórmulas, en 7.TIKR_IS, filas 60–77. Dejar sin aplicar múltiplos sin base defendible. Diferenciar cálculos nativos, previsiones auxiliares y modelo de la tesis, con reservas por datos ausentes. Conservar los tres escenarios, los retornos, niveles de entrada al 10 %, 12 %, 15 % y 20 %, descuento y controles del informe en el expediente de apoyo, sin sustituir el archivo original. Nunca alojar los libros privados en el sitio.
   - La columna K de 4.Valoracion anualiza cada precio futuro sobre B21 a cinco años. En K39 utilizar la fórmula de K32 sustituyendo únicamente F32 por F39, cuando F39 sea una salida a cinco años. Para un valor a fecha de análisis o un horizonte incompatible, explicar la excepción y dejar la comparación sin calcular. K36 solo promedia K31 a K35. El objetivo de cada emisor se justifica en 7.TIKR_IS, E67, y se vincula en F39. A40 enlaza al cálculo y A78 regresa a F39. Mantener el rótulo de A32 idéntico al de la búsqueda de H24 para que funcionen margen, potencial y precio de entrada.
   - Conservar las hipótesis editables de cada emisor. Explicar cualquier diferencia entre el objetivo de la fila 32 y el de la 39. Separar el efecto del flujo, deuda y caja, derechos y acciones, y aislar por último el efecto de las fechas. La celda E67 se adapta a cada empresa.
   - En la copia privada de trabajo, comprobar el recálculo efectivo mediante cambios reversibles en Google Sheets. Cambiar precio y múltiplos por separado, verificar los datos de las series de gráficos y contrastar el archivo de entrega tras abrirlo de nuevo. Registrar las diferencias de conversión de otros visores.
4. En G04 contrastar rentabilidad, continuidad, financiación, incentivos, capacidad de reinversión y dilución. Justificar una eventual condición de empresa pilar por separado del precio exigido. En G05 un revisor independiente compara el modelo con el informe, recalcula las fórmulas, comprueba los gráficos, los párrafos justificados y las ecuaciones en web y PDF. Registrar las reservas sin reclasificar una reconstrucción parcial como modelo completo.
5. Conservar localmente el PDF y su huella, la referencia nativa y la evidencia del recálculo. Verificar la huella y el tamaño del PDF, el tipo de la hoja y los permisos de ambos en Drive antes de registrar sus destinos en THESIS_DOWNLOADS. Comprobar la denegación sin sesión y el acceso de la cuenta autorizada. Repetir al cambiar los archivos o sus permisos.
6. El sitio de publicación y los artefactos de previsualización excluyen binarios de las tesis. La impresión temporal en integración continua permite comprobar la maquetación. La verificación de la copia exacta de HIMS requiere MIDAS_HIMS_PRIVATE_PDF en el entorno privado. Los controles públicos no consultan los permisos de la cuenta ni sustituyen la comprobación en Drive.

La guía de Metodología y el catálogo de 99 epígrafes son el mapa común de interpretación. Las ediciones históricas que solo conservan agregados identifican las cifras importadas y los tramos que no pueden reconstruirse, en lugar de suplirlos con cifras hipotéticas.

## Registro de selección previa al precio · 9.4.2

En el bloque de G05 de caja, además de las siete referencias, registrar estos campos con localizadores verificables.

| Campo | Evidencia mínima |
|---|---|
| selection_inputs | Serie, corte, régimen, unidad de caja, hipótesis, perímetro y fuentes de 9.1 a 9.3 |
| persistence_evidence | Parejas homogéneas por horizonte, prueba de duración, dispersión, razón de exclusión y contraste inverso |
| economic_bridge | Método, inversión, transición o caja recurrente, deuda, derechos y precio reproducido antes de consultar el precio previo |
| independence_test | Resultado al borrar o alterar la valoración previa, y prueba de variación de un dato económico |
| reconciliation | Precio anterior y fecha, revisión, variación, explicación, reservas, decisión de promoción, ubicaciones exactas en web, PDF y Google Sheets |

El estado de cada puerta se vincula al contenido por huella y emisor. G03 y G04 deben volver a revisarse cuando el mecanismo de selección cambie.

## Plantilla 2026-12-13.3 · Trazabilidad de las operaciones

Una fila por evento, hipótesis material o ensayo. Conservar identificador y periodo hasta el resultado. Declarar moneda, unidad y fecha de publicación en cada serie.

| Registro | Campos obligatorios |
|---|---|
| G01 · Fuente | Emisor, versión, hora, localizador, perímetro, definición, fecha de primera divulgación, cierre posterior y comparativo posterior |
| G02 · Ejecución | Rango inicial y actualizaciones, centro, extremos, realizado, tres desviaciones, plan plurianual, explicación contrastada, sesgo y límites |
| G02 · Operación | KPI específico, datos orgánicos y adquiridos, puente precio y volumen, margen, causa, duración, caja y evidencia que lo invalidaría |
| G03 · Hipótesis | Fuente → driver → año → escenario → fórmula → celda → valoración, motivo y diferencia respecto al rango de dirección |
| G03 · Salida | Cuatro casos, curva de reinversión, pares, tasa, crecimiento y retorno marginal, puente de financiación, dilución y contraste DCF |
| G04 · Rival | Retirada de mejora o capital, sensibilidad, caja mínima y límite de continuidad, riesgo contado una sola vez, conclusión |
| G05 · Control | Modelo y libro, cambio de guía, KPI y coste frente a control inerte de objetivo previo, resultado antes y después, versión y hashes |
| G05 · Entrega | Anclas y páginas de cada fila del catálogo, recibo privado, prueba anónima, fuente pública, versión en seguimiento y verificación real |

Libro de cálculo. Mantener las fórmulas del original en sus hojas. En la ampliación operativa separar evidencia, entradas editables, proyecciones, liquidez, transición, sensibilidad, conciliación y controles. E67 y F39 contienen el resultado específico del accionista. K39 aplica la misma raíz a cinco años que el original. Informar por separado el rendimiento por fechas. Adaptar los factores de empresa sin copiar el crecimiento, tasa, márgenes o financiación de HIMS.

Antes de entregar, bajar el límite de emisión hasta agotar al menos un caso y repetir sin acceso al capital requerido. Si la empresa no alcanza el mínimo de liquidez dentro de las condiciones simuladas, mostrar «Sin fondos» en el precio de continuidad y en todos sus resultados dependientes, incluidos escenarios, CAGR y entradas. Conservar visible el déficit y la comparación nativa. Una recuperación en reestructuración requiere un modelo propio. Comprobar el tipo de cada resultado tras regenerar la caché del libro. Las marcas N/M y N/D son texto.

## 9.4.4 · Registro de compromisos y diferencias · 2026-12-14.1

Completar antes del precio para cada objetivo vigente. Con historial favorable iniciar también la Base plurianual desde el plan. Registrar condiciones de cumplimiento y medir la diferencia de forma simétrica. Si se mantiene la cifra, mostrar cero y justificar la capacidad.

| ID | Fuente y fecha | Periodo y perímetro | Definición y unidad | Tipo y referencia | Plan anterior y resultado | Elegibilidad y reserva |
|---|---|---|---|---|---|---|
| | | | | | | |

| ID del objetivo | Factor económico | Volumen × coste o fórmula | Diferencia firmada | Evidencia favorable | Evidencia adversa | Prueba de reversión | Celda y fuente |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

| Ventana comparable | Margen de partida | Margen reciente | Temporal identificado | Cota condicional | Residuo sin identificar | Presión persistente estimada y prueba |
|---|---|---|---|---|---|---|
| | | | | | | |

| Meta | Plan | Suma de diferencias | Base | Resto inexplicado | Caja y fondos | Dilución | Efecto al alza y a la baja |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

En el libro separar los datos editables de la matriz de operaciones, la conciliación firmada y los controles. Fallar si el plan deja de estar vigente, queda diferencia sin atribuir o la liquidez no alcanza. Conservar la comparación nativa. Adjuntar las cinco revisiones, incidencias y comprobaciones de entrega por versión.

En la cobertura de una nueva versión, registrar en `plan_review` las referencias de ejecución (`history`), vigencia y alcance (`scope`), deterioro por ventanas (`cause`), sensibilidad simétrica (`countercase`) y entrega (`delivery`). Para cada meta con historial favorable, incluir en `goals` el identificador, objetivo, valor central, fuente, periodo y lista de ajustes con signo, prueba favorable, contraria y condición de revisión. Si falta un plan utilizable, explicar el fundamento de la vía alternativa y sus condiciones de revisión. Las metas y los ajustes de otra empresa nunca se heredan.

Contrato de `plan_review`. En `eligible` indicar si el historial permite partir del plan. Para cada meta se exigen `id`, `source`, `period`, `unit`, `target`, `base`, `movements` y las pruebas `up` y `down` con el resultado antes y después de mover esa meta. Cada movimiento incluye `id`, `formula`, `amount`, `support`, `challenge` y `review`. Si el historial no es elegible, cumplimentar `reason`, `alternative` y `reopen`.


### Ficha de conclusión de 9.4

Al terminar las cuatro primeras unidades de lectura, consignar: intervalo y fuente; crecimiento de ventas, unidad operativa y precio; compresión de múltiplos y efecto de títulos; calidad de caja; histórico válido, referencia y EV/ventas implícito a salida con puente comparable; evidencia favorable y adversa; conclusión condicionada; efecto en G03 y prueba que reabre la elección. La plantilla web muestra todos los epígrafes pendientes sin datos simulados. Las siete unidades se detallan en el estándar editorial; el PDF conserva las versiones aprobadas hasta una entrega nueva.

## Adenda obligatoria de G05.04 para ediciones completas

| Prueba | Evidencia y resultado |
|---|---|
| Archivos de la edición | Empresa, fecha, huellas de web, PDF, ficha, CSS y lector, versión de plantilla |
| Portada | Una página A4, cinco destinos contrastados con el índice, misma referencia, decisión, objetivos y fechas |
| Geometría | Dos columnas justificadas en los trece capítulos, medianil de 6 mm y una columna en móvil |
| Identidad | Cabecera, cuatro marcas y folio con total en todas las páginas, firma en cada panel |
| Tablas y fórmulas | Encabezados y filas alineados, magnitudes legibles, ecuaciones con fuente LaTeX y lectura manual de casos densos |
| Valoración | Tablas oficiales de 9.5, definición del flujo, conciliación por acción, reserva explicada y hoja de cálculo |
| Revisión y entrega | Dictamen independiente, reservas, huella de lectura, ruta de registro, comprobación del paquete y de producción |

### G05.04 · Paridad de componentes gráficos con HIMS

Comprobar el resultado visible, no solo el catálogo ni la firma. Los seis paneles de 2.1 y 5.1 se generan mediante scripts/midas_sankey.py, con datos trazables y la geometría, tipografía y semántica cromática comunes de HIMS. HIMS fija identidad visual (paleta, tipografía, proporciones, jerarquía y legibilidad), no categorías, número de ramas ni topología. Elegir por período el desglose económico publicado más informativo, granular, mutuamente excluyente y conciliable (productos o servicios antes que geografía cuando exista suficiente detalle); justificar base, cobertura y residuales, sin inventar datos. Mantener clientes, oferta, distribución y monetización separados de flujos monetarios y desgloses geográficos/segmentos como vistas alternativas. En 5.1 representar en un mismo flujo continuo ingresos por origen, bruto, coste de ventas, EBIT, gastos funcionales, resultados no operativos, impuestos y neto cuando los signos lo permitan; usar conciliación firmada separada si hay pérdidas, saldos negativos o créditos fiscales que impidan bandas no negativas. La vista complementaria del puente no sustituye al flujo integral cuando sea posible. No sumar gastos por naturaleza y por función, no convertir pérdidas en ingresos ni inventar desgloses. Las bandas mantienen una escala lineal por panel. El contrato rechaza cualquier SVG alternativo o alterado, aun cuando conserve la firma y posición correctas. Comprobar texto, escalas, cortes, contraste y legibilidad en pantalla y en el PDF final. Para cada otra familia gráfica cotejar explícitamente con su posición HIMS, documentar las diferencias necesarias por datos o sector y guardar la inspección comparativa independiente. Una diferencia editorial injustificada obliga a corregir antes de publicar; no basta con copiar CSS o cabecera. La comprobación contractual automática de Sankeys no equivale por sí sola a una inspección visual de las demás familias.

Una adenda limitada a un componente conserva los demás dictámenes y declara el alcance y las lagunas concretas; no se confunde con una homologación de todas las figuras de la edición.

### Figuras completas y lectura del PDF · 20/12/2026

Generar la edición con la capa de impresión común de `scripts/thesis_identity.py`. Cada figura de un panel debe conservar en un folio el rótulo, el gráfico y el pie. El único `h4` inicial directo de una figura registrada identifica el gráfico y no lleva un identificador de epígrafe. Los encabezados estructurales mantienen su posición declarada.

Antes de sustituir el PDF, ejecutar `scripts/g05_editorial.py --inspect RUTA_HTML --ticker SIMBOLO --pdf RUTA_PDF` sobre el archivo impreso real. Guardar el mapa de páginas de las figuras y las huellas de ambos inventarios. `print_inventory` y `verified_extraction` en `scripts/thesis_contract.py` cotejan el texto visible en orden, incluidas las etiquetas SVG. Se excluyen únicamente los títulos y descripciones internos de accesibilidad del SVG. Una tabla continuada puede repetir su cabecera al inicio del folio siguiente. El control rechaza celdas alteradas, rótulos separados del gráfico, páginas incorrectas y elementos sin declarar.

## 9.4.7 · Simetría del crecimiento

Añadir a cada expediente el registro de crecimiento del protocolo. Guardar la decisión fechada de G02 y su huella antes de recalcular, la matriz anual, fuentes con fecha de disponibilidad, referencias de HTML, PDF y hoja, ensayos de ida y vuelta y cinco dictámenes. En cada fila separar dato, decisión y cálculo. Registrar el motivo específico si una alternativa o un horizonte carecen de observaciones comparables.

En `calculos.json`, objeto `growth`, registrar version 9.4.7, ticker, cutoff, decision y decision_sha256, status (conditional o supported), series y tests. Cada serie identifica driver, unit, source, available, mechanism, counter, duration, trigger, review y rows. Cada fila contiene año, nivel, incremento, tasa y cambio de tasa (null si no hay base positiva). Partir de dos niveles de referencia y cubrir todos los años hasta el horizonte. Indicar baseYear y periodo de cierre en horizon. Detallar las alternativas constant_rate y constant_delta y las pruebas lower, upper con su magnitud común, variable y efecto. Repetir por cada impulsor material. Incluir pruebas adicionales de margen y duración y diferencias contra la versión previa. La huella del archivo se incorpora en files del recibo firmado. Usar scripts/thesis_growth.py desde G05 antes de publicar y revisar el contenido de manera independiente. La plantilla incluye los controles de la edición 9.4.7 de PLTR como ejemplo de implementación.

## G05.04 · Acta documental independiente · 21/12/2026

Obligatoria en cada tesis nueva o revisada. Registrar emisor, edición, autor, revisor independiente, fecha, alcance, expediente anterior y correcciones. Para cada fila guardar resultado, evidencia privada y su SHA-256. Una fila pendiente, rechazada o sin prueba bloquea la publicación. Repetir el control si se modifica cualquier archivo de la entrega.

| Clave | Evidencia verificable | Dictamen y huella |
|---|---|---|
| hims | Comparación visual con el archivo HIMS y justificación de las familias del emisor | Pendiente |
| desktop | Cabecera, ficha, secciones, enlaces, grupos, formatos y legibilidad en escritorio | Pendiente |
| mobile | Lectura, apertura y navegación sin recortes en móvil | Pendiente |
| search | Búsqueda positiva, sin resultados, alias y restauración de grupos y recuentos | Pendiente |
| index | Correspondencia con 12.1 y 9.4, originales, complementos, fechas, títulos y destinos sin duplicar | Pendiente |
| print | Páginas reales tras la conclusión, familias completas, códigos, formatos y destinos del PDF | Pendiente |
| permissions | Enlaces públicos y denegación anónima de documentos privados | Pendiente |

Guardar la salida de `--inspect` en `editorial.archive` con `index` y `print`. Incorporar al recibo `archive_review` con estado `status` igual a `PASS`, la huella del dictamen independiente G05 en `review`, la huella del índice en `index`, las de los archivos en `web` y `pdf` y las siete huellas en `evidence`. El dictamen documental se separa de las reservas económicas. Archivar el cotejo del paquete de publicación y de la entrega servida en G05.07.

El generador recibe el índice con `index_rows` y un manifiesto con `groups` (familias), `labels` (familia y título por primer código de cada destino), `sources` (usos de valoración y sus códigos), `permissions` y, si procede, `supplement` (código, título y URL adicional). Los alias y formatos se derivan de los originales. Conservar el manifiesto en el lector. El revisor contrasta las clasificaciones, los formatos y los enlaces con las fuentes originales.

## G02.02 · Registro sectorial · G02.02/2026-12-26.2

Para cada tesis nueva o revisada añadir `sector` al mismo `calculos.json` que contiene `growth`. El ejemplo sintético ejecutable está en `scripts/test_thesis_sector.py`. No copiar sus importes. Se mantiene la estructura de 9.4.7.

1. **Antes de calcular.** Elaborar `plan` con version G02.02/2026-12-26.2, ticker, asOf (fecha de investigación), baseYear (base de growth o el año anterior), horizon, sources y businesses. Ejecutar `python3 scripts/thesis_sector.py --plan plan.json`. Conservar la huella resultante tanto en sector.plan_sha256 como dentro del texto de growth.decision, antes de calcular decision_sha256. Guardar evidencia temporal independiente del cierre de G02. La huella comprueba identidad, no demuestra por sí sola el orden temporal.
2. **Evidencia.** sources usa los ID de 12.1 con available (fecha ISO), locator y finding. Cada entrada de businesses, con clave estable, identifica driver de ingresos netos, market, phase, change, competition, exclusions, capture, capacity, basis, counter, trigger, review, exit, down, up y refs de la previsión. Explicar singleSourceLimit si solo hay una referencia. history contiene period, observation y refs para cada fila histórica. Ante datos ausentes, registrar el período, la búsqueda y la limitación en esa misma posición.
3. **Mercado congelado.** En cada negocio, mode vale value, volume o bounds. outlook recorre cada year desde baseYear hasta horizon. Para valor y volumen registrar total y accessible por año en marketUnit y, si procede, priceUnit. Si la cuota carece de base, usar bounds con gap, boundMethod y los límites monetarios low y high. Un intervalo 0–0 anterior al horizonte solo se admite con zeroReason en outlook, por ejemplo durante la etapa precomercial. Exigir estado conditional y justificar el rango. Si resulta imposible acotar, suspender la salida y volver a investigación.
4. **Conciliación.** En sector, consolidated identifica la serie de ingresos agregados de growth, y otherDrivers asigna a cada serie restante ajena a la suma de ingresos un motivo individual. Un único negocio puede coincidir con el total. paths por negocio lleva margin, investment, cash, mix y rows anuales. Repetir year y los datos de outlook junto a sales de la serie en la misma moneda y escala. En volumen incluir units y price. En ambos métodos de cuota indicar share como fracción, flat como ventas a cuota inicial y captureDelta como sales menos flat. En bounds usar calculation con los operandos del rango y omitir cuota y estimación a cuota constante.
5. **Pruebas.** sector.exit identifica metric (EV/Sales para valor de empresa sobre ventas), unit, selection, persistence y doubleCount. Para otra métrica explicar conversion desde el presupuesto. En base, lower, upper y repriced incluir reason, basis, multiple, bridge con signo, shares y price. Precio = (basis × multiple + bridge) / shares. Mantener múltiplo en lower y upper, variando la base de actividad. Una prueba lateral suspendida requiere suspended con motivo y precio ausente o nulo. Repriced solo cambia el múltiplo. Conservar los ensayos adicionales de 9.4.7.
6. **Continuidad.** sector.revision guarda scope, changes y recheck. Vincular previous a la ruta del recibo anterior dentro de research y receipt a su SHA-256. Para toda fuente retirada o modificada del registro anterior dejar su ID en reconciled con reason. Solo la primera incorporación sin recibo compatible usa first igual a true. Conciliar por revisión humana los hechos de ediciones sin registro sectorial y los posibles cambios de identificador. No perder hechos publicados aunque se reutilice el capítulo.
7. **Lectura.** Marcar las filas correspondientes de industry_history, market_sizing y market_share con `data-sector` igual a la clave de negocio. Repetir el atributo en una fila, párrafo o elemento de lista dentro de 9.1 y otro de 9.4. Marcar con `data-sector-sales` y la misma clave una única celda o tramo de texto (td o span) con las ventas netas del negocio al horizonte en 9.1. En 3.8 coinciden el período, tamaño y fuentes históricas con history. Al horizonte usar el año de salida, tamaño numérico del mercado total, estado «Proyección» o «Estimación» y referencias separadas por espacios. Para bounds usar «Intervalo» y tamaño bajo–alto en moneda de ventas. En 3.7 reproducir total, accesible y unidad. En 3.15 expresar la cuota en fracción y escribir «fracción» en la unidad. Si falta el denominador, usar N/D en mercado accesible y cuota. Las celdas que se recalculan admiten coma o punto decimal, hasta ocho decimales y sin separador de miles. Mostrar la unidad aparte.
8. **Auditoría.** Ejecutar `python3 scripts/thesis_sector.py --candidate directorio` sobre entrega.json, calculos.json e index.html. La inspección privada G05 guarda la huella de sector en editorial.sector. En el recibo incluir sector_review con status PASS, sector igual a esa huella, G02, G03, G04 y G05 iguales a las respectivas huellas de revisión, challenge, evidence y limits. Vincular calculos.json en files. La auditoría de origen y G05 del paquete servido rechazan un registro ausente, incoherente o desvinculado. `python3 scripts/thesis_sector.py --registry` informa del alcance por edición. Los recibos ya congelados mantienen únicamente su alcance anterior.

### Especificación del múltiplo sectorial y de la prima

El caso sintético completo de `scripts/test_thesis_sector.py` documenta nombres y fórmulas. Usar precisión completa en cálculo, porcentajes como fracción y registros positivos normalizados a la misma métrica. No elegir una métrica que exija utilizar beneficios negativos. Una estimación independiente de sector se comprueba con `python3 scripts/thesis_sector.py --benchmarks estudio.json`, un subconjunto del plan con version, asOf, horizon, ticker, sources, businesses y valuation. Esta comprobación aislada no aprueba la candidatura. Los controles de plan, cálculo, lectura, firma y publicación se encadenan para la tesis completa.

1. En `plan.valuation` declarar metric, period (FY de salida, LTM, NTM o spot para saldos), definition, horizon y groups. Asignar a cada negocio del plan una clave benchmark de groups. La comparación debe expresarse en una unidad común. Convertir métricas nativas con una conciliación explícita. Definir por grupo universe, exclusions, adoption, technology, analogues, selection, bias, limits, counter, trigger y review. Tipo type direct o proxy, en el segundo caso declarar gap y transfer y mantener growth.status conditional.
2. En history y current aportar listas de issuer, date ISO, metric, period, multiple y source del índice. Una observación actual por firma y una por fecha histórica. La fecha es la sesión observada. Registrar disponibilidad y localizador de cada dato en sources. Excluir el propio emisor en ambas muestras. Calcular historyMedian y currentMedian como mediana de las medianas de cada firma. Explicar cualquier valoración ponderada alternativa. Si el agregado disponible sustituye a una muestra no accesible, identificarlo como proxy y limitar las conclusiones.
3. En cases del grupo documentar low, central y high con growth, margin, investment, cost, years, reason, mechanism y refs. Explicar las bases de los cuatro ratios y la duración de la ventaja. El campo anchor indica history o current. Reconstruir multiple como mediana del ancla por (1 + adjustment). Documentar por separado el estimador y el origen del ajuste, incluido cero. La identidad por sí sola no acredita una predicción. Guardar evidencia del cierre previo a calcular el precio. Cambiar estas entradas invalida la huella de G02.
4. En `sector.relative` repetir metric, period y horizon. Incluir contrary, refutation, decision, doubleCount y review. En businesses de relative registrar basis de cada negocio, las ventas externas del horizonte para EV/Sales o una conversion justificada para otra métrica. En sus cases low, central y high declarar premium, multiple, reason, advantage, risk, falsifier y refs. El múltiplo de cada negocio es el múltiplo futuro de su sector por (1 + premium).
5. En relative.cases por supuesto guardar sector, premium, multiple y price del grupo. Ponderar ambos múltiplos por las bases de salida del escenario central. La prima agregada es el cociente de múltiplos menos uno. Pasar de valor agregado a precio con bridge y shares del central. El central debe cuadrar con sector.exit.base y la ficha. Guardar dos precios adicionales en relative. Para noPremium suprimir todas las primas propias y para unchangedSector mantener la prima central de cada negocio aplicándola a su mediana actual. El resto de variables permanece fijo.
6. Etiquetar texto visible en span o td, con data-benchmark y data-field. En 3.8 usar la clave del grupo y los campos horizon, metric, period, historyMedian, currentMedian, low, central y high. Dentro de 9.4.6 usar como clave low, central o high y como campo sector, premium en puntos porcentuales, multiple y price. Añadir la clave control con campos noPremium y unchangedSector. Poner unidades y símbolos fuera de las cifras, sin separadores de miles y hasta ocho decimales. Se admite redondeo de media centésima. Comprobar la legibilidad y el desglose por negocio en las tres superficies. La huella de sector incluye este registro y vincula la revisión G02–G05.

## Continuidad después de la salida · G02.02/2026-12-29.1

Obligatoria y bloqueante desde G02 para toda tesis nueva, revisión, reedición o sustitución, en cualquier industria. Abarca también las rutas por flujos, suma de partes y métricas especiales. Mantener el horizonte de inversión. Estudiar por separado qué crecimiento, reinversión y riesgos podría esperar el comprador al terminar ese horizonte. Las entregas intactas identificadas por ruta y huella conservan su dictamen histórico. Cualquier alteración exige la prueba vigente.

1. Conservar la versión del plan sectorial. En plan.continuation incluir version, base de ventas, regla compartida rate, delta o fade, duration, short, long, terminal, lowerTerminal, upperTerminal y step. Aportar basis, evidence, timing, residual, shock, up, down, contrary, trigger, limits, pricing, refs y matched por negocio con sus referencias, positive, negative, test, exposure, reason y sector. backtest recoge ventas anuales por emisor, año inicial y filas con origen, plazo, dato real, tres proyecciones y errores. Si es inviable, exigir missingHistory y substitute. El revisor valida fuentes, ausencia de anticipación y selección previa. Un estudio --benchmarks aislado no habilita publicación.
2. En cada grupo reference contiene crecimiento, margen, retorno, coste y duración. Cada caso incluye roi. En relative.businesses registrar cashPerUnit tras impuestos por unidad del denominador y stableReturn. Justificar cualquier conversión en conversion. El contraste incremental universal convierte el diferencial a valor presente por unidad y lo suma al múltiplo sectorial. Indicar la reinversión por crecimiento sobre retorno. Es un contraste de mercado obligatorio, no reemplaza el método económico propio del negocio. Si el denominador es inviable se detiene la estimación.
3. Guardar sector.continuity generado por evaluate_continuation de scripts/thesis_continuation.py y enlazado al plan de G02. Para cada actividad comprobar el contraste completo con mercado y negocio constantes por turnos y en conjunto. El manifiesto de sector_review.continuity contiene version, status PASS, decision con la huella de plan, tests con la huella de sector.continuity, G02 a G05, counter, symmetry, transmission, sheet y limits. No sobrescribir informes históricos.
4. Insertar en 3.8 los tres plazos con data-benchmark="duration" y data-field duration, short, long. En 9.4.6 bajo data-benchmark="continuity" usar marketDown, marketUp, issuerDown, issuerUp, short, long, fade, delta con precios a títulos fijos. El validador exige los valores visibles. Ejecutar scripts/thesis_sector.py --plan antes del precio, --candidate en la candidata y --registry junto con scripts/g05_editorial.py --dist al entregar.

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
