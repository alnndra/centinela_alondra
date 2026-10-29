-- L06 · línea base: la regla escrita directamente en T-SQL, sin CENTINELA
-- DEFECTO: '€' sobrante tras el número
-- INTENCION: SI MONTO_TX > 5000 ENTONCES BLOQUEAR
CREATE OR ALTER VIEW dsl.v_linea_base AS
SELECT t.tx_id,
  CASE
    WHEN t.monto_tx > 5000 € THEN N'BLOQUEAR'
    ELSE N'PERMITIR'
  END AS decision
FROM dbo.transaccion AS t;
