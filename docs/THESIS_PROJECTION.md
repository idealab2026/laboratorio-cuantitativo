# MIDAS · 9.4.6 · Cotización, valor económico y expectativas

Piloto de investigación del 15 de diciembre de 2026. Aplicar en las próximas revisiones cuantitativas. Conserva los 13 capítulos, las cinco puertas, la entrega nativa y la evidencia histórica de 9.4.5. Hasta la revisión por emisor los expedientes publicados siguen mostrando su método y su corte originales.

## Qué decisión toma el analista

Al estimar el precio al que se podría vender una acción, la salida central es el escenario bursátil con la mejor justificación. La rentabilidad mínima exigida interviene después, al evaluar el precio de entrada. Identificar con su propio nombre el DCF al horizonte, el valor de hoy y la rentabilidad de converger al valor económico. La rentabilidad de un escenario es condicional. Evitar presentarla como esperanza estadística sin probabilidades defendibles.

La regla de mercado se fija antes de conocer el resultado. Estudiar el último múltiplo, su serie histórica y pares del mismo negocio. Mostrar media, P10, P25, mediana, P75, P90 y tamaño de muestra. Comparar ventanas de cinco y diez años si hay datos. Documentar los cambios de perímetro, conversión, crecimiento posterior al horizonte, margen sostenible, tipos, intensidad de capital, rentabilidad incremental, competencia y riesgo. Cuantificar cualquier ajuste en ambos sentidos. Cuando difieran las ventanas o los pares, informar de cuánto cambia la conclusión. Una historia desfavorable también es evidencia.

Elegir explícitamente el indicador. Priorizar el flujo normalizado de empresa cuando es estable. Conciliar EV/EBIT y EV/OCF con inversión, circulante, SBC y arrendamientos. Mantener el flujo operativo antes de inversión separado de la caja libre. Si hay ganancias diminutas o negativas, conservar las observaciones excluidas, estudiar comparables por unidad económica y suspender la estimación puntual si procede. Aplicar modelos específicos a entidades financieras, inmobiliarias y otros sectores que los necesiten. No comparar múltiplos sobre denominadores distintos como si midieran la misma magnitud.

## Tres cálculos separados

1. **Mercado.** Al horizonte T, multiplicar el indicador operativo seleccionado por su múltiplo comparable. Sumar caja excedentaria neta de toda deuda y derechos preferentes. Resolver opciones por orden de ejercicio y dividir entre títulos compatibles. Repetir con el múltiplo inicial congelado cuando sea interpretable. Conservar también el resultado de una sensibilidad elegida por el lector.
2. **Valor económico.** Descontar los flujos de T+1 en adelante hasta T. Tras los años de transición, capitalizar el primer FCFF estable a WACC menos crecimiento perpetuo. Explicar la duración, el salto desde el último año presupuestado, la reposición y el retorno incremental. Justificar la relación entre tasa de reinversión, crecimiento y retorno marginal. Descontar el residual una vez. Para calcular el valor de hoy se necesitan además los flujos fechados posteriores al corte hasta T y el balance inicial, que puede diferir del de salida.
3. **DCF inverso.** A partir de la cotización, reconstruir el EV inicial con las obligaciones y derechos de hoy. Restar el valor actual de los FCFF hasta T y capitalizar el resto a T. Descontar de ese importe el valor en T de la transición posterior y despejar el primer flujo maduro que exige el mercado. Esta inversión conserva tasas y senda explícita. Si faltan los datos de hoy, dejarla sin resolver. El contraste sobre el precio de salida solo responde a cuánto efectivo exigiría esa cotización futura.

Prohibido fabricar un central con el menor de los dos métodos, un promedio automático o un múltiplo derivado del umbral. Usar cada método como evidencia diferenciada. Cuando las dos estimaciones queden a lados distintos de la exigencia, identificar qué observación futura resolvería la diferencia. Tratar un plazo exacto de cinco años y un cierre fiscal a menos de cinco años como cálculos distintos. La rentabilidad del precio excluye dividendos. Informar de la TIR con pagos fechados solo si se cuenta con la serie completa. Liquidar los pagos en la caja correspondiente.

## Integración y puertas

| Puerta | Comprobación antes de promover un resultado |
|---|---|
| G01 | Cierre, año fiscal, moneda, unidad, corte de cada publicación, oportunidades de revisión y universo de pares. Separar hechos de hipótesis. |
| G02 | Verificar continuidad de la ventaja, metas directivas y datos en contra. Registrar el canal y el efecto marginal de cada riesgo para evitar cobrarlo dos veces. |
| G03 | Presupuestar por escenario actividad, costes, reposición, inversión de crecimiento, liquidez, financiación y derechos. Conciliar 9.4, 9.5 y 9.6. Documentar regla y comparables antes del resultado. Si se aplica una referencia común a varios planes, etiquetar la tabla como sensibilidad operativa. Una revisión de la inversión exige rehacer la financiación. |
| G04 | Probar cambios favorables y desfavorables, solvencia, derechos, tipos, duración y comparabilidad. Cambiar entrada y exigencia sin cambiar las salidas cuando el plan permanece fijo. Alterar una hipótesis de mercado sin mover el DCF y a la inversa. Comparar con la edición previa y el análisis externo a igual plazo y precio. |
| G05 | Cotejar cálculos, semántica y versión entre el modelo, la hoja, la ficha, el seguimiento y el PDF. Verificar los huecos, las fuentes y los accesos. Conservar los dictámenes originales. La ratificación es independiente. |

