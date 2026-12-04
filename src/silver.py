"""Camada silver: limpa, tipa e padroniza a coleta bronze mais recente.

Os números entre parênteses são as decisões de docs/registro_decisoes.md.
Se uma validação falhar, o script para.
"""
import hashlib
import unicodedata
from datetime import datetime

import pandas as pd

from comum import SILVER, exigir, ler_manifesto, salvar, ultima_coleta

RECORTE = (2015, 2024)
PRODUTOS = {"45982": "acai", "40138": "cacau", "3403": "acai", "3405": "castanha_do_para"}
LINHAGEM = ["origem_dados", "data_extracao"]
CHAVES = {
    "municipios": ["cod_ibge"],
    "producao": ["cod_ibge", "ano", "fonte", "produto"],
    "pib": ["cod_ibge", "ano"],
    "populacao": ["cod_ibge", "ano"],
    "desmatamento": ["cod_ibge", "ano"],
    "consumo_acai": ["cod_uf", "ano_pof"],
}
FONTES = {
    "municipios": ["ibge_area_4714"],
    "producao": ["ibge_pam_5457", "ibge_pevs_289"],
    "pib": ["ibge_pib_5938"],
    "populacao": ["ibge_populacao_6579", "ibge_censo_4709"],
    "desmatamento": ["inpe_prodes_amazonia_legal"],
    "consumo_acai": ["ibge_pof_2393"],
}
LEITURA = {}  # contagens da limpeza, por arquivo (usadas no relatório)


# ---------- leitura ----------

def coleta_integra():
    """Última coleta, depois de conferir que nenhum JSON foi alterado."""
    pasta = ultima_coleta()
    for r in ler_manifesto(pasta):
        atual = hashlib.sha256((pasta / r["arquivo"]).read_bytes()).hexdigest()
        exigir(atual == r["sha256"], f"{r['arquivo']} foi alterado depois da coleta")
    return pasta


def limpar_textos(d):
    """Apara espaços e troca texto vazio por nulo. Devolve as duas contagens."""
    espacos = vazios = 0
    for coluna in d.columns.drop(LINHAGEM):
        if pd.api.types.is_string_dtype(d[coluna]):
            limpo = d[coluna].str.replace(r"\s+", " ", regex=True).str.strip()
            espacos += int((limpo.notna() & (limpo != d[coluna])).sum())
            vazios += int((limpo == "").sum())
            d[coluna] = limpo.mask(limpo == "")
    return espacos, vazios


def ler_bronze(pasta, nome):
    """Lê uma tabela da bronze já sem espaços sobrando e linhas repetidas (14)."""
    caminho = pasta / "tabelas" / f"{nome}.parquet"
    exigir(caminho.exists(), "bronze tabular ausente; rode src/bronze_tabelas.py")
    d = pd.read_parquet(caminho)
    espacos, vazios = limpar_textos(d)
    linhas = len(d)
    d = d.drop_duplicates(ignore_index=True)
    valores = d["V"] if "V" in d else pd.Series(dtype="string")
    LEITURA[nome] = {"linhas": linhas, "repetidas": linhas - len(d), "espacos": espacos,
                     "vazios": vazios, "traco": int((valores == "-").sum()),
                     "reticencias": int((valores == "...").sum())}
    return d


def ler_sidra(pasta, nome):
    """Resposta do SIDRA: `-` é zero (1) e `...` é ausente (2)."""
    d = ler_bronze(pasta, nome)
    chave = [c for c in d if c.startswith("D") and c.endswith("C")]
    exigir(not d.duplicated(chave).any(), f"chave duplicada em {nome}")  # (3)
    d["valor"] = pd.to_numeric(d.V.replace("-", "0").replace("...", None), errors="raise")
    return d


def com_linhagem(tabela, bronze):
    """Leva origem e data de extração da bronze para a silver."""
    data = pd.to_datetime(bronze.data_extracao.iloc[0], format="%Y-%m-%d %H:%M:%S")
    return tabela.assign(origem_dados=bronze.origem_dados.iloc[0], data_extracao=data)


def sem_acento(texto):
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode().lower()


# ---------- uma função por tabela ----------

def municipios(pasta):
    d = ler_sidra(pasta, "ibge_area_4714")
    nomes = d.D1N.str.replace(r" (- PA|\(PA\))$", "", regex=True)
    t = pd.DataFrame({"cod_ibge": d.D1C, "municipio": nomes, "area_km2": d.valor})
    exigir(len(t) == 144 and t.cod_ibge.str.fullmatch(r"15\d{5}").all(), "esperados 144 municípios do PA")
    t["municipio_busca"] = nomes.map(sem_acento)  # o nome oficial é mantido
    return com_linhagem(t, d)


