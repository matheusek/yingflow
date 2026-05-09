# Study 006: SOL AI Stack (Features + Labels + Walk-Forward)

Objetivo: transformar o laboratorio atual de `SOLUSDT` em uma base de pesquisa para IA tabular,
com dataset reproduzivel, labels liquidos de custo e splits walk-forward.

## O que este estudo adiciona

- features multi-horizonte sem lookahead
- labels de retorno futuro e retorno liquido por lado
- `best_side` (`long`, `short`, `flat`) para meta-decisao
- `triple barrier` para classificacao mais robusta
- janelas walk-forward com embargo

## Rodar

Usando o kline de 30 dias ja baixado no Study 001:

`python3 scripts/build/build_sol_ai_dataset.py --kline-csv studies/2026-04-23__sol_bybit_costs/artifacts/bybit_kline_SOLUSDT_5m_30d.csv --dataset-csv studies/2026-04-28__sol_ai_stack/artifacts/sol_ai_dataset.csv --report-md studies/2026-04-28__sol_ai_stack/artifacts/report.md`

## Saidas

- `artifacts/sol_ai_dataset.csv`
- `artifacts/report.md`

## Status

Esta etapa ainda nao treina modelo. Ela prepara o que faltava para treinar com criterio:

- base supervisionada
- labels orientados a EV liquido
- validacao temporal reproduzivel

Os proximos passos corretos sao:

1. adicionar contexto `BTC`, `ETH`, funding e OI
2. incorporar microestrutura real via WebSocket
3. treinar modelo tabular simples e comparar contra baselines

## Baseline executavel

`python3 scripts/train/train_sol_ai_baseline.py --dataset-csv studies/2026-04-28__sol_ai_stack/artifacts/sol_ai_dataset.csv --predictions-csv studies/2026-04-28__sol_ai_stack/artifacts/baseline_predictions.csv --report-md studies/2026-04-28__sol_ai_stack/artifacts/baseline_report.md`
