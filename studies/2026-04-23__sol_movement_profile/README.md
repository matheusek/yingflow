# Study 002: SOLUSDT – Movement Profile (OHLCV primeiro)

Objetivo: entender como a SOL “se mexe” no timeframe que importa (distribuição de retornos, range, regimes),
antes de desenhar setup/labels.

Dados:

- Bybit `SOLUSDT` kline 5m (30d): `artifacts/bybit_kline_SOLUSDT_5m_30d.csv`

Saídas:

- `report.md` (gerado)

## Gerar relatório

`python3 scripts/report/sol_movement_profile.py --symbol SOLUSDT --interval 5m --kline-csv studies/2026-04-23__sol_movement_profile/artifacts/bybit_kline_SOLUSDT_5m_30d.csv --out-md studies/2026-04-23__sol_movement_profile/report.md`
