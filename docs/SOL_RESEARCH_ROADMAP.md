# SOL Research Roadmap

Objetivo: estudar `SOLUSDT` primeiro de forma estatística e reproduzível, mas com uma estrutura que possa depois ser reaplicada a outros ativos.

## Princípio

- foco operacional inicial em `SOL`
- desenho dos estudos com métricas e scripts reaproveitáveis
- comparação com outros ativos só como contexto, não como centro da tese

## Ordem recomendada

### 1. Perfil base de retorno e range

Perguntas:

- como a `SOL` distribui retorno em `1m`, `5m`, `15m`, `1h`, `4h` e `1d`?
- qual o range típico por barra?
- onde estão assimetria, caudas e clustering de volatilidade?

Saídas úteis:

- média, mediana, desvio, skew, kurtosis
- distribuição de `high-low`
- autocorrelação de retorno e de volatilidade
- heatmap por hora e dia da semana

Valor:

isso define em que regime a `SOL` vive e evita construir setup incompatível com o ativo.

Nota:

- `1m`, `5m` e `15m` servem para comportamento tático e execução
- `1h` e `4h` servem para regime, tendência e contexto
- `1d` serve para estrutura ampla, assimetria e ambiente de mercado

### 2. Regimes de volatilidade e compressão/expansão

Perguntas:

- o que costuma acontecer depois de compressão?
- quando expansão continua e quando reverte?
- existe persistência de regime?

Saídas úteis:

- estado de vol baixa, média e alta
- transição entre regimes
- retorno futuro condicionado por compressão e expansão

Valor:

isso ajuda a separar breakout legítimo de chop.

### 3. Dependência temporal

Perguntas:

- a `SOL` tem horas melhores e piores?
- abertura da Ásia, Europa e EUA muda o comportamento?
- há janelas com mais range, mais reversão ou mais ruído?
- a leitura do intraday muda quando o contexto de `1h` e `4h` está em tendência ou compressão?

Saídas úteis:

- estatísticas por hora UTC
- estatísticas por bloco de sessão
- expectancy bruta por janela
- versão condicionada ao regime superior (`1h`, `4h`, `1d`)

Valor:

isso vira filtro operacional simples e forte.

### 4. Movimento condicional após eventos simples

Perguntas:

- depois de barra grande, o próximo comportamento é continuação ou mean reversion?
- sweep de máxima/mínima tende a seguir ou falhar?
- barras de ignição em vol alta têm follow-through?

Saídas úteis:

- estudos condicionais por evento
- retorno futuro em múltiplos horizontes
- frequência de continuação vs reversão

Valor:

isso começa a transformar comportamento estatístico em setup.

### 5. Estrutura de tendência e reversão

Perguntas:

- quanto a `SOL` respeita tendência intraday?
- quanto a direção de `1h` e `4h` filtra bem setups de `5m` e `15m`?
- pullbacks em tendência têm edge?
- exaustão após sequência direcional existe?

Saídas úteis:

- estatística por distância a média
- comportamento após `n` barras na mesma direção
- taxa de continuação após breakout de range local
- comportamento de setups alinhados vs contra a direção do timeframe maior

Valor:

isso separa famílias de setup compatíveis com o ativo.

### 6. Microestrutura real

Perguntas:

- imbalance de trades e book antecipa curto prazo?
- spread e depth mudam muito por horário?
- absorção e tape speed ajudam em decisão?

Saídas úteis:

- expectancy condicional em janelas com cobertura de microestrutura
- impacto por notional
- variação de spread e depth

Valor:

isso é o que aproxima a pesquisa de execução real.

### 7. Funding, open interest e contexto perp

Perguntas:

- aumento de `open interest` confirma tendência ou sinaliza exaustão?
- funding extremo antecede reversão?
- combinação de preço + OI + funding melhora filtro?

Saídas úteis:

- estudos condicionais com tercis e extremos
- interação entre retorno, OI e funding

Valor:

isso é especialmente útil em `SOL` perp, onde fluxo especulativo pesa.

### 8. Contexto on-chain de Solana

Perguntas:

- TPS e congestionamento ajudam como filtro de regime?
- degradação de rede altera comportamento de preço ou execução?

Saídas úteis:

- regime on-chain vs range, vol e follow-through
- dias e janelas de stress

Valor:

isso é diferencial da `SOL` e faz sentido dado teu interesse no fundamento dela.

## O que eu faria primeiro

Se a meta é entender a `SOL` de verdade antes de inventar modelo:

1. perfil base de retorno e range
2. regimes de volatilidade
3. dependência por hora/sessão e contexto de timeframe maior
4. estudos condicionais simples
5. microestrutura

## Regra de generalização

Cada estudo deve nascer com:

- uma pergunta que vale para qualquer ativo
- uma execução inicial em `SOLUSDT`
- saída padronizada para comparação futura com `BTC`, `ETH`, `XRP` ou `AVAX`

Assim, a pesquisa continua centrada em `SOL`, mas você não prende o laboratório a um ativo só.
