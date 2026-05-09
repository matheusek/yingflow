# SOL Entry Structure Study

Objetivo: estudar a estrutura de entrada dentro do bucket estatístico mais promissor da `SOL`:

- `bull / aligned_up / high`

Sem backtestar estratégia completa, este estudo compara apenas variantes de timing e filtro de entrada:

- entrada imediata
- atraso de 1 barra
- atraso de 2 barras
- entrada só com pullback curto
- veto aos impulsos mais extremos

## Inputs

- `data/raw/bybit/klines/SOLUSDT/5m/`
- `data/raw/bybit/klines/SOLUSDT/1h/`
- `data/raw/bybit/klines/SOLUSDT/4h/`

## Saída

- `artifacts/report.md`
