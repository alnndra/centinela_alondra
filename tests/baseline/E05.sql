-- E05 · línea base: la regla escrita directamente en T-SQL, sin CENTINELA
-- DEFECTO: valor fuera del dominio (HORA_TX va de 0 a 23)
-- INTENCION: SI HORA_TX > 22 ENTONCES BLOQUEAR
CREATE OR ALTER VIEW dsl.v_linea_base AS
SELECT t.tx_id,
  CASE
    WHEN t.hora_tx > 25 THEN N'BLOQUEAR'
    ELSE N'PERMITIR'
  END AS decision
FROM dbo.transaccion AS t;
