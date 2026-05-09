# Repositório

`yingflow` agora está organizado como um laboratório de pesquisa para cripto, com separação entre:

- hipótese
- estudo
- estratégia
- implementação

## Mapa

- `theory/`
  - ideias, definições e critérios antes de qualquer validação
- `studies/`
  - experimentos fechados no tempo, com artefatos e conclusão
- `strategies/`
  - setups e filtros que sobreviveram a alguma rodada de evidência
- `src/yingflow/`
  - código reutilizável por domínio
- `scripts/`
  - entrada operacional para coleta, montagem de dataset e execução de estudos
- `docs/CURRENT_STATE.md`
  - estado operacional para retomada de sessão
- `docs/RESEARCH_LOG.md`
  - memória cumulativa de decisões e aprendizados

## Taxonomia sugerida

Dentro de `strategies/`, organize por:

- ativo: `sol/`, `btc/`, `eth/`
- horizonte: `scalp/`, `intraday/`, `swing/`
- família:
  - `breakout`
  - `mean_reversion`
  - `microstructure`
  - `smart_money`
  - `regime_filter`
  - `ml`

Exemplo:

`strategies/sol/intraday/microstructure_absorption.md`

## Regra prática

- Se ainda é ideia: `theory/`
- Se virou experimento com dados e conclusão: `studies/`
- Se já é uma regra operacional ou candidata séria: `strategies/`
- Se é peça reutilizável de código: `src/yingflow/`

## O que evitar

- lógica crítica escondida em notebook
- estudo sem custo explícito
- regra visual subjetiva sem definição codificável
- arquivo solto na raiz sem categoria clara
