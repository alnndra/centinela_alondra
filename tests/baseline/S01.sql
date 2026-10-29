-- S01 · línea base: la regla escrita directamente en T-SQL, sin CENTINELA
-- DEFECTO: falta la palabra que abre la condición (SI / WHEN)
-- INTENCION: SI MONTO_TX > 5000 ENTONCES BLOQUEAR
CREATE OR ALTER VIEW dsl.v_linea_base AS
SELECT t.tx_id,
  CASE
    t.monto_tx > 5000 THEN N'BLOQUEAR'
    ELSE N'PERMITIR'
  END AS decision
FROM dbo.transaccion AS t;
