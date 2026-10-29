-- E02 · línea base: la regla escrita directamente en T-SQL, sin CENTINELA
-- DEFECTO: compara un texto con un número
-- INTENCION: SI PAIS_ORIGEN == 'VE' ENTONCES BLOQUEAR
CREATE OR ALTER VIEW dsl.v_linea_base AS
SELECT t.tx_id,
  CASE
    WHEN t.pais_origen = 5000 THEN N'BLOQUEAR'
    ELSE N'PERMITIR'
  END AS decision
FROM dbo.transaccion AS t;
