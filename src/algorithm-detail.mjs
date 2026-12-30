/**
 * Public, explanatory methodology registry for MIDAS paper strategies.
 * Equations are pedagogical reference models, not a claim that unknown
 * internal hyperparameters, trained weights or orders were recovered.
 * Never import personal history or invent live performance.
 */
const family=(theory,equation,signal,validation)=>({theory,equation,signal,validation});
const CATALOG={
 passive:family(
  "Exposición pasiva de referencia. Sirve para medir si la selección activa compensa su complejidad y costes.",
  "R(t) = NAV(t) / NAV(0) − 1;  NAV(t) = efectivo(t) + Σ acciones(i,t) × precio(i,t).",
  "Mantener el instrumento de referencia entre rebalanceos; registrar dividendos, costes y divisa cuando proceda.",
  "Comparar con el mismo calendario, moneda y fuente de cotizaciones; distinguir seguimiento de índice y cartera invertible."),
 equal:family(
  "Equiponderación: diversificar el peso inicial entre N valores. No equivale a ponderación por capitalización.",
  "w(i,t₀) = 1/N;  NAV(t) = efectivo(t) + Σ q(i,t) × P(i,t).",
  "Reequilibrar solo en las sesiones definidas en el protocolo; no suponer rotación diaria sin evidencia.",
  "Separar efecto del universo de acciones, frecuencia de rebalanceo, costes y supervivencia de los valores."),
 ema:family(
  "Cruce de tendencia suavizada y control de momentum mediante medias móviles exponenciales y RSI.",
  "EMA(t) = α·P(t) + (1−α)·EMA(t−1), α=2/(n+1); RSI = 100−100/(1+RS).",
  "La regla exacta de entrada/salida y los umbrales requieren el archivo de configuración de esta variante; la fórmula solo identifica la familia.",
  "Evaluar desfase de señales, reversión de tendencia, sensibilidad de ventanas y costes de rotación."),
 genetic:family(
  "Búsqueda evolutiva de reglas o parámetros bajo una función de aptitud. La versión congelada aplica parámetros escogidos previamente; no reentrena en cada sesión.",
  "θ* = arg maxθ Fitness(θ);  Fitness(θ) = utilidad(R, riesgo, costes), definida antes de evaluar.",
  "Aplicar reglas congeladas al universo y periodo de la campaña; no interpretar la rentabilidad como prueba de generalización genética.",
  "Exigir evidencia de partición train/test, semilla, límite de búsqueda, sensibilidad y riesgo de sobreajuste."),
 macd:family(
  "Indicador de convergencia y divergencia de medias exponenciales para medir cambios de momentum.",
  "MACD(t) = EMA₁₂(P)(t) − EMA₂₆(P)(t); Señal(t) = EMA₉(MACD)(t).",
  "Los cruces MACD–señal son una posible condición de entrada; filtros de volumen y exposición requieren configuración corroborada.",
  "Examinar costes, whipsaw en mercados laterales, señales en t y ejecución posterior."),
 rsi:family(
  "Reversión a la media a partir de la fortaleza relativa de las subidas y bajadas recientes.",
  "RSI₁₄(t) = 100 − 100/(1 + media_subidas₁₄/media_bajadas₁₄).",
  "Los umbrales 70/30 solo se atribuyen a variantes cuyo nombre lo documenta; en otras quedan sujetos a verificación.",
  "Evaluar tendencias persistentes, señales contradictorias, gaps y costes del paso por efectivo."),
 bollinger:family(
  "Bandas de volatilidad sobre una media móvil. Una ruptura intenta capturar continuación de movimiento, no necesariamente reversión.",
  "Banda_sup(t) = SMA₂₀(t) + k·σ₂₀(t); Banda_inf(t) = SMA₂₀(t) − k·σ₂₀(t).",
  "La ventana de 20 periodos figura en la variante; el multiplicador k y la regla exacta de negociación requieren configuración.",
  "Comprobar sensibilidad a volatilidad, falsas rupturas, dependencia temporal y costes."),
 turtle:family(
  "Seguimiento de tendencia mediante canales de máximos/mínimos precedentes, con salida por una ventana más corta.",
  "Entrada_larga(t): P(t)>máx(P(t−n)…P(t−1)); salida: P(t)<mín(P(t−m)…P(t−1)).",
  "Las variantes 20/10 y 55/20 tienen n/m indicados por su nombre. La evaluación evita usar el máximo/mínimo del futuro.",
  "Analizar mercados laterales, gap overnight, stop, sizing y costes de cambio de posiciones."),
 turtleShort:family(
  "Contrapartida bajista del enfoque Donchian: explotar rupturas de mínimos mediante exposición corta, si el motor lo admite.",
  "Entrada_corta(t): P(t)<mín(P(t−n)…P(t−1)); salida: P(t)>máx(P(t−m)…P(t−1)).",
  "Horizontes documentados en el nombre de cada variante; las operaciones cortas exigen disponibilidad de préstamo y costes.",
  "Modelar financiación y margen, borrow fees, gaps adversos y restricciones legales."),
 lightgbmReturn:family(
  "Gradient boosting sobre árboles para estimar retornos condicionales a variables conocidas antes del corte.",
  "ŷ(t+1) = Σₖ η·fₖ(X(t));  fₖ = árbol entrenado en datos anteriores al corte.",
  "Ordenar activos por retorno previsto bajo restricciones de liquidez; los modelos/pesos realmente entrenados han de estar versionados.",
  "Validación walk-forward, purging, disponibilidad efectiva de features y comparación con baseline."),
 lightgbmDirection:family(
  "Clasificación supervisada del signo del retorno futuro.",
  "p(t) = σ(F(X(t)));  señal = 1[p(t)>τ], con τ fijado fuera de muestra.",
  "La predicción de signo no determina el tamaño del retorno ni la rentabilidad después de costes.",
  "Calibración, precisión direccional, clases desbalanceadas y evaluación económica neta."),
 lightgbmRank:family(
  "Ranking cross-sectional: escoger valores con mejor orden relativo de oportunidades.",
  "score(i,t) = F(X(i,t));  ranking(t) = argsort_i score(i,t).",
  "Seleccionar los primeros K del universo elegible; K, universo y restricciones deben proceder de configuración verificable.",
  "NDCG/IC fuera de muestra, supervivencia de universo, coste de turnover y concentración."),
 mlp:family(
  "Red neuronal multicapa para aproximar relaciones no lineales entre indicadores y un objetivo financiero.",
  "h₁ = φ(W₁X+b₁); …; ŷ = W_L h_(L−1)+b_L.",
  "La arquitectura y los pesos no se reconstruyen desde los diarios NAV; requieren artefactos de entrenamiento.",
  "Separación temporal, regularización, sensibilidad, semillas, drift y contraste contra modelos lineales."),
 lstm:family(
  "Red recurrente con compuertas para dependencias temporales sin incorporar datos posteriores a t.",
  "fₜ=σ(W_f·[hₜ₋₁,xₜ]+b_f); cₜ=fₜ⊙cₜ₋₁+iₜ⊙ĉₜ.",
  "El horizonte de input, features, pesos y criterio de rebalanceo requieren el modelo validado.",
  "Pruebas rolling-origin, embargo temporal, estabilidad de entrenamiento y comparativa ARIMA/naive."),
 arima:family(
  "Modelo estadístico autorregresivo e integrado con componente de media móvil para series temporales.",
  "φ(B)(1−B)^d yₜ = θ(B) εₜ, donde B es el operador retardo.",
  "La elección de (p,d,q), estacionalidad y señal económica necesita su registro de ajuste.",
  "Residuos, estacionariedad, intervalos, recálculo por ventana y baseline de paseo aleatorio."),
 ensemble:family(
  "Combinación de distintos estimadores para reducir dependencia de una única familia de modelos.",
  "ŷ_ens(t) = Σₖ wₖ · ŷₖ(t);  Σₖ wₖ=1.",
  "Ponderaciones y procedimiento de agregación deben fijarse antes de medir el resultado evaluado.",
  "Diversidad de errores, correlación de señales, ablation y mejora incremental neta."),
 ahp:family(
  "Selección multicriterio: integrar señales técnicas, preferencias de riesgo y criterios ordinales mediante AHP.",
  "A·w = λ_max·w; Σwᵢ=1; ratio_consistencia = CI/RI.",
  "Los pesos exactos y las matrices de comparación históricas deben recuperarse de una versión documental, no deducirse de los NAV.",
  "Consistencia de juicios, estabilidad de ranking, sesgo de optimización y restricciones operativas."),
 capitalCycle:family(
  "Capital Cycle: la inversión y la retirada de oferta alteran futuros retornos sobre capital. Combina infrainversión, calidad y catalizadores de cambio de ciclo.",
  "ROIC = NOPAT / capital_invertido; spread = ROIC − WACC; señal = f(disciplina_capex, calidad, giro).",
  "El nombre describe factores de investigación; la ponderación concreta y cada compra/venta requieren el libro original.",
  "Controlar disponibilidad temporal de cuentas, revisiones, concentraciones, liquidez, costes y robustez por sector."),
 buyDip:family(
  "Compra escalonada en caídas condicionada a valoración y situaciones especiales, reservando capacidad de compra para descensos posteriores.",
  "drawdown(t) = P(t)/máx(P(0..t))−1; exposición(t)=f(drawdown, valoración, liquidez).",
  "Los umbrales y tamaño de escalones necesitan un protocolo congelado; no se deducen de una rentabilidad positiva.",
  "Distinguir rebote frente a deterioro permanente, coste de oportunidad del efectivo, supervivencia y drawdown."),
 timesfm:family(
  "Modelo fundacional preentrenado de series temporales en enfoque zero-shot, condicionado a ventanas de precios/retornos.",
  "ŷ(t+1:t+H) = f_preentrenado(x(t−L+1:t)); no implica fine-tuning.",
  "Confirmar la versión de TimesFM, disponibilidad real del modelo y cómo la proyección se traduce en órdenes paper.",
  "Baselines ingenuos, cambios de régimen, precisión de horizontes y ejecución neta."),
 ichimokuWeekly:family(
  "En la última sesión bursátil de cada semana examina las 503 referencias del S&P 500 fijadas el 29/09/2026. Requiere 79 semanas completas y consecutivas. Cada vela usa la primera apertura, el máximo y el mínimo de todas sus sesiones y el último cierre.",
  "En semanas, Mₙ(t) = [máximoₙ(H) + mínimoₙ(L)] / 2. Tenkan = M₉. Kijun = M₂₆. A(t) = [M₉(t−26) + M₂₆(t−26)] / 2. B(t) = M₅₂(t−26).",
  "Compra tras un cruce alcista de Tenkan sobre Kijun o una ruptura de la nube. Tenkan debe superar a Kijun y el cierre debe superar a Kijun, la nube y el máximo de hace 26 semanas. Vende si el cierre cae por debajo de Kijun o de la nube, o si Tenkan cae bajo Kijun. Las órdenes se intentan en la siguiente apertura observada. Cada sesión se vigilan el límite de pérdida del 8 % y el objetivo del 15 %.",
  "100.000 USD virtuales y hasta ocho posiciones. Prioridad por rentabilidad en 21 sesiones y luego por símbolo. Máximo del 15 % por compra y del 95 % por lote, limitado al efectivo disponible. Comisión del 0,10 % y deslizamiento del 0,05 % por lado. Las compras requieren 453 valores válidos."),
 ichimoku:family(
  "Cada cierre de Nueva York se examinan las 503 referencias del S&P 500 fijadas el 29/09/2026. La nube visible hoy se calculó hace 26 sesiones. Se requieren 79 sesiones consecutivas para comparar la señal actual con la anterior.",
  "Mₙ(t) = [máximoₙ(H) + mínimoₙ(L)] / 2. Tenkan = M₉. Kijun = M₂₆. A(t) = [M₉(t−26) + M₂₆(t−26)] / 2. B(t) = M₅₂(t−26).",
  "Compra al cruzar Tenkan por encima de Kijun o al romper el techo de la nube. Deben cumplirse a la vez Tenkan por encima de Kijun y cierre superior a Kijun, a la nube y al máximo de hace 26 sesiones. Vende si Tenkan o el cierre caen por debajo de Kijun, o si el cierre cae bajo la nube. Las órdenes se intentan en la siguiente apertura observada. Durante la sesión se supervisan una pérdida del 8 % y un objetivo del 15 % con precios observados.",
  "Capital virtual inicial de 100.000 USD. Hasta ocho posiciones largas, un 15 % por entrada como máximo y un presupuesto del 95 % del patrimonio para el lote de compras, limitado por la caja disponible. Prioridad por rentabilidad de 21 sesiones y luego por símbolo. Comisión del 0,10 % y deslizamiento del 0,05 % por lado. Si hay menos de 453 valores válidos se suspenden las compras."),
 gap:family(
  "Estrategia intradía basada en diferencia entre apertura y cierre previo.",
  "gap(t) = Open(t)/Close(t−1) − 1; R_OC(t) = Close(t)/Open(t) − 1.",
  "La entrada a apertura exige datos y órdenes factibles a esa hora; la brecha no puede usarse retrospectivamente para comprar al mismo precio sin coste.",
  "Examinar subastas, spreads, capacidad, slippage y selección condicional."),
 momentum:family(
  "Momentum cross-sectional: preferencia por activos con mayor rentabilidad pasada en un horizonte fijado.",
  "mom(i,t) = P(i,t)/P(i,t−L) − 1; selección = top_K(mom).",
  "Frecuencia mensual y tratamiento de delistings y universo histórico requieren auditoría independiente.",
  "Rotación, sesgo de supervivencia, rebalanceo y factores de riesgo."),
 markowitz:family(
  "Asignación media-varianza: optimizar exposición entre retornos esperados y covarianzas estimadas.",
  "min_w wᵀΣw − λ μᵀw;  Σwᵢ=1, con límites de posición.",
  "Parámetros estimados, restricciones y riesgo de inestabilidad deben estar documentados; no inferir de una curva.",
  "Error de estimación, regularización, ventanas rolling y comparación equiponderada."),
 fundamental:family(
  "Filtro fundamental: combinar criterios de valoración, calidad y rentabilidad empresarial antes de seleccionar candidatos.",
  "FCF_yield = FCF / capitalización;  EV/EBIT = valor_empresa / EBIT.",
  "La regla de decisión se fija con los estados financieros disponibles en la fecha de señal y sus revisiones posteriores.",
  "Disponibilidad de informes, sesgos de look-ahead, costes y diferencia entre screening y operaciones."),
 crypto:family(
  "Exposición a criptomercados; la disponibilidad 24/7 y los costes de la plataforma difieren de las sesiones bursátiles.",
  "NAV(t) = efectivo(t) + cantidad_BTC(t) × precio_BTC(t); retorno= NAV(t)/NAV(0)−1.",
  "Sin ledger específico no puede afirmarse qué órdenes se ejecutaron, ni con qué comisión.",
  "Reconciliar timestamps, spreads, comisiones, discontinuidades de exchange y custodia."),
 general:family(
  "El registro permite identificar una estrategia, pero no sustituye su protocolo científico original.",
  "R_acum = 100 × [NAV_último / capital_inicial − 1], si ambos están verificados.",
  "No atribuir señales, umbrales ni pesos no presentes en la fuente técnica del algoritmo.",
  "Exigir código versionado, parámetros, fuentes, reloj causal, sesiones y libro de NAV antes de afirmar comparabilidad.")
};
const priority=[
 [/^(?:classic_sp500_)?benchmark_spy$|benchmark_(?:spy|rsp)/, "passive"],
 [/buy_hold_equal_weight|classic_sp500_buy_hold_equal_weight/,"equal"],
 [/capital_cycle/,"capitalCycle"],
 [/timesfm_.*spy_eur/,"passive"],
 [/buy_the_dip/,"buyDip"],
 [/timesfm/,"timesfm"],
 [/ema_rsi/,"ema"],
 [/genetic|genetico/,"genetic"],
 [/macd/,"macd"],
 [/bollinger/,"bollinger"],
 [/turtle_short_|short_.*turtle/,"turtleShort"],
 [/turtle/,"turtle"],
 [/rsi/,"rsi"],
 [/lgbm_combined|ensemble/,"ensemble"],
 [/lgbm.*ranker/,"lightgbmRank"],
 [/lgbm.*direction/,"lightgbmDirection"],
 [/lgbm|lightgbm/,"lightgbmReturn"],
 [/ensemble|combined/,"ensemble"],
 [/lstm/,"lstm"],
 [/mlp/,"mlp"],
 [/arima/,"arima"],
 [/ichimoku_weekly/,"ichimokuWeekly"],
 [/ichimoku/,"ichimoku"],
 [/gap/,"gap"],
 [/momentum/,"momentum"],
 [/markowitz/,"markowitz"],
 [/fundamental/,"fundamental"],
 [/coinbase|btc|crypto/,"crypto"],
 [/ahp|multicriterio/,"ahp"]
];
export function algorithmTheory(sourceId,group=""){
 const key=typeof sourceId==="string"?sourceId.toLowerCase():"";
 const familyId=priority.find(([matcher])=>matcher.test(key))?.[1]||
  (/multicriterio/.test(group.toLowerCase())?"ahp":"general");
 const detail=CATALOG[familyId];
 return Object.freeze({...detail,familyId,scope:
  "Formulación teórica de referencia; los parámetros, pesos y reglas exactas solo se consideran verificados si constan en el protocolo y código de la campaña."});
}

