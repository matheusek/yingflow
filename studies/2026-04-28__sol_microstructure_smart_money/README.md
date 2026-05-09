# Study 007: SOL Microstructure + Smart Money Proxies

Objetivo: sair do tabular macro fraco e testar duas familias mais promissoras para `SOLUSDT` intraday:

- microestrutura real
- proxies objetivas de `smart money`

## Microestrutura

Features alvo:

- spread
- imbalance de book
- agressao buy/sell
- depth
- impact
- tape speed
- absorcao proxy

## Smart Money Objetivo

Features alvo:

- swing highs/lows confirmados
- liquidity sweeps
- displacement
- FVG
- BOS / CHOCH

## Regra do estudo

Nada aqui pode depender de interpretacao visual subjetiva.

Se a regra nao puder ser codificada e testada barra a barra, ela nao entra.

## Entregaveis

- modulo de features de microestrutura
- modulo de features de `smart money`
- relatorios reproduziveis em cima de artifacts de `SOL`
- testes unitarios

## Coleta alinhada

Para testar microestrutura dentro do dataset supervisionado, a coleta precisa cobrir o mesmo intervalo das barras usadas no treino.

Fluxo operacional:

`python3 scripts/collect/collect_sol_fullstack_bundle.py --duration 600 --poll 1 --insecure`

Esse fluxo:

- coleta `trades + orderbook` da `SOL`
- baixa `SOL`, `BTC`, `ETH`, funding e `open interest`
- rebuilda o dataset full-stack alinhado com os arquivos gerados

## Ciclo de backfill

Depois que o futuro das barras live existir no kline, o backfill correto e:

`python3 scripts/backfill/backfill_live_tail_labels.py --live-tail-csv <live_tail.csv> --kline-csv <kline.csv> --labeled-csv <labeled.csv> --promoted-csv <promoted.csv> --report-md <report.md>`

Se quiser reincorporar no treino:

`python3 scripts/backfill/append_promoted_rows.py --base-dataset-csv <base.csv> --promoted-csv <promoted.csv> --out-csv <merged.csv>`
