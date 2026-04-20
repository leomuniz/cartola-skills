"""
load.py — Carrega um snapshot de rodada pra consumo por outras skills.

Uso pela skill consumidora:
    import sys
    sys.path.insert(0, "<repo>/cartola-dados/scripts")
    from load import load_snapshot, latest_snapshot

    dados = load_snapshot(2026, 12)       # carrega rodada específica
    dados = latest_snapshot()             # carrega a mais recente que existir

    # dados é um dict com chaves:
    #   'meta', 'cartola', 'ufmg' (dict das 5 tabelas)
"""
import json
from pathlib import Path
from paths import HISTORICO_DIR, snapshot_dir


def load_snapshot(ano: int, rodada: int) -> dict:
    """Carrega todos os arquivos de um snapshot. Faltantes viram None."""
    snap = snapshot_dir(ano, rodada)
    if not snap.exists():
        raise FileNotFoundError(f"Snapshot não existe: {snap}")

    def _read(name):
        p = snap / name
        if not p.exists():
            return None
        return json.loads(p.read_text(encoding="utf-8"))

    return {
        "_snapshot_dir": str(snap),
        "meta": _read("meta.json"),
        "cartola": _read("cartola.json"),
        "ufmg": {
            "geral": _read("ufmg_geral.json"),
            "ultimas_10": _read("ufmg_ultimas_10.json"),
            "proxima_rodada": _read("ufmg_proxima_rodada.json"),
            "mandante": _read("ufmg_mandante.json"),
            "visitante": _read("ufmg_visitante.json"),
        },
    }


def latest_snapshot() -> dict:
    """Encontra o snapshot mais recente (maior ano, maior rodada) e carrega."""
    if not HISTORICO_DIR.exists():
        raise FileNotFoundError(f"Diretório {HISTORICO_DIR} não existe. Rode fetch_all.py primeiro.")

    anos = sorted([int(p.name) for p in HISTORICO_DIR.iterdir() if p.is_dir() and p.name.isdigit()], reverse=True)
    for ano in anos:
        ano_dir = HISTORICO_DIR / str(ano)
        rodadas = []
        for p in ano_dir.iterdir():
            if p.is_dir() and p.name.startswith("rodada-"):
                try:
                    n = int(p.name.split("-")[1])
                    rodadas.append(n)
                except ValueError:
                    continue
        if rodadas:
            return load_snapshot(ano, max(rodadas))

    raise FileNotFoundError(f"Nenhum snapshot encontrado em {HISTORICO_DIR}")


if __name__ == "__main__":
    try:
        d = latest_snapshot()
        print(f"Snapshot mais recente: {d['_snapshot_dir']}")
        meta = d.get("meta") or {}
        print(f"  rodada={meta.get('rodada_atual')} status={meta.get('status_mercado')}")
        cartola = d.get("cartola") or {}
        print(f"  atletas={len(cartola.get('atletas', []))}")
        print(f"  ufmg ok: {[k for k, v in d['ufmg'].items() if v]}")
    except FileNotFoundError as e:
        print(f"Nenhum snapshot ainda: {e}")
