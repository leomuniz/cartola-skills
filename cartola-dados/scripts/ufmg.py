"""
ufmg.py — parser das tabelas UFMG do Brasileirão Série A.

Cinco tabelas públicas:
- classificacao-geral_seriea                    (panorama)
- classificacao-das-ultimas-10-rodadas_seriea   (forma recente) — MAIS IMPORTANTE
- tabela-da-proxima-rodada_seriea               (probabilidades PVM/PE/PVV)
- classificacao-como-mandante_seriea            (força em casa)
- classificacao-como-visitante_seriea           (força fora)

Robustez: cada fetch+parse é isolado. Falha em uma não derruba as outras.
O caller recebe um dict com as que funcionaram e uma lista de falhas.
"""
import re
import sys
import time
import urllib.request
import urllib.error
from html.parser import HTMLParser
from typing import Any

BASE = "https://www.mat.ufmg.br/futebol"
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
}

# Canonicalização de nomes de times (UFMG usa nomes completos; Cartola usa abreviações)
# Mapeamento pra normalizar em chaves de abreviação estilo Cartola.
NOME_PARA_ABREV = {
    "Palmeiras": "PAL", "Flamengo": "FLA", "São Paulo": "SAO", "Fluminense": "FLU",
    "Bahia": "BAH", "Athletico-PR": "CAP", "Atlético-PR": "CAP", "Athletico": "CAP",
    "Coritiba": "CFC", "Atlético-MG": "CAM", "Atletico-MG": "CAM", "Grêmio": "GRE",
    "Vasco da Gama": "VAS", "Vasco": "VAS", "Santos": "SAN", "Internacional": "INT",
    "Bragantino": "RBB", "RB Bragantino": "RBB", "Red Bull Bragantino": "RBB",
    "Vitória": "VIT", "Corinthians": "COR", "Botafogo": "BOT", "Cruzeiro": "CRU",
    "Remo": "REM", "Chapecoense": "CHA", "Mirassol": "MIR", "Fortaleza": "FOR",
    "Juventude": "JUV", "Cuiabá": "CUI", "Ceará": "CEA", "Sport": "SPT",
}


def abrev(nome: str) -> str | None:
    """Converte nome do time pra abreviação estilo Cartola, ou None se desconhecido."""
    nome = nome.strip()
    if nome in NOME_PARA_ABREV:
        return NOME_PARA_ABREV[nome]
    # Tenta normalização leve: maiúsculas/minúsculas, com/sem acentos
    for k, v in NOME_PARA_ABREV.items():
        if k.lower() == nome.lower():
            return v
    return None


class _TableExtractor(HTMLParser):
    """Extrai todas as tabelas de um HTML como lista de listas de strings."""
    def __init__(self):
        super().__init__()
        self.tables: list[list[list[str]]] = []
        self.current_table = None
        self.current_row = None
        self.current_cell = None
        self.in_cell = False

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.current_table = []
        elif tag == "tr" and self.current_table is not None:
            self.current_row = []
        elif tag in ("td", "th") and self.current_row is not None:
            self.current_cell = []
            self.in_cell = True

    def handle_endtag(self, tag):
        if tag == "table" and self.current_table is not None:
            self.tables.append(self.current_table)
            self.current_table = None
        elif tag == "tr" and self.current_row is not None:
            if self.current_row:
                self.current_table.append(self.current_row)
            self.current_row = None
        elif tag in ("td", "th") and self.in_cell:
            text = " ".join(self.current_cell).strip()
            text = re.sub(r"\s+", " ", text)
            self.current_row.append(text)
            self.current_cell = None
            self.in_cell = False

    def handle_data(self, data):
        if self.in_cell:
            self.current_cell.append(data)


def _fetch(url: str, tries: int = 3) -> str:
    last = None
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=20) as r:
                return r.read().decode("utf-8", errors="replace")
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as e:
            last = e
            if i < tries - 1:
                time.sleep(1.5 * (i + 1))
    raise RuntimeError(f"Falha em {url}: {last}")


def _parse_html_tables(html: str) -> list[list[list[str]]]:
    p = _TableExtractor()
    p.feed(html)
    return p.tables


def _to_number(s: str):
    """Tenta converter string pra int ou float. Retorna string original se falhar."""
    s = s.strip().replace(",", ".")
    if s == "":
        return None
    try:
        if "." in s:
            return float(s)
        return int(s)
    except ValueError:
        return s


