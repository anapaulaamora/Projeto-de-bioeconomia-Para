"""Bronze tabular: copia uma coleta para Parquet, com colunas de linhagem.

Os valores não são alterados e o JSON original continua na pasta da coleta.
Grava em data/bronze/<coleta>/tabelas/.
"""
import json
from datetime import datetime

import pandas as pd

from comum import RAIZ, ler_manifesto, salvar, ultima_coleta


def linhas_sidra(dados):
    return dados[1:]  # a 1ª linha é o dicionário de colunas


def linhas_locais(dados):
    return [{"grupo_gid": g["gid"], "grupo": g["name"], **local}
            for g in dados["lois"] for local in g["loinames"]]


def linhas_prodes(dados):
    linhas = []
    for periodo in dados["periods"]:
        datas = {f"inicio_{k}": v for k, v in periodo["startDate"].items()}
        datas |= {f"fim_{k}": v for k, v in periodo["endDate"].items()}
        for f in periodo["features"]:
            for area in f["areas"] or [{}]:
                linhas.append({**datas, "loi": f["loi"], "loiname": f["loiname"], **area})
    return linhas


def para_tabela(caminho):
    """Lê um JSON da coleta e devolve uma linha por registro."""
    dados = json.loads(caminho.read_bytes())
    if caminho.name.startswith("ibge_"):
        return pd.DataFrame(linhas_sidra(dados))
    if caminho.name == "inpe_prodes_nomes_locais.json":
        return pd.DataFrame(linhas_locais(dados))
    return pd.DataFrame(linhas_prodes(dados))


def converter(pasta):
    agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    tabelas = {}
    for registro in ler_manifesto(pasta):
        caminho = pasta / registro["arquivo"]
        origem = caminho.relative_to(RAIZ).as_posix()
        tabelas[caminho.stem] = para_tabela(caminho).assign(origem_dados=origem, data_extracao=agora)
        print(f"ok  bronze/{caminho.stem:<32} {len(tabelas[caminho.stem]):>6} linhas")
    salvar(tabelas, pasta / "tabelas")


if __name__ == "__main__":
    converter(ultima_coleta())
