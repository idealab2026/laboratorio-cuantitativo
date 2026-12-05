# MIDAS Weekly ML — dashboard

> **Forward activo.** Última señal registrada: **2026-12-04**. Las predicciones mostradas abajo fueron congeladas antes de conocer la semana objetivo.

## Progreso

| Modelo | Función | Estado | NAV | Retorno acumulado | Posiciones/órdenes | Trades cerrados |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| **LightGBM Return** | Predice la rentabilidad semanal esperada de cada acción. | forward | 80,012.16 USD | -19.988% | 0 | 30 |
| **LightGBM Direction** | Estima la probabilidad de que la semana termine en positivo. | forward | 103,057.70 USD | 3.058% | 0 | 40 |
| **LightGBM Ranker** | Ordena el universo de mejor a peor oportunidad relativa. | forward | 83,179.89 USD | -16.820% | 10 | 70 |
| **MLP** | Red neuronal feed-forward sobre features tabulares. | forward | 82,496.38 USD | -17.504% | 10 | 70 |
| **LSTM** | Red temporal sobre la secuencia de las últimas 26 semanas. | forward | 88,439.49 USD | -11.561% | 10 | 70 |
| **ARIMA** | Modelo estadístico por acción sobre retornos semanales. | forward | 88,369.60 USD | -11.630% | 10 | 70 |
| **Ensemble** | Combina rankings y votos de los expertos anteriores. | forward | 79,093.91 USD | -20.906% | 10 | 70 |
| **SPY** | Benchmark S&P 500. | forward | 92,707.97 USD | -7.292% | 1 | 7 |
| **RSP** | Benchmark S&P 500 equiponderado. | forward | 103,019.18 USD | 3.019% | 1 | 7 |

## Predicciones del último forecast

**Cutoff:** 2026-12-04 · **Horizonte:** primera apertura → último cierre de la semana siguiente.

### LightGBM Return

Predice la rentabilidad semanal esperada de cada acción.

**Validación diagnóstica:** rank-IC -0.0068 · MAE 3.50 pp · iter 40

| # | Ticker | Retorno previsto |
| ---: | --- | ---: |
| 1 | **INTU** | 0.05% |
| 2 | **MOH** | 0.01% |
| 3 | **MKTX** | -0.01% |
| 4 | **FICO** | -0.01% |
| 5 | **CME** | -0.05% |
| 6 | **GDDY** | -0.06% |
| 7 | **HUM** | -0.13% |
| 8 | **DOW** | -0.14% |
| 9 | **LYB** | -0.14% |
| 10 | **CI** | -0.14% |

### LightGBM Direction

Estima la probabilidad de que la semana termine en positivo.

**Validación diagnóstica:** accuracy 58.2% · Brier 0.2403 · iter 84

| # | Ticker | Prob. positiva |
| ---: | --- | ---: |
| 1 | **DAL** | 53.6% |
| 2 | **GILD** | 53.6% |
| 3 | **PODD** | 53.2% |
| 4 | **RL** | 53.2% |
| 5 | **LUV** | 53.1% |
| 6 | **FTNT** | 52.9% |
| 7 | **ED** | 52.7% |
| 8 | **BLDR** | 52.6% |
| 9 | **GPN** | 52.5% |
| 10 | **VLTO** | 52.5% |

### LightGBM Ranker

Ordena el universo de mejor a peor oportunidad relativa.

**Validación diagnóstica:** rank-IC -0.0441 · iter 15

| # | Ticker | Rank score |
| ---: | --- | ---: |
| 1 | **ORCL** | 0.3795 |
| 2 | **FSLR** | 0.2761 |
| 3 | **ENPH** | 0.2560 |
| 4 | **COIN** | 0.2411 |
| 5 | **NVDA** | 0.2345 |
| 6 | **PANW** | 0.2293 |
| 7 | **MRNA** | 0.2072 |
| 8 | **STX** | 0.1962 |
| 9 | **VTRS** | 0.1783 |
| 10 | **SWKS** | 0.1766 |

