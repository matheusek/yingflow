# SOL AI Dataset Report

- Source bars: `8640`
- Dataset rows: `8580`
- Time span: `2026-03-24T18:00:00+00:00` -> `2026-04-23T12:55:00+00:00`
- Horizon: `12` bars
- Walk-forward splits: `21`
- Avg future ret 12 bars: `-0.5408 bps`
- Avg long net ret 12 bars: `-12.7108 bps`
- Avg short net ret 12 bars: `-11.6292 bps`
- Microstructure-covered rows: `0`

## Class Balance

- Triple barrier long: `{-1: 4863, 0: 582, 1: 3135}`
- Best side 12 bars: `{'long': 3122, 'short': 3395, 'flat': 2063}`
- Bullish sweeps: `377`
- Bearish sweeps: `349`

## Walk-forward Windows

- Split 1: train[0:2016] test[2028:2604]
- Split 2: train[288:2304] test[2316:2892]
- Split 3: train[576:2592] test[2604:3180]
- Split 4: train[864:2880] test[2892:3468]
- Split 5: train[1152:3168] test[3180:3756]
- Split 6: train[1440:3456] test[3468:4044]
- Split 7: train[1728:3744] test[3756:4332]
- Split 8: train[2016:4032] test[4044:4620]
- Split 9: train[2304:4320] test[4332:4908]
- Split 10: train[2592:4608] test[4620:5196]
- Split 11: train[2880:4896] test[4908:5484]
- Split 12: train[3168:5184] test[5196:5772]
- Split 13: train[3456:5472] test[5484:6060]
- Split 14: train[3744:5760] test[5772:6348]
- Split 15: train[4032:6048] test[6060:6636]
- Split 16: train[4320:6336] test[6348:6924]
- Split 17: train[4608:6624] test[6636:7212]
- Split 18: train[4896:6912] test[6924:7500]
- Split 19: train[5184:7200] test[7212:7788]
- Split 20: train[5472:7488] test[7500:8076]
- Split 21: train[5760:7776] test[7788:8364]

## Notes

- Features use only current and past candles.
- Net labels subtract taker fee plus half-spread on both sides.
- Triple barrier uses a conservative tie-break: stop wins if stop and target hit in the same bar.
