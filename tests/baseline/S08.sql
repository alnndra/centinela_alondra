-- S08 · línea base: la regla escrita directamente en T-SQL, sin CENTINELA
-- DEFECTO: faltan los dos puntos de la cabecera
-- INTENCION: REGLA 'Sin dos puntos' PRIORIDAD 1: SI MONTO_TX > 1 ENTONCES BLOQUEAR
CREATE OR ALTER VIEW dsl.v_linea_base AS
SELECT t.tx_id,
  CASE
    -- regla 'Sin dos puntos' (prioridad 1)
    WHEN t.monto_tx > 1 THEN N'BLOQUEAR'
    ELSE N'PERMITIR'
  END AS decision
FROM dbo.transaccion AS t;
