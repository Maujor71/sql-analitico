-- RFM com quintis (NTILE): recência, frequência e valor por cliente.
WITH base AS (
  SELECT p.cliente_id,
         CAST(julianday('2024-12-31') - julianday(MAX(p.data_pedido)) AS INTEGER) AS recencia_dias,
         COUNT(DISTINCT p.pedido_id) AS frequencia,
         SUM(i.quantidade * i.preco_unitario) AS valor
  FROM pedidos p JOIN itens i ON i.pedido_id = p.pedido_id
  WHERE p.status = 'pago'
  GROUP BY p.cliente_id
)
SELECT cliente_id, recencia_dias, frequencia, ROUND(valor, 2) AS valor,
       NTILE(5) OVER (ORDER BY recencia_dias DESC) AS r,
       NTILE(5) OVER (ORDER BY frequencia) AS f,
       NTILE(5) OVER (ORDER BY valor) AS m
FROM base ORDER BY valor DESC;
