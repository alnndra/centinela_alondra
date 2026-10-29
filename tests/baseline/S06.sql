-- S06 · línea base: la regla escrita directamente en T-SQL, sin CENTINELA
-- DEFECTO: corchete (lista) sin cerrar
-- INTENCION: SI CANAL EN ['WEB', 'APP'] ENTONCES REVISAR
CREATE OR ALTER VIEW dsl.v_linea_base AS
SELECT t.tx_id,
  CASE
    WHEN t.canal IN (N'WEB', N'APP' THEN N'REVISAR'
    ELSE N'PERMITIR'
  END AS decision
FROM dbo.transaccion AS t;