En 1.3 y 13 mostrar la fecha, referencia, calendario, cotización estimada, CAGR de precio por fechas y a cinco años, valor por flujos al horizonte, entrada exigida, evidencia y condición de cambio. La tabla de seguimiento distinguirá las ediciones con esta revisión de las históricas. Si se suspende la estimación de mercado, dejar también vacíos su CAGR y su entrada. No trasladar el otro método para completar una casilla. Mantener aparte el caso extraordinario de 9.10.1.

## Implementación reproducible

El módulo de investigación [thesis-projection.mjs](../src/thesis-projection.mjs) calcula los escenarios sin modificar el registro histórico. [projection-sheets.mjs](../scripts/projection-sheets.mjs) genera solicitudes de Google Sheets para siete pestañas nuevas. El generador no transmite datos ni concede permisos. Usar una copia privada de la maestra y comprobar nombres e identificadores antes de incorporar las pestañas. No versionar entradas, solicitudes ni resultados privados.

```sh
node --test tests/thesis-projection.test.mjs
node scripts/projection-sheets.mjs "$INPUT" > "$OUTPUT"
```

El fichero de entrada es un array de expedientes con importes y acciones en la misma escala. Usar tasas decimales, fechas ISO y la configuración regional española para la hoja. Véase la prueba sintética. Cada expediente contiene:

- Identidad y origen en `ticker, name, currency, metric, source, locator, start, end, price`.
- Serie trimestral ordenada en `history`, con `date, published, multiple` e `intensity` cuando proceda. Una fila por trimestre, manteniendo el periodo sin múltiplo con valor nulo. Excluir la referencia bursátil de la distribución. Documentar la diferencia entre el último dato contable y el cierre empleado en `currentMultiple`.
- Regla con `type` y `reason`. Opciones: `recent` con `count`, `regime` con `cutoff` y `minimum`, `documented` con `value` y `withhold` cuando falte comparabilidad. El valor documentado requiere evidencia externa al selector. Mantener `stress` como hipótesis de prueba.
- `cases` en orden bajista, central, alcista y extraordinario opcional. Para cada uno registrar `viable, metric, shares, netCash`, posibles `rights` por cantidad y precio de ejercicio y `dcf` con `wacc, g, flows, terminalFlow`. El plan financiero previo es la fuente de las cifras. Los ajustes manuales son sensibilidades locales y no recalculan ese presupuesto.
- El motor admite `today` con balance inicial, acciones, derechos y `flows` fechados hasta T. Los dividendos en `dividends` se expresan como pares fecha e importe por acción. Una serie vacía confirma ausencia de pagos. La ausencia de serie indica información insuficiente.
- El campo opcional `benchmark` incluye `label, price, target, amount, metric, multiple, url, source`. Permite aplicar el múltiplo de una fuente externa al indicador propio y expresar su objetivo en múltiplos equivalentes, con el balance central y cinco años exactos.
- La hoja contrasta la continuidad a la salida. La pestaña Contraste reproduce el valor presente y el DCF inverso central con balance simple cuando hay flujos intermedios fechados. Documentar lagunas con `gap`. Para derechos adicionales al inicio y TIR con dividendos se usa `evaluateCohort`. La pestaña de validación conserva el corte importado y debe regenerarse con los datos nuevos.

### Validación temporal

En cada origen utilizar solo las observaciones disponibles entonces. El piloto compara último múltiplo, media y mediana acumuladas y mediana reciente a 4, 8, 12 y 20 trimestres. La ventana inicial de cuatro observaciones solo sirve para el diagnóstico. Informar del error absoluto medio, del sesgo firmado (estimación menos realización), del número de pares y del solapamiento. Las muestras cortas no validan predicciones a cinco años.

Para validar el rendimiento completo archivar las previsiones tal como se emitieron. Evaluar las cohortes vencidas a uno, tres y cinco años fuera de muestra, con exclusiones y emisores desaparecidos. Separar los errores de operación, financiación, títulos, duración, múltiplo y calendario. Publicar cobertura, falsos positivos y negativos alrededor del umbral, y contrastar el DCF con caja y retornos de capital observados. No ajustar los parámetros al resultado de la reserva de validación.
