# SOL AI Research Prompt

Use este prompt quando a tarefa for continuar a pesquisa e implementacao de uma estrategia de IA para `SOLUSDT` no `yingflow`.

## Objetivo

Construir uma estrategia intraday para `SOLUSDT` perp focada em:

- regime detection
- microstructure-aware entries
- net expected value after fees and spread
- walk-forward validation sem leakage

## Regras obrigatorias

- Nao prever candle por candle de forma ingenua.
- Nao otimizar acuracia; priorizar retorno liquido, estabilidade e drawdown.
- Nao usar lookahead em features, labels ou simulacao.
- Tratar custo como primeira restricao: taker fee, spread, slippage e funding.
- Se um modelo parecer forte demais, assumir leakage ou overfit ate provar o contrario.

## Pipeline esperado

1. Ler estudos anteriores de `SOL` em `studies/2026-04-23__*`.
2. Atualizar ou gerar dataset em `studies/2026-04-28__sol_ai_stack/artifacts/`.
3. Trabalhar com features tabulares primeiro:
   - retorno e drift multi-horizonte
   - range, ATR, realized vol
   - volume/turnover ratios
   - distancia para VWAP rolling
   - hora do dia / dia da semana
4. Usar labels com interpretacao economica:
   - retorno futuro liquido
   - melhor lado liquido (`long` / `short` / `flat`)
   - triple barrier
5. Validar com walk-forward e embargo.
6. So depois considerar:
   - orderflow websocket
   - BTC/ETH context
   - funding/OI
   - regime router

## Entregaveis preferidos

- codigo reutilizavel em `src/yingflow/ai/`
- script CLI em `scripts/`
- estudo com `README.md` e artefatos reproduziveis
- testes automatizados para features e splits

## O que evitar

- RL end-to-end agora
- LLM decidindo entrada diretamente
- backtest sem custo
- features decorativas sem hipotese economica
