"""
Resolução do caminho raiz do repositório cartola-skills.

Ordem de resolução:
1. Variável de ambiente CARTOLA_REPO_ROOT (override manual)
2. Cálculo relativo ao arquivo: .../cartola-dados/scripts/paths.py -> .../
   (funciona tanto com instalação direta quanto via symlink em ~/.claude/skills/)

Uso:
    from paths import REPO_ROOT, HISTORICO_DIR, snapshot_dir
    d = snapshot_dir(2026, 12)  # Path pra historico/2026/rodada-12/
    d.mkdir(parents=True, exist_ok=True)
"""
import os
from pathlib import Path


def resolve_repo_root() -> Path:
    # Override por env var
    env = os.environ.get("CARTOLA_REPO_ROOT")
    if env:
        p = Path(env).expanduser().resolve()
        if p.exists():
            return p
        raise RuntimeError(
            f"CARTOLA_REPO_ROOT aponta pra {p}, mas o diretório não existe."
        )

    # Cálculo relativo. __file__ resolve symlinks com .resolve().
    # Este arquivo está em: <repo>/cartola-dados/scripts/paths.py
    here = Path(__file__).resolve()
    repo_root = here.parent.parent.parent  # scripts -> cartola-dados -> repo
    # Sanity check: um repo válido tem pelo menos cartola-dados/ e cartola-escalador/
    if (repo_root / "cartola-dados").is_dir() and (repo_root / "cartola-escalador").is_dir():
        return repo_root

    raise RuntimeError(
        f"Não consegui resolver o raiz do repo a partir de {here}. "
        f"Defina CARTOLA_REPO_ROOT apontando pro diretório do repo cartola-skills."
    )


REPO_ROOT = resolve_repo_root()
HISTORICO_DIR = REPO_ROOT / "historico"


def snapshot_dir(ano: int, rodada: int) -> Path:
    """Retorna o Path pro diretório de uma rodada específica."""
    return HISTORICO_DIR / str(ano) / f"rodada-{rodada:02d}"


if __name__ == "__main__":
    # Diagnóstico: rode `python3 paths.py` pra checar que a resolução funciona
    print(f"REPO_ROOT   = {REPO_ROOT}")
    print(f"HISTORICO   = {HISTORICO_DIR}")
    print(f"Ex. snapshot = {snapshot_dir(2026, 12)}")
