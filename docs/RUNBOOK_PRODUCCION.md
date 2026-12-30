# MIDAS · Operación en Idea Lab

La producción canónica reside en `idealab2026/laboratorio-cuantitativo` y su
GitHub Pages. Código, diarios impersonales, pruebas y automatismos se conservan
en el mismo repositorio institucional. Arquitectura: GitHub público, Actions y
Pages; coste cero siempre. Credenciales de Actions en GitHub Secrets. El respaldo
local usa la sesión institucional de `gh` guardada en el llavero del usuario.

## Ejecución de los motores en el Mac

Los workflows de ejecución permiten seleccionar un runner propio con la variable
de repositorio `MIDAS_EXECUTION_RUNNER=mac`. La selección exige el repositorio
institucional y `main`; las comprobaciones de PR y otras referencias conservan
Ubuntu. Con la variable ausente o en `hosted`, se conservan los runners alojados.
El Mac utiliza las etiquetas `self-hosted`, `macOS` y `midas`.

La captura, el reloj y sus consumidores mantienen los mismos grupos de
concurrencia, controles de sesión y libros. Cada job del Mac crea un entorno
Python independiente. El paquete completo requiere Apple Silicon nativo;
Weekly ML conserva TensorFlow 2.21.0 con la distribución disponible para macOS.
No se ejecuta un segundo motor directo fuera de los bloqueos de Actions.

El procedimiento verificable está en [MAC_RUNNER.md](MAC_RUNNER.md), con
instalador `scripts/install_macos_runner.py`. Este verifica la identidad
institucional, el paquete oficial, la aprobación obligatoria de contribuciones
externas, el runner conectado y la ausencia de trabajos pendientes antes de
cambiar el destino. Los trabajos ya en cola no se trasladan al cambiar la
variable. La opción explícita `--cancel-unstarted` permite retirar intentos de
`main` cuyo intento y jobs se hayan comprobado sin inicio, y exige confirmar su
cancelación. Si se observa un trabajo iniciado o un estado incierto, bloquea el
cambio. El instalador no vuelve a ejecutar órdenes antiguas.

`mac-runner-check.yml` permite comprobar el host, Python y las dependencias de
observación sin escribir en los libros. Un runner conectado o una comprobación
correcta no acredita operaciones económicas: se necesitan los recibos y la
lectura posterior de los libros publicados.

El Mac aporta la ejecución, pero Actions sigue coordinando los jobs. Esta
opción no sustituye el servicio de GitHub cuando este falla antes de crear o
entregar un job. Tampoco crea un plan previo a una apertura que ya pasó.

## Vigilancia de precios durante la sesión

Tras publicar la apertura, el reloj compartido intenta leer el último cierre
de un minuto disponible en cada minuto de la sesión XNYS. Conserva los límites
de antigüedad y las ventanas de cada motor. Si una consulta se retrasa, pasa
al minuto actual. Los mínimos y máximos del día no acreditan una operación.

Para IL-044, cada control guarda la hora de la última vela de un minuto
recibida por valor. Si el primer control sigue viendo una vela anterior
o falta un precio, se permite una segunda consulta a los 38 segundos
del mismo minuto. Solo se consulta la posición protegida que sigue en
cartera, dentro del presupuesto original. La segunda lectura solo sirve
para comprobar las salidas de protección con el cierre del minuto recién
terminado. Nunca se buscan cruces en minutos anteriores. Se omite si hay
órdenes de apertura pendientes, cambios por publicar, restricciones del
proveedor o menos de seis minutos hasta el cierre. La vigilancia sigue
dependiendo de cuándo llegue cada precio y puede perder cruces breves.

En las sesiones largas, el primer trabajo cede la vigilancia al segundo dentro
del mismo flujo y grupo de exclusión. El relevo lee los diarios publicados
y exige la misma huella del plan. En un cierre anticipado o un arranque tardío
puede bastar un trabajo. Los últimos cinco minutos mantienen los controles
de salida semanal y diaria. Un reinicio o un relevo lento puede dejar huecos.

Cada modificación de una cartera se publica de inmediato y se coteja con
`origin/main`. Si solo hay observaciones, se agrupan durante unos cinco minutos.
En cada versión de `data/operational-clock.json`, `watch_checks` recoge las
horas del lote, la cobertura y los símbolos sin precio. Si el proveedor limita
las consultas, el reloj espera dos, cuatro y hasta ocho minutos entre intentos.
Comprobar el último control efectivo y los recibos de cada cartera.

## Respaldo del arranque desde el Mac

`scripts/clock_wakeup.py --state ruta_local/estado.json` permite que un LaunchAgent
del propietario compruebe el arranque cada tres minutos. El equipo debe estar
encendido, con sesión iniciada y conexión. Selecciona `idealab2026` para ese
proceso y verifica su identidad antes de consultar o despachar un workflow.

