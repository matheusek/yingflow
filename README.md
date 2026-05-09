# yingflow

Repositório de estudos, testes de estratégias e análise de comportamento de criptoativos.

O objetivo do `yingflow` é manter no mesmo lugar:

- pesquisa reproduzível
- código reutilizável
- datasets e artefatos de estudo
- hipóteses, filtros e setups que podem virar estratégia

## Estrutura

- `docs/`: mapa do repositório, processo de pesquisa, métricas, custos e convenções
- `theory/`: hipóteses, definições, heurísticas e critérios de invalidação
- `studies/`: estudos datados, relatórios, artefatos e resultados reproduzíveis
- `strategies/`: teses de estratégia por ativo, horizonte e família de setup
- `scripts/`: coletores, builders, backfills, relatórios e runners de pesquisa
- `src/yingflow/`: biblioteca do projeto, separada por domínio
- `tests/`: testes automatizados para componentes reutilizáveis
- `data/`: dados locais brutos e processados
- `notebooks/`: exploração ad hoc, sem lógica crítica de produção

## Fluxo de trabalho

1. A hipótese nasce em `theory/`.
2. O recorte experimental vira um estudo em `studies/`.
3. Regras promissoras são consolidadas em `strategies/`.
4. Componentes reaproveitáveis entram em `src/yingflow/`.
5. O que for crítico ganha teste em `tests/`.

## Convenções

- Nome de estudo: `YYYY-MM-DD__assunto_curto/`
- Nome de hipótese: `YYYY-MM-DD__assunto_curto.md`
- Cada estudo deve deixar claro:
  - pergunta
  - dados usados
  - método
  - custos assumidos
  - resultado
  - próximo passo
- Resultado negativo continua valioso e deve permanecer documentado.

## Começar por aqui

- [docs/INDEX.md](/Users/matheusknop/yingflow/docs/INDEX.md)
- [docs/REPOSITORY.md](/Users/matheusknop/yingflow/docs/REPOSITORY.md)
- [studies/README.md](/Users/matheusknop/yingflow/studies/README.md)
- [strategies/README.md](/Users/matheusknop/yingflow/strategies/README.md)
