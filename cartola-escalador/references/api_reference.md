# API do CartolaFC — Referência

Fonte: endpoints compilados pelo usuário, validados em 2016/2017 mas na maioria ainda funcionais. Quando um endpoint falhar, avise o usuário.

## Endpoints principais usados pela skill

### Status do mercado
`GET https://api.cartolafc.globo.com/mercado/status`

Campos relevantes:
- `rodada_atual` — número da rodada
- `status_mercado` — **1 = aberto**, 2 = fechado, 3 = atualização, 4 = manutenção
- `fechamento` — timestamp de fechamento (pra avisar quando tá perto)
- `temporada` — ano

### Lista completa de atletas
`GET https://api.cartolafc.globo.com/atletas/mercado`

Retorna `{"atletas": [...], "clubes": {...}, "posicoes": {...}, "status": {...}}`. Cada atleta tem:
- `atleta_id`
- `apelido` — nome curto (use esse pra mostrar)
- `nome` — nome completo
- `preco_num` — preço em cartoletas (float)
- `variacao_num` — variação de preço desde a última rodada
- `media_num` — média de pontuação na temporada
- `pontos_num` — pontuação da última rodada
- `jogos_num` — número de jogos
- `minutos_num` — minutos jogados na temporada (⚠️ **campo obsoleto em 2026**: vem zerado. Use `jogos_num` como proxy de titularidade)
- `clube_id` — cruzar com mapa de clubes
- `posicao_id` — 1=GOL, 2=LAT, 3=ZAG, 4=MEI, 5=ATA, 6=TEC
- `status_id` — 7=Provável, 5=Contundido, 2=Dúvida, 3=Suspenso, 6=Nulo
- `scout` — objeto com contadores cumulativos dos scouts da temporada

#### Scouts relevantes (campo `scout`)

Positivos:
- `G` — gol (8 pts)
- `A` — assistência (5 pts)
- `FT` — finalização na trave (3 pts)
- `FD` — finalização defendida (1.2 pts)
- `FF` — finalização pra fora (0.8 pts)
- `FS` — falta sofrida (0.5 pts)
- `DS` — desarme (1.2 pts — variou ao longo das temporadas)
- `SG` — jogo sem sofrer gol (zagueiros/laterais/goleiro — 5 pts)
- `DE` — defesa difícil (goleiro — 1 pt)
- `DP` — defesa de pênalti (goleiro — 7 pts)
- `V` — vitória (técnico)

Negativos:
- `GS` — gol sofrido (goleiro/técnico — -1 pt)
- `CA` — cartão amarelo (-1 pt)
- `CV` — cartão vermelho (-3 pts)
- `GC` — gol contra (-3 pts)
- `PP` — pênalti perdido (-4 pts)
- `I` — impedimento (-0.1 pt — pequeno mas acumula)

#### Média básica (conceito importante da filosofia do usuário)

Os scouts vêm cumulativos. Pra estimar a "média básica" (média sem considerar gols e assistências), calcule:
```
pontos_de_gols = G * 8
pontos_de_assist = A * 5
media_basica = (media_num * jogos_num - pontos_de_gols - pontos_de_assist) / jogos_num
```

Isso dá uma ideia de quanto o jogador pontua por participação "previsível" (desarmes, SG, etc). Muito útil pra meio-campo e laterais.

### Clubes
`GET https://api.cartolafc.globo.com/clubes`

Mapa `{clube_id: {nome, abreviacao, escudos, ...}}`. Use pra traduzir IDs.

### Partidas da rodada
`GET https://api.cartolafc.globo.com/partidas` — próxima rodada
`GET https://api.cartolafc.globo.com/partidas/{rodada}` — rodada específica

Cada partida tem:
- `clube_casa_id`, `clube_visitante_id`
- `local` — estádio
- `partida_data` — timestamp
- `aproveitamento_mandante`, `aproveitamento_visitante` — últimos 5 jogos como arrays de `v`/`e`/`d`
- `transmissao` — TV
- `valida` — true/false (jogo conta pro Cartola)

### Esquemas táticos
`GET https://api.cartolafc.globo.com/esquemas`

Retorna IDs dos esquemas. Em geral:
- 3-4-3, 3-5-2, 4-3-3, 4-4-2, 4-5-1, 5-3-2, 5-4-1

Não cacheie o ID — pode mudar. Busque toda vez.

### Pontuação da rodada em andamento
`GET https://api.cartolafc.globo.com/atletas/pontuados`

Útil se a rodada já começou e o usuário quer ver parciais.

### Mais escalados
`GET https://api.cartolafc.globo.com/mercado/destaques`

**Use só como sanity check** — o usuário NÃO quer que você siga o rebanho. Serve pra notar se você está muito fora do consenso (o que às vezes é bom, às vezes ruim).

## Endpoints que provavelmente não usaremos (por ora)

- `auth/*` — exigem token de login; usuário ainda não quer essa integração
- `/times/slug/...` — útil pra ver time de outro usuário, irrelevante aqui
- `/ligas?q=...` — ligas, não interessa pra escalação

## Como fazer chamadas

Use `curl` via `bash_tool` (o `web_fetch` costuma ser bloqueado pelo domínio globo.com):

```bash
curl -s -H "User-Agent: Mozilla/5.0" https://api.cartolafc.globo.com/mercado/status | python3 -m json.tool
```

Se der 403 com User-Agent padrão, tente:
```bash
curl -s -H "User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)" \
     -H "Accept: application/json" \
     https://api.cartolafc.globo.com/atletas/mercado
```

Com respostas grandes (`/atletas/mercado` passa de 1MB), salve em arquivo e processe com `jq` ou Python:

```bash
curl -s -H "User-Agent: Mozilla/5.0" https://api.cartolafc.globo.com/atletas/mercado > /tmp/mercado.json
python3 -c "import json; d = json.load(open('/tmp/mercado.json')); print(len(d['atletas']))"
```

## Se algum endpoint quebrou

A API é não-oficial e endpoints podem sumir. Se um retornar 404 ou HTML em vez de JSON:
1. Avise o usuário.
2. Tente um endpoint alternativo (ex: se `/partidas` quebrar, tente `/partidas/{rodada}` com o número da rodada atual obtido em `/mercado/status`).
3. Se nada funcionar, peça ao usuário pra colar os dados no chat.
