# Bioeconomia e produção agroextrativista no Pará

Projeto de Ciência de Dados (tema 6): da pergunta de pesquisa até a camada gold.

**Estado atual:** camadas bronze, silver e gold prontas.

## Estrutura

| Pasta | Conteúdo |
| :---- | :---- |
| `docs/` | Documento de pesquisa e registro de decisões |
| `data/bronze/` | Dados como vieram da fonte |
| `data/silver/` | Dados limpos, tipados e com chaves harmonizadas |
| `data/gold/` | Tabelas analíticas |
| `src/` | Código das três camadas |
| `notebooks/` | Notebook da gold e dicionário de dados |

## Preparar o ambiente (Python 3.13, PowerShell, dentro desta pasta)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Camada bronze

```powershell
.\.venv\Scripts\python.exe src\bronze.py
```

Cada execução cria uma pasta em `data/bronze/` com a resposta original das fontes (IBGE SIDRA e INPE PRODES) e um `manifesto.csv` com endereço, data de coleta, tamanho e SHA-256. A coleta também grava em `tabelas/` uma cópia em Parquet, sem alterar valores, com as colunas `origem_dados` e `data_extracao`. Para recriar essas tabelas sem baixar de novo: `.\.venv\Scripts\python.exe src\bronze_tabelas.py`. As fontes podem revisar valores, então uma coleta futura pode diferir.

## Camada silver

```powershell
.\.venv\Scripts\python.exe src\silver.py
```

Lê a bronze tabular da coleta mais recente (confere os hashes dos JSON no manifesto), aplica as decisões de `docs/registro_decisoes.md` e grava seis tabelas em `data/silver/` (Parquet) e mostra no terminal o relatório de qualidade. O script para se alguma validação falhar.

## Camada gold

```powershell
.\.venv\Scripts\python.exe src\gold.py
```

Lê a silver, grava em `data/gold/` as tabelas das três hipóteses e mostra os resultados no terminal. As colunas estão em `notebooks/dicionario_dados.md`.

O notebook `notebooks/gold.ipynb` mostra as tabelas e os gráficos das três hipóteses. Gere a gold antes de executá-lo:

```powershell
.\.venv\Scripts\python.exe -m jupyter nbconvert --to notebook --execute --inplace notebooks\gold.ipynb
```

Para a apresentação, use `notebooks/apresentacao.ipynb`: pergunta, hipótese, código, tabela, gráfico e conclusão de cada hipótese.
