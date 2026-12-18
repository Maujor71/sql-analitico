-- Coorte mensal de cadastro e retenção por meses desde o cadastro.
WITH coorte AS (
  SELECT cliente_id, strftime('%Y-%m', data_cadastro) AS mes_coorte FROM clientes
),
atividade AS (
  SELECT c.mes_coorte,
         CAST((strftime('%Y', p.data_pedido) - strftime('%Y', c.mes_coorte || '-01')) * 12
              + strftime('%m', p.data_pedido) - strftime('%m', c.mes_coorte || '-01') AS INTEGER) AS meses_desde_cadastro,
         COUNT(DISTINCT p.cliente_id) AS clientes_ativos
  FROM coorte c
  JOIN pedidos p ON p.cliente_id = c.cliente_id AND p.status = 'pago'
  GROUP BY c.mes_coorte, meses_desde_cadastro
),
tamanho AS (SELECT mes_coorte, COUNT(*) AS clientes FROM coorte GROUP BY mes_coorte)
SELECT a.mes_coorte, a.meses_desde_cadastro, a.clientes_ativos, t.clientes,
       ROUND(100.0 * a.clientes_ativos / t.clientes, 1) AS retencao_pct
FROM atividade a JOIN tamanho t ON t.mes_coorte = a.mes_coorte
ORDER BY a.mes_coorte, a.meses_desde_cadastro;