def producao_de(pasta, fonte, nome, variaveis):
    """Uma pesquisa (PAM ou PEVS) com uma coluna por variável."""
    d = ler_sidra(pasta, nome)
    d = d[d.D2C.isin(list(variaveis))]  # (11) descarta percentuais e rendimento
    exigir(d.groupby("D2C").MN.nunique().eq(1).all(), f"unidade varia em {fonte}")  # (5)
    longo = pd.DataFrame({"cod_ibge": d.D1C, "ano": d.D3C.astype(int), "fonte": fonte,
                          "produto": d.D4C.map(PRODUTOS), "variavel": d.D2C.map(variaveis),
                          "valor": d.valor})
    exigir(longo.produto.notna().all(), f"produto desconhecido em {fonte}")
    largo = longo.pivot(index=CHAVES["producao"], columns="variavel", values="valor").reset_index()
    return com_linhagem(largo.rename_axis(columns=None), d)


def preco_atipico(t):
    """(10) Preço por tonelada 5 vezes acima ou abaixo da mediana do produto no ano."""
    preco = (t.valor_mil_reais / t.quantidade_t).where((t.quantidade_t > 0) & (t.valor_mil_reais > 0))
    mediana = preco.groupby([t.fonte, t.produto, t.ano]).transform("median")
    return (preco > 5 * mediana) | (preco < mediana / 5)


def producao(pasta):
    pam = {"8331": "area_plantada_ha", "216": "area_colhida_ha",
           "214": "quantidade_t", "215": "valor_mil_reais"}
    pevs = {"144": "quantidade_t", "145": "valor_mil_reais"}
    t = pd.concat([producao_de(pasta, "PAM", "ibge_pam_5457", pam),
                   producao_de(pasta, "PEVS", "ibge_pevs_289", pevs)], ignore_index=True)
    t["indisponivel"] = t.valor_mil_reais.isna()
    t["preco_atipico"] = preco_atipico(t)
    return t[[*CHAVES["producao"], *pam.values(), "indisponivel", "preco_atipico", *LINHAGEM]]


def pib(pasta):
    d = ler_sidra(pasta, "ibge_pib_5938")
    t = pd.DataFrame({"cod_ibge": d.D1C, "ano": d.D3C.astype(int), "pib_mil_reais": d.valor})
    exigir((t.pib_mil_reais > 0).all(), "PIB ausente ou não positivo")
    return com_linhagem(t, d)


def populacao_de(pasta, nome, origem):
    d = ler_sidra(pasta, nome)
    t = pd.DataFrame({"cod_ibge": d.D1C, "ano": d.D3C.astype(int),
                      "populacao": d.valor.astype("int64"), "origem": origem})
    return com_linhagem(t, d)


def populacao(pasta):
    t = pd.concat([populacao_de(pasta, "ibge_populacao_6579", "estimativa"),
                   populacao_de(pasta, "ibge_censo_4709", "censo")], ignore_index=True)
    exigir((t.populacao > 0).all(), "população inválida")
    return t


def codigos_prodes(locais):
    """Códigos usados pelo PRODES: municípios do PA (7), o grupo deles e o estado."""
    mun = locais[(locais.grupo == "mun") & locais.codibge.notna()]
    ibge = mun.codibge.astype("int64").astype(str)
    ids = {gid: cod for gid, cod in zip(mun.gid, ibge) if cod.startswith("15")}
    uf = locais[locais.grupo == "uf"]
    para = (uf.grupo_gid.iloc[0], uf.gid[uf.loiname == "Pará"].iloc[0])
    return ids, mun.grupo_gid.iloc[0], para


def desmatamento(pasta, cods):
    d = ler_bronze(pasta, "inpe_prodes_amazonia_legal")
    ids, grupo_mun, (grupo_uf, id_pa) = codigos_prodes(ler_bronze(pasta, "inpe_prodes_nomes_locais"))
    exigir(len(ids) == 144 and set(ids.values()) == cods, "códigos do PRODES diferem do IBGE")  # (4)

    # o ano do PRODES vai de agosto do ano anterior a julho
    areas = d.groupby(["fim_year", "loi", "loiname"], as_index=False).area.sum()
    mun = areas[(areas.loi == grupo_mun) & areas.loiname.isin(list(ids))]
    t = pd.DataFrame({"cod_ibge": mun.loiname.map(ids), "ano": mun.fim_year, "desmatamento_km2": mun.area})
    exigir(not t.duplicated(["cod_ibge", "ano"]).any(), "município-ano repetido no PRODES")

    # (6) só vale preencher zero se a soma dos municípios fechar com o total do estado
    estado = areas[(areas.loi == grupo_uf) & (areas.loiname == id_pa)].set_index("fim_year").area
    diferenca = (t.groupby("ano").desmatamento_km2.sum().reindex(estado.index) - estado).abs()
    exigir((diferenca <= 0.01 * estado).all(), "soma municipal não fecha com o PA")

    anos = sorted(a for a in estado.index if a >= 2008)  # (12) 2007 é acumulado
    grade = pd.MultiIndex.from_product([sorted(cods), anos], names=["cod_ibge", "ano"])
    t = t.set_index(["cod_ibge", "ano"]).reindex(grade).reset_index()
    t["preenchido_zero"] = t.desmatamento_km2.isna()
    t["desmatamento_km2"] = t.desmatamento_km2.fillna(0.0)
    return com_linhagem(t, d)


