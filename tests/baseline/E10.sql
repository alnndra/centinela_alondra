-- E10 · línea base: la regla escrita directamente en T-SQL, sin CENTINELA
-- DEFECTO: campo mal escrito (SCORE_DISPOSTIVO)
-- INTENCION: SI SCORE_DISPOSITIVO < 30 ENTONCES REVISAR
CREATE OR ALTER VIEW dsl.v_linea_base AS
SELECT t.tx_id,
  CASE
    WHEN t.score_dispostivo < 30 THEN N'REVISAR'
    ELSE N'PERMITIR'
  END AS decision
FROM dbo.transaccion AS t;
