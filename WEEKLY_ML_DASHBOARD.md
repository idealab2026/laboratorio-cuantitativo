# MIDAS Weekly ML — dashboard

> **Forward activo.** Última señal registrada: **2026-12-18**. Las predicciones mostradas abajo fueron congeladas antes de conocer la semana objetivo.

## Histórico de liquidación diferida (archivado; no operativo)

| Modelo | Función | Estado | NAV | Retorno acumulado | Instrucciones históricas (no ejecutables) | Trades cerrados |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| **LightGBM Return** | Predice la rentabilidad semanal esperada de cada acción. | archivo diferido | 80,012.16 USD | -19.988% | 0 | 30 |
| **LightGBM Direction** | Estima la probabilidad de que la semana termine en positivo. | archivo diferido | 103,057.70 USD | 3.058% | 0 | 40 |
| **LightGBM Ranker** | Ordena el universo de mejor a peor oportunidad relativa. | archivo diferido | 83,179.89 USD | -16.820% | 10 | 70 |
| **MLP** | Red neuronal feed-forward sobre features tabulares. | archivo diferido | 82,496.38 USD | -17.504% | 10 | 70 |
| **LSTM** | Red temporal sobre la secuencia de las últimas 26 semanas. | archivo diferido | 88,439.49 USD | -11.561% | 10 | 70 |
| **ARIMA** | Modelo estadístico por acción sobre retornos semanales. | archivo diferido | 88,369.60 USD | -11.630% | 10 | 70 |
| **Ensemble** | Combina rankings y votos de los expertos anteriores. | archivo diferido | 79,093.91 USD | -20.906% | 10 | 70 |
| **SPY** | Benchmark S&P 500. | archivo diferido | 92,707.97 USD | -7.292% | 1 | 7 |
| **RSP** | Benchmark S&P 500 equiponderado. | archivo diferido | 103,019.18 USD | 3.019% | 1 | 7 |

## Predicciones del último forecast

**Cutoff:** 2026-12-18 · **Horizonte:** primera apertura → último cierre de la semana siguiente.

### LightGBM Return

Predice la rentabilidad semanal esperada de cada acción.

**Validación diagnóstica:** rank-IC -0.0077 · MAE 3.55 pp · iter 67

| # | Ticker | Retorno previsto |
| ---: | --- | ---: |
| 1 | **MRNA** | 0.61% |
| 2 | **APA** | 0.36% |
| 3 | **BR** | 0.34% |
| 4 | **PSX** | 0.31% |
| 5 | **AMGN** | 0.30% |
| 6 | **INTU** | 0.29% |
| 7 | **TPL** | 0.29% |
| 8 | **UBER** | 0.29% |
| 9 | **HCA** | 0.28% |
| 10 | **COP** | 0.28% |

### LightGBM Direction

Estima la probabilidad de que la semana termine en positivo.

**Validación diagnóstica:** accuracy 58.4% · Brier 0.2404 · iter 112

| # | Ticker | Prob. positiva |
| ---: | --- | ---: |
| 1 | **MRNA** | 56.9% |
| 2 | **NFLX** | 55.5% |
| 3 | **IR** | 55.2% |
| 4 | **TPL** | 55.1% |
| 5 | **CB** | 55.0% |
| 6 | **KO** | 54.6% |
| 7 | **ABBV** | 54.6% |
| 8 | **TTWO** | 54.5% |
| 9 | **YUM** | 54.5% |
| 10 | **PPL** | 54.4% |

### LightGBM Ranker

Ordena el universo de mejor a peor oportunidad relativa.

**Validación diagnóstica:** rank-IC -0.0120 · iter 12

| # | Ticker | Rank score |
| ---: | --- | ---: |
| 1 | **FTNT** | 0.2937 |
| 2 | **ZBH** | 0.2816 |
| 3 | **CRWD** | 0.2159 |
| 4 | **MU** | 0.1882 |
| 5 | **AMD** | 0.1770 |
| 6 | **DELL** | 0.1770 |
| 7 | **STX** | 0.1549 |
| 8 | **INTC** | 0.1504 |
| 9 | **AMAT** | 0.1503 |
| 10 | **SMCI** | 0.1439 |

