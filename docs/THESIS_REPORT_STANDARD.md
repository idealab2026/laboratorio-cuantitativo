# MIDAS · estructura fija y evidencia del informe público

Versión: 2026-12-08. Se aplica a todas las tesis de empresas, completas o parciales, y a sus representaciones web y PDF. La profundidad depende del negocio y la evidencia; los capítulos y su orden permanecen fijos.

## 1. Un informe, once capítulos

La cabecera identifica empresa, ticker y fecha. No crear dos tesis sucesivas, un segundo resumen ejecutivo o una investigación oculta. Publicar una única tesis vigente, autocontenida y redactada como análisis actual, sin bloques de informes anteriores ni rótulos como «tabla del informe original». Las actualizaciones sustituyen el contenido que corresponda dentro de sus capítulos; no se acumulan como apéndices de versiones superadas. Reservar un breve «Historial de actualizaciones» al final del último capítulo, Conclusión de inversión, con fechas, cambios materiales, razones y consecuencias. Mantener el versionado, las actas de aprobación y los deltas técnicos en el expediente de auditoría. Conservar en el cuerpo las series históricas del negocio, referencias de fuentes, cálculos, escenarios, limitaciones y cualquier incertidumbre material de la tesis vigente; no confundirlos con el historial editorial. Integrar narración, tablas, gráficas, fórmulas y fuentes en un único documento continuo. Los detalles de auditoría internos pueden conservarse aparte, pero no los cálculos o evidencias que el lector necesita para entender y reproducir las cifras publicadas.

| Orden | ID estable | Título obligatorio | Contenido mínimo |
|---|---|---|---|
| 1 | `summary` | Resumen | Qué hace la compañía, postura, controversia, referencia fechada, horizonte, escenarios y condiciones para cambiar de opinión |
| 2 | `business` | Negocio y ventajas competitivas | Clientes, productos, segmentos, geografías, cobro, recurrencia, costes, capital y causalidad del moat |
| 3 | `competition` | Mercado y competidores | Mapa sectorial y comparación nominal de rivales/sustitutos por vertical, cliente y canal; posición, evidencia y efectos sobre el modelo |
| 4 | `financial` | Lectura financiera | Historia, crecimiento, márgenes, caja, ROIC, reinversión, balance y conciliaciones contables |
| 5 | `management` | Equipo directivo, gobierno y asignación de capital | Personas y funciones, trayectoria verificable, incentivos, propiedad/voto, ejecución, guidance, financiación y decisiones de inversión |
| 6 | `drivers` | Hipótesis y catalizadores | Motores actuales y opcionales, evidencia, mecanismo, capital requerido, KPI y entrada en cada escenario |
| 7 | `valuation` | Valoración y escenarios | Método, supuestos, trayectorias Bear/Base/Bull, valoración principal, controles, diferencias y sensibilidades |
| 8 | `calculations` | Cálculos y trazabilidad numérica | Registro completo de cifras, fuentes, hipótesis, fórmulas, inputs, resultados intermedios y modelo público reproducible |
| 9 | `risks` | Riesgos e invalidación | Riesgos priorizados, indicadores, escenarios afectados y condiciones observables que invalidarían la tesis |
| 10 | `monitoring` | Fuentes y seguimiento documental | Índice público de fuentes, períodos, lagunas, próxima evidencia y calendario |
| 11 | `conclusion` | Conclusión de inversión | Calidad del negocio y oportunidad bursátil, retorno condicionado, postura, razón principal para estar equivocados y breve historial de actualizaciones al final |

Los anclajes pueden anteponer `report-` a estos IDs para navegación. No cambiar el título principal de Lectura financiera cuando exista un Sankey: el Sankey es una subsección o figura dentro de ese capítulo. Las especialidades sectoriales se añaden como subsecciones; no sustituyen capítulos ni alteran su orden.

## 1A. Marco común obligatorio · 2026-12-08.1

La lista canónica de epígrafes y gráficas está en `THESIS_FRAMEWORK`, en `src/thesis-report.mjs`, y es la que muestra Metodología en el portal. El propietario es quien puede autorizar cambios. Las tesis existentes no adquieren cumplimiento por adoptar el índice; deben contrastarse individualmente con el catálogo.