const spyIntroduction = [
 "Invierte en SPY, un fondo que reúne las empresas del S&P 500. Si el conjunto de esas empresas sube, la inversión suele subir. Si el conjunto baja, suele bajar con él.",
 "Mantiene el fondo durante la campaña. Así podemos comparar lo que gana o pierde un algoritmo que elige acciones con lo que habría pasado simplemente siguiendo el índice."
];
const rspIntroduction = [
 "Invierte en RSP, un fondo con las empresas del S&P 500 que procura dar una parte parecida del dinero a cada una. Así, una empresa pequeña del índice cuenta casi lo mismo que una de las mayores.",
 "Mantiene el fondo como referencia para las carteras que cada semana deciden qué acciones comprar."
];
const euroSpyIntroduction = [
 "Compra y mantiene SPY, un fondo que sigue al S&P 500. Cada vez que calcula cuánto vale esa inversión, pasa su precio de dólares a euros.",
 "El resultado en euros puede cambiar aunque el fondo se quede al mismo precio en dólares. Por ejemplo, si el dólar pierde valor frente al euro, la misma inversión en dólares vale menos euros."
];
const emaIntroduction = [
 "Busca acciones cuyo precio da señales de estar empezando a subir. Calcula dos precios medios para cada acción. El que da más importancia a los últimos días reacciona rápido. El que mira más atrás se mueve más despacio.",
 "Si el promedio rápido pasa de estar por debajo del lento a estar por encima, considera comprar. Antes comprueba que las últimas subidas no hayan sido ya demasiado fuertes. Si en los últimos días pasan a dominar las bajadas, la estrategia da una señal de venta."
];
const geneticIntroduction = [
 "Este algoritmo intenta comprar acciones cuando empiezan a recuperarse y venderlas cuando vuelven a perder fuerza. Antes de empezar la competición se probaron distintas versiones de esa idea con precios del pasado. Se combinaron los ajustes que daban mejor resultado y se eligió una versión que se mantiene fija durante la competición. Eso significa «congelado».",
 "Para decidir si compra, compara dos promedios del precio. Uno da más importancia a los últimos días y el otro tiene más en cuenta los precios de semanas anteriores. Imagina que el primero estaba en 98 dólares y el segundo en 100. Si al día siguiente el primero sube a 101 y el segundo sigue en 100, es la primera señal de que la acción podría estar remontando.",
 "Después compara cuánto ha subido y bajado la acción últimamente. Lo resume en una cifra de 0 a 100. Si las subidas dominan tanto que la cifra llega a 72 o más, descarta la compra. Si las bajadas dominan y la cifra está por debajo de 20, da una señal de venta."
];
const macdIntroduction = [
 "Busca señales de que una acción está tomando impulso. Calcula la diferencia entre un precio medio que reacciona rápido y otro que cambia despacio. Luego compara esa diferencia con lo que venía siendo habitual en los últimos días.",
 "Si la diferencia pasa de estar por debajo de su valor habitual a estar por encima, el algoritmo genera una señal de compra. Si cruza en sentido contrario, genera una de venta."
];
const rsiIntroduction = [
 "Busca acciones que hayan caído mucho en poco tiempo y puedan rebotar. Para medir la caída usa el RSI, una escala de 0 a 100 que compara las subidas y bajadas recientes. Cuanto más dominan las bajadas, más baja la puntuación.",
 "Si la puntuación acaba de bajar de 30, el algoritmo genera una señal de compra. Si más adelante se recupera y supera 55, genera una de venta."
];
const bollingerIntroduction = [
 "Calcula el precio medio de las últimas 20 sesiones y le añade un margen para estimar hasta dónde suelen llegar las subidas. Da un margen mayor a las acciones cuyo precio cambia mucho de un día a otro.",
 "Si el precio sale por arriba de ese rango, el algoritmo busca comprar porque la subida podría continuar. Si más adelante cae por debajo del precio medio, genera una señal de venta."
];
const turtle20Introduction = [
 "Busca acciones que estén subiendo más allá de lo que han subido en el último mes de bolsa. Si una acción cierra por encima del precio más alto de las 20 sesiones anteriores, genera una señal de compra.",
 "Para decidir cuándo salir mira un periodo más corto. Si el precio cierra por debajo del mínimo de las 10 sesiones anteriores, genera una señal de venta."
];
const turtle55Introduction = [
 "Busca una subida capaz de superar varios meses de precios. Compra si una acción cierra por encima de cualquier precio que haya alcanzado en las 55 sesiones anteriores.",
 "Si la acción cambia de rumbo y cierra por debajo del mínimo de las 20 sesiones anteriores, genera una señal de venta."
];
const weeklyReturnIntroduction = [
 "Intenta responder cuánto puede ganar o perder cada acción la semana siguiente. Revisa ejemplos del pasado y compara datos como los cambios de precio o el número de acciones que se negociaron con lo que pasó después.",
 "Con lo aprendido, estima un porcentaje de subida o bajada para cada acción. Elige las mayores subidas previstas que superan su mínimo de entrada."
];
const weeklyDirectionIntroduction = [
 "Intenta calcular qué probabilidad tiene cada acción de terminar la próxima semana por encima del precio al que abrió esa misma semana. Aprende de semanas anteriores en las que ya se sabe si cada acción acabó subiendo o bajando.",
 "Por ejemplo, puede estimar una probabilidad de subida del 65 % para una acción y del 50 % para otra. Da prioridad a la primera si supera el mínimo exigido.",
 "La estrategia busca comprar al abrir la semana y vender todas esas posiciones cuando termina el último día de bolsa de esa semana. Elige la cartera de la semana siguiente con una previsión nueva."
];
const weeklyRankIntroduction = [
 "Busca qué acciones tienen más opciones de quedar por delante de las demás la próxima semana. Para aprender, mira quién quedó arriba y quién quedó abajo en semanas anteriores y estudia qué tenían en común.",
 "El resultado es un orden de preferencia. La cartera elige las primeras acciones de la lista."
];
const weeklyMlpIntroduction = [
 "Usa una red neuronal, un programa que aprende relaciones a partir de ejemplos. Le muestra datos sobre el precio y el número de acciones negociadas en semanas pasadas, junto con lo que subió o bajó cada acción después.",
 "Cada semana le da los datos más recientes. El programa estima cuánto podría subir cada acción y la cartera elige las subidas previstas que queden arriba y superen el mínimo de entrada."
];
const weeklyLstmIntroduction = [
 "Mira las últimas 26 semanas de cada acción en el orden en que ocurrieron. Una subida seguida de varias caídas cuenta como una secuencia distinta de varias caídas seguidas de una subida.",
 "Una red neuronal aprende de secuencias pasadas cuánto puede subir o bajar una acción la semana siguiente. La cartera elige las mejores subidas previstas que superan su mínimo de entrada."
];
const weeklyArimaIntroduction = [
 "Para cada acción, estudia cómo solía moverse la semana siguiente a una subida o una bajada. La regla tiene en cuenta lo que hizo la última semana y cuánto suele variar la acción de una semana a otra.",
 "Con esa regla estima el cambio de la semana siguiente. La cartera elige las mayores subidas previstas que pasan el filtro de entrada."
];
const weeklyEnsembleIntroduction = [
 "Varios modelos estudian las mismas acciones y cada uno prepara su lista de favoritas para la próxima semana. Este algoritmo combina las listas y cuenta cuántos modelos esperan que suba cada acción.",
 "Elige las acciones mejor colocadas cuando suficientes modelos esperan una subida y la subida prevista supera el mínimo de entrada."
];

