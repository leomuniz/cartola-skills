#!/usr/bin/env python3
"""
fetch_all.py — Orquestrador de coleta de dados do CartolaFC + UFMG.

IMPORTANTE: rode no terminal do usuário (Claude Code). Requer acesso à rede
pra api.cartolafc.globo.com e www.mat.ufmg.br.

Uso:
    python3 fetch_all.py                              # rodada atual, cache inteligente
    python3 fetch_all.py --force                      # rebaixa mesmo se tiver cache
    python3 fetch_all.py --ultimas-rodadas 3          # padrão já é 3; use 0 pra desabilitar
    python3 fetch_all.py --only cartola               # só Cartola, pula UFMG
    python3 fetch_all.py --only ufmg                  # só UFMG, pula Cartola

Onde salva: <repo>/historico/<ano>/rodada-<NN>/
    - meta.json              (status_mercado, timestamp_coleta, rodada_atual, fontes)
    - cartola.json           (mercado, clubes, partidas, atletas)
    - ufmg_geral.json
    - ufmg_ultimas_10.json
    - ufmg_proxima_rodada.json
    - ufmg_mandante.json
    - ufmg_visitante.json

Idempotência:
    - Mercado ABERTO (status=1): sempre rebaixa cartola.json e UFMG (dados mudam)
    - Mercado FECHADO (status=2+): se snapshot já existe, retorna cache
    - --force ignora cache sempre

Requisitos: Python 3.9+ (só stdlib).
"""
import argparse
import json
import sys
import time
import urllib.request
import urllib.error
from datetime import datetime
from pathlib import Path

# Importa módulos irmãos
sys.path.insert(0, str(Path(__file__).resolve().parent))
from paths import snapshot_dir, REPO_ROOT  # noqa: E402
import ufmg as ufmg_mod  # noqa: E402

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
    "Accept": "application/json",
}
BASE = "https://api.cartolafc.globo.com"

POS_MAP = {1: "gol", 2: "lat", 3: "zag", 4: "mei", 5: "ata", 6: "tec"}
STATUS_MAP = {7: "provavel", 5: "contundido", 2: "duvida", 3: "suspenso", 6: "nulo"}


