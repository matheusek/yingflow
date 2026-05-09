# Study 001: SOLUSDT Perp (Bybit) – Cost Model Primeiro

Objetivo: antes de falar em “edge”, quantificar o que o sistema precisa vencer em **custos reais**.

Componentes obrigatórios:

- **Trading fee (taker)**: pago na entrada e na saída (round trip).
- **Funding**: pago/recebido apenas se estiver posicionado no timestamp de funding.
- **Slippage**: custo implícito de execução (spread + impacto + drift).

## Defaults (Non-VIP, referência)

- Taker fee (USDT Perp): `0.055%` por lado (entrada) e `0.055%` por lado (saída).
- Funding: intervalo típico 8h (depende do símbolo), com troca em horários UTC.

Esses números são só “ponto de partida”; VIP tier e condições reais mudam tudo.

## Medições rápidas (Bybit public API, amostras)

Funding (SOLUSDT, 60 dias, 2026-02-22 -> 2026-04-23; 180 eventos):

- mean: `-0.2084 bps` por evento de funding
- mediana: `-0.0803 bps`
- range observado: `[-4.4353, +1.0000] bps`
- soma no período: `-37.5203 bps` (um long “sempre ligado” teria recebido ~37.5 bps; short teria pago)

Arquivo: `artifacts/bybit_funding_SOLUSDT_60d.csv`

Spread (orderbook Bybit, 60 snapshots em ~30s, 2026-04-23T13:51Z):

- spread médio: `~1.166 bps` (half-spread ~`0.583 bps` por lado)

Arquivo: `artifacts/bybit_spread_SOLUSDT_30s.csv`

Impact (Bybit orderbook, 1 snapshot, 2026-04-23):

- notional `2000 USDT`: preencheu com `1` nível (top-of-book), slippage `~0.583 bps` por lado (igual a half-spread)

Como reproduzir:

`python3 scripts/run/bybit_estimate_impact.py --symbol SOLUSDT --notional 2000 --limit 200`

Volatilidade / range (kline 5m, 30 dias, 2026-03-24 -> 2026-04-23; 8640 candles):

- range (high-low) médio: `23.83 bps` (mediana `19.37 bps`, p95 `53.85 bps`)
- retorno log (close/prev_close) stdev: `17.27 bps` por candle 5m

Arquivo: `artifacts/bybit_kline_SOLUSDT_5m_30d.csv`

## Break-even rápido (regra de bolso)

Se você entrar e sair como **taker**:

- fee round-trip = `2 * 0.055% = 0.11%` = **11 bps**
- + slippage (normalmente pelo menos half-spread em cada lado; na amostra: `~2 * 0.583 = 1.166 bps`)
- + funding (se cruzar funding)

Ou seja: num day trade curto, o sistema precisa ter payoff médio suficiente pra bater
`~(fees + slippage)` com folga, senão “morre” em chop.

### Exemplo: notional 2k USDT (taker in/out + spread médio observado)

- fee round-trip: `11.00 bps` = `2.20 USDT`
- spread round-trip (via mid): `1.166 bps` = `0.233 USDT`
- total (sem funding): `~12.17 bps` = `~2.433 USDT`

Se teu stop “típico” for, por exemplo, `25 bps` (0.25%), isso é `5.00 USDT` em 2k.
Ou seja: só pra empatar, você já começa precisando de ~`0.49R` de movimento líquido.

## Próximos passos (medir no ativo)

1. Baixar funding histórico (`scripts/download/bybit_download_funding.py`) e medir:
   - distribuição (média/mediana, p95/p99)
   - quanto custa em bps por dia para long/short
2. Coletar snapshots de orderbook na Bybit e estimar:
   - spread bps típico
   - depth em X bps do mid (impact proxy)
3. Com isso, calibrar um `SlippageModel` por faixa de notional.

## Como reproduzir

Funding (gera CSV):

`python3 scripts/download/bybit_download_funding.py --symbol SOLUSDT --days 60 --out studies/2026-04-23__sol_bybit_costs/artifacts/bybit_funding_SOLUSDT_60d.csv`

Spread (coleta snapshots e gera CSV):

`python3 scripts/collect/bybit_collect_spread.py --symbol SOLUSDT --samples 600 --sleep 1 --out studies/2026-04-23__sol_bybit_costs/artifacts/bybit_spread_SOLUSDT_10m.csv`

Kline 5m (gera CSV):

`python3 scripts/download/bybit_download_kline.py --symbol SOLUSDT --interval 5 --days 30 --out studies/2026-04-23__sol_bybit_costs/artifacts/bybit_kline_SOLUSDT_5m_30d.csv`
