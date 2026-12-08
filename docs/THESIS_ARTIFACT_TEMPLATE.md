# MIDAS · plantilla de evidencia y control de tesis

Versión: 2026-12-08. Usar con el protocolo y el estándar editorial institucional. La plantilla especifica información necesaria; rellenar casillas no acredita aprobación. Las tablas públicas de cifras, fuentes y cálculos deben ser legibles dentro del informe o su modelo público vinculado. Actas, logs y exploraciones descartadas permanecen en el archivo de trabajo.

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

### B1. Sankey — patrón editorial obligatorio (2.1 y 5.1)

Referencia visual aprobada por el propietario el 09/12/2026: [Sankey principal HIMS Q3 2026](https://github.com/idealab2026/laboratorio-cuantitativo/blob/3a0ee32fb425f3e8b84d2be365f58779bb8d1e6d/research/hims/framework-2026-12-08.3/figures/income_sankey.svg). Referencia fijada a un commit exacto, no una valoración aprobada. El estilo se adapta a la contabilidad y moneda de cada emisor; no copiar cifras, geometría rígida, datos ni partidas de HIMS a otra empresa. El [generador de referencia](https://github.com/idealab2026/laboratorio-cuantitativo/blob/3a0ee32fb425f3e8b84d2be365f58779bb8d1e6d/research/hims/framework-2026-12-08.3/render_primary_sankey.mjs) es un ejemplo de pérdida GAAP, no un motor universal.

**Composición principal (5.1).** Una figura dominante del último trimestre/semestre disponible (o último FY si solo hay datos anuales), seguida de una figura del último ejercicio completo y paneles de apoyo. Debe entenderse sin leer el resto de la tesis:

1. Cabecera blanca: nombre de la compañía, ticker si aporta claridad, período fiscal exacto, moneda/escala, GAAP/IFRS u otra base; indicar si realizado, no anualizado. Línea fina dorada de separación.
2. Cuerpo horizontal: a la izquierda, los orígenes exhaustivos y excluyentes de ingresos por actividad/producto/segmento, preferidos cuando estén publicados. Canal o geografía si no existe reparto por actividad verificable; rotularlo. Cada origen lleva nombre, importe, peso (%) y YoY comparable; N/D si no se publica. No atribuir márgenes de grupo a líneas.
3. Ingresos consolidados → coste de ventas (rojo) y beneficio bruto (verde) → OPEX y EBIT. A la derecha, ramas individuales de costes y gastos funcionales, con importe y porcentaje de ingresos. Rótulos exteriores, nunca encima de cintas. Puede anotarse un subcomponente de gasto material debajo de su partida (p. ej., captación dentro de marketing), sin crear un segundo flujo ni contabilizarlo dos veces.
4. Debajo o en continuidad horizontal si hay espacio: puente firmado del EBIT a resultado neto con cada partida no operativa material, resultado antes de impuestos, impuesto/beneficio fiscal y neto. Para pérdidas/cambio de signo, preferir puente firmado tipo cascada integrado en la misma figura, escala independiente declarada. Resaltar el neto y su margen, con signo. El déficit de OPEX puede conciliarse mediante una banda discontinua explícitamente contable; jamás como financiación, caja o ingreso.
5. Pie: documento oficial, período, nota/tabla/localizador y vínculo al registro de importes exactos; explicar redondeos, exclusiones y dimensiones no publicadas. El Sankey representa resultados devengados, no flujos de caja.

**Identidad visual:** fondo #FFFFFF; título y nodo de ingresos #0B2447; ingresos #28558C / #538CB2 y cintas #849BC1; beneficio y mejoras del resultado #167A50 y cintas #83BC9C; costes/pérdidas #B42534 y cintas #D9949C; textos auxiliares #52677A; reglas #D8E1EA; dorado editorial #AA8544. Usar SVG vectorial determinista, bandas Bézier cerradas proporcionales a importes exactos (ancho en px = |importe| × escala del panel), transparencia moderada, nodos rectangulares estrechos. No añadir anchuras mínimas que alteren proporciones, ni cruces que oculten partidas. Fuente sans serif (Arial/Helvetica o equivalente). El piloto usa lienzo 1200×936, título 35 unidades, etiquetas 18–24; estas son referencias de composición, no dimensiones obligatorias. Ajustar lienzo, espaciado y paneles a la densidad; objetivo de lectura final de etiquetas ≥9 pt en PDF, sin recortes; versión vectorial ampliable y tabla accesible. No reducir toda la figura para encajar. Web móvil: desplazamiento interno o reflujo legible; no desbordamiento de la página.

**2.1 — modelo de negocio:** cadena de clientes → oferta → prestación/cobro → monetización, flechas cualitativas de grosor constante si no hay cantidades observadas. Separar visualmente el Sankey monetario de ingresos. Evidencia por especialidad/marca, umbrales, tasas y aproximaciones en tarjetas o tablas; nunca como anchos exactos. No sumar geografía, marca, canal, personalización o tratamientos superpuestos.

**Paneles de apoyo obligatorios cuando haya información material:** FY completo; particiones alternativas de ingresos; gastos por naturaleza y cruce función/naturaleza según notas; partidas no operativas detalladas cuando no quepan en principal. No repetir una figura sin aportar información. La dimensión de cada panel, unidad, período, escala y denominador de los porcentajes deben ser inequívocos. Para bancos/seguros y otros sectores adaptar la secuencia contable sin inventar coste de ventas o EBIT.

**Extracción G01:** leer estados consolidados, notas de ingresos/segmentos y gastos significativos, MD&A, cartas y presentaciones y llamadas relevantes. Registrar observados, aproximados, umbrales, crecimientos, guidance, cálculos, N/D; residual calculado con fórmula y conciliación con la nota. Diferenciar resultados atribuibles, operaciones discontinuadas y ajustes. No sustituir la documentación por agregadores ni confundir run-rate con ventas realizadas.

| Entregable Sankey | Identificador / localizador | Período / unidad | Fuente exacta / fórmula | Estado / reserva |
|---|---|---|---|---|
| 2.1 modelo de negocio | business_sankey | | | Pendiente |
| 5.1 figura principal | income_sankey | | | Pendiente |
| Comparativa FY | panel FY | | | Pendiente |
| Ingresos: otras particiones y evidencia comercial | paneles de apoyo | | | Pendiente |
| Gastos: naturaleza y cruces publicados | paneles de apoyo | | | Pendiente |
| Puente firmado al neto | integrado o panel | | | Pendiente |

| flow_id | Origen | Destino | Importe exacto y signo | Unidad / período | Partición | Fuente / localizador | numeric_id / calc_id |
|---|---|---|---|---|---|---|---|

| Control obligatorio | Evidencia reproducible |
|---|---|
| Suma de ingresos por cada partición = consolidado | |
| Coste de ventas + bruto = ingresos (si aplica) | |
| Bruto − OPEX = EBIT; suma de funciones = OPEX | |
| Naturaleza: conciliación independiente y no doble cómputo | |
| EBIT + partidas no operativas − impuesto = resultado neto (signo explícito) | |
| Anchos proporcionales y conservación de nodos antes de redondear | |
| Registro de cada etiqueta, porcentaje y YoY con numerador/denominador | |
| Pruebas negativas: descuadre, mezcla de períodos, partición incompleta | |
| Identidad de SVG en Markdown, web y PDF; cero etiquetas recortadas o superpuestas | |
| Revisión visual en escritorio, móvil y PDF a tamaño efectivo; captura y versión exacta | |

La falta de datos materiales obliga a documentar alcance, búsqueda, limitación y efecto en confianza; no simular reparto. En G02 evaluar implicaciones de la transparencia del reporting; en G05 revisar el render exacto y la correspondencia numérica. Ningún test geométrico equivale a aprobación independiente.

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
| Marco común: dos Sankey, herramientas estratégicas, MOAT, alfa, tablas mínimas (incluidas las dos de dirección), gráficas, ubicación exacta, columnas, localizadores web/PDF, datos y excepciones autorizadas (`framework_coverage`) | |
| Registro numérico y apariciones conciliados | |
| Sankey principal y comparativo FY según B1; SVG, fuentes, registro, reconciliaciones y revisión visual | |
| PDF completo revisado y paridad con web | |
| Estándar editorial 2026-12-08.1: GFM válido, SVG visibles, justificación, azul/dorado, responsive, paginación, paridad y examen visual (`editorial_review`, revisor, evidencias) | |
| Enlaces de fuentes y descargas | |
| Fecha, reservas y estado visibles | |
| Navegación desde tabla a tesis | |

## L. Migración de versiones anteriores

| Tesis / versión histórica | Dictamen anterior y alcance | Estándar ahora evaluado | Cobertura nueva | Lagunas | Revisión necesaria |
|---|---|---|---|---|---|

Conservar los capítulos vacíos con un aviso preciso. Registrar una aprobación histórica sin transformarla en aprobación del nuevo estándar. La aplicación automática del contrato debe acreditarse por código y pruebas observadas; esta plantilla no la activa por sí sola.
