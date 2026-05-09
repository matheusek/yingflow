# SOL AI Baseline Report

- Model: `pure-python linear SGD regressor for long/short net bps`
- Decision: choose best predicted side above train-selected threshold
- Dataset rows: `8580`
- Walk-forward splits: `21`
- Trades: `5896`
- Long trades: `3019`
- Short trades: `2877`
- Total realized: `-76962.0052 bps`
- Avg realized per trade: `-13.0533 bps`
- Win rate: `0.3901`

## Per Split

- Split 1: thr=12.0 trades=357 long=121 short=236 total=-2822.84bps avg=-7.91bps win_rate=0.459
- Split 2: thr=12.0 trades=292 long=238 short=54 total=-7171.50bps avg=-24.56bps win_rate=0.373
- Split 3: thr=12.0 trades=463 long=0 short=463 total=-7123.60bps avg=-15.39bps win_rate=0.261
- Split 4: thr=12.0 trades=103 long=60 short=43 total=154.42bps avg=1.50bps win_rate=0.456
- Split 5: thr=12.0 trades=154 long=129 short=25 total=1436.08bps avg=9.33bps win_rate=0.500
- Split 6: thr=12.0 trades=200 long=56 short=144 total=-1126.29bps avg=-5.63bps win_rate=0.400
- Split 7: thr=12.0 trades=358 long=63 short=295 total=-8063.33bps avg=-22.52bps win_rate=0.349
- Split 8: thr=12.0 trades=262 long=39 short=223 total=-3050.17bps avg=-11.64bps win_rate=0.385
- Split 9: thr=12.0 trades=468 long=1 short=467 total=-10134.51bps avg=-21.65bps win_rate=0.331
- Split 10: thr=12.0 trades=446 long=445 short=1 total=-595.76bps avg=-1.34bps win_rate=0.460
- Split 11: thr=10.0 trades=375 long=373 short=2 total=-6623.46bps avg=-17.66bps win_rate=0.328
- Split 12: thr=0.0 trades=519 long=494 short=25 total=-6274.29bps avg=-12.09bps win_rate=0.364
- Split 13: thr=12.0 trades=301 long=6 short=295 total=-3400.66bps avg=-11.30bps win_rate=0.452
- Split 14: thr=4.0 trades=295 long=219 short=76 total=-1305.21bps avg=-4.42bps win_rate=0.471
- Split 15: thr=12.0 trades=224 long=154 short=70 total=-5356.79bps avg=-23.91bps win_rate=0.424
- Split 16: thr=12.0 trades=210 long=33 short=177 total=-4175.37bps avg=-19.88bps win_rate=0.443
- Split 17: thr=12.0 trades=334 long=190 short=144 total=-3976.26bps avg=-11.90bps win_rate=0.404
- Split 18: thr=12.0 trades=195 long=155 short=40 total=-4745.49bps avg=-24.34bps win_rate=0.231
- Split 19: thr=12.0 trades=140 long=77 short=63 total=-1128.69bps avg=-8.06bps win_rate=0.529
- Split 20: thr=12.0 trades=66 long=50 short=16 total=-1494.45bps avg=-22.64bps win_rate=0.379
- Split 21: thr=12.0 trades=134 long=116 short=18 total=16.16bps avg=0.12bps win_rate=0.463

## Notes

- Isto e apenas baseline de pesquisa, nao modelo de producao.
- O threshold e escolhido dentro do treino para reduzir operacao em edge fraco.
- Sem microestrutura ao vivo; usa apenas contexto tabular alinhado no timestamp.
