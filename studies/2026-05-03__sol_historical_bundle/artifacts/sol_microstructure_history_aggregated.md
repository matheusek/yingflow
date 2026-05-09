# SOL Historical Microstructure Study

- Dataset: `/Users/matheusknop/yingflow/studies/2026-05-03__sol_historical_bundle/artifacts/sol_historical_aggregated.csv`
- Total rows: `8592`
- Rows with microstructure coverage: `0`

## Raw Expectancy On Covered Rows

- long_avg_net_bps: `0.00`
- short_avg_net_bps: `0.00`

## Simple Cuts

- high_buy_ratio>=0.55: count=0 long_avg=0.00 short_avg=0.00
- trade_imbalance>=0.10: count=0 long_avg=0.00 short_avg=0.00
- trade_imbalance<=-0.10: count=0 long_avg=0.00 short_avg=0.00

## Takeaway

- This report only becomes meaningful as promoted microstructure rows accumulate.
- Right now it is the correct historical measurement path, but the current sample may still be too small.
