import {build943,scenarios943} from "./thesis-economics.mjs?v=6446d8b5591c";
import {rights94} from "./thesis-choice.mjs?v=0ddf2a7837df";
import {MARKET_94_OUTLINE} from "./thesis-reader.mjs?v=5acc306e6d91";
import {renderThesisAlgorithm,mountThesisAlgorithm,valuationExample} from "./thesis-algorithm.mjs?v=5c60926349cd";
import {renderCashReview,archive94,notice94,reviseRecord94,series94} from "./thesis-cash.mjs?v=f896905a165f";
export {valuationExample,reviseRecord94};
export const mountThesisMethod=root=>mountThesisAlgorithm(root,THESIS_IMPACT);
import {renderThesisLatex} from "./thesis-latex.mjs?v=8409af78cfed";
import {nativeValuationLink,renderThesisDocumentArchive,valuationHorizonYears,isValuationUnderReview} from "./public-theses.mjs?v=53cf9538d7ae";
import {renderCanonicalSource,renderExplanatoryCharts,renderFocusList} from "./thesis-insights.mjs?v=ad7f08f1db15";
import {renderFinancialSankey} from "./financial-sankey.mjs?v=8703c77268d8";
/* IDEA LAB / MIDAS — one editorial renderer for every public investment thesis.
   Immutable source: data/public-theses.json. Canonical prose is only shown when
   data/thesis-reports.json passed its public redaction/approval contract. */