El calendario XNYS limita la preparación a la franja entre 75 y 15 minutos antes
de abrir. Si falta el lock de la sesión y la salud de la fuente previa está
verificada, despierta `preopen-clock-backup.yml` de main, que vuelve a validar los
datos y despacha el operador existente. Con un lock válido, puede despertar ese
operador durante la preparación, cada quince minutos durante la sesión y una vez
entre 65 y 10 minutos antes del cierre si el reloj no está activo.

Después de los 90 minutos de margen exigidos tras el cierre, puede despachar la
captura común con sus consumidores si falta la salud publicada de esa sesión.
La captura conserva su propio control de calendario y sus comprobaciones de
fuente. Se inspeccionan todos los estados no terminales antes de cada despacho.

Si GitHub deja en cola una recuperación de fuente activada por un cambio de
código, el respaldo comprueba si otra captura ya cubrió esa sesión. Solo trata
como superado un único `push` de `main` que lleva al menos 24 horas sin cambios
en su primer intento y que nunca creó trabajos. Comprueba el identificador de
la ejecución que publicó la salud, el éxito de esa captura posterior en el
mismo workflow y el estado del intento antiguo tras consultar todos sus trabajos.
El registro local conserva ambos identificadores. El estado remoto sigue visible
hasta que GitHub lo corrija. Una segunda entrada, una captura programada o manual
en cola, un trabajo iniciado o una respuesta dudosa impiden otro despacho.
El reloj y el respaldo de preapertura mantienen el bloqueo ante cualquier cola.

Si una comprobación posterior termina en fallo tras volver a publicar la misma
captura verificada, el respaldo consulta el informe que existía en el commit
de partida de esa ejecución. Exige la misma sesión, instante de captura y
huellas de la fuente original, las revisiones y la vista de negociación.
Busca como máximo en cuatro ejecuciones, en orden temporal inverso, y exige una
que haya terminado con éxito después del envío en cola. Solo usa esa prueba
para descartar la cola antigua. Los fallos de los consumidores siguen visibles
y los reintentos conservan sus límites. El registro distingue la comprobación
fallida (`failed_recheck_run_id`) de la captura válida (`verified_capture_run_id`).
Si existe un bloqueo, identifica la ejecución, el estado y el número de entradas
en ese estado (`blocking_run_id`, `blocking_status`, `blocking_count`).

Los pases de comprobación previa y recuperación exclusiva de fuente llevan un
título de ejecución propio. La selección multicriterio, GS Quant y el runtime público comprueban ese
título antes de aceptar un evento dependiente de captura. La cadena económica
continúa después de las capturas normales verificadas.

El registro local guarda la intención antes de solicitar el arranque. Un timeout
ambiguo queda pendiente de conciliación en ese registro. Cada preparación,
precierre y captura dispone de una solicitud por sesión. La tarea de vigilancia
debe consultar ese registro y los trabajos remotos antes de decidir una
recuperación. El motor conserva la responsabilidad de validar el lock, observar
cotizaciones y escribir los diarios canónicos. Confirmar su ejecución económica
mediante los recibos y la lectura posterior de los libros publicados.

La respuesta del despacho conserva el ID y la URL del trabajo real. Para la
captura, el respaldo concilia ese recibo y permite hasta dos reintentos del mismo
workflow cuando GitHub confirma un fallo, timeout o error interno de arranque terminal. Exige ausencia de
otra captura activa, espera al menos quince minutos entre solicitudes y vuelve
a comprobar la ventana causal. Cada reintento repite la verificación de la fuente
inmutable y la recuperación de barras antes de los consumidores. Las cancelaciones,
las solicitudes ambiguas y los recibos que no coinciden quedan pendientes de
revisión. La recuperación de fuente puede continuar durante la preapertura
mientras el calendario la admita. El arranque del reloj exige su salud verificada.

## Captura y contabilidad diaria originales

1. `market_data_xnys.yml` captura la sesión XNYS recién cerrada a las 23:07 UTC
   laborables. Verifica el calendario, el universo congelado de 503 valores más
   SPY y barras RAW con fecha exacta, volumen y acciones corporativas.
2. El snapshot inicial es inmutable. `collect.py --phase recover` solo añade
   cotizaciones realmente ausentes mediante revisiones enlazadas por SHA. Tiene
   hasta 48 reintentos aislados; valores retirados del mercado permanecen ausentes.
   Nunca sustituye un activo ni una observación previamente registrada.
3. Después de publicar la fuente, se encadenan los consumidores originales:
   `classic_sp500`, `buy_the_dip_strategy`, `capital_cycle`, `weekly_ml_daily`,
   `timesfm_daily` y `timesfm_one_day`. También conservan sus horarios de respaldo.
   RSP es independiente del universo común; su lector exige una barra RAW fechada
   válida y reintenta de forma acotada antes de declarar ausencia.
