# Study 005: SOL System MVP (Regras Simples + Execucao Honesta)

Objetivo: sair do "discurso" e ter um sistema rodando end-to-end:

- processa candles sequencialmente (sem lookahead)
- aplica setup simples (compressao -> breakout -> reteste)
- executa com custo (taker fee + spread baseline) e bracket (stop/TP/time)
- gera trades + PnL mensal

Esse MVP e propositalmente simples; a ideia e usar como base para:

- adicionar filtros de regime (Study 002)
- calibrar slippage com microestrutura (Study 003)
- usar sinais on-chain como camada de decisao (Study 004)

## Rodar

Usando o kline ja baixado (30d, 5m) do Study 001:

`python3 scripts/run/run_mvp_backtest.py --kline-csv studies/2026-04-23__sol_bybit_costs/artifacts/bybit_kline_SOLUSDT_5m_30d.csv --out-dir studies/2026-04-23__sol_system_mvp/artifacts --notional 2000 --taker-fee 0.00055 --spread-bps 1.17`

Saidas:

- `artifacts/report.txt`
- `artifacts/trades.csv`

## Status (baseline)

Com o dataset de 30d/5m e custos conservadores (taker+spread), o MVP ainda esta negativo.
Isso e esperado: ele serve como esqueleto para iterar com filtros de regime e microestrutura,
nao como estrategia "pronta".
