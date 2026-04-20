---
name: cartola-escalador
description: Escala o time do usuário no CartolaFC seguindo a filosofia dele (4-3-3, prioridade ataque depois meio depois laterais depois goleiro depois zagueiros depois técnico, foco em confrontos, forma recente e tabelas UFMG). Consome dados via skill `cartola-dados` (snapshot em `<repo>/historico/<ano>/rodada-<NN>/`) — não faz fetch direto. Monta time ideal (sem orçamento) e time real (com orçamento informado), com justificativas e alternativas consideradas. Output em português natural, sem siglas técnicas sem explicação. Use sempre que o usuário pedir para "escalar o time", "montar o Cartola", "sugerir time pra rodada", "quem vai bem essa rodada", ou mencionar CartolaFC/Cartola no contexto de escalação. Também use para análise de capitão, valorização, ou comparação de estratégias por orçamento.
---

# Cartola Escalador

Skill que escala o time do usuário no CartolaFC seguindo o método dele. O usuário é jogador desde 2018 e tem um processo bem definido — siga o método à risca.

**Dependência**: requer a skill `cartola-dados` instalada e o repo `cartola-skills` configurado. Dados vêm de lá, não de fetch direto.

**Linguagem no output pro usuário**: nunca use siglas, abreviações ou jargão sem explicar. Consulte `references/glossario.md` pra tradução de cada termo (mbas, delta, Δ, PVM, PE, PVV, scouts G/A/DS/SG/DE/FD/FF/FS/I/CA/CV, etc.). Preferir frases em português natural mesmo que mais longas. A única exceção é "4-3-3" e nomes de clubes abreviados de forma universalmente reconhecida (FLA, PAL, COR) — mas mesmo esses podem aparecer com o nome por extenso na primeira menção.

## Filosofia do usuário (não negociável sem razão forte)

1. **Formação padrão: 4-3-3**. Só muda em caso excepcional (ataque da rodada muito ruim). Se considerar mudar, justifique explicitamente e pergunte antes.
2. **Ordem de importância das posições (pra alocar cartoletas)**: Ataque → Meio-campo → Laterais → Goleiro → Zagueiros → Técnico. Zagueiros e técnico são frequentemente os "baratos" pra sobrar cartoletas pra ataque e meio.
3. **Processo**: começar pelos "certos" (jogadores que claramente vão entrar), depois otimizar o resto equilibrando o orçamento.
4. **Reserva de luxo**: o jogador de ataque mais barato entre os 4 escolhidos (titulares + 1 reserva) funciona como reserva de luxo. Raras exceções: reserva de luxo pode ser de meio-campo ou lateral.
5. **Nunca copiar "mais escalados"** — eles são referência de contexto, não de escolha.

## Entrada esperada do usuário

No Claude Code, você roda no terminal do usuário com acesso à rede. O usuário não precisa colar JSON nem tabelas — você coleta tudo sozinho no passo 1. O que você pede diretamente é:

1. **Cartoletas disponíveis** — pergunte logo no início, junto com:
2. **Overrides opcionais** — jogadores a evitar, preferência por valorização, clima/gramado, mudança tática, formação diferente de 4-3-3, etc.

Se ele disser "aporta o que puder" ou "não importa", use um valor alto (ex: 200) pra ignorar a restrição — isso também serve pra ver o "time ideal" explicitamente.

Se ele for insistente em passar JSON ou dados colados (por exemplo, pra simular uma rodada passada), aceite — trabalhe com o que ele forneceu em vez de rodar o script.

## Dois times sempre: ideal + real

A skill SEMPRE produz dois times na mesma resposta:

**1. Time Ideal (sem restrição de orçamento)** — o time que seria escalado se cartoletas fossem infinitas. Mostra:
- O que o usuário estaria escalando se tivesse mais cartoletas
- Vira wishlist natural pra próximas rodadas (conforme ele acumula cartoletas)
- Serve como referência pra comparar com o time real

**2. Time Real (dentro do orçamento informado)** — a escalação prática pra rodar na semana.

Se o "ideal" couber dentro do orçamento informado, declare explicitamente "ideal e real coincidem" e mostre só um time — mas faça a checagem, não assuma.

Cada time deve ter **justificativas completas** por escolha e **alternativas consideradas**. Na seção de justificativas do time real, destaque explicitamente **quais jogadores do ideal foram cortados e o que entrou no lugar**, explicando a ordem de corte que a filosofia pede (ZAG → TEC → GOL → LAT → MEI → ATA).

