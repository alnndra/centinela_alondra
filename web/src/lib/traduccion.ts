/** Reglas de traducción del contexto §7.1. */
export const TRADUCCION: [string, string, string][] = [
  ["A O B", "(A) OR (B)", "(A) or (B)"],
  ["A Y B", "(A) AND (B)", "(A) and (B)"],
  ["NO A", "NOT (A)", "not (A)"],
  ["== / !=", "= / <>", "== / !="],
  ["X EN ['A','B']", "X IN (N'A', N'B')", 'X in ("A", "B")'],
  ["IDENTIFICADOR", "t.<columna_sql>", 'tx["<columna_sql>"]'],
  ["'texto'", "N'texto'", '"texto"'],
  ["VERDADERO / FALSO", "1 / 0", "True / False"],
  ["regla", "WHEN cond THEN N'ACCION'", 'if cond: return "ACCION"'],
  ["programa", "CASE … ELSE N'PERMITIR' END", "def evaluar(tx: dict) -> str"],
];
