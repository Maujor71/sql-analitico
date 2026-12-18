"""Base transacional simulada e rotulada, gerada por semente.

Clientes, pedidos, itens e eventos de funil com verdade conhecida:
receita cresce por sazonalidade e a retenção cai com o tempo de coorte.
Nada aqui é dado real.
"""
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd


def gerar_tabelas(seed=42, n_clientes=3000):
    rng = np.random.default_rng(seed)
    cadastro = pd.to_datetime("2024-01-01") + pd.to_timedelta(rng.integers(0, 365, n_clientes), unit="D")
    clientes = pd.DataFrame({
        "cliente_id": np.arange(1, n_clientes + 1),
        "data_cadastro": cadastro.strftime("%Y-%m-%d"),
        "canal": rng.choice(["organico", "pago", "indicacao"], n_clientes, p=[0.5, 0.35, 0.15]),
        "uf": rng.choice(["SP", "RJ", "MG", "PR", "RS"], n_clientes),
    })
    pedidos = []
    pedido_id = 1
    for cliente in clientes.itertuples():
        inicio = pd.Timestamp(cliente.data_cadastro)
        meses = max(1, 12 - inicio.month + 1)
        for m in range(meses):
            # Retenção decai com a idade da coorte; sazonalidade no fim do ano.
            p_compra = 0.55 * (0.88 ** m) * (1.25 if inicio.month + m >= 11 else 1.0)
            if rng.random() < min(p_compra, 0.95):
                data = inicio + pd.DateOffset(months=m) + pd.Timedelta(days=int(rng.integers(0, 27)))
                if data.year > 2024:
                    continue
                pedidos.append((pedido_id, cliente.cliente_id, data.strftime("%Y-%m-%d"),
                                rng.choice(["pago", "cancelado"], p=[0.93, 0.07])))
                pedido_id += 1
    pedidos = pd.DataFrame(pedidos, columns=["pedido_id", "cliente_id", "data_pedido", "status"])
    produtos = pd.DataFrame({
        "produto_id": np.arange(1, 21),
        "categoria": rng.choice(["eletronicos", "casa", "esporte", "beleza"], 20),
        "preco_base": np.round(rng.lognormal(5.2, 0.7, 20), 2),
    })
    itens = []
    for pedido in pedidos.itertuples():
        for produto in rng.choice(produtos["produto_id"], size=rng.integers(1, 4), replace=False):
            preco = float(produtos.loc[produtos["produto_id"] == produto, "preco_base"].iloc[0])
            itens.append((pedido.pedido_id, int(produto), int(rng.integers(1, 4)),
                          round(preco * rng.uniform(0.85, 1.0), 2)))
    itens = pd.DataFrame(itens, columns=["pedido_id", "produto_id", "quantidade", "preco_unitario"])
    eventos = []
    for cliente in clientes.itertuples():
        etapas = ["visita", "cadastro", "carrinho", "compra"]
        avancou = rng.random() < 0.65
        for i, etapa in enumerate(etapas):
            if i == 0 or avancou:
                eventos.append((cliente.cliente_id, etapa))
                avancou = rng.random() < [0.7, 0.55, 0.8][i] if i < 3 else False
            else:
                break
    eventos = pd.DataFrame(eventos, columns=["cliente_id", "etapa"])
    return {"clientes": clientes, "pedidos": pedidos, "produtos": produtos,
            "itens": itens, "eventos": eventos}


def gravar_sqlite(tabelas, caminho):
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    if caminho.exists():
        caminho.unlink()
    with sqlite3.connect(caminho) as con:
        for nome, df in tabelas.items():
            df.to_sql(nome, con, index=False)
    return caminho
