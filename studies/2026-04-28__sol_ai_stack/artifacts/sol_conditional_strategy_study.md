# SOL Conditional Strategy Study

- Dataset: `/Users/matheusknop/yingflow/studies/2026-04-28__sol_ai_stack/artifacts/sol_ai_dataset_fullstack_plus_live.csv`
- Rows: `8592`

## Ranked Conditions

- microstructure_absorption_template: trades=0 long=0 short=0 avg=0.00bps total=0.00bps win_rate=0.000 micro_rows=0
- microstructure_momentum_template: trades=0 long=0 short=0 avg=0.00bps total=0.00bps win_rate=0.000 micro_rows=0
- oi_expansion_trend: trades=369 long=168 short=201 avg=-0.34bps total=-127.08bps win_rate=0.423 micro_rows=0
- trend_displacement_btc_aligned: trades=230 long=110 short=120 avg=-1.83bps total=-421.48bps win_rate=0.448 micro_rows=0
- sweep_reversal_with_regime_filter: trades=217 long=123 short=94 avg=-14.31bps total=-3104.69bps win_rate=0.415 micro_rows=0
- fvg_continuation_with_relative_strength: trades=888 long=429 short=459 avg=-19.66bps total=-17458.92bps win_rate=0.304 micro_rows=0

## Interpretation

- Best current conditional template: `microstructure_absorption_template` with `0.00bps/trade` over `0` trades.
- Templates with `micro_rows=0` are ready for future data but cannot validate microstructure yet.
- If all templates stay negative, the next move is stronger conditioning or discarding the setup family.
