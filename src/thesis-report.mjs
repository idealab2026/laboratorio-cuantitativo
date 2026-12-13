import {renderThesisLatex} from "./thesis-latex.mjs?v=8409af78cfed";
import {renderThesisDocumentArchive,valuationHorizonYears,isValuationUnderReview} from "./public-theses.mjs?v=abb588e74ed9";
import {renderCanonicalSource,renderExplanatoryCharts,renderFocusList} from "./thesis-insights.mjs?v=47da9562bffb";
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
  "version": "2026-12-11.1",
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
      "revenue_growth",
      "financial",
      "Evolución de ingresos y crecimiento interanual",
      "Evolución histórica de ingresos y beneficios",
      "Barras y línea en paneles",
      "Ventas nominales y crecimiento interanual, cinco a diez ejercicios y últimos trimestres disponibles."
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
      "per_share",
      "financial",
      "Evolución del BPA y FCF por acción",
      "Dilución y evolución del beneficio por acción",
      "Líneas",
      "BPA diluido y FCF por acción, histórico comparable y ajustado por splits."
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
      "scenario_fundamentals",
      "valuation",
      "Proyección de ingresos, márgenes y FCF por escenario a cinco años",
      "Proyecciones financieras a cinco años",
      "Líneas por escenario",
      "Ingresos, margen EBIT y FCF, un panel por magnitud; observar frontera histórico/proyección."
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
      "sales_price_indexed",
      "valuation",
      "Ventas LTM frente a cotización indexada",
      "Análisis histórico de múltiplos",
      "Barras de ventas y línea de precio, eje porcentual común",
      "Cinco años, frecuencia trimestral, base 0 % común; cierres ajustados por splits, sin dividendos. Datos conocidos a cada fecha, fechas de publicación y de mercado; no unir datos futuros ni rellenar huecos."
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
      "scenario_targets",
      "valuation",
      "Precios objetivo y CAGR de los escenarios bajista, central y alcista",
      "Precios objetivos y CAGR",
      "Barras horizontales",
      "Precios objetivo Bear/Base/Bull, referencia y CAGR; sin mezclar escalas."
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
      "scenario_total_return",
      "valuation",
      "Rentabilidad acumulada por escenario",
      "Precios objetivos y CAGR",
      "Barras divergentes",
      "Retorno acumulado por escenario y horizonte; distinguir precio y total return."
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
      "valuation_sensitivity",
      "valuation",
      "Sensibilidad de la valoración a las hipótesis y al múltiplo de salida",
      "Análisis de sensibilidad",
      "Mapa de calor y tornado",
      "Precio o CAGR en rejilla de múltiplo y métrica; DCF WACC/g y variables materiales."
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
        "Acciones diluidas"
      ],
      "Cinco ejercicios por escenario; conciliación de FCF y financiación."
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
      "multiple_valuation",
      "valuation",
      "Puente IDC y valoración por múltiplos",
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
      "Matriz de múltiplo/métrica terminal; WACC/g para DCF y variables operativas o financiación materiales."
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
        "R²",
        "Intervalo de confianza del alfa",
        "Fuente"
      ],
      "Ventana objetivo cinco años, retornos mensuales coincidentes, dividendos y splits; índice principal de mercado y contraste sectorial; mínimo 36 meses para regresión, tasa libre de riesgo compatible; no confundir exceso con alfa."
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
  ]
});
export const THESIS_SECTIONS=THESIS_FRAMEWORK.sections;
// The previous catalogue used identical chapter/subheading layout. Preserve reading historical reports without granting current compliance.
const hasMigratedLayout=full=>["2026-12-08.3",THESIS_FRAMEWORK.version].includes(full?.framework_version);
// Public metadata only. Authorization is enforced by Drive on each file.
export const THESIS_DOWNLOADS = Object.freeze({
 "6268":{"pdf":{"id":"1OOigM_9SPJx34dgokwiJE_n1wuw-pPph","sha256":"4cb01c6c2acc58ae8bcddfae7bb0efe6c82dba93ab965445e06fc0a78a236af0","bytes":60266}},
 "6324":{"pdf":{"id":"1WSl_hD2X3MzgcEB5JLSP-46YbfbCWVwq","sha256":"3a9657a16c39bf1d597571a1e137d836d7e54250a603c16b0a4b4a050227a4c9","bytes":67017}},
 "ACS.MC":{"pdf":{"id":"1Z40R0SJxRDoTH3zyA7g9ONuy7Y34oR8t","sha256":"4e487428f37dc01ba3d43626a3356ff63e9c871ab751679d6d7a9a9bc0710e09","bytes":54765}},
 "ADBE":{"pdf":{"id":"117wPhL-YRl1KVgxPUiramk1HCWj5TGCy","sha256":"ec7a6b6d643976269a254c617e79a39a5951f39ca14508ade3b6e9ffb8d57d75","bytes":1481489},"xlsx":{"id":"1kwPe69L6fRPxL4fx90OQhcCiB_BK_0O_","sha256":"915fd93e0a9a74ffc9913814f0832b527b9255fcc298dbbaf3dc6b64d6f00383","bytes":24624}},
 "AEP":{"pdf":{"id":"1Z-ooQHZBwQ4dyA23OGcxV6l0LJY22LuR","sha256":"bad44671c61d00a5722517ac911376ea61c6a55379908aa6260af9563238ba16","bytes":50899}},
 "AMZN":{"pdf":{"id":"1xznjyKkZ20MD46-fOUSiqQR79lk85LNB","sha256":"3987aad131c001ee59e5e01394b227855a936fc234980d046a6ef1616868b64f","bytes":54897}},
 "ASTS":{"pdf":{"id":"1AATEydXOs26PmMMNOUcjpV808n5yFyQc","sha256":"c7e9275dbf3352006b6ca2f1133218a54d74d7aab25061e327912f43fd13de13","bytes":54632}},
 "CAT":{"pdf":{"id":"1M6tQx-boviwcOa62KUdpR5E0mbOmR82N","sha256":"95924a37a8ce0e4745edc55c9a3542496159386e85ddc066ddbd92fde4934cc1","bytes":98019},"xlsx":{"id":"1hXmWn8o_vdEkcDd5uxPKhXkOkC7GE1O_","sha256":"653e433be51d491276be294e6c96e68076aa19a57a3cc186327736c5fa9c89c6","bytes":37134}},
 "CMS":{"pdf":{"id":"1mMLZvpyfGv9lebcAiR2ivZbQu1if0stB","sha256":"a47bed4cfb17e602042b40830dcd40f9370e02374332342ad72be1ac1da079b8","bytes":55036}},
 "DTE":{"pdf":{"id":"1CMPaOMHoLXAEA7wiKnRvlWzdxEAOJ9rD","sha256":"6671c0373e2d2393b2da105ce9578cc222fc8a263aaf162509b93af16de41f57","bytes":55934}},
 "FE":{"pdf":{"id":"1o2F86Ya-Z9Xjn315RsEoxg7OSEzkF3hx","sha256":"bb8f5989cbbf6566c415e52eec5d3cdb2e41e7091d1953d9d6280ae95266dbbc","bytes":51112}},
 "HIMS":{"pdf":{"id":"1adGsn1ibW9XpmsSsuGAvOtbIkaDtgfWB","sha256":"0adb12dbdafc221bab77ef33bbed83d8d02708b671881b9e4347f5986d35ce6d","bytes":4013475},"xlsx":{"id":"1vnQnvOXiiykkh8n5GUdLYc7uCSm4_dIh","sha256":"b217d8633a3be29b08472b9714190763b89b3751ba0f1074b5dbe0dce3b50855","bytes":38712}},
 "META":{"pdf":{"id":"1A9x69-1QHsOV4Aj8e2bUbMHuPmQgCKDd","sha256":"4cf2d8c12b363db75256f0ff146ff730fc42d791ecc7d4cd4c5bfa7c87a82147","bytes":95177},"xlsx":{"id":"1Skg6d2WNZbuYdb4AG_8d1Tb7sd4pqEqo","sha256":"20c601e067954ae029f00a5e7e2046bcdc31eaeb514ef22c4daf6ccc03f0a524","bytes":22919}},
 "MOG.A":{"pdf":{"id":"19bFDzPjK7027gSFIuxLB-SEHTYeiPkqL","sha256":"5ea184c5cd018f4eb7c17219d8ee1503a2f9614b766cbcd0ffe123e5095395a1","bytes":47736}},
 "MP":{"pdf":{"id":"1T3ppAB64iAbHcZnI7gXC8EH70ttJQ-JI","sha256":"1a31a334634651e48d18884754a70dcb27da32937df315eb13a004bf2cdcf766","bytes":48036}},
 "MSFT":{"pdf":{"id":"1chBIakTeYVlayJqPN8nDCVimkgM9JMxE","sha256":"0eab681811568a07cac3de1b1cc8c1b970c464ded5f8bbfa9dcd76ac11e4e13d","bytes":84007},"xlsx":{"id":"1-Um6m_LfhhG0QNa6nuF5rD19ArhMVe5U","sha256":"f6294521bb469340b871b4c76eb946ae11f476eb1c2f6f4fe8160397db541d49","bytes":22876}},
 "NAUT":{"pdf":{"id":"1ZjnuKeHtUstkzg-j3Kk_UUUo1ePwsplf","sha256":"d6ee3a41e64d68d37e59735c8aa7b0f6978594b57d313e5623d3a686717c582c","bytes":115667},"xlsx":{"id":"1Rhmecj5PUUlFNG-tOr4jdn4ocCmma0QB","sha256":"b484adc75bbd12f0b9ecba2f40424ac45ae9c952595d9a16b26b6f4cb9640fca","bytes":30749}},
 "NET":{"pdf":{"id":"1R_OD4F5FWRoEmVx8xlmbSHQz1tsv9iDK","sha256":"0e5129f592187a7761591661346b7864fdd8e6e2266f974803e069ec579cfb7c","bytes":69008}},
 "NFLX":{"pdf":{"id":"1Hv8K8kqw5SbpTbNd9lXmM2uZO5cRdGmE","sha256":"c8c82e2b8d4fd0dc859b00ee047b15a6c9755bd8a9a3d7660e0cbbd4f442699f","bytes":64725}},
 "NOVT":{"pdf":{"id":"12RsrviA3twnTGiLPL7UjRKc88XMjzIjW","sha256":"465a05648b77ed660a045d01b9003bf48dd0eefb3059e20a11f6954e23ed0cbc","bytes":63530}},
 "NVDA":{"pdf":{"id":"14fLlPoalHOj33erBtVWn4vvj_EBP3knA","sha256":"731f85bddfecd2e76e6afcb3280c83431bd24d08f6595115ab088cb6e8c61449","bytes":144001}},
 "NVEC":{"pdf":{"id":"1S4nfHcvzjJsaSODSrZ9fMbOO84YvAgsi","sha256":"15aae876c26caa3edf8dcd48ee0820f3dee8888a6a02a517af64633d9c14a1ee","bytes":63497}},
 "PLTR":{"pdf":{"id":"15C403C8l677CbyVV8mj2gZsyP3H5uEfv","sha256":"fe29f57a5e6ee5794323baf4530632702c496de1dc558c0a7a2a9c20d8850c97","bytes":102469},"xlsx":{"id":"1bvx36ucpuMmbpbS4b1klIwkEksUj3-J-","sha256":"3c3c10e2211880ee7ed3075e7747aa0d4d57a2f1939515b5f79e32e5ff16cf8b","bytes":24647}},
 "SYM":{"pdf":{"id":"1JzqmsKeT7PT32PJg6BbnSBoOqEYL4-SE","sha256":"0dd7cfc2da84b9872fa7e8cf41e14954a889ee8925e60fec250330d56583d454","bytes":70575},"xlsx":{"id":"18qQZrBpb5y9Ub2DYVBFF2qPG1QwnDyb_","sha256":"7b010071b5f5aeadfd7e917b23e3f759e96b807455c82f49402e24321bcc2813","bytes":36089}},
 "VIST":{"pdf":{"id":"1l_ChPiSdsBbbicgpqU9Jeyz92VcdpE4O","sha256":"91c9a7edc37adf218d5b507c00de65e9fc12bf8bf72e78b119dbc5597ac7952b","bytes":52775}},
 "VST":{"pdf":{"id":"1eeDceRIc4embL44pqQ0x2vwe7kOALEoD","sha256":"4f2fb76636ff309ab717d395c3206cf7a376ccbdb945dd8c0599508605cf09bb","bytes":50822}},
 "XE":{"pdf":{"id":"133-TJXOmvy70x1TwgOVv4ItwbUpXoo42","sha256":"b0139014017319730f07f10dd5f99810f7698a598a8ebd5257ef12eceb2d5146","bytes":48172}},
 "ZEG.L":{"pdf":{"id":"1XN4T3PuXXM0feEMIlhQfPZxTAQo85uEM","sha256":"80de9d5433eeef37dc52849a2d56939738bad67bfb960fab8341963bf03ab74a","bytes":48699}}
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
 "6.6":["Cumplimiento histórico de objetivos y guidance","Control","Fiabilidad","Compara previsiones pasadas con resultados para acotar el intervalo de ventas y margen."],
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
 "9.4":["Análisis histórico de múltiplos","Control","Ancla","Calcula mediana, media y dispersión con denominadores válidos. Explica las exclusiones."],
 "9.5":["Valoración por múltiplos","Cálculo","Valor del negocio","Multiplica el flujo sostenible por un múltiplo compatible, o usa beneficio por acción con PER."],
 "9.6":["Descuento de flujos de caja (DCF)","Cálculo","Valor descontado","Descuenta flujos y residual a la misma fecha. Contrasta reinversión, crecimiento y coste del capital."],
 "9.7":["Escenarios Bear, Base y Bull","Control","Escenarios","Coordina demanda, margen, financiación y dilución sin mezclar los tres desenlaces."],
 "9.8":["Precios objetivos y CAGR","Cálculo","Precio y CAGR","Pasa del valor del negocio al accionista y anualiza respecto al precio observado."],
 "9.9":["Margen de seguridad y precios de entrada","Cálculo","Entrada","Trae el precio de salida al presente con la rentabilidad exigida. Separa el descuento adicional."],
 "9.10":["Análisis de sensibilidad","Control","Sensibilidad","Cambia una variable cada vez y después combina tensiones coherentes para localizar el punto de ruptura."],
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
 return link("pdf","PDF privado")+(files.xlsx?link("xlsx","Excel de valoración privado"):"")+
   '<a class="thesis-report-back" href="./index.html?view=method#valoracion">Cómo se calcula</a>';
}

export function valuationExample(flowChange=0,multiple=16.996234940326097,required=15){
 const flow=304.81304466944005*(1+flowChange/100);
 const enterprise=flow*multiple;
 const equity=enterprise-1162.923070531443+39.28064865;
 const exit=equity/294.72513129473253;
 const years=1853/365.25;
 return {flow,enterprise,exit,cagr:100*((exit/14.87)**(1/years)-1),entry:exit/(1+required/100)**years};
}
export function renderValuationReadout(model) {
 const num=(n,d=2)=>n.toLocaleString("es-ES",{minimumFractionDigits:d,maximumFractionDigits:d});
 return [["Flujo normalizado",num(model.flow)+" MUSD"],["Valor del negocio",num(model.enterprise)+" MUSD"],
         ["Salida en 2031",num(model.exit)+" USD"],["Retorno anual",num(model.cagr)+" %"],["Entrada máxima",num(model.entry)+" USD"]]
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
 const steps=[
  ["01","Validar los datos","Fijar fecha, moneda, perímetro, acciones y fuentes. Una diferencia sin conciliar limita lo que se puede concluir."],
  ["02","Explicar el negocio","Convertir clientes, precio, retención y costes en hipótesis sobre ventas, margen y capital necesario. Una ventaja necesita evidencia de duración."],
  ["03","Valorar por acción","Proyectar cinco ejercicios en tres escenarios. Contrastar la caja disponible con el crecimiento, financiar déficits y valorar los derechos del accionista."],
  ["04","Intentar refutar","Estresar margen, reinversión, financiación y dilución. Distinguir una caída con continuidad de una liquidación. Identificar cuándo deja de sostenerse la tesis."],
  ["05","Verificar y seguir","Un revisor independiente comprueba la evidencia y la entrega. Con cada resultado, comparar dato y supuesto, recalcular y explicar el cambio frente al corte anterior."]
 ];
 return '<section id="valoracion" class="midas-method-section valuation-guide" aria-labelledby="valuation-title">'+
  '<div class="midas-method-intro"><span class="kicker">GUÍA DE VALORACIÓN · MIDAS</span><h2 id="valuation-title">Del negocio al precio por acción</h2>'+
  '<p>Los epígrafes no reparten puntos. Unos cambian las cifras del modelo. Otros contrastan un supuesto o pueden frenar la inversión. La calidad del negocio y el precio de entrada se evalúan por separado.</p></div>'+
  '<ol class="valuation-steps">'+steps.map(([n,t,p])=>'<li><span>G'+n+'</span><strong>'+t+'</strong><p>'+p+'</p></li>').join("")+'</ol>'+
  '<div class="valuation-bridge"><div><h3>De las ventas al efectivo</h3><p>El volumen y el precio neto determinan las ventas. El margen operativo convierte esas ventas en EBIT. Tras el impuesto operativo se obtiene el NOPAT. Se añaden las amortizaciones y se resta la inversión necesaria y el aumento del circulante.</p>'+
  '<p>Se compara el flujo de mantenimiento con el flujo tras toda la inversión y con la caja operativa menos el gasto de capital. Si crecen las ventas pero el cliente tarda más en pagar, puede quedar menos efectivo. La remuneración en acciones se recoge una sola vez.</p></div>'+
  '<div><h3>Del efectivo a la acción</h3><p>Se aplica al flujo sostenible un múltiplo comparable. El descuento de flujos sirve de contraste, o de método principal si la excepción está justificada. La misma financiación, inversión o dilución no puede descontarse dos veces.</p>'+
  '<p>Al valor del negocio se añade la caja disponible y se restan deuda y otros derechos. El saldo se divide entre las acciones de salida. El precio futuro y los años transcurridos permiten calcular la rentabilidad anual y la entrada máxima para cada retorno exigido.</p></div></div>'+
  valuationMath()+
  '<section class="valuation-example" aria-labelledby="example-title"><span class="kicker">EJEMPLO INTERACTIVO · HIMS</span><h3 id="example-title">Qué cambia el precio y qué cambia la entrada</h3>'+
  '<p>En el caso central de HIMS se valoran 304,813 millones de USD de flujo normalizado a 16,9962 veces. Se restan 1.162,923 millones de deuda neta económica, se suman 39,281 millones por opciones y se divide entre 294,725 millones de acciones.</p>'+
  '<div class="valuation-controls"><label>Variación del flujo<select id="val-flow"><option value="-20">−20 %</option><option value="-10">−10 %</option><option value="0" selected>Sin cambio</option><option value="10">+10 %</option><option value="20">+20 %</option></select></label>'+
  '<label>Múltiplo de salida<select id="val-multiple"><option value="14">14 ×</option><option value="16.996234940326097" selected>16,9962 ×</option><option value="20">20 ×</option></select></label>'+
  '<label>Rentabilidad exigida<select id="val-rate"><option value="10">10 %</option><option value="12">12 %</option><option value="15" selected>15 %</option><option value="20">20 %</option></select></label></div>'+
  '<dl id="val-results" aria-live="polite">'+renderValuationReadout(valuationExample())+'</dl>'+
  '<p class="valuation-note">La referencia histórica es 14,87 USD del 04/12/2026. La salida corresponde al 31/12/2031. Se mantienen los derechos y la financiación del caso central. Cambiar la rentabilidad exigida modifica solo la entrada. Esta prueba no actualiza la tesis. <a href="./reports/HIMS/index.html#sub-9-5">Leer el cálculo completo de HIMS</a></p></section>'+
  '<details class="valuation-detail"><summary>Cómo se decide si una empresa puede ser pilar</summary><p>Hay que demostrar ingresos resistentes, caja recurrente después de reinvertir, retornos sostenibles sobre el capital adicional, un balance que permita superar el caso adverso y una dirección que asigne bien el capital. Se registra qué dato invalidaría esa clasificación. Después se comprueba si el precio ofrece suficiente rentabilidad para el riesgo asumido.</p></details>'+
  '<details class="valuation-detail"><summary>Cómo leer el Excel privado de cada tesis</summary><p>Empieza por Resumen y compara los escenarios bajista, central y alcista. En Valor, la fila 20 lleva el precio de salida a Resumen. Allí la fila 8 calcula la rentabilidad anual y las filas 12 a 15 muestran los precios de entrada para el 10 %, 12 %, 15 % y 20 %. Contraste permite tensionar supuestos. Evidencia explica qué cifras proceden directamente del informe y qué queda pendiente. Mapa recoge los 99 epígrafes.</p><p>En las tesis históricas se respetan los métodos y los límites del informe original. Los archivos con acceso restringido se abren en Drive con la cuenta propietaria. Las fichas de seguimiento sin tesis completa disponen únicamente de su PDF.</p></details>'+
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


export function renderThesisFramework(){
 const f=THESIS_FRAMEWORK;
 const list=(kind,s,sub)=>f[kind].filter(row=>row[1]===s&&row[3]===sub).map(row=>{
  const [id,,title,,spec,scope]=row;
  const table=kind==="tables";
  return '<li data-framework-'+(table?'table':'chart')+'="'+h(id)+'"><strong>'+ (table?'Tabla · ':'Gráfica · ')+h(title)+'</strong><small>'+(table?'Columnas mínimas: '+h(spec.join(' · ')):'Formato: '+h(spec))+'</small><small>'+h(scope)+'</small></li>';
 }).join("");
 return valuationGuide()+'<section class="midas-method-section" id="method-thesis-framework" aria-labelledby="method-framework-heading"><div class="midas-method-intro"><span class="kicker">ESTRUCTURA OBLIGATORIA · '+h(f.version)+'</span><h2 id="method-framework-heading">Marco común de las tesis</h2><p>'+f.sections.length+' capítulos · '+Object.values(f.subsections).flat().length+' subepígrafes · '+f.tables.length+' tablas · '+f.charts.length+' gráficas y herramientas visuales. Catálogo mínimo; se admiten tablas y gráficas adicionales cuando la empresa lo requiera. Los cambios al mínimo necesitan autorización expresa del propietario.</p></div>'+
 mapControls()+'<ol class="framework-chapters">' +f.sections.map(([s,name],i)=>'<li data-framework-section="'+h(s)+'"><h3>'+(i+1)+'. '+h(name)+'</h3><ol class="framework-subsections">'+f.subsections[s].map((sub,j)=>{
  const items=list("tables",s,sub)+list("charts",s,sub);
  const number=(i+1)+"."+(j+1);
  const [title,type,variable,effect]=THESIS_IMPACT[number]??[];
  if(title!==sub)throw Error("Falta revisar el mapa de valoración del epígrafe "+number);
  return '<li data-impact-type="'+h(type)+'" data-framework-subsection="'+h(s)+'-'+(j+1)+'"><span class="framework-subtitle">'+(i+1)+'.'+(j+1)+'. '+h(sub)+'</span><span class="framework-impact"><b>'+h(type)+' · '+h(variable)+'</b>'+h(effect)+'</span>'+(items?'<ul class="framework-deliverables">'+items+'</ul>':'')+'</li>';
 }).join("")+'</ol></li>').join("")+'</ol>'+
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
  const rendered=migrated?content.split(/^###\s+(.+)$/gm).map((part,i)=>i%2?'<h3 class="thesis-source-subheading">'+h(part.trim())+'</h3>':part.trim()?renderCanonicalSource(part,record,{editorial}):"").join(""):renderCanonicalSource(content,record);
  return rendered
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
 if(!doc||doc.schema!=="midas_canonical_web_reports_v1"||!Array.isArray(doc.reports)||doc.reports.length>25)throw Error("Catálogo de informes íntegros inválido");
 const out=new Map();
 for(const r of doc.reports){
  // The certified HIMS master has embedded public sources and is opened
  // through its approved static document. Keep the text for corpus readers.
  if(r?.reviewedHimsEdition!==undefined){
   if(r.ticker!=="HIMS"||out.has(r.ticker)||!allowed.has(r.ticker)||
      r.reviewedHimsEdition!=="2026-12-12"||r.reviewedHimsEdition!==reviewedHimsEdition||
      r.publication_gate!=="approved"||typeof r.source_text!=="string"||
      r.source_text.length<500||r.source_text.length>600000||
      /file:\/\/|\/Users\/|\bpersonal_[a-z0-9_]+/i.test(r.source_text))throw Error("Edición íntegra de HIMS no válida");
   out.set(r.ticker,r);
   continue;
  }
  if(!r||!tickerPattern.test(r.ticker||"")||out.has(r.ticker)||!allowed.has(r.ticker)||r.publication_gate!=="approved"||
     typeof r.source_text!=="string"||r.source_text.length<500||r.source_text.length>180000||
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
export function verifyProvisionalReports(doc,records,canonical){
 if(!doc||doc.schema!=="midas_provisional_web_reports_v1"||!Array.isArray(doc.reports)||doc.reports.length>25)throw Error("Catálogo provisional inválido");
 const out=new Map(),rows=new Map(records.map(r=>[r.ticker,r]));
 for(const r of doc.reports){
  const row=rows.get(r?.ticker),fields=["bearTarget","baseTarget","bullTarget","bearCagr","baseCagr","bullCagr","priceFor15"];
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
export function renderThesisReport(record,full=null,financial=null,financialPeriod=null,officialDocuments=[]){
 if(!record||!tickerPattern.test(record.ticker||""))return '<p class="thesis-report-muted">No existe informe para el ticker solicitado.</p>';
 const approved=full?.publication_gate==="approved"&&typeof full?.source_text==="string"&&full.source_text.length>500;
 const provisional=full?.publication_gate==="pending"&&full?.gate_status==="2/5"&&typeof full?.source_text==="string";
 const editorial=record.editorial;
 const historicalReview=isValuationUnderReview(record)||full?.valuation_presentation==="historical_under_review";
 const ownerAuthorized=approved&&full?.research_standard?.status==="owner_authorized_uncertified";
 const status=ownerAuthorized?"PUBLICACIÓN AUTORIZADA POR REVISOR HUMANO · CERTIFICACIÓN PENDIENTE":approved?"TESIS DE INVERSIÓN · CONTENIDO INTEGRADO":provisional?"INFORME PROVISIONAL · 2/5 VALIDACIONES CON RESERVAS":editorial?"FICHA DOCUMENTAL · ESTUDIO HISTÓRICO":"FICHA DOCUMENTAL · INVESTIGACIÓN ABIERTA";
 const chunks=(approved||provisional)?partitionThesisResearch(full):[];
 const source=id=>integratedSource(full,record,chunks,id);
 const activeSections=thesisSectionsFor(full);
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
   valuation:valuationBody(record,valuationSource?null:editorial,historicalReview)+valuationSource,
   calculations,risks,monitoring,conclusion:conclusion+revisionHistory(full)
  };
 const framework=full?.framework_version===THESIS_FRAMEWORK.version?' data-thesis-framework="'+THESIS_FRAMEWORK.version+'" lang="es"':"";
 return '<article class="thesis-report" data-thesis="'+h(record.ticker)+'"'+framework+'>'+cover+renderThesisDocumentArchive(record.ticker,officialDocuments)+'<nav class="thesis-report-nav" aria-label="Apartados del informe">'+nav+'</nav>'+
 activeSections.map(([id,title])=>sec(id,title,bodies[id])).join("")+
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
