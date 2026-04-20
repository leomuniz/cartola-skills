# Glossário de termos — Cartola Escalador

Este arquivo é a fonte autoritativa de terminologia usada pela skill no raciocínio interno. **Regra de ouro no output pro usuário**: evitar siglas e jargão. Se usar um termo técnico, explicar entre parênteses na primeira ocorrência, ou traduzir pra linguagem natural.

## Termos de pontuação e análise

**Média (média cumulativa)**
Pontuação média do jogador considerando todos os jogos da temporada. No JSON: campo `media`. É cumulativa e **não captura tendência** — um jogador pode ter média alta por causa de pontuações altas no início do campeonato mas estar em queda nas últimas rodadas.

**Média recente**
Média das pontuações nas últimas 3 rodadas jogadas (quando disponível). No JSON: campo `media_recente`. É o melhor indicador de **forma atual** do jogador.

**Delta (Δ) / Diferença de forma**
`média_recente - média`. Valor positivo significa que o jogador está pontuando **acima da média histórica** (em alta); negativo significa **em queda**. No output pro usuário: use "em alta" / "em queda" / "estável" em vez de "Δ=+2.24".

**Tendência**
Direção da forma recente a partir do histórico de rodada em rodada:
- **Crescente**: as pontuações vêm aumentando (ex: 4,5 → 7,0 → 11,7)
- **Decrescente**: vêm caindo (ex: 12,3 → 5,0 → 2,8)
- **Estável**: oscilando em torno de um valor

**Média básica**
Pontuação média do jogador **desconsiderando gols e assistências** — ou seja, só o "piso" gerado por desarmes, faltas sofridas, jogos sem sofrer gol, defesas difíceis, etc. É calculada como `(média × jogos − gols×8 − assistências×5) / jogos`. Alta média básica = jogador que pontua consistentemente mesmo sem fazer gol (ex: laterais que desarmam muito, meias que participam muito).

No output pro usuário: sempre explicar na primeira aparição. "Média básica (pontuação sem contar gols/assistências)".

## Scouts do Cartola

Cada scout é um tipo de ação contada no jogo. O nome oficial da Globo é curto (sigla de 1-2 letras). No output pro usuário, **sempre usar a forma por extenso** na primeira aparição.

### Ações positivas

- **G** — gol marcado (8 pontos)
- **A** — assistência (5 pontos)
- **FT** — finalização na trave (3 pontos)
- **FD** — finalização defendida pelo goleiro adversário (1,2 pontos)
- **FF** — finalização pra fora (0,8 pontos)
- **FS** — falta sofrida (0,5 pontos)
- **DS** — desarme (1,2 pontos — pode variar entre temporadas)
- **SG** — jogo sem sofrer gol (5 pontos; só goleiros, zagueiros, laterais)
- **DE** — defesa difícil (1 ponto; só goleiros)
- **DP** — defesa de pênalti (7 pontos; só goleiros)
- **V** — vitória (5 pontos; só técnicos)
- **E** — empate (2 pontos; só técnicos)

### Ações negativas

- **GS** — gol sofrido (−1 ponto; goleiros e técnicos)
- **CA** — cartão amarelo (−1 ponto)
- **CV** — cartão vermelho (−3 pontos)
- **GC** — gol contra (−3 pontos)
- **PP** — pênalti perdido (−4 pontos)
- **I** — impedimento (−0,1 ponto; pequeno mas acumula)
- **FC** — falta cometida (−0,3 ponto)
- **PC** — pênalti cometido (−1 ponto)
- **D** — derrota (−5 pontos; só técnicos)

## Termos de confronto (UFMG)

**PVM** — **Probabilidade de Vitória do Mandante**. Porcentagem de chance do time da casa vencer. No output pro usuário: diga "probabilidade de vitória do mandante de X%" ou apenas "time da casa é X% favorito". Não use "PVM".

**PE** — **Probabilidade de Empate**. No output: "probabilidade de empate de X%" ou "empate provável" quando a PE for a maior das três.

**PVV** — **Probabilidade de Vitória do Visitante**. No output: "probabilidade de vitória do visitante de X%" ou "visitante com chance de X%".

**Aproveitamento como mandante / visitante**
Porcentagem de pontos possíveis conquistados jogando em casa (ou fora). Um time com 100% como mandante ganhou todos os jogos em casa; 33% empatou todos. No output: "Palmeiras tem 100% de aproveitamento em casa" (em vez de "PAL 1º M 100%").

**Últimas 10 rodadas (tabela)**
Classificação considerando só as últimas 10 rodadas jogadas. Indicador de **forma recente do time** (não do jogador). Um time pode estar mal na tabela geral mas bem nas últimas 10 (em recuperação) ou vice-versa (em crise).

## Termos estratégicos da filosofia

**Time ideal**
Escalação que seria feita **sem restrição de orçamento** — só com base em qualidade, confronto e forma. Referência pra ver o que o usuário está abrindo mão por causa das cartoletas.

**Time real**
Escalação dentro do orçamento informado pelo usuário. É o time que ele vai de fato escalar.

**Reserva de luxo**
Jogador reserva com potencial de titular. No CartolaFC, se um titular não entrar em campo, o reserva de luxo entra automaticamente. A filosofia do usuário é que o reserva de luxo seja **o atacante mais barato entre os 4 atacantes considerados** (3 titulares + 1 reserva). Razão: se um atacante titular não jogar, a substituição mantém a mesma função tática.

**Capitão**
Jogador cuja pontuação é **dobrada** na rodada. Escolha crítica. Pela filosofia do usuário: jogador com confronto mais favorável E alta chance de pontuar (gol/assistência prováveis).

**Confronto favorável / desfavorável**
Avaliação combinada: posição nas últimas 10 rodadas, probabilidade de vitória (PVM/PVV), aproveitamento como mandante ou visitante do time adversário. Um confronto **muito favorável** pro mandante: probabilidade de vitória do mandante acima de 45%, mandante top-3 em casa, visitante mal ranqueado fora.

**Concentração**
Quantidade de jogadores do mesmo time no seu elenco. Em confrontos muito desequilibrados (probabilidade de vitória do mandante acima de 48% e visitante muito fraco fora), concentração alta (3-4 jogadores do time forte) é aposta consciente. Em confrontos equilibrados, pulverizar reduz risco de correlação.

## Exemplo de tradução no output

**Cru (não fazer)**:
> "Christian (CRU, 10.01): mbas 2.93 mas recente 9.60 (Δ +3.31!!). CRU x GRE é empate provável mas GRE é 15º V (11% aprov)."

**Claro (fazer)**:
> "Christian (Cruzeiro, 10,01 cartoletas): pontua 2,93 pontos por jogo em média sem contar gols/assistências, mas **nas últimas 3 rodadas está fazendo 9,60 pontos** — em alta forte. O jogo é Cruzeiro x Grêmio, empate é o resultado mais provável, mas o Grêmio é o 15º pior visitante do campeonato (só 11% de aproveitamento fora). Aposta vale a pena."

A versão clara é mais longa, mas o usuário entende tudo sem precisar consultar glossário.
