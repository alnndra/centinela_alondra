-- S07 · línea base: la regla escrita directamente en T-SQL, sin CENTINELA
-- DEFECTO: acción que no existe (ALERTAR)
-- INTENCION: SI MONTO_TX > 5000 ENTONCES REVISAR
CREATE OR ALTER VIEW dsl.v_linea_base AS
SELECT t.tx_id,
  CASE
    WHEN t.monto_tx > 5000 THEN N'ALERTAR'
    ELSE N'PERMITIR'
  END AS decision
FROM dbo.transaccion AS t;
