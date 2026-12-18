# SQL analítico: receita, coorte, funil e RFM

[![CI](https://github.com/Maujor71/sql-analitico/actions/workflows/ci.yml/badge.svg)](https://github.com/Maujor71/sql-analitico/actions/workflows/ci.yml)

Consultas SQL versionadas sobre uma **base transacional simulada e rotulada** (3.000 clientes, 7.081 pedidos, 14.084 itens e eventos de funil em 2024, gerados por semente). A prova é a consulta correta e conferida — testes comparam o SQL contra cálculo independente em pandas.

![Receita mensal e funil](reports/figura_resumo.png)

## Consultas

| Arquivo | Pergunta | Técnica |
|---|---|---|
| `sql/01_receita_mensal.sql` | Como a receita evolui mês a mês? | CTE, `LAG`, média móvel com window |
| `sql/02_ranking_produtos.sql` | Quem lidera cada categoria? | joins, `RANK()` particionado |
| `sql/03_coorte_retencao.sql` | A retenção cai com a idade da coorte? | CTEs, aritmética de meses |
| `sql/04_funil.sql` | Onde o funil perde cliente? | `LAG` e `FIRST_VALUE` sobre contagens |
| `sql/05_rfm.sql` | Quem são os clientes de maior valor? | `NTILE(5)` em recência, frequência e valor |
| `sql/06_canal_uf.sql` | Qual canal/UF concentra receita e ticket? | joins cliente–pedido–item |

Achados da simulação, como desenho e não como mercado: receita cresce ao longo de 2024 por acumulação de coortes e sazonalidade de fim de ano; a retenção da coorte de janeiro cai de 47,0% no mês 1 para 15,1% no mês 11; o funil converte 30,1% de visita a compra, com maior perda entre cadastro e carrinho.

## Por que SQLite, e o que isso não prova

SQLite é biblioteca padrão do Python: um comando reproduz tudo sem instalar banco. As consultas usam CTEs e window functions do SQL padrão; as funções de data (`strftime`, `julianday`) são o ponto de adaptação para BigQuery/Athena. Isso é **desenho de portabilidade, não execução em nuvem** — nada aqui afirma experiência com warehouse, volume real ou custo de consulta.

O material de SQL do curso é aula de terceiros, sem base autoral licenciável; por isso a base é simulada e rotulada, no padrão dos estudos anteriores.

## Como reproduzir

```bash
pip install -r requirements.txt
python scripts/reproduzir_analise.py
```

Gera `data/simulado.db`, executa as seis consultas e grava tabelas e figura em `reports/`. Testes:

```bash
pip install -r requirements-dev.txt
python -m pytest tests/ -q
```

## Estrutura

```text
sql/                          seis consultas versionadas
src/gerar_base.py             geração simulada por semente
scripts/reproduzir_analise.py um comando regenera tudo
notebooks/01-sql-analitico.ipynb narrativa
data/simulado.db              gerado pelo script (não versionado)
reports/                      saídas das consultas e figura
tests/                        SQL conferido contra pandas
```

## Limites

Simulação prova consulta, não negócio: sem dado real, sem sujeira de produção (duplicidade, fuso, devolução, moeda), sem plano de execução em volume e sem governança de acesso. Em produção, cada consulta pediria definição de métrica acordada, teste de qualidade de dado e leitura de custo antes de virar relatório recorrente.

## Licença

Código e texto: licença MIT (ver `LICENSE`). Base simulada gerada por semente fixa — nenhum dado de origem é redistribuído.
