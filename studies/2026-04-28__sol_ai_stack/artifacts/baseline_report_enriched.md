# SOL AI Baseline Report

- Model: `pure-python linear SGD regressor for long/short net bps`
- Decision: choose best predicted side above train-selected threshold
- Dataset rows: `8580`
- Walk-forward splits: `21`
- Trades: `5852`
- Long trades: `2994`
- Short trades: `2858`
- Total realized: `-81424.7733 bps`
- Avg realized per trade: `-13.9140 bps`
- Win rate: `0.3850`

## Per Split

- Split 1: thr=10.0 trades=359 long=130 short=229 total=-3409.86bps avg=-9.50bps win_rate=0.454
- Split 2: thr=12.0 trades=293 long=242 short=51 total=-8456.57bps avg=-28.86bps win_rate=0.348
- Split 3: thr=12.0 trades=471 long=0 short=471 total=-7493.18bps avg=-15.91bps win_rate=0.261
- Split 4: thr=12.0 trades=91 long=61 short=30 total=-321.47bps avg=-3.53bps win_rate=0.418
- Split 5: thr=12.0 trades=141 long=122 short=19 total=1837.55bps avg=13.03bps win_rate=0.525
- Split 6: thr=12.0 trades=201 long=52 short=149 total=-563.80bps avg=-2.80bps win_rate=0.393
- Split 7: thr=12.0 trades=362 long=61 short=301 total=-8598.37bps avg=-23.75bps win_rate=0.345
- Split 8: thr=12.0 trades=233 long=28 short=205 total=-3543.39bps avg=-15.21bps win_rate=0.369
- Split 9: thr=10.0 trades=482 long=2 short=480 total=-10153.38bps avg=-21.07bps win_rate=0.336
- Split 10: thr=12.0 trades=428 long=426 short=2 total=-455.30bps avg=-1.06bps win_rate=0.465
- Split 11: thr=8.0 trades=390 long=389 short=1 total=-6838.47bps avg=-17.53bps win_rate=0.321
- Split 12: thr=4.0 trades=494 long=481 short=13 total=-6724.31bps avg=-13.61bps win_rate=0.360
- Split 13: thr=12.0 trades=307 long=2 short=305 total=-3513.10bps avg=-11.44bps win_rate=0.436
- Split 14: thr=2.0 trades=324 long=243 short=81 total=-1194.70bps avg=-3.69bps win_rate=0.488
- Split 15: thr=12.0 trades=232 long=162 short=70 total=-5215.43bps avg=-22.48bps win_rate=0.427
- Split 16: thr=12.0 trades=204 long=24 short=180 total=-4613.59bps avg=-22.62bps win_rate=0.422
- Split 17: thr=12.0 trades=334 long=182 short=152 total=-3879.22bps avg=-11.61bps win_rate=0.407
- Split 18: thr=12.0 trades=181 long=154 short=27 total=-4867.17bps avg=-26.89bps win_rate=0.232
- Split 19: thr=12.0 trades=147 long=85 short=62 total=-1772.58bps avg=-12.06bps win_rate=0.483
- Split 20: thr=12.0 trades=51 long=42 short=9 total=-1578.62bps avg=-30.95bps win_rate=0.275
- Split 21: thr=12.0 trades=127 long=106 short=21 total=-69.81bps avg=-0.55bps win_rate=0.465

## Notes

- Isto e apenas baseline de pesquisa, nao modelo de producao.
- O threshold e escolhido dentro do treino para reduzir operacao em edge fraco.
- Sem microestrutura ao vivo; usa apenas contexto tabular alinhado no timestamp.
