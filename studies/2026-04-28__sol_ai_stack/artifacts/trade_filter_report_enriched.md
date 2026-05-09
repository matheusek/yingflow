# SOL Trade Filter Report

- Model: `opportunity regressor + long/short regressors`
- Decision: trade only when predicted opportunity exceeds the train-selected threshold
- Dataset rows: `8580`
- Walk-forward splits: `21`
- Predicted trades: `10126`
- Long trades: `5236`
- Short trades: `4890`
- Total realized: `-119917.8675 bps`
- Avg realized per trade: `-11.8426 bps`
- Win rate: `0.3950`

## Per Split

- Split 1: thr=20.0 trades=534 long=191 short=343 total=-4900.37bps avg=-9.18bps win_rate=0.438
- Split 2: thr=20.0 trades=497 long=386 short=111 total=-12945.14bps avg=-26.05bps win_rate=0.352
- Split 3: thr=20.0 trades=529 long=9 short=520 total=-9348.14bps avg=-17.67bps win_rate=0.248
- Split 4: thr=20.0 trades=217 long=122 short=95 total=-152.09bps avg=-0.70bps win_rate=0.419
- Split 5: thr=20.0 trades=357 long=243 short=114 total=-186.16bps avg=-0.52bps win_rate=0.465
- Split 6: thr=20.0 trades=517 long=194 short=323 total=-3939.88bps avg=-7.62bps win_rate=0.406
- Split 7: thr=20.0 trades=542 long=136 short=406 total=-12286.88bps avg=-22.67bps win_rate=0.347
- Split 8: thr=20.0 trades=551 long=94 short=457 total=-6315.75bps avg=-11.46bps win_rate=0.396
- Split 9: thr=20.0 trades=572 long=22 short=550 total=-10478.72bps avg=-18.32bps win_rate=0.358
- Split 10: thr=20.0 trades=568 long=553 short=15 total=-2915.36bps avg=-5.13bps win_rate=0.430
- Split 11: thr=20.0 trades=470 long=429 short=41 total=-7458.09bps avg=-15.87bps win_rate=0.330
- Split 12: thr=12.0 trades=564 long=510 short=54 total=-6133.91bps avg=-10.88bps win_rate=0.378
- Split 13: thr=20.0 trades=554 long=65 short=489 total=-6297.01bps avg=-11.37bps win_rate=0.424
- Split 14: thr=20.0 trades=549 long=386 short=163 total=-1972.08bps avg=-3.59bps win_rate=0.481
- Split 15: thr=20.0 trades=453 long=289 short=164 total=-6951.36bps avg=-15.35bps win_rate=0.430
- Split 16: thr=20.0 trades=309 long=118 short=191 total=-2328.12bps avg=-7.53bps win_rate=0.456
- Split 17: thr=12.0 trades=431 long=295 short=136 total=-8382.01bps avg=-19.45bps win_rate=0.339
- Split 18: thr=20.0 trades=480 long=323 short=157 total=-7653.65bps avg=-15.95bps win_rate=0.342
- Split 19: thr=20.0 trades=410 long=197 short=213 total=-5788.81bps avg=-14.12bps win_rate=0.383
- Split 20: thr=20.0 trades=517 long=316 short=201 total=-3599.08bps avg=-6.96bps win_rate=0.412
- Split 21: thr=20.0 trades=505 long=358 short=147 total=114.74bps avg=0.23bps win_rate=0.505

## Notes

- Objetivo aqui e reduzir overtrading, nao acertar direcao em toda barra.
- Se isso nao reduzir o dano, o proximo passo e microestrutura, nao mais tuning linear.
