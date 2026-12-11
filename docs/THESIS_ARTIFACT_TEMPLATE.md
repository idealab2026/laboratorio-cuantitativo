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
| 4 | financial | Pendiente | |
| 5 | management | Pendiente | |
| 6 | drivers | Pendiente | |
| 7 | valuation | Pendiente | |
| 8 | calculations | Pendiente | |
| 9 | risks | Pendiente | |
| 10 | monitoring | Pendiente | |
| 11 | conclusion | Pendiente | |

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
| Contraste IDC/DCF, márgenes, capital, riesgo y límites | | |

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
| Marco común: dos Sankey, herramientas estratégicas, MOAT, alfa, dos gráficas de ventas LTM vs precio/múltiplos y su tabla de datos (9.4), tablas mínimas (incluidas las dos de dirección), gráficas, ubicación exacta, columnas, localizadores web/PDF, datos y excepciones autorizadas (`framework_coverage`) | |
| Registro numérico y apariciones conciliados | |
| PDF completo revisado y paridad con web | |
| Enlaces de fuentes y descargas | |
| Fecha, reservas y estado visibles | |
| Navegación desde tabla a tesis | |

## L. Migración de versiones anteriores

| Tesis / versión histórica | Dictamen anterior y alcance | Estándar ahora evaluado | Cobertura nueva | Lagunas | Revisión necesaria |
|---|---|---|---|---|---|

Conservar los capítulos vacíos con un aviso preciso. Registrar una aprobación histórica sin transformarla en aprobación del nuevo estándar. La aplicación automática del contrato debe acreditarse por código y pruebas observadas; esta plantilla no la activa por sí sola.
