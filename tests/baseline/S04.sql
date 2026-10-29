-- S04 · línea base: la regla escrita directamente en T-SQL, sin CENTINELA
-- DEFECTO: falta el valor a comparar
-- INTENCION: SI MONTO_TX > 5000 ENTONCES BLOQUEAR
CREATE OR ALTER VIEW dsl.v_linea_base AS
SELECT t.tx_id,
  CASE
    WHEN t.monto_tx > THEN N'BLOQUEAR'
    ELSE N'PERMITIR'
  END AS decision
FROM dbo.transaccion AS t;
