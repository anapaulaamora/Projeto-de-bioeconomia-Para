"""Camada gold: tabelas das hipóteses e a tabela integrada IBGE + INPE.

Critérios em docs/pesquisa.md; regras de cálculo em docs/registro_decisoes.md (16 a 18).
"""
import pandas as pd

from comum import GOLD, SILVER, exigir, salvar

MINERADORES = ["Parauapebas", "Canaã dos Carajás", "Marabá", "Curionópolis", "Oriximiná", "Paragominas"]
ANOS_H3 = range(2015, 2023)  # (17)


def ler(nome):
    return pd.read_parquet(SILVER / f"{nome}.parquet")


def marcar_grupo(valor, corte, incluido, rotulo):
    """`rotulo` acima do corte, "demais" abaixo; nulo para quem ficou de fora."""
    grupo = pd.Series("demais", index=valor.index).mask(valor > corte, rotulo)
    return grupo.where(incluido).astype("string")


# ---------- H1 ----------

def h1_consumo():
    t = ler("consumo_acai").query("ano_pof == 2018").copy()  # POF 2017-2018
    t["posicao"] = t.acai_kg_per_capita.rank(ascending=False, method="min").astype(int)
    return t[["posicao", "cod_uf", "uf", "ano_pof", "acai_kg_per_capita"]].sort_values("posicao")


# ---------- H2 ----------

def area_plantada():
    """Açaí + cacau em 2015 e 2024; ausente se faltar qualquer um dos dois (16)."""
    p = ler("producao").query("fonte == 'PAM' and ano in [2015, 2024]")
    area = p.groupby(["cod_ibge", "ano"]).area_plantada_ha.agg(lambda s: s.sum(min_count=len(s)))
    return area.unstack().rename(columns={2015: "area_2015_ha", 2024: "area_2024_ha"})


def h2_area_desmatamento():
    t = ler("municipios").set_index("cod_ibge")[["municipio", "area_km2"]].join(area_plantada())
    d = ler("desmatamento").query("2016 <= ano <= 2024")
    t["desmatamento_2016_2024_km2"] = d.groupby("cod_ibge").desmatamento_km2.sum()
    t["incluido"] = t.area_2015_ha.notna() & t.area_2024_ha.notna()
    t["crescimento_pct_area"] = (t.area_2024_ha - t.area_2015_ha) / (t.area_km2 * 100) * 100  # km² -> ha
    t["desmatamento_pct_area"] = t.desmatamento_2016_2024_km2 / t.area_km2 * 100
    corte = t.crescimento_pct_area[t.incluido].quantile(0.75)
    t["grupo"] = marcar_grupo(t.crescimento_pct_area, corte, t.incluido, "maior_crescimento")
    return t.reset_index()


# ---------- valor das cadeias (usado na H3 e na tabela integrada) ----------

def valor_cadeias():
    """Valor das três cadeias; ausente se faltar um dos quatro componentes."""
    # açaí e cacau (PAM), açaí e castanha (PEVS)
    v = ler("producao").groupby(["cod_ibge", "ano"]).valor_mil_reais.agg(["sum", "count"])
    return v["sum"].where(v["count"] == 4).rename("valor_cadeias_mil_reais")


# ---------- tabela integrada IBGE + INPE (19) ----------

def municipio_ano():
    chave = ["cod_ibge", "ano"]
    d = ler("desmatamento").query("2015 <= ano <= 2024")[[*chave, "desmatamento_km2"]]
    t = ler("municipios")[["cod_ibge", "municipio", "area_km2"]].merge(d, on="cod_ibge", validate="1:m")
    plantada = ler("producao").query("fonte == 'PAM'").groupby(chave).area_plantada_ha
    t = t.join(plantada.agg(lambda s: s.sum(min_count=len(s))).rename("area_plantada_acai_cacau_ha"), on=chave)
    t = t.join(valor_cadeias(), on=chave)
    t = t.merge(ler("pib")[[*chave, "pib_mil_reais"]], on=chave, how="left", validate="1:1")
    t = t.merge(ler("populacao")[[*chave, "populacao"]], on=chave, how="left", validate="1:1")
    t["populacao"] = t.populacao.astype("Int64")
    t["pib_mil_reais"] = t.pib_mil_reais.astype("Int64")
    t["peso_cadeias_pct"] = (t.valor_cadeias_mil_reais / t.pib_mil_reais * 100).astype("float64")
    t["pib_per_capita_reais"] = (t.pib_mil_reais * 1000 / t.populacao).astype("float64")
    t["desmatamento_pct_area"] = t.desmatamento_km2 / t.area_km2 * 100
    return t.sort_values(chave).reset_index(drop=True)


