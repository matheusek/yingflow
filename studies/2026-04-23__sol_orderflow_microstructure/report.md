# Study 003: SOLUSDT Order Flow (Bybit) – Microstructure Report

Trades file: `/Users/matheusknop/yingflow/studies/2026-04-23__sol_orderflow_microstructure/artifacts/trades_SOLUSDT_20260423T142256Z.csv`
Orderbook file: `/Users/matheusknop/yingflow/studies/2026-04-23__sol_orderflow_microstructure/artifacts/orderbook_SOLUSDT_20260423T142256Z.csv`

## Activity

- trades=262 duration_s=56.95 trades_per_s=4.6009
- total_notional=153533.65 notional_per_s=2696.17

## Spread / Impact / Imbalance (orderbook snapshots)

- spread_bps mean=1.167374 median=1.167610 p95=1.168020
- impact_bps(avg buy/sell, notional=collector setting) mean=0.588904 p95=0.584078
- book_imbalance_topN mean=0.002504 median=-0.009629 p05=-0.107818 p95=0.170859

## Trade Imbalance (rolling 60s, notional-based)

- imbalance mean=0.714576 median=0.843017 p05=-0.727283 p95=0.933654

## Notes

- Isso ainda nao e edge: e baseline de microestrutura para calibrar slippage, filtros e horarios.
- Proximo passo: coletar 1-3 dias (varios horarios) e medir estabilidade por regime/volatilidade.
