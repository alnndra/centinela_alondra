-- L07 · línea base: la regla escrita directamente en T-SQL, sin CENTINELA
-- DEFECTO: texto sin comilla de cierre en una regla de dos líneas
-- INTENCION: SI CANAL == 'WEB' ENTONCES REVISAR
CREATE OR ALTER VIEW dsl.v_linea_base AS
SELECT t.tx_id,
  CASE
    WHEN t.canal = N'WEB
      THEN N'REVISAR'
    ELSE N'PERMITIR'
  END AS decision
FROM dbo.transaccion AS t;