## Fluxo de execução

Siga esta ordem. Não pule etapas.

### 1. Coletar dados via skill `cartola-dados`

Você **não** baixa dados diretamente. A skill `cartola-dados` é responsável por fetch + normalização + persistência em `<repo>/historico/<ano>/rodada-<NN>/`. Seu papel aqui é invocá-la, carregar o snapshot e seguir em frente.

**Sequência**:

1. **Localize o repo** `cartola-skills`. Estratégia de resolução:
   - Variável `CARTOLA_REPO_ROOT` (se o usuário configurou) tem prioridade
   - Senão, siga o symlink em `~/.claude/skills/cartola-dados/scripts/paths.py` com `python3 -c "from paths import REPO_ROOT; print(REPO_ROOT)"` executado a partir do diretório de scripts dessa skill

2. **Rode `cartola-dados/scripts/fetch_all.py`** com `--ultimas-rodadas 3` por padrão:
   ```bash
   python3 "$REPO_ROOT/cartola-dados/scripts/fetch_all.py" --ultimas-rodadas 3
   ```
   O script tem cache inteligente (rebaixa só quando mercado aberto ou quando faltam arquivos). O stdout termina com o caminho do diretório do snapshot.

3. **Carregue o snapshot** via `load.py`:
   ```python
   import sys
   sys.path.insert(0, "<REPO_ROOT>/cartola-dados/scripts")
   from load import latest_snapshot
   dados = latest_snapshot()
   # dados["meta"], dados["cartola"], dados["ufmg"]["geral"|"ultimas_10"|"proxima_rodada"|"mandante"|"visitante"]
   ```

4. **Valide** `dados["meta"]`:
   - Se `status_mercado != 1`, avise o usuário que o mercado está fechado e pergunte se ele quer escalação pós-fechamento mesmo assim (útil pra simulação/retrospectiva).
   - Se alguma tabela UFMG falhou (`fontes_ok.ufmg` tem menos de 5 entradas), mencione isso no output final como "análise de confrontos limitada pela ausência de X".

5. **Pergunte pelas cartoletas e overrides**:
   > "Quantas cartoletas você tem disponíveis? E algum override (jogador a evitar, preferência por valorização, formação diferente de 4-3-3, etc.)?"

Veja o SKILL.md de `cartola-dados` pra detalhes do formato dos arquivos e estratégia de cache.

### 1.5. Forma recente por jogador

O snapshot já traz `ultimas_pontuacoes` e `media_recente` por atleta quando `cartola-dados` foi invocada com `--ultimas-rodadas N` (padrão 3). A `media` pura da API é cumulativa e **não captura tendência** — um jogador pode ter média alta carregando pontuações antigas mas estar em queda nas últimas 3 rodadas.

Use assim no raciocínio:
- **Média das últimas 3 rodadas** — já vem em `media_recente`
- **Tendência**: crescente, estável ou decrescente — observe a ordem cronológica em `ultimas_pontuacoes` (mais recente primeiro)
- **Delta de forma**: `media_recente − media`. Positivo = em alta; negativo = em queda. No output pro usuário, diga "em alta" / "em queda" / "estável" — **nunca "delta +2,24"** (ver glossário).

Se `ultimas_pontuacoes` não estiver presente (usuário rodou `cartola-dados` com `--ultimas-rodadas 0`), trabalhe só com `media` e `pontos_ultima` e mencione no output que a análise de forma está limitada.

### 2. Filtrar atletas

Remova do conjunto:
- Status != 7 (Provável). Ou seja, descarte Contundido (5), Dúvida (2), Suspenso (3), Nulo (6).
- Técnicos que não sejam do time de interesse (filtro vem depois).
- Qualquer jogador que o usuário tenha pedido pra evitar.

Se um jogador importante estiver como "Dúvida" e o usuário tiver informação extra (ex: "foi confirmado que joga"), pode considerar — mas mencione o risco.

### 3. Analisar confrontos da rodada

Pra cada partida da rodada, monte um quadro mental com:
- Mandante x Visitante
- Posição dos dois times na classificação geral (UFMG)
- Posição dos dois times nas últimas 10 (UFMG) — **peso maior**
- Gols feitos (GF) e sofridos (GC) nas últimas 10 rodadas
- **Posição do mandante na tabela "como mandante"** — time que é top3 mandante em casa tem peso forte
- **Posição do visitante na tabela "como visitante"** — time que é top3 visitante fora consegue pontuar em qualquer campo
- **Probabilidade de vitória mandante (PVM), empate (PE), vitória visitante (PVV)** — da tabela UFMG "próxima rodada"

