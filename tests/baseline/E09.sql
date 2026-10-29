-- E09 · línea base: la regla escrita directamente en T-SQL, sin CENTINELA
-- DEFECTO: moneda fuera del dominio (EUR)
-- INTENCION: SI MONEDA == 'USD' ENTONCES REVISAR
CREATE OR ALTER VIEW dsl.v_linea_base AS
SELECT t.tx_id,
  CASE
    WHEN t.moneda = N'EUR' THEN N'REVISAR'
    ELSE N'PERMITIR'
  END AS decision
FROM dbo.transaccion AS t;
