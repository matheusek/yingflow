# SOL Pre-Strategy Diagnostics

Objetivo: medir se os buckets encontrados na `SOL` têm qualidade operacional suficiente antes de qualquer backtest de estratégia.

Focos:

- duração do edge (`H+1`, `H+3`, `H+6`, `H+12`)
- `MFE` e `MAE` médios
- cruzamento com hora e sessão
- proxy de execução por horário com `turnover`, `range` e variação de `open interest`

## Inputs

- `data/raw/bybit/klines/SOLUSDT/1m/`
- `data/raw/bybit/klines/SOLUSDT/5m/`
- `data/raw/bybit/klines/SOLUSDT/1h/`
- `data/raw/bybit/klines/SOLUSDT/4h/`
- `data/raw/bybit/open_interest/SOLUSDT/5min/`

## Saída

- `artifacts/report.md`
