# MIDAS Weekly ML — dashboard

> **Forward activo.** Última señal registrada: **2026-12-31**. Las predicciones mostradas abajo fueron congeladas antes de conocer la semana objetivo.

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

**Cutoff:** 2026-12-31 · **Horizonte:** primera apertura → último cierre de la semana siguiente.

### LightGBM Return

Predice la rentabilidad semanal esperada de cada acción.

**Validación diagnóstica:** rank-IC 0.0336 · MAE 3.44 pp · iter 20

| # | Ticker | Retorno previsto |
| ---: | --- | ---: |
| 1 | **COP** | -1.06% |
| 2 | **CVX** | -1.06% |
| 3 | **DVN** | -1.06% |
| 4 | **EOG** | -1.06% |
| 5 | **MPC** | -1.06% |
| 6 | **PSX** | -1.06% |
| 7 | **VLO** | -1.06% |
| 8 | **XOM** | -1.06% |
| 9 | **MRNA** | -1.10% |
| 10 | **CTSH** | -1.12% |

### LightGBM Direction

Estima la probabilidad de que la semana termine en positivo.

**Validación diagnóstica:** accuracy 54.3% · Brier 0.2477 · iter 59

| # | Ticker | Prob. positiva |
| ---: | --- | ---: |
| 1 | **FOXA** | 36.9% |
| 2 | **CVX** | 36.4% |
| 3 | **NWSA** | 36.0% |
| 4 | **FCX** | 35.6% |
| 5 | **FOX** | 35.4% |
| 6 | **KMI** | 35.3% |
| 7 | **NWS** | 34.6% |
| 8 | **LYV** | 34.4% |
| 9 | **OMC** | 33.0% |
| 10 | **TRGP** | 32.8% |

### LightGBM Ranker

Ordena el universo de mejor a peor oportunidad relativa.

**Validación diagnóstica:** rank-IC -0.0079 · iter 7

| # | Ticker | Rank score |
| ---: | --- | ---: |
| 1 | **MU** | 0.1374 |
| 2 | **PANW** | 0.1284 |
| 3 | **CRWD** | 0.1242 |
| 4 | **DELL** | 0.1222 |
| 5 | **PNR** | 0.1222 |
| 6 | **MRNA** | 0.1081 |
| 7 | **AMD** | 0.0968 |
| 8 | **ANET** | 0.0968 |
| 9 | **HPE** | 0.0968 |
| 10 | **WDC** | 0.0961 |

### MLP

Red neuronal feed-forward sobre features tabulares.

**Validación diagnóstica:** rank-IC -0.0050 · MAE 3.90 pp

| # | Ticker | Retorno previsto |
| ---: | --- | ---: |
| 1 | **COIN** | 9.17% |
| 2 | **HAL** | 5.97% |
| 3 | **PSKY** | 5.71% |
| 4 | **LYB** | 5.28% |
| 5 | **TRGP** | 5.12% |
| 6 | **CF** | 4.60% |
| 7 | **ARE** | 4.53% |
| 8 | **MOS** | 3.26% |
| 9 | **GDDY** | 2.96% |
| 10 | **EQT** | 2.95% |

### LSTM

Red temporal sobre la secuencia de las últimas 26 semanas.

**Validación diagnóstica:** rank-IC -0.0069 · MAE 3.49 pp

| # | Ticker | Retorno previsto |
| ---: | --- | ---: |
| 1 | **COIN** | 1.37% |
| 2 | **CTVA** | 1.06% |
| 3 | **CRM** | 1.01% |
| 4 | **WSM** | 0.99% |
| 5 | **ALB** | 0.91% |
| 6 | **TER** | 0.89% |
| 7 | **LEN** | 0.89% |
| 8 | **INTC** | 0.83% |
| 9 | **ARE** | 0.81% |
| 10 | **NVR** | 0.81% |

### ARIMA

Modelo estadístico por acción sobre retornos semanales.

**Validación diagnóstica:** —

| # | Ticker | Retorno previsto |
| ---: | --- | ---: |
| 1 | **MRNA** | 5.37% |
| 2 | **REGN** | 2.91% |
| 3 | **EPAM** | 2.59% |
| 4 | **ACN** | 2.56% |
| 5 | **CEG** | 2.46% |
| 6 | **DIS** | 2.37% |
| 7 | **PAYC** | 2.37% |
| 8 | **MA** | 2.30% |
| 9 | **TEL** | 2.26% |
| 10 | **PLTR** | 2.18% |

### Ensemble

Combina rankings y votos de los expertos anteriores.

**Validación diagnóstica:** —

| # | Ticker | Score | Retorno previsto | Votos + | Dispersión |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | **PLTR** | 0.9097 | -0.21% | 2 | 0.0852 |
| 2 | **PANW** | 0.9081 | -0.27% | 2 | 0.0891 |
| 3 | **GDDY** | 0.8729 | 0.57% | 3 | 0.1002 |
| 4 | **CRWD** | 0.8475 | -0.42% | 2 | 0.1731 |
| 5 | **FTNT** | 0.8432 | -0.36% | 2 | 0.1164 |
| 6 | **XOM** | 0.8403 | 0.45% | 3 | 0.1265 |
| 7 | **CVX** | 0.8355 | 0.62% | 3 | 0.1634 |
| 8 | **COP** | 0.8260 | 0.72% | 3 | 0.1695 |
| 9 | **PAYC** | 0.8173 | -0.19% | 2 | 0.1234 |
| 10 | **EOG** | 0.8115 | 0.46% | 3 | 0.1622 |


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

