-- S09 · línea base: la regla escrita directamente en T-SQL, sin CENTINELA
-- DEFECTO: paréntesis sin cerrar en una condición compuesta
-- INTENCION: SI (MONTO_TX > 5000 Y CANAL == 'WEB') ENTONCES BLOQUEAR
CREATE OR ALTER VIEW dsl.v_linea_base AS
SELECT t.tx_id,
  CASE
    WHEN (t.monto_tx > 5000 AND (t.canal = N'WEB') THEN N'BLOQUEAR'
    ELSE N'PERMITIR'
  END AS decision
FROM dbo.transaccion AS t;
