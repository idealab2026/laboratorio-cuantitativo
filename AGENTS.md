# MIDAS · instrucciones de investigación y publicación

Este repositorio, `idealab2026/laboratorio-cuantitativo`, es la fuente de verdad institucional del método y de la publicación de tesis MIDAS en IDEA LAB. Las instrucciones expresas del propietario prevalecen sobre estas reglas. Publicar exclusivamente en el repositorio y portal institucionales. No usar sistemas externos ni hojas personales como destino. Los archivos privados de investigación pueden conservar evidencia de trabajo; no son una dependencia que deba abrir el lector para entender o reproducir una tesis pública.

## Lectura antes de trabajar una tesis

1. `docs/THESIS_RESEARCH_PROTOCOL.md`: método, cinco puertas y criterios de decisión.
2. `docs/THESIS_REPORT_STANDARD.md`: trece capítulos fijos y requisitos del informe público.
3. `docs/THESIS_ARTIFACT_TEMPLATE.md`: registros de evidencia, números y auditoría.
4. La versión publicada de la empresa, sus fuentes primarias y el último dictamen independiente, con fecha y versión exactas.
5. El corpus original de la empresa archivado en Drive y los materiales metodológicos autorizados del proyecto. Reutilizar originales antes de repetir búsquedas; contrastar actualizaciones externas cuando la tarea lo autorice o lo exijan las instrucciones aplicables.

## Reglas de ejecución

- Trabajar una empresa por investigación profunda. Los competidores se estudian como comparables explícitos, no como una segunda tesis mezclada con los inputs de la primera.
- Identificar empresa, ticker, moneda, ejercicio fiscal, fecha de corte, referencia bursátil fechada, horizonte y versión del modelo. La conversación ayuda a localizar evidencia; no es una fuente numérica.
- Recuperar primero lo ya investigado. Preservar versiones anteriores y registrar qué cambia y por qué en el expediente de auditoría. La tesis pública es un único análisis vigente, sin rótulos ni bloques de informes anteriores. Las actualizaciones se integran en su capítulo correspondiente; el historial editorial breve se sitúa al final de Conclusión de inversión. No retirar evidencia, cálculos ni reservas materiales.
- Mantener los trece capítulos, en el mismo orden, tanto en web como en PDF, y todas las familias gráficas del marco común de Metodología (`THESIS_FRAMEWORK` en `src/thesis-report.mjs`). Solo el propietario puede autorizar cambios o excepciones. En G05 registrar `framework_coverage` para todas las tablas y gráficas, con capítulo, subepígrafe exacto, columnas mínimas, localizadores web/PDF y evidencia. El catálogo es cerrado. Toda ampliación requiere actualizar y versionar primero el contrato. Cada posición no aplicable conserva motivo y evidencia. Cualquier excepción se registra con autorización expresa del propietario por empresa, versión y posición. Sankey de negocio 2.1, Sankey financiero 5.1, MOAT 4.5, dirección individual 6.1 y comparación de equipos 6.2, ventas LTM frente a precio indexado y múltiplos (9.4, las cinco gráficas y las tres tablas reproducibles de mercado, caja y sensibilidad son obligatorias; deben informar G03 y someterse a G04), alfa histórico 9.11 y potencial 9.12. Una ausencia es una laguna, no cumplimiento. Equipo directivo, análisis externo, análisis interno y síntesis estratégica tienen capítulos propios. Incluir PESTEL, Porter, Canvas, VRIO, DAFO y CAME, más los dos Sankey diferenciados. Migrar primero HIMS conservando todo el análisis previo y añadiendo lo que falte; después, las demás tesis, una por una. La versión resumida se definirá posteriormente por el propietario y derivará de la tesis maestra. Un capítulo pendiente debe declarar su laguna; nunca simular cobertura con texto genérico.
- Toda cifra económica, financiera o estadística publicada debe tener trazabilidad completa como dato, hipótesis o resultado calculado. El mismo control se aplica a tablas, gráficas, destacados y métricas de seguimiento. Una fuente genérica al final no basta.
- El lector debe disponer de fuentes públicas localizables y de todos los inputs, fórmulas, cálculos intermedios y supuestos necesarios para reproducir los resultados. Publicar un modelo reproducible o un registro equivalente junto al informe. No ocultar los cálculos necesarios en un repositorio privado.
- La valoración principal sigue el método MIDAS aplicable al sector; el descuento de flujos y otros métodos son controles diferenciados. No ajustar parámetros para obtener un precio deseado.
- Separar una caída operativa con continuidad de un estrés de reestructuración. Si la financiación no es viable en un escenario, describir la consecuencia; no convertir cualquier déficit en una valoración de cero.
- No inventar cuotas, márgenes por producto, probabilidades, ratings de directivos ni datos de competidores no publicados. Registrar la ausencia y su efecto sobre la conclusión.
- En la edición 2026-12-13.2 de 9.4, seguir el protocolo de caja, divergencia y selección ex ante de G03. G04 debe refutar y G05 verificar las tres nuevas figuras, sus datos y las siete referencias. Mantener el archivo documental agrupado al principio de la web y como cierre del PDF, además del libro privado recalculable. El analista no ratifica su propio trabajo. Las cinco puertas se aprueban secuencialmente mediante revisión independiente sobre evidencia y versiones identificadas. Un control automático no sustituye el juicio del revisor.
- Una aprobación histórica sigue describiendo su alcance histórico. No convertirla automáticamente en cumplimiento del estándar actualizado. Mostrar la versión evaluada y las lagunas de migración.
- Publicar o modificar únicamente el alcance autorizado. Mantener intactos otros emisores, motores, fuentes y resultados ajenos a la tarea. No hacer operaciones financieras reales ni crear comunicaciones o automatizaciones ajenas al encargo.