def _parse_classif(html: str) -> list[dict]:
    """
    Parser genérico pras 4 tabelas de classificação (geral, últimas 10, mandante, visitante).
    Todas têm estrutura: N | TIMES | PG | J | V | E | D | GF | GC | S | R
    Retorna lista de dicts com chaves: posicao, time (abrev), time_nome, pg, j, v, e, d, gf, gc, saldo, aproveitamento
    """
    tables = _parse_html_tables(html)
    # A página tem uma tabela principal com 11 colunas. Pega a maior que bater.
    alvo = None
    for t in tables:
        if not t or len(t) < 3:
            continue
        header = [c.lower() for c in t[0]]
        # Checagem leve: tem "times" e "pg" no header
        if any("times" in c for c in header) and any(c == "pg" for c in header):
            alvo = t
            break
    if not alvo:
        raise ValueError("Não encontrei tabela de classificação no HTML")

    rows = []
    for row in alvo[1:]:
        if len(row) < 11:
            continue
        nome = row[1].strip()
        abv = abrev(nome)
        rows.append({
            "posicao": _to_number(row[0]),
            "time": abv,
            "time_nome": nome,
            "pg": _to_number(row[2]),
            "j": _to_number(row[3]),
            "v": _to_number(row[4]),
            "e": _to_number(row[5]),
            "d": _to_number(row[6]),
            "gf": _to_number(row[7]),
            "gc": _to_number(row[8]),
            "saldo": _to_number(row[9]),
            "aproveitamento": _to_number(row[10]),
        })
    return rows


def _parse_proxima_rodada(html: str) -> list[dict]:
    """
    Tabela da próxima rodada: Mandante | PVM | PE | PVV | Visitante
    Retorna lista com chaves: mandante, mandante_nome, visitante, visitante_nome, pvm, pe, pvv
    """
    tables = _parse_html_tables(html)
    alvo = None
    for t in tables:
        if not t or len(t) < 2:
            continue
        header = [c.lower() for c in t[0]]
        if any("pvm" in c for c in header) and any("mandante" in c for c in header):
            alvo = t
            break
    if not alvo:
        raise ValueError("Não encontrei tabela de próxima rodada no HTML")

    rows = []
    for row in alvo[1:]:
        if len(row) < 5:
            continue
        # Algumas linhas são legendas (PVM = probabilidade...). Pulamos as que não têm números nas 3 colunas centrais.
        pvm = _to_number(row[1])
        pe = _to_number(row[2])
        pvv = _to_number(row[3])
        if not all(isinstance(x, (int, float)) for x in (pvm, pe, pvv)):
            continue
        mandante = row[0].strip()
        visitante = row[4].strip()
        rows.append({
            "mandante": abrev(mandante),
            "mandante_nome": mandante,
            "visitante": abrev(visitante),
            "visitante_nome": visitante,
            "pvm": pvm,
            "pe": pe,
            "pvv": pvv,
        })
    return rows


TABELAS = {
    "geral": ("classificacao-geral_seriea/", _parse_classif),
    "ultimas_10": ("classificacao-das-ultimas-10-rodadas_seriea/", _parse_classif),
    "mandante": ("classificacao-como-mandante_seriea/", _parse_classif),
    "visitante": ("classificacao-como-visitante_seriea/", _parse_classif),
    "proxima_rodada": ("tabela-da-proxima-rodada_seriea/", _parse_proxima_rodada),
}


def fetch_todas() -> tuple[dict[str, Any], list[dict]]:
    """
    Busca e parseia todas as 5 tabelas. Retorna (resultados, falhas).
    - resultados: dict {nome_tabela: lista_de_dicts} pras que funcionaram
    - falhas: lista de {"tabela": nome, "erro": str} pras que quebraram
    """
    resultados = {}
    falhas = []
    for nome, (path, parser) in TABELAS.items():
        url = f"{BASE}/{path}"
        try:
            html = _fetch(url)
            resultados[nome] = parser(html)
            print(f"  ✓ {nome}: {len(resultados[nome])} linhas", file=sys.stderr)
        except Exception as e:
            falhas.append({"tabela": nome, "erro": str(e)})
            print(f"  ✗ {nome}: {e}", file=sys.stderr)
    return resultados, falhas


if __name__ == "__main__":
    res, fal = fetch_todas()
    print(f"\nOK em {len(res)} / 5 tabelas.")
    if fal:
        print(f"Falhas: {[f['tabela'] for f in fal]}")
