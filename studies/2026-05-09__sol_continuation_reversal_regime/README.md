# SOL Continuation vs Reversal by Regime

Objetivo: medir quando um impulso em `5m` na `SOL` tende a continuar e quando tende a reverter.

Condições usadas:

- evento base: barra de `5m` no top `10%` de `|retorno|`
- vol local: média de `|retorno 5m|` nas últimas `12` barras
- contexto superior:
  - `1h`: retorno acumulado das últimas `12` barras de `1h`
  - `4h`: retorno acumulado das últimas `6` barras de `4h`

## Perguntas

- impulso forte em `5m` costuma continuar ou falhar?
- isso muda em vol baixa, média ou alta?
- alinhamento de `1h` e `4h` melhora a leitura?

## Inputs

- `data/raw/bybit/klines/SOLUSDT/5m/`
- `data/raw/bybit/klines/SOLUSDT/1h/`
- `data/raw/bybit/klines/SOLUSDT/4h/`

## Saída

- `artifacts/report.md`