## Cierre

Una tarea de publicación acaba con comprobación del contenido servido, enlaces, paridad web/PDF, datos y versión; un commit o un despliegue verde por sí solos no prueban el resultado visible. Registrar dictámenes y reservas, cambios respecto a la versión anterior, evidencias de publicación y siguiente revisión analítica.

Los documentos metodológicos definen requisitos. Su presencia en Git no demuestra que todos los validadores estén implementados ni que las tesis históricas ya los cumplan. Toda afirmación de automatización operativa debe apoyarse en código, pruebas y una ejecución observada.

## Selección económica · 9.4.2
G03 comienza sin el precio objetivo anterior, múltiplo anterior, CAGR deseado ni recorte de madurez. Seleccionar la ruta económica con evidencia fechada y límites de aplicación antes de leer el archivo de conciliación. Documentar la persistencia a plazo comparable o declararla no identificable. En ese caso mostrar cuánto exigiría la prima y seleccionar una alternativa reproducible. Someter ambas a G04. Sin prueba de independencia del objetivo, G05 queda pendiente. Es obligatorio revisar también la continuidad, el resumen, los gráficos, los enlaces y los valores usados en el seguimiento.

## Método 2026-12-13.3 · Ejecución y reinversión

Aplicar el protocolo y el catálogo de 9.4.3 en toda tesis nueva. Esta migración solo habilita HIMS. Mantener el resto de informes y expedientes en su edición hasta validación expresa del propietario. El alcance de una publicación se fija por emisor. No regenerar entregables ajenos.

G01 fecha la guía, el perímetro y los KPI. G02 separa historial de ingresos y beneficio, cuantifica cambios temporales y estructurales y justifica qué pronósticos entran en la base. G03 enlaza cada hipótesis, el caso de cumplimiento del plan, la financiación y la duración del múltiplo con esos datos. G04 debe refutarlos con pruebas de liquidez, márgenes y duración. G05 altera previsión y unidad comercial por separado, reproduce el cambio de valor, concilia archivo nativo con cálculo de la tesis y contrasta versiones, permisos y cobertura. Una reseña descriptiva no acredita ese vínculo. Preservar todas las obligaciones de revisión independiente y las trece secciones.

## Plan vigente y escenario central · 2026-12-14.1