4. `market_data/source_health.json` separa cobertura de fuente, resultados de jobs
   y libros actualizados o pausados. `strategy_state/dashboard.json` es la vista
   derivada de los diarios. Su fecha de generación no es un cierre de mercado.
5. Para una recuperación explícita dentro de la ventana causal, ejecutar el mismo
   workflow con `capture_session=true` y `run_consumers=true`. No admite seleccionar
   una sesión pasada. Una recuperación manual no demuestra continuidad programada:
   verificar después un nuevo ciclo natural y una sesión económica nueva.

Conservar señales, órdenes, fills simulados, cash, costes y NAV de cada campaña.
Cotizaciones ausentes o inválidas bloquean la transición correspondiente; nunca
se rellenan con el último cierre. Una cuarentena de una única sesión recién
cerrada puede liquidarse con retraso si conserva las órdenes fijadas al cierre
anterior y dispone de todas las barras comunes exactas. Reutiliza las mismas
comisiones, deslizamiento y reglas conservadoras de stop/objetivo. Las nuevas
marcas y operaciones incluyen fecha real de registro, hashes y aviso visible de
cálculo tardío; no acreditan ejecución puntual. Se rechazan huecos de varias
sesiones, señales históricas reconstruidas y acciones corporativas sin resolver.
Las nuevas decisiones se fijan antes de la siguiente apertura XNYS.

## Otros calendarios y campañas

Weekly ML, TimesFM semanal y selección multicriterio conservan sus horarios y señales congeladas;
no deben ejecutarse artificialmente como estrategias diarias. La campaña genética
conserva sus tres cohortes y requiere un traspaso de writer verificado antes de
activar `GENETIC_PUBLIC_ACTIVE`. No mezclar históricos ni crear otra cohorte para
ocultar un hueco. Las antiguas campañas de ocho activos/IBEX y modelos cuantitativos de referencia están
archivadas por su contrato original desde el 13/10/2026; conservar sus resultados
sin tratarlas como participantes activos del universo S&P 500.

El inventario tiene 64 estrategias. Disponer de código o de 47 diarios históricos
recuperados no demuestra que las 64 estén operativas. Consultar fechas, estado,
universo y comparabilidad de cada fila; no ordenar campañas incompatibles juntas.

## Prototipos separados

`public-market.yml`, los libros HMAC alternativos y las demos con precios
artificiales son desarrollos separados del motor original. Sus permisos y gates
propios siguen vigentes. No activarlos como un segundo writer para recuperar el
motor original ni atribuirles sus diarios. Capital virtual con cotizaciones reales
es paper trading; la demo de 23 estrategias usa precios artificiales y no acredita
resultados de mercado. Una simulación no garantiza ejecución de broker idéntica.

## Auditoría y retirada del origen

El auditor diario de ChatGPT «AUDITOR - MIDAS · IDEA LAB» comprueba la fuente,
los workflows, los diarios y la web institucionales, además del seguimiento de
las tesis. No depende de la UI, Worker ni repositorios personales del producto anterior. No confundir tests verdes, publicación, recuperación manual y continuidad
natural. Alertar solo de cambios materiales, preservando las incidencias abiertas.

El propietario autoriza retirar MIDAS del entorno anterior después de probar sustitución
funcional, conservación de históricos, acceso a documentos de trabajo impersonales,
restauración y continuidad. Hasta entonces conservar el respaldo y el fallback;
no detener automatismos originales ni afectar otras áreas. No activar servicios
de pago, facturación ni infraestructura Cloudflare para resolver esta migración.

### Recuperación de una interrupción de cotizaciones

La captura común reintenta a las 01:07 UTC las observaciones ausentes, mediante
revisiones enlazadas por SHA sin cambiar capturas anteriores. Weekly ML corre
tras la publicación común (00:17 UTC y respaldo 03:27 UTC). Los horarios reales
de GitHub Actions pueden retrasarse; un proceso verde no acredita que todas
las carteras hayan podido valorarse.

Si ya pasó la siguiente apertura, no ejecutar órdenes antiguas para rellenar el
hueco. En `MIDAS classic passive mark-only recovery` seleccionar `inactive`; en
`MIDAS Weekly ML daily paper` activar `recover_inactive`. Ambos usan el bloqueo
del escritor económico correspondiente, comprueban primero sin escribir y
registran únicamente cierres reales consecutivos (máximo cuatro sesiones).
Se conservan cartera, cantidades, coste e histórico; las órdenes cuya apertura
se perdió quedan canceladas y documentadas. El día parcial actual se mantiene
inactivo y la reanudación se fija en una apertura futura. Los derechos de cobro
corporativos conservan su valoración provisional y no se convierten en efectivo.
Las acciones corporativas no revisadas o cotizaciones ausentes siguen bloqueando
la recuperación; nunca usar cierres rellenados ni resultados sintéticos.

