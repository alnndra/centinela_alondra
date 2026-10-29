-- E08 · línea base: la regla escrita directamente en T-SQL, sin CENTINELA
-- DEFECTO: dos reglas con el mismo nombre
-- INTENCION: REGLA 'Duplicada A' PRIORIDAD 1: SI MONTO_TX > 1000 ENTONCES REVISAR
-- INTENCION: REGLA 'Duplicada B' PRIORIDAD 2: SI MONTO_TX > 5000 ENTONCES BLOQUEAR
CREATE OR ALTER VIEW dsl.v_linea_base AS
SELECT t.tx_id,
  CASE
    WHEN t.monto_tx > 1000 THEN N'REVISAR'   -- 'Duplicada'
    WHEN t.monto_tx > 5000 THEN N'BLOQUEAR'  -- 'Duplicada'
    ELSE N'PERMITIR'
  END AS decision
FROM dbo.transaccion AS t;
