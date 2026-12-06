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
 ichimoku:family(
  "Sistema de tendencia, soporte/resistencia y momentum mediante máximos/mínimos de múltiples ventanas.",
  "Tenkan = [máx₉(H)+mín₉(L)]/2; Kijun=[máx₂₆(H)+mín₂₆(L)]/2.",
  "Desplazamientos del indicador en gráfico no deben implicar acceso anticipado a cierres futuros.",
  "Separar señal, disponibilidad, ejecución, filtros de tendencia y gaps."),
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

const spyIntroduction = "Compra y mantiene SPY, un fondo que sigue al S&P 500. Sirve de referencia para ver cómo habría ido invertir en el índice durante la misma campaña.";
const rspIntroduction = "Compra y mantiene RSP, un fondo que da un peso parecido a cada empresa del S&P 500. Sirve de referencia para las estrategias semanales que eligen sus propias acciones.";
const euroSpyIntroduction = "Compra y mantiene SPY, un fondo que sigue al S&P 500, y calcula el valor de la cartera en euros. El resultado refleja tanto los movimientos del índice como los cambios en el valor del dólar frente al euro.";
const emaIntroduction = "Compara el precio medio reciente de cada acción con una media que mira más atrás. Compra cuando la media rápida cruza por encima de la lenta y el indicador de subidas y bajadas recientes (RSI) permite la entrada. Vende si ese indicador cae por debajo del límite de debilidad.";
const geneticIntroduction = "Antes de empezar, el algoritmo probó y combinó varias reglas con precios históricos y dejó fijos los ajustes elegidos. Compra cuando la media de precio a corto plazo alcanza a la de largo plazo desde abajo, si la acción aún no ha subido demasiado. Vende si su indicador detecta suficiente debilidad en los últimos movimientos.";
const macdIntroduction = "Mide cuánto se separan dos medias del precio, una rápida y otra lenta. Compra cuando esa diferencia cruza hacia arriba su propia media reciente, señal de que la tendencia gana fuerza. Si la cruza hacia abajo, genera una señal de venta.";
const rsiIntroduction = "Busca un rebote en acciones que acaban de sufrir una caída intensa. Compra cuando el RSI, que compara subidas y bajadas recientes, baja de 30. Si el indicador se recupera y supera 55, genera una señal de venta.";
const bollingerIntroduction = "Compra cuando una acción sube por encima del rango que suele marcar su precio en las últimas 20 sesiones. Ese rango se ensancha si el precio oscila más. Si la acción vuelve a caer por debajo de su media de 20 sesiones, genera una señal de venta.";
const turtle20Introduction = "Compra si una acción cierra por encima del máximo de las 20 sesiones anteriores, con la idea de que la subida continúe. Vende si cierra por debajo del mínimo de las 10 sesiones anteriores.";
const turtle55Introduction = "Busca tendencias más largas. Compra si una acción cierra por encima del máximo de las 55 sesiones anteriores y vende si cierra por debajo del mínimo de las 20 anteriores.";
const weeklyReturnIntroduction = "Aprende de semanas anteriores a partir de datos como los cambios de precio y el volumen. Estima cuánto podría subir o bajar cada acción en la semana siguiente y selecciona las que tienen mayor subida prevista, siempre que superen el mínimo exigido.";
const weeklyDirectionIntroduction = "Usa datos históricos para calcular la probabilidad de que cada acción termine la próxima semana por encima de su apertura semanal. Selecciona las acciones con mayor probabilidad de subir que superan su umbral de entrada.";
const weeklyRankIntroduction = "Aprende qué patrones han distinguido a las acciones que mejor se comportaron frente a las demás en cada semana. Usa ese aprendizaje para ordenar las candidatas de la próxima semana y elegir las primeras de la lista.";
const weeklyMlpIntroduction = "Una red neuronal combina datos como la evolución reciente del precio y el volumen para estimar la subida o caída de cada acción en la próxima semana. La cartera se queda con las mayores subidas previstas que superen el mínimo exigido.";
const weeklyLstmIntroduction = "Una red neuronal lee en orden las últimas 26 variaciones semanales de cada acción. Busca patrones en esa secuencia para estimar la rentabilidad de la próxima semana y elige las acciones con las mejores previsiones que superan su mínimo de entrada.";
const weeklyArimaIntroduction = "Para cada acción, calcula cuánto ayuda el rendimiento de una semana a explicar el de la siguiente. Usa esa relación y el nivel habitual de sus rendimientos para pronosticar la próxima semana y seleccionar las mejores subidas previstas que pasen el filtro de entrada.";
const weeklyEnsembleIntroduction = "Pide a varios modelos que ordenen las acciones para la semana siguiente y combina sus listas. Elige las mejor situadas si suficientes modelos esperan que suban y la subida prevista supera el mínimo exigido.";