## Recuperación verificable de discrepancias del proveedor

La captura diaria original sigue siendo inmutable. Si una barra diaria de Yahoo
presenta un rango imposible, se conserva rechazada. Solo se puede añadir una
observación derivada si la cinta de cinco minutos cubre toda la sesión regular
XNYS, sin huecos ni barras inválidas, y sus aperturas y cierres coinciden con los
anclajes diarios RAW. H/L proceden de los extremos realmente observados en esa
cinta; O/C y volumen conservan los valores diarios. No se recortan rangos al
precio de apertura ni se rellenan intervalos. La revisión conserva ambos cuerpos
HTTP originales, sus URLs, hashes y el método `yahoo_regular_range_daily_ocv_v1`.
El lector vuelve a verificar y reproducir la derivación al consumirla.

Una cartera pasiva sin stops ni ventas pendientes puede valorarse con el cierre
fechado coincidente de las lecturas diaria e intradía, aunque no exista un rango
completo. Esos registros se guardan aparte en `XNYS/FECHA.closes/`, con alcance
`passive_nav_only`; nunca entran en el mapa canónico de barras ni permiten
compraventas o señales intradía. Se conservan posiciones, caja, operaciones e
histórico anteriores. Dividendos, splits, conflictos de cierre o ausencia de un
cierre terminal siguen bloqueando la recuperación hasta su revisión.

## KVUE → KMB — revisión de la liquidación de fracciones (2026-11-24)

### Evidencia incorporada