### MLP

Red neuronal feed-forward sobre features tabulares.

**Validación diagnóstica:** rank-IC 0.0012 · MAE 4.05 pp

| # | Ticker | Retorno previsto |
| ---: | --- | ---: |
| 1 | **MRNA** | 14.40% |
| 2 | **LKQ** | 11.58% |
| 3 | **AKAM** | 11.53% |
| 4 | **AMAT** | 10.10% |
| 5 | **FICO** | 9.14% |
| 6 | **MOS** | 9.03% |
| 7 | **PTC** | 8.46% |
| 8 | **TTD** | 8.06% |
| 9 | **MU** | 7.58% |
| 10 | **GNRC** | 7.08% |

### LSTM

Red temporal sobre la secuencia de las últimas 26 semanas.

**Validación diagnóstica:** rank-IC -0.0059 · MAE 3.63 pp

| # | Ticker | Retorno previsto |
| ---: | --- | ---: |
| 1 | **COIN** | 1.70% |
| 2 | **NVDA** | 1.31% |
| 3 | **ALB** | 1.19% |
| 4 | **FCX** | 1.06% |
| 5 | **SMCI** | 1.04% |
| 6 | **STX** | 1.02% |
| 7 | **WDC** | 0.99% |
| 8 | **BG** | 0.98% |
| 9 | **MRNA** | 0.95% |
| 10 | **BA** | 0.90% |

### ARIMA

Modelo estadístico por acción sobre retornos semanales.

**Validación diagnóstica:** —

| # | Ticker | Retorno previsto |
| ---: | --- | ---: |
| 1 | **MRNA** | 5.27% |
| 2 | **EPAM** | 2.88% |
| 3 | **REGN** | 2.87% |
| 4 | **FFIV** | 2.64% |
| 5 | **FOXA** | 2.33% |
| 6 | **CCL** | 2.27% |
| 7 | **ICE** | 2.16% |
| 8 | **FOX** | 2.14% |
| 9 | **GILD** | 2.10% |
| 10 | **CMG** | 2.09% |

### Ensemble

Combina rankings y votos de los expertos anteriores.

**Validación diagnóstica:** —

| # | Ticker | Score | Retorno previsto | Votos + | Dispersión |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | **MRNA** | 0.9801 | 3.11% | 5 | 0.0376 |
| 2 | **PTC** | 0.8560 | 1.19% | 4 | 0.1198 |
| 3 | **TTWO** | 0.8553 | 0.94% | 4 | 0.1016 |
| 4 | **META** | 0.8450 | 0.78% | 3 | 0.0940 |
| 5 | **PANW** | 0.8285 | 0.27% | 3 | 0.1358 |
| 6 | **CSCO** | 0.8248 | 0.98% | 4 | 0.1633 |
| 7 | **DASH** | 0.8121 | 0.33% | 4 | 0.1607 |
| 8 | **PLTR** | 0.8001 | 0.48% | 4 | 0.2103 |
| 9 | **IT** | 0.7898 | 0.54% | 4 | 0.2067 |
| 10 | **AXON** | 0.7826 | 0.65% | 3 | 0.1456 |


## Cómo interpretarlo

- **Predicción ≠ rentabilidad realizada.**
- La validación cronológica sirve para diagnóstico; no se suma al track record demo.
- El bootstrap está excluido del forward y fue generado antes de activar el sizing fraccionado; no se reescribe retrospectivamente.
- Desde el 08/12/2026, la liquidación diferida queda archivada; sus instrucciones no se ejecutan y su NAV no se actualiza.
- La competición vigente usa exclusivamente el libro diario con cotizaciones observadas en la ventana operativa.
- SPY y RSP son referencias, no modelos.

## Fuentes

- weekly_ml_state/forecasts/: forecasts forward inmutables.
- weekly_ml_state/ledger.json: archivo inmutable de liquidación diferida.
- weekly_ml_daily_state/ledger.json: libro paper vigente, con ejecución contemporánea.
- weekly_ml_bootstrap_state/: bootstrap técnico inicial.
- strategy_state/dashboard.md: comparador global de todas las estrategias MIDAS.