Esta regla completa las de 9.4.3 y prevalece sobre la antigua limitación al corto plazo. Con dirección de cumplimiento favorable, partir de los últimos objetivos comparables y vigentes de cada horizonte, incluidos los plurianuales. Antes de calcular un precio, registrar por objetivo el rango o suelo, definición, perímetro, plan vencido y base de contraste. Asignar un movimiento con signo por causa económica, en ambos sentidos. Si no hay razón demostrable para separarse, conservar la referencia y explicar por qué es alcanzable. Si se desconoce la vigencia, la compatibilidad o la capacidad necesaria, reabrir la evidencia. No inventar un porcentaje de confianza. Para una empresa sin historial suficiente documentar el impedimento y partir de la economía observada, con el plan como contraste.

G01 comprueba las metas y el historial. G02 admite o rechaza cada diferencia. G03 enlaza cada meta con la proyección central, la liquidez, los derechos y el valor. G04 prueba costes, volúmenes y desvíos de signo contrario. G05 altera cada meta de forma independiente en modelo y hoja, comprueba los resultados, la pérdida de elegibilidad y la paridad de la publicación. Requiere cinco dictámenes independientes consecutivos. Solo HIMS migra ahora.

## Tesis y entregas de MIDAS · 9.4.5 · 2026-12-14.2

Aplicar en cada tesis nueva o revisión autorizada. Mantener el resto de ediciones y sus documentos privados sin convertirlos. El orden de las cinco puertas y la independencia del revisor se conservan.

1. G01 reúne objetivos iniciales, revisados, vigentes y vencidos con resultados del mismo periodo, perímetro, divisa y definición. Documentar huecos y cambios.
2. G02 termina 6.6 con la tabla `direction_verdict`. Vincular las siete conclusiones a decisiones concretas de 9.1. Si la ejecución favorece a la dirección, partir de sus últimas metas por horizonte y justificar toda diferencia con evidencia en ambos sentidos. Prohibido asignar una puntuación o probabilidad arbitraria.
3. G03 construye un contrafactual controlado. Recalcular desde actividad y costes hasta financiación y derechos. Conciliar FCF, múltiplo, dilución y ambos CAGR. Evitar valorar dos veces la misma credibilidad. Distinguir contraste y precio oficial.
4. G04 perturba entradas en ambos sentidos en Google Sheets y restaura fórmulas. Probar datos ausentes, denominadores no positivos, retiro de capital, supresión del plan, derechos y cambios independientes del contraste. Una salida sin continuidad queda suspendida en toda la cadena.
5. G05 verifica el recálculo nativo, privacidad, rutas directas y paridad entre el modelo, la hoja, la ficha, el mapa, el HTML y el PDF. Consultar el protocolo y la plantilla en docs. Crear las entregas por copia de la maestra privada de IDEA LAB en Google Sheets. Mantener los originales y versiones previas. Nada de conversiones automáticas a XLSX. Tras publicar, comprobar enlaces y protección anónima en producción.


## Estructura universal y lectura del 9.4

Mantener desde la creación de cada ficha los trece capítulos y 99 epígrafes visibles, con lagunas explícitas. No confundir la estructura de lectura con la aprobación del análisis. Aplicar las siete subdivisiones editoriales de 9.4 y su dictamen de divergencia conforme al estándar. Conservar evidencia, cifras y enlaces al reorganizar; ninguna modificación visual cambia una valoración ni el alcance de sus dictámenes. HIMS es el piloto del nuevo orden; las demás valoraciones y entregables permanecen intactos.

## Éxito extraordinario en 9.10.1

En toda tesis nueva o revisión, completar el epígrafe 9.10.1 dentro de 9.10, antes de 9.11, en la web, el PDF y el modelo oficial de Google Sheets. La tabla enlaza directamente al epígrafe de la empresa. G03.07 estudia la vía para superar Bull, G04.04 la refuta y G05.03 concilia el caso o el motivo de ausencia con la tabla de tesis. No inferir el CAGR a partir del plan, de Bull o del máximo mecánico de una matriz. Mantener intactos el caso central, la entrada y el alcance de las aprobaciones anteriores.

