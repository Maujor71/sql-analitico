-- Funil de conversão com taxa etapa a etapa (LAG sobre contagens).
WITH etapas AS (
  SELECT etapa, COUNT(DISTINCT cliente_id) AS clientes,
         CASE etapa WHEN 'visita' THEN 1 WHEN 'cadastro' THEN 2
                    WHEN 'carrinho' THEN 3 ELSE 4 END AS ordem
  FROM eventos GROUP BY etapa
)
SELECT etapa, clientes,
       ROUND(100.0 * clientes / LAG(clientes) OVER (ORDER BY ordem), 1) AS conversao_da_etapa_pct,
       ROUND(100.0 * clientes / FIRST_VALUE(clientes) OVER (ORDER BY ordem), 1) AS conversao_total_pct
FROM etapas ORDER BY ordem;
