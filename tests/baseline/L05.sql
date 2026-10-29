-- L05 · línea base: la regla escrita directamente en T-SQL, sin CENTINELA
-- DEFECTO: comillas dobles en lugar de simples
-- INTENCION: SI PAIS_ORIGEN == 'VE' ENTONCES BLOQUEAR
CREATE OR ALTER VIEW dsl.v_linea_base AS
SELECT t.tx_id,
  CASE
    WHEN t.pais_origen = "VE" THEN N'BLOQUEAR'
    ELSE N'PERMITIR'
  END AS decision
FROM dbo.transaccion AS t;
