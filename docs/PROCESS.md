# Processo (Rascunho)

1. Hipótese em `theory/` (o que, por que, quando deve funcionar, quando deve falhar).
2. Definir métricas de validação e custos (comissão + slippage).
3. Estudo rápido em `studies/` com recorte claro e resultado reproduzível.
4. Se passar no estudo: implementar em `src/` com testes mínimos e replicar o estudo.
5. Só depois: backtest mais amplo / walk-forward / stress (regimes, volatilidade, gaps).

## Memória operacional

- atualizar `docs/CURRENT_STATE.md` ao parar um ciclo de trabalho
- registrar decisões permanentes em `docs/RESEARCH_LOG.md`
- ao iniciar nova sessão, ler esses dois arquivos antes de continuar
