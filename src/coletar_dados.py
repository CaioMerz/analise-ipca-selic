"""
Pipeline de coleta e armazenamento de dados economicos do Banco Central (SGS).

Este script:
1) Consulta as series IPCA (433) e Selic acumulada no mes (4390) na API SGS.
2) Padroniza os dados em DataFrames pandas.
3) Salva os dados em um banco SQLite local para uso em analises posteriores.
"""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd
import requests


# URL base da API SGS do Banco Central do Brasil
SGS_BASE_URL = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados"

# Intervalo de datas solicitado no projeto
DATA_INICIAL = "01/01/2015"
DATA_FINAL = "31/12/2024"


def buscar_serie_bcb(codigo: int, data_inicial: str, data_final: str) -> pd.DataFrame:
    """
    Busca uma serie temporal no SGS e devolve um DataFrame padronizado.

    O DataFrame de saida contem:
    - data: datetime (ordenado em ordem crescente)
    - valor: float
    """
    # Monta a URL e os parametros de consulta (resposta em JSON)
    url = SGS_BASE_URL.format(codigo=codigo)
    params = {
        "formato": "json",
        "dataInicial": data_inicial,
        "dataFinal": data_final,
    }

    # Nome amigavel da serie para mensagens de log/aviso.
    nomes_series = {
        433: "IPCA",
        4390: "Selic acumulada no mes",
    }
    nome_serie = nomes_series.get(codigo, f"codigo {codigo}")

    # Faz a requisicao HTTP para a API do BCB com tratamento de erros de rede/HTTP.
    try:
        resposta = requests.get(url, params=params, timeout=30)
        resposta.raise_for_status()
    except requests.exceptions.RequestException as exc:
        raise SystemExit(
            f"Erro ao consultar a serie {codigo} ({nome_serie}) na API SGS/BCB: {exc}"
        ) from exc

    # Converte o JSON retornado para DataFrame
    dados = resposta.json()
    df = pd.DataFrame(dados)

    if df.empty:
        return pd.DataFrame(columns=["data", "valor"])

    # Padroniza tipos:
    # - data em datetime (formato brasileiro dia/mes/ano)
    # - valor em float (tratando virgula decimal quando existir)
    df["data"] = pd.to_datetime(df["data"], format="%d/%m/%Y")
    df["valor"] = pd.to_numeric(
        df["valor"].astype(str).str.replace(",", ".", regex=False),
        errors="coerce",
    )

    # Avisa quando algum valor nao pode ser convertido para numero.
    if df["valor"].isna().any():
        qtd_invalidos = int(df["valor"].isna().sum())
        print(
            f"Aviso: {qtd_invalidos} valor(es) nao foram convertidos para numero "
            f"na serie {nome_serie} ({codigo})."
        )

    # Ordena os registros por data e mantem apenas as colunas esperadas
    df = df[["data", "valor"]].sort_values("data").reset_index(drop=True)

    return df


def salvar_no_sqlite(df: pd.DataFrame, nome_tabela: str, caminho_banco: Path) -> None:
    """
    Salva um DataFrame em uma tabela SQLite.

    A tabela e recriada a cada execucao para garantir consistencia do periodo analisado.
    """
    # Garante que a pasta do banco exista antes de conectar
    caminho_banco.parent.mkdir(parents=True, exist_ok=True)

    # Copia o DataFrame para nao alterar o original em memoria
    df_para_salvar = df.copy()

    # Converte datetime para string ISO (YYYY-MM-DD), ideal para SQL e ordenacao
    if "data" in df_para_salvar.columns:
        df_para_salvar["data"] = df_para_salvar["data"].dt.strftime("%Y-%m-%d")

    # Conecta no SQLite e escreve a tabela
    with sqlite3.connect(caminho_banco) as conexao:
        df_para_salvar.to_sql(nome_tabela, conexao, if_exists="replace", index=False)


def main() -> None:
    """Orquestra o pipeline completo de coleta e persistencia."""
    raiz_projeto = Path(__file__).resolve().parents[1]
    caminho_banco = raiz_projeto / "dados" / "dados_economicos.db"

    # 1) Coleta as duas series economicas do BCB
    df_ipca = buscar_serie_bcb(codigo=433, data_inicial=DATA_INICIAL, data_final=DATA_FINAL)
    df_selic = buscar_serie_bcb(codigo=4390, data_inicial=DATA_INICIAL, data_final=DATA_FINAL)

    # 2) Salva cada serie em sua tabela correspondente no SQLite
    salvar_no_sqlite(df_ipca, "ipca", caminho_banco)
    salvar_no_sqlite(df_selic, "selic", caminho_banco)

    # 3) Retorno simples para acompanhamento da execucao no terminal
    print(f"Coleta concluida com sucesso. Banco atualizado em: {caminho_banco}")
    print(f"Tabela ipca: {len(df_ipca)} registros")
    print(f"Tabela selic: {len(df_selic)} registros")


if __name__ == "__main__":
    main()
