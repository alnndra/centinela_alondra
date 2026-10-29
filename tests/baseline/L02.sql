-- L02 · línea base: la regla escrita directamente en T-SQL, sin CENTINELA
-- DEFECTO: texto sin comilla de cierre
-- INTENCION: SI PAIS_ORIGEN == 'PE' ENTONCES PERMITIR
CREATE OR ALTER VIEW dsl.v_linea_base AS
SELECT t.tx_id,
  CASE
    WHEN t.pais_origen = N'PE THEN N'PERMITIR'
    ELSE N'PERMITIR'
  END AS decision
FROM dbo.transaccion AS t;
