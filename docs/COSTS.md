# Costs (Fee / Funding / Slippage)

Em perps intraday, custo domina.

## Fee

Fee por lado (entrada/saida):

`fee_usd = notional_usd * fee_rate`

Round trip (taker in + taker out):

`fee_rt = 2 * notional_usd * taker_rate`

## Funding

Funding acontece em timestamps discretos (depende do contrato).

Convenção:

- funding > 0: long paga short
- funding < 0: short paga long

`funding_usd = sum(notional_usd * funding_rate_i * side_sign)`

onde `side_sign = +1` para long e `-1` para short.

## Slippage

MVP honesto:

- pelo menos `half_spread` em cada lado quando executar como taker
- componente extra em bps por lado (impact + drift)

## Implementação

Ver `src/yingflow/costs/model.py`.

