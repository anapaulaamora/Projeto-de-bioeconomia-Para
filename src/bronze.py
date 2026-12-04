"""Camada bronze: baixa os dados e grava a resposta original de cada fonte.

Cada execução cria uma pasta nova em data/bronze/ e não altera as anteriores.
O manifesto.csv registra endereço, data de coleta, tamanho e SHA-256.
"""
import csv
import hashlib
import json
import time
from datetime import datetime

import requests

from bronze_tabelas import converter
from comum import BRONZE

SIDRA = "https://apisidra.ibge.gov.br/values"
MUN_PA = "n6/in%20n3%2015"  # municípios do Pará
INPE = "https://terrabrasilis.dpi.inpe.br/app/prodes/dashboard/deforestation/files"

# (arquivo, fonte, conteúdo, endereço)
FONTES = [
    ("ibge_pof_2393.json", "IBGE", "Aquisição de açaí per capita, Brasil e UFs",
     f"{SIDRA}/t/2393/n1/all/n3/all/v/1207/p/all/c217/104364"),
    ("ibge_pam_5457.json", "IBGE", "PAM: açaí e cacau, municípios do PA",
     f"{SIDRA}/t/5457/{MUN_PA}/v/all/p/2015-2024/c782/45982,40138"),
    ("ibge_pevs_289.json", "IBGE", "PEVS: açaí e castanha-do-pará, municípios do PA",
     f"{SIDRA}/t/289/{MUN_PA}/v/all/p/2015-2024/c193/3403,3405"),
    ("ibge_pib_5938.json", "IBGE", "PIB dos municípios do PA",
     f"{SIDRA}/t/5938/{MUN_PA}/v/37/p/2015-2023"),
    ("ibge_populacao_6579.json", "IBGE", "População estimada (sem 2022 e 2023)",
     f"{SIDRA}/t/6579/{MUN_PA}/v/9324/p/2015-2021,2024"),
    ("ibge_censo_4709.json", "IBGE", "População do Censo 2022",
     f"{SIDRA}/t/4709/{MUN_PA}/v/93/p/2022"),
    ("ibge_area_4714.json", "IBGE", "Área territorial dos municípios (2022)",
     f"{SIDRA}/t/4714/{MUN_PA}/v/6318/p/2022"),
    ("inpe_prodes_amazonia_legal.json", "INPE", "PRODES: desmatamento anual, Amazônia Legal",
     f"{INPE}/data/prodes_legal_amazon.json"),
    ("inpe_prodes_nomes_locais.json", "INPE", "Nomes e códigos IBGE usados no PRODES",
     f"{INPE}/config/loinames/prodes_legal_amazon.json"),
]


def baixar(url, tentativas=3):
    for n in range(1, tentativas + 1):
        try:
            resposta = requests.get(url, timeout=300)
            resposta.raise_for_status()
            json.loads(resposta.content)  # recusa página de erro no lugar do dado
            return resposta.content
        except (requests.RequestException, ValueError):
            if n == tentativas:
                raise
            time.sleep(5 * n)


def agora():
    return datetime.now().astimezone()


def coletar(pasta, arquivo, fonte, conteudo, url):
    """Baixa uma fonte, grava o arquivo e devolve sua linha do manifesto."""
    dados = baixar(url)
    (pasta / arquivo).write_bytes(dados)
    print(f"ok  {arquivo}  ({len(dados):,} bytes)")
    return {"arquivo": arquivo, "fonte": fonte, "conteudo": conteudo, "url": url,
            "coletado_em": agora().isoformat(timespec="seconds"), "formato": "JSON",
            "bytes": len(dados), "sha256": hashlib.sha256(dados).hexdigest()}


def gravar_manifesto(pasta, registros):
    with open(pasta / "manifesto.csv", "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=registros[0].keys())
        escritor.writeheader()
        escritor.writerows(registros)


def main():
    destino = BRONZE / agora().strftime("%Y-%m-%d_%H%M%S")
    parcial = destino.with_name(destino.name + "_incompleta")
    parcial.mkdir(parents=True)
    gravar_manifesto(parcial, [coletar(parcial, *fonte) for fonte in FONTES])
    # só perde o sufixo "_incompleta" quando todas as fontes foram baixadas
    parcial.rename(destino)
    print(f"\nColeta completa em {destino}")
    converter(destino)


if __name__ == "__main__":
    main()
