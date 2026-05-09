# Smart Money Como Proxy Objetiva

Data: 2026-04-28

## Tese

`Smart money concepts` so fazem sentido em pesquisa quantitativa se forem convertidos para eventos mensuraveis.

Se a definicao depende de "parece que varreu liquidez" ou "parece institucional", nao serve.

## O que aproveitar

Estas ideias podem virar features validas:

- `liquidity sweep`: preco rompe um swing anterior e fecha de volta para dentro
- `displacement`: candle ou sequencia com range/ATR e body/ATR anormais
- `fair value gap (FVG)`: gap de ineficiencia de 3 candles
- `BOS / CHOCH`: quebra de swing confirmado
- `absorption`: agressao alta com pouco deslocamento efetivo
- `reclaim / failure`: rompe nivel e falha rapidamente

## O que evitar

- order block desenhado manualmente
- suporte/resistencia subjetivo
- narrativas sem criterio fixo
- labels baseados em swing futuro

## Traducao para pesquisa seria

Cada conceito precisa responder 4 perguntas:

1. Qual e a definicao exata no timestamp?
2. Qual e a unidade de medida?
3. Como entra no dataset sem lookahead?
4. Qual hipotese economica isso representa?

## Hipoteses uteis

### 1. Sweep + rejection

Se um candle rompe o ultimo swing high/low por poucos bps e fecha de volta, pode sinalizar exaustao ou captura de stops.

### 2. Displacement + follow-through

Se houver deslocamento anormal junto de agressao e book alinhado, pode indicar continuidade real.

### 3. FVG como ineficiencia

Uma FVG so interessa se houver:

- displacement antes
- contexto de fluxo alinhado
- comportamento posterior testavel (fill parcial, fill total ou continuacao)

### 4. Absorption

Se houver agressao alta mas pouco movimento liquido, isso pode indicar absorcao e chance de reversao.

## Regra pratica

`Smart money` sozinho nao e edge.

No maximo, ele vira:

- filtro estrutural
- feature de contexto
- gatilho condicional quando combinado com microestrutura

## Caminho recomendado

1. medir `sweeps`, `displacement`, `FVG`, `BOS/CHOCH` em candles
2. cruzar com `imbalance`, `agressao`, `spread`, `impact`, `tape speed`
3. testar se a combinacao melhora retorno liquido e reduz overtrading
