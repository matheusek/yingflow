# SOLUSDT Statistical Profile

Objetivo: medir o comportamento estatístico da `SOL` em múltiplos timeframes, separando leitura tática de leitura de regime.

## Interpretação Rápida

- `1m`, `5m`, `15m`: execução, ruído, micro-movimento e janelas táticas.
- `1h`, `4h`: persistência, regime e contexto direcional.
- `1d`: estrutura ampla, assimetria e ambiente de mercado.

## 1m

- período: `2026-04-09T05:42:00+00:00` -> `2026-05-09T05:41:00+00:00`
- barras: `43200`
- retorno log por barra: mean=0.0301 stdev=6.6250 skew=-0.000 ex_kurt=9.451
- quantis retorno: p01=-18.7555 p05=-9.7372 p50=0.0000 p95=9.7302 p99=18.5274
- |ret| bps: mean=4.4890 p95=13.1417 p99=22.7698
- range bps: mean=8.108 median=6.737 p95=19.415 p99=32.233
- autocorr retorno: lag1=-0.0160 lag2=-0.0133 lag3=0.0039
- autocorr |ret|: lag1=0.2539 lag2=0.2041 lag3=0.1768
- efficiency ratio diário: mean=0.028 p25=0.013 p75=0.042

Perfil por sessão UTC (`|ret|` médio em bps):

- asia: 4.0332
- europe: 3.8409
- us: 5.2483
- transition: 4.5155

Horas UTC mais voláteis por `|ret|` médio:

- 14:00 -> 6.5177 bps
- 15:00 -> 6.3146 bps
- 13:00 -> 5.9350 bps
- 16:00 -> 5.4199 bps
- 17:00 -> 5.2324 bps

Horas UTC mais calmas por `|ret|` médio:

- 04:00 -> 3.4828 bps
- 10:00 -> 3.6177 bps
- 11:00 -> 3.6570 bps
- 06:00 -> 3.6782 bps
- 07:00 -> 3.7433 bps

Extremos do período:

- pior: `2026-04-29T18:09:00+00:00` -> -78.0873 bps
- pior: `2026-04-12T22:00:00+00:00` -> -71.5458 bps
- pior: `2026-04-16T13:52:00+00:00` -> -57.6438 bps
- melhor: `2026-05-08T17:30:00+00:00` -> 93.7214 bps
- melhor: `2026-04-13T22:16:00+00:00` -> 84.3986 bps
- melhor: `2026-04-13T13:48:00+00:00` -> 76.1655 bps

## 5m

- período: `2026-04-09T05:45:00+00:00` -> `2026-05-09T05:40:00+00:00`
- barras: `8640`
- retorno log por barra: mean=0.1524 stdev=14.4129 skew=-0.189 ex_kurt=10.850
- quantis retorno: p01=-39.4610 p05=-21.4852 p50=0.0000 p95=21.9446 p99=39.5394
- |ret| bps: mean=9.7637 p95=29.0549 p99=48.5971
- range bps: mean=19.806 median=16.327 p95=45.152 p99=70.868
- autocorr retorno: lag1=-0.0419 lag2=0.0138 lag3=0.0019
- autocorr |ret|: lag1=0.2320 lag2=0.1773 lag3=0.1766
- efficiency ratio diário: mean=0.065 p25=0.024 p75=0.101

Perfil por sessão UTC (`|ret|` médio em bps):

- asia: 8.6765
- europe: 8.2305
- us: 11.5250
- transition: 10.0182

Horas UTC mais voláteis por `|ret|` médio:

- 15:00 -> 14.1280 bps
- 14:00 -> 13.8517 bps
- 13:00 -> 13.5566 bps
- 22:00 -> 11.8991 bps
- 17:00 -> 11.8544 bps

Horas UTC mais calmas por `|ret|` médio:

- 04:00 -> 7.0081 bps
- 06:00 -> 7.5283 bps
- 11:00 -> 7.5406 bps
- 08:00 -> 7.9005 bps
- 03:00 -> 7.9081 bps

