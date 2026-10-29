/** Referencia del DSL (CONTEXTO §3.1, §3.2 y §4): alfabeto, tokens, precedencias y ejemplos. */

export const ALFABETO = {
  v1: ["a–z", "A–Z", "0–9", "_", ".", ">", "<", "=", "!", "(", ")", ",", "espacio", "'"],
  v2: ["+", "-", "*", "/", "[", "]", ":", "#", "tabulación", "salto de línea"],
};

export interface FilaToken {
  token: string;
  er: string;
  ejemplo: string;
  tipo?: "skip" | "error";
}

/** Conjunto T (24 tipos) más los tokens que el lexer descarta o marca como error. */
export const TOKENS: FilaToken[] = [
  { token: "PR_REGLA", er: "REGLA", ejemplo: "REGLA" },
  { token: "PRIORIDAD", er: "PRIORIDAD", ejemplo: "PRIORIDAD" },
  { token: "SI", er: "SI", ejemplo: "SI" },
  { token: "ENTONCES", er: "ENTONCES", ejemplo: "ENTONCES" },
  { token: "BLOQUEAR / PERMITIR / REVISAR", er: "literal", ejemplo: "BLOQUEAR" },
  { token: "OP_AND", er: "Y", ejemplo: "Y" },
  { token: "OP_OR", er: "O", ejemplo: "O" },
  { token: "OP_NOT", er: "NO", ejemplo: "NO" },
  { token: "EN", er: "EN", ejemplo: "EN" },
  { token: "BOOLEANO", er: "VERDADERO|FALSO", ejemplo: "VERDADERO" },
  { token: "OP_RELACIONAL", er: ">=|<=|==|!=|>|<", ejemplo: ">=" },
  { token: "OP_SUMA", er: "\\+|-", ejemplo: "+" },
  { token: "OP_MULT", er: "\\*|/", ejemplo: "*" },
  { token: "PAR_IZQ / PAR_DER", er: "\\( / \\)", ejemplo: "( )" },
  { token: "COR_IZQ / COR_DER", er: "\\[ / \\]", ejemplo: "[ ]" },
  { token: "COMA", er: ",", ejemplo: "," },
  { token: "DOS_PUNTOS", er: ":", ejemplo: ":" },
  { token: "IDENTIFICADOR", er: "[A-Z_][A-Z0-9_]*", ejemplo: "MONTO_TX" },
  { token: "NUMERO", er: "[0-9]+(\\.[0-9]+)?", ejemplo: "5000, 250.50" },
  { token: "CADENA", er: "'[^'\\r\\n]*'", ejemplo: "'ALTO_RIESGO'" },
  { token: "COMENTARIO", er: "#[^\\r\\n]*", ejemplo: "# nota", tipo: "skip" },
  { token: "ESPACIO", er: "[ \\t\\r\\n]+", ejemplo: "", tipo: "skip" },
  { token: "ERROR_LEXICO", er: ".", ejemplo: "$", tipo: "error" },
];

/** Precedencia de mayor a menor; asociatividad izquierda. */
export const PRECEDENCIA: { nivel: string; operadores: string; produccion: string }[] = [
  { nivel: "1 (mayor)", operadores: "( )", produccion: "FACTOR → PAR_IZQ EXPR_ARIT PAR_DER" },
  { nivel: "2", operadores: "* /", produccion: "TERMINO → TERMINO OP_MULT FACTOR" },
  { nivel: "3", operadores: "+ -", produccion: "EXPR_ARIT → EXPR_ARIT OP_SUMA TERMINO" },
  { nivel: "4", operadores: "> >= < <= == != · EN", produccion: "COMPARACION" },
  { nivel: "5", operadores: "NO", produccion: "FACTOR_LOGICO → OP_NOT FACTOR_LOGICO" },
  {
    nivel: "6",
    operadores: "Y",
    produccion: "TERMINO_LOGICO → TERMINO_LOGICO OP_AND FACTOR_LOGICO",
  },
  { nivel: "7 (menor)", operadores: "O", produccion: "CONDICION → CONDICION OP_OR TERMINO_LOGICO" },
];

export interface Ejemplo {
  id: string;
  titulo: string;
  codigo: string;
}

/** Reglas válidas del Anexo A del TF (tests/corpus/validas) y la regla de referencia. */
export const EJEMPLOS: Ejemplo[] = [
  {
    id: "referencia",
    titulo: "Regla de referencia",
    codigo:
      "REGLA 'Monto atipico extranjero' PRIORIDAD 1:\nSI MONTO_TX > PROMEDIO_30D * 3 Y PAIS_ORIGEN EN ['VE', 'NG'] ENTONCES BLOQUEAR\n",
  },
  {
    id: "V01",
    titulo: "V01 · monto y país",
    codigo: "SI MONTO_TX > 5000 Y PAIS_ORIGEN == 'ALTO_RIESGO' ENTONCES BLOQUEAR\n",
  },
  {
    id: "V02",
    titulo: "V02 · intentos o dispositivo",
    codigo: "SI INTENTOS_1H >= 5 O SCORE_DISPOSITIVO < 30 ENTONCES REVISAR\n",
  },
  {
    id: "V03",
    titulo: "V03 · lista EN y booleano",
    codigo:
      "SI CANAL EN ['WEB', 'APP'] Y ES_TARJETA_NUEVA == VERDADERO Y MONTO_TX > 1500 ENTONCES REVISAR\n",
  },
  {
    id: "V04",
    titulo: "V04 · negación y aritmética",
    codigo: "SI NO (MONEDA == 'PEN') Y MONTO_TX > PROMEDIO_30D * 5 ENTONCES BLOQUEAR\n",
  },
];
