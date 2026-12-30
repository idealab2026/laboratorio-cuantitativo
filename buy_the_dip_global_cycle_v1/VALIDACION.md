# Validación internacional y alta provisional de IL-R003

30 de diciembre de 2026 · MIDAS · IDEA LAB · Buy The Dip v1 · Global Cyclical Value

**Dictamen.** Iniciar la observación en la competición de capital virtual. La validación financiera es parcial. No se ha podido calcular una rentabilidad histórica atribuible al modelo completo. La diferencia de rentabilidad de los componentes es imprecisa y el riesgo de pérdidas es alto. Se mantienen los umbrales de la versión `974b107`. Ninguna prueba histórica cuenta en la clasificación.

## 1. Inversión y valoración en cuatro regiones

Se comparan empresas pequeñas con alto valor contable frente al precio. Dentro del mismo grupo de tamaño y valor se contrasta el cuartil que menos incrementa sus activos con el que más los incrementa. El crecimiento de los activos se mide en la empresa. El filtro industrial de MIDAS exige además observar oferta, demanda, inventarios, inversión, costes y nuevas instalaciones del sector.

Datos de la [biblioteca de Kenneth French](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html), edición de octubre de 2026. Se utilizan las [32 carteras por tamaño, valor e inversión](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/Data_Library/th_2_portfolios_size_btm_investment_developed.html) y el [mercado de cada región](https://mba.tuck.dartmouth.edu/pages/Faculty/ken.french/Data_Library/f-f_3developed.html). Se leen las columnas `ME1 BM4 LoINV` y `SMALL HiBM HiINV` de rentabilidad mensual ponderada por capitalización. El mercado suma `Mkt-RF` y `RF`. Las rentabilidades incluyen dividendos y se expresan en USD. Cada región recibe el 25 % cada mes. Japón se separa del resto de Asia-Pacífico.

Las cifras de la tabla son tasas anuales compuestas brutas. Hay 420 meses comunes sin huecos. El periodo final se separó antes de calcular los resultados. Es un contraste retrospectivo en una edición moderna de la base y puede incorporar revisiones. Las carteras de French usan tamaños relativos y no replican los límites absolutos de capitalización de MIDAS.

| Periodo y región | Inversión baja | Inversión alta | Mercado | Años de ventaja sobre inversión alta |
| --- | ---: | ---: | ---: | ---: |
| 1991–2010 · cuatro regiones | 15,56 % | 12,53 % | 8,49 % | 14 de 20 |
| 2011–2025 · Norteamérica | 8,20 % | 6,19 % | 13,08 % | 8 de 15 |
| 2011–2025 · Europa | 5,94 % | 5,72 % | 7,44 % | 9 de 15 |
| 2011–2025 · Japón | 14,92 % | 12,75 % | 7,19 % | 6 de 15 |
| 2011–2025 · Asia-Pacífico sin Japón | 7,28 % | 1,03 % | 4,51 % | 9 de 15 |
| **2011–2025 · cuatro regiones** | **10,10 %** | **7,23 %** | **8,26 %** | **11 de 15** |

En 2011–2025 la cartera de inversión baja cayó hasta un **45,21 %** desde máximos mensuales, frente al 40,89 % de inversión alta y al 25,21 % del mercado. Aplicar un coste adicional del 0,50 % anual al primer grupo reduce su tasa compuesta al 9,55 %.

La diferencia media aritmética de los retornos mensuales, multiplicada por doce, fue de **2,62 puntos porcentuales al año**. El intervalo aproximado del 95 % con errores Newey-West y 12 retardos va de **−1,36 a +6,59 puntos**. Frente al mercado el intervalo va de −3,06 a +7,49. Ambos admiten una desventaja. La resta de tasas compuestas es una medida diferente.

## 2. Prueba separada de dos condiciones de precio

La muestra de diez empresas de refino abarca Nueva York, Tokio y Australia. Se utilizó el histórico diario de Yahoo Finance recibido el 30 de diciembre de 2026, incluido el año 2021 para construir ventanas. Los símbolos se eligieron antes del cálculo y se observan al final del periodo. Hay sesgo de supervivencia y posibles cambios societarios. Esta muestra no reconstruye el universo invertible de cada año.

Se usan 58 periodos consecutivos, desde la decisión de enero de 2022 hasta la salida tras la revisión de noviembre de 2026. Cada mes se aplica una caída mínima del 10 % desde el máximo de 252 cierres y un precio superior al de hace 126 sesiones. El ensayo equipondera las coincidencias, liquida cada mes y mantiene caja sin interés si no hay ninguna. Hubo 149 coincidencias empresa-mes y 12 meses sin selección. La referencia equipondera los diez nombres en cada periodo. La exposición, concentración y rotación difieren de las del motor completo.

Para cada bolsa se usa la primera apertura posterior a la decisión de Nueva York. Se escala por la razón entre cierre ajustado y cierre del mismo día para medir retorno total aproximado. Se usa el último cambio diario anterior a la fecha local, con un máximo de cinco días. Se descuentan por lado 10 puntos básicos de comisión, 5 de deslizamiento y 10 de conversión fuera de USD. En la negociación diaria, las sesiones con volumen cero cuentan como cero. Se exige volumen positivo en las fechas de apertura del ejercicio. La simulación prospectiva requiere datos de apertura y cambio con hora acreditada.

| Diagnóstico | Tasa anual compuesta | Volatilidad anual | Peor caída mensual desde máximos |
| --- | ---: | ---: | ---: |
| Dos condiciones de precio | 25,43 % | 39,83 % | −48,06 % |
| Cesta completa | 21,57 % | 29,00 % | −43,33 % |

El intervalo con seis retardos para la diferencia aritmética anualizada va de −20,62 a +33,39 puntos. VT obtuvo un 10,45 % anual bruto entre las aperturas estadounidenses de los extremos del periodo, con reinversión aproximada de dividendos. Estas cifras **no son rendimientos de IL-R003**. La selección por precio carece de los filtros de solvencia, industria y construcción de cartera. Los diarios de IL-038 e IL-039 no cubren ese periodo completo. No se empalman estrategias ni se interpolan sesiones.

## 3. Disponibilidad de los datos para el motor íntegro

- Se analizaron las 60 ediciones mensuales originales de enero de 2022 a diciembre de 2026 del [Short-Term Energy Outlook de la EIA](https://www.eia.gov/outlooks/steo/outlook.php). Los primeros 33 archivos no tenían el mismo conjunto de series. No se equiparó la gasolina terminada con la gasolina total. Para cada una de las otras 27 ediciones se usaron exclusivamente los meses marcados como históricos en las tablas 2, 4a y 4b, con dos días de margen tras la fecha del archivo. Es una reconstrucción de disponibilidad pública. MIDAS recibió los archivos el 30 de diciembre.
- En 22 de 26 pares consecutivos cambió la estimación de inventarios del último mes común. La revisión absoluta media fue de 1,616 millones de barriles. En los 27 cortes el mismo clasificador de IL-R003 se abstuvo. Faltaban inversión sectorial, proyectos y cierres comprometidos, coste marginal, curva y diferencial normal. El panel estadounidense no se aplica al Pacífico.
- Las cuentas anuales recuperadas permiten calcular márgenes operativos de caja libre y beneficio de cuatro ejercicios por compañía. Se requieren cinco, además de datos con fecha de publicación original, exposición, vencimientos, líneas comprometidas y costes de producción. Las cuentas actuales no se han usado como si estuvieran disponibles en cada fecha del pasado.
- La revisión de audios del pódcast sigue pendiente. Los pesos 80/20 y los umbrales son hipótesis de MIDAS. Se conserva la prueba sin filtro industrial, que utiliza las mismas observaciones admisibles. Sin meses comparables con datos completos no es posible estimar la aportación del filtro.

## 4. Campaña de competición

El [manifiesto](campaign.json) congela las cotizaciones del 29 de diciembre, el dato de acciones disponible al formar la muestra y el volumen negociado de 60 sesiones. De diez emisores se admiten ocho. Quedan fuera DINO y ENEOS por tamaño. El universo prospectivo comprende PBF, DK, PARR y CVI en Estados Unidos, 5021.T y 5019.T en Japón y ALD.AX y VEA.AX en Australia. Es una muestra específica de refino. La operativa está limitada a tres posiciones en cada uno de los dos mercados regionales de producto.

El [diario](ledger.json) parte de 100.000 USD virtuales y cero posiciones. La primera revisión corresponde al 31/12/2026 a las 22:00 UTC. Los controles de datos, la decisión mensual, la apertura local y la valoración son sucesos distintos. No se calcula rentabilidad clasificable hasta registrar una primera operación con su cierre posterior. Ante una abstención no se generan órdenes. El programa no tiene conexión con intermediarios.

El [flujo de trabajo](../.github/workflows/il_r003.yml) solicita la captura cada día laborable a las 21:21 UTC y la confirmación a las 22:19 UTC. Las horas efectivas dependen del servicio. Los controles consultan precios, divisas y series físicas estadounidenses. Las cuentas completas y las series industriales adicionales deben poder verificarse antes de incorporarlas a [las entradas revisadas](reviewed.json). También se exigen justificantes de apertura para cada ejecución. Sin estos datos el programa no invierte por defecto. Un control tardío no recrea una señal histórica.

## Reproducción

Con Python 3.12 y las dependencias de [requirements.txt](requirements.txt), ejecutar desde la raíz. Los originales de terceros se conservan fuera del sitio público. El protocolo previo de contraste tiene huella SHA-256 `7b22e7c0710e503a2c805f96688f48871b1cb6064fa68647f09a81b3137791a6`.

```sh
python -B -m buy_the_dip_global_cycle_v1.international ../inputs
python -B -m buy_the_dip_global_cycle_v1.sample ../inputs
python -B -m buy_the_dip_global_cycle_v1.forward check
python -B -m unittest discover -s scripts -p 'test_global_*.py'
```

El primer programa utiliza los ocho ZIP mensuales de French y las ediciones de la EIA junto con la página de archivo. El segundo analiza cotizaciones, cambios, acciones y cuentas fechadas. Los datos se identifican por sus huellas. Los cálculos históricos están separados de la entrada prospectiva y de los diarios de otras carteras.
