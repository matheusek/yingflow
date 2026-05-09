# SOL Pre-Strategy Diagnostics

- objetivo: validar se os buckets estatísticos têm espaço operacional antes de virar regra
- impulso base: top `10%` de `|5m return|` => `21.63` bps
- vol local: `low <= 6.95` / `mid <= 10.58` / `high > 10.58`
- eventos totais: `861`
- buckets ranqueados: mínimo de `20` eventos

## Best Buckets by H+12

| bucket | events | h1 | h3 | h6 | h12 | mfe12 | mae12 |
|---|---:|---:|---:|---:|---:|---:|---:|
| bull / aligned_up / high | 208 | -0.29 | 3.88 | 7.28 | 16.30 | 64.25 | -59.32 |
| bear / aligned_down / mid | 39 | 1.50 | 4.55 | 1.95 | 7.43 | 41.87 | -41.09 |
| bull / aligned_up / mid | 42 | -0.37 | 5.81 | 7.01 | 6.46 | 47.84 | -43.04 |
| bear / mixed / high | 75 | -2.67 | 0.82 | 1.98 | 4.91 | 58.75 | -57.52 |
| bull / aligned_down / mid | 21 | -5.38 | -8.82 | -8.06 | 0.94 | 29.40 | -43.29 |
| bear / aligned_down / high | 98 | 1.98 | 4.43 | 1.19 | -3.74 | 52.51 | -57.96 |

## Worst Buckets by H+12

| bucket | events | h1 | h3 | h6 | h12 | mfe12 | mae12 |
|---|---:|---:|---:|---:|---:|---:|---:|
| bull / mixed / mid | 25 | -3.02 | -6.79 | -7.77 | -37.22 | 31.28 | -81.03 |
| bear / aligned_up / mid | 29 | -1.83 | -7.35 | -14.84 | -21.73 | 27.84 | -60.50 |
| bull / aligned_down / high | 53 | -4.90 | -8.73 | -13.21 | -18.52 | 37.01 | -67.51 |
| bull / mixed / high | 74 | -4.75 | -6.95 | -11.99 | -13.25 | 40.92 | -67.24 |
| bear / aligned_up / high | 140 | -2.62 | -5.93 | -6.43 | -10.05 | 47.09 | -65.33 |
| bear / mixed / mid | 27 | -5.32 | -7.18 | -9.33 | -7.77 | 38.56 | -51.25 |

## Hour/Session Splits by H+12

| bucket | events | h1 | h3 | h6 | h12 | mfe12 | mae12 |
|---|---:|---:|---:|---:|---:|---:|---:|
| bear / aligned_up / transition | 22 | 3.47 | 2.44 | 17.56 | 35.12 | 64.34 | -43.85 |
| bull / aligned_up / us | 159 | -0.65 | 5.14 | 7.71 | 18.57 | 66.47 | -60.03 |
| bear / mixed / us | 59 | -3.49 | 0.92 | 4.10 | 9.92 | 67.32 | -59.16 |
| bear / aligned_down / asia | 47 | 5.86 | 12.76 | 11.41 | 9.13 | 53.22 | -47.48 |
| bull / aligned_up / asia | 55 | -0.60 | 2.89 | 6.83 | 8.25 | 44.50 | -45.10 |
| bull / aligned_up / europe | 26 | -2.16 | -5.24 | 1.51 | 7.02 | 43.74 | -46.77 |
| bull / mixed / us | 60 | -1.12 | -6.72 | -14.38 | -26.14 | 42.17 | -83.37 |
| bear / aligned_up / us | 108 | -3.12 | -6.24 | -10.31 | -19.05 | 46.07 | -71.37 |
| bull / aligned_down / us | 36 | -4.08 | -10.25 | -13.73 | -17.73 | 34.42 | -67.18 |
| bear / aligned_up / asia | 31 | -2.30 | -8.24 | -9.04 | -8.57 | 28.41 | -46.11 |
| bear / aligned_down / us | 64 | 0.77 | 0.72 | -2.24 | -7.27 | 50.24 | -57.73 |
| bull / mixed / asia | 20 | -5.98 | -3.69 | -7.40 | -4.11 | 29.42 | -46.41 |

## Execution Proxy by Hour UTC

Horas com maior turnover médio em `1m`:

- 15:00 -> turnover=812620 range=11.51bps oi_delta=2.23bps
- 13:00 -> turnover=810730 range=11.10bps oi_delta=0.06bps
- 14:00 -> turnover=800626 range=11.96bps oi_delta=0.25bps
- 18:00 -> turnover=589767 range=9.20bps oi_delta=0.94bps
- 17:00 -> turnover=584540 range=9.61bps oi_delta=1.63bps

Horas com maior range médio em `1m`:

- 14:00 -> range=11.96bps turnover=800626 oi_delta=0.25bps
- 15:00 -> range=11.51bps turnover=812620 oi_delta=2.23bps
- 13:00 -> range=11.10bps turnover=810730 oi_delta=0.06bps
- 16:00 -> range=9.81bps turnover=545909 oi_delta=0.48bps
- 17:00 -> range=9.61bps turnover=584540 oi_delta=1.63bps

## Interpretation

- melhor bucket operacional bruto: `bull / aligned_up / high` com `H+12=16.30bps`, `MFE12=64.25bps`, `MAE12=-59.32bps`.
- pior bucket operacional bruto: `bull / mixed / mid` com `H+12=-37.22bps`, `MFE12=31.28bps`, `MAE12=-81.03bps`.
- buckets com `MFE` alto e `MAE` controlado merecem hipótese de continuação.
- buckets com `H+12` negativo e `MAE` fundo tendem mais a hipótese de reversão ou veto de entrada.