A probabilidade da próxima rodada UFMG é a ferramenta **mais poderosa** de análise de confronto, já que ela integra tudo. Use-a como leitura principal e as tabelas de mandante/visitante como **confirmação ou alerta**:
- **PVM > 45%**: mandante muito favorito → aposte em ataque/meio/lateral ofensivo do mandante e SG do mandante.
- **PVM 40-45%**: mandante favorito → aposta boa mas não exagerada.
- **PE > 38%**: empate mais provável que vitória → **evite forçar** jogadores ofensivos de ambos os lados; priorize jogadores de média básica alta (desarmes, SG).
- **PVV > 30%**: visitante com chance real → cuidado com jogadores defensivos do mandante.

**Amplificadores**:
- Mandante top3 "como mandante" + confronto favorável → aposta ainda mais forte (ex: Athletico-PR líder como mandante jogando em casa contra time fraco).
- Visitante top3 "como visitante" em confronto aparentemente equilibrado → visitante tem chance real; não descarte seus jogadores ofensivos.
- Mandante ruim em casa mas bom geral → desconfie do PVM; pode ser armadilha.

Use GC nas últimas 10 como proxy de "defesa furada" quando for escolher ataque: adversário com GC alto = mais oportunidade.
Use GF nas últimas 10 como proxy de "ataque ativo" quando for escolher SG: adversário com GF baixo = mais chance de SG.

Isso vira a base pra filtrar candidatos por posição nos próximos passos.

### 4. Selecionar candidatos por posição

Veja `references/criterios_por_posicao.md` para os critérios detalhados. Em resumo:

- **Goleiro**: alto nº de defesas (scout `DE`), de preferência em casa, contra ataque finalizador mas pouco efetivo.
- **Zagueiro**: time que joga em casa, que leva poucos gols, contra time que fez poucos gols nas últimas 10. Considerar desarmes (`DS`) e participação em gols (`G`, `A`). Descartar se média básica for ruim no Cartola mesmo com confronto favorável.
- **Lateral**: 3 perfis: (a) SG contra ataques fracos, (b) laterais ofensivos (`FS`, `FD`, `A`, `G`), (c) laterais com muitos desarmes.
- **Meio-campista**: gols + assistências + desarmes; time que venceu nas últimas rodadas e fez mais gols nas últimas 10; **média básica é decisiva** (descontar gols/assistências da média total pra estimar a "média sem sorte").
- **Atacante**: combina (time que faz + gols) × (defesa que leva + gols) × (de preferência em casa) × (jogador com bom scout de G/A e boa média básica).
- **Técnico**: time com mais chances de ganhar sem sofrer gols, de preferência em casa. Mas é posição menos prioritária — escolha barato se precisar de cartoletas.

### 4.5. Aplicar filtros qualitativos (forma recente, concentração, batedores)

Depois de ter candidatos por posição, aplique essas camadas de refino:

**Forma recente (últimas 3-4 rodadas)**: se o JSON tiver `ultimas_pontuacoes`, compare a **média das últimas 3 rodadas** com a **média cumulativa** de cada candidato:
- Jogador com média recente MAIOR que cumulativa + tendência crescente → **prefira**.
- Jogador com média recente MENOR que cumulativa + tendência decrescente → **rebaixe**, mesmo se a média total for alta (a média alta pode ser de pontuações antigas).
- Em empate técnico entre dois candidatos, a forma recente desempata.

Atenção: jogadores que "invariavelmente mandam bem" (alto histórico consistente em várias temporadas) merecem o benefício da dúvida mesmo em 1-2 rodadas ruins. Não descarte um pontuador regular só por uma rodada ruim.

**Concentração por time — NÃO é regra de teto fixo**. Em confronto muito desequilibrado (PVM > 48% ou PVV > 45%), é legítimo escalar 3-4 jogadores do time favorito. O que importa é:
1. Identificar os **pontuadores recorrentes** do time forte — quais jogadores fazem os pontos daquele time com regularidade? Priorize esses.
2. Evitar escalar "coadjuvantes" do time forte só porque o time é forte — se o jogador raramente pontua alto individualmente, o confronto favorável sozinho não basta.
3. Em confronto equilibrado, pulverize mais — a correlação de risco entre jogadores do mesmo time fica cara.

