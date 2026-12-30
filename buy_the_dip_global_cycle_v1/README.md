# IL-R003 · Buy The Dip v1 · Global Cyclical Value

**Pregunta.** ¿Aporta algo exigir que la industria toque suelo o vuelva a crecer cuando una empresa parece barata y solvente?

El programa compara dos carteras experimentales con los mismos datos, calendario, costes y capital inicial. La primera aplica el ciclo de capital a escala de industria. La segunda conserva la selección empresarial y prescinde del filtro, la puntuación y el tamaño ligados a la fase. Una diferencia mide el efecto conjunto de esos tres cambios, incluida la distinta exposición a bolsa.

La R significa *Research*. La tercera propuesta de investigación se ha incorporado a la competición de capital virtual mediante una [campaña prospectiva](VALIDACION.md) con libro propio. El [encargo de IL-R003](https://github.com/idealab2026/laboratorio-cuantitativo/issues/219) prevé esta vía si faltan históricos fechados. La versión `2026-12-30.research.1` conserva las reglas del experimento. Los diarios de [Capital Cycle](../capital_cycle/README.md) y [Buy The Dip v0](../buy_the_dip_strategy/README.md) son independientes. No se envían órdenes reales.

## Reproducción local

Desde la raíz del repositorio con Python 3.12 y las dependencias de `requirements.txt`. Usar un directorio de resultados nuevo, fuera de la copia institucional. En estos ejemplos `python` corresponde al entorno aislado. La opción `-B` evita crear archivos de caché dentro del árbol que comprueba la auditoría.

```sh
python -m pip install -r buy_the_dip_global_cycle_v1/requirements.txt
python -B -m unittest discover -s scripts -p 'test_global_cycle.py' -v
python -B -m buy_the_dip_global_cycle_v1 example --out ../ejemplo.json
python -B -m buy_the_dip_global_cycle_v1 demo --out ../diario.json
python -B -m buy_the_dip_global_cycle_v1 run ../ejemplo.json --previous ../diario.json --out ../repeticion.json
cmp ../diario.json ../repeticion.json
python -B -m buy_the_dip_global_cycle_v1 corpus --out ../referencias.json
```

El ejemplo genera seis emisores ficticios en seis mercados y dos industrias. Entre el 30 de octubre y el 1 de diciembre de 2026 hay 22 cierres XNYS en la prueba. En la primera revisión una industria se recupera mientras la otra se contrae. Una nueva entrega de información invierte las fases en noviembre. La primera estrategia compra tres posiciones, vende esas tres y compra otras tres. El ejercicio permite inspeccionar rotación, gastos, efectivo y desfases horarios. Los precios de cierre se mantienen constantes a propósito. Interpretar su rentabilidad como una estimación económica sería incorrecto.

`run` reconstruye los diarios en orden temporal. `--previous` comprueba que las señales, operaciones, incidencias y valoraciones ya entregadas sigan intactas. `--out` crea un archivo nuevo exclusivamente. Sin esa opción el resultado va a la salida estándar. Los controles de integridad detectan cambios frente a la copia aportada. La custodia independiente de esa copia sigue siendo necesaria.

## Contrato de información

`example` produce el ejemplo completo del esquema JSON. Para evaluar datos externos se utiliza `mode=research` y se aportan fuentes documentadas en lugar de las ficticias. Cada registro incluye `subject`, `period`, `published_at`, `available_at`, `revision`, `source`, `license`, `sha256` y `data`.

- `subject` vincula cada registro al emisor cotizado, a la industria o a la referencia. Para el universo se usa `universe`. Los instantes se expresan en UTC con segundos y sufijo Z. El periodo contable y la publicación son fechas distintas. La disponibilidad refleja la entrega efectiva del último componente del registro.
- En cada corte se elige el periodo más reciente recibido y su revisión de mayor número. Las revisiones posteriores se ignoran hasta su recepción. Se rechazan empates, fechas incompatibles y cambios de instrumento. Una revisión inválida no recupera silenciosamente la previa.
- Para un panel compuesto, utilizar como fuente el manifiesto fechado de los componentes y su huella SHA-256. El importador exige URL HTTPS y una declaración de dominio público o permiso de investigación interna. La licitud y el contenido de un manifiesto de terceros requieren revisión humana. Solo el adaptador EIA verifica además los bytes del archivo contra las huellas admitidas.
- `dates` empieza el último día de negociación de un mes en Nueva York y contiene todos los cierres XNYS hasta el último día disponible. La revisión se calcula a las 22:00 UTC. Los calendarios determinan festivos, medias sesiones y desfases. Una bolsa cerrada conserva el último cierre local que le corresponde, con antigüedad máxima de siete días.
- Conservar el manifiesto previo a la primera decisión y fijar su huella junto con la del código y las versiones de calendario mediante `python -B -m buy_the_dip_global_cycle_v1 pin ../universo.json`. El resultado se incorpora a `contract_sha256`. Un cambio de universo o regla exige otro experimento. El programa no construye una población histórica a partir de los supervivientes actuales.

### Universo y cobertura

El manifiesto `universe.data.members` declara un identificador estable por valor y emisor, símbolo, mercado MIC, divisa, lote, industria, capitalización en dólares y negociación media diaria de 60 sesiones. Se exige una única cotización por emisor y un corte de antigüedad máxima de 35 días al inicio. Se filtran capitalizaciones de 250 millones a 15.000 millones USD y negociación media de al menos 2 millones USD. Son límites de diseño. Se conserva la razón de cada exclusión.

Se admiten Nueva York, Nasdaq, Toronto, Londres, París, Tokio y Australia, repartidos entre tres regiones. El manifiesto debe abarcar al menos dos regiones. Para comparar una industria se exigen tres empresas y el 80 % de sus miembros con cuentas y precios válidos. Se usan todas las empresas con datos completos al calcular la mediana, incluso las que luego incumplen solvencia. Para decidir se necesita un 80 % del universo puntuable y evidencia de cada posición mantenida. Son requisitos de cobertura, no prueba de que una muestra represente al mercado mundial.

### Industria

`panel.physical` recoge cuatro trimestres de tres meses. Los finales son t−15, t−12, t−3 y t meses. Cada fila contiene oferta y demanda en unidades diarias, existencias en las mismas unidades físicas, capacidad diaria, utilización como fracción, precio y diferencial sobre el insumo principal por unidad. Los dos últimos trimestres se comparan con los equivalentes de un año antes. Los días de existencias se calculan dividiendo las existencias entre la demanda diaria. El saldo es el crecimiento de demanda menos el de oferta.

`panel.capital` recoge inversión de los últimos doce meses y del periodo anterior, capacidad comprometida y cierres previstos a doce meses, coste marginal, precio a plazo y diferencial normal. Las unidades deben ser compatibles. Se admiten hasta 100 días para los datos físicos y 185 para los de inversión, con un desfase máximo de 100 días entre ambos. El mercado a plazo y los proyectos recogen únicamente información ya publicada.

Los siete votos positivos son crecimiento de demanda, saldo positivo, caída de los días de existencias, aumento de utilización, subida de precio, mejora del diferencial y precio a doce meses igual o inferior al precio actual. Hay disciplina si el gasto de inversión y la capacidad crecen como máximo un 2 % cada uno y las altas netas previstas no pasan del 1,5 % de la capacidad. Las reglas se evalúan en el orden de la tabla.

| Fase | Criterio | Decisión |
| --- | --- | --- |
| Expansión o pico | Diferencial de al menos 1,5 veces el normal y precio de al menos 1,2 veces el coste marginal, o inversión que crece más del 10 % con altas netas superiores al 2,5 % | Salida |
| Contracción | Hasta dos votos, saldo no positivo y sin descenso de los días de existencias | Salida |
| Recuperación | Disciplina y al menos cinco votos, entre ellos demanda, saldo y reducción de inventario. Precio que cubra el coste marginal y diferencial positivo | 100 puntos y objetivo del 9,5 % |
| Suelo | Disciplina y tres votos como mínimo. Mejora el saldo o la variación de inventarios frente al trimestre anterior. Saldo positivo o reducción de existencias, diferencial como máximo normal y precio desde el 90 % del coste marginal | 65 puntos y objetivo del 5 % |
| Incierta o incompleta | Evidencia contradictoria o carencia de datos | Evita nuevas entradas. Si afecta a una posición, suspende el rebalanceo |

### Empresa y puntuación

`panel.statements` lleva cinco ejercicios consecutivos, cuentas recientes de antigüedad máxima de 200 días y el último ejercicio a menos de 551 días. Las cifras se normalizan previamente a la divisa de cotización y se expresan en unidades, sin mezclar millones con unidades ni peniques con libras. Las acciones actuales y de hace un año, y las series históricas de precios, comparten la misma base de desdoblamientos. El registro `panel.quotes` incluye cierre, máximo de 252 sesiones, precio de hace 126 sesiones, negociación y cambio en USD por unidad local.

El margen de caja de cada ejercicio es (flujo operativo − inversión) / ventas. Se multiplica la mediana de esos cinco márgenes por las ventas de los últimos doce meses y se divide entre la capitalización al cierre. Se repite con beneficio neto / ventas. La media de ambas tasas es **Y**, una medida de valoración normalizada. No implica una previsión de rentabilidad.

Los filtros exigen al menos tres ejercicios con caja libre positiva, flujo operativo reciente positivo, deuda neta de hasta tres veces ese flujo y resultado operativo positivo que cubra al menos dos veces los intereses. La caja y las líneas comprometidas disponibles tienen que cubrir los vencimientos de un año. Se exigen también exposición a la industria de al menos el 60 %, coste unitario de hasta el 110 % de su referencia, dilución anual máxima del 5 %, liquidez suficiente y ambas tasas normalizadas positivas.

| Bloque | Peso empresarial | Cálculo de 0 a 100 |
| --- | ---: | --- |
| Valoración | 30 % | 60 % por Y entre 2 y 14 %, 40 % por la diferencia con la mediana industrial entre −3 y +5 puntos |
| Calidad | 20 % | Media de años con caja libre positiva por 20, ventaja en coste entre −10 y +20 % y deuda neta / flujo operativo entre 3 y −1 |
| Asignación | 15 % | De una dilución del 5 % a una reducción de acciones del 3 % |
| Descuento desde máximos | 20 % | Caída del 5 al 40 % |
| Mejora | 15 % | 25 puntos por mejora de margen operativo, reducción de acciones de al menos 1 %, precio sobre el de hace 126 sesiones y menor deuda neta |

Cada intervalo se interpola linealmente y se limita a sus extremos. La nota final es **80 % empresa + 20 % industria**. Una entrada exige 65 puntos, Y de al menos el 7 % y no inferior a la mediana, una caída de al menos el 10 % y dos indicios de mejora. Uno debe ser margen o precio. Para mantener se requieren 45 puntos y Y de al menos el 4 %, además de los filtros de solvencia y fase. Se ordena por nota descendente e identificador ascendente. Se rotan las posiciones desplazadas. Un objetivo vacío indica caja deliberada. Un objetivo nulo indica abstención.

## Simulación y comparación

Las dos carteras parten de 100.000 USD ficticios cada una. Se permiten diez posiciones largas y tres por industria. Los pesos objetivo suman como máximo el 95 % al decidir. Cada importe queda limitado al 0,5 % del volumen medio diario en dólares. Los límites son de decisión y pueden variar con los precios. El control empresarial usa el 9,5 % por plaza y mantiene los mismos requisitos de disponibilidad industrial para comparar sobre la misma base de información.

- `openings` se indexa por instante exacto de apertura UTC e instrumento. Se exige el precio local de la apertura prevista y recepción en los cinco minutos siguientes. El cambio debe proceder de los quince minutos anteriores o de ese instante. No se toma el cierre para simular una apertura perdida. Una compra nueva sin observación válida caduca.
- Se procesan las bolsas por orden horario. Solo se adelantan ventas a compras simultáneas. Se redondea al lote y se limita la compra al efectivo ya disponible. Comisión de 10 puntos básicos, deslizamiento de 5 y conversión de 10 cuando la divisa difiere del dólar, por lado. Se añaden 50 puntos en compras de Londres y 40 en París como supuestos de fricción. No se ha certificado el coste fiscal de cada instrumento.
- El simulador aplica el desdoblamiento y reconoce el dividendo neto por acción posterior al ajuste en la apertura ex. Es una convención de simulación. Una fracción sin resolver, un evento corporativo no verificable o una posición sin cierre válido detienen la valoración. Se requiere resolver aparte las bajas, fusiones y canjes antes de extender el diario.
- `references.VT` espera una serie de rentabilidad total en USD. Para investigación con datos externos, las comparaciones de IL-038 e IL-039 leen exclusivamente sus valores liquidativos registrados. Se verifica la identidad y se exigen todas las fechas comunes. Ninguna referencia entra en las señales. Si hay una abstención en cualquiera de las versiones se omite la comparación del periodo. Una diferencia de rendimientos entre campañas con universos distintos solo es descriptiva.

## Prueba con datos energéticos

Se usaron las ediciones de [noviembre](https://www.eia.gov/outlooks/steo/archives/nov26_base.xlsx) y [diciembre](https://www.eia.gov/outlooks/steo/archives/dec26_base.xlsx) de 2026 del *Short-Term Energy Outlook* de la U.S. Energy Information Administration. [Archivo y fechas de publicación](https://www.eia.gov/outlooks/steo/outlook.php) · [Condiciones de reutilización](https://www.eia.gov/about/copyrights_reuse.php).

`steo` acepta los dos originales verificados. Los instantes de esta prueba corresponden a su recepción local redondeada al segundo siguiente. Una descarga nueva debe utilizar su propia fecha de recepción. Para la divergencia entre la cabecera de diciembre y la tabla del archivo se usa como límite conservador el día siguiente a la fecha más tardía.

```sh
python -B -m buy_the_dip_global_cycle_v1 steo \
  --issue ../nov26_base.xlsx 2026-12-30T11:16:22Z \
  --issue ../dec26_base.xlsx 2026-12-30T11:15:11Z \
  --out ../refino.json
```

El adaptador extrae trece series de las tablas 2, 4a y 4b. Suma gasolina y destilados, incorpora importaciones netas a la producción y utiliza la capacidad y utilización de las refinerías del país. Calcula un diferencial aproximado con 42 × (2 × precio mayorista de gasolina + precio mayorista de diésel) / 3 menos el coste de adquisición del crudo. La [explicación de la EIA sobre diferenciales](https://www.eia.gov/todayinenergy/detail.php?id=1630) aclara qué costes quedan fuera. Este indicador nacional no representa el margen de una planta concreta.

Se conservan los últimos 18 meses marcados como históricos por cada edición. Los datos recientes pueden ser provisionales. Las medias trimestrales se calculan a partir de los tres meses con igual peso. En el mes común de octubre, la suma de inventarios de gasolina y destilados pasó de **307,346 a 309,894 millones de barriles** entre ambas ediciones. Es una revisión de la estimación de octubre. La captura local del 30 de diciembre no demuestra que MIDAS dispusiera de estas cifras en noviembre.

El filtro industrial se abstuvo. Faltan gasto de inversión, altas y cierres comprometidos, coste marginal, curva y diferencial normal. No se completan con el precio de la acción. La evidencia de refino no se extrapola a otras industrias.

## Evidencia del pódcast y límites

`corpus` coteja 14 marcas de escucha de [reseñas derivadas](../buy_the_dip_state/reviews/) y rechaza invitados señalados, posiciones fuera del audio y textos de plantilla. El fichero [evidence.py](evidence.py) fija los identificadores. Los tiempos se refieren al audio revisado y pueden diferir de la versión de vídeo. Las siguientes son pistas para revisión, sin citas literales ni certificación de los hablantes.

| Tema | Episodios y minutos seleccionados |
| --- | --- |
| Solvencia | NjMXlb6pPDc 27:13 · GuTe-zWK7Ag 33:15 · 6hmNp6N8Gdo 23:05 · HBXcRvP29f8 44:08 |
| Valoración | NjMXlb6pPDc 34:01 · 6hmNp6N8Gdo 16:14 · O_20WOPPhE4 12:58 |
| Asignación y riesgo de dilución | 5SGLgwvrv4U 24:24 · -EL1QLkTi_A 11:18 · op5BrwVC36E 41:35 · ckJ0cRRc7DE 14:04 |
| Ciclo, capacidad e inventarios | 1aXx6NZMf-M 09:28 · 5SGLgwvrv4U 25:00 · O1I_LIAw36o 09:53 |

La [metodología de investigación](../research/BUY_THE_DIP_SOURCE_STRATEGY.md) distingue ideas recurrentes, hipótesis concretas y opiniones de invitados. Por ejemplo, la caída de existencias por sí sola puede ser compatible con una recuperación lejana. El algoritmo exige confirmaciones adicionales. Los parámetros numéricos y la clasificación de fases son decisiones de diseño de MIDAS. Ninguna reseña modifica las reglas al llegar un episodio.

El seguimiento ya está en marcha. Falta contrastar los audios y completar los datos financieros e industriales con su fecha de disponibilidad. El [manifiesto de la cohorte](campaign.json) y el [diario](ledger.json) distinguen la observación, las decisiones y las operaciones. Consultar el [contraste internacional y sus límites](VALIDACION.md) antes de utilizar cualquier resultado. Las aperturas se admiten solo con evidencia recibida a tiempo. Una señal sin apertura verificable no demuestra ejecución.
