# HIMS · soporte de cálculo QA12 (modelo QA11)

**Candidato no ratificado.** Referencia histórica 4/12/2026, horizonte 31/12/2031. El informe ampliado preserva los escenarios QA11. El paquete contiene cálculos relativos a HIMS y sus comparables, hechos de documentos públicos y supuestos analíticos.

## Reproducción
Desde la raíz del repositorio:
```bash
python3 research/hims/2026-12-08/reproduce_all.py
```
El script usa biblioteca estándar; reconstruye el contraste DCF, el caso central/alcista QA10, el bajista QA11 y el cálculo de GLP-1 en un directorio temporal. Comprueba los precios históricos congelados, no estima cotizaciones actuales. No se asignan probabilidades ni se promete financiación.

Para conservar los CSV/JSON completos, copie `model/` en una carpeta propia y ejecute en orden:
1. `model/dcf/reverse_model.py` (contraste de duración y ROIC).
2. `model/qa10/build_quantitative_closure.py` y `model/qa10/build_qa10_convertible_controls.py` (historia, escenarios, capital y convertible).
3. Copie `normalized_historical_statistics.json`, `final_candidate_complete_scenarios.csv` y `bear_unfunded_residual.json` de qa10 a qa11/basis.
4. `model/qa11/build_continuity.py` (ledger mensual, eventos, escenarios, DCF bajista y sensibilidades).

## Fuentes y límites
- `model/qa10/basis/history_inputs.json`: estados financieros, notas y precios puntuales; URLs primarias y localizadores. No se redistribuye una serie de precios.
- `model/qa10/basis/peer_inputs.json`: comparables; formularios primarios, períodos y diferencias de definición. GoodRx: falta verificar el enlace exacto de la enmienda anual.
- `model/qa10/basis/model_inputs.json` y `model/qa11/continuity_inputs.json`: parámetros congelados del analista, no guidance corporativo salvo identificación explícita. `model/qa11/INPUT_EVIDENCE.md` desarrolla los supuestos.
- `tweet_calculations.py` y `tweet_calculations.json`: cálculo GLP-1 con sus fuentes.
- `report_numeric_inventory.json`: inventario de ocurrencias del texto fuente. No equivale al registro semántico completo; las cifras y las figuras deben vincularse individualmente a evidencia válida.

Las transformaciones de formato eliminan metadatos de custodia no necesarios para reproducir los cálculos. Las cifras y el código de cálculo se conservan; el resultado esperado está en `expected_valuation.json`. La revisión de fuentes, el registro numérico final, la revisión independiente de todas las puertas y la paridad web/PDF permanecen pendientes. No se presenta esta entrega como tesis publicada o aprobada.
