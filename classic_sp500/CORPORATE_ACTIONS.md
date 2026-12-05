# Canje KVUE → KMB: contabilidad y continuidad paper

El canje efectivo el 2 de noviembre de 2026 transforma cada acción KVUE en un derecho a 0,14625 acciones KMB y 3,50 USD. Las fracciones KMB se liquidan en efectivo. Fuentes: [emisor/SEC](https://www.sec.gov/Archives/edgar/data/55785/000110465926120990/tm2628636d1_8k.htm) y [OCC 60113](https://infomemo.theocc.com/infomemos?number=60113).

OCC publica para los contratos ajustados una referencia temporal basada en KMB mientras se determina el importe de las fracciones. Este laboratorio adopta esa relación exclusivamente como convención de valoración provisional de sus derechos paper. No representa una cotización negociable de KVUE ni acredita el precio final del pago.

El motor registra acciones KMB enteras y un derecho de cobro separado, compuesto por el efectivo fijo y la fracción pendiente. Hasta verificar el pago, ese derecho no aumenta el efectivo disponible para comprar. La parte fraccionaria se valora provisionalmente al cierre KMB de la misma sesión; el efectivo fijo se mantiene a su importe contractual, redondeado a céntimos. Las participaciones fraccionarias de KVUE proceden del modelo paper original; no se atribuye esta política a ningún broker.

Las posiciones KMB previas se conservan y agregan cuando carecen de protecciones incompatibles. El coste original se reparte proporcionalmente entre las acciones recibidas y el derecho de cobro utilizando la referencia temporal de la apertura efectiva; la suma de costes se conserva. Es atribución contable del modelo, no una compra ni un criterio fiscal. Los stops y objetivos del lote convertido se trasladan por la relación económica del canje.

La recuperación conserva los NAV y trades anteriores. Los cierres no procesados se registran como días sin operaciones; las órdenes vencidas y los stops cruzados quedan sin ejecutar. La primera apertura habilitada siempre es futura. El cierre del día parcialmente transcurrido también permanece sin operaciones; sus nuevas señales solo pueden usarse en la siguiente apertura.

Todos los NAV que incorporan derechos sin liquidar llevan una marca de valoración provisional. La fila pública muestra el aviso y queda fuera de la comparación certificada. Una revisión posterior con evidencia del emisor y fecha de pago permite acreditar el efectivo una sola vez. La liquidación se registra como un evento nuevo; no se sobrescriben los NAV provisionales ya publicados.

La recuperación manual se ejecuta desde el workflow existente de recuperación clásica, seleccionando `merger`. Las ejecuciones ordinarias mantienen y valoran los derechos pendientes cada día, incluso si se vende la totalidad de las acciones KMB. Un cierre sin barra KMB o una acción corporativa nueva sin revisar vuelve a bloquear la cartera afectada.

# Canjes en efectivo de AES y TECH del 2 de diciembre de 2026

El [8-K de AES](https://www.sec.gov/Archives/edgar/data/874761/000114036126046489/ef20086798_8k.htm) acredita el canje por 15 USD por acción y un dividendo adicional condicionado de 0,06369 USD por acción para titulares al cierre del 1 de diciembre, pagadero el 7 de diciembre. El [8-K de Bio-Techne](https://www.sec.gov/Archives/edgar/data/842023/000114036126046493/ef20086889_8k.htm) acredita el canje por 73 USD por acción. La sesión anterior ya registrada acredita las posiciones del libro paper; las fracciones de acciones son cantidades del modelo, no una confirmación de broker.

La recuperación explícita `cash_merger` solo admite la cartera equiponderada pausada, sin protecciones ni operaciones retrospectivas. Convierte ambos lotes y el dividendo adicional de AES en tres derechos de cobro separados, valorados conforme a la documentación y redondeados a céntimos según el modelo paper. Hasta verificar el pago esos derechos no son efectivo disponible. Mantiene el coste, las operaciones y los NAV anteriores y marca provisional cada valoración nueva. Requiere todas las sesiones intermedias, fuentes inmutables y dividendos revisados; cualquier carencia bloquea toda la conversión. Los dividendos ordinarios mantienen la política de reconocimiento en ex-fecha del libro, que no acredita el cobro real.

Este procedimiento solo se ejecuta manualmente en el workflow existente `MIDAS classic passive mark-only recovery`, con la opción `cash_merger`. Primero realiza una comprobación sin escritura, aplica el guard de última sesión cerrada antes de publicar y comprueba después que los derechos y el historial sobrevivieron a la publicación. La primera apertura de negociación admitida es futura y depende de un plan y observaciones válidos. La fila provisional queda excluida de la comparación certificada; la reanudación no demuestra continuidad ni capacidad de operar en un broker.

En IL-010 el plan puede seguir admitiendo las posiciones ordinarias cuando el
libro conserva los tres derechos de AES y TECH y sus asientos coinciden
exactamente con el cálculo de las condiciones publicadas. Una discrepancia,
un derecho desconocido o una orden sobre AES o TECH bloquea el plan. El motor
limita las compras al efectivo disponible del libro. Los derechos se valoran
aparte y cualquier abono de AES o TECH requiere evidencia de pago y una
revisión de su asiento.
