# Documento de pesquisa

## Tema
Bioeconomia e produção agroextrativista (Pará).

## Pergunta de pesquisa
> Como o consumo e a produção agroextrativista no Pará, em especial de açaí, cacau e castanha, se relacionam com a conservação da floresta e com a riqueza dos municípios produtores, entre 2015 e 2024?

Pergunta única do projeto. Mudou junto com a H2 (saíram o regime hídrico e a pesca) e com a H3.

Recorte espacial: Pará (municípios; outros estados como comparação em H1). Recorte temporal: 2015 a 2024. A H1 usa a POF 2017–2018.

## Hipóteses: versão inicial (texto original, não editar)

- **H1:** O Pará é o maior consumidor de açaí? O preço comercializado no estado é maior em comparação com os outros?
- **H2:** A produção de açaí e a pesca variam com o regime de chuvas e dos rios, e anos de seca ou cheia extrema reduzem a produção.
- **H3:** A maior parte do valor das cadeias de açaí, cacau e castanha é capturada fora do território produtor, e o produto sai com pouco beneficiamento.

## Hipóteses: versão revisada

- **H1:** O Pará tem o maior consumo de açaí por habitante entre os estados.
- **H2:** Os municípios do Pará onde a área plantada de açaí e cacau mais cresceu desmataram menos que os demais.
- **H3:** Os municípios paraenses onde açaí, cacau e castanha pesam mais na economia têm PIB por habitante menor que os demais.


## Quadro de hipóteses

Os limiares são propostas, fixadas antes de explorar os dados. As fontes ainda precisam ter a disponibilidade verificada.

| Hipótese | Variáveis envolvidas | Dataset(s) | O que a sustentaria | O que a refutaria |
| :---- | :---- | :---- | :---- | :---- |
| H1 | UF; aquisição domiciliar de açaí por habitante (kg/ano) | IBGE POF (tabela 2393) | Pará em 1º lugar na POF 2017–2018 | Outro estado em 1º lugar |
| H2 | Município; crescimento da área de açaí e cacau (ha, 2015 a 2024) em % da área do município; desmatamento somado de 2016 a 2024 em % da área do município | IBGE PAM; INPE PRODES | Os 25% de municípios com maior crescimento têm mediana de desmatamento menor que a dos demais | A mediana é igual ou maior |
| H3 | Município; ano; peso das cadeias = valor da produção de açaí, cacau e castanha ÷ PIB; PIB por habitante | IBGE PAM, PEVS e PIB dos Municípios | Os 25% de municípios com maior peso têm mediana de PIB por habitante menor que a dos demais na maioria dos anos | A mediana é igual ou maior na metade dos anos ou mais |

### Limitações
- **H1:** a POF mede o que as famílias adquirem para o domicílio, não todo o consumo, e é uma amostra. Há uma só edição no período.
- **H2:** mostra associação, não causa: pecuária, áreas protegidas e floresta já perdida influenciam. Não inclui açaí extrativo nem castanha. O ano do PRODES vai de agosto a julho e o da PAM é o ano civil. O PRODES Amazônia cobre o bioma, o que precisa ser conferido para os municípios do Pará.
- **H3:** mostra associação, não causa. Valor da produção não é o mesmo que valor adicionado ao PIB. O PIB por habitante não mede a renda das famílias. Municípios mineradores têm PIB muito alto: comparar também sem eles. A segunda fonte do projeto é o INPE (H2).

## Revisões das hipóteses

