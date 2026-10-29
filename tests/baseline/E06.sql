-- E06 · línea base: la regla escrita directamente en T-SQL, sin CENTINELA
-- DEFECTO: suma sobre un texto
-- INTENCION: SI INTENTOS_1H + 1 > 5 ENTONCES REVISAR
CREATE OR ALTER VIEW dsl.v_linea_base AS
SELECT t.tx_id,
  CASE
    WHEN t.canal + 1 > 5 THEN N'REVISAR'
    ELSE N'PERMITIR'
  END AS decision
FROM dbo.transaccion AS t;
