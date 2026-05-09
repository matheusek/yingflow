# SOL Microstructure Feature Report

- Trades source: `/Users/matheusknop/yingflow/studies/2026-04-23__sol_orderflow_microstructure/artifacts/trades_SOLUSDT_20260423T141913Z.csv`
- Orderbook source: `/Users/matheusknop/yingflow/studies/2026-04-23__sol_orderflow_microstructure/artifacts/orderbook_SOLUSDT_20260423T141913Z.csv`

## Window Features

- mean_spread_bps: `1.168377`
- mean_depth_levels_used_2k: `2.046512`
- mean_book_imbalance: `0.012460`
- mean_impact_buy_2000_bps: `0.593338`
- trades_per_second: `4.251046`
- volume_per_second: `46.790660`
- notional_per_second: `4004.777072`
- signed_notional: `509605.753000`
- buy_ratio: `0.553927`

## Interpretation

- Aqui ja entram `spread`, `depth`, `imbalance`, `impact`, `agressao` e `tape speed` como features numericas.
- O proximo passo e alinhar janelas de trades e book ao timestamp do kline para usar isso no dataset supervisonado.
