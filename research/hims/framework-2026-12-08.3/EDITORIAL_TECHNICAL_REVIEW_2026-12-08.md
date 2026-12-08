# HIMS · revisión técnica editorial de la previsualización 2026-12-08

**No es dictamen G05 ni ratificación independiente de las cinco puertas.** G01–G05 pendientes; no autorización de promoción de este candidato.

## Evidencia examinada
- PR #252, commit `6d2453b158e5fca44a4be0b5bf9dc24bb31031c5`.
- Workflow 48169803505, artefacto 16221197171; ZIP SHA-256 `26402b3c8e36b2ba43f2304eb43e8aabe5ef780c48c2dfc7f1e89b7d1dd66de8` comprobado contra GitHub.
- PDF HIMS-review.pdf SHA-256 `821f1e5c042151c645cd0b734791be4ae6eb59f96a48c70221083f3642239e0d`, 217 páginas.
- Render local de todas las páginas mediante PyMuPDF, inspección de mosaicos de las 217 y ampliación selectiva; extracción de todas las páginas: ninguna sin texto, ninguna palabra fuera del rectángulo de página. No equivale a examen de legibilidad semántica de cada celda ni a revisión humana externa.
- Original: 119 tablas, 1117 filas, 53 SVG, 434 párrafos, 11/11 controles. El ZIP separado 16223035409 contiene el PDF de la edición autorizada anterior (61 páginas), no el candidato de 217 páginas.
- El control productivo quality (48169803668) rechazó la publicación. No se elimina ni relaja.

## Hallazgos
| ID | Hallazgo | Evidencia | Estado |
| --- | --- | --- | --- |
| ED01 | Título y nota de tabla quedan separados de primeras filas | P. 7–8, 18–19, 68–69, 155–156, 215–216 | Corrección CSS candidata; reimpresión pendiente |
| ED02 | Decimales partidos entre líneas en fórmulas | P. 175, MC05: 57,18 / 94%; 73,80 / 23% | Protección de literales; prueba exacta pendiente |
| ED03 | Rótulos numerados heredados contradicen numeración maestra | P. 64: «4. Dirección…» bajo 6.1; otros ocho rótulos en MD/HTML | Se elimina solo el prefijo editorial |
| ED04 | URLs impresas pero sin enlace PDF | Solo 11 destinos externos distintos en anotaciones, todos en p. 215; p. 68 contiene URLs sin enlace | Activación de URL literal; auditoría de destino y reimpresión pendientes |
| ED05 | Primeras dos columnas de paneles pueden no identificar unívocamente las filas | P. 160–170 (sensibilidades por escenario y variables) | Pendiente definir identificador estable cuando las claves se repiten |
| ED06 | Impresión candidata no equivale al render institucional | HTML de candidato y edición previa distintos | Pendiente prueba web/PDF institucional |
| G01–G04 | Originales, drivers, evidencia semántica de números, comparables, supuestos, Red Team | AUTHOR_VALIDATION.json y MIGRATION.json; 50 familias de tablas y 13 familias gráficas parciales | Pendientes; no se ratifican por pruebas editoriales |

## Correcciones y límites
Nueve prefijos de numeración antiguos eliminados sin eliminar las frases. Se conserva el modelo, todos los SVG y todas las celdas, supuestos y targets QA11. Se modifica la representación HTML y se añaden controles de enlaces literales y geometría de decimales. Prueba local reducida de paginación en Chromium: 10 configuraciones, dos separaciones título/primera fila antes y ninguna después. No acredita el candidato completo. La evidencia anterior de autor no corresponde a los nuevos bytes. Repetir workflow exacto y revisar PDF, ED05, registros formales de operandos y fuentes, en el orden de puertas del protocolo. Propagar al renderer común únicamente tras pruebas pertinentes. No publicar como completa ni cambiar la edición autorizada hasta las revisiones y autorización aplicables.
