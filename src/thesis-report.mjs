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
export function renderThesisFramework(){
 const f=THESIS_FRAMEWORK;
 const list=(kind,s,sub)=>f[kind].filter(row=>row[1]===s&&row[3]===sub).map(row=>{
  const [id,,title,,spec,scope]=row;
  const table=kind==="tables";
  return '<li data-framework-'+(table?'table':'chart')+'="'+h(id)+'"><strong>'+ (table?'Tabla · ':'Gráfica · ')+h(title)+'</strong><small>'+(table?'Columnas mínimas: '+h(spec.join(' · ')):'Formato: '+h(spec))+'</small><small>'+h(scope)+'</small></li>';
 }).join("");
 return '<section class="midas-method-section" id="method-thesis-framework" aria-labelledby="method-framework-heading"><div class="midas-method-intro"><span class="kicker">ESTRUCTURA OBLIGATORIA · '+h(f.version)+'</span><h2 id="method-framework-heading">Marco común de las tesis</h2><p>'+f.sections.length+' capítulos · '+Object.values(f.subsections).flat().length+' subepígrafes · '+f.tables.length+' tablas · '+f.charts.length+' gráficas y herramientas visuales. Catálogo mínimo; se admiten tablas y gráficas adicionales cuando la empresa lo requiera. Los cambios al mínimo necesitan autorización expresa del propietario.</p></div>'+
 '<ol class="framework-chapters">'+f.sections.map(([s,name],i)=>'<li data-framework-section="'+h(s)+'"><h3>'+(i+1)+'. '+h(name)+'</h3><ol class="framework-subsections">'+f.subsections[s].map((sub,j)=>{
  const items=list("tables",s,sub)+list("charts",s,sub);
  return '<li data-framework-subsection="'+h(s)+'-'+(j+1)+'"><span class="framework-subtitle">'+(i+1)+'.'+(j+1)+'. '+h(sub)+'</span>'+(items?'<ul class="framework-deliverables">'+items+'</ul>':'')+'</li>';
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
 const cover='<header class="thesis-report-cover"><div class="thesis-report-topline"><span class="thesis-report-brand">IDEA LAB / MIDAS</span><div class="thesis-report-actions"><a class="thesis-report-back" href="./index.html?view=theses">← Seguimiento</a><a class="thesis-report-pdf" href="./reports/'+encodeURIComponent(record.ticker)+'.pdf" target="_blank" rel="noopener noreferrer">Ver PDF ↗</a></div></div>'+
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