def consumo_acai(pasta):
    d = ler_sidra(pasta, "ibge_pof_2393")
    d = d[d.NC == "3"]  # só unidades da federação
    t = pd.DataFrame({"cod_uf": d.D1C, "uf": d.D1N, "ano_pof": d.D3C.astype(int),
                      "acai_kg_per_capita": d.valor})
    exigir(t.groupby("ano_pof").cod_uf.nunique().eq(27).all(), "esperadas 27 UFs por edição")
    return com_linhagem(t, d)


# ---------- validação e relatório ----------

def conferir(nome, t, cods):
    """Regras comuns a todas as tabelas; devolve a tabela tipada e ordenada."""
    chave = CHAVES[nome]
    exigir(not t.duplicated(chave).any(), f"chave duplicada em {nome}")
    exigir(all(c == c.lower() and " " not in c for c in t.columns), f"coluna fora de snake_case em {nome}")
    exigir(not (t.select_dtypes("number") < 0).any().any(), f"valor negativo em {nome}")
    if "cod_ibge" in t:
        exigir(set(t.cod_ibge) <= cods, f"município desconhecido em {nome}")  # (4)

    tipos = {c: "string" for c in t.select_dtypes(exclude=["number", "bool", "datetime"])}
    for ano in {"ano", "ano_pof"} & set(t.columns):  # (15)
        exigir(t[ano].between(2000, datetime.now().year).all(), f"ano impossível em {nome}")
        t["no_recorte"] = t[ano].between(*RECORTE)
        tipos[ano] = "int64"
    return t.astype(tipos).sort_values(chave).reset_index(drop=True)


def conferir_areas(t):
    """(9) Área plantada e desmatamento não podem superar a área do município."""
    area = t["municipios"].set_index("cod_ibge").area_km2
    plantada = t["producao"].groupby(["cod_ibge", "ano"]).area_plantada_ha.sum() / 100  # ha -> km²
    limite = area.reindex(plantada.index.get_level_values("cod_ibge"))
    exigir((plantada.values <= limite.values).all(), "área plantada maior que o município")
    d = t["desmatamento"]
    exigir(d.desmatamento_km2.between(0, d.cod_ibge.map(area)).all(), "desmatamento fora da área")


def relatar(nome, t):
    total = {k: sum(LEITURA[f][k] for f in FONTES[nome]) for k in LEITURA[FONTES[nome][0]]}
    nulos = t.isna().sum()
    print(f"\n{nome}: {total['linhas']} linhas na bronze -> {len(t)} na silver")
    print(f"  unicidade: {total['repetidas']} linhas repetidas removidas; chave sem duplicatas")
    print(f"  textos: {total['espacos']} com espaços aparados; {total['vazios']} vazios convertidos em nulo")
    if total["traco"] or total["reticencias"]:
        print(f"  símbolos na bronze: {total['traco']} '-' viram 0; {total['reticencias']} '...' viram nulo")
    print(f"  nulos restantes: {nulos[nulos > 0].to_dict() or 'nenhum'}")
    for coluna in ("indisponivel", "preco_atipico", "preenchido_zero"):
        if coluna in t:
            print(f"  sinalizados {coluna}: {int(t[coluna].sum())}")
    if "no_recorte" in t:
        print(f"  fora do recorte {RECORTE[0]}-{RECORTE[1]} (mantidos e marcados): {int((~t.no_recorte).sum())}")


def main():
    pasta = coleta_integra()
    mun = municipios(pasta)
    cods = set(mun.cod_ibge)
    brutas = {
        "municipios": mun,
        "producao": producao(pasta),
        "pib": pib(pasta),
        "populacao": populacao(pasta),
        "desmatamento": desmatamento(pasta, cods),
        "consumo_acai": consumo_acai(pasta),
    }
    tabelas = {nome: conferir(nome, t, cods) for nome, t in brutas.items()}
    conferir_areas(tabelas)
    salvar(tabelas, SILVER)

    print(f"bronze usada: {pasta.name}")
    for nome, t in tabelas.items():
        print(f"ok  {nome:<13} {len(t):>6} linhas x {t.shape[1]} colunas")
    print("\n=== RELATÓRIO DE QUALIDADE (bronze -> silver) ===")
    for nome, t in tabelas.items():
        relatar(nome, t)


if __name__ == "__main__":
    main()
