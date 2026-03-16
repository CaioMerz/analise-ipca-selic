-- =========================================================
-- Consultas base do projeto analise-ipca-selic
-- Objetivo: explorar as series individualmente e em conjunto
-- =========================================================

-- 1) Visualizar a serie de IPCA em ordem cronologica
SELECT
    data,
    valor
FROM ipca
ORDER BY data;


-- 2) Visualizar a serie de Selic acumulada no mes em ordem cronologica
SELECT
    data,
    valor
FROM selic
ORDER BY data;


-- 3) Consulta principal: juntar IPCA e Selic pela data
--    Esta consulta sera a base para a analise conjunta no Python
-- query: join_principal
SELECT
    i.data,
    i.valor AS ipca,
    s.valor AS selic
FROM ipca i
INNER JOIN selic s
    ON i.data = s.data
ORDER BY i.data;
