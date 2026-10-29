-- L04 · línea base: la regla escrita directamente en T-SQL, sin CENTINELA
-- DEFECTO: ';' sobrante tras la acción
-- INTENCION: SI MONTO_TX > 1000 ENTONCES BLOQUEAR
CREATE OR ALTER VIEW dsl.v_linea_base AS
SELECT t.tx_id,
  CASE
    WHEN t.monto_tx > 1000 THEN N'BLOQUEAR';
    ELSE N'PERMITIR'
  END AS decision
FROM dbo.transaccion AS t;
