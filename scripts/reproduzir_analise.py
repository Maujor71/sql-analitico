"""Um comando gera a base simulada e executa todas as consultas SQL.

Uso:  python scripts/reproduzir_analise.py
SQLite foi escolhido por ser biblioteca padrão do Python: zero instalação
além de pandas/matplotlib para gerar a base e a figura. As consultas usam
CTEs e window functions do SQL padrão; funções de data (strftime/julianday)
são o ponto de adaptação para BigQuery/Athena — desenho de portabilidade,
não execução em nuvem.
"""
import json
import sqlite3
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from gerar_base import gerar_tabelas, gravar_sqlite  # noqa: E402


def main():
    tabelas = gerar_tabelas()
    db = gravar_sqlite(tabelas, ROOT / "data/simulado.db")
    reports = ROOT / "reports"; reports.mkdir(exist_ok=True)
    resultados = {}
    with sqlite3.connect(db) as con:
        for arquivo in sorted((ROOT / "sql").glob("*.sql")):
            df = pd.read_sql_query(arquivo.read_text(encoding="utf-8"), con)
            df.to_csv(reports / (arquivo.stem + ".csv"), index=False)
            resultados[arquivo.stem] = {"linhas": int(len(df)), "colunas": list(df.columns)}
    receita = pd.read_csv(reports / "01_receita_mensal.csv")
    funil = pd.read_csv(reports / "04_funil.csv")
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    axes[0].plot(receita["mes"], receita["receita"], marker="o", label="Receita")
    axes[0].plot(receita["mes"], receita["media_movel_3m"], label="Média móvel 3m")
    axes[0].tick_params(axis="x", rotation=45); axes[0].legend(fontsize=8)
    axes[0].set_title("Receita mensal simulada")
    axes[1].bar(funil["etapa"], funil["clientes"], color="#2c7fb8")
    axes[1].set_ylabel("Clientes"); axes[1].set_title("Funil de conversão simulado")
    fig.tight_layout(); fig.savefig(reports / "figura_resumo.png", dpi=150); plt.close(fig)
    resumo = {"simulado": True,
              "tabelas": {nome: int(len(df)) for nome, df in tabelas.items()},
              "consultas": resultados,
              "receita_total": float(receita["receita"].sum())}
    (reports / "resumo.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(resumo, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
