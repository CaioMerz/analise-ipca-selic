# Analise IPCA x Selic (2015-2024)
![Python](https://img.shields.io/badge/Python-3.11-blue)
![SQLite](https://img.shields.io/badge/SQLite-3-lightgrey)
![Status](https://img.shields.io/badge/status-concluído-brightgreen)

Projeto de portfólio em Python com foco em analise economica de dados brasileiros para vagas em mercado financeiro, dados financeiros, controladoria, financeiro corporativo e funcoes analiticas.

## Visao geral

Este projeto constroi um pipeline de dados de ponta a ponta:

1. Coleta dados reais do Banco Central do Brasil (API SGS).
2. Armazena as series em banco SQLite.
3. Organiza consultas SQL em arquivo dedicado.
4. Executa analise em Python com pandas.
5. Gera visualizacoes com matplotlib.

O objetivo e demonstrar capacidade tecnica aplicada a um contexto de negocio real: transformar dados macroeconomicos em informacao util para analise.

## Objetivo do projeto

- Integrar API publica, banco relacional e analise estatistica em um fluxo unico.
- Organizar o projeto com estrutura limpa, legivel e facil de evoluir.
- Mostrar boas praticas para portfólio tecnico: modularizacao, SQL separado, reproducibilidade e outputs visuais.

## Tecnologias utilizadas

- Python
- requests
- pandas
- sqlite3
- SQL
- matplotlib

## Pipeline de dados

### 1) Coleta (API SGS - Banco Central)

Script: `src/coletar_dados.py`

- Serie `433`: IPCA
- Serie `4390`: Selic acumulada no mes
- Periodo: `01/01/2015` a `31/12/2024`

### 2) Tratamento e padronizacao

- Conversao da coluna `data` para datetime
- Conversao da coluna `valor` para float
- Ordenacao por data

### 3) Armazenamento em banco SQLite

Banco: `dados/dados_economicos.db`

Tabelas:
- `ipca` (`data`, `valor`)
- `selic` (`data`, `valor`)

### 4) Consulta SQL

Arquivo: `sql/consultas.sql`

- Consulta simples da tabela `ipca`
- Consulta simples da tabela `selic`
- Consulta principal com `JOIN` por `data`

### 5) Analise e visualizacao

Script: `src/analise_ipca_selic.py`

- Le a consulta principal do arquivo SQL
- Executa com `pandas.read_sql_query()`
- Calcula correlacao entre IPCA e Selic
- Gera 2 graficos em `graficos/`

## Estrutura do repositorio

```text
analise-ipca-selic/
|-- dados/
|   `-- dados_economicos.db
|-- graficos/
|   |-- ipca_vs_selic.png
|   `-- correlacao_ipca_selic.png
|-- sql/
|   `-- consultas.sql
|-- src/
|   |-- coletar_dados.py
|   `-- analise_ipca_selic.py
|-- README.md
`-- requirements.txt
```

## Consultas e analise

A consulta principal usada na analise junta as duas series pela coluna `data`:

```sql
SELECT
    i.data,
    i.valor AS ipca,
    s.valor AS selic
FROM ipca i
INNER JOIN selic s
    ON i.data = s.data
ORDER BY i.data;
```

Esse formato separa responsabilidades:
- SQL fica no arquivo de consultas.
- Python fica responsavel por carregar, analisar e visualizar.

## Principais resultados

- Periodo analisado: **2015 a 2024**
- Total de registros no `JOIN`: **120**
- Correlação de Pearson contemporânea (mesmo mês): **-0.0077** — efeito negligenciável, consistente com a teoria econômica: a política monetária opera com defasagem de 6 a 18 meses sobre a inflação. Análise com lags de 1, 3, 6 e 12 meses adicionada como próximo passo e já implementada no script.

Graficos gerados:

1. Serie temporal: `graficos/ipca_vs_selic.png`
2. Scatter plot de correlacao: `graficos/correlacao_ipca_selic.png`

### Preview dos graficos

![IPCA vs Selic no tempo](graficos/ipca_vs_selic.png)
![Correlacao IPCA e Selic](graficos/correlacao_ipca_selic.png)

## Interpretação econômica

### Correlação contemporânea

A correlação de Pearson no mesmo mês ficou em -0.0077 — efeito negligenciável. A política monetária opera com defasagem, o que explica os resultados por lag:

| Defasagem | Correlação |
|-----------|------------|
| 0 meses   | -0.0077    |
| 1 mês     |  0.0444    |
| 3 meses   |  0.1683    |
| 6 meses   |  0.3021    |
| 12 meses  |  0.4431    |

A correlação cresce monotonicamente com o lag — evidência empírica de que a Selic de hoje reflete a inflação dos meses anteriores, não do mês corrente.

### Pandemia (2020–2021)

Em 2020, com a economia paralisada, o IPCA chegou a ficar negativo (deflação). O BCB respondeu cortando a Selic para o menor nível histórico (~2% a.a.). Com a reabertura em 2021, a inflação disparou — dólar alto, escassez de insumos e crise hídrica pressionando energia. O BCB iniciou o ciclo de alta da Selic com defasagem, visível no gráfico e capturado pela correlação no lag de 12 meses.

### Desoneração fiscal (2022)

A queda abrupta do IPCA em meados de 2022 não reflete melhora estrutural da inflação — foi resultado da redução do ICMS sobre combustíveis, energia e telecomunicações. A reversão parcial em 2023 explica a recuperação imediata do índice.

## Como executar

### 1) Preparar ambiente

```bash
python -m venv .venv
```

Ativar ambiente virtual:

Windows (PowerShell):

```bash
.\.venv\Scripts\Activate.ps1
```

Linux/Mac:

```bash
source .venv/bin/activate
```

### 2) Instalar dependencias

```bash
pip install -r requirements.txt
```

Se o `requirements.txt` ainda nao estiver preenchido, instale manualmente:

```bash
pip install pandas requests matplotlib
```

### 3) Coletar e salvar dados

```bash
python src/coletar_dados.py
```

### 4) Rodar analise e gerar graficos

```bash
python src/analise_ipca_selic.py
```

## Possiveis proximos passos

- Incluir analise com defasagens (1, 3, 6 e 12 meses).
- Testar correlacoes por subperiodos (pre e pos choques macroeconomicos).
- Adicionar regressao simples e multivariada.
- Integrar novas series do BCB (ex.: IBC-Br, cambio, desemprego).
- Criar dashboard interativo (Streamlit ou Power BI).
- Automatizar atualizacao periodica do banco.

---

Projeto desenvolvido para fins de estudo e demonstracao tecnica em processos seletivos.