## Identidad de las tesis

En toda tesis nueva o revisada, abrir el PDF con una portada ejecutiva de una página, incluir el logotipo de IDEA LAB en la cabecera, cuatro marcas de agua diagonales de @IdeaLabES y el usuario junto a la numeración en el pie de cada página, incluida la portada, y firmar cada gráfica y panel en web y PDF. Verificar el identificador con la identidad institucional vigente antes de cambiarlo. Mantener el cuerpo aprobado y su numeración de epígrafes. Activar la nueva edición por emisor, verificar sus localizadores y exigir la revisión independiente de G05 antes de sustituir el enlace privado. HIMS estrena esta presentación. Las ediciones históricas de los demás emisores esperan su propia revisión.

## Contrato de estructura · 2026-12-15.1

Aplicar la jerarquía y el orden intercalado de `THESIS_FRAMEWORK.plan`, incluidas sus subdivisiones completas de 9.4 y 9.10. Mantener el número, ubicación y función de cada tabla, serie, cálculo y herramienta visual. Adaptar los datos, variables, periodos y moneda al emisor. El mapa de pasos y los documentos se sincronizan con `node scripts/sync_thesis_framework.mjs --write`. Para G05 comprobar el inventario real de web y PDF en ambos sentidos, los destinos del archivo final y la trazabilidad numérica con `scripts/thesis_contract.py`. Toda desviación sin autorización bloquea el dictamen. Preservar el expediente anterior. Ninguna de las demás compañías hereda la revisión estructural de HIMS.

## G05.04 · Plantilla común de publicación

En las nuevas ediciones completas, incluidas las revisiones, usa la plantilla de HIMS, su lector y las funciones institucionales de portada e identidad. Ejecuta el control privado sobre el PDF final y registra la adenda independiente conforme a THESIS_RESEARCH_PROTOCOL. Comprueba otra vez todas las tesis nuevas o revisadas tras el último instalador y antes de subir el paquete. Conserva las versiones históricas y sus dictámenes. Una coincidencia de cifras o del número de tablas no permite dar por válida la presentación.

### G05.04 · Paridad de componentes gráficos con HIMS

Comprobar el resultado visible, no solo el catálogo ni la firma. Los seis paneles de 2.1 y 5.1 se generan mediante scripts/midas_sankey.py, con datos trazables y la geometría, tipografía y semántica cromática comunes de HIMS. HIMS fija identidad visual (paleta, tipografía, proporciones, jerarquía y legibilidad), no categorías, número de ramas ni topología. Elegir por período el desglose económico publicado más informativo, granular, mutuamente excluyente y conciliable (productos o servicios antes que geografía cuando exista suficiente detalle); justificar base, cobertura y residuales, sin inventar datos. Mantener clientes, oferta, distribución y monetización separados de flujos monetarios y desgloses geográficos/segmentos como vistas alternativas. En 5.1 representar en un mismo flujo continuo ingresos por origen, bruto, coste de ventas, EBIT, gastos funcionales, resultados no operativos, impuestos y neto cuando los signos lo permitan; usar conciliación firmada separada si hay pérdidas, saldos negativos o créditos fiscales que impidan bandas no negativas. La vista complementaria del puente no sustituye al flujo integral cuando sea posible. No sumar gastos por naturaleza y por función, no convertir pérdidas en ingresos ni inventar desgloses. Las bandas mantienen una escala lineal por panel. El contrato rechaza cualquier SVG alternativo o alterado, aun cuando conserve la firma y posición correctas. Comprobar texto, escalas, cortes, contraste y legibilidad en pantalla y en el PDF final. Para cada otra familia gráfica cotejar explícitamente con su posición HIMS, documentar las diferencias necesarias por datos o sector y guardar la inspección comparativa independiente. Una diferencia editorial injustificada obliga a corregir antes de publicar; no basta con copiar CSS o cabecera. La comprobación contractual automática de Sankeys no equivale por sí sola a una inspección visual de las demás familias.