- [Kenvue Form 8-K, 2 de noviembre de 2026](https://www.sec.gov/Archives/edgar/data/1944048/000095015726001147/form8-k.htm): contraprestación de 0,14625 acciones KMB y 3,50 USD por acción KVUE, con efectivo en lugar de fracciones.
- [Prospecto S-4](https://www.sec.gov/Archives/edgar/data/55785/000114036125044277/ny20059815x1_s4.htm): para acciones ordinarias, la fracción se paga en efectivo usando la media de los VWAP diarios de las cinco sesiones anteriores al cierre del canje, redondeando al céntimo.
- [OCC memo 60189, 10 de noviembre de 2026](https://infomemo.theocc.com/infomemos?number=60189): para opciones ajustadas KMB1, OCC comunica una referencia definitiva de 109,2059 USD por acción KMB para el efectivo sustitutivo de fracciones. La fracción de 0,625 por contrato equivale a 68,25 USD. Es evidencia de la valoración en el contrato de opciones, no prueba de recepción de fondos en acciones ordinarias.

### Impacto indicativo sobre los derechos existentes

Lectura del libro clásico en commit 124195cc9cdf10598b7696b91ef16b726b1ca20e. Aplicando, únicamente como comprobación condicional, la referencia OCC a las fracciones de los dos derechos pendientes:

| Libro | Efectivo fijo (USD) | Fracción KMB | Efectivo fraccional indicativo (USD) | Total indicativo (USD) |
|---|---:|---:|---:|---:|
| IL-010 Equiponderación | 35,91 | 0,50056507250 | 54,66 | 90,57 |
| IL-012 Genético congelado | 2257,90 | 0,34802970125 | 38,01 | 2295,91 |

No hay autorización para contabilizar estos totales como fondos disponibles: falta una confirmación de la liquidación de acciones ordinarias acorde con el contrato vigente de `classic_sp500/corporate_actions.py`. El memo OCC no satisface por sí solo el requisito de evidencia del emisor y no confirma una fecha de pago de accionistas.

### Decisión operativa

Conservar intactos los libros, el bloqueo de gasto del derecho pendiente, los NAV ya publicados y la clasificación no certificada. No insertar una revisión en `merger_settlements` ni relajar las verificaciones de `settle_reviewed_claims`. La referencia se documenta para una posterior revisión prospectiva, diferenciando valoración de liquidación y sin reconstruir transacciones históricas.

## IL-061: adaptación prospectiva de momentum mensual (24/11/2026)

Primera pieza de productivización: `scripts/monthly_selection.py::choose_momentum`.
Contrato nuevo, no réplica literal del screener histórico: ranking 12-1 meses
por cierres ajustados de la misma captura, últimos días hábiles XNYS de los
meses de referencia, decisión al cierre mensual y antes de la próxima apertura.
Universo congelado 503, cobertura mínima 90%, hasta 20 valores con momentum
positivo y peso fijo de 4,75% cada uno; el resto queda en efectivo. Si falta
la evidencia de un valor ya mantenido no se emite señal. Ordenación determinista,
fechas de captura, referencias y hash; no se admite cierre posterior ni relleno.

Estado: contrato de selección en desarrollo, con pruebas offline. No hay
cartera activa IL-061, feed de precios ajustados acreditado ni writer de órdenes.
El siguiente gate es validar la procedencia y disponibilidad de los precios
ajustados, vincular un diario independiente de señales y un simulador causal de
órdenes con costes, y observar una primera apertura natural. Mantener los
libros mensuales IL-038/039 y sus hashes intactos; no activar el prototipo HMAC
alternativo como segundo escritor. No atribuir rentabilidad al screener histórico.

### Contrato de captura IL-061 (24/11/2026)

`capture_momentum_internal` permite capturar las dos anclas ajustadas de cada
instrumento en una misma descarga Yahoo por lotes de hasta 40, únicamente en
la ventana causal del cierre mensual. Rechaza anclas ausentes, ambiguas y
cambios de ticker que requieren revisión; conserva recibos normalizados y
hashes, no cuerpos HTTP originales. El fichero se crea exclusivamente fuera
del repositorio y sin sobreescritura; requiere confirmación explícita de
los derechos de uso interno ya definidos por el contrato Yahoo. No se modifica
el feed común RAW, no se programan descargas aún y no se crean señales ni fills
retroactivos. La prueba con proveedor real, persistencia interna entre runs y
el diario independiente de IL-061 siguen pendientes.

## Cohorte GS Quant inspirada — 25/11/2026

Revisión de https://github.com/goldmansachs/gs-quant (Apache 2.0) y
https://developer.gs.com/docs/gsquant/api/timeseries.html:
statistics (z-score, OLS), technicals/econometrics (volatilidad, retornos),
timeseries/backtesting (cestas) son referencias matemáticas locales; las
consultas de datasets, precios de derivados y riesgo remoto requieren Marquee.
La implementación es independiente, con NumPy, no importa código GS ni usa
credenciales GS. No representa estrategias propietarias ni recomendación.

GS-01: ranking de momentum de 20 sesiones dividido por volatilidad de log
retornos; GS-02: reversión z < -1,5 frente a 20 cierres anteriores; ambas
hasta 10 nombres con peso 9%. GS-03: equal risk contribution sobre una cesta
predefinida de 12 acciones, covarianza con shrinkage diagonal 20%. GS-04:
pares predefinidos, OLS de log precios con 20 observaciones previas y z-score
fuera de la regresión, correlación mínima 0,4; hasta cinco pares dollar-neutral
(9% por pierna), 3% anual de préstamo supuesto, sin acreditación de disponibilidad
de préstamo. GS-05: ranking 50% momentum, 30% baja volatilidad, 20% reversión
a cinco sesiones, hasta 10 nombres. Todos limitados al 90% de exposición bruta.
SPY 90% + caja es referencia de exposición para las estrategias largas.

Señales diarias fijadas al cierre antes de la próxima apertura, 21 snapshots
comunes consecutivos, mínimo 350 series completas de 503, sin imputar ni unir
splits/renombres. Precios RAW, dividendos reconocidos al ex-date, splits de
posiciones requieren revisión. 100.000 USD virtuales por libro, comisión 10 pb
y deslizamiento 5 pb por lado. Ejecución OHLC de apertura siguiente registrada
después del cierre, identificada explícitamente como simulación, no ejecución
observada. No retroceder señales ni rellenar operaciones ausentes. Si falta
precio de un objetivo se cancela el rebalanceo; si falta marca de tenencia,
se bloquea el libro. Conserva el inventario histórico de 64 entradas y muestra
la cohorte aparte en la misma página de competición; no se fusiona el ranking
certificado anterior ni se añade riesgo real. El primer cierre válido del
25 de noviembre inicia los libros y el primer rebalanceo es la apertura
siguiente que fije el calendario XNYS. Workflow aislado consume la fuente
común, con dos respaldos nocturnos y exclusión mutua del writer.

Desde la sesión del 4 de diciembre, la cohorte conserva las simulaciones
históricas ya registradas y cancela los rebalanceos sin ejecución de apertura
observada. El reloj compartido puede ahora congelar decisiones GS anteriores a
la apertura y registrar rebalanceos paper a partir de cotizaciones frescas,
con costes y posiciones cortas simuladas. El calendario, el límite de consultas
y la disponibilidad de cotizaciones pueden impedir la ejecución. Los dividendos
corresponden a las posiciones del cierre anterior, incluso si se rebalancea a la
apertura. Una señal o un precio observado sin liquidación no es una operación.

### GS Quant: trazabilidad de apertura y sesión reducida (26/11/2026)

Cada NAV nuevo registra `opening_execution` con resultado explícito de la orden
previa: sin orden, sin cambio, simulada o cancelada; si faltan barras exactas o
hay splits se conservan los símbolos afectados y cero fills. El siguiente
pronóstico no borra ese resultado. Además de comprobar el hash de la señal,
la fecha de emisión debe estar entre el cierre real de la sesión de origen y
la apertura real de destino, según XNYS. No se modifican las seis señales ya
congeladas el 25/11 ni el NAV inicial. La sesión del 27/11 cierra a las 18:00 UTC;
la liquidación OHLC sigue registrándose tras el cierre, sin certificar fill
observado ni disponibilidad real de préstamo.

## Dividendos durante salidas semanales pendientes — 08/12/2026

Una cartera Weekly ML pausada por `unobserved_weekly_exit` sigue conservando
sus posiciones. El motor diario puede recuperar su siguiente cierre con un
dividendo en efectivo únicamente cuando la revisión del emisor identifica
exactamente el importe, la fecha ex, el registro y el pago, y las posiciones
son anteriores a la fecha ex. Los splits siguen requiriendo otro tratamiento.
La revisión se registra en `market_data/corporate_action_reviews.json`.

El dividendo y la valoración se escriben conjuntamente, con un recibo por
cartera, símbolo y sesión. Se conserva el modelo paper de reconocimiento en
la fecha ex; no representa un pago real anterior al día anunciado. Repetir
el cierre no duplica el ingreso. La salida observada posterior incluye este
ingreso en el P&L de la posición, sin volver a sumarlo al efectivo.

Para recuperar el cierre del 7 de diciembre, ejecutar en `main` el workflow
`tfg_ahp_forward_daily.yml` con `preflight_only=false` y `recover_gap=false`, y Weekly ML
diario con `preflight_only=false` y `recover_inactive=false`. Primero deben
estar integradas las revisiones AIZ/ADI y el soporte contable de Weekly ML.
Comprobar después los libros publicados: una valoración recuperada conserva
las pausas y no acredita ventas no observadas. Completar estas correcciones
antes del primer plan congelado de la nueva sesión; nunca sustituir un plan
válido ni reconstruir cotizaciones de apertura o precierre a posteriori.


## Admisión de órdenes y efectivo (decisiones desde el cierre del 8 de diciembre de 2026)

Una señal de indicador o un objetivo de cartera no es todavía una compra financiada. Los clásicos reservan su presupuesto completo calculado sobre el NAV del cierre verificado, con el mismo límite de peso y denominador originales; las señales inviables se registran como `signal_discarded`. Las ventas pendientes aportan solo una estimación a partir del cierre, nunca efectivo gastable. Una compra que requiere esas ventas o liberar un hueco se identifica como condicionada. En apertura se repiten las comprobaciones con precios observados, caja efectiva y límites de posiciones. No se recorta una posición clásica ni se reasigna el presupuesto de una señal descartada. Los derechos de cobro no son caja. No se altera ninguna orden previamente congelada ni ningún diario histórico.

Revisión por familia: Weekly ML y TimesFM operan ciclos con cartera previa liquidada y fracciones del NAV; AHP abre un ciclo nuevo con pesos acotados al capital disponible. Capital Cycle y Buy The Dip validan pesos, venden reducciones primero y limitan cada compra al efectivo neto disponible. El genético original dimensiona con el mínimo de su peso objetivo y el 95 % de la caja restante. GS valida exposición bruta (90 %) y caja final en un rebalanceo atómico; Debate Alpha liquida primero y asigna desde la caja liberada. No se impone el tamaño completo de los clásicos a estas políticas distintas. Los objetivos de rotación y las compras dependientes de ventas no son garantías de ejecución.

El diagnóstico público de efectivo se extrae de eventos del libro, separados de las compraventas registradas. Una comprobación de financiación no acredita un precio ni una operación.


## Política de ejecución paper contemporánea — decisión 08/12/2026

La ejecución paper contemporánea es la regla de la competición activa. Las
señales deben quedar fijadas antes de su ventana de ejecución y los fills paper
se registran con cotizaciones verificadas disponibles en esa ventana, incluyendo
costes, hora y trazabilidad. No se inventan fills observados a posteriori.
La excepción de contingencia para ventas obligatorias se especifica abajo.

Se retiran de la competición activa las nueve carteras Weekly ML de liquidación
diferida (IL-028 a IL-036). Su ledger `weekly_ml_state/ledger.json` queda
congelado en su último cierre publicado (04/12/2026). Las instrucciones todavía
pendientes en dicho archivo se conservan como evidencia y quedan sin efecto
operativo. No se transfieren operaciones, NAV ni rentabilidad a otros libros.

El workflow semanal conserva el entrenamiento, los forecasts congelados y su
evaluación diagnóstica. No modifica el ledger de liquidación diferida. Las nueve
carteras IL-019 a IL-027 conservan su propio ledger y su ejecución paper observada.
El uso de OHLC para entrenamiento, evaluación y valoración contable de
posiciones existentes no equivale a simular nuevos fills con información posterior.
La exclusión de la cohorte diferida no certifica por sí sola el resto de motores;
cada mecanismo de ejecución debe verificarse por separado.


### Excepción controlada de contingencia — 08/12/2026

El objetivo del NAV paper es medir la estrategia, no penalizarla por la falta
puntual de observación del reloj de GitHub. El cierre semanal obligatorio de
Weekly ML (IL-019–027) tiene una contingencia en el proceso contable posterior
al cierre: si todavía quedan posiciones del ciclo vigente y falta su venta
observada, puede venderlas a la cotización RAW exacta del último día bursátil
de la semana, con el deslizamiento y la comisión congelados. Se exige el
snapshot común verificado, una barra válida y volumen positivo para cada
posición; RSP usa su fuente independiente de fecha exacta. La excepción
no sustituye ventas ya contabilizadas, no reabre compras fallidas ni revisa
señales, precios límite, efectivo insuficiente u otros rechazos económicos.
Posiciones de otros ciclos, libros suspendidos, datos ausentes y operaciones
corporativas sin reconciliación permanecen excluidos de este automatismo.

Cada venta de contingencia conserva fecha prevista, fecha real de registro,
precio RAW, hash de barra/snapshot y motivo. Se contabiliza como
`simulated_week_close` con recibo `weekly_exit_contingency_v1`; nunca como
`observed_preclose_paper`. El NAV de la simulación incluye este resultado y
la auditoría lo distingue del número de fills observados y de la comparación
certificada de ejecución. La contingencia no altera ningún modelo, regla de
selección ni política de riesgo. Una extensión a otros motores necesita un
adaptador y pruebas propios.

El 08/12/2026 se ejecutaron con cotizaciones observadas las 52 salidas
pendientes desde el 04/12/2026. Se conservan dichas ventas y sus fechas, sin
reconstruir ni duplicar el cierre anterior. No se reescriben los dividendos,
valoraciones ni operaciones históricas.


### Genético original: entrenamiento tras una valoración recuperada

El límite de la fase de entrenamiento es de 105 minutos. El plan exige al menos
120 minutos hasta el plazo de publicación, que sigue siendo 150 minutos antes
de la apertura siguiente. Se mantienen los 60 agentes, las 35 generaciones y
las reglas originales de inversión.

Si el entrenamiento falló pero se conservó una valoración verificada con
`observed_forward_mark_no_new_signals`, puede repetirse el entrenamiento mientras
siga abierta la ventana de señal futura. Esta vía solo congela órdenes para la
siguiente apertura: exige órdenes pendientes vacías, la misma identidad de fuente,
ningún recibo previo de recuperación de señales y ausencia de plan ya congelado.
Añade `recovered_signal_receipts` y conserva efectivo, posiciones, operaciones y
todas las valoraciones previas. Una señal vacía queda registrada igualmente y no
se repite. El cierre ya contabilizado nunca se liquida otra vez.

### Fusiones íntegramente en efectivo y valores retirados

La competición conserva la decisión original y separa el valor retirado antes de pedir precios. Las órdenes independientes mantienen sus pesos. En GS-04 se excluyen las dos patas de una pareja afectada para no abrir una posición sin cobertura. Una cotización ausente por sí sola no acredita una retirada.

Para una nueva adquisición íntegramente en efectivo en USD, el registro verificado es `market_data/symbol_lifecycle_review.json`. La entrada de `retired` identifica la fecha efectiva, el documento del emisor en la SEC, la fecha de exclusión `exclude_from` y la causa `acquired` o `taken_private`. Registrar los términos confirmados antes de cerrar el plan de la sesión afectada. Conservar las fechas y fuentes de los registros anteriores. El objeto `cash_terms` contiene los siguientes datos.

- `kind` vale `all_cash`.
- `usd_per_share` contiene el importe contractual por acción como texto decimal.
- `previous_session` identifica la sesión anterior de la cartera con derecho al cobro.
- `notice` enlaza el anuncio oficial de Nasdaq o NYSE.

La validación de la sesión y del lote precede a la conversión. El diario conserva en `cash_rights` la posición original, las fuentes, la fecha, el importe y su huella. La cartera suma el derecho una sola vez a su patrimonio, usa el cambio observado en las carteras en euros y deja el efectivo disponible intacto. Verificar por separado el pago. No tratar una fusión mixta, una posición corta, un canje de acciones o una oferta sin cierre confirmado como una adquisición en efectivo. Los expedientes anteriores, incluido MKTX, conservan sus propios controles sobre los lotes ya verificados.

## IL-057 · Ichimoku diario del S&P 500

La cartera virtual es independiente del ensayo histórico con Apple. Se incorpora al motor clásico al cierre de Nueva York del 30 de diciembre de 2026 con 100.000 USD en efectivo. No hereda ninguna operación, señal ni rentabilidad. Su primer valor liquidativo se registra al primer cierre válido de la campaña. Hasta el segundo cierre, la rentabilidad queda sin calcular.

El motor recorre las 503 referencias congeladas el 29 de septiembre de 2026. Para cada una exige el último precio de la captura común y las 78 sesiones anteriores del calendario XNYS, consecutivas y con apertura, máximo, mínimo y cierre válidos. Los cambios de símbolo confirmados por la fuente común conservan la identidad original. Las exclusiones y la cobertura específica de IL-057 quedan en el registro diario. Con menos de 453 valores válidos se suspenden las compras. Se mantienen las salidas verificables y los controles de valoración de las posiciones.

Para cada ventana se toma el punto medio entre su máximo y su mínimo. Tenkan usa nueve sesiones y Kijun usa 26. Los dos bordes de la nube visible se calcularon 26 sesiones atrás. El primero es la media de Tenkan y Kijun y el segundo, el punto medio de 52 sesiones. El filtro Chikou compara el cierre actual con el máximo de hace 26 sesiones. La sesión adicional permite calcular también la nube de ayer. [Referencia de cálculo](https://chartschool.stockcharts.com/table-of-contents/technical-indicators-and-overlays/technical-overlays/ichimoku-cloud)

- **Entrada.** Tenkan cruza al alza a Kijun o el precio rompe el techo de la nube. El cierre debe superar la nube, Kijun y el máximo de hace 26 sesiones. Tenkan debe superar a Kijun. Si faltan plazas, se ordenan las candidatas por rentabilidad de 21 sesiones y luego por símbolo.
- **Salida.** Se solicita la venta si el cierre cae por debajo de Kijun o del suelo de la nube, o si Tenkan queda por debajo de Kijun. Las protecciones intradía se activan al observar un descenso del 8 % o una subida del 15 % desde la entrada.
- **Ejecución.** Se admiten hasta ocho posiciones largas, un 15 % del patrimonio por compra y un presupuesto del 95 % para el lote, condicionado al efectivo disponible. Cada lado incorpora el 0,10 % de comisión y el 0,05 % de deslizamiento. El reloj común procesa las órdenes en la próxima apertura observada. Una orden sin ejecución verificada caduca.
- **Comprobación.** Revisar el libro `ichimoku_9_26_52` en `classic_sp500_state/ledger.json`, su cobertura de la misma fecha, la fila `classic_sp500_ichimoku_9_26_52` en el panel y el plan de IL-057. Comprobar señales y operaciones por separado. Utilizar las pruebas en `classic_sp500/tests/test_ichimoku.py` para reproducir los casos sin tocar las carteras.

## IL-068 · Ichimoku semanal del S&P 500

IL-068 parte de 100.000 USD virtuales y tiene su propio libro `ichimoku_weekly_9_26_52`. La primera valoración se programa para el cierre del 30 de diciembre de 2026. La rentabilidad requiere dos valoraciones propias. No se cargan resultados del backtest. El catálogo histórico conserva sus 64 identidades. Las posiciones 65 a 67 corresponden a propuestas de investigación. La competición incorpora la nueva ficha 68 al leer el catálogo verificado y el mapa de carteras.

El reloj valora la cartera en cada sesión. El indicador solo se calcula en la última sesión de cada semana según el calendario XNYS, incluso cuando es jueves por un festivo. Se requieren las 79 semanas completas y consecutivas de cada referencia. La vela semanal reúne la primera apertura, el máximo y el mínimo de todas las sesiones y el último cierre común. Una sesión ausente invalida esa referencia. Se publican las exclusiones y la fecha del último análisis semanal. Por debajo de 453 referencias válidas de las 503 fijadas el 29/09/2026 se suspenden las compras y se admiten salidas válidas.

Las reglas de entrada y salida de IL-057 se aplican a velas semanales, con ventanas de 9, 26 y 52 semanas y desplazamiento de 26 semanas. Se conserva la prioridad por rentabilidad en 21 sesiones diarias, el desempate por símbolo, el máximo de ocho posiciones, los límites del 15 % por compra y 95 % por lote y los mismos costes por lado. Solo se amplía la descarga al cierre semanal. Los demás indicadores conservan su ventana habitual.

Las órdenes caducan si la siguiente apertura no se observa. El primer análisis posible es el jueves 31 de diciembre de 2026 y la primera apertura posible es el lunes 4 de enero de 2027. Las protecciones del −8 % y +15 % se supervisan durante cada sesión mediante cotizaciones observadas. No se reconstruyen operaciones a partir de extremos diarios ni se arrastran órdenes vencidas.

Para verificar la incorporación, contrastar `last_signal_session` y `signal_counts` con la cobertura semanal de `classic_sp500_state/ledger.json`, la ficha `classic_sp500_ichimoku_weekly_9_26_52` y el plan de IL-068. Las pruebas de `classic_sp500/tests/test_ichimoku.py` cubren festivos, huecos, separación de capital, una apertura y una salida de protección entre semana.
