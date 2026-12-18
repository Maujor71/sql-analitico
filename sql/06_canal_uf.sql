-- Receita e ticket por canal e UF (joins cliente-pedido-item).
SELECT c.canal, c.uf,
       COUNT(DISTINCT c.cliente_id) AS clientes,
       COUNT(DISTINCT p.pedido_id) AS pedidos,
       ROUND(SUM(i.quantidade * i.preco_unitario), 2) AS receita,
       ROUND(SUM(i.quantidade * i.preco_unitario) / COUNT(DISTINCT p.pedido_id), 2) AS ticket_medio
FROM clientes c
JOIN pedidos p ON p.cliente_id = c.cliente_id AND p.status = 'pago'
JOIN itens i ON i.pedido_id = p.pedido_id
GROUP BY c.canal, c.uf
ORDER BY receita DESC;