Una adenda limitada a un componente conserva los demás dictámenes y declara el alcance y las lagunas concretas; no se confunde con una homologación de todas las figuras de la edición.

## 9.4.7 · Simetría del crecimiento · 21/12/2026

Desde PLTR 9.4.7, aplicar a **toda tesis nueva o revisada**, cualquier sector. Ver el apartado 9.4.7 en los tres documentos de lectura obligatoria. La desaceleración, la aceleración y la persistencia exigen la misma carga de prueba, incluso en la transición y en el valor terminal. Prohibido escoger la senda en función del precio o suplir evidencia con prudencia, entusiasmo o madurez. Registrar la decisión operativa antes del nuevo precio, con evidencia contraria y alternativas. Las hipótesis sin calibración suficiente solo admiten resultados condicionados. Una laguna material sin acotar impide publicar. Ejecutar el control de crecimiento de G05 y conservar los cinco dictámenes. Se mantiene la estructura 2026-12-15.1 y el archivo de ediciones anteriores.

## G05.04 · Archivo documental obligatorio · 21/12/2026

En **toda tesis nueva, revisión, sustitución o reedición**, aunque el único cambio sea documental o de presentación, bloquear la publicación si falla cualquier requisito de archivo de THESIS_RESEARCH_PROTOCOL, THESIS_REPORT_STANDARD o THESIS_ARTIFACT_TEMPLATE. Usar el lector común de HIMS, conciliar el índice 12.1, desplegar el anexo real del PDF y obtener revisión independiente por criterio sobre los archivos exactos. Comprobar la ficha, los enlaces y el filtro en el paquete final y en producción. La presencia de un desplegable, un recuento o una firma general de G05 es insuficiente. Conservar los dictámenes anteriores con su alcance original. No conceder exenciones por empresa, sector, versión o plantilla heredada.

## G02.02 · Del mercado a las ventas · 26/12/2026

Aplicar G02.02/2026-12-26.2 a todo emisor nuevo o revisado, junto con 9.4.7. Leer la adenda en los tres documentos y ejecutar `scripts/thesis_sector.py` antes de valorar y al conciliar. Conservar las 389 posiciones. Para cada negocio explicar cuánto crecería manteniendo su cuota y qué explica el resto. Si el denominador carece de base, acotar con evidencia operativa, marcar el resultado como condicionado y suspender si la laguna material sigue abierta. Comprobar cambios de hechos, competencia y perímetro incluso cuando se reutilice el capítulo 3. Separar ejecución y prima de salida. G04 debe refutar ambas y G05 verificar los artefactos definitivos. Una edición congelada conserva su dictamen histórico. Nunca ampliar la lista de recibos históricos para dispensar una nueva revisión.

La adenda G02.02/2026-12-26.2 exige, antes de calcular el precio, estimar el múltiplo sectorial al horizonte en 3.8. Después justificar en 9.4.6 la prima, paridad o descuento de la empresa por negocio. Ejecutar el control de plan y de candidatura con el registro actualizado y contrastar el precio sin prima y a múltiplo sectorial constante. Prohibido trasladar automáticamente la cotización actual o elegir un resultado para conservar el valor de empresa. Las firmas históricas conservan su alcance.

## Continuidad después de la salida · G02.02/2026-12-29.1

Obligatoria y bloqueante desde G02 para toda tesis nueva, revisión, reedición o sustitución, en cualquier industria. Abarca también las rutas por flujos, suma de partes y métricas especiales. Mantener el horizonte de inversión. Estudiar por separado qué crecimiento, reinversión y riesgos podría esperar el comprador al terminar ese horizonte. Las entregas intactas identificadas por ruta y huella conservan su dictamen histórico. Cualquier alteración exige la prueba vigente.

Leer la adenda en los tres documentos de tesis. Aplicar las pruebas emparejadas de crecimiento y la refutación de cancelación de la prima. Ejecutar scripts/thesis_sector.py con --plan, --candidate y --registry. Ningún fallo se sustituye por una nota o firma.
