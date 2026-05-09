# Data

`data/raw/` e `data/processed/` ficam fora do git por padrao (ver `.gitignore`).

Se precisarmos versionar algo, colocamos uma amostra pequena (ex: `data/sample/`) e documentamos a origem e o recorte.

## Convenção

- `data/raw/`: download bruto, sem edição manual
- `data/processed/`: saídas limpas ou alinhadas para pesquisa
- artefatos pequenos e já vinculados a um estudo podem ficar em `studies/.../artifacts/`

## Estrutura sugerida para mercado

- `data/raw/bybit/klines/<SYMBOL>/<INTERVAL>/`
- `data/raw/bybit/funding/<SYMBOL>/`
- `data/raw/bybit/open_interest/<SYMBOL>/<INTERVAL>/`

Exemplo:

- `data/raw/bybit/klines/SOLUSDT/1m/bybit_kline_SOLUSDT_1m_30d.csv`
- `data/raw/bybit/klines/BTCUSDT/15m/bybit_kline_BTCUSDT_15m_30d.csv`
- `data/raw/bybit/funding/ETHUSDT/bybit_funding_ETHUSDT_60d.csv`
- `data/raw/bybit/open_interest/AVAXUSDT/5min/bybit_open_interest_AVAXUSDT_5min_30d.csv`

## Regra

Nunca tratar `data/raw/` como lugar de relatório.