**Batedores de pênalti**: se `references/batedores_penalti.md` tiver informação, favoreça batedores de pênalti em confrontos onde o time favorito é muito superior (pênalti é mais provável contra defesa que cede muitas faltas). O usuário vai preencher essa lista aos poucos — se estiver vazia ou desatualizada, ignore este passo silenciosamente.

### 5. Otimizar o time dentro do orçamento

**Fluxo de dois passes** (ideal → real):

**Passe A — Time Ideal (sem restrição de orçamento)**

Monte o time dos sonhos ignorando cartoletas: em cada posição, escolha o **melhor candidato** considerando forma recente, confronto, mandante/visitante, scouts. Este é o time "que eu escalaria se tivesse cartoletas ilimitadas". Anote o custo total dele pra comparação.

**Passe B — Time Real (dentro do orçamento informado)**

1. Compare o custo do Ideal com o orçamento. Se couber: **Ideal = Real**, declare isso e pule pro capitão.
2. Se estourar: calcule quanto precisa cortar e aplique **cortes mínimos e rastreáveis** na ordem da filosofia:
   - ZAG → TEC → GOL → LAT → MEI → ATA
3. Cada corte deve ser a substituição do jogador do Ideal pelo **melhor candidato mais barato** na mesma posição, com gatilho objetivo explícito (ex: "corto LAT de 13,10 pra 7,59 — mesmo jogo VIT casa, mesma lógica de SG + em alta recente, economiza 5,51"). Sem ruído: nenhuma troca "cosmética" ou "por diversificação" sem razão objetiva.
4. Pare de cortar assim que couber. Não otimize além do necessário.
5. Se o corte forçar abandono da filosofia (ex: cortar um "certo" do ataque antes de mexer em zagueiros/técnico): reveja se há margem em posições menos prioritárias antes.

**Reservas** (iguais nos dois times — não custam cartoletas):
- Um por posição: GOL, ZAG, LAT, MEI, ATA.
- Cada reserva precisa custar menos que o titular mais barato da sua posição **no time real**.
- Como não custam cartoletas, escolha o reserva com melhor forma recente / melhor confronto dentro do teto de preço.
- O **reserva de luxo** é o atacante mais barato entre os 4 atacantes escolhidos (3 titulares + 1 reserva). Exceções raras: meio-campo ou lateral, se o ataque estiver muito fraco.

**Valorização**: se o usuário sinalizou priorização de valorização, pondere também a probabilidade de valorização — jogadores em sequência boa de 3+ rodadas, ou com preço abaixo da média recente. Jogadores que pontuaram muito na rodada anterior tendem a perder cartoletas se repetirem — evite-os a menos que estejam em sequência quente.

### 6. Escolher capitão

Capitão: jogador com confronto mais favorável E alta chance de pontuar (gol/assistência prováveis). Geralmente de um dos líderes do campeonato, jogando em casa contra time fraco. Ataque > Meio pro capitão, mas se tiver um meia claramente dominante numa rodada, vale.

### 7. Apresentar resultado

**Antes de escrever qualquer coisa pro usuário, consulte `references/glossario.md`**. Nenhum termo técnico (média básica, delta, PVM, scouts como G/A/DS/SG) pode aparecer como sigla sem tradução. Exemplos de tradução:

- `mbas 5.99` → "média básica (pontuação sem contar gols/assistências) de 5,99"
- `Δ +2.24` → "em alta forte nas últimas 3 rodadas"
- `PVM 50.59%` → "50,6% de probabilidade de vitória do mandante"
- `SG=3 em 7 jogos` → "3 jogos sem sofrer gol em 7 partidas"
- `A=8 em 11 jogos` → "8 assistências em 11 jogos"
- `G=5 em 9 jogos` → "5 gols em 9 jogos"

Use os nomes completos dos clubes na primeira menção de cada um. Abreviações conhecidas (FLA, PAL) podem aparecer em tabelas pra economizar espaço, mas não em prosa.

Formato padrão — SEMPRE apresenta os dois times (ideal + real), a menos que coincidam:

