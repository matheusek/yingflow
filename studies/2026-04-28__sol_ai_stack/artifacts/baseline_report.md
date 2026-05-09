# SOL AI Baseline Report

- Model: `pure-python linear SGD regressor for long/short net bps`
- Decision: choose best predicted side above train-selected threshold
- Dataset rows: `8580`
- Walk-forward splits: `21`
- Trades: `4186`
- Long trades: `1760`
- Short trades: `2426`
- Total realized: `-54337.8229 bps`
- Avg realized per trade: `-12.9808 bps`
- Win rate: `0.4159`

## Per Split

- Split 1: thr=2.0 trades=373 long=181 short=192 total=-4967.73bps avg=-13.32bps win_rate=0.466
- Split 2: thr=12.0 trades=257 long=80 short=177 total=-6257.68bps avg=-24.35bps win_rate=0.350
- Split 3: thr=12.0 trades=349 long=0 short=349 total=-5822.23bps avg=-16.68bps win_rate=0.264
- Split 4: thr=12.0 trades=65 long=22 short=43 total=-122.75bps avg=-1.89bps win_rate=0.477
- Split 5: thr=12.0 trades=96 long=49 short=47 total=255.09bps avg=2.66bps win_rate=0.531
- Split 6: thr=12.0 trades=155 long=20 short=135 total=-3625.12bps avg=-23.39bps win_rate=0.355
- Split 7: thr=12.0 trades=351 long=69 short=282 total=-9264.45bps avg=-26.39bps win_rate=0.330
- Split 8: thr=12.0 trades=108 long=57 short=51 total=84.19bps avg=0.78bps win_rate=0.454
- Split 9: thr=6.0 trades=185 long=54 short=131 total=-558.40bps avg=-3.02bps win_rate=0.481
- Split 10: thr=8.0 trades=103 long=90 short=13 total=1298.58bps avg=12.61bps win_rate=0.631
- Split 11: thr=0.0 trades=357 long=331 short=26 total=-3137.21bps avg=-8.79bps win_rate=0.387
- Split 12: thr=4.0 trades=244 long=127 short=117 total=-860.26bps avg=-3.53bps win_rate=0.467
- Split 13: thr=12.0 trades=230 long=12 short=218 total=-1804.54bps avg=-7.85bps win_rate=0.461
- Split 14: thr=0.0 trades=312 long=150 short=162 total=-1475.33bps avg=-4.73bps win_rate=0.474
- Split 15: thr=12.0 trades=115 long=25 short=90 total=-4419.55bps avg=-38.43bps win_rate=0.426
- Split 16: thr=12.0 trades=173 long=16 short=157 total=-4129.44bps avg=-23.87bps win_rate=0.462
- Split 17: thr=12.0 trades=291 long=184 short=107 total=-4425.70bps avg=-15.21bps win_rate=0.399
- Split 18: thr=12.0 trades=65 long=59 short=6 total=-1401.70bps avg=-21.56bps win_rate=0.277
- Split 19: thr=12.0 trades=128 long=40 short=88 total=-856.64bps avg=-6.69bps win_rate=0.492
- Split 20: thr=10.0 trades=85 long=69 short=16 total=-1804.33bps avg=-21.23bps win_rate=0.353
- Split 21: thr=12.0 trades=144 long=125 short=19 total=-1042.63bps avg=-7.24bps win_rate=0.465

## Notes

- Isto e apenas baseline de pesquisa, nao modelo de producao.
- O threshold e escolhido dentro do treino para reduzir operacao em edge fraco.
- Sem contexto de BTC/ETH, funding, OI ou microestrutura ao vivo.
