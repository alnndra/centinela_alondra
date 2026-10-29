-- E04 · línea base: la regla escrita directamente en T-SQL, sin CENTINELA
-- DEFECTO: lista con un número entre textos
-- INTENCION: SI CANAL EN ['WEB', 'POS'] ENTONCES REVISAR
CREATE OR ALTER VIEW dsl.v_linea_base AS
SELECT t.tx_id,
  CASE
    WHEN t.canal IN (N'WEB', 3) THEN N'REVISAR'
    ELSE N'PERMITIR'
  END AS decision
FROM dbo.transaccion AS t;
