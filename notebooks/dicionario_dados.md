# Dicionário de dados da gold

Geradas por `src/gold.py` a partir da silver. Os resultados mostram associação, não causa.

## Qual tabela atende cada hipótese

| Hipótese | Tabela | Grão | Fontes | Agregações | Indicadores | Próxima análise (não executada) |
|---|---|---|---|---|---|---|
| H1 | `h1_consumo_uf` | UF (POF 2017–2018) | IBGE | ranking entre as UFs | aquisição por habitante, posição | Obter a margem de erro da POF e ver se a diferença entre Amapá e Pará a supera |
| H2 | `h2_municipios` | município | IBGE e INPE | área de açaí + cacau em 2015 e 2024; soma do desmatamento 2016–2024 | crescimento e desmatamento em % da área; grupo pelo percentil 75 | Teste de diferença entre os grupos e modelo que controle pecuária, áreas protegidas e floresta remanescente |
| H3 | `h3_municipio_ano` | município e ano (2015–2022) | IBGE | soma do valor das três cadeias | peso no PIB, PIB por habitante, grupo anual | Modelo em painel por município e ano; identificar mineradores por fonte oficial (ANM) |
| H3 | `h3_resumo_anual` | cenário e ano | derivada da anterior | mediana por grupo | se o ano sustenta a hipótese | (mesma da linha anterior) |
| Pergunta (visão geral) | `municipio_ano` | município e ano (2015–2024) | IBGE e INPE | junção por código IBGE e ano | peso das cadeias, PIB por habitante, desmatamento em % da área | Relacionar produção, riqueza e desmatamento no mesmo painel |

## municipio_ano (município e ano, 2015–2024; integra IBGE e INPE)
| Coluna | Tipo | Descrição |
|---|---|---|
| cod_ibge, municipio, ano | texto, texto, inteiro | Chave e nome |
| area_km2 | decimal | Área territorial (2022) |
| desmatamento_km2 | decimal | PRODES; o ano vai de agosto a julho, diferente do ano civil das demais colunas |
| area_plantada_acai_cacau_ha | decimal | PAM; nulo se faltar o dado |
| valor_cadeias_mil_reais | decimal | Açaí, cacau e castanha, reais correntes; nulo se faltar um dos quatro componentes |
| pib_mil_reais | inteiro | PIB; nulo em 2024 |
| populacao | inteiro | Nulo em 2023 |
| peso_cadeias_pct | decimal | Valor das cadeias ÷ PIB, em % |
| pib_per_capita_reais | decimal | Nulo em 2023 e 2024 |
| desmatamento_pct_area | decimal | Desmatamento do ano ÷ área do município, em % |

## h1_consumo_uf (uma linha por UF, POF 2017–2018)
| Coluna | Tipo | Descrição |
|---|---|---|
| posicao | inteiro | Posição no ranking de aquisição |
| cod_uf, uf | texto | Código IBGE e nome da UF |
| ano_pof | inteiro | 2018 (edição 2017–2018) |
| acai_kg_per_capita | decimal | Aquisição domiciliar de açaí, kg por habitante por ano |

## h2_municipios (uma linha por município do Pará)
| Coluna | Tipo | Descrição |
|---|---|---|
| cod_ibge, municipio | texto | Código IBGE e nome |
| area_km2 | decimal | Área territorial (2022) |
| area_2015_ha, area_2024_ha | decimal | Área plantada de açaí + cacau (PAM) |
| desmatamento_2016_2024_km2 | decimal | Soma do PRODES (ano agosto–julho) |
| incluido | booleano | Falso quando falta área em 2015 ou 2024 |
| crescimento_pct_area | decimal | Variação da área plantada, % da área do município |
| desmatamento_pct_area | decimal | Desmatamento somado, % da área do município |
| grupo | texto | maior_crescimento (acima do percentil 75) ou demais; nulo se excluído |

## h3_municipio_ano (município e ano, 2015–2022)
| Coluna | Tipo | Descrição |
|---|---|---|
| cod_ibge, municipio, ano | texto, texto, inteiro | Chave e nome |
| pib_mil_reais | inteiro | PIB a preços correntes |
| populacao | inteiro | Estimativa; Censo em 2022 |
| incluido | booleano | Verdadeiro quando há os quatro valores de produção |
| valor_cadeias_mil_reais | decimal | Açaí (PAM e PEVS) + cacau (PAM) + castanha (PEVS) |
| peso_cadeias_pct | decimal | Valor das cadeias ÷ PIB, em % |
| pib_per_capita_reais | decimal | PIB por habitante, reais correntes |
| grupo | texto | maior_peso (acima do percentil 75 do ano) ou demais; nulo se excluído |
| minerador | booleano | Lista manual, ver decisão 18 |

## h3_resumo_anual (cenário e ano)
| Coluna | Tipo | Descrição |
|---|---|---|
| cenario | texto | todos ou sem_mineradores (grupos recalculados) |
| ano | inteiro | 2015–2022 |
| maior_peso, demais | decimal | Mediana do PIB por habitante de cada grupo |
| sustenta | booleano | Verdadeiro quando maior_peso < demais |
