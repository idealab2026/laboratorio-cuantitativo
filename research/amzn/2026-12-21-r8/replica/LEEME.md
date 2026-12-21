# Amazon · modelo R8
Cierre de referencia del 18/12/2026. Fin del periodo el 31/12/2031. Cotización en USD por título. Acciones y magnitudes de la empresa en miles de millones. Tasas en tanto unitario salvo el CSV, que utiliza porcentajes.

Con Python 3.11 o posterior, sin dependencias, ejecutar desde Modelo en una copia descomprimida.

    python3 -B motor.py
    python3 -B contrastes.py
    python3 -B ensayos.py
    python3 -B contraste7.py
    python3 -B crecimiento.py
    python3 -B errores947.py

El primero reproduce escenarios.json aplicando 15 veces el flujo operativo ajustado de 2031. El segundo reproduce los ensayos de sensibilidad. El tercero crea casos.json. El cuarto reconstruye contraste7.json con las referencias históricas, los pares, los cambios de supuestos y la prueba inversa. El quinto reconstruye calculos.json con la decisión, las trayectorias y la transición. El contraste del margen en contraste7.json reconstruye la revisión a partir de los últimos doce cierres. El caso sin ahorros y con cinco años reproduce el precio anterior. El sexto compara los errores de proyectar tasas e incrementos en los mismos cortes históricos. Los estados 1, 2, 3 y 4 significan respectivamente apto bajo supuestos, déficit, incumplimiento del plan y datos inadecuados. La tasa por fechas usa 1.839 días y año de 365,25 días.

registro_motor.json identifica entradas, operaciones, salidas y filtros de los cinco escenarios, con Base, Bajista, Alcista, Extraordinario y Sin guía en ese orden. Un resultado alternativo nunca sustituye al precio central. El plan completo se prueba en el caso Base. No hay probabilidades de cumplimiento.

datos.json contiene las observaciones históricas, los 59 retornos, los resultados y las bandas. En monthly, cada fila ofrece fechas inicial y final, cierres de AMZN, cierres de SPY, interés mensual y los dos rendimientos antes de descontar el interés mensual. Restar la columna de interés a ambos rendimientos para calcular la beta. La regresión con constante anualiza el intercepto por 12. Las ventas, la deuda y los vencimientos se reconstruyen con las fuentes del archivo. series.json y tablas.json contienen el soporte de las figuras y los cuadros. Las tablas incluyen columnas, filas y una nota de lectura. Las operaciones de 9.4 se desarrollan en la tesis y en el registro. Las conversiones en títulos se realizan al precio supuesto del año de liquidación.

El flujo operativo incluye el coste de la remuneración en acciones y se mide antes de la inversión. La salida requiere capacidad financiable y que el mercado pague el múltiplo supuesto. El control de continuidad permite conservar las rentas al sustituir equipos. El método anterior que las limitaba a un ciclo queda sólo como prueba de tensión. El descuento de flujos y los múltiplos de pares son contrastes. No se formulan órdenes ni recomendaciones de inversión.