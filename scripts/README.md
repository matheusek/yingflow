# Scripts

Scripts operacionais do laboratório.

## Famílias atuais

- `collect/`: coleta live e snapshots
- `download/`: download histórico via APIs públicas
- `build/`: montagem e agregação de datasets
- `report/`: relatórios, sumários e estatísticas descritivas
- `study/`: estudos condicionais e análises de hipótese
- `train/`: treino de baseline e filtros
- `backfill/`: promoção e rotulagem retroativa de dados live
- `run/`: backtests, impacto e exemplos operacionais

## Exemplos

- `scripts/collect/bybit_collect_orderflow.py`
- `scripts/download/bybit_download_kline.py`
- `scripts/download/download_research_klines.py`
- `scripts/download/download_research_derivatives.py`
- `scripts/build/build_sol_ai_dataset.py`
- `scripts/report/orderflow_report.py`
- `scripts/study/study_sol_conditional_strategy.py`
- `scripts/train/train_sol_ai_baseline.py`
- `scripts/backfill/backfill_live_tail_labels.py`
- `scripts/run/run_mvp_backtest.py`

## Regra

Se um script deixar de ser específico e virar componente reutilizável, ele deve migrar para `src/yingflow/`.

## Download em lote

Para baixar `SOLUSDT` e `BTCUSDT` em `1m`, `5m` e `15m`:

`python3 scripts/download/download_research_klines.py --days 30`

Para baixar `funding` e `open interest` dos símbolos de pesquisa:

`python3 scripts/download/download_research_derivatives.py`