// Slot IDs identify the strategy even when its journal is loading or unavailable.
const INTRODUCTIONS = {
 "IL-001": spyIntroduction,
 "IL-002": [
  "Compra ocho acciones y dedica la misma cantidad de dinero a cada una al principio. Luego las mantiene durante la campaña. Si una sube más que las demás, pasa a representar una parte mayor de la cartera.",
  "El resultado permite ver si las estrategias que compran y venden esas mismas acciones han mejorado lo que se habría conseguido manteniéndolas."
 ],
 "IL-003": emaIntroduction,
 "IL-004": geneticIntroduction,
 "IL-005": macdIntroduction,
 "IL-006": rsiIntroduction,
 "IL-007": bollingerIntroduction,
 "IL-008": turtle20Introduction,
 "IL-009": turtle55Introduction,
 "IL-010": [
  "Divide el dinero en partes iguales entre las acciones seleccionadas del S&P 500 y las mantiene. Por ejemplo, si hubiera cinco empresas y 1.000 dólares para invertir, empezaría con 200 dólares en cada una.",
  "A partir de ahí, las acciones que más suben ocupan una parte mayor de la cartera y las que caen ocupan menos."
 ],
 "IL-011": emaIntroduction,
 "IL-012": geneticIntroduction,
 "IL-013": macdIntroduction,
 "IL-014": rsiIntroduction,
 "IL-015": bollingerIntroduction,
 "IL-016": turtle20Introduction,
 "IL-017": turtle55Introduction,
 "IL-018": spyIntroduction,
 "IL-019": spyIntroduction,
 "IL-020": rspIntroduction,
 "IL-021": weeklyReturnIntroduction,
 "IL-022": weeklyDirectionIntroduction,
 "IL-023": weeklyRankIntroduction,
 "IL-024": weeklyMlpIntroduction,
 "IL-025": weeklyLstmIntroduction,
 "IL-026": weeklyArimaIntroduction,
 "IL-027": weeklyEnsembleIntroduction,
 "IL-028": spyIntroduction,
 "IL-029": rspIntroduction,
 "IL-030": weeklyReturnIntroduction,
 "IL-031": weeklyDirectionIntroduction,
 "IL-032": weeklyRankIntroduction,
 "IL-033": weeklyMlpIntroduction,
 "IL-034": weeklyLstmIntroduction,
 "IL-035": weeklyArimaIntroduction,
 "IL-036": weeklyEnsembleIntroduction,
 "IL-037": [
  "Busca acciones con un comportamiento atractivo y un riesgo moderado. Primero mira el gráfico de cada acción y deja pasar las que cumplen alguna de sus reglas sobre subidas, bajadas o cambios de precio durante las últimas semanas.",
  "Después compara lo que ganó cada acción, cuánto cambió de precio y cuánto se movió junto con el mercado. Se queda con hasta 15 y dedica más dinero a las que han ganado más en relación con lo mucho o poco que han variado."
 ],
 "IL-038": [
  "Busca industrias que llevan años invirtiendo poco. Imagina que hay pocas minas nuevas de un metal durante varios años. Si más adelante se necesita más de ese metal, las empresas capaces de seguir produciendo podrían venderlo a mejor precio.",
  "Antes de comprar busca empresas con cuentas suficientemente sólidas y una acción que ya dé señales de recuperarse. Cada mes revisa si la falta de inversión, la solidez del negocio y la recuperación siguen justificando mantener la acción."
 ],
 "IL-039": [
  "Busca empresas cuya acción ha caído y que todavía parecen un buen negocio. Compara el precio con el dinero que generan, mira si pueden afrontar sus deudas y busca una razón concreta por la que la situación pueda mejorar.",
  "Compra cuando coinciden un precio atractivo y una señal de mejora. Puede dejar parte del dinero sin invertir si hay pocas oportunidades. Revisa la cartera y puede vender cuando empeora el negocio o el precio ya refleja buena parte de la recuperación."
 ],
 "IL-040": [
  "Entrega a TimesFM, un programa que aprende de secuencias de datos, los precios al final de cada día. Con ellos estima dónde podrían estar las acciones dentro de cinco días de bolsa.",
  "Prefiere acciones con una subida prevista alta cuyo precio normalmente cambia menos de un día a otro. Si el mercado en conjunto va mal según su regla de control, puede guardar el dinero en efectivo. Mide el resultado en euros."
 ],
 "IL-041": euroSpyIntroduction,
 "IL-042": [
  "Entrega a TimesFM los precios al final de cada día. El programa estima a qué precio podría terminar cada acción el próximo día de bolsa.",
  "Da prioridad a las mayores subidas previstas y resta puntos a las acciones que suelen moverse mucho. Si pasan sus filtros y el mercado acompaña, busca comprarlas al empezar el día y venderlas al terminar. Mide el resultado en euros."
 ],
 "IL-043": euroSpyIntroduction,
 "IL-044": [
  "Busca reglas para comprar y vender acciones del S&P 500. Empieza con muchas versiones, las prueba con precios del pasado y puntúa cómo habría funcionado cada una.",
  "Combina y modifica las mejor puntuadas para crear nuevas versiones y repite la prueba. A ese método de selección y combinación se le llama genético. La estrategia toma sus decisiones con las reglas elegidas."
 ],
 "IL-045": [
  "Estudia cuánto varía el precio de las acciones españolas de un día a otro. LightGBM aprende muchas reglas sencillas a partir de esos cambios y las combina para calcular cuánto podría subir cada acción hasta el próximo cierre.",
  "Busca comprar al comenzar el día las acciones con las mejores subidas previstas que superen el mínimo de entrada, y venderlas al terminar el mismo día."
 ],
 "IL-046": [
  "Da a una red neuronal las subidas y bajadas diarias de cada acción española. Con muchos ejemplos del pasado, el programa aprende qué combinaciones de cambios han ido seguidas de una subida al día siguiente.",
  "La cartera elige las acciones con mayor subida prevista que superan el mínimo. Busca comprarlas al empezar el día y venderlas al terminar."
 ],
 "IL-047": [
  "Lee en orden lo que ha hecho el precio de cada acción española día tras día. Una sucesión de pequeños avances puede llevar a una previsión distinta de una caída seguida de un rebote. Una red neuronal aprende de ese orden.",
  "Estima dónde terminará cada acción al día siguiente. Busca comprar al inicio del día las acciones con la mejor subida prevista que pasan el filtro mínimo y vender al cierre."
 ],
 "IL-048": [
  "Estudia si las subidas y bajadas de cada acción española suelen continuar al día siguiente. Con el cambio más reciente y su historial, calcula cuánto podría moverse hasta el próximo cierre.",
  "La cartera busca comprar al empezar el día las candidatas con mayor subida prevista que superan el mínimo, y venderlas al finalizar."
 ],
 "IL-049": [
  "Primero mira cómo se ha movido el precio de cada acción y descarta las que no cumplen sus reglas de entrada. Después compara las que quedan por lo que han ganado y por el riesgo que han mostrado.",
  "La cartera favorece a las que han ofrecido más ganancias en relación con cuánto han variado de precio."
 ],
 "IL-050": [
  "Es un proyecto histórico que estudiaba cómo usar un programa para decidir cuándo operar con criptomonedas. En la documentación disponible consta el mercado que estudiaba. La regla concreta con la que decidía comprar o vender no está documentada en la ficha."
 ],
 "IL-051": [
  "Le muestra a LightGBM ejemplos de acciones en semanas pasadas y cuánto ganó o perdió cada una después. Con esos ejemplos, el programa aprende a estimar el cambio para una semana nueva.",
  "Su respuesta es un porcentaje. Por ejemplo, una previsión de subida del 3 % deja a la acción por delante de otra con una subida prevista del 1 %."
 ],
 "IL-052": [
  "Usa ejemplos de semanas ya terminadas para aprender qué características han tenido las acciones que acabaron subiendo. Con ellas calcula la probabilidad de subida de cada candidata para la próxima semana.",
  "Una acción con mayor probabilidad de subir queda por delante en la selección."
 ],
 "IL-053": [
  "Estudia el historial de cada acción con un programa llamado LightGBM. Usa ejemplos del pasado para estimar a qué precio podría llegar la acción la semana siguiente.",
  "Por ejemplo, si una acción cotiza a 40 dólares, el modelo puede pronosticar un precio de 41 dólares. Da un precio para cada acción en la moneda en la que cotiza."
 ],
 "IL-054": [
  "Para cada acción junta tres previsiones de la próxima semana. Estima cuánto podría cambiar de precio, qué posibilidad tiene de subir y qué precio podría alcanzar.",
  "Luego comprueba si el comportamiento reciente del precio cumple sus filtros y usa las previsiones en conjunto para elegir hasta 30 empresas."
 ],
 "IL-055": [
  "Busca reglas de compra y venta para un solo activo. Prueba muchas combinaciones con sus precios del pasado y les da una puntuación según el resultado de la prueba.",
  "Mezcla y modifica las combinaciones mejor puntuadas para repetir la búsqueda. Al final elige unas reglas para generar las señales de ese activo."
 ],
 "IL-056": [
  "Mira las subidas y bajadas recientes de Inditex y las resume en una cifra de 0 a 100, llamada RSI. Cuando las bajadas dominan, la cifra se acerca a 0. Cuando dominan las subidas, se acerca a 100.",
  "Presta atención cuando cae a la zona de 30 o sube a la de 70. Son los niveles que usa para buscar si un movimiento intenso podría estar a punto de girar."
 ],
 "IL-068": [
  "Al terminar la semana bursátil, examina cada acción del S&P 500 con las líneas de Ichimoku de 9, 26 y 52 semanas. Busca el inicio de una tendencia alcista y espera a la siguiente apertura para intentar comprar.",
  "Mantiene hasta ocho acciones en su propia cartera. Aunque decide por semanas, revisa el riesgo cada día. Puede salir entre semana si el precio alcanza el límite de pérdida o el objetivo de beneficio."
 ],
 "IL-057": [
  "Al cierre de cada sesión compara cada acción del S&P 500 con una franja de precios llamada nube. Busca empresas que empiezan a subir con fuerza y confirma la tendencia con dos líneas que reaccionan a ritmos distintos.",
  "Si hay más candidatas que plazas, da prioridad a las que más han subido en las últimas 21 sesiones. Mantiene hasta ocho acciones y vende cuando la tendencia pierde fuerza."
 ],
 "IL-058": [
  "Busca acciones que empiezan el día a un precio superior al del día anterior. Por ejemplo, si una acción cerró a 50 dólares y al día siguiente abre a 52, el salto entre ambos precios es lo que analiza la estrategia.",
  "Intenta aprovechar que la subida pueda continuar durante el día y busca salir al cierre de esa misma sesión."
 ],
 "IL-059": [
  "Busca ganar si el precio sigue cayendo. Si baja por debajo del menor precio que tuvo en las 20 sesiones anteriores, abre una posición corta. En esa operación se vende primero y se recompra después.",
  "La estrategia cierra esa posición si el precio vuelve a subir por encima del máximo de las 10 sesiones anteriores."
 ],
 "IL-060": [
  "Busca caídas que superen el mínimo de varios meses. Si el precio baja del mínimo de las 55 sesiones anteriores, abre una posición corta. Eso significa vender primero con la idea de recomprar más adelante a un precio menor.",
  "Si luego el precio sube por encima del máximo de las 20 sesiones anteriores, cierra la posición corta."
 ],
 "IL-061": [
  "Cada mes mira cuánto han subido las acciones del S&P 500 en los meses anteriores y hace una lista con ellas. Arriba coloca las que más han subido.",
  "Busca oportunidades entre esas primeras acciones porque parte de una idea sencilla. Una acción que ya venía subiendo puede seguir haciéndolo durante un tiempo."
 ],
 "IL-062": [
  "Es un programa histórico que se diseñó para operar con bitcoin en Coinbase. La ficha identifica qué activo seguía y dónde iba a operar. La regla concreta con la que decidía comprar o vender no está documentada en la ficha."
 ],
 "IL-063": [
  "Busca repartir el dinero para obtener una rentabilidad que compense el riesgo. Estima cuánto puede ganar cada inversión, cuánto suele variar su precio y si suele subir o bajar al mismo tiempo que las otras.",
  "Por ejemplo, juntar dos inversiones que suelen bajar a la vez ayuda menos a repartir el riesgo que juntar dos que se mueven en momentos distintos. El algoritmo tiene en cuenta esa relación al decidir cuánto dinero pone en cada una."
 ],
 "IL-064": [
  "Lee las cuentas de las empresas para buscar negocios que ganen dinero a un precio razonable. Por ejemplo, compara el efectivo que le queda al negocio después de sus gastos e inversiones con lo que cuesta comprar todas sus acciones.",
  "Usa ese tipo de comparaciones para hacer una lista de empresas que merecen estudiarse."
 ],
 "IL-R001": [
  "Quiere saber si se puede anticipar cómo vende una tienda contando coches en su aparcamiento. La idea es comparar días y horas parecidos para ver si hay más o menos visitas de las habituales.",
  "Por ejemplo, si varias tiendas de una cadena reciben más coches que otros años en las mismas fechas, el piloto comprobaría si sus ventas también crecen. Primero necesita imágenes en las que se distingan los coches y que se tomen con suficiente frecuencia."
 ],
 "IL-R002": [
  "Cada semana busca acciones que estén subiendo más que el conjunto del S&P 500. Aplica varias reglas a cada acción. Unas miran cuánto ha subido, otra compara esa subida con la del índice y otras descartan precios demasiado inestables o frenan las compras cuando el mercado va mal.",
  "Las acciones que superan las comprobaciones pueden entrar en la cartera. Elige hasta cinco y deja en efectivo el dinero para el que no encuentra una compra."
 ],
 "IL-R003": [
  "Busca empresas pequeñas y medianas que sigan baratas cuando su industria empieza a recuperarse. Por ejemplo, si los clientes vuelven a comprar y se vacían los almacenes, comprueba si las fábricas están ampliando su capacidad tan deprisa que podría volver a sobrar producto.",
  "Después calcula cuánto ganaría cada empresa en un año normal y si podría pagar sus deudas durante la espera. La R de IL-R003 significa Research, investigación. Fue la tercera propuesta de la lista y participa con un diario de simulación independiente."
 ],
 "GS-01": [
  "Busca acciones que hayan subido con cierta regularidad. Primero comprueba que hayan ganado valor en el periodo que estudia. Luego compara esa ganancia con lo bruscos que suelen ser sus cambios de precio.",
  "Si dos acciones han subido lo mismo, da prioridad a la que ha llegado hasta ahí con menos altibajos."
 ],
 "GS-02": [
  "Busca acciones que cotizan mucho más abajo de donde venían cotizando y podrían recuperar parte de la caída. Mide lo raro que es el descenso para cada acción.",
  "Una caída de 5 dólares puede ser normal en una acción que se mueve mucho y excepcional en otra que suele ser estable. El algoritmo favorece los descensos que resultan más inusuales para su propia acción."
 ],
 "GS-03": [
  "Reparte el dinero para que ninguna acción explique una parte demasiado grande de las subidas y bajadas de toda la cartera. Mira cuánto suele oscilar cada acción y con cuáles suele moverse a la vez.",
  "Puede dedicar menos dinero a las que tienen cambios grandes o se mueven junto a muchas de las demás. La idea es repartir el riesgo de forma más equilibrada."
 ],
 "GS-04": [
  "Estudia parejas de acciones que normalmente suben y bajan juntas. Si una se encarece mucho en relación con la otra, se prepara para una posible vuelta a su relación habitual.",
  "Compra la que se ha quedado atrás y abre una posición corta en la otra. Esto equivale a venderla primero para recomprarla después. La estrategia intenta ganar si la distancia entre las dos vuelve a reducirse."
 ],
 "GS-05": [
  "Combina tres pistas. Da puntos a las acciones que han subido durante el periodo que estudia, a las que suelen oscilar menos y a las que han retrocedido en los últimos días.",
  "Con esas tres notas prepara una clasificación y elige las que suman más puntos. Así puede escoger una acción con buena trayectoria que acaba de bajar un poco."
 ],
 "GS-SPY": [
  "De cada 100 dólares de la cartera, asigna 90 a SPY, un fondo que sigue al S&P 500, y deja 10 en efectivo.",
  "Este resultado sirve de referencia para ver si las reglas de selección y reparto de dinero de GS Quant consiguen mejorar lo que habría pasado siguiendo el índice."
 ]
};