// Slot IDs identify the strategy even when its journal is loading or unavailable.
const INTRODUCTIONS = {
 "IL-001": spyIntroduction,
 "IL-002": "Reparte el dinero inicialmente a partes iguales entre ocho acciones y las mantiene. Así se puede comparar la selección activa con una cartera que partió de las mismas acciones sin intentar anticipar sus movimientos.",
 "IL-003": emaIntroduction,
 "IL-004": geneticIntroduction,
 "IL-005": macdIntroduction,
 "IL-006": rsiIntroduction,
 "IL-007": bollingerIntroduction,
 "IL-008": turtle20Introduction,
 "IL-009": turtle55Introduction,
 "IL-010": "Da el mismo peso inicial a cada acción de su universo del S&P 500 y mantiene la cesta. Cada empresa recibe la misma asignación de partida, sea grande o pequeña. Después, su peso cambia según evolucione su precio.",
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
 "IL-037": "Primero filtra acciones por su comportamiento en bolsa. Después favorece a las que han rendido más, fluctúan menos y dependen menos del movimiento general del mercado. Con las finalistas forma una cartera de hasta 15 acciones, dando más peso a las que ofrecen mejor equilibrio entre rendimiento y riesgo recientes.",
 "IL-038": "Busca sectores donde las empresas llevan tiempo invirtiendo poco, porque una oferta limitada puede ayudar a que se recuperen sus márgenes. Dentro de ellos elige compañías capaces de resistir y cuyo precio empieza a recuperarse. Revisa la selección cada mes y sale si se debilita el negocio, la tendencia o la escasez de inversión que motivó la entrada.",
 "IL-039": "Busca empresas castigadas en bolsa que sigan ganando dinero o generando caja y tengan motivos para recuperarse. Solo considera comprar si el precio es bajo frente a lo que genera el negocio y aparece alguna señal de mejora. Guarda efectivo si hay pocas oportunidades y puede vender si el negocio se deteriora o el precio ya recoge la mejora.",
 "IL-040": "TimesFM usa los cierres de cada acción para proyectar su precio a cinco sesiones. Favorece las mayores subidas previstas con menores oscilaciones y puede quedarse en efectivo si el mercado está débil. La cartera se valora en euros.",
 "IL-041": euroSpyIntroduction,
 "IL-042": "TimesFM analiza los cierres de cada acción y estima cómo podría moverse hasta el próximo cierre. Si la subida prevista compensa el riesgo y el mercado acompaña, la estrategia busca comprar en la apertura y vender al cierre de esa misma sesión. La cartera se valora en euros.",
 "IL-043": euroSpyIntroduction,
 "IL-044": "Prueba distintas combinaciones de reglas sobre el historial de acciones del S&P 500. Conserva y combina las que mejor cumplen el criterio de evaluación para producir una nueva ronda de reglas. Los ajustes elegidos se usan para generar señales de compra y venta.",
 "IL-045": "LightGBM aprende varias reglas sencillas sobre las subidas y bajadas recientes de acciones españolas. Las combina para estimar el cambio hasta el próximo cierre y la cartera busca operar durante esa sesión las acciones con mayor subida prevista que pasan el filtro de entrada.",
 "IL-046": "Una red neuronal combina las variaciones diarias recientes de cada acción española para detectar patrones y estimar el cambio hasta el próximo cierre. La cartera busca comprar en la apertura las mejores candidatas que superan el mínimo de subida prevista y vender al cierre.",
 "IL-047": "Una red neuronal lee las subidas y bajadas diarias de cada acción española en el orden en que ocurrieron. Con esa secuencia estima su cambio hasta el próximo cierre y la cartera busca operar ese día las acciones con las mejores previsiones que pasan el filtro de entrada.",
 "IL-048": "Ajusta una regla estadística a cada acción española para medir cuánto del último movimiento podría repetirse en la sesión siguiente. La cartera busca operar entre apertura y cierre las acciones con las mayores subidas previstas que pasan el filtro de entrada.",
 "IL-049": "Parte de las señales del gráfico de cada acción. Luego compara las candidatas por varios criterios, entre ellos su rendimiento y su riesgo. Con las mejor situadas construye la cartera, favoreciendo las que ofrecieron más rentabilidad en relación con sus oscilaciones.",
 "IL-050": "Este proyecto histórico en R estudiaba cómo automatizar decisiones sobre criptomonedas. La documentación de la ficha solo identifica ese mercado y deja sin confirmar qué señal usaba para abrir o cerrar posiciones.",
 "IL-051": "Entrena LightGBM con ejemplos de semanas anteriores para estimar qué porcentaje podría ganar o perder cada acción la semana siguiente. Una previsión mayor sitúa a la acción más arriba entre las candidatas.",
 "IL-052": "Entrena LightGBM con ejemplos históricos para estimar la probabilidad de que cada acción suba durante la próxima semana. Una probabilidad mayor hace que la acción sea mejor candidata.",
 "IL-053": "Usa los datos históricos de cada acción para estimar a qué precio podría llegar la semana siguiente. El resultado del modelo es un precio previsto, expresado en la moneda de la acción.",
 "IL-054": "LightGBM estima cuánto podría variar cada acción, qué probabilidad tiene de subir y qué precio podría alcanzar la próxima semana. El algoritmo combina esas tres previsiones con filtros sobre la evolución del precio para seleccionar hasta 30 empresas.",
 "IL-055": "Prueba distintas combinaciones de reglas de compra y venta sobre el historial de un solo activo. Va combinando y ajustando las reglas mejor puntuadas para elegir con cuáles generar las señales de ese activo.",
 "IL-056": "Sigue Inditex con el RSI, un indicador que compara las subidas y las bajadas recientes. Usa los niveles 30 y 70 para detectar movimientos extremos y buscar un giro tras una caída o una subida intensa.",
 "IL-057": "Compara el precio de Apple con varias líneas que resumen sus máximos y mínimos recientes. La zona entre dos de esas líneas, llamada nube, ayuda a distinguir una tendencia alcista, bajista o sin dirección clara.",
 "IL-058": "Busca acciones que abren por encima del cierre anterior. La idea es aprovechar una posible continuación de esa subida durante el día y cerrar la posición al final de la misma sesión.",
 "IL-059": "Abre una posición corta para beneficiarse de una caída cuando el precio rompe el mínimo de las 20 sesiones anteriores. Cierra la posición si el precio supera el máximo de las últimas 10 sesiones.",
 "IL-060": "Busca caídas más prolongadas. Abre una posición corta si el precio rompe el mínimo de las 55 sesiones anteriores y la cierra si supera el máximo de las últimas 20 sesiones.",
 "IL-061": "Cada mes ordena las acciones del S&P 500 según cuánto habían subido en los meses anteriores. Da prioridad a las que venían comportándose mejor con la idea de que parte de esa fortaleza pueda continuar.",
 "IL-062": "Este bot histórico estaba diseñado para operar con bitcoin en Coinbase. La documentación de la ficha identifica el activo y la plataforma, pero deja sin confirmar qué disparaba las compras o las ventas.",
 "IL-063": "Reparte el dinero entre activos teniendo en cuenta cuánto se espera ganar, cuánto cambia de precio cada uno y si suelen moverse juntos. Da a cada activo el peso que mejor encaja con el equilibrio buscado entre rentabilidad y riesgo de toda la cartera.",
 "IL-064": "Examina las cuentas de las empresas para buscar negocios rentables a un precio atractivo. Compara, por ejemplo, lo que gana o genera en caja una empresa con lo que cuesta comprarla, y usa ese análisis para decidir cuáles pasan a la lista de candidatas.",
 "IL-R001": "La idea es contar coches en imágenes de aparcamientos de grandes tiendas y comparar la ocupación con la habitual para esa tienda y esa época. Si más visitas anticipan mejores ventas, el dato podría ayudar a elegir acciones antes de que se publiquen las cuentas. El piloto aún necesita imágenes suficientemente detalladas y frecuentes para comprobarlo.",
 "IL-R002": "Un grupo de reglas revisa cada semana qué acciones han subido, cuáles han batido al S&P 500 y cuáles fluctúan demasiado. El filtro de riesgo puede descartar una acción o frenar las compras si el mercado está débil. La estrategia propone hasta cinco compras y deja el resto en efectivo.",
 "GS-01": "Busca acciones que hayan subido recientemente y compara esa subida con lo mucho o poco que suele oscilar su precio. Elige las mejores en esa relación para favorecer subidas más regulares.",
 "GS-02": "Busca acciones cuyo precio haya caído muy por debajo de su nivel habitual, teniendo en cuenta cuánto suele fluctuar cada una. Compra las que más se han alejado por debajo, con la idea de que puedan recuperar parte de la caída.",
 "GS-03": "Ajusta el dinero que asigna a cada acción para que todas aporten una parte parecida al riesgo total de la cartera. Para calcularlo mira cuánto fluctúa cada una y cuánto tienden a moverse juntas.",
 "GS-04": "Busca parejas de acciones que suelen moverse juntas. Si sus precios se separan mucho de su relación habitual, compra la que ha quedado relativamente barata y toma una posición corta en la otra, esperando que la distancia vuelva a reducirse.",
 "GS-05": "Da una puntuación a cada acción según cuánto ha subido en el periodo de referencia, cuánto fluctúa y si ha retrocedido en los últimos días. Combina esas tres notas y elige las acciones con mayor puntuación.",
 "GS-SPY": "Invierte el 90 % de la cartera en SPY, un fondo que sigue al S&P 500, y deja el resto en efectivo. Sirve para comparar las decisiones de GS Quant con una inversión sencilla en el índice."
};

export function algorithmIntroduction(slot){
 return Object.hasOwn(INTRODUCTIONS,slot)?INTRODUCTIONS[slot]:"";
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
 const journal=original?.bySlot.get(slot);if(journal)return journal;
 const h=historical?.get(slot);if(!h?.active)return null;
 return {activity:"Paper · "+(h.activity==="demo_con_diario"?"Diario registrado":h.activity.replaceAll("_"," ")),currency:h.currency,first_session:h.first,session_count:h.sessions,initial_capital:h.capital,last_equity:h.nav,last_session:h.last,
  return_pct:h.pct,day_return_pct:h.dayPct,positions:h.positions,pending_orders:h.pending,
  risk:{volatility_pct:null,max_drawdown_pct:h.drawdown},comparison:{eligible:false},
  history:curves?.get(slot)||[],historical:true};
}
