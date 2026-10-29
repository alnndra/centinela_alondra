-- E07 · línea base: la regla escrita directamente en T-SQL, sin CENTINELA
-- DEFECTO: división entre cero
-- INTENCION: SI MONTO_TX / PROMEDIO_30D > 5 ENTONCES BLOQUEAR
CREATE OR ALTER VIEW dsl.v_linea_base AS
SELECT t.tx_id,
  CASE
    WHEN t.monto_tx / 0 > 5 THEN N'BLOQUEAR'
    ELSE N'PERMITIR'
  END AS decision
FROM dbo.transaccion AS t;