| Hipótese | O que mudou | Por quê |
| :---- | :---- | :---- |
| H1 | De duas perguntas para uma afirmação; preço definido como o pago pelo consumidor | Precisa poder ser refutada |
| H2 | "Extrema" passou a ter medida; "variam com o regime" saiu como afirmação separada | Tornar testável |
| H3 | 1ª revisão: "valor capturado fora" virou beneficiamento e diferença de preço | A captura de valor não é observável diretamente nas fontes previstas |
| H3 | 2ª revisão: virou comparação de PIB por habitante entre municípios | Escolha de quem responde pela H3: mantém a ideia de que o valor não fica no território e pode ser refutada |
| H2 | 2ª revisão: de clima e produção para área de açaí e cacau e desmatamento | A equipe não conseguiu os dados na ANA |
| H1 | 2ª revisão: preço ao consumidor virou preço ao produtor | A tabela da POF consultada traz apenas quantidade, e o cálculo pelos microdados ficou fora do alcance da equipe. Feita depois de uma prévia dos dados de consumo (preço ainda não consultado); a parte de consumo não mudou |
| H1 | 3ª revisão: o preço saiu; ficou só o consumo | Decisão da equipe. Feita depois de uma prévia dos dados de consumo; a afirmação sobre consumo não mudou |

## Datasets
Para cada um: fonte e órgão, link, data de acesso, licença, período, granularidade, linhas e colunas, limitações.

### Escolha das fontes (metadados do IBGE consultados em 03/12/2026)

| Dataset | Conteúdo | Hipóteses | Período publicado | Chave |
| :---- | :---- | :---- | :---- | :---- |
| 1. IBGE (SIDRA) | PAM 5457; PEVS 289; PIB 5938; população 6579 e 4709; POF 2393 | H1, H2, H3 | PAM e PEVS até 2025; PIB até 2023 | município (código IBGE), ano; POF: UF |
| 2. INPE PRODES (TerraBrasilis) | Desmatamento anual por município | H2 | a verificar | município, ano |

Pendências: a H3 vai de 2015 a 2023 (limite do PIB) e falta a população de 2023. Falta verificar o download do PRODES.

Atualização (gold, 03/12/2026): a H3 foi calculada de 2015 a 2022, sem estimar a população de 2023; Santa Cruz do Arari ficou fora da H2 (decisões 16 e 17 do registro).

Data de acesso aos dados: 03/12/2026 (primeira coleta da bronze, `data/bronze/2026-12-03_220019`). Endereços exatos no `manifesto.csv`. Área territorial: tabela 4714. Licença e termos de uso: a documentar.

### Ficha dos arquivos coletados (coleta de 03/12/2026)

Linhas e colunas da bronze tabular, sem contar as duas colunas de linhagem.

| Arquivo | Período coletado | Granularidade | Linhas | Colunas |
| :---- | :---- | :---- | ----: | ----: |
| ibge_area_4714 | 2022 | município e ano | 144 | 11 |
| ibge_censo_4709 | 2022 | município e ano | 144 | 11 |
| ibge_pam_5457 | 2015–2024 | município e ano | 22880 | 13 |
| ibge_pevs_289 | 2015–2024 | município e ano | 8640 | 13 |
| ibge_pib_5938 | 2015–2023 | município e ano | 1296 | 11 |
| ibge_pof_2393 | 2002–2018 | Brasil e UF, por edição | 84 | 13 |
| ibge_populacao_6579 | 2015–2024 | município e ano | 1152 | 11 |
| inpe_prodes_amazonia_legal | 2007–2026 | recorte territorial (várias categorias) e ano | 17633 | 10 |
| inpe_prodes_nomes_locais | cadastro | local (cadastro) | 1558 | 5 |

- **IBGE (Instituto Brasileiro de Geografia e Estatística)**, SIDRA: https://sidra.ibge.gov.br. Licença e termos de uso: **pendente de verificação** (a página não pôde ser lida por acesso automatizado).
- **INPE**, PRODES via TerraBrasilis: https://terrabrasilis.dpi.inpe.br. Licença CC BY-SA 4.0, conforme https://terrabrasilis.dpi.inpe.br/citacoes-e-licenca-de-uso/ (consultada em 03/12/2026).
- Endereço exato de cada arquivo: `manifesto.csv` da coleta.
- O arquivo do PRODES usado é o da Amazônia Legal. O ano do PRODES vai de agosto a julho.
- Chave comum entre IBGE e INPE: código IBGE do município e ano.


## Justificativa do tema (rascunho para revisão da equipe)

