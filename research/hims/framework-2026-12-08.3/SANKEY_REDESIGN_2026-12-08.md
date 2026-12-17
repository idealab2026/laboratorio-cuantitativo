# HIMS · rediseño Sankey (08/12/2026)

Referencia editorial indicada por el propietario: diagrama de Berkshire Hathaway de App Economy Insights (solo composición visual; sin reutilizar datos, logotipos o arte). Cambian 2.1 y 5.1, preservando tablas y modelo QA11. Base: b8c179f7fb64d63843a40853ef1c31a8093ffdf6. El acta G01 conserva su alcance histórico; ninguna puerta se ratifica.

## Diseño
- 2.1: esquema cualitativo de clientes, especialidades, prestación y monetización separado del flujo monetario geográfico. No inventar ventas por tratamiento.
- 5.1: origen → ingresos → coste de ventas y bruto → gastos operativos. Déficit incorporado una sola vez al agregado de gastos, nunca repartido artificialmente ni presentado como financiación. Puente de reducción de pérdida separado: EBIT, otros ingresos, pérdida antes de impuestos, beneficio fiscal, pérdida neta; escala propia explícita.
- Etiquetas externas, unidades, cantidad, peso y YoY cuando procede. Azul ingresos, verde beneficios/mitigaciones, rojo gastos/pérdidas. Anchos proporcionales sin mínimos artificiales. Datos enteros en miles de USD, presentación a un decimal en millones.

## Conciliación
10-Q Q3 2026, accession 0001773751-26-000246: tablas HTML 6, 10, 39 y 42 del original archivado. Ingresos 890373 = 657089 + 233284; bruto 509199 = 890373 − 381174; gastos 575345 = 247280 + 107196 + 69387 + 151482; EBIT −66146 = 509199 − 575345; antes de impuestos −46250 = −66146 + 19896; neto −33040 = −46250 + 13210. Unidades: miles de USD. El segundo puente no representa flujo de caja. YoY de columnas comparativas del mismo 10-Q. Reproducción: node render_sankeys.mjs --check desde este directorio. Se añaden controles de conciliación, determinismo y solapamiento. Verificación visual y adaptación institucional pendientes, sin publicación automática.
