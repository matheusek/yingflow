# SOL Historical Smart Money Study

- Dataset: `/Users/matheusknop/yingflow/studies/2026-04-28__sol_ai_stack/artifacts/sol_ai_dataset_fullstack.csv`
- Rows: `8580`

## Event Expectancy

- sweep_plus_choch_up: count=0 long_avg=0.00bps short_avg=0.00bps best=long best_avg=0.00bps
- sweep_plus_choch_down: count=0 long_avg=0.00bps short_avg=0.00bps best=long best_avg=0.00bps
- disp_plus_bos_up: count=140 long_avg=-2.84bps short_avg=-21.50bps best=long best_avg=-2.84bps
- disp_plus_bos_down: count=167 long_avg=-19.47bps short_avg=-4.87bps best=short best_avg=-4.87bps
- choch_up: count=144 long_avg=-8.36bps short_avg=-15.98bps best=long best_avg=-8.36bps
- displacement_up: count=387 long_avg=-15.40bps short_avg=-8.94bps best=short best_avg=-8.94bps
- bullish_sweep: count=377 long_avg=-15.17bps short_avg=-9.17bps best=short best_avg=-9.17bps
- bullish_fvg: count=847 long_avg=-15.14bps short_avg=-9.20bps best=short best_avg=-9.20bps
- choch_down: count=143 long_avg=-13.98bps short_avg=-10.36bps best=short best_avg=-10.36bps
- bearish_fvg: count=833 long_avg=-10.37bps short_avg=-13.97bps best=long best_avg=-10.37bps

## Prototype Strategies

- reversal_sweeps: trades=0 long=0 short=0 total=0.00bps avg=0.00bps win_rate=0.000
- continuation_displacement: trades=307 long=140 short=167 total=-1211.37bps avg=-3.95bps win_rate=0.427
- choch_with_fvg: trades=83 long=41 short=42 total=-1405.45bps avg=-16.93bps win_rate=0.325
- sweeps_with_btc_alignment: trades=80 long=42 short=38 total=-1422.98bps avg=-17.79bps win_rate=0.438

## Takeaway

- Best raw event in this run: `sweep_plus_choch_up` with `long` expectancy `0.00bps`.
- Best prototype strategy in this run: `reversal_sweeps` with `0.00bps/trade`.
- If the best strategy is still negative, the correct move is to discard these combinations or add better conditioning, not force a setup.