def _get(path, tries=3):
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(BASE + path, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except (urllib.error.URLError, urllib.error.HTTPError, json.JSONDecodeError) as e:
            last = e
            if i < tries - 1:
                time.sleep(1.5 * (i + 1))
    raise RuntimeError(f"Falha ao buscar {path}: {last}")


def calc_media_basica(media, jogos, scouts):
    if not jogos or jogos == 0:
        return 0.0
    gols = scouts.get("G", 0) or 0
    assist = scouts.get("A", 0) or 0
    total = media * jogos
    basica = total - (gols * 8) - (assist * 5)
    return round(basica / jogos, 2)


def fetch_ultimas_rodadas(rodada_atual, n):
    """Baixa pontuações das N rodadas anteriores à atual."""
    historico = {}
    for r in range(rodada_atual - 1, max(0, rodada_atual - 1 - n), -1):
        try:
            print(f"  Pontuações rodada {r}...", file=sys.stderr)
            resp = _get(f"/atletas/pontuados/{r}")
            for aid_str, data in resp.get("atletas", {}).items():
                try:
                    aid = int(aid_str)
                except ValueError:
                    continue
                pts = data.get("pontuacao")
                if pts is None:
                    continue
                historico.setdefault(aid, []).append((r, round(pts, 2)))
        except Exception as e:
            print(f"  ! Rodada {r} falhou ({e}); pulando.", file=sys.stderr)
    return historico


def fetch_cartola(ultimas_rodadas=3, include_all_status=False):
    """Baixa API do Cartola e retorna dict consolidado."""
    print("Baixando /mercado/status...", file=sys.stderr)
    status = _get("/mercado/status")
    rodada_atual = status.get("rodada_atual", 0)

    print("Baixando /clubes...", file=sys.stderr)
    clubes_raw = _get("/clubes")
    clubes = {int(cid): c["nome"] for cid, c in clubes_raw.items()}

    print("Baixando /partidas...", file=sys.stderr)
    try:
        partidas_raw = _get("/partidas")
    except Exception as e:
        print(f"  /partidas falhou: {e}; tentando /partidas/{rodada_atual}", file=sys.stderr)
        partidas_raw = _get(f"/partidas/{rodada_atual}")

    partidas = []
    confronto_por_clube = {}
    for p in partidas_raw.get("partidas", []):
        casa_id = p["clube_casa_id"]
        fora_id = p["clube_visitante_id"]
        partidas.append({
            "mandante": clubes.get(casa_id, str(casa_id)),
            "visitante": clubes.get(fora_id, str(fora_id)),
            "mandante_id": casa_id,
            "visitante_id": fora_id,
            "local": p.get("local"),
            "partida_data": p.get("partida_data"),
            "valida": p.get("valida", True),
        })
        confronto_por_clube[casa_id] = {"adversario": clubes.get(fora_id), "casa": True}
        confronto_por_clube[fora_id] = {"adversario": clubes.get(casa_id), "casa": False}

    print("Baixando /atletas/mercado...", file=sys.stderr)
    mercado = _get("/atletas/mercado")

    historico = {}
    if ultimas_rodadas > 0 and rodada_atual > 1:
        print(f"Baixando histórico últimas {ultimas_rodadas} rodadas...", file=sys.stderr)
        historico = fetch_ultimas_rodadas(rodada_atual, ultimas_rodadas)

    atletas_out = []
    for a in mercado.get("atletas", []):
        sid = a.get("status_id")
        if not include_all_status and sid != 7:
            continue
        pos = POS_MAP.get(a.get("posicao_id"), "?")
        clube_id = a.get("clube_id")
        jogos = a.get("jogos_num", 0) or 0
        media = a.get("media_num", 0) or 0
        scouts = a.get("scout") or {}
        aid = a.get("atleta_id")

        entry = {
            "id": aid,
            "apelido": a.get("apelido"),
            "nome": a.get("nome"),
            "clube": clubes.get(clube_id, str(clube_id)),
            "clube_id": clube_id,
            "posicao": pos,
            "status": STATUS_MAP.get(sid, "?"),
            "preco": a.get("preco_num"),
            "variacao": a.get("variacao_num"),
            "media": media,
            "media_basica": calc_media_basica(media, jogos, scouts),
            "jogos": jogos,
            "minutos": a.get("minutos_num", 0),
            "pontos_ultima": a.get("pontos_num"),
            "scouts": scouts,
            "confronto": confronto_por_clube.get(clube_id, {}),
        }
        if historico and aid in historico:
            ultimas = historico[aid]
            entry["ultimas_pontuacoes"] = [{"rodada": r, "pontos": p} for r, p in ultimas]
            pts = [p for _, p in ultimas]
            if pts:
                entry["media_recente"] = round(sum(pts) / len(pts), 2)

        atletas_out.append(entry)

    return {
        "mercado": {
            "rodada_atual": rodada_atual,
            "status_mercado": status.get("status_mercado"),
            "fechamento": status.get("fechamento"),
            "temporada": status.get("temporada"),
        },
        "clubes": {str(k): v for k, v in clubes.items()},
        "partidas": partidas,
        "atletas": atletas_out,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true",
                    help="Rebaixa tudo mesmo se tiver cache")
    ap.add_argument("--ultimas-rodadas", type=int, default=3,
                    help="Quantas rodadas anteriores de pontuação incluir (0=desabilita)")
    ap.add_argument("--include-all-status", action="store_true",
                    help="Inclui contundidos/dúvidas/suspensos (default: só prováveis)")
    ap.add_argument("--only", choices=["cartola", "ufmg"],
                    help="Limita coleta a uma fonte só")
    args = ap.parse_args()

    # Passo 1: precisamos do /mercado/status pra saber qual rodada estamos.
    # Se --only ufmg, ainda precisamos da rodada — mas não temos como saber sem ir no Cartola.
    # Solução: sempre consultamos /mercado/status (barato) e só pulamos o resto se --only ufmg.
    print("Consultando /mercado/status pra identificar rodada atual...", file=sys.stderr)
    status_info = _get("/mercado/status")
    rodada = status_info.get("rodada_atual", 0)
    status_mercado = status_info.get("status_mercado")
    temporada = status_info.get("temporada", datetime.now().year)

    if rodada == 0:
        print("ERRO: rodada_atual=0. Mercado pode estar em manutenção.", file=sys.stderr)
        sys.exit(1)

    snap = snapshot_dir(temporada, rodada)
    snap.mkdir(parents=True, exist_ok=True)
    print(f"Snapshot: {snap}", file=sys.stderr)
    print(f"Mercado: status={status_mercado} (1=aberto, 2=fechado)", file=sys.stderr)

    # Cache inteligente:
    # - Mercado ABERTO (1): sempre rebaixa (dados mudam até o fechamento)
    # - Mercado FECHADO (2+): só baixa se faltar algum arquivo OU --force
    meta_path = snap / "meta.json"
    cartola_path = snap / "cartola.json"
    mercado_fechado = status_mercado != 1

    # --- CARTOLA ---
    if args.only != "ufmg":
        precisa_baixar_cartola = args.force or (not cartola_path.exists()) or (not mercado_fechado)
        if precisa_baixar_cartola:
            print("\n=== Baixando dados Cartola ===", file=sys.stderr)
            dados = fetch_cartola(
                ultimas_rodadas=args.ultimas_rodadas,
                include_all_status=args.include_all_status,
            )
            cartola_path.write_text(
                json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            print(f"  → {cartola_path.name} ({len(dados['atletas'])} atletas)", file=sys.stderr)
        else:
            print(f"Cartola: cache hit ({cartola_path.name} já existe e mercado fechado)", file=sys.stderr)

    # --- UFMG ---
    ufmg_falhas = []
    ufmg_ok = []
    if args.only != "cartola":
        # Mesmo critério de cache das tabelas UFMG: sempre baixa se mercado aberto ou --force
        tabelas_salvas = {nome: (snap / f"ufmg_{nome}.json") for nome in ufmg_mod.TABELAS}
        faltando = [n for n, p in tabelas_salvas.items() if not p.exists()]
        precisa_baixar_ufmg = args.force or (not mercado_fechado) or len(faltando) > 0

        if precisa_baixar_ufmg:
            print("\n=== Baixando tabelas UFMG ===", file=sys.stderr)
            resultados, falhas = ufmg_mod.fetch_todas()
            for nome, dados in resultados.items():
                p = tabelas_salvas[nome]
                p.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")
                ufmg_ok.append(nome)
            ufmg_falhas = falhas
        else:
            print("UFMG: cache hit (todas as tabelas já existem e mercado fechado)", file=sys.stderr)
            ufmg_ok = list(tabelas_salvas.keys())

    # --- META ---
    meta = {
        "temporada": temporada,
        "rodada_atual": rodada,
        "status_mercado": status_mercado,
        "timestamp_coleta": datetime.now().isoformat(timespec="seconds"),
        "fontes_ok": {
            "cartola": cartola_path.exists(),
            "ufmg": ufmg_ok,
        },
        "ufmg_falhas": ufmg_falhas,
    }
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"\n✓ Snapshot salvo: {snap}", file=sys.stderr)
    print(f"  rodada={rodada} status={status_mercado} cartola={'ok' if cartola_path.exists() else 'MISSING'} ufmg={len(ufmg_ok)}/5", file=sys.stderr)
    if ufmg_falhas:
        print(f"  UFMG falhas: {[f['tabela'] for f in ufmg_falhas]}", file=sys.stderr)

    # Pro caller programático, printa o caminho do snapshot em stdout
    print(snap)


if __name__ == "__main__":
    main()
