---
name: cartola-dados
description: Busca, normaliza e salva localmente os dados do CartolaFC (API oficial) e as 5 tabelas da UFMG (classificação geral, últimas 10 rodadas, próxima rodada com probabilidades, como mandante, como visitante). Não faz análise — apenas coleta e persistência em `historico/<ano>/rodada-<NN>/`. Use esta skill como primeiro passo de qualquer fluxo Cartola: escalação, análise de confrontos, rankings por posição. Invocada por outras skills (cartola-escalador, cartola-confrontos, cartola-rankers) ou diretamente quando o usuário quiser só atualizar os dados sem análise.
---

# Cartola Dados

Skill de infraestrutura. Responsável por **buscar, normalizar e armazenar** os dados que alimentam as outras skills do ecossistema cartola-skills. Não analisa, não decide, não escala — apenas coleta.

## O que faz

1. Consulta a API do CartolaFC (`api.cartolafc.globo.com`):
   - `/mercado/status` (status do mercado, rodada atual)
   - `/clubes` (mapa id→nome)
   - `/partidas` (confrontos da rodada)
   - `/atletas/mercado` (todos os jogadores com preço, média, scouts, status)
   - `/atletas/pontuados/{rodada}` pra cada uma das últimas 3 rodadas (forma recente)

2. Consulta 5 tabelas da UFMG (`www.mat.ufmg.br`):
   - Classificação geral
   - Classificação das últimas 10 rodadas (forma recente dos times)
   - Tabela da próxima rodada (PVM/PE/PVV — probabilidades de vitória do mandante, empate, visitante)
   - Classificação como mandante (força em casa)
   - Classificação como visitante (força fora)

3. Salva em `<repo>/historico/<ano>/rodada-<NN>/`:
   - `meta.json` — status do mercado, timestamp da coleta, lista de fontes OK e falhas
   - `cartola.json` — dados consolidados da API (atletas filtrados pra prováveis por padrão)
   - `ufmg_geral.json`, `ufmg_ultimas_10.json`, `ufmg_proxima_rodada.json`, `ufmg_mandante.json`, `ufmg_visitante.json`

## Como executar

A skill vive em `<repo>/cartola-dados/`. O script principal é `scripts/fetch_all.py`. Quando invocada:

```bash
# Localize o script (via symlink ou direto no repo)
SCRIPT="$(dirname "$(find ~/.claude/skills/cartola-dados/scripts -name fetch_all.py 2>/dev/null | head -1)")/fetch_all.py"
# Alternativa: CARTOLA_REPO_ROOT=/caminho/pro/repo python3 $CARTOLA_REPO_ROOT/cartola-dados/scripts/fetch_all.py

python3 "$SCRIPT"
```

Opções úteis:
- `--force` — ignora cache, rebaixa tudo
- `--ultimas-rodadas N` — quantas rodadas anteriores de pontuação incluir (padrão 3, use 0 pra desabilitar)
- `--only cartola` ou `--only ufmg` — limita a uma fonte
- `--include-all-status` — inclui contundidos/dúvidas/suspensos (padrão: só prováveis)

O script imprime o **caminho do snapshot salvo** em stdout na última linha — útil pra pipelines.

## Idempotência

- **Mercado aberto** (status_mercado=1): sempre rebaixa (os prováveis mudam até o fechamento)
- **Mercado fechado** (status_mercado=2+): se o snapshot já existe, retorna cache. Use `--force` pra rebaixar mesmo assim.

## Como outras skills consomem os dados

Módulo Python `load.py` em `scripts/`:

```python
import sys
sys.path.insert(0, "<repo>/cartola-dados/scripts")
from load import load_snapshot, latest_snapshot

dados = latest_snapshot()
# dados["meta"], dados["cartola"], dados["ufmg"]["geral"], etc.

# Ou específico:
dados = load_snapshot(2026, 12)
```

`load.py` retorna `None` pra arquivos faltantes — caller deve lidar com isso.

## Quando invocar

- **Automaticamente**: quando outra skill (cartola-escalador, cartola-confrontos) precisa de dados — roda a skill silenciosamente e passa adiante.
- **Manualmente**: quando o usuário pedir "atualiza os dados da rodada", "baixa tudo", "me traz o status do mercado" — rode e informe o que foi coletado.

## Quando NÃO invocar

- Se já existe snapshot recente **da mesma rodada** e mercado está fechado: não precisa rodar de novo.
- Se outra skill já invocou `cartola-dados` nesta sessão e os dados já estão na memória.

## Erros comuns e como reagir

- **403 / "host_not_allowed"**: ambiente bloqueando `api.cartolafc.globo.com` ou `www.mat.ufmg.br`. Esta skill só funciona no Claude Code (terminal do usuário) onde a rede é liberada. No Claude.ai, use a variante antiga que aceita JSON colado.
- **Falha parcial UFMG**: o script continua mesmo que 1-4 tabelas quebrem. Confira `meta.json` → `fontes_ok.ufmg` e `ufmg_falhas` pra ver o que funcionou.
- **`rodada_atual=0`**: mercado em manutenção ou pré-temporada. Avise o usuário; não há como prosseguir.

## Estrutura de arquivos na skill

```
cartola-dados/
├── SKILL.md                  (este arquivo)
└── scripts/
    ├── paths.py              (resolução do REPO_ROOT)
    ├── ufmg.py               (parser das 5 tabelas UFMG)
    ├── fetch_all.py          (orquestrador principal)
    └── load.py               (helper pra outras skills lerem snapshots)
```

## Edição futura

Se o HTML da UFMG mudar e o parser quebrar, o arquivo a editar é `scripts/ufmg.py`. O formato esperado está no topo desse arquivo. Rode `python3 ufmg.py` pra testar parsers isolados.

Se endpoints do Cartola mudarem, edite `scripts/fetch_all.py`. Cada endpoint é uma chamada `_get("/path")` fácil de localizar.
