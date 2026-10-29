-- S10 · línea base: la regla escrita directamente en T-SQL, sin CENTINELA
-- DEFECTO: falta la segunda condición tras Y / AND
-- INTENCION: SI MONTO_TX > 5000 ENTONCES BLOQUEAR
CREATE OR ALTER VIEW dsl.v_linea_base AS
SELECT t.tx_id,
  CASE
    WHEN t.monto_tx > 5000 AND THEN N'BLOQUEAR'
    ELSE N'PERMITIR'
  END AS decision
FROM dbo.transaccion AS t;