export function algorithmIntroduction(slot){
 return Object.hasOwn(INTRODUCTIONS,slot)?INTRODUCTIONS[slot]:[];
}

export function paperLeaderboard(entries){
 if(!Array.isArray(entries))throw Error("Invalid paper leaderboard source");
 const rows=entries.filter(row=>row&&!row.candidate&&
  row.record&&typeof row.record.return_pct==="number"&&
  Number.isFinite(row.record.return_pct)&&
  typeof row.record.first_session==="string"&&
  /^\d{4}-\d\d-\d\d$/.test(row.record.first_session)&&
  Number.isInteger(row.record.session_count)&&row.record.session_count>=1);
 return [...rows].sort((a,b)=>b.record.return_pct-a.record.return_pct||
  a.id.localeCompare(b.id))[0]||null;
}

/** The catalogue's IL-001..064 identities refer to the original campaigns.
 * The independent institutional feed reuses some of those slots for new books;
 * its dates, capital and performance must never masquerade as original history.
 * Keep that feed available to its own operational view, not this leaderboard,
 * until it has distinct campaign identities. Fail closed even while loading.
 */
export function economicRecordFor(slot,{original=null,historical=null,curves=null}={}){
 const journal=original?.bySlot.get(slot)||original?.awaiting?.get(slot);if(journal)return journal;
 const h=historical?.get(slot);if(!h?.active)return null;
 return {activity:"Paper · "+(h.activity==="demo_con_diario"?"Diario registrado":h.activity.replaceAll("_"," ")),currency:h.currency,first_session:h.first,session_count:h.sessions,initial_capital:h.capital,last_equity:h.nav,last_session:h.last,
  return_pct:h.pct,day_return_pct:h.dayPct,positions:h.positions,pending_orders:h.pending,
  risk:{volatility_pct:null,max_drawdown_pct:h.drawdown},comparison:{eligible:false},
  history:curves?.get(slot)||[],historical:true};
}