const h=x=>String(x??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const valid=x=>typeof x==="number"&&Number.isFinite(x);
const fmt=(n,d=2)=>valid(n)?new Intl.NumberFormat("es-ES",{minimumFractionDigits:d,maximumFractionDigits:d}).format(n):"N/D";
const money=(n,c)=>valid(n)?fmt(n,c==="JPY"?0:2)+" "+h(c||"USD"):"N/D";
const pct=n=>valid(n)?(n>0?"+":"")+fmt(n)+" %":"N/D";
const tickerPattern=/^[A-Z0-9]{1,8}(?:\.[A-Z]{1,3})?$/;
// Canonical common framework. Amend only on express owner instruction.
export const THESIS_FRAMEWORK = Object.freeze({
  "version": "2026-12-15.1",
  "sections": [
    [
      "summary",
      "Resumen ejecutivo"
    ],
    [
      "business",
      "Descripción y modelo de negocio"
    ],
    [
      "competition",
      "Análisis externo"
    ],
    [
      "internal",
      "Análisis interno"
    ],
    [
      "financial",
      "Análisis económico-financiero"
    ],
    [
      "management",
      "Equipo directivo y gobierno corporativo"
    ],
    [
      "strategy",
      "Síntesis y análisis estratégico"
    ],
    [
      "drivers",
      "Hipótesis, crecimiento y catalizadores"
    ],
    [
      "valuation",
      "Proyecciones financieras y valoración"
    ],
    [
      "calculations",
      "Cálculos y trazabilidad numérica"
    ],
    [
      "risks",
      "Riesgos e invalidación de la tesis"
    ],
    [
      "monitoring",
      "Fuentes y seguimiento documental"
    ],
    [
      "conclusion",
      "Conclusión de inversión"
    ]
  ],
  "subsections": {
    "summary": [
      "Descripción breve de la empresa",
      "Principales magnitudes financieras",
      "Precio, valoración y rentabilidad esperada",
      "Conclusión preliminar"
    ],
    "business": [
      "Diagrama Sankey del modelo de negocio",
      "Historia y evolución de la compañía",
      "Productos y servicios",
      "Segmentos de actividad y distribución geográfica",
      "Business Model Canvas",
      "Canvas — Alianzas y socios clave",
      "Canvas — Segmentos de clientes",
      "Canvas — Propuesta de valor",
      "Canvas — Canales",
      "Canvas — Relaciones con los clientes",
      "Canvas — Fuentes de ingresos",
      "Canvas — Recursos clave",
      "Canvas — Actividades clave",
      "Canvas — Estructura de costes",
      "Misión, visión y valores"
    ],
    "competition": [
      "PESTEL — entorno político",
      "PESTEL — entorno económico",
      "PESTEL — entorno sociocultural",
      "PESTEL — entorno tecnológico",
      "PESTEL — entorno ecológico",
      "PESTEL — entorno legal",
      "Tamaño de mercado: TAM, SAM y SOM",
      "Evolución y perspectivas del sector",
      "Porter — rivalidad entre competidores",
      "Porter — poder de negociación de los clientes",
      "Porter — amenaza de nuevos competidores",
      "Porter — amenaza de productos sustitutivos",
      "Porter — poder de negociación de los proveedores",
      "Análisis individualizado de competidores",
      "Cuotas de mercado y posicionamiento competitivo"
    ],
    "internal": [
      "Capacidades comerciales",
      "Capacidades técnicas y productivas",
      "Capacidad de innovación e I+D",
      "Recursos humanos y organizativos",
      "Ventajas competitivas (MOAT)",
      "Escalabilidad y poder de fijación de precios",
      "Análisis VRIO"
    ],
    "financial": [
      "Diagrama Sankey de la cuenta de resultados",
      "Evolución histórica de ingresos y beneficios",
      "Estructura de costes y márgenes",
      "Generación de flujo de caja libre",
      "Balance y endeudamiento",
      "ROIC y tasa de reinversión",
      "Capital circulante",
      "Dilución y evolución del beneficio por acción",
      "Banderas rojas contables"
    ],
    "management": [
      "Análisis individual de los principales directivos",
      "Comparación de equipos directivos con competidores",
      "Trayectoria profesional y reputación",
      "Remuneración e incentivos",
      "Skin in the game y estructura accionarial",
      "Cumplimiento histórico de objetivos y guidance",
      "Política de asignación de capital"
    ],
    "strategy": [
      "Debilidades",
      "Amenazas",
      "Fortalezas",
      "Oportunidades",
      "Matriz DAFO",
      "Matriz CAME — corregir, afrontar, mantener y explotar",
      "Estrategia empresarial y objetivos",
      "Evaluación crítica de la estrategia de la dirección"
    ],
    "drivers": [
      "Motores de crecimiento",
      "Crecimiento orgánico e inorgánico",
      "Nuevas oportunidades de negocio",
      "Opcionalidades futuras",
      "Catalizadores e indicadores de seguimiento"
    ],
    "valuation": [
      "Hipótesis de partida",
      "Proyecciones financieras a cinco años",
      "Necesidades de inversión y financiación",
      "Análisis histórico de múltiplos",
      "Valoración por múltiplos",
      "Descuento de flujos de caja (DCF)",
      "Escenarios Bear, Base y Bull",
      "Precios objetivos y CAGR",
      "Margen de seguridad y precios de entrada",
      "Análisis de sensibilidad",
      "Alfa histórico y rentabilidad relativa",
      "Fuentes de alfa potencial"
    ],
    "calculations": [
      "Datos de partida y fuentes",
      "Fórmulas utilizadas",
      "Justificación de hipótesis",
      "Desarrollo reproducible de los cálculos"
    ],
    "risks": [
      "Riesgos estructurales y coyunturales",
      "Tesis bajista y argumentos contrarios",
      "Indicadores de alerta",
      "Condiciones de invalidación"
    ],
    "monitoring": [
      "Informes oficiales",
      "Conferencias de resultados",
      "Presentaciones a inversores",
      "Fuentes sectoriales",
      "Calendario de próximos acontecimientos"
    ],
    "conclusion": [
      "Evaluación de la calidad del negocio",
      "Evaluación de la oportunidad bursátil",
      "Conclusión definitiva",
      "Historial de actualizaciones"
    ]
  },
  "charts": [
    [
      "business_sankey",
      "business",
      "Diagrama Sankey del modelo de negocio: clientes, productos, segmentos y monetización",
      "Diagrama Sankey del modelo de negocio",
      "Sankey de izquierda a derecha",
      "Clientes → productos/servicios → monetización → ingresos. Anchos monetarios solo con desglose verificable; de lo contrario esquema explícitamente no cuantitativo."
    ],
    [
      "business_sankey_detail",
      "business",
      "Desglose de ingresos por canal, geografía y evidencia comercial",
      "Diagrama Sankey del modelo de negocio",
      "Sankey de ingresos",
      "Indicar unidad, periodo, alcance y fuente."
    ],
    [
      "revenue_mix",
      "business",
      "Distribución de ingresos por segmentos y geografías",
      "Segmentos de actividad y distribución geográfica",
      "Barras apiladas o paneles de composición",
      "Ingresos y peso por segmento y geografía, en paneles separados; serie comparable."
    ],
    [
      "business_canvas",
      "business",
      "Business Model Canvas — nueve bloques",
      "Business Model Canvas",
      "Lienzo de nueve bloques",
      "Socios, actividades, recursos, propuesta, clientes, relaciones, canales, ingresos y costes; hechos y referencias."
    ],
    [
      "pestel",
      "competition",
      "Matriz PESTEL — seis dimensiones y efectos materiales",
      "PESTEL — entorno legal",
      "Matriz de seis dimensiones",
      "Factor, evidencia, exposición y consecuencia económica; sin scores artificiales."
    ],
    [
      "porter",
      "competition",
      "Diagrama de las cinco fuerzas de Porter",
      "Porter — poder de negociación de los proveedores",
      "Diagrama de cinco fuerzas",
      "Rivalidad, clientes, entrantes, sustitutos y proveedores con intensidad cualitativa justificada."
    ],
    [
      "competitive_position",
      "competition",
      "Cuotas de mercado y comparativa de competidores",
      "Cuotas de mercado y posicionamiento competitivo",
      "Barras comparativas",
      "Cuotas en el mismo mercado y período; si faltan, posición documentada no cuantificada."
    ],
    [
      "moat_map",
      "internal",
      "Mapa comparativo de ventajas competitivas (MOAT)",
      "Ventajas competitivas (MOAT)",
      "Matriz cualitativa comparada",
      "Mecanismos de moat del emisor y competidores con evidencia, límites y señales de erosión; sin ratings inventados."
    ],
    [
      "vrio",
      "internal",
      "Matriz VRIO de recursos y capacidades",
      "Análisis VRIO",
      "Matriz cualitativa",
      "Recursos frente a V/R/I/O con conclusión y evidencia."
    ],
    [
      "income_sankey",
      "financial",
      "Diagrama Sankey de la cuenta de resultados",
      "Diagrama Sankey de la cuenta de resultados",
      "Sankey financiero",
      "Ingresos → coste de ventas → beneficio bruto → gastos operativos → EBIT → resultado financiero e impuestos → beneficio neto; mismo período, signos y conciliación."
    ],
    [
      "income_sankey_annual",
      "financial",
      "Cuenta de resultados del último ejercicio completo",
      "Diagrama Sankey de la cuenta de resultados",
      "Sankey financiero anual",
      "Indicar unidad, periodo, alcance y fuente."
    ],
    [
      "income_sankey_nature",
      "financial",
      "Gastos operativos por naturaleza y periodo",
      "Diagrama Sankey de la cuenta de resultados",
      "Desglose comparado",
      "Indicar unidad, periodo, alcance y fuente."
    ],
    [
      "income_sankey_nonop",
      "financial",
      "Del EBIT al resultado neto",
      "Diagrama Sankey de la cuenta de resultados",
      "Puente con signos",
      "Indicar unidad, periodo, alcance y fuente."
    ],
    [
      "revenue_growth",
      "financial",
      "Evolución de ingresos y crecimiento interanual",
      "Evolución histórica de ingresos y beneficios",
      "Barras y línea en paneles",
      "Ventas nominales y crecimiento interanual, cinco a diez ejercicios y últimos trimestres disponibles."
    ],
    [
      "margin_history",
      "financial",
      "Evolución histórica de márgenes",
      "Estructura de costes y márgenes",
      "Líneas temporales",
      "Indicar unidad, periodo, alcance y fuente."
    ],
    [
      "margin_bridge",
      "financial",
      "Puente del margen bruto al operativo central",
      "Estructura de costes y márgenes",
      "Barras por función",
      "Indicar unidad, periodo, alcance y fuente."
    ],
    [
      "profit_margins",
      "financial",
      "Evolución de beneficios y márgenes bruto, EBITDA, EBIT y neto",
      "Estructura de costes y márgenes",
      "Líneas y barras",
      "Beneficios absolutos y márgenes bruto, EBITDA, EBIT y neto; evitar doble eje confuso."
    ],
    [
      "cash_conversion",
      "financial",
      "Flujo operativo, CapEx, FCF de caja y FCF normalizado",
      "Generación de flujo de caja libre",
      "Barras agrupadas y puente",
      "CFO, CapEx total/mantenimiento/crecimiento, FCF de caja, FCF normalizado y FCFF."
    ],
    [
      "leverage",
      "financial",
      "Caja, deuda neta, deuda neta/EBITDA y vencimientos",
      "Balance y endeudamiento",
      "Barras y líneas en paneles",
      "Caja, deuda, deuda neta, deuda neta/EBITDA y vencimientos por año."
    ],
    [
      "roic_reinvestment",
      "financial",
      "ROIC y tasa de reinversión",
      "ROIC y tasa de reinversión",
      "Líneas en paneles",
      "ROIC, tasa de reinversión y ROIC incremental cuando sea calculable."
    ],
    [
      "dilution",
      "financial",
      "Evolución de acciones diluidas, SBC y recompras",
      "Dilución y evolución del beneficio por acción",
      "Barras y línea",
      "SBC, emisiones, recompras y evolución del número de acciones, en paneles separados."
    ],
    [
      "per_share",
      "financial",
      "Evolución del BPA y FCF por acción",
      "Dilución y evolución del beneficio por acción",
      "Líneas",
      "BPA diluido y FCF por acción, histórico comparable y ajustado por splits."
    ],
    [
      "guidance_actual",
      "management",
      "Guidance de la dirección frente a resultados realizados",
      "Cumplimiento histórico de objetivos y guidance",
      "Barras comparativas o puntos con rangos",
      "Guía inicial/revisada frente a resultado, por ejercicio y métrica."
    ],
    [
      "capital_allocation",
      "management",
      "Asignación de capital: reinversión, adquisiciones, recompras, deuda y dividendos",
      "Política de asignación de capital",
      "Barras apiladas o puente",
      "Fuentes y usos de capital, CapEx expansión, M&A, recompras, deuda y dividendos, sin doble conteo."
    ],
    [
      "swot",
      "strategy",
      "Matriz gráfica DAFO — cuatro cuadrantes",
      "Matriz DAFO",
      "Matriz 2 × 2",
      "Debilidades, amenazas, fortalezas y oportunidades; factores priorizados y referencias."
    ],
    [
      "came",
      "strategy",
      "Matriz CAME — respuestas estratégicas",
      "Matriz CAME — corregir, afrontar, mantener y explotar",
      "Matriz 2 × 2",
      "Corregir, afrontar, mantener, explotar; separar acciones observadas y propuestas."
    ],
    [
      "operating_kpis",
      "drivers",
      "Evolución de los principales indicadores operativos del negocio",
      "Catalizadores e indicadores de seguimiento",
      "Series temporales por KPI",
      "Clientes, retención, ARPU, volumen, ARR, backlog u otros indicadores sectoriales publicados."
    ],
    [
      "direction_path",
      "valuation",
      "Cómo cambian las hipótesis el precio de salida",
      "Hipótesis de partida",
      "Precio por acción en la divisa del emisor",
      "Contrafactual operativo, cambios sucesivos, Base y plan. Mostrar solo precios elegibles y evitar una prima de credibilidad duplicada."
    ],
    [
      "scenario_fundamentals",
      "valuation",
      "Ingresos proyectados por escenario",
      "Proyecciones financieras a cinco años",
      "Líneas por escenario",
      "Mismo horizonte y perímetro que el margen y el flujo proyectados."
    ],
    [
      "scenario_margin",
      "valuation",
      "Margen operativo proyectado",
      "Proyecciones financieras a cinco años",
      "Líneas por escenario",
      "Mismos escenarios, periodos y perímetro que las ventas."
    ],
    [
      "scenario_fcff",
      "valuation",
      "Flujo económico proyectado",
      "Proyecciones financieras a cinco años",
      "Líneas por escenario",
      "Mismos escenarios, periodos y perímetro que las ventas."
    ],
    [
      "sales_price_indexed",
      "valuation",
      "Ventas LTM frente a cotización indexada",
      "Análisis histórico de múltiplos",
      "Barras de ventas y línea de precio, eje porcentual común",
      "Cinco años, frecuencia trimestral, base 0 % común; cierres ajustados por splits, sin dividendos. Datos conocidos a cada fecha, fechas de publicación y de mercado; no unir datos futuros ni rellenar huecos."
    ],
    [
      "operating_scale",
      "valuation",
      "Clientes, ventas, beneficio bruto y precio",
      "Análisis histórico de múltiplos",
      "Índice común por trimestre",
      "Adaptar unidad operativa al sector. Fechar el primer dato homogéneo y separar series reexpresadas."
    ],
    [
      "sales_multiple_overlay",
      "valuation",
      "Ventas LTM frente a múltiplos de valoración",
      "Análisis histórico de múltiplos",
      "Barras de ventas LTM absolutas y líneas de múltiplos en doble eje rotulado",
      "Cinco años, mismo calendario; EV/ventas LTM como referencia industrial y P/S como contraste cuando sea calculable; alternativa sectorial justificada. Compresión/expansión, rango histórico, puente a valoración; sin retorno automático al múltiplo medio."
    ],
    [
      "operating_market",
      "valuation",
      "Precio pagado por la actividad",
      "Análisis histórico de múltiplos",
      "Múltiplos simultáneos",
      "Contrastar EV por ventas y bruto frente a capitalización por ventas o equivalentes sectoriales."
    ],
    [
      "sales_cash_ltm",
      "valuation",
      "Ventas LTM y EV sobre las dos medidas de caja",
      "Análisis histórico de múltiplos",
      "Doble eje trimestral",
      "Barras de ventas y líneas de EV/FCF normalizado continua y convencional discontinua. Mostrar por separado el corte de valoración."
    ],
    [
      "operating_conversion",
      "valuation",
      "Del beneficio bruto a la caja económica",
      "Análisis histórico de múltiplos",
      "Margen sobre ventas LTM",
      "Mostrar EBIT, FCF normalizado y económico junto al bruto con signo y política de reinversión."
    ],
    [
      "cash_multiple_ltm",
      "valuation",
      "Caja LTM y sus múltiplos",
      "Análisis histórico de múltiplos",
      "Barras agrupadas y líneas en doble eje",
      "FCF normalizado y CFO menos CapEx total con sus respectivos múltiplos. Mismos cierres y leyenda que el gráfico de ventas."
    ],
    [
      "cash_price_divergence",
      "valuation",
      "Divergencia de ventas, caja y precio",
      "Análisis histórico de múltiplos",
      "Tres series en porcentaje",
      "Base común de 0 % con FCF normalizado inicial positivo. Identificar fecha y recorte o separar serie sin base válida."
    ],
    [
      "historical_multiples",
      "valuation",
      "Múltiplos históricos, actuales y comparables",
      "Análisis histórico de múltiplos",
      "Líneas y barras comparativas",
      "Múltiplos históricos, actuales y pares, con denominadores coherentes."
    ],
    [
      "scenario_targets",
      "valuation",
      "Precios objetivo y CAGR de los escenarios bajista, central y alcista",
      "Precios objetivos y CAGR",
      "Barras horizontales",
      "Precios objetivo Bear/Base/Bull, referencia y CAGR; sin mezclar escalas."
    ],
    [
      "scenario_total_return",
      "valuation",
      "Rentabilidad acumulada por escenario",
      "Precios objetivos y CAGR",
      "Barras divergentes",
      "Retorno acumulado por escenario y horizonte; distinguir precio y total return."
    ],
    [
      "scenario_paths",
      "valuation",
      "Trayectorias ilustrativas del precio por escenario",
      "Precios objetivos y CAGR",
      "Trayectorias ilustrativas",
      "Interpolación geométrica entre referencia y objetivos; no predicciones intermedias."
    ],
    [
      "entry_price",
      "valuation",
      "Precio de referencia frente al precio de entrada para obtener un 15 % anual",
      "Margen de seguridad y precios de entrada",
      "Barras o umbrales",
      "Precio de referencia frente a P15 y, si procede, P10/P12/P20."
    ],
    [
      "reinvestment_sensitivity",
      "valuation",
      "Efecto de la madurez y la reinversión sobre el precio",
      "Análisis de sensibilidad",
      "Barras por retorno incremental",
      "Indicar unidad, periodo, alcance y fuente."
    ],
    [
      "valuation_sensitivity",
      "valuation",
      "Sensibilidad de la valoración a las hipótesis y al múltiplo de salida",
      "Análisis de sensibilidad",
      "Curvas por escenario",
      "Respuesta del precio al variar el flujo o el múltiplo de salida, con la matriz de valoración adyacente."
    ],
    [
      "relative_total_return",
      "valuation",
      "Rentabilidad total histórica frente al benchmark",
      "Alfa histórico y rentabilidad relativa",
      "Líneas de rentabilidad total indexada",
      "Acción e índice de mercado y sectorial cuando haya datos, base 100 en fecha común, misma moneda y dividendos."
    ],
    [
      "rolling_alpha_beta",
      "valuation",
      "Evolución histórica del alfa y la beta",
      "Alfa histórico y rentabilidad relativa",
      "Líneas en paneles",
      "Alfa de Jensen anualizado y beta móvil sobre 36 meses si hay historia suficiente; mostrar período, incertidumbre y tasa libre de riesgo."
    ]
  ],
  "tables": [
    [
      "summary_metrics",
      "summary",
      "Ficha financiera y bursátil",
      "Principales magnitudes financieras",
      [
        "Métrica",
        "Valor",
        "Unidad o moneda",
        "Período o fecha",
        "Fuente"
      ],
      "Último ejercicio, TTM y fecha de referencia según métrica: ventas, EBITDA, EBIT, beneficio neto, FCF, caja, deuda, ROIC, acciones, precio, capitalización, EV y múltiplos."
    ],
    [
      "scenario_snapshot",
      "summary",
      "Resumen operativo y umbrales de salida",
      "Precio, valoración y rentabilidad esperada",
      [
        "Caso",
        "Ventas",
        "EBIT",
        "FCF norm.",
        "Múltiplo",
        "Precio por acción",
        "CAGR",
        "Entrada 15 %"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "summary_cases",
      "summary",
      "Resumen de valoración",
      "Precio, valoración y rentabilidad esperada",
      [
        "Escenario",
        "Precio objetivo",
        "Fecha objetivo",
        "CAGR precio",
        "P15",
        "Supuestos decisivos"
      ],
      "Bear, Base y Bull; exactamente los resultados de 9.8–9.9."
    ],
    [
      "business_flows",
      "business",
      "Flujos del modelo de negocio",
      "Diagrama Sankey del modelo de negocio",
      [
        "Origen",
        "Destino",
        "Actividad o flujo monetario",
        "Valor",
        "Unidad",
        "Período",
        "Fuente",
        "Límite"
      ],
      "Todas las conexiones representadas; distinguir flujos de actividad de ingresos; N/D si no se publica el importe."
    ],
    [
      "sankey_revenue",
      "business",
      "Desglose de ingresos por dimensión",
      "Diagrama Sankey del modelo de negocio",
      [
        "Período",
        "Criterio",
        "Origen",
        "importe",
        "Peso",
        "YoY"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "sankey_commercial",
      "business",
      "Evidencia comercial por línea de producto",
      "Diagrama Sankey del modelo de negocio",
      [
        "Período o fecha",
        "Dimensión",
        "Importe o proporción publicada",
        "Fuente"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "company_milestones",
      "business",
      "Hitos corporativos",
      "Historia y evolución de la compañía",
      [
        "Fecha",
        "Hito",
        "Tipo",
        "Impacto en el negocio",
        "Fuente"
      ],
      "Fundación, salida a bolsa, expansiones, adquisiciones y cambios estratégicos materiales."
    ],
    [
      "products_economics",
      "business",
      "Productos y servicios",
      "Productos y servicios",
      [
        "Producto o servicio",
        "Segmento",
        "Cliente",
        "Necesidad",
        "Precio y condiciones",
        "Monetización",
        "Ingreso o contribución publicada",
        "Fuente"
      ],
      "Ofertas materiales; no inventar ingresos por producto cuando no se desglosen."
    ],
    [
      "geography_mix",
      "business",
      "Ingresos por geografía",
      "Segmentos de actividad y distribución geográfica",
      [
        "Ejercicio o trimestre",
        "País o región",
        "Ingresos",
        "Peso en ventas",
        "Crecimiento",
        "Fuente"
      ],
      "Último desglose oficial y evolución comparable; separar geografía de segmento, sin doble conteo."
    ],
    [
      "segment_mix",
      "business",
      "Ingresos y resultados por segmento",
      "Segmentos de actividad y distribución geográfica",
      [
        "Ejercicio o trimestre",
        "Segmento",
        "Ingresos",
        "Peso en ventas",
        "Crecimiento",
        "Margen o beneficio segmentario",
        "Fuente"
      ],
      "Cinco ejercicios y ocho trimestres si existen; conciliación con el consolidado."
    ],
    [
      "canvas_evidence",
      "business",
      "Canvas documentado",
      "Business Model Canvas",
      [
        "Bloque Canvas",
        "Contenido específico de la empresa",
        "Evidencia",
        "Implicación económica"
      ],
      "Nueve bloques del Canvas."
    ],
    [
      "pestel_factors",
      "competition",
      "Matriz de factores PESTEL",
      "PESTEL — entorno legal",
      [
        "Dimensión",
        "Hecho o tendencia",
        "Exposición",
        "Impacto potencial",
        "Horizonte",
        "Variable afectada",
        "Fuente"
      ],
      "Las seis dimensiones; separar hechos, escenarios y juicios."
    ],
    [
      "market_population",
      "competition",
      "Universo elegible y penetración",
      "Tamaño de mercado: TAM, SAM y SOM",
      [
        "Área",
        "Periodo",
        "Cohorte",
        "Método",
        "Población objetivo",
        "Subgrupo elegible"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "market_crosscheck",
      "competition",
      "Conciliación de estimaciones de mercado",
      "Tamaño de mercado: TAM, SAM y SOM",
      [
        "Comparación",
        "Cifra reproducida",
        "Naturaleza y cálculo"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "market_sizing",
      "competition",
      "Mercado total, accesible y obtenible",
      "Tamaño de mercado: TAM, SAM y SOM",
      [
        "Mercado y geografía",
        "Período",
        "TAM",
        "SAM",
        "SOM o cuota actual",
        "Unidad",
        "Método y supuestos",
        "Fuente"
      ],
      "Separar tamaño observado, estimación y capacidad de captura; SOM no se presupone."
    ],
    [
      "industry_history",
      "competition",
      "Historia y previsión sectorial",
      "Evolución y perspectivas del sector",
      [
        "Período",
        "Mercado",
        "Tamaño",
        "Crecimiento",
        "Concentración",
        "Observado o estimado",
        "Fuente"
      ],
      "Serie histórica y proyección sectorial verificable; rangos si procede."
    ],
    [
      "porter_forces",
      "competition",
      "Cinco fuerzas de Porter",
      "Porter — poder de negociación de los proveedores",
      [
        "Fuerza",
        "Agentes o mecanismo",
        "Evidencia",
        "Intensidad cualitativa",
        "Efecto sobre márgenes o crecimiento",
        "Fuente"
      ],
      "Cinco fuerzas; justificar intensidad sin asignar puntuación arbitraria."
    ],
    [
      "market_access",
      "competition",
      "Acceso a mercados y financiación",
      "Análisis individualizado de competidores",
      [
        "Mercado",
        "Rivales y sustitutos",
        "Acceso y financiación",
        "Transmisión económica"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "value_chain",
      "competition",
      "Presión competitiva por alternativa",
      "Análisis individualizado de competidores",
      [
        "Ámbito",
        "Rival o sustituto",
        "Mecanismo de presión",
        "Prueba de ventaja"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "peer_comparison",
      "competition",
      "Comparativa de competidores",
      "Análisis individualizado de competidores",
      [
        "Empresa o ticker",
        "Mercado y segmento",
        "Productos y canales",
        "Precio comparable",
        "Ingresos",
        "Crecimiento",
        "Margen EBIT",
        "FCF",
        "ROIC",
        "EV y múltiplos",
        "Período",
        "Fuente"
      ],
      "Emisor y todos los rivales materiales, pares financieros diferenciados de competidores comerciales; comparabilidad explícita."
    ],
    [
      "market_sample",
      "competition",
      "Posición en una muestra comparable",
      "Cuotas de mercado y posicionamiento competitivo",
      [
        "Año",
        "Ventas del emisor en la muestra",
        "Ventas del comparable",
        "Clientes del emisor",
        "Clientes del comparable"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "market_share",
      "competition",
      "Cuotas y posicionamiento",
      "Cuotas de mercado y posicionamiento competitivo",
      [
        "Empresa",
        "Mercado delimitado",
        "Período",
        "Cuota o posición documentada",
        "Variación",
        "Unidad",
        "Fuente"
      ],
      "Denominador común; N/D cuando no haya cuota verificable."
    ],
    [
      "unit_compare",
      "internal",
      "Métricas comerciales en ventanas equivalentes",
      "Capacidades comerciales",
      [
        "Magnitud",
        "Periodo comparable",
        "Periodo actual"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "commercial_kpis",
      "internal",
      "Capacidad comercial y economía unitaria",
      "Capacidades comerciales",
      [
        "Período",
        "Segmento",
        "Clientes o usuarios",
        "Retención o churn",
        "ARPU o ticket",
        "CAC",
        "LTV",
        "Canal",
        "Fuente"
      ],
      "KPIs publicados o calculables según sector; separar CAC/LTV de proxies."
    ],
    [
      "productive_capacity",
      "internal",
      "Capacidades técnicas y productivas",
      "Capacidades técnicas y productivas",
      [
        "Activo o proceso",
        "Capacidad",
        "Utilización",
        "Coste unitario",
        "Dependencia o cuello de botella",
        "Período",
        "Fuente"
      ],
      "Instalaciones, tecnología, escala y calidad materialmente relevantes."
    ],
    [
      "innovation_investment",
      "internal",
      "Innovación e I+D",
      "Capacidad de innovación e I+D",
      [
        "Período",
        "Gasto I+D",
        "I+D sobre ventas",
        "Proyecto o producto",
        "Hito",
        "Resultado o monetización",
        "Fuente"
      ],
      "Serie anual y proyectos materiales; no confundir anuncios con ejecución."
    ],
    [
      "human_capital",
      "internal",
      "Recursos humanos y organizativos",
      "Recursos humanos y organizativos",
      [
        "Período",
        "Plantilla",
        "Función o geografía",
        "Rotación publicada",
        "Productividad",
        "Dependencia crítica",
        "Fuente"
      ],
      "Datos disponibles y riesgos de organización; métricas sectoriales equivalentes."
    ],
    [
      "moat_evidence",
      "internal",
      "MOAT: evidencia, resistencia y comparación",
      "Ventajas competitivas (MOAT)",
      [
        "Mecanismo de ventaja",
        "Evidencia y KPI",
        "Emisor",
        "Competidor de referencia",
        "Diferencial observable",
        "Durabilidad y erosión",
        "Prueba de invalidación",
        "Fuente"
      ],
      "Marca, costes, escala, intangibles, red, costes de cambio, barreras regulatorias y distribución según aplicabilidad. Separar ausencia de evidencia de ausencia de moat."
    ],
    [
      "pricing_power",
      "internal",
      "Escala y poder de fijación de precios",
      "Escalabilidad y poder de fijación de precios",
      [
        "Período",
        "Producto o segmento",
        "Precio o mix",
        "Volumen",
        "Margen o coste unitario",
        "Retención",
        "Evidencia de elasticidad",
        "Fuente"
      ],
      "Comparaciones homogéneas; no inferir causalidad de una sola correlación."
    ],
    [
      "vrio_resources",
      "internal",
      "Recursos y capacidades VRIO",
      "Análisis VRIO",
      [
        "Recurso",
        "Valioso",
        "Raro",
        "Difícil de imitar",
        "Organización para explotarlo",
        "Conclusión",
        "Evidencia"
      ],
      "Una fila por recurso material, juicio cualitativo sustentado."
    ],
    [
      "income_bridge",
      "financial",
      "Conciliación de la cuenta de resultados",
      "Diagrama Sankey de la cuenta de resultados",
      [
        "Partida",
        "Importe",
        "Signo",
        "Porcentaje de ingresos",
        "Período",
        "Moneda",
        "Fuente"
      ],
      "Último ejercicio y/o TTM homogéneo; cada flujo del Sankey conciliado con estados oficiales."
    ],
    [
      "income_compare",
      "financial",
      "Comparación de la cuenta anual y el último periodo",
      "Diagrama Sankey de la cuenta de resultados",
      [
        "Partida",
        "Importe anual",
        "Peso anual en ventas",
        "Importe intermedio",
        "Peso intermedio en ventas"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "expenses_nature",
      "financial",
      "Gastos por naturaleza",
      "Diagrama Sankey de la cuenta de resultados",
      [
        "Partida",
        "Importe anual",
        "Peso anual en gastos",
        "Importe intermedio",
        "Peso intermedio en gastos"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "payroll_function",
      "financial",
      "Remuneración y pagos en acciones por función",
      "Diagrama Sankey de la cuenta de resultados",
      [
        "Función",
        "Retribución anual",
        "SBC anual",
        "Retribución intermedia",
        "SBC intermedia"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "cost_drivers",
      "financial",
      "Factores del coste de ventas",
      "Diagrama Sankey de la cuenta de resultados",
      [
        "Componente",
        "Variación anual",
        "Variación intermedia",
        "Importe absoluto"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "income_history",
      "financial",
      "Cuenta de resultados histórica",
      "Evolución histórica de ingresos y beneficios",
      [
        "Período",
        "Ingresos",
        "Crecimiento interanual",
        "Coste de ventas",
        "Beneficio bruto",
        "EBITDA",
        "D&A",
        "EBIT",
        "Resultado financiero",
        "Impuestos",
        "Beneficio neto",
        "Fuente"
      ],
      "Cinco a diez ejercicios según disponibilidad y ocho trimestres; reportado frente a ajustado separado."
    ],
    [
      "gross_bridge",
      "financial",
      "Puente de beneficio bruto comparable",
      "Estructura de costes y márgenes",
      [
        "Componente del puente entre periodos",
        "Variación monetaria"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "gross_evidence",
      "financial",
      "Deterioro del margen bruto por ventana",
      "Estructura de costes y márgenes",
      [
        "Ventana",
        "Anterior",
        "Actual",
        "Caída",
        "Temporal",
        "Resto"
      ],
      "Mostrar ajustes observados, efectos condicionales y magnitud sin identificar. No sumar periodos solapados."
    ],
    [
      "margin_cost_history",
      "financial",
      "Costes y márgenes históricos",
      "Estructura de costes y márgenes",
      [
        "Período",
        "Margen bruto",
        "Margen EBITDA",
        "Margen EBIT",
        "Margen neto",
        "I+D",
        "Ventas y marketing",
        "G&A",
        "Otros costes",
        "Fuente"
      ],
      "Costes absolutos y sobre ventas; explicar variaciones y reclasificaciones."
    ],
    [
      "cash_compare",
      "financial",
      "Conversión a efectivo en periodos comparables",
      "Generación de flujo de caja libre",
      [
        "Magnitud",
        "Acumulado anterior",
        "Acumulado actual"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "cash_flow_history",
      "financial",
      "Flujos de caja y conciliación FCF",
      "Generación de flujo de caja libre",
      [
        "Período",
        "CFO",
        "CapEx total",
        "CapEx mantenimiento",
        "CapEx crecimiento",
        "FCF de caja",
        "FCF normalizado",
        "FCFF",
        "SBC",
        "Ajustes",
        "Fuente"
      ],
      "Separar definiciones y conciliarlas; no estimar mantenimiento como hecho."
    ],
    [
      "equivalent_cash",
      "financial",
      "Flujo equivalente y efectivo por acción",
      "Generación de flujo de caja libre",
      [
        "Cierre",
        "CFO equivalente",
        "FCF equivalente",
        "FCF efectivo",
        "FCF equivalente por acción"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "balance_history",
      "financial",
      "Balance y endeudamiento histórico",
      "Balance y endeudamiento",
      [
        "Período",
        "Activos",
        "Caja e inversiones líquidas",
        "Deuda financiera",
        "Arrendamientos",
        "Deuda neta",
        "Patrimonio",
        "Deuda neta sobre EBITDA",
        "Fuente"
      ],
      "Último balance y serie histórica; definición de deuda coherente con EV."
    ],
    [
      "debt_schedule",
      "financial",
      "Calendario de deuda y compromisos",
      "Balance y endeudamiento",
      [
        "Instrumento",
        "Principal",
        "Moneda",
        "Tipo de interés",
        "Vencimiento",
        "Garantías o covenants",
        "Conversión o dilución",
        "Fuente"
      ],
      "Todos los vencimientos y obligaciones materiales; liquidez y límites de refinanciación."
    ],
    [
      "capital_adjustment",
      "financial",
      "ROIC antes y después de obligaciones de adquisición",
      "ROIC y tasa de reinversión",
      [
        "Periodo",
        "NOPAT",
        "ROIC inicial",
        "ROIC con compromisos"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "roic_history",
      "financial",
      "Rentabilidad del capital y reinversión",
      "ROIC y tasa de reinversión",
      [
        "Período",
        "NOPAT",
        "Capital invertido medio",
        "ROIC",
        "Reinversión",
        "Tasa de reinversión",
        "ROIC incremental",
        "Definición y ajustes",
        "Fuente"
      ],
      "Series homogéneas; distinguir ROIC histórico de retorno incremental supuesto."
    ],
    [
      "working_capital",
      "financial",
      "Capital circulante y conversión",
      "Capital circulante",
      [
        "Período",
        "Clientes",
        "Inventarios",
        "Proveedores",
        "Otros saldos operativos",
        "Capital circulante",
        "Variación",
        "DSO",
        "DIO",
        "DPO",
        "Fuente"
      ],
      "Separar efectivo operativo de pasivos financieros; métricas equivalentes por sector."
    ],
    [
      "cash_per_share",
      "financial",
      "Flujo por acción antes y después de remuneración en acciones",
      "Dilución y evolución del beneficio por acción",
      [
        "Periodo",
        "CFO",
        "CapEx total",
        "FCF",
        "SBC",
        "Acciones medias equivalentes",
        "FCF por acción",
        "Flujo neto de SBC por acción"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "per_share_history",
      "financial",
      "Acciones, BPA y FCF por acción",
      "Dilución y evolución del beneficio por acción",
      [
        "Período",
        "Acciones básicas",
        "Acciones diluidas",
        "Acciones al cierre",
        "SBC",
        "Emisiones",
        "Recompras",
        "BPA diluido",
        "FCF por acción",
        "Fuente"
      ],
      "Conciliar acciones de fin de período con medias ponderadas; splits y derechos de conversión."
    ],
    [
      "accounting_flags",
      "financial",
      "Banderas rojas contables",
      "Banderas rojas contables",
      [
        "Hallazgo",
        "Período",
        "Importe o métrica",
        "Conciliación",
        "Materialidad",
        "Explicación alternativa",
        "Fuente",
        "Estado"
      ],
      "Devengos, ajustes no GAAP, SBC, partes relacionadas, auditor, capitalización y demás señales materiales."
    ],
    [
      "board_composition",
      "management",
      "Composición e independencia del consejo",
      "Análisis individual de los principales directivos",
      [
        "Consejero",
        "Desde",
        "Independencia al documento",
        "Comité/función",
        "Experiencia",
        "Prueba"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "management_evidence",
      "management",
      "Capacidad directiva y prueba pendiente",
      "Análisis individual de los principales directivos",
      [
        "Responsable",
        "Hecho documentado",
        "Evaluación y criterio para contrastarla"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "management_individual",
      "management",
      "Equipo directivo de la empresa",
      "Análisis individual de los principales directivos",
      [
        "Directivo",
        "Cargo",
        "Fecha de nombramiento",
        "Antigüedad",
        "Trayectoria y empresas anteriores",
        "Experiencia sectorial",
        "Responsabilidades",
        "Hitos y resultados verificables",
        "Riesgos o incidencias acreditadas",
        "Fuente y fecha"
      ],
      "Una fila por CEO, CFO, COO, CTO y restantes cargos materiales; fundador, presidente o consejeros clave cuando proceda."
    ],
    [
      "management_peers",
      "management",
      "Comparación de equipos directivos de competidores",
      "Comparación de equipos directivos con competidores",
      [
        "Empresa",
        "Directivo",
        "Cargo equivalente",
        "Fecha de nombramiento y antigüedad",
        "Experiencia sectorial y trayectoria",
        "Resultados durante su mandato",
        "Incentivos y propiedad divulgados",
        "Fortalezas y riesgos comparables",
        "Fuente y fecha"
      ],
      "Emisor y todos los competidores materiales de 3.14; una fila por directivo/función equivalente. Distinguir N/D y cargos no equivalentes; no inventar retribución privada ni ratings."
    ],
    [
      "prior_mandates",
      "management",
      "Antecedentes de las organizaciones dirigidas",
      "Trayectoria profesional y reputación",
      [
        "Responsable",
        "Organización",
        "Mandato",
        "Evento",
        "Resultado documentado",
        "Prueba en el emisor"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "executive_track_record",
      "management",
      "Trayectoria y ejecución directiva",
      "Trayectoria profesional y reputación",
      [
        "Directivo",
        "Empresa o mandato",
        "Período",
        "Decisión o hito",
        "Resultado verificable",
        "Contexto y atribución",
        "Fuente"
      ],
      "Logros, fallos y cambios de rol materiales; no atribuir resultados de empresa sin evidencia."
    ],
    [
      "pay_exposure",
      "management",
      "Retribución y derechos de participación",
      "Remuneración e incentivos",
      [
        "Ejecutivo",
        "Salario divisa de valoración",
        "Acciones/opciones concedidas divisa de valoración",
        "Remuneración total divisa de valoración",
        "Acciones existentes atribuidas",
        "Derechos adquiribles",
        "Participación económica existente"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "executive_pay",
      "management",
      "Remuneración e incentivos",
      "Remuneración e incentivos",
      [
        "Empresa",
        "Directivo",
        "Ejercicio",
        "Salario",
        "Bonus",
        "Equity y opciones",
        "Retribución total",
        "KPIs y condiciones",
        "Vesting",
        "Fuente"
      ],
      "Emisor y pares cuando se divulgue; misma moneda y convención o señalar diferencias."
    ],
    [
      "ownership_governance",
      "management",
      "Propiedad, voto y gobierno",
      "Skin in the game y estructura accionarial",
      [
        "Titular",
        "Cargo o tipo de accionista",
        "Acciones económicas",
        "Porcentaje económico",
        "Derechos de voto",
        "Opciones o instrumentos",
        "Fecha",
        "Fuente"
      ],
      "Insiders, titulares relevantes y clases de acción; distinguir beneficiario y poder de voto."
    ],
    [
      "stake_pay",
      "management",
      "Valor de la participación sobre remuneración",
      "Skin in the game y estructura accionarial",
      [
        "Ejecutivo",
        "Acciones emitidas atribuidas",
        "Derechos excluidos",
        "Valor atribuido",
        "Remuneración anual",
        "Valor sobre remuneración"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "guidance_timeline",
      "management",
      "Cronología de previsiones y alcance",
      "Cumplimiento histórico de objetivos y guidance",
      [
        "Fecha",
        "Ventas",
        "Métrica de beneficio",
        "Margen implícito",
        "Alcance"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "guidance_midpoints",
      "management",
      "Desviación frente al punto medio",
      "Cumplimiento histórico de objetivos y guidance",
      [
        "Ejercicio",
        "Guía anual de referencia y fecha, importe",
        "Punto medio, importe",
        "Realizado, importe",
        "Realizado menos punto medio, importe",
        "Fuentes"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "guidance_record",
      "management",
      "Guidance frente a ejecución",
      "Cumplimiento histórico de objetivos y guidance",
      [
        "Fecha del anuncio",
        "Ejercicio objetivo",
        "Métrica",
        "Guía inicial",
        "Revisiones",
        "Resultado",
        "Desviación",
        "Fuente"
      ],
      "Al menos cinco ejercicios cuando haya guidance; mismo denominador GAAP/no GAAP."
    ],
    [
      "credibility_sales",
      "management",
      "Ejecución de ingresos",
      "Cumplimiento histórico de objetivos y guidance",
      [
        "Publicado",
        "Ejercicio",
        "Mín.",
        "Centro",
        "Máx.",
        "Real",
        "Δ mín.",
        "Δ centro",
        "Δ máx."
      ],
      "Guía inicial, revisiones y cierre. Documentar adquisiciones, cambios de definición y explicación verificable."
    ],
    [
      "credibility_profit",
      "management",
      "Ejecución de rentabilidad",
      "Cumplimiento histórico de objetivos y guidance",
      [
        "Publicado",
        "Ejercicio",
        "Mín.",
        "Centro",
        "Máx.",
        "Real",
        "Δ mín.",
        "Δ centro",
        "Δ máx."
      ],
      "Separar indicador ajustado y contabilizado. Medir errores con signo y sesgo, sin probabilidades."
    ],
    [
      "direction_verdict",
      "management",
      "Dictamen de fiabilidad de la dirección",
      "Cumplimiento histórico de objetivos y guidance",
      [
        "Aspecto",
        "Dictamen",
        "Evidencia favorable y adversa",
        "Implicación para 9.1"
      ],
      "Cierre obligatorio de 6.6. Siete conclusiones documentadas por horizonte, sesgo, plan vigente, evidencia, reservas y consecuencias."
    ],
    [
      "acquisition_returns",
      "management",
      "Adquisiciones e inversiones materiales",
      "Política de asignación de capital",
      [
        "Operación",
        "Fecha",
        "Capital comprometido",
        "Objetivo declarado",
        "Retorno o resultado observado",
        "Deterioro o desviación",
        "Fuente"
      ],
      "Operaciones materiales, compromisos pendientes y seguimiento de retorno cuando se divulgue."
    ],
    [
      "capital_allocation",
      "management",
      "Asignación de capital",
      "Política de asignación de capital",
      [
        "Período",
        "FCF de caja",
        "CapEx crecimiento",
        "Adquisiciones",
        "Recompras netas",
        "Dividendos",
        "Amortización de deuda",
        "Financiación o emisión",
        "Variación de caja",
        "Fuente"
      ],
      "Cinco ejercicios y últimos trimestres; conciliación de fuentes y usos sin doble contar."
    ],
    [
      "swot_evidence",
      "strategy",
      "DAFO: síntesis documentada",
      "Matriz DAFO",
      [
        "Cuadrante",
        "Factor",
        "Evidencia",
        "Impacto",
        "Variable financiera",
        "Fuente"
      ],
      "Los cuatro cuadrantes, factores concretos y trazables."
    ],
    [
      "came_actions",
      "strategy",
      "CAME: acciones estratégicas",
      "Matriz CAME — corregir, afrontar, mantener y explotar",
      [
        "Categoría CAME",
        "Factor DAFO",
        "Acción",
        "Dirección o propuesta del analista",
        "Estado",
        "KPI",
        "Impacto",
        "Fuente"
      ],
      "Corregir, afrontar, mantener y explotar; distinguir acciones reales de recomendaciones analíticas."
    ],
    [
      "strategic_execution",
      "strategy",
      "Estrategia y objetivos frente a ejecución",
      "Evaluación crítica de la estrategia de la dirección",
      [
        "Objetivo",
        "Fecha y horizonte",
        "KPI objetivo",
        "Ejecución observada",
        "Desviación",
        "Implicación",
        "Fuente"
      ],
      "Objetivos materiales publicados y análisis crítico."
    ],
    [
      "driver_tests",
      "drivers",
      "Evidencia y prueba de los motores",
      "Motores de crecimiento",
      [
        "Motor",
        "Evidencia actual y mecanismo",
        "Papel en los escenarios y prueba siguiente"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "growth_drivers",
      "drivers",
      "Motores de crecimiento",
      "Motores de crecimiento",
      [
        "Driver",
        "Segmento",
        "Mecanismo",
        "Base observada",
        "Hipótesis",
        "Capital requerido",
        "Riesgo",
        "Fuente"
      ],
      "Motores actuales y futuros, sin doble contar ingresos."
    ],
    [
      "growth_bridge",
      "drivers",
      "Puente de crecimiento orgánico e inorgánico",
      "Crecimiento orgánico e inorgánico",
      [
        "Período",
        "Crecimiento reportado",
        "Volumen",
        "Precio y mix",
        "Adquisiciones",
        "Divisas",
        "Residual",
        "Fuente"
      ],
      "Conciliar con ventas reportadas; N/D si no hay descomposición."
    ],
    [
      "optionality",
      "drivers",
      "Opcionalidades y nuevos negocios",
      "Opcionalidades futuras",
      [
        "Oportunidad",
        "Evidencia",
        "TAM accesible",
        "Hitos",
        "Inversión requerida",
        "Escenario que la incorpora",
        "Límite",
        "Fuente"
      ],
      "Separar opciones no incorporadas de flujos ya proyectados."
    ],
    [
      "operating_kpi_watch",
      "drivers",
      "KPIs, catalizadores e hitos",
      "Catalizadores e indicadores de seguimiento",
      [
        "KPI o evento",
        "Último dato",
        "Período",
        "Objetivo o umbral",
        "Próxima fecha",
        "Escenario afectado",
        "Fuente"
      ],
      "Seguimiento verificable y condiciones de cambio de tesis."
    ],
    [
      "goal_landing",
      "valuation",
      "Conciliación de los dos mínimos de dirección",
      "Hipótesis de partida",
      [
        "Magnitud",
        "Objetivo",
        "Ajuste firmado",
        "Base",
        "Sin explicar"
      ],
      "Por cada objetivo vigente o ausencia justificada. Una fila por magnitud con los movimientos explicados."
    ],
    [
      "cost_path",
      "valuation",
      "Coste de ventas por abonado equivalente y margen de 2030",
      "Hipótesis de partida",
      [
        "Hipótesis",
        "Coste de referencia",
        "Coste adicional",
        "Bruto",
        "EBIT",
        "Ajustado"
      ],
      "Comparar coste requerido, observado y capacidad necesaria para cerrar la diferencia en la unidad operativa del sector."
    ],
    [
      "guide_link",
      "valuation",
      "Credibilidad y presupuesto",
      "Hipótesis de partida",
      [
        "Caso",
        "Ventas del periodo de enlace",
        "Beneficio ajustado del periodo",
        "Ventas anuales",
        "Beneficio ajustado anual",
        "Unidades",
        "Ingreso unitario",
        "EBIT anual"
      ],
      "Adaptar trimestre o periodo. Conciliar previsión reciente, histórico, metas de largo plazo y desviaciones."
    ],
    [
      "valuation_inputs",
      "valuation",
      "Hipótesis del modelo por escenario",
      "Hipótesis de partida",
      [
        "Escenario",
        "Ejercicio",
        "Variable",
        "Hipótesis",
        "Unidad",
        "Dato ancla",
        "Justificación",
        "Rango o sensibilidad",
        "Fuente"
      ],
      "Bear, Base y Bull año a año; distinguir estimación propia, consenso y dato."
    ],
    [
      "direction_effect",
      "valuation",
      "Del dictamen a las hipótesis y al valor",
      "Hipótesis de partida",
      [
        "Magnitud",
        "Sin historial",
        "+ Ingreso",
        "+ Eficiencia",
        "Base",
        "Plan"
      ],
      "Aislar cada mecanismo frente al contrafactual y conciliar ventas, márgenes, FCF, emisión, acciones, múltiplo, precio y CAGR. Adaptar los pasos al emisor."
    ],
    [
      "operating_path",
      "valuation",
      "Unidades, ingreso unitario y ventas por escenario",
      "Proyecciones financieras a cinco años",
      [
        "Caso",
        "Año",
        "Variación de unidades",
        "Cierre",
        "Media",
        "Variación del ingreso unitario",
        "Ingreso por unidad y periodo",
        "Ventas",
        "Variación de ventas"
      ],
      "Unidades operativas, volumen, precio, mezcla y perímetro. Adaptar al negocio."
    ],
    [
      "margin_drivers",
      "valuation",
      "Costes y persistencia",
      "Proyecciones financieras a cinco años",
      [
        "Caso",
        "Año",
        "Margen bruto",
        "Comercial",
        "Prestación",
        "Tecnología",
        "Administración",
        "EBIT",
        "Administración en importe"
      ],
      "Identificar costes por función, temporalidad, evidencia rival y palanca cuantitativa."
    ],
    [
      "earnings_bridge",
      "valuation",
      "Del resultado ajustado al operativo",
      "Proyecciones financieras a cinco años",
      [
        "Caso",
        "Año",
        "Ajustado",
        "Acciones",
        "Otros",
        "EBITDA",
        "D&A",
        "EBIT",
        "NOPAT"
      ],
      "Separar ajustes excepcionales y desembolsos de remuneración."
    ],
    [
      "investment_bridge",
      "valuation",
      "Inversión, circulante y retorno incremental",
      "Proyecciones financieras a cinco años",
      [
        "Caso",
        "Año",
        "CapEx",
        "Mant.",
        "Acc. cap.",
        "ΔCC",
        "FCF norm.",
        "FCFF",
        "R. incr."
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "projected_income",
      "valuation",
      "Cuenta de resultados proyectada",
      "Proyecciones financieras a cinco años",
      [
        "Escenario",
        "Ejercicio",
        "Ingresos",
        "Crecimiento",
        "Beneficio bruto",
        "EBITDA",
        "D&A",
        "EBIT",
        "Intereses",
        "Impuestos",
        "Beneficio neto",
        "BPA"
      ],
      "Cinco ejercicios por escenario, conectados al último dato observado."
    ],
    [
      "projected_cash_balance",
      "valuation",
      "Flujo de caja y balance proyectados",
      "Proyecciones financieras a cinco años",
      [
        "Escenario",
        "Ejercicio",
        "CFO",
        "CapEx mantenimiento",
        "CapEx crecimiento",
        "Variación circulante",
        "FCF",
        "Caja",
        "Deuda",
        "Acciones diluidas",
        "Acciones ordinarias al cierre"
      ],
      "Cinco ejercicios por escenario; conciliación de FCF y financiación."
    ],
    [
      "funding_path",
      "valuation",
      "Calendario de tesorería y dilución",
      "Necesidades de inversión y financiación",
      [
        "Caso",
        "Año",
        "Pagos",
        "Flujo disponible",
        "Emisión",
        "Acciones nuevas",
        "Retribución en acciones",
        "Liquidez",
        "Títulos"
      ],
      "Ensayar ruptura intermedia, límites finitos, precio de emisión y derechos."
    ],
    [
      "funding_caps",
      "valuation",
      "Límites de financiación y holgura",
      "Necesidades de inversión y financiación",
      [
        "Caso",
        "Renovación",
        "Emisión bruta",
        "Títulos",
        "Margen en títulos",
        "Deuda final"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "financing_projection",
      "valuation",
      "Inversión, financiación y dilución",
      "Necesidades de inversión y financiación",
      [
        "Escenario",
        "Período",
        "Caja inicial",
        "Flujo disponible",
        "Inversión",
        "Vencimientos",
        "Deuda nueva",
        "Emisión",
        "Recompras",
        "Caja final",
        "Acciones finales"
      ],
      "Anual o mensual cuando el riesgo de liquidez lo exija; comprobar capacidad de financiación."
    ],
    [
      "first_shortfall",
      "valuation",
      "Primera ruptura de liquidez",
      "Necesidades de inversión y financiación",
      [
        "Caso",
        "Mes",
        "Inicio",
        "Pagos",
        "Tras pagos",
        "Fin de mes"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "sales_market_history",
      "valuation",
      "Serie histórica reproducible de ventas, precio y múltiplos",
      "Análisis histórico de múltiplos",
      [
        "Período fiscal",
        "Fecha de publicación",
        "Fecha de mercado",
        "Ventas LTM",
        "Precio ajustado por splits",
        "Acciones compatibles",
        "Capitalización",
        "EV",
        "P/S LTM",
        "EV/ventas LTM",
        "Ventas indexadas",
        "Precio indexado",
        "Fuente y ajuste"
      ],
      "Mismos puntos y moneda de los dos gráficos; registrar componentes EV, precio sin ajuste y base común en el registro numérico; N/D y motivo, sin datos futuros."
    ],
    [
      "multiple_distribution",
      "valuation",
      "Distribución y contraste de múltiplos",
      "Análisis histórico de múltiplos",
      [
        "Múltiplo",
        "Observaciones",
        "Mínimo",
        "Mediana",
        "Media",
        "Máximo",
        "Desviación muestral",
        "Referencia fechada",
        "Diferencia frente a mediana"
      ],
      "Excluir denominadores no significativos. Identificar muestra, posición actual y sesgos."
    ],
    [
      "multiples_history",
      "valuation",
      "Múltiplos históricos, actuales y pares",
      "Análisis histórico de múltiplos",
      [
        "Empresa",
        "Fecha o ejercicio",
        "Precio",
        "Capitalización",
        "EV",
        "BPA",
        "EBITDA",
        "EBIT",
        "FCF pertinente",
        "PER",
        "EV/EBITDA",
        "EV/EBIT",
        "EV/FCF",
        "Fuente"
      ],
      "Cinco a diez ejercicios y múltiplo actual; períodos homogéneos, denominadores negativos N/M, comparables sectoriales."
    ],
    [
      "operating_kpis",
      "valuation",
      "Histórico operativo trimestral",
      "Análisis histórico de múltiplos",
      [
        "Periodo",
        "Cierre",
        "Unidades activas",
        "Canal principal",
        "Total por unidad",
        "Ventas",
        "Bruto",
        "Captación",
        "Dato posterior"
      ],
      "Usuarios activos o unidad equivalente, ARPU, adquisición, retención y bajas. Explicar ausencias."
    ],
    [
      "operating_ltm",
      "valuation",
      "Fundamentales y precio tras resultados",
      "Análisis histórico de múltiplos",
      [
        "Periodo",
        "Bruto",
        "EBIT",
        "FCF normalizado",
        "FCFF económico",
        "Acciones",
        "Capitalización",
        "EV sobre bruto",
        "EV sobre ventas"
      ],
      "Precio tras publicación y múltiplos de idéntica fecha con deuda y acciones conocidas."
    ],
    [
      "cash_market_history",
      "valuation",
      "Caja y múltiplos después de resultados",
      "Análisis histórico de múltiplos",
      [
        "Periodo",
        "Publicación",
        "Cierre",
        "Precio",
        "Ventas",
        "EV",
        "FCF norm.",
        "FCF conv.",
        "EV / N",
        "EV / C"
      ],
      "Alinear cierre fiscal y fecha de publicación con la observación de mercado posterior."
    ],
    [
      "peer_context",
      "valuation",
      "Comparación de flujos y múltiplos de pares",
      "Análisis histórico de múltiplos",
      [
        "Par",
        "EV",
        "FCF norm. FY",
        "EV / N",
        "FCF caja LTM",
        "EV / caja"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "market_verdict",
      "valuation",
      "Dictamen de divergencia y valoración",
      "Análisis histórico de múltiplos",
      [
        "Indicador",
        "Resultado"
      ],
      "Distinguir divergencia observada, explicación económica y efecto sobre la selección del múltiplo."
    ],
    [
      "terminal_evidence",
      "valuation",
      "Reinversión y duración",
      "Análisis histórico de múltiplos",
      [
        "Caso",
        "Capital",
        "Retorno incremental",
        "Crecimiento de salida",
        "Crecimiento perpetuo",
        "Valor de la transición",
        "Valor de continuidad",
        "FCF normalizado",
        "EV sobre flujo normalizado"
      ],
      "Histórico y pares admisibles, transición, tasa, rentas defendibles y riesgos sin duplicar."
    ],
    [
      "terminal_path",
      "valuation",
      "Transición de crecimiento",
      "Análisis histórico de múltiplos",
      [
        "Caso",
        "Año",
        "Crecimiento",
        "Ventas",
        "NOPAT",
        "Reinversión",
        "FCFF",
        "Valor al horizonte"
      ],
      "Convergencia por escenario y rendimiento incremental contrastado."
    ],
    [
      "cash_choice",
      "valuation",
      "Flujo de continuidad y múltiplo resultante",
      "Análisis histórico de múltiplos",
      [
        "Caso",
        "Flujo posterior a la transición",
        "Valor de continuidad",
        "EV en la salida",
        "EV sobre FCF",
        "Precio por acción"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "cash_exit_sensitivity",
      "valuation",
      "Sensibilidad estática del múltiplo de salida",
      "Análisis histórico de múltiplos",
      [
        "Referencia",
        "EV / FCF",
        "Precio por acción",
        "CAGR",
        "Entrada 15 %"
      ],
      "Elegido, actual, mediana, media, pares y actual ±20 %. Documentar cada N/M o N/D y el puente de derechos."
    ],
    [
      "cash_trace",
      "valuation",
      "Conciliación de caja observada",
      "Análisis histórico de múltiplos",
      [
        "Periodo",
        "CFO",
        "CapEx",
        "EBIT",
        "D&A",
        "Mant.",
        "ΔCC",
        "Ajuste",
        "Fuente"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "cash_ev",
      "valuation",
      "Puente de capitalización y valor de empresa",
      "Análisis histórico de múltiplos",
      [
        "Periodo",
        "Fecha títulos",
        "Acciones",
        "Deuda",
        "Caja",
        "Inversiones",
        "Ventas Δ",
        "FCF Δ",
        "Precio Δ"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "price_claims",
      "valuation",
      "Derechos y puente al precio",
      "Valoración por múltiplos",
      [
        "Caso",
        "EV",
        "Deuda neta",
        "Cobros",
        "Acc. previas",
        "Ejercicio",
        "Finales",
        "Precio por acción"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "dilution_alternative",
      "valuation",
      "Efecto de cambios en títulos",
      "Valoración por múltiplos",
      [
        "Caso",
        "Δ títulos netos",
        "Precio base del caso",
        "Precio alternativo"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "rights_cover",
      "valuation",
      "Cobros y cobertura de convertibles",
      "Valoración por múltiplos",
      [
        "Caso",
        "Precio sin cobro",
        "Cobro por cobertura",
        "Precio cubierto",
        "Precio DCF",
        "Cobro en DCF",
        "Precio DCF cubierto"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "value_bridge",
      "valuation",
      "Atribución de cambios de valor",
      "Valoración por múltiplos",
      [
        "Paso",
        "Primera base de comparación",
        "Variación frente a la primera",
        "Segunda base de comparación",
        "Variación frente a la segunda"
      ],
      "Pasos ordenados de ventas, margen, caja, financiación y múltiplo. En alta nueva comparar sensibilidad definida."
    ],
    [
      "revision_comparison",
      "valuation",
      "Variación frente a la edición anterior",
      "Valoración por múltiplos",
      [
        "Magnitud",
        "Edición de referencia",
        "Edición revisada"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "multiple_valuation",
      "valuation",
      "Puente al accionista y valoración por múltiplos",
      "Valoración por múltiplos",
      [
        "Escenario",
        "Métrica terminal",
        "Múltiplo terminal",
        "EV",
        "Caja y deuda",
        "Otros derechos",
        "Equity",
        "Acciones diluidas",
        "Precio por acción",
        "Justificación"
      ],
      "Tres escenarios; cálculo completo y múltiplo sustentado."
    ],
    [
      "sales_crosscheck",
      "valuation",
      "Contraste por valor de empresa sobre ventas",
      "Valoración por múltiplos",
      [
        "Caso",
        "EV / ventas",
        "FCFF / ventas",
        "EV modelo / FCFF",
        "Precio por acción",
        "CAGR",
        "EV / FCFF exigido"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "official_exit",
      "valuation",
      "Valoración oficial MIDAS",
      "Valoración por múltiplos",
      [
        "Caso",
        "EV / FCF",
        "Precio por acción",
        "CAGR fechas",
        "CAGR 5 años",
        "Entrada 15 %",
        "Viabilidad"
      ],
      "Por escenario y en la divisa del emisor. Referencia y fecha, múltiplo, objetivo, ambos horizontes, entrada y continuidad."
    ],
    [
      "price_reconciliation",
      "valuation",
      "Del cálculo de contraste al valor por acción",
      "Valoración por múltiplos",
      [
        "Concepto",
        "Unidad",
        "Contraste",
        "MIDAS",
        "Explicación económica"
      ],
      "Conciliar definiciones de flujo, múltiplo, deuda y liquidez, efectivo de ejercicio, opciones, convertibles, títulos y retorno."
    ],
    [
      "dcf_path",
      "valuation",
      "Descuento anual del flujo económico",
      "Descuento de flujos de caja (DCF)",
      [
        "Caso",
        "Año",
        "Ventas",
        "EBIT",
        "D&A",
        "Inversión",
        "FCFF",
        "Valor al horizonte"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "dcf_check",
      "valuation",
      "Contraste de valor de empresa y precio mediante DCF",
      "Descuento de flujos de caja (DCF)",
      [
        "Caso",
        "EV principal",
        "EV por DCF",
        "divisa de valoración principal",
        "divisa de valoración DCF",
        "Diferencia"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "dcf_valuation",
      "valuation",
      "Descuento de flujos de caja",
      "Descuento de flujos de caja (DCF)",
      [
        "Escenario",
        "Ejercicio",
        "FCFF o FCFE",
        "Tasa de descuento",
        "Factor descuento",
        "Valor presente",
        "Valor terminal",
        "EV o equity",
        "Precio por acción"
      ],
      "WACC o coste del equity, crecimiento terminal, reinversión y fecha de valoración explícitos."
    ],
    [
      "peer_cash_check",
      "valuation",
      "Comprobación del flujo normalizado de comparables",
      "Descuento de flujos de caja (DCF)",
      [
        "Empresa",
        "EV",
        "FCF normalizado",
        "CFO menos CapEx",
        "EV / FCF norm."
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "plan_test",
      "valuation",
      "Cumplimiento del plan estratégico de la dirección",
      "Escenarios Bear, Base y Bull",
      [
        "Caso",
        "Volumen",
        "Ingreso por unidad",
        "Ventas",
        "Margen bruto",
        "EBIT",
        "Resultado ajustado",
        "FCFF"
      ],
      "Resolver los requisitos económicos de las metas sin asignar un peso al cuarto caso. Acotar si faltan metas."
    ],
    [
      "scenario_comparison",
      "valuation",
      "Contraste económico de escenarios",
      "Escenarios Bear, Base y Bull",
      [
        "Escenario",
        "Crecimiento",
        "Margen",
        "Reinversión",
        "Financiación",
        "Múltiplo",
        "Supuestos diferenciadores",
        "Condiciones de invalidación"
      ],
      "Bear, Base y Bull; estrés separado cuando corresponda; sin probabilidades inventadas."
    ],
    [
      "return_bridge",
      "valuation",
      "Retorno y umbral por escenario",
      "Precios objetivos y CAGR",
      [
        "Caso",
        "Ventas",
        "EBIT",
        "FCF norm.",
        "Múltiplo",
        "Precio por acción",
        "CAGR",
        "Entrada 15 %"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "path_steps",
      "valuation",
      "Trayectoria ilustrativa por fracción de horizonte",
      "Precios objetivos y CAGR",
      [
        "Caso",
        "Inicio",
        "Primer tramo",
        "Segundo tramo",
        "Tercer tramo",
        "Cuarto tramo",
        "Final"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "price_cagr",
      "valuation",
      "Objetivos y CAGR",
      "Precios objetivos y CAGR",
      [
        "Escenario",
        "Precio de referencia",
        "Fecha de referencia",
        "Precio objetivo",
        "Fecha objetivo",
        "Años efectivos",
        "CAGR precio",
        "Retorno total si procede"
      ],
      "Tres escenarios; dividendos, divisa e impuestos tratados explícitamente."
    ],
    [
      "entry_grid",
      "valuation",
      "Umbrales de rentabilidad exigida",
      "Margen de seguridad y precios de entrada",
      [
        "Caso",
        "Umbral inferior",
        "Umbral intermedio",
        "Umbral de referencia",
        "Umbral superior"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "entry_thresholds",
      "valuation",
      "Precios de entrada y margen de seguridad",
      "Margen de seguridad y precios de entrada",
      [
        "Escenario",
        "Objetivo",
        "P10",
        "P12",
        "P15",
        "P20",
        "Precio de referencia",
        "Margen de seguridad",
        "Fórmula"
      ],
      "Retornos anuales requeridos; comparar precios de la misma fecha y moneda."
    ],
    [
      "success_cases",
      "valuation",
      "Comparación con el alcista y el plan",
      "Análisis de sensibilidad",
      [
        "Escenario",
        "Ventas al horizonte",
        "Margen EBIT",
        "EV sobre FCF",
        "Precio por acción",
        "CAGR por fechas"
      ],
      "Comparar alcista, plan y éxito extraordinario a la misma fecha, sin asignar probabilidad ni cambiar la entrada central."
    ],
    [
      "success_operations",
      "valuation",
      "Trayectoria operativa extraordinaria",
      "Análisis de sensibilidad",
      [
        "Periodo",
        "Unidades al cierre",
        "Unidades medias",
        "Ingreso unitario",
        "Ventas",
        "Margen bruto",
        "Margen EBIT",
        "FCFF"
      ],
      "Identificar el mecanismo que permite superar el alcista y las pruebas observables de capacidad y coste."
    ],
    [
      "success_cash",
      "valuation",
      "Puente de EBIT a flujo económico",
      "Análisis de sensibilidad",
      [
        "Partida",
        "Alcista",
        "Éxito extraordinario"
      ],
      "Conciliar impuestos, amortización, circulante, mantenimiento, remuneración capitalizada y expansión sin duplicarlos."
    ],
    [
      "success_funding",
      "valuation",
      "Liquidez, derechos y dilución",
      "Análisis de sensibilidad",
      [
        "Periodo",
        "Pagos",
        "Caja tras intereses",
        "Emisión bruta",
        "Caja final",
        "Deuda",
        "Acciones"
      ],
      "Reconciliar caja mínima, obligaciones, coste de emisión y acciones resultantes."
    ],
    [
      "success_stress",
      "valuation",
      "Contrapruebas de éxito extraordinario",
      "Análisis de sensibilidad",
      [
        "Supuesto retirado o choque",
        "Precio por acción o suspensión"
      ],
      "Retirar cada mejora, aislar el múltiplo y comprobar la continuidad sin fondos. Indicar qué refutaría el resultado."
    ],
    [
      "plan_refutation",
      "valuation",
      "Alternativas operativas frente al plan",
      "Análisis de sensibilidad",
      [
        "Prueba",
        "Ingresos al año del plan",
        "Beneficio al año del plan",
        "FCFF al horizonte",
        "Financiación",
        "Títulos emitidos",
        "Precio por acción"
      ],
      "Variar la senda de actividad, el coste y el momento de cumplimiento del plan por separado. Conciliar financiación y dilución."
    ],
    [
      "ronic_test",
      "valuation",
      "Límite del retorno incremental y precio",
      "Análisis de sensibilidad",
      [
        "Caso",
        "Retorno de partida",
        "Retorno limitado",
        "Múltiplo limitado",
        "Precio limitado",
        "Retorno adverso",
        "Precio adverso"
      ],
      "Mantener las demás variables, limitar el retorno incremental y calcular el nuevo múltiplo y precio."
    ],
    [
      "resilience_cases",
      "valuation",
      "Tensiones operativas, financieras y de descuento",
      "Análisis de sensibilidad",
      [
        "Prueba",
        "Tasa",
        "Múltiplo central",
        "Bajista",
        "Central",
        "Alcista",
        "Plan de la dirección"
      ],
      "Separar choques operativos y financieros, cuantificar la pérdida de continuidad e indicar el supuesto que se mantiene fijo."
    ],
    [
      "sensitivity_grid",
      "valuation",
      "Sensibilidades de valoración",
      "Análisis de sensibilidad",
      [
        "Escenario",
        "Variable A",
        "Variable B",
        "Rango A",
        "Rango B",
        "Precio o CAGR resultante",
        "Supuestos fijos"
      ],
      "Cruzar FCF normalizado y múltiplo por escenario. Mostrar el resultado por acción y los derechos que permanecen fijos."
    ],
    [
      "dcf_grid",
      "valuation",
      "Matriz de coste de capital y crecimiento perpetuo",
      "Análisis de sensibilidad",
      [
        "Caso",
        "WACC",
        "Precio con crecimiento bajo",
        "Precio con crecimiento central",
        "Precio con crecimiento alto"
      ],
      "Cruzar tasas y crecimiento estable por escenario con flujos explícitos fijos. Exigir WACC superior a g y suspender combinaciones inválidas."
    ],
    [
      "alpha_history",
      "valuation",
      "Rentabilidad relativa, alfa y riesgo",
      "Alfa histórico y rentabilidad relativa",
      [
        "Ventana y frecuencia",
        "Índice de referencia",
        "Moneda",
        "Observaciones",
        "Rentabilidad total anualizada acción",
        "Rentabilidad total anualizada índice",
        "Exceso anualizado",
        "Beta",
        "Alfa Jensen anualizado",
        "R",
        "Intervalo de confianza del alfa",
        "Fuente"
      ],
      "Ventana objetivo cinco años, retornos mensuales coincidentes, dividendos y splits; índice principal de mercado y contraste sectorial; mínimo 36 meses para regresión, tasa libre de riesgo compatible; no confundir exceso con alfa."
    ],
    [
      "excess_return",
      "valuation",
      "Exceso esperado frente a la referencia",
      "Fuentes de alfa potencial",
      [
        "Caso",
        "CAGR",
        "Exceso en pp",
        "Entrada divisa de valoración"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "alpha_thesis",
      "valuation",
      "Fuentes de alfa potencial",
      "Fuentes de alfa potencial",
      [
        "Expectativa del mercado y evidencia",
        "Hipótesis propia",
        "Diferencia",
        "Mecanismo de reconocimiento",
        "Efecto en flujo o múltiplo",
        "Catalizador",
        "Riesgo e invalidación",
        "Fuente"
      ],
      "Identificar la visión diferencial verificable; no prometer alfa ni atribuir probabilidad; retorno futuro relativo solo si se modela benchmark comparable."
    ],
    [
      "input_registry",
      "calculations",
      "Registro numérico de datos e hipótesis",
      "Datos de partida y fuentes",
      [
        "ID",
        "Variable",
        "Valor",
        "Unidad",
        "Período",
        "Tipo de dato",
        "Fuente y localizador",
        "Limitación"
      ],
      "Todas las magnitudes económicas materiales, sin números huérfanos."
    ],
    [
      "price_inputs",
      "calculations",
      "Comparaciones de precios y límites de cálculo",
      "Datos de partida y fuentes",
      [
        "ID",
        "Naturaleza, dato y cálculo",
        "Fuente, periodo y límite"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "management_inputs",
      "calculations",
      "Registro de cálculos directivos",
      "Datos de partida y fuentes",
      [
        "ID",
        "Naturaleza, dato y cálculo",
        "Fuente, periodo y límite"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "formula_registry",
      "calculations",
      "Registro de fórmulas",
      "Fórmulas utilizadas",
      [
        "ID",
        "Resultado",
        "Fórmula",
        "Operandos con ID",
        "Convención",
        "Unidad",
        "Resultado reproducido"
      ],
      "Fórmulas de históricos, proyecciones, valoración y alfa."
    ],
    [
      "assumption_register",
      "calculations",
      "Justificación de hipótesis",
      "Justificación de hipótesis",
      [
        "ID",
        "Hipótesis",
        "Ancla",
        "Evidencia favorable",
        "Evidencia contraria",
        "Sensibilidad",
        "Juicio"
      ],
      "Cada hipótesis material."
    ],
    [
      "equity_audit",
      "calculations",
      "Conciliación de valor de empresa y capital",
      "Desarrollo reproducible de los cálculos",
      [
        "Caso",
        "FCF",
        "EV / FCF",
        "EV",
        "Deuda neta",
        "Acciones",
        "Precio por acción"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "native_comparison",
      "calculations",
      "Contraste del modelo nativo",
      "Desarrollo reproducible de los cálculos",
      [
        "Ruta",
        "Flujo",
        "Deuda neta",
        "Acciones",
        "Precio por acción",
        "CAGR 5 años"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "calculation_reconciliation",
      "calculations",
      "Conciliación de cálculos y modelo",
      "Desarrollo reproducible de los cálculos",
      [
        "ID",
        "Resultado publicado",
        "Resultado reproducido",
        "Diferencia",
        "Tolerancia",
        "Ruta del modelo",
        "Estado"
      ],
      "Incluir resultados intermedios y control de todos los outputs."
    ],
    [
      "risk_review",
      "risks",
      "Señal, gravedad y efecto sobre la valoración",
      "Riesgos estructurales y coyunturales",
      [
        "Riesgo material",
        "Probabilidad cualitativa / severidad",
        "Señal de alerta y efecto sobre la valoración"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "risk_register",
      "risks",
      "Matriz de riesgos",
      "Riesgos estructurales y coyunturales",
      [
        "Riesgo",
        "Origen",
        "Impacto",
        "Horizonte",
        "Probabilidad cualitativa justificada",
        "Escenario o variable",
        "Mitigación",
        "Fuente"
      ],
      "Riesgos específicos y materiales; no inventar probabilidades."
    ],
    [
      "contrarian_case",
      "risks",
      "Argumentos contrarios a la tesis",
      "Tesis bajista y argumentos contrarios",
      [
        "Afirmación",
        "Evidencia contraria",
        "Mecanismo",
        "Implicación",
        "Respuesta o reserva",
        "Fuente"
      ],
      "Principal caso contrario y escenarios de deterioro."
    ],
    [
      "invalidation_rules",
      "risks",
      "Condiciones de invalidación",
      "Condiciones de invalidación",
      [
        "Hipótesis",
        "Indicador",
        "Umbral o condición verificable",
        "Fuente",
        "Acción analítica",
        "Puerta afectada"
      ],
      "Distinguir alerta, revisión e invalidación."
    ],
    [
      "source_groups",
      "monitoring",
      "Fuentes por familia y consulta archivada",
      "Informes oficiales",
      [
        "Grupo",
        "Documentos principales",
        "Consulta archivada"
      ],
      "Declarar periodo, fuente y unidad comparable."
    ],
    [
      "document_index",
      "monitoring",
      "Índice documental y de fuentes",
      "Informes oficiales",
      [
        "ID",
        "Documento o fuente",
        "Tipo",
        "Ejercicio o fecha",
        "Localizador",
        "Estado de revisión",
        "Enlace"
      ],
      "Incluir informes, llamadas, presentaciones y estudios sectoriales; conciliar corpus."
    ],
    [
      "event_calendar",
      "monitoring",
      "Calendario de seguimiento",
      "Calendario de próximos acontecimientos",
      [
        "Fecha",
        "Evento",
        "Confirmado o estimado",
        "KPI o documento esperado",
        "Implicación",
        "Fuente"
      ],
      "Resultados, vencimientos, decisiones regulatorias y otros hitos."
    ],
    [
      "revision_history",
      "conclusion",
      "Historial de actualizaciones",
      "Historial de actualizaciones",
      [
        "Fecha",
        "Cambio material",
        "Evidencia o motivo",
        "Efecto en supuestos o conclusión"
      ],
      "Únicamente al final; no reproducir informes anteriores."
    ]
  ],
  "parts": {
    "3.6.1": "Actualizaciones regulatorias materiales",
    "3.9.1": "Competencia y creación de valor",
    "3.14.1": "Posición en la cadena de valor",
    "3.15.1": "Límites de comparabilidad",
    "4.1.1": "Límites de las métricas por unidad",
    "4.5.1": "Prueba de durabilidad de la ventaja",
    "5.3.1": "Calidad del resultado y recuperación necesaria",
    "5.3.2": "Efectos del calendario y normalización",
    "5.4.1": "Conciliación de flujo equivalente y efectivo",
    "5.5.1": "Compromisos, arrendamientos y divisas",
    "5.8.1": "Ejecución financiera por acción y remuneración en acciones",
    "6.1.1": "Dirección e incentivos",
    "6.1.2": "Capacidades y pruebas pendientes",
    "6.3.1": "Resultados en mandatos previos",
    "6.3.2": "Evidencia adversa de ejecución",
    "6.4.1": "Conflictos y operaciones vinculadas",
    "6.4.2": "Exposición económica de los directivos",
    "6.5.1": "Incentivos y control",
    "6.5.2": "Contrapesos y sucesión",
    "6.5.3": "Participación frente a retribución",
    "6.6.1": "Cronología y evaluación de previsiones",
    "6.6.2": "Previsión y resultado",
    "6.6.3": "Revisión del plan estratégico",
    "6.6.4": "Desviaciones y excepciones",
    "6.6.5": "Política de ejecución y dictamen",
    "6.7.1": "Ejecución y asignación",
    "6.7.2": "Caso de inversión material",
    "6.7.3": "Evaluación conjunta y diligencia pendiente",
    "8.1.1": "Precio, captación e inversión",
    "8.1.2": "Integración y ventaja competitiva",
    "8.2.1": "Cambios de perímetro",
    "8.2.2": "Mezcla de productos y precios",
    "8.2.3": "Mejora regional y evidencia",
    "8.2.4": "Puente orgánico y adquirido",
    "8.5.1": "Calendario de reconocimiento",
    "8.5.2": "Competencia y coste",
    "8.5.3": "Extraordinarios y acciones",
    "8.5.4": "Calidad de caja",
    "8.5.5": "Traducción a escenarios",
    "8.5.6": "Resultados que cambiarían la decisión",
    "9.1.1": "Alcance del cierre",
    "9.1.2": "Ingresos y unidades",
    "9.1.3": "Gastos exigidos por el plan",
    "9.1.4": "Del compromiso a la base",
    "9.1.5": "Inversión, escala y calidad de caja",
    "9.1.6": "Presupuesto de coste en el año del plan",
    "9.1.7": "Horizonte de salida",
    "9.1.8": "Conciliación de objetivos y escenario central",
    "9.1.9": "Margen requerido y coste por unidad",
    "9.2.1": "Del resultado ajustado a efectivo",
    "9.2.2": "Periodo de enlace",
    "9.2.3": "Criterio contable y proyección",
    "9.3.1": "Calendario de obligaciones",
    "9.3.2": "Otros compromisos",
    "9.3.3": "Capital externo condicionado",
    "9.3.4": "Coste y dilución",
    "9.3.5": "Límite de continuidad",
    "9.4.1": "Divergencia entre negocio y cotización",
    "9.4.2": "Evolución histórica de múltiplos",
    "9.4.3": "Justificación económica de la divergencia",
    "9.4.4": "Referencias de valoración",
    "9.4.5": "Dictamen sobre el gap",
    "9.4.6": "Selección del múltiplo terminal",
    "9.4.7": "Sensibilidad y condiciones de invalidación",
    "9.5.1": "Derechos, financiación y precio",
    "9.6.1": "Contraste independiente por activos",
    "9.10.1": "Éxito extraordinario",
    "9.10.1.1": "Qué tendría que ocurrir",
    "9.10.1.2": "Cómo se financia el crecimiento",
    "9.10.1.3": "Del flujo al precio de salida",
    "9.10.1.4": "Qué puede hacer fallar el escenario",
    "9.10.1.5": "Fuentes y reproducción",
    "9.10.2": "Sensibilidad operativa y alternativas frente al plan directivo",
    "9.10.3": "Sensibilidad al rendimiento de la reinversión",
    "9.10.4": "Pruebas de resistencia operativa y financiera",
    "9.10.5": "Sensibilidad al FCF y al múltiplo de salida",
    "9.10.6": "Sensibilidad del DCF al WACC y al crecimiento perpetuo",
    "9.10.7": "Implicaciones para la tesis y condiciones que modificarían la conclusión",
    "10.1.1": "Cálculos y alcance de comparaciones de precios",
    "10.1.2": "Cálculos de dirección e incentivos",
    "11.1.1": "Riesgos materiales y condiciones de revisión",
    "12.1.1": "Estudios de negocio",
    "12.1.2": "Fuentes públicas primarias",
    "12.1.3": "Reproducción de la valoración vigente",
    "12.1.4": "Reproducción de ediciones anteriores",
    "12.1.5": "Fuentes y evidencias reproducibles",
    "12.1.6": "Referencias",
    "12.2.1": "Evidencia histórica adicional"
  },
  "plan": {
    "1.1": [],
    "1.2": [
      "table:summary_metrics"
    ],
    "1.3": [
      "table:scenario_snapshot",
      "table:summary_cases"
    ],
    "1.4": [],
    "2.1": [
      "table:business_flows",
      "chart:business_sankey",
      "table:sankey_revenue",
      "table:sankey_commercial",
      "chart:business_sankey_detail"
    ],
    "2.2": [
      "table:company_milestones"
    ],
    "2.3": [
      "table:products_economics"
    ],
    "2.4": [
      "table:geography_mix",
      "table:segment_mix",
      "chart:revenue_mix"
    ],
    "2.5": [
      "table:canvas_evidence",
      "chart:business_canvas"
    ],
    "2.6": [],
    "2.7": [],
    "2.8": [],
    "2.9": [],
    "2.10": [],
    "2.11": [],
    "2.12": [],
    "2.13": [],
    "2.14": [],
    "2.15": [],
    "3.1": [],
    "3.2": [],
    "3.3": [],
    "3.4": [],
    "3.5": [],
    "3.6": [
      "part:3.6.1",
      "table:pestel_factors",
      "chart:pestel"
    ],
    "3.7": [
      "table:market_population",
      "table:market_crosscheck",
      "table:market_sizing"
    ],
    "3.8": [
      "table:industry_history"
    ],
    "3.9": [
      "part:3.9.1"
    ],
    "3.10": [],
    "3.11": [],
    "3.12": [],
    "3.13": [
      "table:porter_forces",
      "chart:porter"
    ],
    "3.14": [
      "table:market_access",
      "part:3.14.1",
      "table:value_chain",
      "table:peer_comparison"
    ],
    "3.15": [
      "table:market_sample",
      "part:3.15.1",
      "table:market_share",
      "chart:competitive_position"
    ],
    "4.1": [
      "table:unit_compare",
      "part:4.1.1",
      "table:commercial_kpis"
    ],
    "4.2": [
      "table:productive_capacity"
    ],
    "4.3": [
      "table:innovation_investment"
    ],
    "4.4": [
      "table:human_capital"
    ],
    "4.5": [
      "part:4.5.1",
      "table:moat_evidence",
      "chart:moat_map"
    ],
    "4.6": [
      "table:pricing_power"
    ],
    "4.7": [
      "table:vrio_resources",
      "chart:vrio"
    ],
    "5.1": [
      "table:income_bridge",
      "chart:income_sankey",
      "table:income_compare",
      "chart:income_sankey_annual",
      "table:expenses_nature",
      "table:payroll_function",
      "chart:income_sankey_nature",
      "table:cost_drivers",
      "chart:income_sankey_nonop"
    ],
    "5.2": [
      "table:income_history",
      "chart:revenue_growth"
    ],
    "5.3": [
      "part:5.3.1",
      "chart:margin_history",
      "table:gross_bridge",
      "part:5.3.2",
      "table:gross_evidence",
      "chart:margin_bridge",
      "table:margin_cost_history",
      "chart:profit_margins"
    ],
    "5.4": [
      "table:cash_compare",
      "table:cash_flow_history",
      "chart:cash_conversion",
      "part:5.4.1",
      "table:equivalent_cash"
    ],
    "5.5": [
      "part:5.5.1",
      "table:balance_history",
      "table:debt_schedule",
      "chart:leverage"
    ],
    "5.6": [
      "table:capital_adjustment",
      "table:roic_history",
      "chart:roic_reinvestment"
    ],
    "5.7": [
      "table:working_capital"
    ],
    "5.8": [
      "part:5.8.1",
      "table:cash_per_share",
      "table:per_share_history",
      "chart:dilution",
      "chart:per_share"
    ],
    "5.9": [
      "table:accounting_flags"
    ],
    "6.1": [
      "table:board_composition",
      "part:6.1.1",
      "part:6.1.2",
      "table:management_evidence",
      "table:management_individual"
    ],
    "6.2": [
      "table:management_peers"
    ],
    "6.3": [
      "part:6.3.1",
      "table:prior_mandates",
      "part:6.3.2",
      "table:executive_track_record"
    ],
    "6.4": [
      "part:6.4.1",
      "part:6.4.2",
      "table:pay_exposure",
      "table:executive_pay"
    ],
    "6.5": [
      "part:6.5.1",
      "part:6.5.2",
      "table:ownership_governance",
      "part:6.5.3",
      "table:stake_pay"
    ],
    "6.6": [
      "table:guidance_timeline",
      "part:6.6.1",
      "table:guidance_midpoints",
      "table:guidance_record",
      "chart:guidance_actual",
      "part:6.6.2",
      "part:6.6.3",
      "part:6.6.4",
      "table:credibility_sales",
      "table:credibility_profit",
      "part:6.6.5",
      "table:direction_verdict"
    ],
    "6.7": [
      "part:6.7.1",
      "part:6.7.2",
      "part:6.7.3",
      "table:acquisition_returns",
      "table:capital_allocation",
      "chart:capital_allocation"
    ],
    "7.1": [],
    "7.2": [],
    "7.3": [],
    "7.4": [],
    "7.5": [
      "table:swot_evidence",
      "chart:swot"
    ],
    "7.6": [
      "table:came_actions",
      "chart:came"
    ],
    "7.7": [],
    "7.8": [
      "table:strategic_execution"
    ],
    "8.1": [
      "part:8.1.1",
      "part:8.1.2",
      "table:driver_tests",
      "table:growth_drivers"
    ],
    "8.2": [
      "part:8.2.1",
      "part:8.2.2",
      "part:8.2.3",
      "part:8.2.4",
      "table:growth_bridge"
    ],
    "8.3": [],
    "8.4": [
      "table:optionality"
    ],
    "8.5": [
      "part:8.5.1",
      "part:8.5.2",
      "part:8.5.3",
      "part:8.5.4",
      "part:8.5.5",
      "part:8.5.6",
      "table:operating_kpi_watch",
      "chart:operating_kpis"
    ],
    "9.1": [
      "part:9.1.1",
      "part:9.1.2",
      "part:9.1.3",
      "part:9.1.4",
      "part:9.1.5",
      "part:9.1.6",
      "part:9.1.7",
      "part:9.1.8",
      "table:goal_landing",
      "part:9.1.9",
      "table:cost_path",
      "table:guide_link",
      "table:valuation_inputs",
      "table:direction_effect",
      "chart:direction_path"
    ],
    "9.2": [
      "table:operating_path",
      "table:margin_drivers",
      "part:9.2.1",
      "part:9.2.2",
      "part:9.2.3",
      "table:earnings_bridge",
      "table:investment_bridge",
      "table:projected_income",
      "table:projected_cash_balance",
      "chart:scenario_fundamentals",
      "chart:scenario_margin",
      "chart:scenario_fcff"
    ],
    "9.3": [
      "part:9.3.1",
      "part:9.3.2",
      "part:9.3.3",
      "part:9.3.4",
      "part:9.3.5",
      "table:funding_path",
      "table:funding_caps",
      "table:financing_projection",
      "table:first_shortfall"
    ],
    "9.4": [
      "part:9.4.1",
      "chart:sales_price_indexed",
      "chart:operating_scale",
      "part:9.4.2",
      "chart:sales_multiple_overlay",
      "chart:operating_market",
      "chart:sales_cash_ltm",
      "part:9.4.3",
      "chart:operating_conversion",
      "chart:cash_multiple_ltm",
      "chart:cash_price_divergence",
      "part:9.4.4",
      "table:sales_market_history",
      "table:multiple_distribution",
      "table:multiples_history",
      "chart:historical_multiples",
      "table:operating_kpis",
      "table:operating_ltm",
      "table:cash_market_history",
      "table:peer_context",
      "part:9.4.5",
      "table:market_verdict",
      "part:9.4.6",
      "table:terminal_evidence",
      "table:terminal_path",
      "table:cash_choice",
      "part:9.4.7",
      "table:cash_exit_sensitivity",
      "table:cash_trace",
      "table:cash_ev"
    ],
    "9.5": [
      "table:price_claims",
      "part:9.5.1",
      "table:dilution_alternative",
      "table:rights_cover",
      "table:value_bridge",
      "table:revision_comparison",
      "table:multiple_valuation",
      "table:sales_crosscheck",
      "table:official_exit",
      "table:price_reconciliation"
    ],
    "9.6": [
      "part:9.6.1",
      "table:dcf_path",
      "table:dcf_check",
      "table:dcf_valuation",
      "table:peer_cash_check"
    ],
    "9.7": [
      "table:plan_test",
      "table:scenario_comparison"
    ],
    "9.8": [
      "table:return_bridge",
      "table:path_steps",
      "chart:scenario_targets",
      "chart:scenario_total_return",
      "table:price_cagr",
      "chart:scenario_paths"
    ],
    "9.9": [
      "table:entry_grid",
      "chart:entry_price",
      "table:entry_thresholds"
    ],
    "9.10": [
      "part:9.10.1",
      "table:success_cases",
      "part:9.10.1.1",
      "table:success_operations",
      "part:9.10.1.2",
      "table:success_cash",
      "table:success_funding",
      "part:9.10.1.3",
      "part:9.10.1.4",
      "table:success_stress",
      "part:9.10.1.5",
      "part:9.10.2",
      "table:plan_refutation",
      "part:9.10.3",
      "table:ronic_test",
      "chart:reinvestment_sensitivity",
      "part:9.10.4",
      "table:resilience_cases",
      "part:9.10.5",
      "table:sensitivity_grid",
      "chart:valuation_sensitivity",
      "part:9.10.6",
      "table:dcf_grid",
      "part:9.10.7"
    ],
    "9.11": [
      "table:alpha_history",
      "chart:relative_total_return",
      "chart:rolling_alpha_beta"
    ],
    "9.12": [
      "table:excess_return",
      "table:alpha_thesis"
    ],
    "10.1": [
      "table:input_registry",
      "part:10.1.1",
      "table:price_inputs",
      "part:10.1.2",
      "table:management_inputs"
    ],
    "10.2": [
      "table:formula_registry"
    ],
    "10.3": [
      "table:assumption_register"
    ],
    "10.4": [
      "table:equity_audit",
      "table:native_comparison",
      "table:calculation_reconciliation"
    ],
    "11.1": [
      "part:11.1.1",
      "table:risk_review",
      "table:risk_register"
    ],
    "11.2": [
      "table:contrarian_case"
    ],
    "11.3": [],
    "11.4": [
      "table:invalidation_rules"
    ],
    "12.1": [
      "part:12.1.1",
      "part:12.1.2",
      "part:12.1.3",
      "part:12.1.4",
      "part:12.1.5",
      "table:source_groups",
      "part:12.1.6",
      "table:document_index"
    ],
    "12.2": [
      "part:12.2.1"
    ],
    "12.3": [],
    "12.4": [],
    "12.5": [
      "table:event_calendar"
    ],
    "13.1": [],
    "13.2": [],
    "13.3": [],
    "13.4": [
      "table:revision_history"
    ]
  },
  "series": {
    "business_sankey": [
      "Clientes",
      "Producto o servicio",
      "Canal de monetización",
      "Ingresos"
    ],
    "business_sankey_detail": [
      "Origen comercial",
      "Geografía",
      "Mezcla y cobertura"
    ],
    "revenue_mix": [
      "Ventas por segmento",
      "Peso por geografía"
    ],
    "business_canvas": [
      "Socios",
      "Actividades",
      "Recursos",
      "Valor",
      "Relaciones",
      "Canales",
      "Clientes",
      "Costes",
      "Ingresos"
    ],
    "pestel": [
      "Política",
      "Economía",
      "Sociedad",
      "Tecnología",
      "Medio ambiente",
      "Marco legal"
    ],
    "porter": [
      "Rivalidad",
      "Poder de clientes",
      "Poder de proveedores",
      "Sustitutos",
      "Entrantes"
    ],
    "competitive_position": [
      "Emisor",
      "Pares de mercado",
      "Cuota o posición"
    ],
    "moat_map": [
      "Mecanismo",
      "Duración",
      "Comparables",
      "Erosión"
    ],
    "vrio": [
      "Valor",
      "Rareza",
      "Imitabilidad",
      "Organización"
    ],
    "income_sankey": [
      "Ingresos por origen",
      "Coste de ventas",
      "Bruto",
      "Gastos por función",
      "EBIT",
      "Resultado"
    ],
    "income_sankey_annual": [
      "Ingresos",
      "Costes",
      "Gastos",
      "Resultado operativo",
      "Resultado neto anual"
    ],
    "income_sankey_nature": [
      "Remuneración",
      "Marketing",
      "Otros gastos",
      "Periodo anual e intermedio"
    ],
    "income_sankey_nonop": [
      "EBIT",
      "Resultado financiero",
      "Impuestos",
      "Resultado neto"
    ],
    "revenue_growth": [
      "Ventas anuales",
      "Variación anual",
      "Ventas intermedias",
      "Variación interanual"
    ],
    "margin_history": [
      "Márgenes históricos comparables",
      "Cambio de régimen"
    ],
    "margin_bridge": [
      "Bruto",
      "Costes comerciales",
      "Prestación",
      "Tecnología",
      "Administración",
      "EBIT"
    ],
    "profit_margins": [
      "Bruto",
      "EBITDA",
      "EBIT",
      "Neto",
      "Márgenes sobre ventas"
    ],
    "cash_conversion": [
      "CFO",
      "CapEx",
      "FCF de caja",
      "FCF normalizado"
    ],
    "leverage": [
      "Caja",
      "Deuda",
      "Deuda neta",
      "Deuda neta sobre EBITDA",
      "Vencimientos"
    ],
    "roic_reinvestment": [
      "ROIC",
      "Reinversión",
      "Tasa de reinversión"
    ],
    "dilution": [
      "Acciones medias",
      "Acciones al cierre",
      "SBC",
      "Recompras"
    ],
    "per_share": [
      "BPA",
      "FCF por acción"
    ],
    "guidance_actual": [
      "Objetivo",
      "Resultado realizado",
      "Periodo"
    ],
    "capital_allocation": [
      "Inversión",
      "Adquisiciones",
      "Retornos al accionista",
      "Variación de caja"
    ],
    "swot": [
      "Debilidades",
      "Amenazas",
      "Fortalezas",
      "Oportunidades"
    ],
    "came": [
      "Corregir",
      "Afrontar",
      "Mantener",
      "Explotar"
    ],
    "operating_kpis": [
      "Unidades activas",
      "Ingreso por unidad",
      "Trayectoria reciente"
    ],
    "direction_path": [
      "Contrafactual",
      "Cambios sucesivos",
      "Base",
      "Plan"
    ],
    "scenario_fundamentals": [
      "Ventas por periodo y escenario"
    ],
    "scenario_margin": [
      "Margen EBIT por periodo y escenario"
    ],
    "scenario_fcff": [
      "FCFF por periodo y escenario"
    ],
    "sales_price_indexed": [
      "Ventas LTM indexadas",
      "Cotización comparable indexada"
    ],
    "operating_scale": [
      "Volumen",
      "Ventas",
      "Cotización indexada"
    ],
    "sales_multiple_overlay": [
      "Ventas LTM",
      "Precio sobre ventas",
      "EV sobre ventas"
    ],
    "operating_market": [
      "EV sobre ventas",
      "EV sobre bruto",
      "Capitalización"
    ],
    "sales_cash_ltm": [
      "Ventas LTM",
      "EV sobre FCF normalizado"
    ],
    "operating_conversion": [
      "Bruto",
      "EBIT",
      "FCF normalizado",
      "FCFF económico"
    ],
    "cash_multiple_ltm": [
      "FCF normalizado",
      "FCF de caja",
      "Múltiplos respectivos"
    ],
    "cash_price_divergence": [
      "Ventas",
      "Flujo normalizado",
      "Cotización con base común"
    ],
    "historical_multiples": [
      "Múltiplos válidos",
      "Referencia histórica",
      "Pares"
    ],
    "scenario_targets": [
      "Referencia",
      "Precio objetivo",
      "CAGR por escenario"
    ],
    "scenario_total_return": [
      "Variación acumulada por escenario"
    ],
    "scenario_paths": [
      "Referencia",
      "Tramos del horizonte",
      "Precio final por escenario"
    ],
    "entry_price": [
      "Referencia",
      "Entradas por escenario y rentabilidad exigida"
    ],
    "reinvestment_sensitivity": [
      "Retorno histórico",
      "Retorno limitado",
      "Retorno central",
      "Precio por acción"
    ],
    "valuation_sensitivity": [
      "Choque inferior",
      "Punto central",
      "Choque superior",
      "Precio por escenario"
    ],
    "relative_total_return": [
      "Retorno total del emisor",
      "Índice de mercado",
      "Referencia sectorial"
    ],
    "rolling_alpha_beta": [
      "Alfa móvil",
      "Beta móvil",
      "Ventana y referencia"
    ]
  },
  "calculations": {
    "1.2": [
      "LTM = último ejercicio + acumulado − acumulado comparable",
      "EBITDA, flujo de caja, deuda neta, capitalización y EV"
    ],
    "1.3": [
      "Precio a salida, CAGR por fechas y umbral de entrada"
    ],
    "2.1": [
      "Peso = importe / ventas",
      "Crecimiento interanual sobre base comparable"
    ],
    "2.4": [
      "Cierre parcial por diferencia",
      "Conciliación de ingresos residuales"
    ],
    "3.7": [
      "Población × penetración × gasto",
      "TAM, SAM y SOM sin sumar cohortes solapadas"
    ],
    "3.15": [
      "Cuota de muestra y límites de extrapolación"
    ],
    "4.1": [
      "Retención, coste de adquisición e ingreso por unidad compatible"
    ],
    "5.1": [
      "Peso sobre ventas y gastos",
      "Remuneración, costes residuales y puente firmado de EBIT a neto"
    ],
    "5.2": [
      "EBITDA operativo, estacionalidad y LTM"
    ],
    "5.3": [
      "Efectos temporales, mezcla y margen normalizado"
    ],
    "5.4": [
      "CFO − inversión total",
      "FCF equivalente, normalizado y económico"
    ],
    "5.6": [
      "NOPAT / capital medio",
      "Reinversión y retorno incremental con y sin obligaciones"
    ],
    "5.7": [
      "Circulante operativo y variación"
    ],
    "5.8": [
      "FCF por acción antes y después de SBC"
    ],
    "6.5": [
      "Valor económico / remuneración y diferencia frente a voto"
    ],
    "6.6": [
      "Desviación frente a mínimo, centro y máximo por objetivo"
    ],
    "6.7": [
      "Crecimiento orgánico neto de adquisiciones",
      "Fuentes y usos, flujo de inversión y financiación"
    ],
    "8.2": [
      "Atribución por precio, volumen, adquisición y perímetro"
    ],
    "9.1": [
      "Margen exigido por el plan",
      "Efecto de cambios de coste y capacidad"
    ],
    "9.2": [
      "Volumen medio × ingreso unitario × periodos",
      "Conciliación a NOPAT y FCFF"
    ],
    "9.3": [
      "Saldo antes y después de pagos, comisiones y dilución"
    ],
    "9.4.1": [
      "Ventas LTM y cambio indexado con fecha común"
    ],
    "9.4.3": [
      "Descomposición de la divergencia entre precio y negocio"
    ],
    "9.4.4": [
      "EV, múltiplos, distribución y elegibilidad"
    ],
    "9.4.5": [
      "Conciliación de múltiplos financieros y económicos"
    ],
    "9.4.6": [
      "FCFF = NOPAT × (1 − g / retorno incremental)",
      "Transición descontada y EV / FCF"
    ],
    "9.4.7": [
      "Recalcular bajo referencias alternativas y suspender múltiplos sin denominador válido"
    ],
    "9.5": [
      "Financiación neta, ejercicio de derechos, conversión y precio por acción",
      "Atribución secuencial de cambios de valor"
    ],
    "9.6": [
      "Valor de continuidad = FCFF siguiente / (WACC − g)",
      "Descuento a fecha común y conciliación con el valor por múltiplos"
    ],
    "9.8": [
      "CAGR = (precio final / referencia) elevado al inverso del plazo en años, menos uno"
    ],
    "9.9": [
      "Entrada = precio final / (1 + retorno exigido) elevado al plazo"
    ],
    "9.10.1.3": [
      "Precio extraordinario tras deuda y dilución",
      "CAGR por días reales, con las fechas del caso central"
    ],
    "9.10.2": [
      "Aislar el efecto de volumen, coste y plazo frente al plan"
    ],
    "9.10.3": [
      "Retorno limitado → reinversión → FCFF → múltiplo → precio"
    ],
    "9.10.4": [
      "Choques operativos y de financiación, ruptura de liquidez"
    ],
    "9.10.5": [
      "Precio de cada combinación de FCF y múltiplo tras el puente al accionista"
    ],
    "9.10.6": [
      "DCF por combinación admisible de WACC y g"
    ],
    "9.10.7": [
      "Separar efecto operativo y financiero, identificar umbral de revisión y suspensión"
    ],
    "9.11": [
      "Alfa anualizado, beta, rentabilidad total y ventanas comunes"
    ],
    "9.12": [
      "CAGR diferencial frente al índice"
    ],
    "10.1": [
      "Registro de cálculos auxiliares de precios, comparables, retribución y propiedad"
    ],
    "10.2": [
      "Identidades del motor, definiciones de flujo, derechos, precio y CAGR"
    ],
    "10.4": [
      "Conciliar motor, hoja, web, PDF y ficha antes del redondeo"
    ],
    "11.4": [
      "Umbral de invalidación y acción procedente"
    ],
    "13.1": [
      "Evaluar evidencia, retorno y riesgo frente al umbral de decisión"
    ]
  },
  "notes": {
    "9.4.1": "Fechar el primer dato común y medir la diferencia de crecimiento.",
    "9.4.2": "Contrastar múltiplos de ventas, beneficio y caja con el mismo calendario.",
    "9.4.3": "Separar demanda, coste, capital y efecto del denominador.",
    "9.4.4": "Comparar historia, observación actual y pares con perímetros homogéneos.",
    "9.4.5": "Clasificar la divergencia y explicar su efecto sobre la valoración.",
    "9.4.6": "Justificar la tasa, madurez, retorno y duración de la ventaja. Elegir el múltiplo desde el flujo.",
    "9.4.7": "Identificar qué invalidaría la elección y conservar la conciliación de fuentes.",
    "9.10.1": "Separar la vía de éxito del alcista y del plan. No ponderar en el caso central.",
    "9.10.1.1": "Demostrar escala, capacidad y coste con evidencia favorable y adversa.",
    "9.10.1.2": "Proyectar inversiones, obligaciones y dilución antes del precio.",
    "9.10.1.3": "Conciliar valor del negocio y valor por acción. Comparar por fechas reales.",
    "9.10.1.4": "Retirar cada mejora y probar continuidad sin financiación adicional.",
    "9.10.1.5": "Referenciar el cálculo, sus celdas, las fuentes y las condiciones de reapertura.",
    "9.10.2": "Contrastar el plan vigente con alternativas de ejecución sin imponer un descuento genérico.",
    "9.10.3": "Aislar el efecto de la productividad del capital sobre el precio.",
    "9.10.4": "Medir el primer déficit y el efecto por acción de cada tensión.",
    "9.10.5": "Distinguir la contribución del flujo de la del múltiplo.",
    "9.10.6": "Mantener fijos los flujos explícitos y excluir los pares incompatibles.",
    "9.10.7": "Identificar la variable decisiva, su umbral, evidencia de refutación y acción de seguimiento."
  },
  "checks": {
    "9.4.1": [
      "Ventas LTM, cotización y múltiplos: lectura conjunta",
      "¿Cuánta caja respalda la cotización?",
      "Divergencia entre clientes, caja y precio"
    ],
    "9.4.3": [
      "Qué explica la divergencia"
    ],
    "9.4.6": [
      "G03 · Elección del múltiplo",
      "Evidencia para el múltiplo",
      "Tasa y madurez",
      "Rentabilidad y transición",
      "Duración"
    ],
    "9.4.7": [
      "G04 · Qué invalidaría la elección"
    ],
    "9.10.7": [
      "Qué haría cambiar la conclusión"
    ]
  }
});
export const THESIS_SECTIONS=THESIS_FRAMEWORK.sections;
// The previous catalogue used identical chapter/subheading layout. Preserve reading historical reports without granting current compliance.
const hasMigratedLayout=full=>["2026-12-08.3","2026-12-11.1","2026-12-13.2","2026-12-14.2",THESIS_FRAMEWORK.version].includes(full?.framework_version);
// Public metadata only. Authorization is enforced by Drive on each file.
export const THESIS_DOWNLOADS = Object.freeze({
 "6268":{"pdf":{"id":"1OOigM_9SPJx34dgokwiJE_n1wuw-pPph","sha256":"887a75f49d205fd25f48f69c4b3a7c41944f15d867a60f5da1291829fc741f6c","bytes":17997}},
 "6324":{"pdf":{"id":"1WSl_hD2X3MzgcEB5JLSP-46YbfbCWVwq","sha256":"27a22ca8995ce5a13b58e31f68ce5c79c7db6d58de60a8063d5482beb4ffc81a","bytes":24217}},
 "ACS.MC":{"pdf":{"id":"1Z40R0SJxRDoTH3zyA7g9ONuy7Y34oR8t","sha256":"e21e48b2f38ea772852d559a5ce5d4d809b8c259e71d05bb9f7d82774165417d","bytes":12374}},
 "ADBE":{"xlsx":{"id":"16NdeV8OYr2sJ0rVZZ_E5a2mzhyI5Uk5r","sha256":"9a460871c5c28352bebfae19e4c06b9c17d1fb5d4ed811f7605773145868b774","bytes":192407},"pdf":{"id":"117wPhL-YRl1KVgxPUiramk1HCWj5TGCy","sha256":"20d00eedddd7bebe972e239f12eb7c36b0d9714a5868bd3a3e22a93f6ea066d0","bytes":3416776}},
 "AEP":{"pdf":{"id":"1Z-ooQHZBwQ4dyA23OGcxV6l0LJY22LuR","sha256":"ceaf7095ed7cf905848f299f06f5e3bb19092b59d133fae45b774db4b82bcfbc","bytes":8666}},
 "AMZN":{"pdf":{"id":"1xznjyKkZ20MD46-fOUSiqQR79lk85LNB","sha256":"f7e5ffca5efa576bd9f20e66fd8c46dce3e3e396fa98308c536f85393024d1d0","bytes":12394}},
 "ASTS":{"pdf":{"id":"1AATEydXOs26PmMMNOUcjpV808n5yFyQc","sha256":"da5b10b980389e963930dbb0611d2b3865e21751aab560f604e4a8a66ceb0532","bytes":12191}},
 "CAT":{"xlsx":{"id":"1KRU5QE-uHYfyw6zWnQNCTv-4VelneNG7","sha256":"a9207e10714c6ead00cad77437d671a8582b4812f77152b683da0d16f51a37c7","bytes":187799},"pdf":{"id":"1M6tQx-boviwcOa62KUdpR5E0mbOmR82N","sha256":"34b4cdcaf344f446214e94d27e4f08097f856a92ac9d361cf7fbbaf0d8b1ceb2","bytes":2698624}},
 "CMS":{"pdf":{"id":"1mMLZvpyfGv9lebcAiR2ivZbQu1if0stB","sha256":"ce2ff611741b76a2c46d60817a218ff4eea85073df6537a03d9bf35fa0996866","bytes":12774}},
 "DTE":{"pdf":{"id":"1CMPaOMHoLXAEA7wiKnRvlWzdxEAOJ9rD","sha256":"3e79b7985c682214b15e8277737893325726742113c75dd4238ab71ea01e4e7f","bytes":13700}},
 "FE":{"pdf":{"id":"1o2F86Ya-Z9Xjn315RsEoxg7OSEzkF3hx","sha256":"7d04d50f1129b0177d7e5e9b6a50a0b81cc9ce8a6c3ec97614217a3615ff1942","bytes":8907}},
 "HIMS":{"pdf":{"id":"1RjM1TwiCTXE6njgwOwPTZZ6aYHzubhl6","sha256":"9261cd80cc2b1f9da5d6a888f779e56740e4dc46426ad181aa7407f2d4d5e3d6","bytes":6357795},"sheets":{"id":"1jhxCds131RbBOhL0fM9FDNhcSRM0vtCL1mlo4t6ntLQ","gid":226671723,"mime":"application/vnd.google-apps.spreadsheet"}},
 "META":{"xlsx":{"id":"1iOVZ7Y08lG0VtiQhKUWKZwDBI35OnQmc","sha256":"4daba6ba9b73c29fd0416134a850ee1600a5574c00d7b985abebfdd424bb6575","bytes":192477},"pdf":{"id":"1A9x69-1QHsOV4Aj8e2bUbMHuPmQgCKDd","sha256":"455c47a43761d8d6d04b0b2d565ee65d1b01d829ac4662f0bc2f0a1c8f6076a0","bytes":3079420}},
 "MOG.A":{"pdf":{"id":"19bFDzPjK7027gSFIuxLB-SEHTYeiPkqL","sha256":"eef2c41015d862a35e5f69239c05f2ba4053fd864db6019848538aad7585288e","bytes":5409}},
 "MP":{"pdf":{"id":"1T3ppAB64iAbHcZnI7gXC8EH70ttJQ-JI","sha256":"e1efaf52b8ae38f696e10f3ea75fc9f4b425dfac53cd54e323f8676e25994360","bytes":5726}},
 "MSFT":{"xlsx":{"id":"1MuNUa2Hn8_Fc4JhhrMES59oAvkmeAJAQ","sha256":"44516c1f050b3a5c3f56e3ea72ae04bf38851426e1d85c2bc5aed3a00356e58c","bytes":193852},"pdf":{"id":"1chBIakTeYVlayJqPN8nDCVimkgM9JMxE","sha256":"bced5f336d68a4e26b8c09fe33c7219dabd9e7ba5b34dfcb616201101732393f","bytes":2491159}},
 "NAUT":{"xlsx":{"id":"1pCP73Jp7qKKTQTVHKzvqTpgV86wVNZNZ","sha256":"dc2c0302998aa974580292c0affb308b4beb2e78afac766073f2686e33f5c135","bytes":181635},"pdf":{"id":"1ZjnuKeHtUstkzg-j3Kk_UUUo1ePwsplf","sha256":"f0da5a1f415e490476c5506a27ce2c2f2fd7b8f8db0cc7c9ffcf576340011bb5","bytes":2507452}},
 "NET":{"pdf":{"id":"1R_OD4F5FWRoEmVx8xlmbSHQz1tsv9iDK","sha256":"e2e586e2102e7a2f5f1e8b8ab1ef79cb5f5cd0580ab48829fb84cadfabb8bf32","bytes":25845}},
 "NFLX":{"pdf":{"id":"1Hv8K8kqw5SbpTbNd9lXmM2uZO5cRdGmE","sha256":"68167fb4a45c9cd2e8ed8324e9bc951b6bb47caa2b253b20f11fdc63a5d4a311","bytes":22215}},
 "NOVT":{"pdf":{"id":"12RsrviA3twnTGiLPL7UjRKc88XMjzIjW","sha256":"3ba7bdb13a8627e874abc1102d3fc2a0b2381b14c8bd34c3b54e5f45efee9573","bytes":20608}},
 "NVDA":{"pdf":{"id":"14fLlPoalHOj33erBtVWn4vvj_EBP3knA","sha256":"b3d17e804d71fe17aca58d87575c6acfea8309cdaced53f36302af6296172c66","bytes":101604}},
 "NVEC":{"pdf":{"id":"1S4nfHcvzjJsaSODSrZ9fMbOO84YvAgsi","sha256":"5011088c7c7242c8c78998694a9228eed1fdd56765a371a8a38c93245adbbd42","bytes":20517}},
 "PLTR":{"xlsx":{"id":"1fH-Wdqx_6QFwRQhmYnXyLvkKTgS7n5oc","sha256":"4fbb555d63cb478b4e8c909c954e0f7eb0e03711643d987d47dd19bf757716cb","bytes":191642},"pdf":{"id":"15C403C8l677CbyVV8mj2gZsyP3H5uEfv","sha256":"d8d00e3f8fb049d2b014dbad48b94fbfa3c4dff778ffd605dce0e3a85f04fdb9","bytes":2822697}},
 "SYM":{"xlsx":{"id":"1wEWCTETt3gN0S_5bt2aXIsKYz071ptHr","sha256":"9751b1d24e194201d91912e47ad65b0a1d6a24c7ec96d5b092aa75d9f271b37b","bytes":185855},"pdf":{"id":"1JzqmsKeT7PT32PJg6BbnSBoOqEYL4-SE","sha256":"c1e481810c06a05b0403f287277f14c65b3c3341a48867d488b7163c37ffafc8","bytes":2059361}},
 "VIST":{"pdf":{"id":"1l_ChPiSdsBbbicgpqU9Jeyz92VcdpE4O","sha256":"43c0652bedb810249fcd2d3e5ae18ced20ffdc4edf36009db7ef0af1046d15eb","bytes":10597}},
 "VST":{"pdf":{"id":"1eeDceRIc4embL44pqQ0x2vwe7kOALEoD","sha256":"e1ef64b8d650dee8b7ed72a63129ac68caf465d588f5942886ab7ac756a4ec52","bytes":8631}},
 "XE":{"pdf":{"id":"133-TJXOmvy70x1TwgOVv4ItwbUpXoo42","sha256":"fa62bb40870a9478ce3ccffe99545dd13bd40e214fe7b85bdaa67a9d5fad9115","bytes":5804}},
 "ZEG.L":{"pdf":{"id":"1XN4T3PuXXM0feEMIlhQfPZxTAQo85uEM","sha256":"823e75a5c581dbb1856946bb36c0a7ab11b9219562c6237fab5ca2601568f8e7","bytes":6322}}
});
export const THESIS_IMPACT = Object.freeze({
 "1.1":["Descripción breve de la empresa","Lectura","Negocio","Explica quién paga, qué compra y por qué vuelve. Delimita el negocio que se proyecta."],
 "1.2":["Principales magnitudes financieras","Control","Punto de partida","Contrasta periodo, moneda y perímetro de ventas, deuda y beneficio antes de proyectar."],
 "1.3":["Precio, valoración y rentabilidad esperada","Lectura","Retorno","Recoge el precio por acción del modelo y lo compara con la referencia fechada."],
 "1.4":["Conclusión preliminar","Decisión","Postura inicial","Resume qué tendría que ocurrir para invertir. Se contrasta de nuevo al final."],
 "2.1":["Diagrama Sankey del modelo de negocio","Control","Flujo del negocio","Sigue cliente, proveedor y cobro hasta la venta reconocida. Evita sumar dos veces el mismo ingreso."],
 "2.2":["Historia y evolución de la compañía","Supuesto","Ciclo","Separa adquisiciones y cambios de perímetro para estimar un crecimiento repetible."],
 "2.3":["Productos y servicios","Supuesto","Volumen y precio","Proyecta unidades por producto y precio neto de descuentos y devoluciones."],
 "2.4":["Segmentos de actividad y distribución geográfica","Supuesto","Mezcla","Pondera márgenes y crecimiento por el peso de cada área y su moneda."],
 "2.5":["Business Model Canvas","Control","Coherencia","Contrasta que los recursos y costes permitan atender a los clientes proyectados."],
 "2.6":["Canvas — Alianzas y socios clave","Riesgo","Dependencia","Simula sustitución del socio y revisa coste, tiempo y volumen expuestos."],
 "2.7":["Canvas — Segmentos de clientes","Supuesto","Clientes","Distingue cohortes y concentración para estimar altas, bajas e ingresos por cliente."],
 "2.8":["Canvas — Propuesta de valor","Supuesto","Precio neto","Exige evidencia de disposición a pagar antes de elevar precio o retención."],
 "2.9":["Canvas — Canales","Supuesto","Distribución","Resta comisiones y coste de captación por canal al margen de contribución."],
 "2.10":["Canvas — Relaciones con los clientes","Supuesto","Recurrencia","Usa renovaciones y bajas observadas para limitar los ingresos recurrentes."],
 "2.11":["Canvas — Fuentes de ingresos","Cálculo","Ventas","Suma las líneas de ingreso después de eliminar operaciones internas."],
 "2.12":["Canvas — Recursos clave","Supuesto","Capital","Estima capacidad, activos y licencias que hay que renovar para sostener ventas."],
 "2.13":["Canvas — Actividades clave","Supuesto","Productividad","Traduce actividad en personal, producción y gasto necesario por unidad."],
 "2.14":["Canvas — Estructura de costes","Cálculo","Costes","Separa fijos y variables para calcular el margen a cada escala."],
 "2.15":["Misión, visión y valores","Control","Ejecución","Contrasta la misión con decisiones de inversión. El discurso por sí solo no genera una prima."],
 "3.1":["PESTEL — entorno político","Riesgo","Política","Acota ventas afectadas por permisos, contratación pública o aranceles."],
 "3.2":["PESTEL — entorno económico","Supuesto","Ciclo y tipos","Estresa demanda, inflación y refinanciación con hipótesis compatibles."],
 "3.3":["PESTEL — entorno sociocultural","Supuesto","Penetración","Contrasta adopción y frecuencia por población y cohorte."],
 "3.4":["PESTEL — entorno tecnológico","Riesgo","Obsolescencia","Acorta la vida útil o eleva inversión de reposición si cambia la tecnología."],
 "3.5":["PESTEL — entorno ecológico","Supuesto","Inversión obligatoria","Cuantifica costes ambientales y adaptación cuando existen obligaciones concretas."],
 "3.6":["PESTEL — entorno legal","Riesgo","Regulación","Modela el impacto de una restricción o litigio una vez, en flujo o en pasivo."],
 "3.7":["Tamaño de mercado: TAM, SAM y SOM","Control","Mercado alcanzable","Divide ventas proyectadas entre mercado accesible y comprueba la cuota exigida."],
 "3.8":["Evolución y perspectivas del sector","Supuesto","Crecimiento sectorial","Separa expansión del mercado de ganancia de cuota y normaliza el ciclo."],
 "3.9":["Porter — rivalidad entre competidores","Supuesto","Competencia","Comprueba cuánto descuento o promoción exige mantener el volumen."],
 "3.10":["Porter — poder de negociación de los clientes","Supuesto","Cliente","Ajusta precio y plazos de cobro ante concentración o presión negociadora."],
 "3.11":["Porter — amenaza de nuevos competidores","Supuesto","Duración","Reduce los años de rentabilidad extraordinaria si la entrada es barata."],
 "3.12":["Porter — amenaza de productos sustitutivos","Riesgo","Sustitución","Evalúa pérdida de unidades y precio frente a una alternativa viable."],
 "3.13":["Porter — poder de negociación de los proveedores","Supuesto","Compras","Traslada costes de insumos y días de pago al margen y al circulante."],
 "3.14":["Análisis individualizado de competidores","Control","Comparables","Iguala contabilidad, geografía y crecimiento antes de contrastar márgenes o múltiplos."],
 "3.15":["Cuotas de mercado y posicionamiento competitivo","Control","Cuota","Contrasta la cuota implícita con capacidad e historial de los rivales."],
 "4.1":["Capacidades comerciales","Supuesto","Captación","Relaciona gasto comercial con altas netas y tiempo de recuperación."],
 "4.2":["Capacidades técnicas y productivas","Control","Capacidad","Compara demanda con capacidad instalada y plazo de ampliación."],
 "4.3":["Capacidad de innovación e I+D","Supuesto","Innovación","Vincula inversión en desarrollo a hitos, probabilidad y ventas incrementales."],
 "4.4":["Recursos humanos y organizativos","Supuesto","Personal","Presupuesta salarios y remuneración en acciones sin duplicar la dilución."],
 "4.5":["Ventajas competitivas (MOAT)","Supuesto","Ventaja duradera","Retención, costes de cambio y retorno incremental determinan cuánto dura la ventaja."],
 "4.6":["Escalabilidad y poder de fijación de precios","Supuesto","Margen operativo","Compara el beneficio incremental con las ventas adicionales y la reacción a subidas de precio."],
 "4.7":["Análisis VRIO","Control","Persistencia","Comprueba que los recursos difíciles de imitar están organizados para generar caja."],
 "5.1":["Diagrama Sankey de la cuenta de resultados","Control","Conciliación","Reconcilia ventas, costes y beneficio con la cuenta publicada antes de normalizar."],
 "5.2":["Evolución histórica de ingresos y beneficios","Supuesto","Año de partida","Elimina picos de ciclo y separa ajustes extraordinarios realmente no recurrentes."],
 "5.3":["Estructura de costes y márgenes","Cálculo","EBIT","Aplica el margen operativo a ventas y comprueba los gastos que lo explican."],
 "5.4":["Generación de flujo de caja libre","Cálculo","Caja","Concilia caja operativa menos inversión total, flujo de mantenimiento y flujo económico."],
 "5.5":["Balance y endeudamiento","Cálculo","Deuda neta","Resta deuda y obligaciones y añade solo caja disponible para el accionista."],
 "5.6":["ROIC y tasa de reinversión","Cálculo","Reinversión","Contrasta crecimiento con retorno incremental y el capital adicional que requiere."],
 "5.7":["Capital circulante","Cálculo","Circulante","Resta el aumento de inventario y cobros pendientes netos de financiación operativa."],
 "5.8":["Dilución y evolución del beneficio por acción","Cálculo","Acciones","Incluye emisiones, conversión y recompras financiadas. Divide por las acciones de salida."],
 "5.9":["Banderas rojas contables","Riesgo","Calidad contable","Investiga ajustes repetidos, deterioros y brechas entre beneficios y caja antes de aceptar el caso."],
 "6.1":["Análisis individual de los principales directivos","Control","Responsabilidad","Relaciona cada decisión clave con el historial verificable del responsable."],
 "6.2":["Comparación de equipos directivos con competidores","Control","Gestión relativa","Compara retornos y gasto por unidad con rivales en el mismo ciclo."],
 "6.3":["Trayectoria profesional y reputación","Riesgo","Credibilidad","Reduce el peso de objetivos sin respaldo y documenta incidentes de gobierno."],
 "6.4":["Remuneración e incentivos","Supuesto","Incentivos","Incluye el coste del plan retributivo y contrasta sus metas con creación de valor por acción."],
 "6.5":["Skin in the game y estructura accionarial","Riesgo","Gobierno","Evalúa control, vinculadas y derechos minoritarios antes de aceptar una posición."],
 "6.6":["Cumplimiento histórico de objetivos y guidance","Control","Fiabilidad","Distingue precisión anual, sesgo y planes plurianuales. Cada conclusión modifica o mantiene una hipótesis explícita de 9.1. Contrasta el precio con y sin esa información y explica el efecto en cada magnitud."],
 "6.7":["Política de asignación de capital","Cálculo","Destino de caja","Asigna efectivo a inversión, adquisiciones, dividendos, deuda o recompras una sola vez."],
 "7.1":["Debilidades","Riesgo","Fragilidad","Asocia cada debilidad a un coste o una menor productividad en el escenario adverso."],
 "7.2":["Amenazas","Riesgo","Choques","Delimita intensidad y duración de un evento externo y el efectivo necesario para resistirlo."],
 "7.3":["Fortalezas","Supuesto","Fortalezas","Mantén ventajas solo mientras se observen en margen, retención o rentabilidad del capital."],
 "7.4":["Oportunidades","Supuesto","Expansión","Exige demanda, plazo y coste de entrada antes de añadir ventas."],
 "7.5":["Matriz DAFO","Control","Síntesis","Agrupa riesgos correlacionados para evitar descontar dos veces el mismo problema."],
 "7.6":["Matriz CAME — corregir, afrontar, mantener y explotar","Decisión","Respuesta","Estima plazo, desembolso y efecto de cada medida correctora."],
 "7.7":["Estrategia empresarial y objetivos","Supuesto","Estrategia","Convierte objetivos en unidades, precios, capacidad y necesidades financieras."],
 "7.8":["Evaluación crítica de la estrategia de la dirección","Control","Factibilidad","Descarta planes incompatibles con balance, capacidad o historial de ejecución."],
 "8.1":["Motores de crecimiento","Cálculo","Crecimiento","Descompone ventas en clientes, frecuencia y precio para proyectar cada año."],
 "8.2":["Crecimiento orgánico e inorgánico","Control","Perímetro","Separa compras de crecimiento orgánico e incorpora contraprestación, deuda y acciones."],
 "8.3":["Nuevas oportunidades de negocio","Supuesto","Nuevas líneas","Incluye lanzamientos con inversión inicial y curva de adopción explícitas."],
 "8.4":["Opcionalidades futuras","Riesgo","Opciones","Deja hitos sin validar en un escenario condicionado y evita sumarlos al central."],
 "8.5":["Catalizadores e indicadores de seguimiento","Decisión","Seguimiento","Fija indicador, fecha y umbral que obligan a revisar una hipótesis."],
 "9.1":["Hipótesis de partida","Supuesto","Entradas","Fija fecha, unidades, ejercicio inicial y supuestos por escenario."],
 "9.2":["Proyecciones financieras a cinco años","Cálculo","Proyección","Encadena ventas, resultados, impuestos, caja y acciones durante el periodo explícito."],
 "9.3":["Necesidades de inversión y financiación","Cálculo","Financiación","Cubre déficits, respeta caja mínima y refleja el coste del capital captado."],
 "9.4":["Análisis histórico de múltiplos","Decisión","Múltiplo","Selecciona desde los cierres posteriores y la economía terminal sin leer el objetivo anterior. Si falta evidencia de duración, reconstruye la caja sostenible. Calcula la persistencia implícita al final y refuta la decisión en G04."],
 "9.5":["Valoración por múltiplos","Cálculo","Valor del negocio","Multiplica el flujo sostenible por un múltiplo compatible, o usa beneficio por acción con PER."],
 "9.6":["Descuento de flujos de caja (DCF)","Cálculo","Valor descontado","Descuenta flujos y residual a la misma fecha. Contrasta reinversión, crecimiento y coste del capital."],
 "9.7":["Escenarios Bear, Base y Bull","Control","Escenarios","Compara los tres escenarios financiados y despeja las condiciones que exige cumplir el plan comunicado."],
 "9.8":["Precios objetivos y CAGR","Cálculo","Precio y CAGR","Pasa del valor del negocio al accionista y anualiza respecto al precio observado."],
 "9.9":["Margen de seguridad y precios de entrada","Cálculo","Entrada","Trae el precio de salida al presente con la rentabilidad exigida. Separa el descuento adicional."],
 "9.10":["Análisis de sensibilidad","Control","Sensibilidad","Cambia una variable cada vez y combina tensiones para localizar el punto de ruptura. Evalúa por separado qué permitiría superar el caso alcista y qué lo impediría."],
 "9.11":["Alfa histórico y rentabilidad relativa","Control","Referencia relativa","Compara con el índice en igual plazo y moneda. La rentabilidad pasada no se suma al objetivo."],
 "9.12":["Fuentes de alfa potencial","Decisión","Expectativas","Identifica qué presupone el precio y qué evidencia justificaría una visión diferente."],
 "10.1":["Datos de partida y fuentes","Control","Origen","Vincula cada dato con documento, fecha, unidad y localizador verificable."],
 "10.2":["Fórmulas utilizadas","Control","Fórmulas","Documenta signos y denominadores. Usa flujos y tasas coherentes con el titular del valor."],
 "10.3":["Justificación de hipótesis","Control","Hipótesis","Distingue datos publicados, estimaciones y decisiones de valoración con intervalos defendibles."],
 "10.4":["Desarrollo reproducible de los cálculos","Control","Reproducción","Recalcula por separado precio, CAGR y entradas. Detén la entrega si la diferencia excede el redondeo."],
 "11.1":["Riesgos estructurales y coyunturales","Riesgo","Exposición","Distingue daño estructural de tensión temporal para revisar duración o nivel de los flujos."],
 "11.2":["Tesis bajista y argumentos contrarios","Riesgo","Caso adverso","Construye la mejor objeción al caso central y comprueba solvencia y pérdidas."],
 "11.3":["Indicadores de alerta","Decisión","Alertas","Relaciona un umbral observado con la revisión de la celda o hipótesis afectada."],
 "11.4":["Condiciones de invalidación","Decisión","Invalidación","Especifica qué hecho obliga a abandonar la tesis aunque el precio parezca atractivo."],
 "12.1":["Informes oficiales","Control","Estados oficiales","Prioriza cuentas depositadas y notas para cifras históricas, obligaciones y acciones."],
 "12.2":["Conferencias de resultados","Control","Declaraciones","Contrasta comentarios de dirección con resultados y fechas de cumplimiento."],
 "12.3":["Presentaciones a inversores","Control","Ajustes","Reconcilia métricas ajustadas con las contables antes de usarlas."],
 "12.4":["Fuentes sectoriales","Control","Mercado","Contrasta unidades, precios y cuotas con fuentes independientes."],
 "12.5":["Calendario de próximos acontecimientos","Decisión","Calendario","Programa la próxima comprobación del supuesto más sensible."],
 "13.1":["Evaluación de la calidad del negocio","Decisión","Calidad","Exige caja repetible, balance resistente y reinversión rentable para considerar una posición pilar."],
 "13.2":["Evaluación de la oportunidad bursátil","Decisión","Precio","Compara retorno exigido, escenario desfavorable y alternativas por separado de la calidad."],
 "13.3":["Conclusión definitiva","Decisión","Actuación","Documenta decisión, condiciones de entrada y motivo para revisar o descartar."],
 "13.4":["Historial de actualizaciones","Control","Historial","Conserva la versión previa y atribuye cada cambio de valor a datos, hipótesis o precio de referencia."]
});

export function renderThesisDownloads(ticker) {
 const files=THESIS_DOWNLOADS[ticker];
 if(!files?.pdf)return "";
 const link=(key,label)=>'<a class="thesis-report-pdf" data-private-file="'+key+'" href="https://drive.google.com/file/d/'+encodeURIComponent(files[key].id)+'/view" target="_blank" rel="noopener noreferrer" title="Drive · Acceso exclusivo de la cuenta propietaria">'+label+' ↗</a>';
 return link("pdf","PDF privado")+(files.sheets?nativeValuationLink(files.sheets):files.xlsx?link("xlsx","Excel de valoración privado"):"")+
   '<a class="thesis-report-back" href="./index.html?view=theses&amp;panel=method#valoracion">Cómo se calcula</a>';
}

export function renderValuationReadout(model) {
 const num=(n,d=2)=>n.toLocaleString("es-ES",{minimumFractionDigits:d,maximumFractionDigits:d});
 return [["Flujo normalizado",num(model.flow)+" MUSD"],["Valor del negocio",num(model.enterprise)+" MUSD"],
         ["Salida en 2031",num(model.exit)+" USD"],["CAGR a 5 años · K39",num(model.cagr5)+" %"],["CAGR por fechas",num(model.cagr)+" %"],["Entrada por fechas",num(model.entry)+" USD"]]
  .map(([label,value])=>'<div><dt>'+label+'</dt><dd>'+value+'</dd></div>').join("");
}

function valuationMath(){
 const rows=[
  ["Ventas","V_t=V_{t-1}(1+g_t)","El crecimiento anual se justifica con clientes, unidades, precio y mezcla. El crecimiento adquirido exige registrar lo que costó comprarlo."],
  ["Beneficio operativo","EBIT_t=V_t\\,m_t","El margen operativo incorpora costes de servir al cliente, captación y estructura. Se comprueba frente a la historia y los rivales."],
  ["Caja observada","FCF_{\\rm caja}=CFO-CapEx","Se resta al flujo de operaciones toda la inversión pagada. La variación de circulante que ya contiene el CFO no se vuelve a restar."],
  ["Flujo normalizado","F_N=EBITDA-I-T-K_m-\\Delta WC+A","En la variante tras financiación, I es el gasto financiero neto, T el impuesto coherente, Kₘ la inversión de mantenimiento y A los ajustes con signo. Para valorar el negocio antes de deuda se eliminan intereses y se recalcula el impuesto operativo."],
  ["Flujo económico","FCFF=NOPAT+D\\&A-CapEx-\\Delta WC+A","Se incluye la inversión de crecimiento. En HIMS se resta también la compensación en acciones capitalizada. Al cambiar la definición del flujo hay que revisar el múltiplo y la deuda."],
  ["Retorno del capital","ROIC=\\frac{NOPAT}{IC_{\\rm medio}}","El retorno sobre el capital invertido medio describe el negocio actual. Para financiar el crecimiento importa el rendimiento de las nuevas inversiones."],
  ["Reinversión estable","b=\\frac{g}{RONIC}","Para sostener el crecimiento g a un retorno incremental RONIC positivo se necesita reinvertir una fracción b del beneficio operativo después de impuestos."],
  ["Salida por múltiplo","EV_T=F_{N,T}\\,M_T","Contrastar el múltiplo con historia comparable, dispersión, pares, madurez y conversión a caja. Los flujos negativos no proporcionan un múltiplo de caja positivo útil."],
  ["Descuento de flujos","EV_T=\\sum_{j=1}^{n}\\frac{FCFF_{T+j}}{(1+w)^j}+\\frac{TV_{T+n}}{(1+w)^n}","Se descuentan los flujos posteriores a la fecha T y el valor residual. Un DCF a fecha de salida no es valor presente de hoy."],
  ["Valor residual","TV_{T+n}=\\frac{FCFF_{T+n+1}}{w-g}","El coste medio del capital w debe superar el crecimiento estable. Se comprueba que la reinversión y los márgenes sean sostenibles."],
  ["Precio por acción","P_T=\\frac{EV_T-D_N+O}{N_T}","La deuda neta D neta excluye la caja de reserva del efectivo disponible. O recoge los demás activos y derechos con su signo. N son los títulos de salida después de diluir."],
  ["Rentabilidad anual","r=\\left(\\frac{P_T}{P_0}\\right)^{1/t}-1","Se utiliza el precio de referencia P₀ y el plazo en años t. Esta tasa mide la variación del precio sin dividendos."],
  ["Precio de entrada","P_{\\rm entrada}=\\frac{P_T}{(1+r_{\\rm exigido})^t}","El descuento adicional por incertidumbre se aplica después. El umbral al 15 % no es el precio objetivo ni la cotización actual."]
 ];
 return '<details class="valuation-detail"><summary>Ver las fórmulas y cuándo se aplica cada una</summary><dl class="valuation-math">'+
  rows.map(([title,tex,meaning])=>'<div><dt>'+h(title)+'</dt><dd><div class="thesis-math-scroll" tabindex="0">'+renderThesisLatex(tex,true)+'</div><p>'+h(meaning)+'</p></dd></div>').join("")+'</dl></details>';
}


function valuationGuide(){
 return '<section id="valoracion" class="midas-method-section valuation-guide" aria-labelledby="valuation-title">'+
  '<div class="midas-method-intro"><h2 id="valuation-title">De las fuentes al precio por acción</h2></div>'+
  renderThesisAlgorithm(THESIS_IMPACT,THESIS_FRAMEWORK.sections)+
  '<div class="valuation-bridge"><div><h3>De las ventas al efectivo</h3><p>El volumen y el precio neto determinan las ventas. El margen operativo convierte esas ventas en EBIT. Tras el impuesto operativo se obtiene el NOPAT. Se añaden las amortizaciones y se resta la inversión necesaria y el aumento del circulante.</p>'+
  '<p>Se compara el flujo de mantenimiento con el flujo tras toda la inversión y con la caja operativa menos el gasto de capital. Si crecen las ventas pero el cliente tarda más en pagar, puede quedar menos efectivo. La remuneración en acciones se recoge una sola vez.</p></div>'+
  '<div><h3>Del efectivo a la acción</h3><p>Se aplica al flujo sostenible un múltiplo comparable. El descuento de flujos sirve de contraste, o de método principal si la excepción está justificada. La misma financiación, inversión o dilución no puede descontarse dos veces.</p>'+
  '<p>Al valor del negocio se añade la caja disponible y se restan deuda y otros derechos. El saldo se divide entre las acciones de salida. El precio futuro y los años transcurridos permiten calcular la rentabilidad anual y la entrada máxima para cada retorno exigido.</p></div></div>'+
  valuationMath()+
  '<section class="valuation-example" aria-labelledby="example-title"><span class="kicker">HIMS · CASO CENTRAL</span><h3 id="example-title">Sensibilidad del caso central</h3>'+
  '<p>El control varía el flujo del escenario central y conserva el múltiplo elegido en 9.4 salvo que se indique otro. Cada tramo de opciones se vuelve a evaluar al precio resultante.</p>'+
  '<div class="valuation-controls"><label>Variación del flujo<select id="val-flow"><option value="-20">−20 %</option><option value="-10">−10 %</option><option value="0" selected>Sin cambio</option><option value="10">+10 %</option><option value="20">+20 %</option></select></label>'+
  '<label>Múltiplo de salida<select id="val-multiple"><option value="8">8 ×</option><option value="'+series94.HIMS.model.multiple+'" selected>'+fmt(series94.HIMS.model.multiple,4)+' ×</option><option value="12">12 ×</option></select></label>'+
  '<label>Rentabilidad exigida<select id="val-rate"><option value="10">10 %</option><option value="12">12 %</option><option value="15" selected>15 %</option><option value="20">20 %</option></select></label></div>'+
  '<dl id="val-results" aria-live="polite">'+renderValuationReadout(valuationExample())+'</dl>'+
  '<p class="valuation-note">La referencia histórica es 14,87 USD del 04/12/2026. La salida corresponde al 31/12/2031. La columna K de 4.Valoracion usa cinco años exactos. El retorno y la entrada por fechas usan los 1.853 días entre los dos cierres divididos entre 365,25. El precio final es el mismo en ambos cálculos de rentabilidad. Se mantienen los derechos y la financiación del caso central. Cambiar la rentabilidad exigida modifica solo la entrada. Esta prueba no actualiza la tesis. <a href="./reports/HIMS/index.html#sub-9-5">Leer el cálculo completo de HIMS</a></p></section>'+
  '<details class="valuation-detail"><summary>Cómo se decide si una empresa puede ser pilar</summary><p>Hay que demostrar ingresos resistentes, caja recurrente después de reinvertir, retornos sostenibles sobre el capital adicional, un balance que permita superar el caso adverso y una dirección que asigne bien el capital. Se registra qué dato invalidaría esa clasificación. Después se comprueba si el precio ofrece suficiente rentabilidad para el riesgo asumido.</p></details>'+
  '<details class="valuation-detail" id="excel-valoracion"><summary>Cómo leer la valoración privada en Google Sheets</summary>'+
  '<p>Abre <strong>4.Valoracion</strong>. El bloque Valoración oficial MIDAS muestra en C2 y E2 la referencia y su fecha. B4 a I7 recogen salida, múltiplo, dos rentabilidades, entrada al 15 %, viabilidad, emisión y títulos por escenario. Debajo se calcula el contraste. En la columna F se lee el objetivo y en K la tasa de crecimiento anual compuesto del precio, sin dividendos. Cada fila usa su propio objetivo a cinco años.</p>'+
  '<div class="thesis-math-scroll" tabindex="0">'+renderThesisLatex('\\mathrm{CAGR}_{5}=\\left(\\frac{P_{5}}{P_{0}}\\right)^{1/5}-1',true)+'</div>'+
  '<p><strong>F32 y K32.</strong> El método EV/FCF aplica el múltiplo de B25 al flujo de salida, resta deuda neta y divide entre acciones. Una celda vacía puede indicar que el método no es aplicable. K36 promedia las tasas disponibles de K31 a K35. Anualizar el promedio de precios de F36 puede dar otra cifra.</p>'+
  '<p><strong>F39 y K39.</strong> La tesis conserva su cálculo separado. F39 toma el valor de <strong>7.TIKR_IS, celda E67</strong>. Allí se concilian flujo, deuda, derechos y acciones según el método de la empresa. La pestaña 1.IS contiene la cuenta de resultados. La fila 39 queda fuera del promedio.</p>'+
  '<p>En HIMS, 9.4 Operaciones lleva de los rangos y clientes al margen, las emisiones, la transición y el valor. La columna C recoge el central desde la fila 78. Los objetivos de ventas y EBITDA ajustado están en B85 y C85. Compara los costes de B1406 y B1407 y el efecto de B1411. B1421 permite ensayar un ahorro o un sobrecoste. B1424 a B1426 aíslan el volumen y comprueban el coste total. C1094 calcula el múltiplo, C1110 el precio y C1131 el CAGR por fechas. E67 usa el múltiplo de E30, el efectivo de las opciones y las acciones adicionales. Editar B25 cambia solo el contraste. Las filas 74 a 92 lo concilian con el valor oficial y las filas 101 a 116 aíslan los cambios de 6.6 a 9.1. Para entender una diferencia, compara primero el precio de referencia, el objetivo y los años. Después revisa caja, financiación y dilución. La rentabilidad por fechas del informe conserva su propio plazo.</p>'+
  '<p>Los enlaces privados se abren en Drive con la cuenta propietaria. Las nuevas valoraciones nacen de la maestra nativa. Cada una se recalcula y se comprueba en Google Sheets. Las ediciones históricas conservan su entrega original. Las fichas de seguimiento sin tesis completa disponen únicamente de su PDF.</p></details>'+
  '</section>';
}
export function updateValuationSearch(root){
 const clean=s=>s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
 const query=clean(root.querySelector("#valuation-query").value.trim());
 const type=root.querySelector("#valuation-type").value;
 let count=0;
 for(const chapter of root.querySelectorAll("[data-framework-section]")){
  let matches=0;
  for(const item of chapter.querySelectorAll("[data-framework-subsection]")){
   const show=(!type||item.dataset.impactType===type)&&clean(item.textContent+" "+chapter.querySelector("h3").textContent).includes(query);
   item.hidden=!show;
   if(show)matches++;
  }
  chapter.hidden=!matches;
  count+=matches;
 }
 root.querySelector("#valuation-count").textContent=count+" de "+Object.keys(THESIS_IMPACT).length+" epígrafes";
}
function mapControls(){
 return '<div class="valuation-controls valuation-search"><label>Buscar por epígrafe o variable<input type="search" id="valuation-query" placeholder="Ej. circulante, retención o 9.5"></label>'+
  '<label>Función en la tesis<select id="valuation-type"><option value="">Todas</option>'+[...new Set(Object.values(THESIS_IMPACT).map(r=>r[1]))].map(t=>'<option>'+h(t)+'</option>').join("")+'</select></label>'+
  '<span role="status" id="valuation-count">'+Object.keys(THESIS_IMPACT).length+' de '+Object.keys(THESIS_IMPACT).length+' epígrafes</span></div>';
}


// Standalone sensitivity 9.10.1. Reuse the published financing engine instead of
// changing the four signed paths or applying a premium to any of their prices.
export function himsExtraordinary(){
 const {rows,ref}=series94.HIMS;
 const run=(policy,stress={})=>build943(rows,undefined,policy,stress);
 const original=run(scenarios943),[,base,bull,plan]=original.paths;
 const unit=original.facts.unit;
 const expansion=structuredClone(scenarios943);
 // Extend the initial pace until the plan horizon, retain the deceleration in 2031.
 for(const j of [2,3])expansion.volume[j][2]=scenarios943.volume[0][2];
 const efficiency=structuredClone(scenarios943);
 // Ticket follows the same annual path in every quantity-only intervention.
 efficiency.gross31[2]=1-unit/bull.arpu;
 const policy={...expansion,gross31:efficiency.gross31};
 const doc=run(policy),x=doc.paths[2];
 const noVolume=run(efficiency).paths[2],noSavings=run(expansion).paths[2];
 const fixed=rights94(x.flow*bull.multiple,x.net,x.shares,x.optionSchedule).price;
 // Strip out both the extra return on reinvestment and the growth carry from
 // using average subscribers in 2031. Preserve the same rights at each exit.
 function capReturn(ronIC,startGrowth){
  if(!(ronIC>x.g&&x.rate>x.g))throw Error("Continuidad incompatible con la reinversión");
  let core=x.core,value=0;
  for(let k=1;k<=7;k++){
   const growth=x.g+(startGrowth-x.g)*(1-k/7);
   core*=1+growth;
   value+=core*(1-growth/ronIC)/(1+x.rate)**k;
  }
  value+=core*(1+x.g)*(1-x.g/ronIC)/((x.rate-x.g)*(1+x.rate)**7);
  return rights94(value,x.net,x.shares,x.optionSchedule).price;
 }
 const capped=capReturn(bull.roic,x.yoy),steady=capReturn(bull.roic,bull.yoy);
 const need=doc.months.find(m=>m.issue[2]>0);
 const months=doc.months.map(m=>({date:m.dt,cash:m.cash[2],pay:m.pay,flow:m.monthly[2],issue:m.issue[2],end:m.end[2],shares:m.shares[2]}));
 const years=(Date.UTC(2031,11,31)-Date.UTC(2026,11,4))/(86400000*365.25);
 const eligible=p=>p.feasible&&p.flow>0&&p.titles>0&&p.rate>p.g&&p.roic>p.g&&p.controls>0;
 if(![x,bull,noVolume,noSavings].every(eligible)||!need||x.price<=bull.price||Math.abs(x.cagr-((x.price/ref)**(1/years)-1))>1e-10||
    Math.abs(x.arpu*(1-x.gross)-unit)>1e-8||x.annual.some(a=>a.sales<=0||a.gross<=0||a.gross>=1)||
    months.some(m=>Math.min(m.end,m.cash+m.issue*.97)<200-1e-7))
  throw Error("Revisar financiación, costes, fechas o derechos de HIMS 9.10.1");
 // The additional cost of services is a gross ceiling test. It is not a forecast of the remaining obligation.
 const test=(label,p)=>({label,price:eligible(p)?p.price:null,raised:p.grossRaised,shares:p.titles});
 const capacity=structuredClone(policy);
 capacity.cap31[2]=capacity.cap27[2];capacity.wc[2]=scenarios943.wc[1];
 const shocks=[test("Sin mejora de captación",noVolume),test("Sin mejora de coste",noSavings),test("Sin ambas mejoras",bull),
  test("CapEx del 6 % y circulante del 8 % del aumento de ventas",run(capacity).paths[2]),
  ...[["Sin refinanciación en 2030",{roll:0}],["Servicios de Eucalyptus · 131,3 MUSD adicionales",{service:131.3}],
    ["Bonificaciones pendientes · 345,3 MUSD inmovilizados",{collection:345.3}],["Tasa de descuento del 12 %",{rate:.12}],
    ["Sin refinanciación, cobro retenido y colocación un 25 % más barata",{roll:0,collection:345.3,issue:.75}]]
   .map(([label,opts])=>test(label,run(policy,opts).paths[2]))];
 // Replay the full date sequence with the equity window closed. Stop at
 // the first breach, even if a later year would restore liquidity.
 let foregone=0,breach=null;
 for(const m of months){
  const cash=Math.min(m.cash,m.cash+m.flow)-foregone;
  if(cash<200-1e-7){breach={date:m.date,cash,shortfall:200-cash,price:null,cagr:null};break}
  foregone+=m.issue*.97;
 }
 if(!breach||need.dt!==breach.date||Math.abs(need.issue[2]*.97-breach.shortfall)>1e-6)
  throw Error("Falta conciliar el primer déficit sin ampliación");
 return {x,bull,base,plan,ref,years,unit,policy,months,capped,steady,breach,first:need.dt,shortfall:breach.shortfall,
         noVolume,noSavings,fixed,shocks,exactFive:(x.price/ref)**.2-1};
}
// Hold monthly cost constant when the ticket disappoints. Separately test
// what happens if acquisition spending cannot shrink with the customer base.
export function himsCommercialStress({x,bull,unit,policy}){
 const ticket=structuredClone(policy),marketing=structuredClone(policy);
 for(const row of ticket.ticket.slice(2))row[2]-=.02;
 ticket.gross31[2]=1-unit/ticket.ticket.reduce((revenue,row)=>revenue*(1+row[2]),x.q4Arpu);
 marketing.volume=scenarios943.volume;
 marketing.marketing31[2]=x.marketing*x.sales/bull.sales;
 const run=p=>{
  const result=build943(series94.HIMS.rows,undefined,p,{commercial:true}).paths[2];
  return result.feasible&&result.controls>0?result:null;
 };
 return {ticket:run(ticket),marketing:run(marketing)};
}
// The method page and the printable supplement use the same unrounded paths.
export function renderHimsExtraordinary(inReport=false){
 const result=himsExtraordinary(),commercial=himsCommercialStress(result);
 const {x,bull,plan,ref,unit,years,breach,fixed,steady,capped,shocks,exactFive}=result;
 const n=(v,d=2)=>Number(v).toLocaleString("es-ES",{useGrouping:"always",minimumFractionDigits:d,maximumFractionDigits:d});
 const rate=v=>n(v*100)+" %",usd=v=>n(v)+" USD",mm=v=>n(v)+" MUSD";
 const p=t=>'<p>'+t+'</p>',head=t=>inReport?'<h5>'+t+'</h5>':'<h4>'+t+'</h4>';
 const grid=(title,fields,rows)=>'<div class="xe-scroll" role="region" aria-label="'+h(title)+'" tabindex="0"><table><caption>'+h(title)+'</caption><thead><tr>'+fields.map(t=>'<th scope="col">'+h(t)+'</th>').join("")+'</tr></thead><tbody>'+
  rows.map(row=>'<tr><th scope="row">'+h(row[0])+'</th>'+row.slice(1).map(v=>'<td>'+h(v)+'</td>').join("")+'</tr>').join("")+'</tbody></table></div>';
 const [,,q29,q30]=x.annual,prev30=bull.annual[3],new30=q30.end-q29.end,bullAdds=prev30.end-bull.annual[2].end;
 const f=x.funds.at(-1),awards=x.funds.reduce((s,v)=>s+v.awards,0);
 const src=(url,title)=>'<a target="_blank" rel="noopener noreferrer" href="'+h(url)+'">'+title+'</a>';
 const report="./reports/HIMS/index.html";
 const scenario='<div class="xe-head"><span>HIMS · Sensibilidad adicional al 31/12/2031</span><strong>'+usd(x.price)+' por acción</strong><strong>'+rate(x.cagr)+' de CAGR</strong></div>';
 const opening=p('El resultado exige captar y retener más abonados que en el escenario alcista y reducir el coste por abonado. La referencia es de '+usd(ref)+' el 04/12/2026. A cierre de 2031 el precio supera en '+usd(x.price-bull.price)+' los '+usd(bull.price)+' del alcista. La diferencia se divide en '+usd(fixed-bull.price)+' por negocio y financiación al mismo múltiplo y '+usd(x.price-fixed)+' por el cambio del múltiplo.')+
  p('Es una sensibilidad sin probabilidad asignada. Se mantienen la valoración central, su precio de entrada y la decisión de la tesis. El caso supone emitir acciones por '+mm(x.grossRaised)+' y refinanciar '+mm(x.roll)+'.');
 const cases=grid('Comparación a la misma fecha',['Caso','Ventas 2031 · MUSD','EBIT / ventas','EV / FCF','USD por acción','CAGR'],
  [['Plan de dirección',plan],['Alcista',bull],['Éxito extraordinario',x]].map(([k,a])=>[k,n(a.sales),rate(a.margin),n(a.multiple)+'×',n(a.price),rate(a.cagr)]));
 const operating=head('Qué tendría que ocurrir')+
  p('El alcista aumenta abonados al cierre un 19 %, 19 %, 17 %, 15 % y 13 % de 2027 a 2031. Aquí el 19 % dura hasta 2030, año de las metas de la dirección, y en 2031 vuelve al 13 %. En el segundo trimestre de 2026 los abonados crecieron un 19 % interanual incluyendo Eucalyptus. En el tercero los abonados cayeron de 2,891 a 2,788 millones respecto a junio. Mantener el ritmo sin más adquisiciones exige mejorar captación y permanencia.')+
  p('En 2030 harían falta '+n(new30*1000,0)+' mil altas netas frente a '+n(bullAdds*1000,0)+' mil en el alcista. En 2024 fueron 692 mil y en 2025, 282 mil. El presupuesto de marketing de '+mm(q30.marketing*q30.sales)+' implica un gasto por alta neta de '+usd(q30.sales*q30.marketing/new30)+' frente a '+usd(678.844/.692)+' y '+usd(919.296/.282)+' respectivamente. Este indicador incluye gasto en la base existente y bajas. No mide el coste de adquirir un cliente.')+
  p('El ingreso mensual por abonado medio sigue la senda alcista, con aumentos del 2,5 %, 4,5 %, 4 %, 3,5 % y 3 %. En 2031 el coste de ventas por abonado equivalente vuelve al nivel nominal del tercer trimestre de 2026, 381,174 MUSD divididos entre tres meses y 2,8395 millones de abonados medios. Con '+usd(x.arpu)+' de ingreso y '+usd(unit)+' de coste, el margen bruto llega al '+rate(x.gross)+'. El alcista soporta '+usd(bull.arpu*(1-bull.gross))+' de coste. Se interpola el margen desde el 57,50 % en 2027 sin sumar otra prima por escala.')+
  p('La utilización de instalaciones propias, la integración internacional y mejores condiciones de compra podrían compensar la inflación. Había 238,925 MUSD de activos aún sin poner en servicio en septiembre. Eso no garantiza capacidad útil. Una mezcla más cara de medicamentos de marca o más gasto en captar clientes puede impedir la mejora. Ro y Noom también ofrecen acceso a tratamientos de Novo.')+
  p('Para 2030 el modelo obtiene '+mm(q30.sales)+' de ventas y '+mm(q30.adjusted)+' de EBITDA ajustado frente a los mínimos de 6.500 y 1.300 MUSD. Los abonados y el coste unitario son hipótesis de IDEA LAB.');
 const yearsTable=grid('Operación anual · millones de abonados y MUSD salvo el ingreso mensual',['Año','Cierre','Media','USD/mes','Ventas','Bruto','EBIT','FCFF'],
  x.annual.map(a=>[a.y,n(a.end,3),n(a.subs,3),n(a.arpu),n(a.sales),rate(a.gross),rate(a.margin),n(a.economic)]));
 const cash=head('Cómo se financia el crecimiento')+
  p('Las ventas se calculan multiplicando abonados medios, ingreso mensual y doce meses. El CapEx pasa del 6 % al 5 % de ventas. El circulante absorbe el 6,5 % del aumento anual de ventas. En 2031 se invierten '+mm(x.investment)+' en activos y '+mm(x.working)+' en circulante, '+mm(x.investment-bull.investment)+' y '+mm(x.working-bull.working)+' más que en el alcista.')+
  grid('Del EBIT a la caja de 2031 · MUSD',['Concepto','Alcista','Éxito extraordinario'],[
   ['Beneficio operativo',a=>a.ebit],['Impuesto operativo',a=>-a.tax],['Depreciación y amortización',a=>a.da],
   ['Mantenimiento',a=>-a.maintenance],['Aumento de circulante',a=>-a.working],['Retribución en acciones capitalizada',a=>-a.stock],
   ['FCF normalizado',a=>a.flow],['Expansión',a=>-a.expansion],['FCFF económico',a=>a.economic]
  ].map(([label,fn])=>[label,n(fn(bull)),n(fn(x))]))+
  p('Para financiar pagos, el calendario mensual suma al FCFF la parte de la retribución liquidada con títulos y resta los intereses. La dilución se refleja en las acciones. Sin ampliar capital, en junio de 2027 la caja disponible caería a '+mm(breach.cash)+' frente a los 200 MUSD de reserva. Faltarían '+mm(breach.shortfall)+' en ese momento. Sin financiación se suspende el precio.')+
  p('Se simulan '+mm(x.grossRaised)+' de capital bruto a 15 USD por acción con un 3 % de comisión y una refinanciación de '+mm(x.roll)+' en mayo de 2030 al 10 %. Se incluyen los pagos de Eucalyptus. Los '+n(234.398098,3)+' millones de acciones iniciales aumentan en '+n(x.dilution,3)+' por financiación, '+n(awards,3)+' por retribución y '+n(x.issued,3)+' por opciones y derechos. Resultan '+n(x.titles,3)+' millones de acciones.')+
  grid('Liquidez y derechos antes del ejercicio · MUSD y millones de títulos',['Periodo','Pagos','Caja tras interés²','Capital bruto','Caja final','Deuda','Acciones'],
   x.funds.map(a=>[a.year===2026?'4T 2026':a.year,n(a.pay),n(a.monthly),n(a.issue),n(a.end),n(a.debt),n(a.shares,3)]))+
  p('² Flujo anual antes de compromisos y financiación. Los compromisos se pagan al comienzo de cada mes y la caja operativa entra al final. El saldo inicial es de 712,221 MUSD y la refinanciación se ingresa neta de comisión.');
 const converted=f.debt-x.roll;
 const valuation=head('Del flujo al precio de salida')+
  p('El método 9.4.5 reduce el crecimiento desde el '+rate(x.yoy)+' de 2031 hasta el '+rate(x.g)+' en 2038, en siete pasos. El NOPAT operativo sin la amortización adquirida es de '+mm(x.core)+' sobre '+mm(x.ic)+' de capital. El retorno implícito del '+rate(x.roic)+' determina qué parte del NOPAT se reinvierte cada año, dividiendo crecimiento entre retorno.')+
  p('Al descontar al '+rate(x.rate)+' a cierre de 2031, los flujos de 2032 a 2038 aportan '+mm(x.near)+' y la continuidad desde 2039 aporta '+mm(x.far)+' ('+rate(x.far/x.ev)+' del valor). El valor de empresa de '+mm(x.ev)+' dividido entre '+mm(x.flow)+' de FCF normalizado da '+n(x.multiple,4)+'×. El DCF de contraste con inversión física da '+usd(x.dcfPrice)+' por acción.')+
  p('La caja final de '+mm(f.end)+' supera la deuda de '+mm(f.debt)+' y la reserva de 200 MUSD en '+mm(-x.net)+'. Los ajustes suman '+mm(x.paid)+'. Entran '+mm(x.paid-converted)+' por opciones. Se restituye el nominal de '+mm(converted)+' del convertible de 2032 al contar sus acciones equivalentes. Esto no genera caja. El patrimonio asciende a '+mm(x.ev-x.net+x.paid)+' sin atribuir valor a la cobertura.')+
  '<div class="xe-equation">'+renderThesisLatex(String.raw`P_{2031}=\frac{EV+\text{caja}-\text{deuda}-\text{reserva}+\text{ajustes}}{\text{acciones diluidas}}`,true)+
  renderThesisLatex(String.raw`CAGR=\left(\frac{P_{2031}}{14{,}87}\right)^{365{,}25/1853}-1`,true)+'</div>'+
  p('Se usan las cifras sin redondear. El plazo real son 1.853 días, equivalentes a '+n(years,5)+' años. El CAGR de precio por fechas es '+rate(x.cagr)+'. A cinco años exactos sería '+rate(exactFive)+'. Se excluyen dividendos, impuestos personales, comisiones de negociación y cambio de divisa.');
 const tests=head('Qué puede hacer fallar el escenario')+
  grid('Pruebas independientes a 2031',['Supuesto','USD por acción'],
   [['Múltiplo fijo del alcista · '+n(bull.multiple)+'×',n(fixed)],['Retorno del capital limitado al del alcista · '+rate(bull.roic),n(capped)],
    ['Mismo límite y crecimiento de partida del alcista · '+rate(bull.yoy),n(steady)],['Retorno del capital limitado al 10 %',n(x.returnsTest[1].price)],
    ['Ingreso mensual · crecimiento 2 puntos menor en 2029–2031',commercial.ticket?n(commercial.ticket.price):'Sin fondos'],
    ['Altas del alcista y mismo gasto comercial final en dólares',commercial.marketing?n(commercial.marketing.price):'Sin fondos'],
    ...shocks.map(r=>[r.label,r.price===null?'Sin fondos':n(r.price)]),['Sin nuevas emisiones de capital','Sin fondos']])+
  p('Si el ingreso mensual crece dos puntos menos cada año desde 2029, la misma meta de coste absorbe más ventas. Si las altas vuelven a la senda alcista y se mantiene el presupuesto comercial de 2031, el gasto pesa más sobre los ingresos. Ambos ensayos reducen el precio por debajo del alcista original. Se comparan con el caso publicado sin tensionar.')+
  p('El control de crecimiento elimina el efecto de la media de abonados de 2030 sobre el crecimiento de ventas de 2031. Sin refinanciación, harían falta '+mm(shocks[4].raised)+' de capital bruto. La tensión conjunta exige '+mm(shocks.at(-1).raised)+' de capital. El modelo no garantiza su colocación. La prueba sin emisiones mantiene sin usar la línea de 161 MUSD disponible en septiembre de 2026. Romper la reserva no implica insolvencia.')+
  p('El ensayo de Eucalyptus carga en junio de 2027 el máximo bruto por servicios pendiente en la fecha de adquisición. Puede solaparse con importes ya devengados o presupuestados. El de bonificaciones inmoviliza durante 2027 un importe adicional equivalente al saldo de septiembre, sin cobro posterior. Estas tensiones se prueban por separado y quedan fuera de la proyección.')+
  p('Reabrir el cálculo si se incumplen las altas o el margen de la senda anual, si el coste comercial obliga a aumentar el gasto, si no entran en servicio los activos o si no se obtiene financiación. La concentración del valor en los flujos lejanos hace especialmente sensible el resultado al retorno del capital y a la tasa de descuento.');
 const sources=head('Fuentes y reproducción')+
  p('Cálculo de IDEA LAB del 15/12/2026 a partir del modelo HIMS 9.4.5 y su referencia histórica. '+[
   src(report+'#sub-9-8','Objetivos originales'),src(report+'#table-sensitivity_grid','Sensibilidad original'),
   src('https://www.sec.gov/Archives/edgar/data/1773751/000177375126000022/hims-20251231.htm','10-K 2025 · abonados y marketing'),
   src('https://www.sec.gov/Archives/edgar/data/1773751/000177375126000161/hims-20260630x8xkearningsr.htm','2T 2026 · altas y perímetro'),
   src('https://www.sec.gov/Archives/edgar/data/1773751/000177375126000246/hims-20260930.htm','10-Q 3T 2026 · resultados, costes y notas 2, 3, 7 y 13'),
   src('https://www.sec.gov/Archives/edgar/data/1773751/000177375126000091/ex991pressreleaserercfeuc.htm','Eucalyptus y plan 2030'),
   src('https://ro.co/press/wegovy-savings-options/','Ro'),src('https://www.noom.com/in-the-news/noom-and-novo-collaborate-to-bring-obesity-treatments-to-nooms-integrated-care-platform/','Noom')
  ].join(' · ')+'.')+
  p('La hoja oficial de HIMS muestra la sensibilidad en «4.Valoracion», fila 8. En «9.4 Operaciones», J123 y J126 prolongan el ritmo de D117. J134 calcula el margen como 1 − B1406 / J298. J1110 y J1131 muestran el precio y el CAGR. Si no se cubre la financiación, ambas celdas indican «Sin fondos».')+
  '<p class="xe-code">'+src('./src/thesis-report.mjs','Cálculo reproducible · himsExtraordinary()')+' · '+src('./src/thesis-economics.mjs','Modelo operativo · build943()')+' · '+src('./src/thesis-cash.mjs','Serie HIMS')+' · '+src('./src/thesis-choice.mjs','Derechos por acción')+'</p>';
 if(inReport){
  const page=body=>'<div class="xe-page">'+body.replace(/(?:<p(?: class="xe-code")?>.*?<\/p>)+/g,'<div class="xe-prose">$&</div>')+'</div>';
  return '<article id="hims-exito" class="xe">'+
   page('<h4 id="sub-9-10-1" data-extraordinary-heading class="xe-chapter">9.10.1. Éxito extraordinario</h4>'+scenario+opening+cases+operating+yearsTable)+
   page(cash+valuation)+page(tests+sources)+'</article>';
 }
 const section=(title,body)=>'<details><summary>'+title+'</summary><div>'+body+'</div></details>';
 return '<article id="hims-exito" class="xe" aria-label="HIMS · Éxito extraordinario">'+scenario+opening+
  section('Operación y umbrales de seguimiento',cases+operating+yearsTable)+
  section('Caja, financiación y dilución',cash)+section('Múltiplo, precio y CAGR',valuation)+
  section('Pruebas de resistencia',tests)+section('Fuentes y cálculo reproducible',sources)+'</article>';
}
// Editorial subpoint of 9.10. The approved editions keep their original exhibit catalogue.
function extraordinaryFramework(){
 return '<small>¿Qué tendría que conseguir la empresa para superar el escenario alcista? Identifica una mejora medible, la evidencia a favor y en contra, el plazo y la señal que descartaría el caso. Compárala con el plan de la directiva.</small>'+
  '<small><b>Del negocio a la acción.</b> Recalcula ventas, márgenes, reinversión, caja, financiación, deuda y acciones diluidas. Justifica el múltiplo y aísla su efecto. Calcula el precio y el CAGR con las mismas fechas y moneda que el resto. Mantén esta sensibilidad fuera de la valoración central y del precio de entrada.</small>'+
  '<small><b>Cuándo mostrar una cifra.</b> En toda tesis nueva o revisada, completa este epígrafe antes de 9.11 en la web y el PDF. Integra el cálculo en el resumen y las fórmulas de la hoja oficial. Enlaza la tabla al epígrafe de la empresa. <a href="#method-g03-07" data-method-relation="create">G03.07</a> construye el caso, <a href="#method-g04-04" data-method-relation="complete">G04.04</a> intenta refutarlo y <a href="#method-g05-03" data-method-relation="review">G05.03</a> coteja la hoja, la web, el PDF y la tabla. Si falta evidencia, financiación o validación, indica el motivo y qué dato permitiría resolverlo.</small>'+
  '<small><a href="./reports/HIMS/index.html#sub-9-10-1">Ver el epígrafe en la tesis de HIMS</a> · <a href="./reports/HIMS/index.html#sub-9-8">Objetivos</a> · <a href="./reports/HIMS/index.html#table-sensitivity_grid">Sensibilidades</a></small>';
}
// The contract records the interleaved order of headings, tables and figures.
const mcRows=new Map(["table","chart"].flatMap(kind=>THESIS_FRAMEWORK[kind+"s"].map(row=>[kind+":"+row[0],row])));
function orderedChildren(number){
 const links=new Map([[number,[]]]);
 let parent=number;
 for(const key of THESIS_FRAMEWORK.plan[number]){
  if(key.startsWith("part:")){
   parent=key.slice(5);
   links.get(parent.slice(0,parent.lastIndexOf("."))).push(key);
   links.set(parent,[]);
  }else links.get(parent).push(key);
 }
 return links;
}
function frameworkItems(number){
 const f=THESIS_FRAMEWORK, tree=orderedChildren(number);
 function list(parent){
  const entries=tree.get(parent).map(key=>{
   if(key.startsWith("part:")){
    const id=key.slice(5),name=id+". "+f.parts[id];
    const flag=id.startsWith("9.4.")?" data-market94-epigraph":"";
    return '<li id="epigrafe-'+id.replaceAll(".","-")+'" data-method-subpoint="'+h(name)+'" data-framework-part="'+id+'"'+flag+'><strong>'+h(name)+'</strong>'+
     (f.notes[id]?'<small>'+h(f.notes[id])+'</small>':"")+
     (id==="9.10.1"?extraordinaryFramework():"")+list(id)+'</li>';
   }
   const [id,,title,,spec,scope]=mcRows.get(key);
   const table=key.startsWith("table:");
   const fields=table?'Columnas · '+h(spec.join(" · ")):'Formato · '+h(spec)+'<br>Series o dimensiones · '+h(f.series[id].join(" · "));
   return '<li data-framework-'+(table?"table":"chart")+'="'+h(id)+'"><strong>'+(table?"Tabla · ":"Gráfica · ")+h(title)+'</strong><small>'+fields+'</small><small>'+h(scope)+'</small></li>';
  }).join("");
  const calcs=f.calculations[parent];
  const checks=(f.checks[parent]??[]).map((text,i)=>'<a href="./reports/HIMS/index.html#analysis-'+parent.replaceAll(".","-")+'-'+(i+1)+'">'+h(text)+'</a>');
  return (checks.length?'<small class="mc-calc"><b>Análisis · ejemplo en HIMS</b> · '+checks.join(' · ')+'</small>':"")+(calcs?'<small class="mc-calc" data-framework-calculation="'+parent+'"><b>Cálculos y contrastes</b> · '+h(calcs.join(" · "))+'</small>':"")+
   (entries?'<ul class="framework-deliverables">'+entries+'</ul>':"");
 }
 return list(number);
}
function outlineItems(number,content,includeExhibits=true){
 const f=THESIS_FRAMEWORK;
 return f.plan[number].map(key=>{
  if(key.startsWith("part:")){
   const id=key.slice(5),level=id.split(".").length+1;
   return '<h'+level+' id="sub-'+id.replaceAll(".","-")+'" data-mc-part="'+id+'"'+(id.startsWith("9.4.")?" data-midas94-heading":"")+'>'+id+'. '+h(f.parts[id])+'</h'+level+'>'+content(id);
  }
  if(!includeExhibits)return "";
  const row=mcRows.get(key);
  return '<p class="thesis-planned" data-planned-slot="'+h(key)+'">'+(key.startsWith("table:")?"Tabla · ":"Gráfica · ")+h(row[2])+'</p>';
 }).join("");
}
export function renderThesisFramework(){
 const f=THESIS_FRAMEWORK;
 return valuationGuide()+'<section class="midas-method-section" id="method-thesis-framework" aria-labelledby="method-framework-heading"><div class="midas-method-intro"><span class="kicker">ESTRUCTURA OBLIGATORIA · '+h(f.version)+'</span><h2 id="method-framework-heading">Marco común de las tesis</h2><p>'+f.sections.length+' capítulos · '+Object.values(f.subsections).flat().length+' epígrafes · '+Object.keys(f.parts).length+' subepígrafes · '+f.tables.length+' tablas · '+f.charts.length+' gráficas y herramientas visuales. Cada posición se conserva en la web y el PDF. Cuando un análisis no aplica se explica el motivo. G05 bloquea ausencias, elementos sin registrar y diferencias de orden o trazabilidad. Las ampliaciones requieren una versión común y las excepciones, autorización expresa del propietario.</p></div>'+
 '<p class="midas-method-status" id="thesis-editorial-standard"><strong>Portada ejecutiva e identidad.</strong> Cada tesis nueva o revisada abre su PDF con una página que resume la decisión, la referencia fechada, los escenarios, el objetivo, el CAGR y la entrada al 15 %. Cada página, incluida la portada, lleva el logotipo de IDEA LAB en la cabecera, cuatro marcas de agua diagonales de @IdeaLabES y el usuario en el pie junto al número de página. Cada gráfica de la web y del PDF incluye su propia marca de agua. G05.04 exige la plantilla de HIMS en las nuevas ediciones. El índice permite buscar capítulos y epígrafes. El texto se dispone en dos columnas justificadas en pantalla ancha y en A4. Las tablas y gráficas ocupan el ancho disponible. La revisión de 9.5 distingue el múltiplo que determina el precio de los múltiplos equivalentes.</p>'+
 mapControls()+'<ol class="framework-chapters">' +f.sections.map(([s,name],i)=>'<li data-framework-section="'+h(s)+'"><h3>'+(i+1)+'. '+h(name)+'</h3><ol class="framework-subsections">'+f.subsections[s].map((sub,j)=>{

  const number=(i+1)+"."+(j+1);
  const [title,type,variable,effect]=THESIS_IMPACT[number]??[];
  if(title!==sub)throw Error("Falta revisar el mapa de valoración del epígrafe "+number);
  return '<li id="epigrafe-'+number.replace(".","-")+'" data-impact-type="'+h(type)+'" data-framework-subsection="'+h(s)+'-'+(j+1)+'"><span class="framework-subtitle">'+(i+1)+'.'+(j+1)+'. '+h(sub)+'</span><span class="framework-impact"><b>'+h(type)+' · '+h(variable)+'</b>'+h(effect)+'</span>'+frameworkItems(number)+'</li>';
 }).join("")+'</ol></li>').join("")+'</ol>'+
 '<p class="midas-method-status"><strong>Ediciones evaluadas</strong> · HIMS aplica el marco '+h(f.version)+' y conserva su valoración 9.4.5 del 14/12/2026. Si la ejecución histórica es favorable, la Base parte de los objetivos vigentes de cada horizonte. Cada diferencia debe explicarse con evidencia, también si es favorable. ADBE, MSFT, META, PLTR, CAT, SYM y NAUT conservan la revisión de valoración 2026-12-13.2 y sus reservas.</p>'+
 '<p class="midas-method-status">Las cifras, columnas y gráficos deben tener fuentes, fechas y unidades verificables. Un dato no publicado se declara N/D y se explica; una entrega ausente no se certifica sin excepción autorizada. Migración: primero HIMS; después, las demás tesis. Historial de actualizaciones al final de la conclusión.</p></section>';
}
// Preserve the previously released layout until each issuer is substantively migrated.
export const LEGACY_THESIS_SECTIONS=Object.freeze([["summary","Resumen"],["business","Negocio y ventajas competitivas"],["competition","Mercado y competidores"],["financial","Lectura financiera"],["management","Equipo directivo, gobierno y asignación de capital"],["drivers","Hipótesis y catalizadores"],["valuation","Valoración y escenarios"],["calculations","Cálculos y trazabilidad numérica"],["risks","Riesgos e invalidación"],["monitoring","Fuentes y seguimiento documental"],["conclusion","Conclusión de inversión"]]);
export function thesisSectionsFor(full){
 if(full?.framework_version===undefined)return LEGACY_THESIS_SECTIONS;
 if(!hasMigratedLayout(full))throw Error("Versión de marco de tesis inválida");
 return THESIS_SECTIONS;
}
const SUMMARY_LABEL=/^(?:\d{1,2}[.)]\s*)?(?:resumen(?: ejecutivo(?: de inversión)?| para el comité)?|investment committee snapshot|investment conclusion|executive summary)$/iu;
const CONCLUSION_LABEL=/^(?:\d{1,2}[.)]\s*)?conclusión(?: de inversión| (?:del|para) comité(?: de inversión)?)?$/iu;

/* Partition the immutable source by exact chapter anchors. Every source line is
   assigned to exactly one chapter; grouping does not recompute the research. */
export function partitionThesisResearch(full){
 if(!full?.source_text)return [];
 const lines=full.source_text.split("\n");
 const layout=full.section_layout;
 const SECTION_IDS=new Set(thesisSectionsFor(full).map(([id])=>id));
 if(layout===undefined&&full.publication_gate==="pending")return [{section:"business",start:0,text:full.source_text}];
 if(!Array.isArray(layout)||!layout.length||layout.length>100)throw Error("Mapa temático de tesis ausente o inválido: "+full.ticker);
 const bounds=[{section:"summary",start:0}];
 for(const item of layout){
  if(!Array.isArray(item)||item.length!==2||!SECTION_IDS.has(item[0])||typeof item[1]!=="string"||!item[1].trim())throw Error("Ancla de tesis inválida: "+full.ticker);
  const hits=lines.flatMap((line,index)=>line.trim()===item[1]?[index]:[]);
  if(hits.length!==1||hits[0]<=bounds.at(-1).start)throw Error("Ancla ausente, repetida o desordenada: "+full.ticker+" · "+item[1]);
  bounds.push({section:item[0],start:hits[0]});
 }
 const cover=full.source_cover_lines??0;
 if(!Number.isInteger(cover)||cover<0||cover>10||cover>=bounds[1].start)throw Error("Portada de origen inválida");
 const notes=full.section_notes??{};
 if(typeof notes!=="object"||notes===null||Array.isArray(notes)||Object.entries(notes).some(([key,values])=>!SECTION_IDS.has(key)||!Array.isArray(values)||values.length>10||values.some(v=>typeof v!=="string"||!v.trim()||v.length>1800||/https?:\/\/|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}/i.test(v))))throw Error("Notas de integración inválidas");
 return bounds.map((b,i)=>({...b,text:lines.slice(b.start,bounds[i+1]?.start??lines.length).join("\n")}));
}
/* Public editorial presentation only. The exact approved HIMS source_text and
   financial workpapers remain immutable; no scenario, source ID or table cell is
   recomputed here. Version history belongs at the end of the report. */
function currentThesisProse(ticker,text){
 if(ticker!=="HIMS")return text;
 const changes=[
 [
  "El corte documental original es el 6 de diciembre, revisado el día 7, incluyendo la regla DEA publicada el 2 de diciembre. La revisión del 8 de diciembre reconstruye el bajista con continuidad condicionada y conserva las hipótesis centrales y alcistas QA10.",
  "El análisis incorpora la regla DEA publicada el 2 de diciembre. El caso bajista principal es de continuidad condicionada y se distingue del estrés de reestructuración."
 ],
 [
  "El estrés separado conserva 0,00 USD",
  "El estrés separado resulta en 0,00 USD"
 ],
 [
  "Modelo y conciliaciones [MODEL]; revisión bajista [MODEL-QA11]",
  "Modelos y conciliaciones [MODEL]; [MODEL-QA11]"
 ],
 [
  "ni se cambian automáticamente las hipótesis numéricas QA11.",
  "ni se modifican automáticamente las hipótesis de valoración."
 ],
 [
  "Superpower se añade a los competidores",
  "Superpower figura entre los competidores"
 ],
 [
  "La tabla recupera el contraste empírico del historial:",
  "El historial de ejecución muestra que,"
 ],
 [
  "La financiación adicional central y alcista conserva el coste del 8% y comisión del 2% de QA10.",
  "La financiación adicional central y alcista presupone un coste del 8% y una comisión del 2%."
 ],
 [
  "bajista revisado",
  "bajista de continuidad"
 ],
 [
  "Los importes y fechas de Eucalyptus conservan aproximaciones del calendario previo:",
  "Los importes y fechas de Eucalyptus son aproximaciones:"
 ],
 [
  "El estrés legado de QA10 conserva su presupuesto operativo más deteriorado y la ausencia de nueva deuda o equity de rescate.",
  "El estrés de reestructuración supone un presupuesto operativo más deteriorado y la ausencia de nueva deuda o equity de rescate."
 ],
 [
  "Su pérdida total se mantiene como desenlace condicionado",
  "La pérdida total es un desenlace condicionado"
 ],
 [
  "El informe conserva el contraste sin cobertura frente al anterior resultado próximo a 47,27 USD, que económicamente se asemejaba a compensación completa aunque el texto anterior decía no incluir coberturas. El central queda por debajo del umbral y no cambia por esta corrección. Control y delta de conversión [MODEL]",
  "El caso alcista sin cobertura da 46,43 USD; la compensación completa da aproximadamente 47,27 USD. El central queda por debajo del umbral de conversión. Control de conversión [MODEL]"
 ],
 [
  "La transición original implica retornos incrementales",
  "La transición del DCF sin desfase implica retornos incrementales"
 ],
 [
  "La comparación actual incorpora los mismos derechos del convertible en ambos métodos; el análisis de cambios conserva los resultados anteriores para explicar la corrección.",
  "La comparación incorpora los mismos derechos del convertible en ambos métodos."
 ],
 [
  "Fecha de revisión: 8 de diciembre de 2026. Modelo congelado QA11; horizonte 31 de diciembre de 2031. Esta entrega publica supuestos, operaciones y resultados, conserva las hipótesis económicas y no constituye una ratificación de puertas.",
  "Fecha de análisis: 8 de diciembre de 2026. Horizonte: 31 de diciembre de 2031. Se publican supuestos, operaciones y resultados; la certificación íntegra del análisis está pendiente."
 ],
 [
  "Escenarios QA10 conservados [MODEL]; revisión de continuidad [MODEL-QA11]",
  "Modelos y conciliaciones [MODEL]; [MODEL-QA11]"
 ],
 [
  "en los enlaces de evidencia de esta edición.",
  "en los enlaces de evidencia de la tesis."
 ],
 [
  "La actualización regulatoria incorpora la regla DEA",
  "El análisis regulatorio incorpora la regla DEA"
 ],
 [
  "El corpus original conserva su organización e historial. El soporte de cálculo contiene las excepciones, revisión independiente, cambios entre versiones y tablas de cálculo; el informe concentra la interpretación de inversión.",
  "El soporte de cálculo contiene excepciones, controles y tablas de cálculo. Los documentos oficiales y los registros de análisis permanecen diferenciados."
 ],
 [
  "REFERENCIAS DE ESTA EDICIÓN",
  "REFERENCIAS"
 ],
 [
  "Modelo del analista QA10: central, alcista y estrés de reestructuración conservados, hasta 2031, con sus conciliaciones.",
  "Modelo del analista: central, alcista y estrés de reestructuración hasta 2031, con sus conciliaciones."
 ],
 [
  "Revisión del analista de 08/12/2026: bajista de continuidad condicionada, operación, pagos, financiación, acciones, valoración y sensibilidades; Base y Bull QA10 conservados.",
  "Modelo del analista: bajista de continuidad condicionada, operación, pagos, financiación, acciones, valoración y sensibilidades."
 ],
 [
  "Evidencia y revisión independiente del analista QA10.",
  "Evidencia de cálculo y revisión independiente histórica."
 ],
 [
  "Modelo QA11, edición pública QA12.",
  "Modelo reproducible de la valoración vigente."
 ],
 [
  "Escenarios QA10 preservados y reproducidos.",
  "Escenarios central, alcista y de estrés reproducidos."
 ]
];
 return changes.reduce((value,[before,after])=>value.replaceAll(before,after),text);
}
function revisionHistory(full){
 if(full?.ticker!=="HIMS"||hasMigratedLayout(full))return "";
 return '<h3>Historial de actualizaciones</h3><div class="thesis-report-copy">'+
 '<p><strong>6–7 de diciembre de 2026.</strong> Corte documental inicial y contraste de la regla DEA; revisión de la valoración, financiación y derechos del convertible. El control de conversión corrigió la interpretación del resultado con cobertura completa.</p>'+
 '<p><strong>8 de diciembre de 2026.</strong> El escenario bajista de continuidad condicionada se distingue del estrés de pérdida total. Se amplían el análisis directivo y competitivo y los cálculos reproducibles. La valoración central y alcista permanece sin cambios. Edición autorizada para publicación por el propietario; certificación íntegra pendiente. Se integra la presentación editorial en un único informe vigente.</p>'+
 '</div>';
}
function integratedSource(full,record,chunks,section){
 const editorial=full?.framework_version===THESIS_FRAMEWORK.version;
 const parts=chunks.filter(c=>c.section===section).map(c=>{
  const migrated=hasMigratedLayout(full);
  const lines=c.text.split("\n").slice(c.start===0?(full.source_cover_lines??0):migrated?1:0);
  // A single visible Resumen/Conclusión heading; never repeat the legacy cover
  // or its separate snapshot labels. Preserve all substantive text and tables.
  const source=lines.map(line=>SUMMARY_LABEL.test(line.trim())||(section==="conclusion"&&CONCLUSION_LABEL.test(line.trim()))?"":line).join("\n").trim();
  if(!source)return "";
  const content=migrated?source:currentThesisProse(record.ticker,source);
  const rendered=migrated?content.split(/^###\s+(.+)$/gm).map((part,i)=>{
   if(i%2===0)return part.trim()?renderCanonicalSource(part,record,{editorial}):"";
   const title=part.trim(),cash=section==="valuation"&&title===THESIS_FRAMEWORK.subsections.valuation[3];
   return '<h3 class="thesis-source-subheading">'+h(title)+'</h3>'+(cash?renderCashReview(record.ticker,true):"");
  }).join(""):renderCanonicalSource(content,record);
  const annotated = ["PLTR","CAT","ADBE"].includes(record.ticker) ? rendered.replace(/<dd>/g,'<dd style="break-inside:avoid;hyphens:none">').replace(/<p(\s[^>]*)?>([\s\S]*?)<\/p>/g,(p,attrs,body)=>{
   const prior={PLTR:/125,7[56]|25\s*[x×]|62,52/,CAT:/720,62|21,04|721\s*(?:USD|[-−])/,ADBE:/534,36|17,87|17,88/};
   if(!prior[record.ticker].test(body))return p;
   return '<p'+(attrs||"")+'><strong class="legacy94">Estudio anterior · </strong>'+body+'</p>';
  }) : rendered;
  return (record.ticker==="PLTR"?annotated.replace(/<dd ([^>]*)>([^<]*(?:25\s*[x×]|125,7[56]|62,52)[^<]*)<\/dd>/g,'<dd $1><strong>Referencia anterior · </strong>$2</dd>'):annotated)
    .replace(/(<h[34] class="thesis-source-(?:sub)?heading">)\s*\d{1,2}[A-Z]?(?:\.\d+)?[.)]\s+/gu,"$1")
    .replace("Texto canónico editado para lectura en la web","Desarrollo de la tesis");
 }).join("");
 const notes=full?.section_notes?.[section]||[];
 const sources=new Set((full?.evidence_sources||[]).map(s=>s.id));
 const evidenceLink=(id,label)=>'<a class="thesis-source-citation" href="#report-source-'+id+'">'+label+'</a>';
 const linked=editorial?parts.split(/(<(?:math|code)\b[^>]*>[\s\S]*?<\/(?:math|code)>)/g).map((text,index)=>
  index%2?text:text.replace(/(?:\[([^\[\]<>\n]+)\])?\[([A-Z][A-Z0-9_-]{1,39})\]/g,
   (tag,label,id)=>sources.has(id)?evidenceLink(id,label?label+" ["+id+"]":tag):tag)
 ).join(""):parts.replace(/\[([A-Z][A-Z0-9_-]{1,39})\]/g,(tag,id)=>sources.has(id)?evidenceLink(id,tag):tag);
 return linked+(notes.length?reportCopy(notes.join("\n\n")):"");
}
const sec=(id,title,body)=>'<section class="thesis-report-section" id="report-'+id+'"><h2>'+h(title)+'</h2>'+body+'</section>';
function paragraphs(value){
 const text=String(value??"").trim();
 if(!text)return '<p class="thesis-report-muted">Aún no documentado en el expediente publicado.</p>';
 return text.split(/\n\s*\n/).filter(Boolean).map(p=>'<p>'+h(p).replace(/\n/g,'<span class="thesis-line-break"></span>')+'</p>').join("");
}
const reportCopy=value=>'<div class="thesis-report-copy">'+paragraphs(value)+'</div>';

function stat(title,value,detail){
 return '<div class="thesis-stat"><span>'+h(title)+'</span><strong>'+value+'</strong>'+(detail?'<small>'+h(detail)+'</small>':'')+'</div>';
}
function scenarioPlot(record){
 const points=[["Bajista",record.bearTarget,record.bearCagr,"#a35a69"],["Central",record.baseTarget,record.baseCagr,"#183c67"],["Alcista",record.bullTarget,record.bullCagr,"#2b887e"]];
 const amounts=points.filter(p=>valid(p[1])&&p[1]>=0).map(p=>p[1]);
 if(!amounts.length)return '<p class="thesis-report-muted">No existen objetivos verificables.</p>';
 const max=Math.max(...amounts,valid(record.referencePrice)?record.referencePrice:0,1)*1.13;
 const origin=120,width=680;
 let out='<svg class="thesis-scenarios-chart" viewBox="0 0 990 295" role="img" aria-label="Comparación de escenarios de precio objetivo y CAGR '+(record.targetDate?'hasta '+h(formatDate(record.targetDate)):'en cinco años')+'">';
 points.forEach(([name,price,cagr,color],index)=>{
  const y=30+index*78;
  out+='<text x="12" y="'+(y+22)+'" class="chart-label">'+name+'</text>';
  if(valid(price)&&price>=0){
   const length=Math.max(2,Math.round(price/max*width));
   out+='<rect x="'+origin+'" y="'+y+'" width="'+length+'" height="28" rx="5" fill="'+color+'"></rect>';
   out+='<text class="chart-value" x="'+Math.min(origin+length+9,820)+'" y="'+(y+21)+'">'+h(fmt(price,record.currency==="JPY"?0:2))+' · '+h(pct(cagr))+'</text>';
  }else out+='<text class="chart-value" x="'+origin+'" y="'+(y+22)+'">N/D</text>';
 });
 if(valid(record.referencePrice)&&record.referencePrice>=0){
  const x=origin+Math.round(record.referencePrice/max*width);
  out+='<line x1="'+x+'" x2="'+x+'" y1="16" y2="253" stroke="#bd9146" stroke-dasharray="6 5" stroke-width="2"></line>';
  out+='<text class="chart-reference" x="'+Math.min(x+6,550)+'" y="278">Referencia histórica: '+h(money(record.referencePrice,record.currency))+'</text>';
 }
 return out+'</svg>';
}
function entries(record){
 if(!valid(record.baseTarget))return '<p class="thesis-report-muted">Sin objetivo central publicado.</p>';
 const rates=[.10,.12,.15,.20];
 return '<table class="thesis-report-table"><thead><tr><th>Rentabilidad anual</th><th>Precio máximo teórico</th><th>Naturaleza</th></tr></thead><tbody>'+
 rates.map(r=>{
 const fromRecord=r===.15&&valid(record.priceFor15);
 const value=fromRecord?record.priceFor15:record.baseTarget/Math.pow(1+r,valuationHorizonYears(record));
 return '<tr><td>'+fmt(r*100,0)+' %</td><td>'+money(value,record.currency)+'</td><td>'+(fromRecord?'Umbral documentado':'Derivado matemático; no estimación aprobada')+'</td></tr>';
 }).join("")+'</tbody></table>';
}
export function verifyFullReports(doc,allowed,reviewedHimsEdition=null){
 // Each issuer in the verified public register can have one full report.
 if(!doc||doc.schema!=="midas_canonical_web_reports_v1"||!Array.isArray(doc.reports)||doc.reports.length>allowed.size)throw Error("Catálogo de informes íntegros inválido");
 const out=new Map();
 for(const r of doc.reports){
  // The certified HIMS master has embedded public sources and is opened
  // through its approved static document. Keep the text for corpus readers.
  if(r?.reviewedRklbEdition!==undefined){
   if(r.ticker!=="RKLB"||out.has(r.ticker)||!allowed.has(r.ticker)||
      r.reviewedRklbEdition!=="2026-12-15.1"||r.framework_version!==r.reviewedRklbEdition||
      r.publication_gate!=="approved"||r.research_standard?.status!=="reviewed_with_exceptions"||
      r.html_sha256!=="50de23390cd6a1619eafdf4fd51d8eb0646628b28b98f3616d257693ad7d7837"||
      typeof r.source_text!=="string"||r.source_text.length!==351631||
      /https?:\/\/|file:\/\/|\/Users\/|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|\bpersonal_[a-z0-9_]+/i.test(r.source_text))
    throw Error("Edición íntegra de RKLB no válida");
   out.set(r.ticker,r);
   continue;
  }
  if(r?.reviewedHimsEdition!==undefined){
   if(r.ticker!=="HIMS"||out.has(r.ticker)||!allowed.has(r.ticker)||
      r.reviewedHimsEdition!=="2026-12-12"||r.reviewedHimsEdition!==reviewedHimsEdition||
      r.publication_gate!=="approved"||typeof r.source_text!=="string"||
      r.source_text.length<500||r.source_text.length>600000||
      /file:\/\/|\/Users\/|\bpersonal_[a-z0-9_]+/i.test(r.source_text))throw Error("Edición íntegra de HIMS no válida");
   out.set(r.ticker,r);
   continue;
  }
  // Accept longer corpora only with their exact reviewed edition, digest and length.
  const reviewedZegona=r?.ticker==="ZEG.L"&&r.version==="ZEG.L · 2026-12-30 · 9.4.7"&&
    r.framework_version==="2026-12-15.1"&&r.html_sha256==="6fec1370c821792dfbaeb2159fabe8002735868ea381d886020b7e6b84f01097";
  const reviewedMpMaterials=r?.ticker==="MP"&&r.version==="MP · 2026-12-30 · 9.4.7"&&
    r.framework_version==="2026-12-15.1"&&r.html_sha256==="5f7121c915de6467223e48c02bd755bb5b5bf9c45ab3dfc147096c229dc4cab4";
  const reviewedAep=r?.ticker==="AEP"&&r.version==="AEP · 2026-12-31 · 9.4.7"&&
    r.framework_version==="2026-12-15.1"&&r.html_sha256==="8c74de17d40b59bb55cc06054e02c9e1519151da8b1c4e79fe59508b4d2e2c5f";
  const reviewedCms=r?.ticker==="CMS"&&r.version==="CMS · 2026-12-31 · 9.4.7"&&
    r.framework_version==="2026-12-15.1"&&r.html_sha256==="4ff18e5b66cffb3ebcf86a7462b5fe2e647ffdc15aed186217abc6de5be2fea8";
  const reviewedXe=r?.ticker==="XE"&&r.version==="XE · 2026-12-31 · 9.4.7"&&
    r.framework_version==="2026-12-15.1"&&r.html_sha256==="313ee4ad44637cafa693a908ee0a9609bf3613bf6966ac51f78185202449a4ea";
  const reviewedDte=r?.ticker==="DTE"&&r.version==="DTE · 2026-12-31 · 9.4.7"&&
    r.framework_version==="2026-12-15.1"&&r.html_sha256==="c5349b60fcf627ec9307359823bc33af6a73404643324edbefed14cc292bd624";
  const reviewedFirstEnergy=r?.ticker==="FE"&&r.version==="FE · 2026-12-31 · 9.4.7"&&
    r.framework_version==="2026-12-15.1"&&r.html_sha256==="68ea14e9a1d3e592ca6858bffbb7a4f226422c14429f1f88bc04a2b2a78f13bb";
  const reviewedMoog=r?.ticker==="MOG.A"&&r.version==="MOG.A · 2026-12-31 · 9.4.7"&&
    r.framework_version==="2026-12-15.1"&&r.html_sha256==="767f905bb29f85765c5c1b52872ab05b812f8c52500814d9ed5b18d1df01484b";
  const reviewedVistra=r?.ticker==="VST"&&r.version==="VST · 2026-12-29 · 9.4.7"&&
    r.framework_version==="2026-12-15.1"&&r.html_sha256==="80273e14c8379374a81548efa57d5282fc00f7b4cc9e3460a44c1c01dff071fc";
  const reviewedVista=r?.ticker==="VIST"&&r.version==="VIST · 2026-12-30 · 9.4.7"&&
    r.framework_version==="2026-12-15.1"&&r.html_sha256==="100702ac401337552c90b7dc5ccc394234c014c590c16f72bc9ed3c5781241f2";
  const reviewedNabtesco=r?.ticker==="6268"&&r.version==="6268 · 2026-12-29 · 9.4.7"&&
    r.framework_version==="2026-12-15.1"&&r.html_sha256==="ba3bee177ec112d0791aa53413f6ec28a1f0c960b58a10b59306dceaaa0cf446";
  const reviewedHarmonicDrive=r?.ticker==="6324"&&r.version==="6324 · 2026-12-29 · 9.4.7"&&
    r.framework_version==="2026-12-15.1"&&r.html_sha256==="9c8d25246be48c4419f0185876971340d5efdc18d04a10e8541697a3b5622767";
  const reviewedAsts=r?.ticker==="ASTS"&&r.version==="ASTS · 2026-12-29 · 9.4.7"&&
    r.framework_version==="2026-12-15.1"&&r.html_sha256==="8e0523139dba856fb1796dd8a1b8c5e49689a042abf40613187124901c6b525f";
  const reviewedNovanta=r?.ticker==="NOVT"&&r.version==="NOVT · 2026-12-29 · 9.4.7"&&
    r.framework_version==="2026-12-15.1"&&r.html_sha256==="97d66432b161ffc52ffba53d23d528c25c2eb67d70c2161d955dcfe4753470a6";
  const reviewedSymbotic=r?.ticker==="SYM"&&r.version==="SYM · 2026-12-29 · 9.4.7"&&
    r.framework_version==="2026-12-15.1"&&r.html_sha256==="8b57c432f4729faf1604dae200ad8ea556dc99e5a887139b54b31340211d4ad9";
  const reviewedCaterpillar=r?.ticker==="CAT"&&r.version==="CAT · 2026-12-28 · 9.4.7"&&
    r.framework_version==="2026-12-15.1"&&r.html_sha256==="f5123484b0021cf7fbddcc6243ad7c47af698f7f45e6ccf80dd7bb1bc1b50ce6";
  const reviewedCloudflare=r?.ticker==="NET"&&r.version==="NET · 2026-12-28 · 9.4.7"&&
    r.framework_version==="2026-12-15.1"&&r.html_sha256==="2ba5c2a586e34e3ba59b7214593d55716e982e6ffb883d6830edf3194e1003f8";
  const reviewedNvidia=r?.ticker==="NVDA"&&r.version==="NVDA · 2026-12-28 · 9.4.7"&&
    r.framework_version==="2026-12-15.1"&&r.html_sha256==="6f38987566a54ea8035edb9fc46c8bfdee06ca644117a4a8ce724ffd96d4ae11";
  const reviewedDuol=r?.ticker==="DUOL"&&r.version==="DUOL · 2026-12-28 · 9.4.7"&&
    r.framework_version==="2026-12-15.1"&&r.html_sha256==="c5b605d311b542f33ff8c3713c137b42c55beb823c9939f5af35d0635bc22566";
  const reviewedAdobe=r?.ticker==="ADBE"&&r.version==="ADBE · 2026-12-15 · v2.1"&&
    r.framework_version==="2026-12-15.1"&&r.html_sha256==="0b15354a0b3fd40bb9793eb5cdbc3cfc5f4c3a2bf9811b9bc4df9f6a3ea1a75f";
  if(!r||!tickerPattern.test(r.ticker||"")||out.has(r.ticker)||!allowed.has(r.ticker)||r.publication_gate!=="approved"||
     typeof r.source_text!=="string"||r.source_text.length<500||(reviewedZegona?r.source_text.length!==186474:reviewedMpMaterials?r.source_text.length!==204014:reviewedAep?r.source_text.length!==193374:reviewedCms?r.source_text.length!==191488:reviewedXe?r.source_text.length!==170445:reviewedDte?r.source_text.length!==198904:reviewedFirstEnergy?r.source_text.length!==206854:reviewedMoog?r.source_text.length!==198169:reviewedVistra?r.source_text.length!==187822:reviewedVista?r.source_text.length!==218850:reviewedNabtesco?r.source_text.length!==210568:reviewedHarmonicDrive?r.source_text.length!==205459:reviewedAsts?r.source_text.length!==200790:reviewedNovanta?r.source_text.length!==198818:reviewedSymbotic?r.source_text.length!==173865:reviewedCaterpillar?r.source_text.length!==195550:reviewedCloudflare?r.source_text.length!==191014:reviewedNvidia?r.source_text.length!==217261:reviewedDuol?r.source_text.length!==275821:reviewedAdobe?r.source_text.length!==195981:r.source_text.length>180000)||
     /https?:\/\/|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|\bpersonal_[a-z0-9_]+/i.test(r.source_text))throw Error("Informe no aprobado o no redactado: "+(r?.ticker||"?"));
  partitionThesisResearch(r);
  if(r.valuation_presentation!==undefined&&r.valuation_presentation!=="historical_under_review")throw Error("Presentación de valoración inválida");
  if(r.evidence_sources!==undefined){
   const hosts=new Set(["www.sec.gov","www.adobe.com","news.adobe.com","blog.adobe.com","helpx.adobe.com","business.adobe.com","www.businesswire.com","www.canva.com","www.figma.com","help.figma.com","investor.figma.com","www.blackmagicdesign.com","runway.com","runwayml.com","blog.google","www.salesforce.com","investor.docusign.com","help.openai.com","stockanalysis.com","github.com","investors.hims.com","news.hims.com","www.hims.com","ro.co","www.aboutamazon.com","www.novonordisk.com","www.lilly.com","curology.com","www.talkiatry.com","www.functionhealth.com","www.maximustribe.com","images.apple.com","ir.netflix.net","s22.q4cdn.com","investor.lilly.com","ml-eu.globenewswire.com","www.prnewswire.com","superpower.com","www.hhs.gov","www.govinfo.gov","www.fda.gov","www.ftc.gov","www.nasdaq.com","www.federalregister.gov","www.nhtsa.gov","www.oig.dot.gov","www.novomedlink.com","idealab2026.github.io","s27.q4cdn.com","s203.q4cdn.com"]);
   const seen=new Set();
   if(!Array.isArray(r.evidence_sources)||r.evidence_sources.length>120)throw Error("Fuentes de tesis inválidas");
   for(const s of r.evidence_sources){
    let url;try{url=new URL(s.url);}catch{throw Error("URL de evidencia inválida");}
    if(!/^[A-Z][A-Z0-9_-]{1,39}$/.test(s.id)||seen.has(s.id)||url.protocol!=="https:"||url.username||url.password||url.port||!hosts.has(url.hostname)||typeof s.title!=="string"||!s.title.trim()||s.title.length>250||typeof s.locator!=="string"||s.locator.length>650)throw Error("Evidencia no pública o inválida");
    if(url.hostname==="github.com"&&!url.pathname.startsWith("/idealab2026/laboratorio-cuantitativo/"))throw Error("Repositorio de evidencia no institucional");
    if(url.hostname==="idealab2026.github.io"&&!(r.ticker==="HIMS"&&r.research_standard?.status==="owner_authorized_uncertified"&&/^\/laboratorio-cuantitativo\/reports\/HIMS-(?:numeric-evidence|numeric-coverage|chart-review|approval)\.json$/.test(url.pathname)&&!url.search&&!url.hash))throw Error("Enlace de evidencia institucional no autorizado");
    seen.add(s.id);
   }
  }
  out.set(r.ticker,r);
 }
 return out;
}

/* Owner-authorized web-only research installments. No promotion to a completed
   report, no publication of headline targets, no private draft or PDF export. */
const EPIGRAPH_PROGRESS_FORMAT="epigraph_progress_v1";
const PROGRESS_SOURCE_HOSTS=new Set(["www.sec.gov","rocketlabcorp.com","investors.rocketlabcorp.com","sia.org","www.brycetech.com","nova.space","www.weforum.org","www.sda.mil","www.ssc.spaceforce.mil","new.spacex.com","fireflyspace.com","mda.space","ir.spacex.com","ir.rdw.com","investor.iridium.com","docs.fcc.gov","www.kratosdefense.com","www.roic.ai"]);
const RKLB_MARKET_URLS=new Set(["https://www.nasa.gov/news-release/nasa-selects-first-vendors-for-space-weather-constellation/", "https://finance.yahoo.com/quote/RKLB/history/", "https://finance.yahoo.com/quote/SPY/history/", "https://finance.yahoo.com/quote/UFO/history/", "https://www.procureetfs.com/ufo/", "https://home.treasury.gov/resource-center/data-chart-center/interest-rates", "https://pages.stern.nyu.edu/adamodar/New_Home_Page/home.htm", "https://stockanalysis.com/stocks/rklb/history/"]);
const PROGRESS_UNSAFE=/https?:\/\/|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|file:\/\/|\/Users\/|\/mnt\/data\/|\bpersonal_[a-z0-9_]+|github_pat_|ghp_|refresh_token|private_key|[<>]/i;
const progressText=(s,max,min=1)=>typeof s==="string"&&s.trim().length>=min&&s.length<=max&&!PROGRESS_UNSAFE.test(s);
const exactProgressKeys=(x,keys)=>x&&typeof x==="object"&&!Array.isArray(x)&&Object.keys(x).sort().join("|")===[...keys].sort().join("|");
function progressEpigraphNumbers(){
 return THESIS_FRAMEWORK.sections.flatMap(([section],i)=>THESIS_FRAMEWORK.subsections[section].flatMap((_,j)=>{
  const n=(i+1)+"."+(j+1);
  return [n,...Object.keys(THESIS_FRAMEWORK.parts).filter(key=>key.startsWith(n+"."))];
 }));
}
function verifyEpigraphProgress(r,row){
 const fail=()=>{throw Error("Entrega web parcial insegura: "+(row?.ticker||"?"))};
 const fields=["bearTarget","baseTarget","bullTarget","bearCagr","baseCagr","bullCagr","priceFor15"];
 if(!exactProgressKeys(r,["ticker","format","publication_gate","gate_status","document_date","epigraphs","evidence_sources"])||
    r.ticker!==row?.ticker||r.format!==EPIGRAPH_PROGRESS_FORMAT||r.publication_gate!=="pending"||!/^[0-4]\/5$/.test(r.gate_status)||
    !/^\d{4}-\d{2}-\d{2}$/.test(r.document_date)||!Number.isFinite(Date.parse(r.document_date+"T00:00:00Z"))||
    new Date(r.document_date+"T00:00:00Z").toISOString().slice(0,10)!==r.document_date||
    !row.thesisStatus.includes("PROVISIONAL")||fields.some(k=>row[k]!==null)||
    row.extraordinaryTarget!=null||row.extraordinaryCagr!=null||row.valuationStatus!=="PENDIENTE")fail();
 if(!Array.isArray(r.evidence_sources)||r.evidence_sources.length<1||r.evidence_sources.length>150)fail();
 const sourceIds=new Set();
 for(const s of r.evidence_sources){
  if(!exactProgressKeys(s,["id","title","url","locator"])||typeof s.id!=="string"||!/^[A-Z][A-Z0-9-]{0,23}$/.test(s.id)||
     sourceIds.has(s.id)||!progressText(s.title,200)||!progressText(s.locator,900)||typeof s.url!=="string"||
     !/^https:\/\/[a-z0-9.-]+\/[A-Za-z0-9._~/-]+$/.test(s.url))fail();
  const u=new URL(s.url);
  if((!PROGRESS_SOURCE_HOSTS.has(u.hostname)&&!(r.ticker==="RKLB"&&RKLB_MARKET_URLS.has(s.url)))||u.username||u.password||u.port||u.search||u.hash)fail();
  sourceIds.add(s.id);
 }
 const numbers=new Set(progressEpigraphNumbers()),seen=new Set();
 if(!Array.isArray(r.epigraphs)||!r.epigraphs.length||r.epigraphs.length>numbers.size||JSON.stringify(r).length>600000)fail();
 for(const e of r.epigraphs){
  if(!exactProgressKeys(e,["id","status","body","refs","tables"])||!numbers.has(e.id)||seen.has(e.id)||
    !["developed","in_progress"].includes(e.status)||!progressText(e.body,12000,60)||
    !Array.isArray(e.refs)||!e.refs.length||new Set(e.refs).size!==e.refs.length||e.refs.some(id=>!sourceIds.has(id))||
    !Array.isArray(e.tables)||e.tables.length>6)fail();
  seen.add(e.id);
  for(const t of e.tables){
   if(!exactProgressKeys(t,["title","columns","rows"])||!progressText(t.title,200)||!Array.isArray(t.columns)||t.columns.length<2||t.columns.length>12||
     t.columns.some(x=>!progressText(x,180))||!Array.isArray(t.rows)||!t.rows.length||t.rows.length>80||
     t.rows.some(row=>!Array.isArray(row)||row.length!==t.columns.length||row.some(x=>!progressText(x,1000))))fail();
  }
 }
 return r;
}
function progressiveTable(t){
 return '<div class="thesis-source-table-wrap" tabindex="0" role="region" aria-label="'+h(t.title)+'"><table class="thesis-source-table"><caption>'+h(t.title)+'</caption><thead><tr>'+
 t.columns.map(x=>'<th scope="col">'+h(x)+'</th>').join("")+'</tr></thead><tbody>'+
 t.rows.map(row=>'<tr>'+row.map((x,i)=>i?'<td>'+h(x)+'</td>':'<th scope="row">'+h(x)+'</th>').join("")+'</tr>').join("")+'</tbody></table></div>';
}
// The provisional diagrams consume only reconciled, signed entries from the
// linked tables. Leave the source tables readable if a later edition changes shape.
// Working exhibits take their content directly from the disclosed tables.
// A chart cannot certify a review or serve as a final PDF binding.
function rocketLabMatrix(e){
 const layouts={
  "2.5":["business_canvas",9,4,0,1,2,3],
  "3.6.1":["pestel",6,7,0,2,5,6],
  "3.13":["porter",5,6,0,3,4,5],
  "4.5.1":["moat_map",4,8,0,4,6,7],
  "4.7":["vrio",6,7,0,5,2,6],
  "7.5":["swot",4,6,0,1,4,5],
  "7.6":["came",4,8,0,2,3,7]
 };
 const layout=layouts[e.id];
 if(!layout)return "";
 const [key,count,width,heading,first,second,third]=layout,table=e.tables[0];
 if(table?.rows.length!==count||table.columns.length!==width)return "";
 const chart=THESIS_FRAMEWORK.charts.find(c=>c[0]===key);
 if(!chart)return "";
 const colors=["#9a4e33","#805817","#11665e","#27577c"];
 const grid=key==="swot"||key==="came"?"repeat(2,minmax(0,1fr))":"repeat(auto-fit,minmax(min(100%,215px),1fr))";
 const fields=[first,second,third];
 return '<figure data-rklb-figure="'+key+'" style="margin:1.6rem 0;padding:1rem;background:#f6f9fc;color:#163550;border-top:3px solid #ad7927">'+
  '<figcaption style="display:flex;align-items:baseline;flex-wrap:wrap;justify-content:space-between;gap:.45rem;margin-bottom:1rem"><strong style="color:#163550!important">'+h(chart[2])+'</strong><small style="color:#775416">@IdeaLabES</small></figcaption>'+
  '<div style="display:grid;grid-template-columns:'+grid+';gap:.6rem;overflow-wrap:anywhere">'+
  table.rows.map((r,i)=>'<div style="background:white;padding:.85rem;border-top:3px solid '+colors[i%4]+'">'+
   '<strong style="color:'+colors[i%4]+'">'+h(r[heading])+'</strong>'+
   fields.map((j,k)=>'<div style="margin-top:.55rem;line-height:1.4;font-size:'+(k===0?'1em':'.88em')+'"><small style="display:block;color:#526b80">'+h(table.columns[j])+'</small>'+h(r[j])+'</div>').join("")+'</div>').join("")+'</div></figure>';
}

// RKLB: los seis paneles usan las filas publicadas. Una identidad rota
// deja las tablas disponibles sin dibujar un cruce de períodos incorrecto.
function rocketLabHistory(e,entries){
 if(!["9.4.1","9.4.2","9.4.3"].includes(e.id))return "";
 const [market,scale,op]=["9.4","9.4.1","9.4.2"].map(n=>entries.get(n)?.tables?.[0]?.rows);
 if(market?.length!==21||scale?.length!==7||op?.length!==21)return "";
 const number=s=>typeof s==="string"&&/^[−-]?\d+(,\d+)?$/.test(s)?Number(s.replace("−","-").replace(",",".")):NaN;
 const col=(table,k)=>table.map(r=>number(r[k]));
 const close=(a,b,t=.002)=>Number.isFinite(a)&&Number.isFinite(b)&&Math.abs(a-b)<t;
 for(const [i,r] of market.entries()){
  const [, ,sales,px,shares,cap,debt,cash,ev,ps,es]=r.map(number);
  const x=op[i], [,s,gp,ebit,da,wc,cfo,inv,upper,lower,cf,eg]=x.map(number);
  if(r[0]!==x[0]||r[2]!==x[1]||!(s>0&&px>0&&shares>0&&ev>0)||
     !close(px*shares,cap)||!close(cap+debt-cash,ev)||!close(cap/sales,ps)||!close(ev/sales,es)||
     !close(cfo-inv,cf)||!close(ebit+da-wc,upper)||!close(upper-inv,lower)||
     !(cf<0&&upper<0&&Number.isFinite(gp))||(gp>0?!close(ev/gp,eg):x[11]!=="N/M"))return "";
 }
 if(!scale.every((r,i)=>r[0]===market[i+14][0]&&r[4]===market[i+14][3]&&r.slice(1,5).every(v=>number(v)>0)))return "";
 const colors=["#126a5a","#194e80","#ad4622","#735285","#785212"],fmt=x=>x.toFixed(2).replace(".",",");
 const index=a=>a.map(v=>100*(v/a[0]-1));
 const text=(x,y,t,anchor="middle",size=14)=>'<text x="'+x+'" y="'+y+'" font-size="'+size+'" fill="#1b3956" text-anchor="'+anchor+'">'+h(t)+'</text>';
 function panel(key,title,table,axis,series,right=null,log=false){
  const n=table.length,X=i=>88+(i+.5)*748/n, F=x=>log?Math.log10(x):x;
  const Y=(v,a)=>362-252*(F(v)-F(a[0]))/(F(a[1])-F(a[0]));
  let svg=text(20,29,title,"start",18)+text(902,29,"@IdeaLabES","end",14);
  for(const [j,a] of [axis,right].entries()){
   if(!a)continue;
   svg+=text(j?836:88,93,a[2],j?"end":"start");
   const ticks=log?[1,10,100,1000,10000]:Array.from({length:6},(_,k)=>a[0]+k*(a[1]-a[0])/5);
   for(const v of ticks){
    const y=Y(v,a);
    if(!j)svg+='<path d="M88 '+y+'H836" stroke="'+(v===0?"#8396a9":"#d6e0e7")+'"/>';
    svg+=text(j?847:77,y+5,String(v),j?"start":"end");
   }
  }
  table.forEach((r,i)=>{if(n===7||i%4===0)svg+=text(X(i),390,r[0]);});
  for(const [i,[name,values,style]] of series.entries()){
   const c=colors[i],axisUsed=i&&right?right:axis;
   const lx=24+i*885/series.length;
   svg+='<rect x="'+lx+'" y="51" width="14" height="10" fill="'+c+'"/>'+text(lx+21,61,name,"start");
   const points=[];
   for(const [j,v] of values.entries()){
    if(v===null)continue;
    if(!Number.isFinite(v)||v<axisUsed[0]||v>axisUsed[1])return "";
    const x=X(j),y=Y(v,axisUsed),title='<title>'+h(table[j][0]+" · "+name+" · "+fmt(v))+'</title>';
    if(style==="bar"){
     const w=490/n;
     svg+='<rect x="'+(x-w/2)+'" y="'+y+'" width="'+w+'" height="'+(Y(0,axisUsed)-y)+'" fill="'+c+'" opacity=".72">'+title+'</rect>';
    }else{
     points.push(x+","+y);
     svg+='<circle cx="'+x+'" cy="'+y+'" r="3.6" fill="'+c+'">'+title+'</circle>';
    }
   }
   if(points.length)svg+='<polyline points="'+points.join(" ")+'" fill="none" stroke="'+c+'" stroke-width="2.6"'+(style==="dash"?' stroke-dasharray="6 4"':'')+'/>';
  }
  if(key==="sales_cash_ltm")svg+=text(104,145,"EV/FCF no significativo en los 21 cierres","start");
  return '<div class="thesis-source-table-wrap" tabindex="0" role="region" aria-label="'+h(title)+'"><svg data-rklb-figure="'+key+'" role="img" aria-label="'+h(title)+'" viewBox="0 0 920 410" style="display:block;width:100%;min-width:740px;background:#f6f9fc;font-family:system-ui,sans-serif">'+svg+'</svg></div>';
 }
 const sales=col(market,2),ps=col(market,9),es=col(market,10);
 if(e.id==="9.4.1")return panel("sales_price_indexed","Crecimiento de las ventas y la cotización",market,[-200,1800,"Variación desde 3T21 en %"],[["Ventas LTM",index(sales),"bar"],["Precio",index(col(market,3))],["Ventas por acción",index(sales.map((v,i)=>v/number(market[i][4]))),"dash"]])+
 panel("operating_scale","Cartera, actividad y mercado",scale,[-100,600,"Variación desde 1T25 en %"],["Cartera","Ventas","Bruto","Precio"].map((k,i)=>[k,index(col(scale,i+1)),i===3?"dash":"line"]));
 if(e.id==="9.4.2")return panel("sales_multiple_overlay","Ventas LTM y múltiplos de valoración",market,[0,1000,"M USD"],[["Ventas",sales,"bar"],["P/S",ps],["EV/ventas",es,"dash"]],[0,150,"Veces"])+
 panel("operating_market","Precio pagado por la actividad",op,[1,10000,"Veces · escala logarítmica"],[["EV/ventas",es],["EV/bruto",op.map(r=>r[11]==="N/M"?null:number(r[11]))],["P/S",ps,"dash"]],null,true);
 return panel("sales_cash_ltm","Ventas frente a las dos medidas de caja",market,[0,1000,"M USD"],[["Ventas LTM",sales,"bar"],["EV/normalizado · N/M",[]],["EV/caja · N/M",[]]])+
 panel("operating_conversion","Del beneficio bruto a la caja económica",op,[-200,50,"Margen en % sobre ventas LTM"],[["Bruto",2],["EBIT",3],["Normalizado máx.",8],["FCFF aprox.",9],["Caja",10]].map(([k,j])=>[k,col(op,j).map((v,i)=>100*v/sales[i]),j===10?"dash":"line"]));
}


function rocketLabProgressFigure(e,entries){
 if(e.id.startsWith("9.4."))return rocketLabHistory(e,entries);
 if(!["2.1","3.8","3.15","5.1","8.5.6"].includes(e.id))return rocketLabMatrix(e);
 const ink="#183650",muted="#516982",gold="#ad7927",blue="#236a9a",teal="#14786f",red="#b04441";
 const label=(x,y,s,size=16,color=ink,weight=600,anchor="start")=>
  '<text x="'+x+'" y="'+y+'" font-size="'+size+'" fill="'+color+'" font-weight="'+weight+'" text-anchor="'+anchor+'">'+h(s)+'</text>';
 const rect=(x,y,w,height,c,rx=0)=>'<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+height+'" rx="'+rx+'" fill="'+c+'"/>';
 const number=s=>typeof s==="string"&&/^[−-]?\d+(,\d+)?$/.test(s)?Number(s.replace("−","-").replace(",",".")):NaN;
 const fmt=(n,d=3)=>n.toFixed(d).replace("-", "−").replace(".",",");
 const flow=(x,y,end,z,v,c)=>{
  const m=(x+end)/2;
  return '<path d="M'+x+' '+y+' C'+m+' '+y+' '+m+' '+z+' '+end+' '+z+' v'+v+' C'+m+' '+(z+v)+' '+m+' '+(y+v)+' '+x+' '+(y+v)+' Z" fill="'+c+'" opacity="0.22"/>';
 };
 function panel(id,height,title,sub,content,foot){
  return '<div class="thesis-source-table-wrap" data-rklb-figure="'+id+'" role="region" tabindex="0" aria-label="'+h(title)+'">'+
   '<svg xmlns="http://www.w3.org/2000/svg" style="display:block;width:100%;min-width:730px;height:auto" viewBox="0 0 920 '+height+'" role="img" aria-label="'+h(title+'. '+sub)+'" font-family="system-ui,sans-serif">'+
   rect(0,0,920,height,"#fcfdff")+rect(0,0,920,4,gold)+label(26,37,title,22,ink,740)+label(894,35,"@IdeaLabES",14,gold,710,"end")+
   label(26,64,sub,15,muted,500)+rect(26,81,868,1,"#dce4ec")+content+rect(26,height-44,868,1,"#dce4ec")+
   label(26,height-17,foot,14,muted,500)+'</svg></div>';
 }
 const rows=e.tables[0]?.rows||[],close=(a,b)=>Math.abs(a-b)<0.00001;
 if(e.id==="8.5.6"){
  const series=e.tables.find(t=>t.columns.join("|")==="Periodo|Cartera al cierre|Ventas|Beneficio bruto|Margen bruto %|Flujo operativo|Inversión pagada|Flujo libre|Fuente")?.rows;
  if(series?.length!==7)return "";
  const data=series.map(r=>r.slice(1,8).map(number));
  if(data.some(([book,sales,gross,margin,cfo,capex,fcf],i)=>
    series[i][0]!==["2025Q1","2025Q2","2025Q3","2025Q4","2026Q1","2026Q2","2026Q3"][i]||
    !data[i].every(Number.isFinite)||book<=0||sales<=0||!close(cfo-capex,fcf)||Math.abs(100*gross/sales-margin)>.00501))return "";
  let body="";
  for(const [j,name,top,color] of [[0,"Cartera al cierre",98,blue],[1,"Ventas del trimestre",282,teal],[6,"Flujo libre de caja",466,red]]){
   const values=data.map(r=>r[j]),min=Math.min(0,...values),max=Math.max(0,...values),scale=90/(max-min||1);
   const zero=top+43+max*scale;
   body+=label(26,top+14,name,17,ink,710)+label(894,top+14,"M USD",14,muted,500,"end");
   body+=rect(26,zero,868,1,"#9ab0c1");
   values.forEach((v,i)=>{
    const x=94+i*122,y=zero-v*scale;
    body+=rect(x-31,Math.min(y,zero),62,Math.abs(v*scale),v<0?red:color,2)+
     label(x,v<0?y+17:y-7,fmt(v,1),14,ink,620,"middle")+label(x,top+170,series[i][0].replace(/^(....)Q(.)$/,"$2T $1"),13,muted,540,"middle");
   });
  }
  return panel("operating_kpis",705,"Pedidos, actividad y caja","Siete trimestres · Cada panel parte de cero y utiliza una escala propia.",body,
   "10-Q y 10-K de Rocket Lab · Cartera al cierre y flujos del trimestre. El cuadro anterior conserva los importes completos.");
 }
 if(e.id==="2.1"){
  if(rows.length!==4||!e.tables[0].title.includes("9M 2026")||rows.map(r=>r[1]).join("|")!=="Launch Services|Space Systems|Productos|Servicios")return "";
  const [l,s,p,v]=rows.map(r=>number(r[2])),total=l+s;
  if(![l,s,p,v].every(n=>Number.isFinite(n)&&n>0)||!close(s,p+v)||!rows.every(r=>fmt(100*number(r[2])/total,2)+" %"===r[3]))return "";
  const k=199/total,a=l*k,b=p*k,c=v*k,sy=175+a;
  const item=(x,y,name,value,color)=>label(x,y,name,16,ink,650)+label(x,y+24,fmt(value),18,color,760);
  return panel("business_sankey",485,"Cómo factura Rocket Lab","9M 2026 · M USD  /  Clientes comerciales e institucionales. Anchura proporcional a las ventas.",
   label(26,111,"ACTIVIDAD",13,muted,720)+label(411,111,"SEGMENTO",13,muted,720)+label(775,111,"GRUPO",13,muted,720)+
   flow(195,142,395,142,a,blue)+flow(195,sy,395,sy,b,teal)+flow(195,sy+b+35,395,sy+b,c,gold)+
   flow(406,142,751,163,a,blue)+flow(406,sy,751,163+a,b+c,teal)+
   rect(185,142,10,a,blue)+rect(185,sy,10,b,teal)+rect(185,sy+b+35,10,c,gold)+
   rect(395,142,11,a,blue)+rect(395,sy,11,b+c,teal)+rect(751,163,11,199,ink)+
   item(26,157,"Lanzamientos",l,blue)+item(26,sy+b/2-7,"Productos",p,teal)+item(26,sy+b+31,"Servicios",v,gold)+
   item(438,158,"Launch Services",l,blue)+item(438,sy+(b+c)/2-7,"Space Systems",s,teal)+
   item(776,251,"Ingresos",total,ink),
   "Q326 · Los productos y servicios se incluyen en Space Systems. El importe por cliente no está desglosado.");
 }
 if(e.id==="5.1"){
  if(rows.length!==10||e.tables[0].title!=="Puente de resultados GAAP · 9M 2026"||rows.map(r=>r[0]).join("|")!=="Ingresos|Coste de ventas|Beneficio bruto|I+D|SG&A|EBIT|Otros ingresos netos|Pérdida antes de impuestos|Impuesto|Pérdida neta")return "";
  const xs=rows.map(r=>number(r[1])),[sales,cost,gp,rd,ga,ebit,other,pretax,tax,net]=xs;
  if(!xs.every(Number.isFinite)||sales<=0||gp<=0||cost>=0||rd>=0||ga>=0||ebit>=0||net>=0||
     !close(sales+cost,gp)||!close(gp+rd+ga,ebit)||!close(ebit+other,pretax)||!close(pretax+tax,net))return "";
  const k=175/sales,a=-cost*k,b=gp*k,c=-ebit*k,d=-rd*k,f=-ga*k;
  const item=(x,y,name,value,color)=>label(x,y,name,16,ink,650)+label(x,y+23,fmt(value),18,color,750);
  const bridge=[["EBIT",ebit],["Otros netos",other],["Antes de impuestos",pretax],["Impuesto",tax],["Resultado neto",net]];
  return panel("income_sankey",545,"Del ingreso al resultado neto","9M 2026 · M USD  /  Bandas proporcionales a importes absolutos. El rojo identifica la pérdida operativa.",
   flow(156,139,356,106,a,gold)+flow(156,139+a,356,252,b,teal)+flow(366,252,605,240,b,teal)+
   flow(366,353,605,240+b,c,red)+flow(615,240,758,220,d,blue)+flow(615,240+d,758,220+d+39,f,blue)+
   rect(146,139,10,a+b,ink)+rect(356,106,10,a,gold)+rect(356,252,10,b,teal)+rect(356,353,10,c,red)+
   rect(605,240,10,b+c,ink)+rect(758,220,10,d,blue)+rect(758,220+d+39,10,f,blue)+
   item(26,207,"Ingresos",sales,ink)+item(381,151,"Coste de ventas",cost,gold)+
   item(386,273,"Beneficio bruto",gp,teal)+
   item(386,372,"Déficit operativo",ebit,red)+
   item(568,177,"Gastos operativos",rd+ga,ink)+item(782,239,"I+D",rd,blue)+item(782,340,"SG&A",ga,blue)+
   rect(26,425,868,64,"#edf3f7",6)+bridge.map(([name,value],i)=>label(42+i*172,448,name,14,muted,600)+
     label(42+i*172,474,(value>0?"+":"")+fmt(value),18,value<0?red:teal,740)).join(""),
   "Q326 · El déficit mide cuánto superan los gastos operativos al beneficio bruto. No representa una entrada de caja.");
 }
 if(e.id==="3.8"){
  const t=e.tables[1];
  if(t?.rows.length!==3||t.columns.slice(1,6).join("/")!=="2021/2022/2023/2024/2025")return "";
  const groups=t.rows.map(r=>r.slice(1,6).map(number));
  if(!groups.every(a=>a.length===5&&a.every(v=>Number.isFinite(v)&&v>0)))return "";
  const colors=[blue,teal,gold],indices=groups.map(a=>a.map(v=>v*100/a[0]));
  const x=i=>84+141*i,high=Math.ceil(Math.max(...indices.flat())/25)*25,low=0,y=v=>334-(v-low)/(high-low)*206;
  return panel("industry_trend",429,"Evolución de la industria satelital","Mundo · Índice de ingresos nominales, 2021 = 100  /  Cada punto compara el año con su propia base de 2021.",
   [0,50,100,150,200].filter(v=>v<=high).map(v=>rect(77,y(v),580,1,v===100?"#9daebd":"#dee6ed")+label(60,y(v)+5,v,14,muted,500,"end")).join("")+
   t.columns.slice(1,6).map((v,i)=>label(x(i),362,v,15,muted,570,"middle")).join("")+
   indices.map((a,i)=>'<polyline points="'+a.map((v,j)=>x(j)+','+y(v)).join(" ")+'" fill="none" stroke="'+colors[i]+'" stroke-width="3"/>'+
    a.map((v,j)=>'<circle cx="'+x(j)+'" cy="'+y(v)+'" r="4.5" fill="'+colors[i]+'"/>').join("")+
    label(673,y(a[4])+5,t.rows[i][0]+" · "+fmt(a[4],1),16,colors[i],700)).join(""),
   "SIA22–SIA26 · El índice se calcula como ventas de cada año / ventas de 2021 × 100. Las magnitudes se detallan debajo.");
 }
 if(e.id==="3.15"){
  if(rows.length!==7||rows[1][1]!=="Rocket Lab"||rows[6][1]!=="Rocket Lab")return "";
  const bars=rows.map(r=>number(r[4])),labels=rows.map(r=>r[1]);
  if(!bars.every(n=>Number.isFinite(n)&&n>=0))return "";
  const sums=[bars.slice(0,4),bars.slice(4)].map(a=>a.reduce((s,n)=>s+n,0));
  if(sums.some(v=>!v)||!bars.every((v,i)=>fmt(100*v/sums[+(i>=4)],2)+" %"===rows[i][5]))return "";
  return panel("market_share",518,"Contratos principales en dos convocatorias","SDA · Porcentaje del valor potencial de cada convocatoria. La escala de las barras va del 0 al 100 %.",
   label(26,112,"DICIEMBRE 2025  /  TRKT3",14,muted,720)+label(26,316,"JULIO 2026  /  AMDT3",14,muted,720)+
   bars.map((v,i)=>{
    const y=145+i*39+(i>=4?48:0),c=labels[i]==="Rocket Lab"?teal:blue;
    return label(26,y,labels[i],16,ink,610)+rect(208,y-14,465,16,"#e8eef4",3)+rect(208,y-14,465*v/sums[+(i>=4)],16,c,3)+
     label(768,y,rows[i][5],16,c,700,"end")+label(895,y,rows[i][4]+" M USD",15,muted,530,"end");
   }).join(""),
   "SDA y SDA2 · Se excluyen subcontratos y se conserva la cifra del comprador. Las rondas tienen alcance y tamaño distintos.");
 }
 return "";
}
function renderEpigraphProgress(record,full,officialDocuments,printing){
 if(printing)throw Error("La tesis en construcción es exclusivamente web; PDF y modelo final pendientes.");
 const entries=new Map(full.epigraphs.map(e=>[e.id,e]));
 const sources=new Map(full.evidence_sources.map(s=>[s.id,s]));
 const filled=full.epigraphs.filter(e=>e.id.split(".").length===2).length;
 const developed=full.epigraphs.filter(e=>e.id.split(".").length===2&&e.status==="developed").length;
 const gates=Number(full.gate_status[0]),active="G0"+(gates+1);
 const chapters=THESIS_FRAMEWORK.sections;
 const count=Object.values(THESIS_FRAMEWORK.subsections).flat().length;
 const details=e=>e?'<p class="thesis-report-muted"><strong>'+(e.status==="developed"?"Redacción disponible":"En desarrollo")+'</strong> · Contenido provisional, no certificación del epígrafe.</p>'+
 reportCopy(e.body)+e.tables.map(progressiveTable).join("")+(full.ticker==="RKLB"?rocketLabProgressFigure(e,entries):"")+
 '<p class="thesis-report-muted">Fuentes: '+e.refs.map(id=>'<a href="'+h(sources.get(id).url)+'" target="_blank" rel="noopener noreferrer" title="'+h(sources.get(id).locator)+'">['+h(id)+'] '+h(sources.get(id).title)+'</a>').join(" · ")+'</p>':
 '<p class="thesis-report-muted">Pendiente de desarrollo.</p>';
 const nav=chapters.map(([id,title],i)=>'<a href="#report-'+id+'">'+(i+1)+'. '+h(title)+'</a>').join("");
 const cover='<header class="thesis-report-cover"><div class="thesis-report-topline"><span class="thesis-report-brand">IDEA LAB / MIDAS</span><div class="thesis-report-actions"><a class="thesis-report-back" href="./index.html?view=theses">← Seguimiento</a></div></div>'+
 '<p class="thesis-report-kicker">'+h([record.market,record.theme].filter(Boolean).join(" · "))+'</p><h1>'+h(record.company||record.ticker)+' <em>'+h(record.ticker)+'</em></h1>'+
 '<p class="thesis-report-subhead"><strong>TESIS EN CONSTRUCCIÓN · EDICIÓN PROVISIONAL WEB</strong> · '+h(formatDate(full.document_date))+'</p></header>';
 const progress='<div class="thesis-report-kpis">'+stat("Puertas ratificadas",h(full.gate_status),active+" en curso")+stat("Epígrafes con contenido",filled+"/"+count,developed+" con redacción disponible; "+(filled-developed)+" en desarrollo")+stat("Valoración y entregables","Pendientes","PDF y plantilla final en G05")+'</div>'+
 '<p class="thesis-scaffold-note">Publicación progresiva autorizada: los apartados disponibles conservan sus fuentes, fechas y reservas. La presencia de texto no acredita la cobertura íntegra de tablas, gráficas ni controles. No hay conclusión de inversión ni precios objetivo aprobados. Los epígrafes pendientes permanecen visibles.</p>';
 const body=chapters.map(([id,title],i)=>{
  const sub=THESIS_FRAMEWORK.subsections[id].map((name,j)=>{
   const n=(i+1)+"."+(j+1),key=n.replaceAll(".","-"),e=entries.get(n);
   const nested=outlineItems(n,id=>details(entries.get(id)));
   return '<div class="thesis-pending-epigraph" data-epigraph-progress="'+(e?h(e.status):"pending")+'"><h3 id="sub-'+key+'" data-canonical-epigraph="'+key+'">'+n+'. '+h(name)+'</h3>'+details(e)+nested+'</div>';
  }).join("");
  return sec(id,(i+1)+". "+title,sub+(id==="monitoring"?evidenceList(full):""));
 }).join("");
 return '<article class="thesis-report" data-thesis="'+h(record.ticker)+'" data-thesis-skeleton="'+THESIS_FRAMEWORK.version+'" data-progressive-thesis="true" lang="es">'+cover+progress+
 renderThesisDocumentArchive(record.ticker,officialDocuments)+'<nav class="thesis-report-nav" aria-label="Apartados del informe">'+nav+'</nav>'+body+
 '<footer class="thesis-report-footer">IDEA LAB · MIDAS · Investigación provisional · No es asesoramiento financiero</footer></article>';
}

export function verifyProvisionalReports(doc,records,canonical){
 if(!doc||doc.schema!=="midas_provisional_web_reports_v1"||!Array.isArray(doc.reports)||doc.reports.length>25)throw Error("Catálogo provisional inválido");
 const out=new Map(),rows=new Map(records.map(r=>[r.ticker,r]));
 for(const r of doc.reports){
  const row=rows.get(r?.ticker),fields=["bearTarget","baseTarget","bullTarget","bearCagr","baseCagr","bullCagr","priceFor15"];
  if(r?.format===EPIGRAPH_PROGRESS_FORMAT){
   if(!row||out.has(r.ticker)||canonical.has(r.ticker))throw Error("Identidad provisional inválida");
   out.set(r.ticker,verifyEpigraphProgress(r,row));continue;
  }
  if(!row||out.has(r.ticker)||canonical.has(r.ticker)||r.publication_gate!=="pending"||r.gate_status!=="2/5"||!row.thesisStatus.includes("PROVISIONAL")||fields.some(k=>row[k]!==null)||typeof r.source_text!=="string"||r.source_text.length<500||r.source_text.length>20000||/https?:\/\/|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|\bpersonal_[a-z0-9_]+/i.test(JSON.stringify(r)))throw Error("Informe provisional inseguro: "+(r?.ticker||"?"));
  out.set(r.ticker,r);
 }
 return out;
}
function formatDate(value){
 if(!value)return "";
 return /^\d{4}-\d{2}-\d{2}$/.test(value)?value.split("-").reverse().join("/"):value;
}
function documentDate(label,date){
 return date?' · '+label+' <time datetime="'+h(date)+'">'+h(formatDate(date))+'</time>':"";
}
function scenarioRows(record){
 const rows=[["Bajista",record.bearTarget,record.bearCagr],["Central",record.baseTarget,record.baseCagr],["Alcista",record.bullTarget,record.bullCagr]];
 return rows.some(([,target])=>valid(target))?rows:rows.filter(([,target,rate])=>valid(target)||valid(rate));
}
function valuationBody(record,editorial,historicalReview=false){
 const cases=scenarioRows(record);
 const hasTargets=cases.some(([,target])=>valid(target));
 const implied=record.targetBasis==="implied_from_cagr";
 const explanation=editorial?.valuation?reportCopy(editorial.valuation):"";
 if(!cases.length)return explanation+'<p class="thesis-report-muted">El expediente público carece de precios objetivo y tasas anuales acreditadas para 2031.</p>';
 const table='<table class="thesis-report-table"><thead><tr><th scope="col">Escenario</th>'+
  (hasTargets?'<th scope="col">'+(implied?'Precio implícito':'Objetivo')+' por acción · ejercicio 2031</th>':'')+
  '<th scope="col">Tasa anual del escenario</th></tr></thead><tbody>'+
  cases.map(([name,target,rate])=>'<tr><th scope="row">'+name+'</th>'+
   (hasTargets?'<td>'+money(target,record.currency)+'</td>':'')+'<td>'+pct(rate)+'</td></tr>').join("")+'</tbody></table>';
 if(!hasTargets)return explanation+'<h3>Tasas recuperadas del estudio histórico</h3>'+table;
 return explanation+(historicalReview?'<p class="thesis-report-decision">Valoración histórica bajo revisión. Esta tabla conserva las hipótesis de octubre y su referencia de 241,05 USD del 08/10/2026. La revisión crítica, los cálculos y las pruebas de pérdida de capital se desarrollan a continuación. El escenario denominado bajista en aquel estudio no constituye un suelo de valoración.</p>':'')+'<p>La tasa anual compuesta (CAGR) expresa el cambio del precio como un ritmo anual equivalente entre la referencia histórica y el objetivo. Los escenarios representan hipótesis del estudio.</p>'+
  '<h3>'+(historicalReview?'Escenarios históricos de octubre de 2026':implied?'Precios implícitos para 2031':'Comparación de objetivos a 2031')+'</h3>'+
  '<div class="thesis-report-scenario-grid">'+table+'<div class="thesis-report-chartbox" tabindex="0" role="region" aria-label="Gráfico de precios objetivo">'+scenarioPlot(record)+'</div></div>'+
  (!historicalReview&&cases.every(([,target])=>valid(target))?'<h3>Lectura visual de la valoración</h3>'+renderExplanatoryCharts(record):"")+
  (!historicalReview&&valid(record.baseTarget)?'<h3>Umbrales de entrada '+(record.targetDate?'hasta '+h(formatDate(record.targetDate)):'a cinco años')+'</h3>'+entries(record)+
   (record.targetDate?'<p class="thesis-report-muted">Horizonte desde '+h(formatDate(record.referenceDate))+' hasta '+h(formatDate(record.targetDate))+': '+fmt(valuationHorizonYears(record),4)+' años, calculados como días naturales / 365,25.</p>':'')+
   '<p class="thesis-report-muted">El umbral indica qué precio de partida daría la tasa anual indicada si se alcanza el objetivo central. El umbral del 15 % procede del expediente cuando está documentado. Los demás son cálculos ilustrativos.</p>':'');
}
function evidenceList(full){
 const sources=full?.evidence_sources||[];
 if(!sources.length)return "";
 return '<h3>Fuentes y localizadores verificables</h3><div class="thesis-evidence-sources">'+sources.map(s=>'<p class="thesis-source-paragraph" id="report-source-'+h(s.id)+'"><strong>['+h(s.id)+']</strong> <a href="'+h(s.url)+'" target="_blank" rel="noopener noreferrer">'+h(s.title)+'</a>. '+h(currentThesisProse(full.ticker,s.locator))+'</p>').join("")+'</div>';
}
function editorialList(items,source,title){
 return items?'<ul class="thesis-editorial-list">'+items.map(item=>'<li>'+h(item)+'</li>').join("")+'</ul>':renderFocusList(source,title);
}

// The visible outline is not a research certificate.
function pendingChapterOutline(id,chapter,body,legacyResearch){
 const planned=legacyResearch?"Pendiente de integrar y revisar en este epígrafe del marco vigente.":"Pendiente de análisis.";
 const sub=THESIS_FRAMEWORK.subsections[id].map((title,i)=>{
  const key=(chapter+1)+"-"+(i+1),label=(chapter+1)+"."+(i+1);
  const nested=outlineItems(label,()=>'<p class="thesis-report-muted">'+planned+'</p>');
  return '<div class="thesis-pending-epigraph"><h3 id="sub-'+key+'" data-canonical-epigraph="'+key+'">'+label+'. '+h(title)+'</h3><p class="thesis-report-muted">'+planned+'</p>'+nested+'</div>';
 }).join("");
 return (body?'<div class="thesis-available-content"><strong>'+(legacyResearch?"Contenido disponible de la edición anterior · sin nueva certificación":"Información disponible · no equivale a un dictamen")+'</strong>'+body+'</div>':"")+sub;
}

export function renderThesisReport(record,full=null,financial=null,financialPeriod=null,officialDocuments=[],printing=false){
 if(!record||!tickerPattern.test(record.ticker||""))return '<p class="thesis-report-muted">No existe informe para el ticker solicitado.</p>';
 if(full?.format===EPIGRAPH_PROGRESS_FORMAT)return renderEpigraphProgress(record,full,officialDocuments,printing);
 const approved=full?.publication_gate==="approved"&&typeof full?.source_text==="string"&&full.source_text.length>500;
 const provisional=full?.publication_gate==="pending"&&full?.gate_status==="2/5"&&typeof full?.source_text==="string";
 if(approved&&!(record.ticker==="HIMS"&&full.version?.includes("QA11")))record=reviseRecord94(record);
 const editorial=record.editorial;
 const historicalReview=isValuationUnderReview(record)||full?.valuation_presentation==="historical_under_review";
 const ownerAuthorized=approved&&full?.research_standard?.status==="owner_authorized_uncertified";
 const status=ownerAuthorized?"PUBLICACIÓN AUTORIZADA POR REVISOR HUMANO · CERTIFICACIÓN PENDIENTE":approved?"TESIS DE INVERSIÓN · CONTENIDO INTEGRADO":provisional?"INFORME PROVISIONAL · 2/5 VALIDACIONES CON RESERVAS":editorial?"FICHA DOCUMENTAL · ESTUDIO HISTÓRICO":"FICHA DOCUMENTAL · INVESTIGACIÓN ABIERTA";
 const chunks=(approved||provisional)?partitionThesisResearch(full):[];
 const source=id=>integratedSource(full,record,chunks,id);
 const reviewedSections=thesisSectionsFor(full);
 const scaffold=!printing&&!hasMigratedLayout(full);
 const activeSections=scaffold?THESIS_SECTIONS.map(([id,title],i)=>[id,(i+1)+'. '+title]):reviewedSections;
 const nav=activeSections.map(([id,name])=>'<a href="#report-'+id+'">'+h(name)+'</a>').join("");
 const studyDate=historicalReview?(full?.document_date||record.lastReview||record.studyDate):record.studyDate;
 const dates=studyDate?'Fecha de realización: <time datetime="'+h(studyDate)+'">'+h(formatDate(studyDate))+'</time>':"Fecha de realización no documentada";
 const cover='<header class="thesis-report-cover"><div class="thesis-report-topline"><span class="thesis-report-brand">IDEA LAB / MIDAS</span><div class="thesis-report-actions"><a class="thesis-report-back" href="./index.html?view=theses">← Seguimiento</a>'+renderThesisDownloads(record.ticker)+'</div></div>'+
 '<p class="thesis-report-kicker">'+h([record.market,record.theme].filter(Boolean).join(" · "))+'</p>'+
 '<h1>'+h(record.company||record.ticker)+' <em>'+h(record.ticker)+'</em></h1>'+
 '<p class="thesis-report-subhead">'+dates+'</p>'+(ownerAuthorized?'<p class="thesis-report-subhead"><strong>Publicación autorizada por el revisor humano propietario.</strong> Conciliación de autor completada; certificación íntegra del estándar de las cinco puertas y registro formal de operandos pendientes.</p>':'')+'</header>';
 const metrics=(historicalReview?[
  [full?.verdict,"Dictamen",h(full?.verdict)],
  [valid(record.currentClose),"Cierre de referencia de la revisión",money(record.currentClose,record.currency),formatDate(record.currentCloseDate)],
  [true,"Estado de la valoración","Bajo revisión","Los escenarios de octubre se conservan como históricos"]
 ]:[
  [full?.verdict,"Dictamen",h(full?.verdict)],
  [valid(record.referencePrice),"Precio de referencia",money(record.referencePrice,record.currency),formatDate(record.referenceDate||record.priceDate)],
  [valid(record.baseTarget),record.targetBasis==="implied_from_cagr"?"Precio central implícito · ejercicio 2031":"Objetivo central · ejercicio 2031",money(record.baseTarget,record.currency)],
  [valid(record.baseTarget)&&valid(record.baseCagr),"Tasa anual central",pct(record.baseCagr)],
  [valid(record.priceFor15),"Entrada teórica para 15 % anual",money(record.priceFor15,record.currency)]
 ]).filter(([available])=>available).map(([,label,value,detail])=>stat(label,value,detail)).join("");
 const summaryText=editorial?.opening||record.summary||record.businessActivity;
 const summarySource=source("summary");
 const snapshot=(summarySource?(metrics?'<div class="thesis-report-kpis">'+metrics+'</div>':'')+summarySource:
  '<div class="thesis-report-lead">'+paragraphs(summaryText)+'</div>'+(metrics?'<div class="thesis-report-kpis">'+metrics+'</div>':''));
 const businessSource=source("business"),financialSource=source("financial"),managementSource=source("management");
 const businessText=[record.businessActivity!==summaryText&&!full?.source_text?.includes(record.businessActivity||"")?record.businessActivity:null,!businessSource?editorial?.business:null].filter(Boolean).join("\n\n");
 const business=(businessText?reportCopy(businessText):"")+businessSource;
 const competition=source("competition")||'<p class="thesis-report-muted">La comparación nominal de competidores no está desarrollada en un capítulo propio de esta edición. Las referencias históricas que existan se conservan en su contexto; queda pendiente la revisión completa de posición competitiva.</p>';
 const calculations=source("calculations")||'<p class="thesis-report-muted">Esta edición todavía no publica un registro íntegro que enlace cada cifra con su fuente, hipótesis o fórmula y todos sus inputs. Los cálculos históricos existentes se conservan en Valoración; la trazabilidad completa del estándar vigente está pendiente de revisión.</p>';
 const financialBody=renderFinancialSankey(financial,financialPeriod)+(financialSource||(editorial?.financial?reportCopy(editorial.financial):""));
 const drivers=source("drivers")||editorialList(editorial?.drivers,full?.drivers||record.drivers,"Catalizadores documentados");
 const risks=source("risks")||editorialList(editorial?.risks,full?.risks||record.risks,"Riesgos documentados");
 const valuationSource=source("valuation");
 const monitoringSource=source("monitoring");
 const monitoring=(monitoringSource||(editorial?.monitoring?reportCopy(editorial.monitoring):""))+evidenceList(full)+
  '<p class="thesis-report-muted"><a href="https://github.com/idealab2026/laboratorio-cuantitativo/blob/main/docs/THESIS_RESEARCH_PROTOCOL.md" target="_blank" rel="noopener noreferrer">Guía de análisis y cinco puertas</a> · <a href="https://github.com/idealab2026/laboratorio-cuantitativo/blob/main/docs/THESIS_REPORT_STANDARD.md" target="_blank" rel="noopener noreferrer">Estructura y trazabilidad obligatorias</a>. '+(full?.research_standard?.status==="reviewed_with_exceptions"?'Edición revisada conforme al estándar de 08/12/2026, con las limitaciones expuestas en el informe.':'La validación histórica conserva su alcance original; esta edición no acredita todavía el cumplimiento íntegro del estándar de 08/12/2026.')+'</p>'+
  paragraphs(record.earningsRecord||"Resultados pendientes")+
  '<p class="thesis-report-muted">Estado documental · '+h([status,full?.ticker==="HIMS"?null:full?.version].filter(Boolean).join(" · "))+'</p>'+
  (!approved&&!provisional?'<p class="thesis-report-muted">El informe íntegro no está disponible en la edición pública. Esta tesis recoge únicamente la evidencia publicada y las preguntas abiertas.</p>':'');
 const conclusion=(source("conclusion")||(editorial?.conclusion?'<div class="thesis-report-decision">'+reportCopy(editorial.conclusion)+'</div>':
  '<p>La investigación sigue abierta. El archivo público no aporta una conclusión definitiva para este emisor.</p>'))+
  '<p class="thesis-report-muted">Estado registrado · '+h(record.thesisStatus||"Pendiente")+'</p>';
 const bodies={
   summary:snapshot,
   business:business||'<p class="thesis-report-muted">El desarrollo del negocio y su posición competitiva sigue pendiente en el expediente público.</p>',
   competition,
   internal:source("internal")||'<p class="thesis-report-muted">Análisis interno pendiente de investigación documentada.</p>',
   financial:financialBody,
   management:managementSource||'<p class="thesis-report-muted">Aún no documentado en el expediente publicado.</p>',
   strategy:source("strategy")||'<p class="thesis-report-muted">Síntesis DAFO y CAME pendiente de investigación documentada.</p>',
   drivers,
   valuation:(approved?notice94(record.ticker):"")+valuationBody(record,valuationSource?null:editorial,historicalReview)+valuationSource+(hasMigratedLayout(full)?"":renderCashReview(record.ticker)),
   calculations,risks,monitoring,conclusion:conclusion+revisionHistory(full)
  };
 const archive=renderThesisDocumentArchive(record.ticker,officialDocuments);
 const framework=full?.framework_version===THESIS_FRAMEWORK.version?' data-thesis-framework="'+THESIS_FRAMEWORK.version+'" lang="es"':scaffold?' data-thesis-skeleton="'+THESIS_FRAMEWORK.version+'" lang="es"':"";
 return '<article class="thesis-report" data-thesis="'+h(record.ticker)+'"'+framework+'>'+cover+(printing?archive:archive94(record.ticker,archive))+'<nav class="thesis-report-nav" aria-label="Apartados del informe">'+nav+'</nav>'+
 (scaffold?'<p class="thesis-scaffold-note"><strong>Marco de lectura '+THESIS_FRAMEWORK.version+' · 13 capítulos y 99 epígrafes.</strong> '+h(record.thesisStatus||"Investigación pendiente")+'. Mostrar la estructura no acredita una revisión. El contenido disponible conserva su alcance y las lagunas se identifican explícitamente.</p>':"")+
 activeSections.map(([id,title],i)=>{const body=(approved&&["summary","conclusion"].includes(id)?notice94(record.ticker):"")+bodies[id];return sec(id,title,scaffold?pendingChapterOutline(id,i,body,approved||provisional||!!editorial):body)}).join("")+
 '<footer class="thesis-report-footer">IDEA LAB · MIDAS · Investigación histórica · Edición pública · No es asesoramiento financiero</footer></article>';
}

// Keep a long formula or identifier on the line the browser chose. If it
// stretched the previous spaces past one em, end just that line naturally.
// Read geometry first, then insert breaks backwards so offsets stay valid.
export function fitTechnicalProse(root){
 if(!root || !root.isConnected)return;
 const reset=new Set();
 for(const br of root.querySelectorAll("br.thesis-prose-wrap")){
  reset.add(br.parentNode);
  br.remove();
 }
 for(const p of reset)p.normalize();
 if(window.matchMedia("print").matches)return;
 const breaks=[],range=document.createRange();
 for(const p of root.querySelectorAll("p:has(math,code,.math-value,.source-id),p.technical-note")){
  if(!p.getClientRects().length || getComputedStyle(p).textAlign!=="justify")continue;
  if(!p.matches(".technical-note,:has(math,code,.math-value)") &&
     ![...p.querySelectorAll(".source-id")].some(id=>id.textContent.length>12))continue;
  const limit=parseFloat(getComputedStyle(p).fontSize)*1.15;
  let end=0,loose=false;
  function observe(boxes,node,offset){
   const box=boxes[0];
   if(!box?.width)return;
   if(box.left<end-1){
    if(loose)breaks.push([node,offset]);
    loose=false;
   }else if(end && box.left-end>limit)loose=true;
   end=boxes[boxes.length-1].right;
   if(boxes.length>1)loose=false;
  }
  for(const node of p.childNodes){
   if(node.nodeType===Node.TEXT_NODE){
    for(const token of node.data.matchAll(/\S+/gu)){
     range.setStart(node,token.index);
     range.setEnd(node,token.index+token[0].length);
     observe(range.getClientRects(),node,token.index);
    }
   }else if(node.nodeType===Node.ELEMENT_NODE){
    if(node.matches(".source-links,.latex-equation")){end=0;loose=false;continue}
    observe(node.getClientRects(),node,0);
   }
  }
 }
 for(const [node,offset] of breaks.reverse()){
  const br=document.createElement("br");
  br.className="thesis-prose-wrap";
  (offset?node.splitText(offset):node).before(br);
 }
}
