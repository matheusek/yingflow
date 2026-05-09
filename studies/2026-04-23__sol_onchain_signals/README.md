# Study 004: Solana On-chain Signals (Regime)

Escolhi 3 sinais on-chain que tendem a ser uteis intraday e que da pra coletar via Solana JSON-RPC sem indexador:

1. **TPS (atividade)** via `getRecentPerformanceSamples`
2. **Slots/s e tx/slot (estabilidade/carga)** via `getRecentPerformanceSamples`
3. **Priority fee (congestao)** via `getRecentPrioritizationFees` (quando o endpoint suporta)

Esses sinais entram como **filtro de regime** (no-trade / reduce risk) e nao como sinal primario.

## Coleta (10 min exemplo)

`python3 scripts/collect/solana_collect_signals.py --duration 600 --poll 10 --out studies/2026-04-23__sol_onchain_signals/artifacts/solana_signals_10m.csv`

## Relatorio

`python3 scripts/report/solana_signals_report.py --csv studies/2026-04-23__sol_onchain_signals/artifacts/solana_signals_10m.csv --out-md studies/2026-04-23__sol_onchain_signals/report.md`

## Nota importante

O endpoint publico `https://api.mainnet-beta.solana.com` pode rate-limitar e nem sempre expor priority fees.
Para pesquisa seria, use um RPC pago e constante.