# ---------- H3 ----------

def agrupar_h3(t):
    """Marca os 25% de maior peso em cada ano."""
    corte = t[t.incluido].groupby("ano").peso_cadeias_pct.quantile(0.75)
    return t.assign(grupo=marcar_grupo(t.peso_cadeias_pct, t.ano.map(corte), t.incluido, "maior_peso"))


def h3_peso_pib():
    chave = ["cod_ibge", "ano"]
    t = ler("pib")[[*chave, "pib_mil_reais"]]
    t = t[t.ano.isin(ANOS_H3)]
    t = t.merge(ler("populacao")[[*chave, "populacao"]], on=chave, validate="1:1").join(valor_cadeias(), on=chave)
    t["incluido"] = t.valor_cadeias_mil_reais.notna()
    t["peso_cadeias_pct"] = t.valor_cadeias_mil_reais / t.pib_mil_reais * 100
    t["pib_per_capita_reais"] = t.pib_mil_reais * 1000 / t.populacao
    t = agrupar_h3(t)
    t = t.merge(ler("municipios")[["cod_ibge", "municipio"]], on="cod_ibge", validate="m:1")
    t["minerador"] = t.municipio.isin(MINERADORES)
    return t


def comparar_h3(t, cenario):
    """Mediana do PIB por habitante por ano e grupo."""
    r = t[t.incluido].groupby(["ano", "grupo"]).pib_per_capita_reais.median().unstack()
    r["sustenta"] = r.maior_peso < r.demais
    return r.reset_index().assign(cenario=cenario)


def h3_resumo(h3):
    # sem os mineradores, o corte dos grupos é recalculado
    sem_mineradores = agrupar_h3(h3[~h3.minerador])
    return pd.concat([comparar_h3(h3, "todos"),
                      comparar_h3(sem_mineradores, "sem_mineradores")], ignore_index=True)


# ---------- saída ----------

def veredito(sustentada):
    return "-> sustentada" if sustentada else "-> refutada"


def mostrar_h1(h1):
    print("H1: 5 primeiras UFs (kg por habitante/ano)")
    print(h1.head()[["posicao", "uf", "acai_kg_per_capita"]].to_string(index=False))
    print(veredito(h1.uf.iloc[0] == "Pará"))


def mostrar_h2(h2):
    g = h2[h2.incluido].groupby("grupo").desmatamento_pct_area.agg(["count", "median"])
    print("\nH2: mediana do desmatamento 2016-2024 (% da área)")
    print(g.round(3).to_string())
    print(veredito(g.loc["maior_crescimento", "median"] < g.loc["demais", "median"]))
    print("excluídos:", ", ".join(h2.municipio[~h2.incluido]))


def mostrar_h3(h3, resumo):
    print("\nH3: mediana do PIB por habitante (R$ correntes)")
    for cenario, r in resumo.groupby("cenario", sort=False):
        print(f"[{cenario}]")
        print(r.drop(columns="cenario").round(0).to_string(index=False))
        n = int(r.sustenta.sum())
        print(f"{veredito(n > len(r) / 2)} ({n} de {len(r)} anos)")
    print("\nmunicípios incluídos por ano:", h3[h3.incluido].groupby("ano").size().to_dict())


def main():
    h1, h2, h3 = h1_consumo(), h2_area_desmatamento(), h3_peso_pib()
    exigir(len(h1) == 27 and len(h2) == 144, "esperados 27 UFs e 144 municípios")
    exigir(len(h3) == 144 * len(ANOS_H3) and h3.cod_ibge.nunique() == 144, "H3 incompleta")
    exigir(set(h3.municipio[h3.minerador]) == set(MINERADORES), "nome de minerador não encontrado")
    integrada = municipio_ano()
    exigir(len(integrada) == 1440 and not integrada.duplicated(["cod_ibge", "ano"]).any(), "tabela integrada")
    resumo = h3_resumo(h3)
    salvar({"municipio_ano": integrada, "h1_consumo_uf": h1, "h2_municipios": h2,
            "h3_municipio_ano": h3, "h3_resumo_anual": resumo}, GOLD)
    mostrar_h1(h1)
    mostrar_h2(h2)
    mostrar_h3(h3, resumo)


if __name__ == "__main__":
    main()
