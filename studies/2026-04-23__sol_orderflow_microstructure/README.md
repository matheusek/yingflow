# Study 003: SOLUSDT – Order Flow "De Verdade" (Trades + Orderbook)

Objetivo: sair de OHLCV e medir microestrutura real:

- prints (recent trades) para agressao buy/sell e imbalance
- spread/depth/imbalance de orderbook ao longo do tempo
- impact estimado para notional `2k USDT` (teu tamanho inicial)

## Coleta (10 min exemplo)

`python3 scripts/collect/bybit_collect_orderflow.py --symbol SOLUSDT --category linear --duration 600 --poll 1 --impact-notional 2000 --orderbook-limit 50 --out-dir studies/2026-04-23__sol_orderflow_microstructure/artifacts`

Isso gera 2 arquivos:

- `trades_SOLUSDT_*.csv`
- `orderbook_SOLUSDT_*.csv`

## Relatorio

`python3 scripts/report/orderflow_report.py --trades-csv <trades.csv> --orderbook-csv <orderbook.csv> --out-md studies/2026-04-23__sol_orderflow_microstructure/report.md --window-s 60`

## Notas

- REST polling perde parte do stream; para pesquisa intraday inicial serve.
- Se isso for promissor, o proximo passo e coletar via WebSocket para fidelidade total.
- Por padrao, o coletor nao inclui backfill de trades anteriores ao inicio (evita distorcer estatisticas de duracao).
