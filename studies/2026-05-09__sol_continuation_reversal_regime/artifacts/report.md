# SOL Continuation vs Reversal by Regime

- base timeframe: `5m`
- context timeframe: `1h` trailing 12h return + `4h` trailing 24h return
- impulse threshold: top `10%` of `|5m return|` => `21.63` bps
- vol regime cutoffs: low<=`6.95` mid<=`10.58` high>`10.58`
- events analyzed: `861`

## Baseline H+1

| bucket | events | avg_cont_bps | cont_rate | avg_rev_bps |
|---|---:|---:|---:|---:|
| bear | 422 | -1.22 | 0.408 | 1.22 |
| bull | 439 | -2.11 | 0.399 | 2.11 |

## Baseline H+3

| bucket | events | avg_cont_bps | cont_rate | avg_rev_bps |
|---|---:|---:|---:|---:|
| bear | 422 | -1.41 | 0.424 | 1.41 |
| bull | 439 | -0.99 | 0.446 | 0.99 |

## Baseline H+12

| bucket | events | avg_cont_bps | cont_rate | avg_rev_bps |
|---|---:|---:|---:|---:|
| bear | 422 | -4.15 | 0.441 | 4.15 |
| bull | 439 | 1.92 | 0.465 | -1.92 |

## By Direction Context H+3

| bucket | events | avg_cont_bps | cont_rate | avg_rev_bps |
|---|---:|---:|---:|---:|
| bear / aligned_down | 146 | 4.16 | 0.425 | -4.16 |
| bear / aligned_up | 172 | -6.28 | 0.424 | 6.28 |
| bear / mixed | 104 | -1.17 | 0.423 | 1.17 |
| bull / aligned_down | 77 | -8.68 | 0.338 | 8.68 |
| bull / aligned_up | 259 | 3.61 | 0.486 | -3.61 |
| bull / mixed | 103 | -6.82 | 0.427 | 6.82 |

## By Direction Context H+12

| bucket | events | avg_cont_bps | cont_rate | avg_rev_bps |
|---|---:|---:|---:|---:|
| bear / aligned_down | 146 | 0.41 | 0.445 | -0.41 |
| bear / aligned_up | 172 | -12.88 | 0.401 | 12.88 |
| bear / mixed | 104 | 3.86 | 0.500 | -3.86 |
| bull / aligned_down | 77 | -12.80 | 0.416 | 12.80 |
| bull / aligned_up | 259 | 15.08 | 0.514 | -15.08 |
| bull / mixed | 103 | -20.18 | 0.379 | 20.18 |

- buckets ranqueados exigem no mínimo `20` eventos

## Best/Worst Buckets H+3

| bucket | events | avg_cont_bps | cont_rate | avg_rev_bps |
|---|---:|---:|---:|---:|
| bull / aligned_up / mid | 42 | 5.81 | 0.452 | -5.81 |
| bear / aligned_down / mid | 39 | 4.55 | 0.436 | -4.55 |
| bear / aligned_down / high | 98 | 4.43 | 0.418 | -4.43 |
| bull / aligned_up / high | 208 | 3.88 | 0.505 | -3.88 |
| bear / mixed / high | 75 | 0.82 | 0.453 | -0.82 |
| bear / aligned_up / high | 140 | -5.93 | 0.421 | 5.93 |
| bull / mixed / mid | 25 | -6.79 | 0.400 | 6.79 |
| bull / mixed / high | 74 | -6.95 | 0.446 | 6.95 |
| bear / mixed / mid | 27 | -7.18 | 0.333 | 7.18 |
| bear / aligned_up / mid | 29 | -7.35 | 0.483 | 7.35 |
| bull / aligned_down / high | 53 | -8.73 | 0.396 | 8.73 |
| bull / aligned_down / mid | 21 | -8.82 | 0.190 | 8.82 |

## Best/Worst Buckets H+12

| bucket | events | avg_cont_bps | cont_rate | avg_rev_bps |
|---|---:|---:|---:|---:|
| bull / aligned_up / high | 208 | 17.67 | 0.519 | -17.67 |
| bull / aligned_up / mid | 42 | 6.71 | 0.500 | -6.71 |
| bear / mixed / high | 75 | 5.82 | 0.533 | -5.82 |
| bear / aligned_down / mid | 39 | 5.44 | 0.410 | -5.44 |
| bull / aligned_down / mid | 21 | -0.45 | 0.524 | 0.45 |
| bear / aligned_down / high | 98 | -1.02 | 0.459 | 1.02 |
| bear / mixed / mid | 27 | -2.70 | 0.370 | 2.70 |
| bear / aligned_up / high | 140 | -11.95 | 0.407 | 11.95 |
| bull / mixed / high | 74 | -13.52 | 0.432 | 13.52 |
| bull / aligned_down / high | 53 | -18.22 | 0.396 | 18.22 |
| bear / aligned_up / mid | 29 | -20.34 | 0.345 | 20.34 |
| bull / mixed / mid | 25 | -40.43 | 0.280 | 40.43 |

## Interpretation

- melhor bucket em `H+3`: `bull / aligned_up / mid` com `5.81` bps por evento.
- pior bucket em `H+3`: `bull / aligned_down / mid` com `-8.82` bps por evento.
- melhor bucket em `H+12`: `bull / aligned_up / high` com `17.67` bps por evento.
- pior bucket em `H+12`: `bull / mixed / mid` com `-40.43` bps por evento.
- continuação positiva significa que seguir a direção do impulso ganhou dinheiro em média.
- valor negativo significa que a leitura correta teria sido reversão, não continuação.
