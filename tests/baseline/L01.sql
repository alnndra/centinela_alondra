-- L01 · línea base: la regla escrita directamente en T-SQL, sin CENTINELA
-- DEFECTO: '$' tecleado dentro del número 5000
-- INTENCION: SI MONTO_TX > 5000 ENTONCES BLOQUEAR
CREATE OR ALTER VIEW dsl.v_linea_base AS
SELECT t.tx_id,
  CASE
    WHEN t.monto_tx > 50$0 THEN N'BLOQUEAR'
    ELSE N'PERMITIR'
  END AS decision
FROM dbo.transaccion AS t;
