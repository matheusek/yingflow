# Study 004: Solana On-chain Signals (Regime Proxies)

Fonte: `/Users/matheusknop/yingflow/studies/2026-04-23__sol_onchain_signals/artifacts/solana_signals_90s.csv`

## Cluster Activity

- tps: n=8 mean=3141.7375 median=3250.4000 p05=2960.6333 p95=3250.4000 min=2960.6333 max=3250.4000
- slots_per_s: n=8 mean=2.5000 median=2.5000 p05=2.5000 p95=2.5000 min=2.5000 max=2.5000
- tx_per_slot: n=8 mean=1256.6950 median=1300.1600 p05=1184.2533 p95=1300.1600 min=1184.2533 max=1300.1600

## Congestion (Priority Fee, unidade raw do RPC)

- prio_fee_median: n=8 mean=0.0000 median=0.0000 p05=0.0000 p95=0.0000 min=0.0000 max=0.0000
- prio_fee_p95: n=8 mean=0.0000 median=0.0000 p05=0.0000 p95=0.0000 min=0.0000 max=0.0000

## Notas

- Esses sinais sao proxies de regime/congestao; nao tentam prever candle.
- Para ficar util intraday: coletar por varios dias/horarios e cruzar com vol/range da SOL no perp.
