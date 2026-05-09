# SOL Entry Structure Study

- target bucket: `bull / aligned_up / high`
- impulse base threshold from full sample: `21.63` bps
- target bucket events: `208`
- top quartile impulse cutoff inside bucket: `39.61` bps

## Entry Variants

| variant | events | h3 | h6 | h12 | mfe12 | mae12 | win_h12 |
|---|---:|---:|---:|---:|---:|---:|---:|
| immediate_next_close | 208 | 3.88 | 7.28 | 17.67 | 68.37 | -60.75 | 0.519 |
| delay_1_bar | 208 | 4.96 | 10.85 | 17.66 | 70.47 | -49.22 | 0.524 |
| delay_2_bars | 208 | 4.91 | 10.19 | 19.63 | 68.54 | -48.38 | 0.534 |
| one_bar_pullback_only | 114 | 6.79 | 9.17 | 13.17 | 69.03 | -46.35 | 0.500 |
| exclude_top_quartile_impulse | 156 | 2.77 | 5.62 | 16.46 | 62.74 | -54.35 | 0.513 |

## Session Mix

- asia: 37 eventos
- europe: 17 eventos
- us: 138 eventos
- transition: 16 eventos

## Interpretation

- melhor variante bruta por `H+12`: `delay_2_bars` com `19.63` bps, `MFE12=68.54` e `MAE12=-48.38`.
- se atrasar reduz `MAE` sem matar muito `H+12`, isso sugere que entrada imediata está pagando esticamento.
- se filtro de impulso extremo melhora o perfil, então o problema é overextension e não a tese de continuação em si.
- se pullback curto melhora pouco mas destrói amostra, ele talvez não sirva como regra base.