### MLP

Red neuronal feed-forward sobre features tabulares.

**Validación diagnóstica:** rank-IC 0.0080 · MAE 4.01 pp

| # | Ticker | Retorno previsto |
| ---: | --- | ---: |
| 1 | **ADI** | 10.52% |
| 2 | **MCHP** | 6.95% |
| 3 | **FICO** | 6.64% |
| 4 | **WDC** | 5.21% |
| 5 | **ORCL** | 4.69% |
| 6 | **STX** | 4.55% |
| 7 | **BLDR** | 4.54% |
| 8 | **HRL** | 4.53% |
| 9 | **LKQ** | 4.27% |
| 10 | **PCG** | 4.01% |

### LSTM

Red temporal sobre la secuencia de las últimas 26 semanas.

**Validación diagnóstica:** rank-IC 0.0006 · MAE 3.55 pp

| # | Ticker | Retorno previsto |
| ---: | --- | ---: |
| 1 | **AXON** | 1.27% |
| 2 | **SMCI** | 1.18% |
| 3 | **COIN** | 1.11% |
| 4 | **NVDA** | 1.07% |
| 5 | **CTVA** | 0.99% |
| 6 | **FIS** | 0.99% |
| 7 | **TPL** | 0.95% |
| 8 | **ORCL** | 0.91% |
| 9 | **NRG** | 0.90% |
| 10 | **BKNG** | 0.89% |

### ARIMA

Modelo estadístico por acción sobre retornos semanales.

**Validación diagnóstica:** —

| # | Ticker | Retorno previsto |
| ---: | --- | ---: |
| 1 | **DXCM** | 8.43% |
| 2 | **MRNA** | 6.26% |
| 3 | **UHS** | 4.34% |
| 4 | **FFIV** | 4.05% |
| 5 | **HCA** | 3.20% |
| 6 | **HSIC** | 3.10% |
| 7 | **QCOM** | 3.03% |
| 8 | **PAYC** | 3.00% |
| 9 | **CRL** | 2.95% |
| 10 | **ARE** | 2.93% |

### Ensemble

Combina rankings y votos de los expertos anteriores.

**Validación diagnóstica:** —

| # | Ticker | Score | Retorno previsto | Votos + | Dispersión |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | **FTNT** | 0.8301 | 0.36% | 4 | 0.1380 |
| 2 | **HRL** | 0.7963 | 0.80% | 4 | 0.1238 |
| 3 | **GDDY** | 0.7877 | 0.59% | 4 | 0.2791 |
| 4 | **GPN** | 0.7785 | 1.07% | 4 | 0.2386 |
| 5 | **EXPE** | 0.7776 | 0.85% | 3 | 0.1337 |
| 6 | **KMX** | 0.7721 | 1.01% | 4 | 0.1660 |
| 7 | **NVR** | 0.7608 | 1.13% | 4 | 0.1634 |
| 8 | **META** | 0.7572 | 0.56% | 4 | 0.2229 |
| 9 | **LEN** | 0.7479 | 0.60% | 4 | 0.1335 |
| 10 | **MKTX** | 0.7478 | 0.47% | 4 | 0.2350 |


## Cómo interpretarlo

- **Predicción ≠ rentabilidad realizada.**
- La validación cronológica sirve para diagnóstico; no se suma al track record demo.
- El bootstrap está excluido del forward y fue generado antes de activar el sizing fraccionado; no se reescribe retrospectivamente.
- Cuando exista ledger forward, el NAV y los trades cerrados de cada experto se acumularán aquí.
- SPY y RSP son referencias, no modelos.

## Fuentes

- weekly_ml_state/forecasts/: forecasts forward inmutables.
- weekly_ml_state/ledger.json: NAV, órdenes y trades forward.
- weekly_ml_bootstrap_state/: bootstrap técnico inicial.
- strategy_state/dashboard.md: comparador global de todas las estrategias MIDAS.

