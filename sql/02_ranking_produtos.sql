-- Ranking de produtos por receita dentro da categoria (RANK + CTE).
WITH vendas AS (
  SELECT pr.categoria, pr.produto_id,
         SUM(i.quantidade) AS unidades,
         SUM(i.quantidade * i.preco_unitario) AS receita
  FROM itens i
  JOIN pedidos p ON p.pedido_id = i.pedido_id AND p.status = 'pago'
  JOIN produtos pr ON pr.produto_id = i.produto_id
  GROUP BY pr.categoria, pr.produto_id
)
SELECT categoria, produto_id, unidades, ROUND(receita, 2) AS receita,
       RANK() OVER (PARTITION BY categoria ORDER BY receita DESC) AS posicao_na_categoria
FROM vendas ORDER BY categoria, posicao_na_categoria;
