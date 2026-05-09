# Trading System – Fundamentos Para Pesquisa Séria

Data: 2026-04-23

## 1. O Problema Real Do Trading Quant

A maioria das estratégias falha por três motivos principais:

1. Lookahead bias (uso de informação futura)
2. Overfitting (ajuste ao passado)
3. Confusão entre explicação e previsão

Grande parte dos sistemas parece funcionar porque:

- usa dados futuros sem perceber
- foi ajustada demais ao histórico
- ou apenas “explica” movimentos passados

Isso cria a ilusão de edge.

## 2. Indicadores Não São Edge

Indicadores clássicos (RSI, MACD, médias, Bollinger):

- são derivados do preço
- usam apenas informação passada
- são atrasados por construção

Problemas:

- entram tarde
- geram sinais conflitantes
- funcionam bem apenas em regimes específicos

Conclusão:
-> Indicador NÃO é edge.
-> No máximo, é uma transformação de dados.

## 3. Backtest É Uma Armadilha

Backtest tradicional falha porque:

- usa dados completos (visão do futuro)
- não simula execução real
- ignora mudanças de regime
- não considera slippage/fees corretamente

Resultado:
-> Equity bonita, performance falsa.

Backtest só serve para:
-> eliminar ideias ruins rapidamente

Nunca para:
-> provar que algo funciona

## 4. O Que É Edge De Verdade

Edge não é prever o próximo candle.

Edge vem de:

- assimetria risco/retorno
- execução melhor que a média
- filtrar operações ruins
- sobreviver a diferentes regimes

Em termos práticos:
-> ganhar mais quando acerta do que perde quando erra
-> operar menos, mas melhor

## 5. Machine Learning Em Trading

Erro comum:
-> usar ML como “previsor de preço”

Uso correto:

- classificar qualidade de trade
- detectar regimes de mercado
- ajustar probabilidade de sucesso
- melhorar decisão, não gerar sinal

ML deve atuar como:
-> camada de decisão

não como:
-> gerador primário de trade

## 6. Labels São O Ponto Mais Crítico

Se o label estiver errado:
-> o modelo aprende lixo

Problemas comuns:

- usar zigzag/swing (usa futuro)
- definir sucesso com base em movimentos já conhecidos
- não considerar execução real

Alternativas melhores:

- triple barrier (TP/SL/tempo)
- eventos baseados em regras forward-looking

Regra:
-> label deve representar uma decisão possível no tempo real

## 7. Features Boas Vs Ruins

Features ruins:

- preço absoluto
- valores não normalizados
- dados que dependem de escala

Features boas:

- retornos (log returns)
- volatilidade relativa
- relações entre preços
- estrutura de candles
- compressão/expansão

Regra:
-> sistema deve funcionar com BTC a 20k ou 200k

## 8. Simulação Honesta

Qualquer sistema sério precisa:

### 8.1 Processamento Sequencial

- dado chega barra a barra
- decisões são tomadas no momento correto

### 8.2 Sem Acesso Ao Futuro

- nenhum cálculo pode usar dados posteriores

### 8.3 Execução Realista

- incluir fees
- incluir slippage (mesmo que simples)
- respeitar timing de entrada/saída

## 9. Out-Of-Sample É O Que Importa

Separação obrigatória:

- treino
- validação
- teste (OOS)

OOS:
-> nunca usado no treino
-> simula o “mundo real”

Se só funciona no treino:
-> não funciona

## 10. Walk-Forward

Modelo precisa ser testado como seria na vida real:

- treina em um período
- testa no próximo
- avança no tempo
- repete o processo

Isso evita:
-> dependência de um único período histórico

## 11. Sistema Em Camadas

Arquitetura recomendada:

1. Geração de sinal (regras simples)
2. Feature engineering
3. Modelo ML (filtro)
4. Decision engine
5. Risk management
6. Execução

Separação é crítica:
-> evita acoplamento
-> facilita debug
-> reduz erro conceitual

## 12. Risco É Mais Importante Que Acerto

Sistema bom NÃO é o que acerta mais.

É o que:

- controla perdas
- limita drawdown
- mantém consistência

Ferramentas:

- stop baseado em volatilidade (ATR)
- take profit assimétrico
- saída por tempo (time decay)

## 13. Agentes E LLMs (Uso Correto)

LLMs NÃO devem:

- executar trades
- tomar decisões financeiras diretas

Podem ser usados para:

- análise de contexto
- classificação de regime
- logging e explicação
- orquestração

Execução deve ser:
-> determinística

## 14. Princípio Final

Se o resultado parece bom demais:

-> está errado

Sempre assumir:

- bug
- leakage
- overfitting

Até provar o contrário.

## 15. Resumo Executivo

- Indicador não é edge
- Backtest não prova nada
- ML não prevê preço
- Label define tudo
- Simulação honesta é obrigatória
- Risco > acerto

Objetivo final:
-> sistema robusto, não otimizado

END OF DOCUMENT

