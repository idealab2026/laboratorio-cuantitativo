# MIDAS · plantilla de evidencia y control de tesis

Versión metodológica 2026-12-14.2. Contrato de archivo compatible con 2026-12-08. Usar con el protocolo y el estándar editorial institucional. La plantilla especifica información necesaria; rellenar casillas no acredita aprobación. Las tablas públicas de cifras, fuentes y cálculos deben ser legibles dentro del informe o su modelo público vinculado. Actas, logs y exploraciones descartadas permanecen en el archivo de trabajo.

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