A bioeconomia aparece no debate sobre a Amazônia como alternativa que busca aliar conservação e geração de riqueza, aproveitando os ativos biológicos da floresta (Nobre et al., 2016). No Pará, o tema tem peso econômico: um estudo estimou que, em 2019, os produtos da sociobiodiversidade geraram R$ 4,24 bilhões de renda local no estado, valor próximo dos R$ 4,25 bilhões atribuídos à pecuária (TNC, 2022).

Essa relação não é automática. A intensificação do manejo de açaí nas florestas de várzea do estuário amazônico tem sido associada a mudanças na composição florística e perda de biodiversidade (Carvalho; Alves; Carneiro, 2021). Por isso interessa examinar, com dados públicos por município, como a produção de açaí, cacau e castanha se relaciona com o desmatamento e com a riqueza dos municípios, e como o consumo de açaí no Pará se compara ao dos outros estados.

## Os dados escolhidos (rascunho para revisão da equipe)

**Por que servem e o que não conseguem mostrar.** A POF compara a aquisição domiciliar de açaí entre estados (H1). A PAM e a PEVS trazem área, quantidade e valor da produção por município; o PIB e a população permitem medir a riqueza (H2 e H3). O PRODES mede o desmatamento anual por município (H2). Eles não mostram causa, consumo fora do domicílio, renda das famílias, onde o valor da cadeia é capturado nem degradação ou perda de biodiversidade dentro de áreas que continuam com floresta. Este último limite é relevante porque a intensificação do açaí pode empobrecer a floresta sem aparecer como desmatamento.

**Onde se encontram.** IBGE e INPE se ligam pelo código IBGE do município e pelo ano.

**Granularidade e período.** PAM e PEVS cobrem 2015–2024 por município. O PIB vai até 2023 e não há população estimada de 2023, por isso a H3 usa 2015–2022. O ano do PRODES vai de agosto a julho, e o da PAM é o ano civil, uma diferença aceita na H2, que soma vários anos. A POF é por estado e por edição, não por município, e por isso a H1 não se junta às outras tabelas.

## Referências

Consultadas em 03/12/2026.

**Texto ou resumo lido**
- CARVALHO, R. C.; ALVES, L. F. N.; CARNEIRO, R. V. Forest restoration in the floodplains of the Amazon estuary subjected to intensive açaí management. *Ambiente & Sociedade*, v. 24, 2021. https://doi.org/10.1590/1809-4422asoc20180269r3vu2021L2AO
- COSTA, F. A. et al. *Bioeconomia da sociobiodiversidade no estado do Pará*: sumário executivo. Brasília: TNC Brasil; BID; Natura, 2021. https://origin-www.nature.org/content/dam/tnc/nature/en/documents/brasil/sumario_executivo_bioeconomia.pdf
- THE NATURE CONSERVANCY (TNC). *Bioeconomia da sociobiodiversidade no Estado do Pará*: resultados e recomendações para políticas públicas. 2022. https://www.tnc.org.br/content/dam/tnc/nature/en/documents/brasil/tnc-policy-bioeconomia_ptbr.pdf
- NOBRE, C. A. et al. Land-use and climate change risks in the Amazon and the need of a novel sustainable development paradigm. *PNAS*, v. 113, n. 39, p. 10759-10768, 2016. https://doi.org/10.1073/pnas.1605516113 (lido o resumo)
- QUARESMA, A. P.; EULER, A. M. C. et al. Açaí, mais que um fruto, símbolo da cultura alimentar e bioeconomia da Amazônia. In: *Vozes da Amazônia*. 2023. https://www.infoteca.cnptia.embrapa.br/infoteca/bitstream/doc/1155560/1/CPAF-AP-2023-Acai-mais-que-um-fruto-simbolo-da-cultura-alimentar-e-bioeconomia.pdf (lidas as primeiras páginas e trechos; conferir a lista de autores)

**Só os dados bibliográficos conferidos (ler antes de citar o conteúdo)**
- FREITAS, M. A. B. et al. Intensification of açaí palm management largely impoverishes tree assemblages in the Amazon estuarine forest. *Biological Conservation*, v. 261, 109251, 2021. https://doi.org/10.1016/j.biocon.2021.109251
