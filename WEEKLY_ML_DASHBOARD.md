# MIDAS Weekly ML — dashboard

> **Forward activo.** Última señal registrada: **2026-12-24**. Las predicciones mostradas abajo fueron congeladas antes de conocer la semana objetivo.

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

**Cutoff:** 2026-12-24 · **Horizonte:** primera apertura → último cierre de la semana siguiente.

### LightGBM Return

Predice la rentabilidad semanal esperada de cada acción.

**Validación diagnóstica:** rank-IC 0.0368 · MAE 3.47 pp · iter 35

| # | Ticker | Retorno previsto |
| ---: | --- | ---: |
| 1 | **FIS** | 0.63% |
| 2 | **CDW** | 0.62% |
| 3 | **DXCM** | 0.61% |
| 4 | **GEHC** | 0.61% |
| 5 | **UHS** | 0.58% |
| 6 | **CBOE** | 0.57% |
| 7 | **HAS** | 0.57% |
| 8 | **LW** | 0.57% |
| 9 | **IQV** | 0.57% |
| 10 | **KDP** | 0.57% |

### LightGBM Direction

Estima la probabilidad de que la semana termine en positivo.

**Validación diagnóstica:** accuracy 53.3% · Brier 0.2453 · iter 73

| # | Ticker | Prob. positiva |
| ---: | --- | ---: |
| 1 | **GPC** | 68.8% |
| 2 | **SHW** | 68.2% |
| 3 | **UNH** | 68.1% |
| 4 | **CVS** | 68.0% |
| 5 | **KHC** | 68.0% |
| 6 | **CHTR** | 67.9% |
| 7 | **ALLE** | 67.7% |
| 8 | **AOS** | 67.7% |
| 9 | **POOL** | 67.7% |
| 10 | **CL** | 67.7% |

### LightGBM Ranker

Ordena el universo de mejor a peor oportunidad relativa.

**Validación diagnóstica:** rank-IC -0.0124 · iter 37

| # | Ticker | Rank score |
| ---: | --- | ---: |
| 1 | **ORCL** | 0.4351 |
| 2 | **CRWD** | 0.3695 |
| 3 | **AMD** | 0.2906 |
| 4 | **DDOG** | 0.2844 |
| 5 | **FICO** | 0.2619 |
| 6 | **PANW** | 0.2497 |
| 7 | **FFIV** | 0.2437 |
| 8 | **HPE** | 0.2162 |
| 9 | **WDC** | 0.2149 |
| 10 | **STX** | 0.2125 |

### MLP

Red neuronal feed-forward sobre features tabulares.

**Validación diagnóstica:** rank-IC 0.0019 · MAE 4.00 pp

| # | Ticker | Retorno previsto |
| ---: | --- | ---: |
| 1 | **ADSK** | 9.96% |
| 2 | **CRM** | 8.18% |
| 3 | **ADBE** | 7.03% |
| 4 | **INTU** | 6.73% |
| 5 | **WDAY** | 6.24% |
| 6 | **FIS** | 5.88% |
| 7 | **MPC** | 5.88% |
| 8 | **UBER** | 5.44% |
| 9 | **WST** | 5.33% |
| 10 | **DOW** | 5.15% |

### LSTM

Red temporal sobre la secuencia de las últimas 26 semanas.

**Validación diagnóstica:** rank-IC -0.0091 · MAE 3.54 pp

| # | Ticker | Retorno previsto |
| ---: | --- | ---: |
| 1 | **WDC** | 1.02% |
| 2 | **STX** | 0.98% |
| 3 | **BG** | 0.94% |
| 4 | **SMCI** | 0.92% |
| 5 | **ALB** | 0.92% |
| 6 | **FCX** | 0.91% |
| 7 | **NVDA** | 0.91% |
| 8 | **CTVA** | 0.90% |
| 9 | **ADM** | 0.88% |
| 10 | **DELL** | 0.86% |

### ARIMA

Modelo estadístico por acción sobre retornos semanales.

**Validación diagnóstica:** —

| # | Ticker | Retorno previsto |
| ---: | --- | ---: |
| 1 | **MRNA** | 4.64% |
| 2 | **MPWR** | 2.54% |
| 3 | **CDNS** | 2.45% |
| 4 | **EPAM** | 2.35% |
| 5 | **ULTA** | 2.15% |
| 6 | **PAYC** | 2.02% |
| 7 | **SNPS** | 2.01% |
| 8 | **PLTR** | 2.00% |
| 9 | **AMD** | 1.99% |
| 10 | **ACN** | 1.93% |

### Ensemble

Combina rankings y votos de los expertos anteriores.

**Validación diagnóstica:** —

| # | Ticker | Score | Retorno previsto | Votos + | Dispersión |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | **MPC** | 0.8529 | 0.83% | 5 | 0.1233 |
| 2 | **EXPE** | 0.8497 | 0.64% | 4 | 0.2105 |
| 3 | **CRM** | 0.8400 | 0.58% | 4 | 0.1774 |
| 4 | **CHTR** | 0.8260 | 0.76% | 5 | 0.1858 |
| 5 | **INTU** | 0.8168 | 0.63% | 5 | 0.1110 |
| 6 | **IT** | 0.7957 | 0.75% | 5 | 0.1255 |
| 7 | **GRMN** | 0.7945 | 0.54% | 5 | 0.1191 |
| 8 | **ULTA** | 0.7928 | 1.30% | 5 | 0.1927 |
| 9 | **CTSH** | 0.7718 | 1.02% | 5 | 0.2549 |
| 10 | **CDW** | 0.7713 | 0.58% | 4 | 0.3037 |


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

