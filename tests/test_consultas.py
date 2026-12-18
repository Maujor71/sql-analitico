import sqlite3
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from gerar_base import gerar_tabelas, gravar_sqlite  # noqa: E402


@pytest.fixture(scope="module")
def conexao(tmp_path_factory):
    tabelas = gerar_tabelas()
    db = gravar_sqlite(tabelas, tmp_path_factory.mktemp("db") / "simulado.db")
    con = sqlite3.connect(db)
    yield con, tabelas
    con.close()


def consulta(con, nome):
    return pd.read_sql_query((ROOT / "sql" / nome).read_text(encoding="utf-8"), con)


def test_receita_confere_com_pandas(conexao):
    con, t = conexao
    receita_sql = consulta(con, "01_receita_mensal.sql")["receita"].sum()
    pagos = t["pedidos"][t["pedidos"]["status"] == "pago"]
    itens = t["itens"].merge(pagos[["pedido_id"]], on="pedido_id")
    receita_pd = (itens["quantidade"] * itens["preco_unitario"]).sum()
    assert receita_sql == pytest.approx(receita_pd, rel=1e-9)


def test_funil_monotonico_e_completo(conexao):
    con, _ = conexao
    funil = consulta(con, "04_funil.sql")
    assert list(funil["etapa"]) == ["visita", "cadastro", "carrinho", "compra"]
    assert funil["clientes"].is_monotonic_decreasing


def test_rfm_quintis_e_coorte(conexao):
    con, _ = conexao
    rfm = consulta(con, "05_rfm.sql")
    assert rfm[["r", "f", "m"]].min().min() >= 1
    assert rfm[["r", "f", "m"]].max().max() <= 5
    coorte = consulta(con, "03_coorte_retencao.sql")
    assert coorte["retencao_pct"].between(0, 100).all()
