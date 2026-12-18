-- Receita mensal com variação (LAG) e média móvel de 3 meses (window).
WITH receita AS (
  SELECT strftime('%Y-%m', p.data_pedido) AS mes,
         COUNT(DISTINCT p.pedido_id) AS pedidos,
         SUM(i.quantidade * i.preco_unitario) AS receita
  FROM pedidos p
  JOIN itens i ON i.pedido_id = p.pedido_id
  WHERE p.status = 'pago'
  GROUP BY mes
)
SELECT mes, pedidos, ROUND(receita, 2) AS receita,
       ROUND(receita - LAG(receita) OVER (ORDER BY mes), 2) AS variacao_vs_mes_anterior,
       ROUND(AVG(receita) OVER (ORDER BY mes ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS media_movel_3m
FROM receita ORDER BY mes;
