-- E01 · línea base: la regla escrita directamente en T-SQL, sin CENTINELA
-- DEFECTO: campo que no existe (MONTO_TOTAL)
-- INTENCION: SI MONTO_TX > 100 ENTONCES REVISAR
CREATE OR ALTER VIEW dsl.v_linea_base AS
SELECT t.tx_id,
  CASE
    WHEN t.monto_total > 100 THEN N'REVISAR'
    ELSE N'PERMITIR'
  END AS decision
FROM dbo.transaccion AS t;