Extremos do período:

- pior: `2026-04-16T13:50:00+00:00` -> -182.8636 bps
- pior: `2026-04-29T18:05:00+00:00` -> -160.3923 bps
- pior: `2026-04-17T09:30:00+00:00` -> -102.3228 bps
- melhor: `2026-05-08T17:30:00+00:00` -> 142.9853 bps
- melhor: `2026-04-09T15:30:00+00:00` -> 119.6750 bps
- melhor: `2026-04-13T13:45:00+00:00` -> 113.2542 bps

## 15m

- período: `2026-04-09T05:45:00+00:00` -> `2026-05-09T05:30:00+00:00`
- barras: `2880`
- retorno log por barra: mean=0.4575 stdev=23.9652 skew=-0.265 ex_kurt=6.959
- quantis retorno: p01=-62.7561 p05=-37.4300 p50=1.1326 p95=37.1481 p99=66.2848
- |ret| bps: mean=16.5807 p95=48.5188 p99=81.2596
- range bps: mean=35.619 median=29.787 p95=77.362 p99=116.988
- autocorr retorno: lag1=0.0104 lag2=-0.0235 lag3=0.0186
- autocorr |ret|: lag1=0.2368 lag2=0.1452 lag3=0.1165
- efficiency ratio diário: mean=0.111 p25=0.028 p75=0.179

Perfil por sessão UTC (`|ret|` médio em bps):

- asia: 14.7673
- europe: 14.0941
- us: 19.5444
- transition: 16.7067

Horas UTC mais voláteis por `|ret|` médio:

- 15:00 -> 25.4130 bps
- 14:00 -> 25.3648 bps
- 13:00 -> 22.1231 bps
- 17:00 -> 20.0535 bps
- 22:00 -> 19.9784 bps

Horas UTC mais calmas por `|ret|` médio:

- 04:00 -> 12.9370 bps
- 08:00 -> 13.2165 bps
- 11:00 -> 13.2591 bps
- 03:00 -> 13.3599 bps
- 23:00 -> 13.4351 bps

Extremos do período:

- pior: `2026-04-12T01:30:00+00:00` -> -222.1252 bps
- pior: `2026-04-29T18:00:00+00:00` -> -169.3725 bps
- pior: `2026-05-04T10:00:00+00:00` -> -141.0227 bps
- melhor: `2026-04-09T15:30:00+00:00` -> 134.0843 bps
- melhor: `2026-04-16T18:45:00+00:00` -> 131.2830 bps
- melhor: `2026-05-08T17:30:00+00:00` -> 129.8720 bps

## 1h

- período: `2025-05-09T07:00:00+00:00` -> `2026-05-09T06:00:00+00:00`
- barras: `8760`
- retorno log por barra: mean=-0.6455 stdev=77.1130 skew=-0.293 ex_kurt=5.599
- quantis retorno: p01=-220.5130 p05=-121.2051 p50=1.1173 p95=115.5458 p99=208.9756
- |ret| bps: mean=53.2049 p95=157.1238 p99=269.1488
- range bps: mean=113.119 median=93.459 p95=246.952 p99=383.223
- autocorr retorno: lag1=0.0135 lag2=-0.0077 lag3=0.0078
- autocorr |ret|: lag1=0.2138 lag2=0.1341 lag3=0.1179
- efficiency ratio diário: mean=0.226 p25=0.114 p75=0.326

Perfil por sessão UTC (`|ret|` médio em bps):

- asia: 49.0603
- europe: 43.8894
- us: 62.8377
- transition: 49.7187

Horas UTC mais voláteis por `|ret|` médio:

- 14:00 -> 80.0108 bps
- 15:00 -> 79.1773 bps
- 17:00 -> 66.8338 bps
- 16:00 -> 65.1125 bps
- 13:00 -> 60.4788 bps

Horas UTC mais calmas por `|ret|` médio:

- 11:00 -> 39.1866 bps
- 10:00 -> 41.2739 bps
- 04:00 -> 44.1091 bps
- 07:00 -> 44.5455 bps
- 06:00 -> 45.7360 bps

Extremos do período:

- pior: `2025-11-03T15:00:00+00:00` -> -560.4475 bps
- pior: `2026-02-28T06:00:00+00:00` -> -507.0587 bps
- pior: `2025-10-10T21:00:00+00:00` -> -489.8088 bps
- melhor: `2025-08-22T14:00:00+00:00` -> 620.8965 bps
- melhor: `2026-02-06T01:00:00+00:00` -> 524.1261 bps
- melhor: `2025-05-09T10:00:00+00:00` -> 445.4844 bps

## 4h

- período: `2025-05-09T08:00:00+00:00` -> `2026-05-09T04:00:00+00:00`
- barras: `2190`
- retorno log por barra: mean=-2.7795 stdev=152.1802 skew=-0.355 ex_kurt=3.156
- quantis retorno: p01=-466.8934 p05=-251.9137 p50=0.0000 p95=236.2057 p99=368.9816
- |ret| bps: mean=108.5127 p95=310.5399 p99=514.4400
- range bps: mean=231.255 median=196.133 p95=500.359 p99=700.578
- autocorr retorno: lag1=0.0497 lag2=-0.0415 lag3=0.0207
- autocorr |ret|: lag1=0.1571 lag2=0.0546 lag3=0.0569
- efficiency ratio diário: mean=0.499 p25=0.241 p75=0.755

Perfil por sessão UTC (`|ret|` médio em bps):

- asia: 100.1408
- europe: 109.5235
- us: 115.8753
- transition: nan

Extremos do período:

- pior: `2025-10-10T20:00:00+00:00` -> -875.8296 bps
- pior: `2025-12-18T16:00:00+00:00` -> -810.7689 bps
- pior: `2025-11-13T16:00:00+00:00` -> -704.5023 bps
- melhor: `2025-08-22T12:00:00+00:00` -> 751.5802 bps
- melhor: `2025-12-02T12:00:00+00:00` -> 716.8212 bps
- melhor: `2026-03-02T12:00:00+00:00` -> 574.7643 bps

## 1d

- período: `2025-05-10T00:00:00+00:00` -> `2026-05-09T00:00:00+00:00`
- barras: `365`
- retorno log por barra: mean=-17.6076 stdev=379.9210 skew=-0.211 ex_kurt=1.669
- quantis retorno: p01=-1010.0684 p05=-587.2892 p50=-6.9878 p95=587.9271 p99=974.6263
- |ret| bps: mean=287.4913 p95=691.0456 p99=1091.7168
- range bps: mean=601.798 median=548.200 p95=1088.983 p99=1681.523
- autocorr retorno: lag1=0.0242 lag2=-0.1465 lag3=-0.0904
- autocorr |ret|: lag1=0.1786 lag2=0.1170 lag3=0.0834
- efficiency ratio semanal: mean=0.430 p25=0.183 p75=0.662

Extremos do período:

- pior: `2026-02-05T00:00:00+00:00` -> -1621.1016 bps
- pior: `2025-10-10T00:00:00+00:00` -> -1608.9012 bps
- pior: `2025-11-03T00:00:00+00:00` -> -1231.7237 bps
- melhor: `2026-02-06T00:00:00+00:00` -> 1100.6209 bps
- melhor: `2026-02-25T00:00:00+00:00` -> 1086.4874 bps
- melhor: `2025-08-22T00:00:00+00:00` -> 1072.7280 bps

## Takeaways Operacionais

- este relatório não mede edge; ele mede o terreno onde o edge teria que existir
- a próxima camada correta é condicionar continuação/reversão por regime de volatilidade e por contexto de `1h` e `4h`
- timeframes baixos devem ser lidos sempre à luz dos timeframes maiores, não isoladamente
