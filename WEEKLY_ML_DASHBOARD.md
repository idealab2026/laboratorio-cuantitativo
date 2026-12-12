# MIDAS Weekly ML — dashboard

> **Forward activo.** Última señal registrada: **2026-12-11**. Las predicciones mostradas abajo fueron congeladas antes de conocer la semana objetivo.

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

**Cutoff:** 2026-12-11 · **Horizonte:** primera apertura → último cierre de la semana siguiente.

### LightGBM Return

Predice la rentabilidad semanal esperada de cada acción.

**Validación diagnóstica:** rank-IC -0.0032 · MAE 3.53 pp · iter 42

| # | Ticker | Retorno previsto |
| ---: | --- | ---: |
| 1 | **ENPH** | 0.19% |
| 2 | **SWKS** | 0.12% |
| 3 | **TER** | 0.11% |
| 4 | **HRL** | 0.10% |
| 5 | **ZBH** | 0.10% |
| 6 | **BLDR** | 0.09% |
| 7 | **ABNB** | 0.08% |
| 8 | **IRM** | 0.07% |
| 9 | **INTC** | 0.07% |
| 10 | **TXN** | 0.07% |

### LightGBM Direction

Estima la probabilidad de que la semana termine en positivo.

**Validación diagnóstica:** accuracy 59.8% · Brier 0.2392 · iter 92

| # | Ticker | Prob. positiva |
| ---: | --- | ---: |
| 1 | **TER** | 49.4% |
| 2 | **CAT** | 48.8% |
| 3 | **AMAT** | 48.7% |
| 4 | **ENPH** | 48.7% |
| 5 | **GNRC** | 48.1% |
| 6 | **RCL** | 48.0% |
| 7 | **HRL** | 47.9% |
| 8 | **LRCX** | 47.8% |
| 9 | **VST** | 47.4% |
| 10 | **NCLH** | 47.3% |

### LightGBM Ranker

Ordena el universo de mejor a peor oportunidad relativa.

**Validación diagnóstica:** rank-IC -0.0206 · iter 4

| # | Ticker | Rank score |
| ---: | --- | ---: |
| 1 | **CRM** | 0.0845 |
| 2 | **NOW** | 0.0845 |
| 3 | **DDOG** | 0.0798 |
| 4 | **FTNT** | 0.0777 |
| 5 | **GLW** | 0.0773 |
| 6 | **CRWD** | 0.0748 |
| 7 | **CDW** | 0.0702 |
| 8 | **FSLR** | 0.0699 |
| 9 | **ENPH** | 0.0594 |
| 10 | **AKAM** | 0.0593 |

### MLP

Red neuronal feed-forward sobre features tabulares.

**Validación diagnóstica:** rank-IC 0.0197 · MAE 4.02 pp

| # | Ticker | Retorno previsto |
| ---: | --- | ---: |
| 1 | **NOW** | 12.28% |
| 2 | **PSX** | 10.62% |
| 3 | **ENPH** | 10.37% |
| 4 | **VLO** | 10.35% |
| 5 | **APA** | 9.27% |
| 6 | **MPC** | 8.20% |
| 7 | **TRGP** | 7.59% |
| 8 | **GNRC** | 6.60% |
| 9 | **NRG** | 6.01% |
| 10 | **TPL** | 5.93% |

### LSTM

Red temporal sobre la secuencia de las últimas 26 semanas.

**Validación diagnóstica:** rank-IC -0.0042 · MAE 3.62 pp

| # | Ticker | Retorno previsto |
| ---: | --- | ---: |
| 1 | **SMCI** | 1.24% |
| 2 | **COIN** | 1.20% |
| 3 | **FICO** | 1.16% |
| 4 | **TPL** | 1.15% |
| 5 | **FIS** | 1.15% |
| 6 | **NVDA** | 1.10% |
| 7 | **ADM** | 1.09% |
| 8 | **BG** | 1.05% |
| 9 | **AXON** | 1.03% |
| 10 | **ALB** | 1.03% |

### ARIMA

Modelo estadístico por acción sobre retornos semanales.

**Validación diagnóstica:** —

| # | Ticker | Retorno previsto |
| ---: | --- | ---: |
| 1 | **CRWD** | 8.66% |
| 2 | **PFG** | 6.39% |
| 3 | **MRNA** | 6.07% |
| 4 | **TRGP** | 4.38% |
| 5 | **BBY** | 4.16% |
| 6 | **MET** | 4.15% |
| 7 | **CDW** | 4.13% |
| 8 | **ULTA** | 3.87% |
| 9 | **EPAM** | 3.83% |
| 10 | **TSLA** | 3.76% |

### Ensemble

Combina rankings y votos de los expertos anteriores.

**Validación diagnóstica:** —

| # | Ticker | Score | Retorno previsto | Votos + | Dispersión |
| ---: | --- | ---: | ---: | ---: | ---: |
| 1 | **PANW** | 0.8858 | 1.85% | 3 | 0.0452 |
| 2 | **ENPH** | 0.8272 | 0.51% | 3 | 0.3573 |
| 3 | **AXON** | 0.8246 | 0.61% | 3 | 0.2022 |
| 4 | **TGT** | 0.7812 | 1.70% | 3 | 0.2399 |
| 5 | **UAL** | 0.7713 | 0.59% | 3 | 0.1247 |
| 6 | **TPR** | 0.7635 | 0.45% | 3 | 0.1886 |
| 7 | **ZBH** | 0.7630 | 1.07% | 4 | 0.2062 |
| 8 | **SOLV** | 0.7563 | 1.43% | 3 | 0.1905 |
| 9 | **F** | 0.7503 | 0.34% | 3 | 0.2155 |
| 10 | **FSLR** | 0.7483 | 0.35% | 3 | 0.3363 |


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

