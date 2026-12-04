"""Caminhos e funções usadas por mais de uma camada."""
import csv
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
BRONZE = RAIZ / "data" / "bronze"
SILVER = RAIZ / "data" / "silver"
GOLD = RAIZ / "data" / "gold"


def exigir(condicao, mensagem):
    """Para o script quando uma validação falha."""
    if not condicao:
        raise SystemExit(f"VALIDAÇÃO FALHOU: {mensagem}")


def ultima_coleta():
    pastas = sorted(p for p in BRONZE.glob("20*") if not p.name.endswith("_incompleta"))
    exigir(pastas, "nenhuma coleta completa; rode src/bronze.py")
    return pastas[-1]


def ler_manifesto(pasta):
    with open(pasta / "manifesto.csv", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def salvar(tabelas, destino):
    """Grava um dicionário {nome: DataFrame} em Parquet."""
    destino.mkdir(parents=True, exist_ok=True)
    for nome, tabela in tabelas.items():
        tabela.to_parquet(destino / f"{nome}.parquet", index=False)
