# cartola-skills

Conjunto de skills do Claude Code pra ajudar a escalar o CartolaFC seguindo um método próprio, com dados da API oficial do Cartola e das tabelas UFMG.

## Skills neste repo

| Skill | Responsabilidade |
|---|---|
| `cartola-dados` | Busca dados do Cartola e UFMG, normaliza e salva em `historico/<ano>/rodada-<NN>/` |
| `cartola-escalador` | Monta time ideal (sem orçamento) e time real (com orçamento) com justificativas |

**Futuras**:
- `cartola-confrontos` — análise detalhada dos 10 jogos da rodada
- `cartola-rankers` — top-N candidatos por posição com justificativa

## Instalação (via symlinks)

Clona o repo onde quiser e cria symlinks em `~/.claude/skills/`:

```bash
# 1. Clone
git clone git@github.com:SEU-USUARIO/cartola-skills.git ~/projetos/cartola-skills

# 2. Crie o diretório de skills do Claude Code se não existir
mkdir -p ~/.claude/skills

# 3. Crie os symlinks
ln -s ~/projetos/cartola-skills/cartola-dados      ~/.claude/skills/cartola-dados
ln -s ~/projetos/cartola-skills/cartola-escalador  ~/.claude/skills/cartola-escalador

# 4. Verifique
ls -la ~/.claude/skills/
# Deve mostrar os symlinks apontando pro repo.
```

Vantagens dos symlinks: você edita os arquivos no repo (versionados com git), o Claude Code lê pelos links, updates são instantâneos, outras skills de outros repos convivem sem conflito.

## (Opcional) Variável de ambiente

Se os symlinks derem algum problema de resolução de caminho, ou se preferir ser explícito, defina:

```bash
export CARTOLA_REPO_ROOT=~/projetos/cartola-skills
```

No `~/.zshrc` ou `~/.bashrc`. Os scripts vão usar essa variável no lugar do cálculo automático.

## Estrutura do repo

```
cartola-skills/
├── README.md
├── .gitignore
├── cartola-dados/
│   ├── SKILL.md
│   └── scripts/
│       ├── paths.py         # resolução do REPO_ROOT
│       ├── ufmg.py          # parser das 5 tabelas UFMG
│       ├── fetch_all.py     # orquestrador principal
│       └── load.py          # helper pra outras skills lerem snapshots
├── cartola-escalador/
│   ├── SKILL.md
│   └── references/
│       ├── glossario.md
│       ├── criterios_por_posicao.md
│       ├── api_reference.md
│       ├── formacoes.md
│       ├── batedores_penalti.md
│       └── formato_dados_entrada.md
└── historico/                # criado automaticamente quando cartola-dados roda
    └── <ano>/
        └── rodada-<NN>/
            ├── meta.json
            ├── cartola.json
            └── ufmg_*.json
```

## Uso básico

No Claude Code, dentro de qualquer projeto:

```
> escala meu cartola pra rodada atual, tenho 126 cartoletas
```

O Claude vai:
1. Invocar `cartola-dados` (baixa ou pega do cache)
2. Invocar `cartola-escalador` com seus parâmetros
3. Devolver time ideal + time real com justificativas

Ou invoque manualmente:
```
> /cartola-escalador
```

## Sobre o histórico

A pasta `historico/` é versionada no repo. Cada rodada ocupa ~500KB, então 38 rodadas = ~20MB por temporada. Os snapshots viram backup natural via git push e permitem retrospectiva (comparar o que a skill sugeriu vs o que aconteceu na rodada).

Se em algum momento o repo ficar grande demais, temporadas antigas podem ser movidas pra releases ou pra um repo separado.

## Requisitos

- Python 3.9+ (só stdlib, sem pip install)
- Claude Code instalado
- Acesso de rede (sandbox do Claude.ai não funciona — skills deste repo assumem terminal do usuário)

## Licença

Uso pessoal. Não redistribuir sem autorização.
