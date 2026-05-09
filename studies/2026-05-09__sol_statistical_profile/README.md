# SOL Statistical Profile

Objetivo: construir uma leitura estatística base da `SOLUSDT` antes de desenhar setup, cobrindo:

- tático: `1m`, `5m`, `15m`
- regime: `1h`, `4h`
- estrutura ampla: `1d`

## Perguntas

- como a `SOL` distribui retorno e range em cada timeframe?
- onde existe mais ruído, mais persistência e mais clustering de volatilidade?
- que horas e sessões tendem a ser mais agressivas?
- o que muda quando subimos do intraday para o regime e para o diário?

## Inputs

- `data/raw/bybit/klines/SOLUSDT/1m/`
- `data/raw/bybit/klines/SOLUSDT/5m/`
- `data/raw/bybit/klines/SOLUSDT/15m/`
- `data/raw/bybit/klines/SOLUSDT/1h/`
- `data/raw/bybit/klines/SOLUSDT/4h/`
- `data/raw/bybit/klines/SOLUSDT/1d/`

## Saída

- `artifacts/report.md`

## Como reproduzir

Baixar os timeframes que faltarem:

`python3 scripts/download/download_research_klines.py --symbols SOLUSDT --intervals 1 5 15 60 240 D --days 365`

Gerar o relatório:

`python3 scripts/report/sol_statistical_profile.py --symbol SOLUSDT --kline-1m data/raw/bybit/klines/SOLUSDT/1m/bybit_kline_SOLUSDT_1m_30d.csv --kline-5m data/raw/bybit/klines/SOLUSDT/5m/bybit_kline_SOLUSDT_5m_30d.csv --kline-15m data/raw/bybit/klines/SOLUSDT/15m/bybit_kline_SOLUSDT_15m_30d.csv --kline-1h data/raw/bybit/klines/SOLUSDT/1h/bybit_kline_SOLUSDT_1h_365d.csv --kline-4h data/raw/bybit/klines/SOLUSDT/4h/bybit_kline_SOLUSDT_4h_365d.csv --kline-1d data/raw/bybit/klines/SOLUSDT/1d/bybit_kline_SOLUSDT_1d_365d.csv --out-md studies/2026-05-09__sol_statistical_profile/artifacts/report.md`
