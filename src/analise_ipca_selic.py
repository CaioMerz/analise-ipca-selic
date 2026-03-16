"""
Analise conjunta entre IPCA e Selic usando dados salvos em SQLite.

Este script:
1) Le a consulta principal no arquivo sql/consultas.sql.
2) Executa a consulta no banco dados/dados_economicos.db.
3) Calcula a correlacao entre IPCA e Selic.
4) Gera e salva dois graficos em graficos/.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def carregar_consulta_sql(caminho_sql: Path, nome_query: str = "join_principal") -> str:
    """
    Carrega uma consulta nomeada a partir de um marcador no arquivo SQL.

    Exemplo de marcador esperado:
    -- query: join_principal
    """
    conteudo = caminho_sql.read_text(encoding="utf-8")
    marcador = f"-- query: {nome_query}"
    inicio_marcador = conteudo.find(marcador)

    # Garante que o marcador da consulta existe no arquivo SQL.
    if inicio_marcador == -1:
        raise ValueError(
            f"Marcador '{marcador}' nao encontrado no arquivo: {caminho_sql}"
        )

    # Localiza o SELECT apos o marcador e extrai ate o proximo ';'.
    inicio_sql = conteudo.find("SELECT", inicio_marcador)
    if inicio_sql == -1:
        raise ValueError(
            f"Nenhum SELECT encontrado apos o marcador '{marcador}' em {caminho_sql}"
        )

    fim_sql = conteudo.find(";", inicio_sql)
    if fim_sql == -1:
        raise ValueError(
            f"Nenhum ';' de termino encontrado para a query '{nome_query}' em {caminho_sql}"
        )

    consulta = conteudo[inicio_sql : fim_sql + 1].strip()
    return consulta


def carregar_dados(caminho_banco: Path, caminho_sql: Path) -> pd.DataFrame:
    """
    Executa a consulta principal no SQLite e retorna um DataFrame padronizado.
    """
    consulta = carregar_consulta_sql(caminho_sql, nome_query="join_principal")

    # Conecta ao banco e executa a consulta com pandas.
    with sqlite3.connect(caminho_banco) as conexao:
        df = pd.read_sql_query(consulta, conexao)

    # Padroniza a coluna de data e garante ordenacao cronologica.
    df["data"] = pd.to_datetime(df["data"])
    df = df[["data", "ipca", "selic"]].sort_values("data").reset_index(drop=True)

    return df


def calcular_correlacao(df: pd.DataFrame) -> float:
    """
    Calcula a correlacao de Pearson entre as series IPCA e Selic.
    """
    return float(df["ipca"].corr(df["selic"]))


def calcular_correlacoes_defasadas(df: pd.DataFrame, lags: list[int]) -> pd.Series:
    """
    Calcula correlacoes entre IPCA atual e Selic futura deslocada por lag.

    Lag positivo representa Selic respondendo a inflacao passada.
    Exemplo: lag 3 compara IPCA de t com Selic de t+3 meses.
    """
    correlacoes = {
        f"lag_{lag}m": df["ipca"].corr(df["selic"].shift(-lag))
        for lag in lags
    }
    return pd.Series(correlacoes)


def gerar_grafico_series(df: pd.DataFrame, caminho_saida: Path) -> None:
    """
    Gera grafico de linha temporal com IPCA e Selic ao longo do tempo.
    """
    caminho_saida.parent.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(12, 6))
    plt.plot(df["data"], df["ipca"], label="IPCA", linewidth=2)
    plt.plot(df["data"], df["selic"], label="Selic", linewidth=2)
    plt.title("IPCA vs Selic ao Longo do Tempo (2015–2024)")
    plt.xlabel("Data")
    plt.ylabel("Variação mensal (%)")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(caminho_saida, dpi=150)
    plt.close()


def gerar_grafico_correlacao(
    df: pd.DataFrame,
    caminho_saida: Path,
    correlacao: float,
) -> None:
    """
    Gera scatter plot para visualizar a relacao entre IPCA e Selic.
    """
    caminho_saida.parent.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(8, 6))
    plt.scatter(df["ipca"], df["selic"], alpha=0.7)
    plt.title(f"Relação entre IPCA e Selic — Pearson: {correlacao:.4f}")
    plt.xlabel("IPCA")
    plt.ylabel("Selic")
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(caminho_saida, dpi=150)
    plt.close()


def main() -> None:
    """
    Orquestra o pipeline completo de analise e geracao de graficos.
    """
    raiz_projeto = Path(__file__).resolve().parents[1]
    caminho_banco = raiz_projeto / "dados" / "dados_economicos.db"
    caminho_sql = raiz_projeto / "sql" / "consultas.sql"

    caminho_grafico_series = raiz_projeto / "graficos" / "ipca_vs_selic.png"
    caminho_grafico_correlacao = raiz_projeto / "graficos" / "correlacao_ipca_selic.png"

    # 1) Carrega dados do banco a partir da consulta SQL principal.
    df = carregar_dados(caminho_banco, caminho_sql)

    # 2) Calcula a correlacao entre as series economicas.
    correlacao = calcular_correlacao(df)
    correlacoes_defasadas = calcular_correlacoes_defasadas(df, lags=[1, 3, 6, 12])

    # 3) Gera e salva os dois graficos do projeto.
    gerar_grafico_series(df, caminho_grafico_series)
    gerar_grafico_correlacao(df, caminho_grafico_correlacao, correlacao=correlacao)

    # 4) Exibe resumo da execucao no terminal.
    print("Analise concluida com sucesso.")
    print(f"Registros analisados: {len(df)}")
    print(f"Correlacao (IPCA x Selic): {correlacao:.4f}")
    print("Correlacoes defasadas (IPCA atual vs Selic futura):")
    for lag_nome, valor in correlacoes_defasadas.items():
        print(f"  {lag_nome}: {valor:.4f}")
    print(f"Grafico de series: {caminho_grafico_series}")
    print(f"Grafico de correlacao: {caminho_grafico_correlacao}")


if __name__ == "__main__":
    main()
