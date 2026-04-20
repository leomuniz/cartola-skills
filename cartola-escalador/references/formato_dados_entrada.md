# Formato dos dados de entrada

O usuário cola (ou anexa) o JSON produzido por `scripts/fetch_cartola.py`. Estrutura esperada:

```json
{
  "mercado": {
    "rodada_atual": 12,
    "status_mercado": 1,
    "fechamento": {"dia": 20, "mes": 4, "hora": 16, "minuto": 0},
    "temporada": 2026
  },
  "clubes": {
    "262": "Flamengo",
    "275": "Palmeiras",
    ...
  },
  "partidas": [
    {
      "mandante": "Flamengo",
      "visitante": "Palmeiras",
      "mandante_id": 262,
      "visitante_id": 275,
      "local": "Maracanã",
      "partida_data": "2026-04-20 16:00:00",
      "valida": true
    },
    ...
  ],
  "atletas": [
    {
      "id": 12345,
      "apelido": "Pedro",
      "nome": "Pedro Guilherme Abreu",
      "clube": "Flamengo",
      "clube_id": 262,
      "posicao": "ata",
      "status": "provavel",
      "preco": 15.5,
      "variacao": 1.2,
      "media": 8.1,
      "media_basica": 5.3,
      "jogos": 10,
      "minutos": 890,
      "pontos_ultima": 9.4,
      "scouts": {"G": 4, "A": 2, "FD": 15, "FF": 8, "FS": 12, "CA": 1},
      "confronto": {"adversario": "Palmeiras", "casa": true},
      "ultimas_pontuacoes": [
        {"rodada": 11, "pontos": 11.7},
        {"rodada": 10, "pontos": 4.6},
        {"rodada": 9, "pontos": 9.4}
      ],
      "media_recente": 8.57
    },
    ...
  ]
}
```

## Campos opcionais (só aparecem se o script foi rodado com `--ultimas-rodadas N`)

- **`ultimas_pontuacoes`**: lista das últimas N rodadas jogadas pelo atleta, ordenada da mais recente pra mais antiga. Cada item é `{"rodada": int, "pontos": float}`.
- **`media_recente`**: média aritmética das pontuações em `ultimas_pontuacoes`.

Use esses campos pra detectar **forma recente** (tendência de alta/baixa) que a `media` cumulativa esconde. Exemplos:
- Média cumulativa 7,93 mas média recente 6,70 com tendência decrescente → atacante em queda.
- Média cumulativa 5,50 mas média recente 8,57 com tendência crescente → atacante em alta, priorize.

Se os campos não aparecerem, é porque o usuário rodou o script sem `--ultimas-rodadas`. Trabalhe com `media` e `pontos_ultima` e mencione a limitação no output.

## Checagens ao receber os dados

1. **status_mercado**: se != 1, avise que está fechado antes de prosseguir.
2. **rodada_atual**: mostre ao usuário pra ele confirmar que está escalando a rodada certa.
3. **atletas vazio ou muito pequeno** (< 300): algo deu errado. Peça pra rodar de novo.
4. **partidas vazio**: peça pra rodar de novo — pode ter sido chamada em horário ruim.

## Dados UFMG (opcional)

Se o usuário anexar/colar as tabelas UFMG, espere algo assim (pode variar — se vier HTML, extraia os campos relevantes):

```
ÚLTIMAS 10 RODADAS
1º Flamengo - 25 pts - 18 gols pró - 6 gols contra
2º Palmeiras - 22 pts - 15 GP - 7 GC
...

CLASSIFICAÇÃO GERAL
1º Flamengo - 60 pts ...

PROBABILIDADES PRÓXIMA RODADA
Flamengo x Palmeiras — Fla: 52% | Empate: 24% | Pal: 24%
...
```

Extraia: posição nas últimas 10, GP e GC das últimas 10, probabilidade de vitória na próxima rodada. Se vier só parte, trabalhe com o que tem.

## Se o usuário colar só texto ad-hoc

Às vezes ele pode colar menos estruturado (ex: só os confrontos, ou só umas observações). Aceite — só pergunte pelo JSON completo se notar que vai ficar difícil dar uma escalação boa sem os dados dos atletas.
