# Critérios de escolha por posição

Baseado no método do usuário. Siga à risca a menos que overrides do usuário digam o contrário.

## Prioridade de alocação de cartoletas

**Ataque > Meio-campo > Laterais > Goleiro > Zagueiros > Técnico**

Na prática: zagueiros e técnico são frequentemente os "baratos" pra sobrar orçamento pros caros do ataque/meio. Mas sempre procure "pérolas" baratas em qualquer posição.

---

## Goleiro (1 vaga)

**Ideal**: goleiro com alto número de defesas difíceis (scout `DE`), enfrentando ataque que finaliza muito mas não converte tantos gols, de preferência jogando em casa.

**Lógica**: defesas (DE) dão 1 ponto cada e são frequentes. Um goleiro com média de 3 DE/jogo já rende 3pts só disso. SG (sem sofrer gol) dá 5pts e é o prêmio grande.

**Scouts a observar**:
- `DE` por jogo (DE / jogos_num) — quanto maior, melhor
- `SG` na temporada — historiador de clean sheets
- `GS` por jogo — quanto menor, melhor
- `DP` — defesas de pênalti (7pts) são loteria, mas entram no histórico

**Armadilhas**:
- Goleiro de time muito defensivo com ataque fraco adversário tende a receber poucas finalizações → DE baixo.
- Goleiro de time muito atacado leva muitos gols → SG improvável.
- O ponto ideal é "time equilibrado contra ataque que chuta muito".

---

## Zagueiros (2 vagas)

**Ideal**: jogador de time que joga em casa, que leva poucos gols, contra time que fez poucos gols nas últimas 10 rodadas.

**Scouts a observar**:
- `SG` — contagem de clean sheets
- `DS` — desarmes (participação ativa)
- `G`, `A` — bônus (zagueiro que faz gol/assistência em bola parada é ouro)
- Média básica — descartar se pontua regularmente mal mesmo com confronto favorável

**Prioridades na prática**:
- Zagueiros são frequentemente os "baratos" do time. Busque 2 com preço baixo + confronto favorável.
- Se sobrar cartoleta, considere um zagueiro mais caro que tenha boa participação ofensiva (faz gols em escanteios, por exemplo).

**Armadilhas**:
- Dois zagueiros do mesmo time: não é necessariamente ruim, mas dobra a aposta no SG. Faça se o confronto for muito favorável.
- Zagueiro de time em má fase mesmo em casa → evite.

---

## Laterais (2 vagas)

Três perfis aceitáveis. Escolha 2 laterais que se encaixem em um desses perfis (não precisam ser o mesmo perfil):

### Perfil A — Lateral defensivo pro SG
- Time em casa contra ataque fraco
- Prioriza SG (5pts)

### Perfil B — Lateral ofensivo
- Participa do ataque: `FS`, `FD`, `A`, `G`
- Normalmente de time que manda no jogo
- Maior variância mas potencial maior

### Perfil C — Lateral que desarma muito
- `DS` alto (média 4+ desarmes/jogo é excelente)
- Pontuação mais "segura" (menos dependente de gol/SG)

**Scouts a observar**: SG, DS, FS, FD, A, G, minutos_num (ver se é titular absoluto).

**Armadilha**: laterais que só viram titular às vezes — cheque minutos jogados.

---

## Meio-campistas (3 vagas em 4-3-3)

**Ideal**: combinação de gols, assistências E desarmes. Confronto favorável (time venceu nas últimas rodadas, time com bons ataques nas últimas 10).

**Princípio-chave do usuário**: **média básica é decisiva**. Acertar gol/assistência é loteria. Um meia com média básica alta (desarmes, FS, FD, SG) garante um piso mesmo sem gol.

**Fórmula mental**:
```
media_basica = (media_num * jogos_num - G*8 - A*5) / jogos_num
```
Um meia com `media_basica >= 4.0` é excelente. Entre 3.0–4.0 é bom. Abaixo de 2.0, só se for pelo potencial de gol.

**Scouts a observar**: G, A, DS, FS, FD, SG, CA/CV (vermelho é caro, cuidado com jogadores com muitos cartões).

**Ordem de avaliação**:
1. Há meia óbvio ("certo") de time forte com confronto favorável? Separe 1–2.
2. Pra completar, busque valor: meia barato com média básica alta e confronto bom.

---

## Atacantes (3 titulares + 1 reserva de luxo = 4 atacantes escolhidos em 4-3-3)

**Ideal**: combinação de (time que faz mais gols) × (defesa adversária que leva mais gols) × (preferência casa) × (jogador com bom scout G/A e boa média básica).

**Scouts a observar**: G, A, FD, FF, FT, FS, I (impedimentos descontam, evite atacantes com muito I), média básica.

**Reserva de luxo**: o mais barato dos 4 atacantes escolhidos. Raras exceções: pode ser meio-campo ou lateral.

**Armadilhas**:
- Artilheiro jogando contra defesa quase imbatível em casa → evite.
- Atacante de time que acabou de trocar de treinador → penalize a menos que o usuário informe o contrário.
- Centroavantes que não completam jogo tendem a pontuar menos por `minutos_num` baixo.

---

## Técnico (1 vaga)

**Técnico pontua a média do próprio time**. Então: time que tem mais chances de vencer sem sofrer gols, de preferência em casa.

**Posição menos prioritária** — escale barato pra sobrar cartoleta. Exceção: se sobrar orçamento OU se tiver um técnico claramente subvalorizado com confronto excelente.

**Scout do técnico**:
- `V` — vitória (5pts)
- `E` — empate (2pts)
- `D` — derrota (-5pts)
- `G` — gol marcado pelo time
- `GS` — gol sofrido pelo time (-1pt)
- `SG` — jogo sem sofrer (5pts)

---

## Regra do 4º atacante (reserva de luxo)

Em 4-3-3 você escala 3 atacantes titulares. O usuário prefere que o reserva de luxo também seja atacante (o 4º mais barato entre os considerados). Isso porque se um titular não jogar, o reserva de luxo entra no mesmo ou similar setor → menos perda de valor.

**Quando burlar**: se os ataques disponíveis forem muito ruins e já estiver duro escolher 3, o reserva de luxo pode ser meio-campo ou lateral com boa média básica.

---

## Checklist final antes de confirmar o time

- [ ] Formação 4-3-3 mantida? (ou override explícito do usuário)
- [ ] 11 titulares + técnico escolhidos (total 12 que somam no orçamento)
- [ ] 1 reserva por posição (GOL, ZAG, LAT, MEI, ATA) — cada um mais barato que o titular mais barato da sua posição
- [ ] Capitão definido (ataque ou meio dominante com confronto top)
- [ ] Soma dos preços dos **12 titulares** ≤ cartoletas disponíveis (reservas não entram na conta)
- [ ] Nenhum Contundido/Suspenso/Nulo
- [ ] Overrides do usuário aplicados
- [ ] Reserva de luxo é o atacante mais barato (ou justificar exceção)