| Orden | ID de gráfica | Epígrafe | Gráfica obligatoria |
|---|---|---|---|
| 1 | `revenue_mix` | Negocio y ventajas competitivas | Distribución de ingresos por segmentos y geografías |
| 2 | `competitive_position` | Mercado y competidores | Cuotas de mercado y comparativa de competidores |
| 3 | `income_sankey` | Lectura financiera | Diagrama Sankey de la cuenta de resultados |
| 4 | `revenue_growth` | Lectura financiera | Evolución de ingresos y crecimiento interanual |
| 5 | `profit_margins` | Lectura financiera | Evolución de beneficios y márgenes bruto, EBITDA, EBIT y neto |
| 6 | `cash_conversion` | Lectura financiera | Flujo operativo, CapEx, FCF de caja y FCF normalizado |
| 7 | `per_share` | Lectura financiera | Evolución del BPA y FCF por acción |
| 8 | `roic_reinvestment` | Lectura financiera | ROIC y tasa de reinversión |
| 9 | `leverage` | Lectura financiera | Caja, deuda neta, deuda neta/EBITDA y vencimientos |
| 10 | `capital_allocation` | Equipo directivo, gobierno y asignación de capital | Asignación de capital: reinversión, adquisiciones, recompras, deuda y dividendos |
| 11 | `dilution` | Equipo directivo, gobierno y asignación de capital | Evolución de acciones diluidas, SBC y recompras |
| 12 | `guidance_actual` | Equipo directivo, gobierno y asignación de capital | Guidance de la dirección frente a resultados realizados |
| 13 | `operating_kpis` | Hipótesis y catalizadores | Evolución de los principales indicadores operativos del negocio |
| 14 | `historical_multiples` | Valoración y escenarios | Múltiplos históricos, actuales y comparables |
| 15 | `scenario_fundamentals` | Valoración y escenarios | Proyección de ingresos, márgenes y FCF por escenario a cinco años |
| 16 | `scenario_targets` | Valoración y escenarios | Precios objetivo y CAGR de los escenarios bajista, central y alcista |
| 17 | `scenario_paths` | Valoración y escenarios | Trayectorias ilustrativas del precio por escenario |
| 18 | `scenario_total_return` | Valoración y escenarios | Rentabilidad acumulada por escenario |
| 19 | `entry_price` | Valoración y escenarios | Precio de referencia frente al precio de entrada para obtener un 15 % anual |
| 20 | `valuation_sensitivity` | Valoración y escenarios | Sensibilidad de la valoración a las hipótesis y al múltiplo de salida |

Cada familia gráfica puede ocupar varios paneles con datos homogéneos. Usar al menos cinco ejercicios históricos cuando estén disponibles y distinguir periodos observados de proyecciones. Los sectores especiales adaptan las métricas a su economía (p. ej., capital regulatorio en vez de deuda neta/EBITDA si procede) sin omitir la función analítica. Si no existen datos verificables, declarar la gráfica pendiente; no fabricarla ni certificar el marco como completo. Una excepción requiere autorización explícita del propietario, con motivo y evidencia. Los gráficos adicionales se permiten sin sustituir el catálogo obligatorio.

G05 exige `framework_coverage` en el acta de revisión: versión exacta, IDs de los once capítulos en orden y una entrada por cada gráfica con estado, localizador web y PDF y referencias de datos; o excepción expresa documentada. La revisión independiente comprueba que las figuras efectivamente existen, contienen las series exigidas y son legibles en ambos formatos. El control de campos por sí solo no acredita revisión visual.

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

Mantener la identidad institucional, tipografía legible, contraste, texto narrativo justificado cuando el formato lo permita, tablas sin cortes que oculten datos y enlaces funcionales. El número de páginas no es objetivo ni límite de la investigación. No sacrificar evidencia por compactar ni duplicar el mismo contenido para aparentar profundidad.

No incluir en el cuerpo etiquetas internas de auditoría, instrucciones a agentes o logs. Las reservas analíticas sí deben aparecer donde afecten a la decisión. Los identificadores de fuente y cálculo pueden usarse como referencias legibles.

## 6. Migración de tesis existentes

Todas las empresas muestran los mismos once capítulos. Un capítulo sin análisis suficiente conserva el título y declara la carencia concreta y el estado pendiente. No rellenarlo con una descripción genérica para pasar un test.

Registrar separadamente la versión y ratificación históricas y la cobertura del estándar vigente. «Cinco puertas ratificadas» en una versión anterior no equivale automáticamente a auditoría de todos los requisitos nuevos. La migración de estructura, la incorporación de contenido, la revisión independiente y la publicación comprobada son hitos diferentes.

## 7. Aceptación editorial

G05 debe comprobar contenido sustantivo de los once capítulos; correspondencia de todas las cifras con fuentes o fórmulas; modelo público ejecutable o equivalente; consistencia de redondeo; ausencia de inputs ocultos; paridad web/PDF; revisión completa del render y enlaces; y estado honesto de las lagunas. Las comprobaciones automáticas que implemente el repositorio apoyan estas tareas, sin sustituir el dictamen independiente.
