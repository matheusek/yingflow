# Current State

Atualize este arquivo ao encerrar uma sessão relevante.

## Agora

- foco ativo: `SOLUSDT`
- objetivo atual: construir leitura estatística base da `SOL` antes de partir para estudos condicionais
- estudo em andamento: `2026-05-09__sol_entry_structure`
- timeframe principal: leitura conjunta de `1m`, `5m`, `15m`, `1h`, `4h`, `1d`
- status: estudo de estrutura de entrada sugere que atraso de 1-2 barras melhora o bucket bom; próximo passo é formalizar hipótese sem ainda chamar de estratégia validada

## Últimos passos concluídos

- repositório reorganizado com memória operacional em `docs/CURRENT_STATE.md` e `docs/RESEARCH_LOG.md`
- downloads de `SOL`, `BTC`, `ETH`, `XRP` e `AVAX` criados para klines, funding e open interest
- estudo `2026-05-09__sol_statistical_profile` criado com relatório multi-timeframe da `SOL`
- estudo `2026-05-09__sol_continuation_reversal_regime` criado para medir impulso `5m` vs contexto de `1h`/`4h`
- estudo `2026-05-09__sol_pre_strategy_diagnostics` criado com `MAE/MFE`, duração do edge e leitura por sessão
- estudo `2026-05-09__sol_entry_structure` criado para comparar timing e filtro de entrada dentro do bucket bom

## Próximo passo exato

- abrir `studies/2026-05-09__sol_entry_structure/artifacts/report.md`
- formalizar hipótese baseada em `delay_1_bar` ou `delay_2_bars`, ainda sem chamar de setup validado

## Arquivos-chave

- `docs/SOL_RESEARCH_ROADMAP.md`
- `studies/2026-05-09__sol_statistical_profile/README.md`
- `studies/2026-05-09__sol_statistical_profile/artifacts/report.md`
- `studies/2026-05-09__sol_continuation_reversal_regime/artifacts/report.md`
- `studies/2026-05-09__sol_pre_strategy_diagnostics/artifacts/report.md`
- `studies/2026-05-09__sol_entry_structure/artifacts/report.md`
- `scripts/report/sol_statistical_profile.py`
- `scripts/study/sol_continuation_reversal_regime.py`
- `scripts/study/sol_pre_strategy_diagnostics.py`
- `scripts/study/sol_entry_structure_study.py`

## Dados disponíveis

- klines:
  - `SOLUSDT`: `1m`, `5m`, `15m`, `1h`, `4h`, `1d`
  - outros ativos: usar só como contexto ou comparação futura
- derivativos:
  - `funding`
  - `open_interest`

## Observações

- manter este arquivo curto
- aqui entra só o estado operacional atual
- decisões permanentes vão para `docs/RESEARCH_LOG.md`