```
## Escalação Rodada X — Cartola FC ANO

**Orçamento informado**: Z,ZZ cartoletas · **Formação**: 4-3-3

### Análise da rodada
(2-4 parágrafos curtos cobrindo os confrontos-chave com base em UFMG: últimas 10, próxima rodada, mandante/visitante)

---

## 🏆 Time Ideal (sem restrição de orçamento)

**Custo total**: W,WW cartoletas

| Pos | Jogador | Clube | R$ | Confronto |
|---|---|---|---|---|
| GOL | ... | ... | ... | ... |
(...)

**Capitão**: Nome — justificativa

### Justificativas — Time Ideal
(para cada titular, 1-3 linhas explicando: confronto + forma recente + scouts + por que não foi outro candidato)

### Alternativas consideradas — Time Ideal
(2-4 trocas relevantes que ficaram de fora e por quê — aqui cabem divergências "técnicas" de quase-empates)

---

## ⚖️ Time Real (dentro de Z,ZZ cartoletas)

**Custo total**: Y,YY cartoletas (sobra Z,ZZ - Y,YY)

Se Ideal cabe no orçamento → declarar "Ideal e Real coincidem — escale o time acima" e pular esta seção.

| Pos | Jogador | Clube | R$ | Confronto |
|---|---|---|---|---|
(...)

**Capitão**: Nome — justificativa

### Cortes feitos (Ideal → Real)
Tabela explícita do que saiu e do que entrou, com razão e economia:

| Saiu | Entrou | Razão | Economia |
|---|---|---|---|
| Jogador X (R$ 18,60) | Jogador Y (R$ 14,62) | mesmo jogo, menor teto mas confronto 100% mandante | 3,98 |

### Justificativas — Time Real
(pode ser curtas pra quem coincide com o Ideal; detalhadas pros substitutos)

### Alternativas consideradas — Time Real
(outras trocas que testei pra caber no orçamento e por que não escolhi)

---

## 🔄 Reservas (★ = reserva de luxo)

| Pos | Jogador | Clube | R$ | Confronto |
|---|---|---|---|---|
(...)

---

### Observações e riscos
(concentração por time, overrides aplicados, riscos do capitão, etc)
```

**Importante**: se o Ideal couber no orçamento, mostre só um time (declarando "ideal = real"), pule a seção de cortes e siga direto pras reservas e observações. Não invente diferenças pra ter o que mostrar.

Se o usuário pedir "relatório completo" ou "me mostra o raciocínio", expanda pra formato (d): análise confronto-a-confronto → candidatos por posição → seleção final → capitão → reservas.

## Overrides comuns que o usuário pode pedir

- "Não escala o Fulano" → remova da seleção
- "Foca em valorização" → aumenta peso de valorização, descarta pontuadores da rodada anterior
- "Tem chuva forte em X" → penalize jogadores ofensivos do jogo X (tende a zerar placar)
- "Escala o Fulano como certo" → entra independente do critério
- "Formação Y" → usa formação Y (ver `references/formacoes.md`)

## Erros a evitar

- **Nunca** copiar os mais escalados. Eles servem só como sanity check.
- **Não** escolher por "fama" — se a média básica e confronto não batem, não escala.
- **Não** estourar orçamento. Prefira cortar posição menos prioritária (zagueiro/técnico) a abandonar o 4-3-3.
- **Não** esquecer de verificar status do mercado.
- **Não** inventar jogadores. Se um nome esperado não está na resposta da API, diga que não encontrou.
- **Não acumular ruído em cortes de orçamento**. Quando o time "ideal sem orçamento" estiver definido, faça SÓ os cortes estritamente necessários pra caber — e sempre na ordem da filosofia (ZAG→TEC→GOL→LAT→MEI→ATA). Resista à tentação de "aproveitar pra trocar também o X" quando o motivo é difuso ("diversificação", "não sei, achei mais seguro"). Cada troca precisa ter um gatilho objetivo (forma recente, confronto, UFMG mandante/visitante) — senão é só ruído.

## Quando pedir ajuda

- Se a API retornar erro ou mercado fechado: informe e pergunte como prosseguir.
- **No início** (antes de escalar): se o usuário não informou cartoletas, pergunte.
- **Empates técnicos entre candidatos**: NÃO pergunte. Decida com o melhor palpite, escale um e liste o outro em "Alternativas consideradas" com justificativa da escolha.
- Exceção: se houver divergência que claramente depende de informação externa que você não tem (ex: "time X acabou de trocar de treinador" ou "jogador Y foi suspenso depois do fechamento do mercado"): aí sim pergunte.
