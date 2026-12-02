import { CATALOGO } from "@/lib/catalogo";

/** Referencia del DSL (CONTEXTO §3.1, §3.2 y §4): alfabeto, tokens, precedencias y ejemplos. */

export const ALFABETO = {
  v1: ["a–z", "A–Z", "0–9", "_", ".", ">", "<", "=", "!", "(", ")", ",", "espacio", "'"],
  v2: ["+", "-", "*", "/", "[", "]", ":", "#", "tabulación", "salto de línea"],
};

/**
 * Un token es un AGRUPADOR (categoría léxica) y cada palabra o símbolo concreto es un LEXEMA:
 * «SI» es un lexema del token PALABRA_RESERVADA; «>» y «>=» son lexemas de OP_RELACIONAL.
 * Debe coincidir con `src/centinela/domain/categorias.py`.
 */
export interface FilaToken {
  token: string;
  descripcion: string;
  lexemas: string[];
  /** false: el lenguaje es infinito y `lexemas` son solo ejemplos. */
  lexemasFinitos: boolean;
  regex: string;
  /** Conjuntos que forman el lenguaje (columna «Lenguaje»). */
  lenguaje: string;
  /** La ER escrita con esos conjuntos (columna «Notación por conjuntos»). */
  notacion: string;
  /** Id del autómata (AFND → AFD) que reconoce el token. */
  automata: string;
}

export const TOKENS: FilaToken[] = [
  {
    token: "PALABRA_RESERVADA",
    descripcion: "Palabras que estructuran la regla",
    lexemas: ["REGLA", "PRIORIDAD", "SI", "ENTONCES", "EN"],
    lexemasFinitos: true,
    regex: "REGLA|PRIORIDAD|SI|ENTONCES|EN",
    lenguaje: "PR = {REGLA, PRIORIDAD, SI, ENTONCES, EN}",
    notacion: "PR",
    automata: "palabra_reservada",
  },
  {
    token: "ACCION",
    descripcion: "Decisión que toma la regla",
    lexemas: ["BLOQUEAR", "PERMITIR", "REVISAR"],
    lexemasFinitos: true,
    regex: "BLOQUEAR|PERMITIR|REVISAR",
    lenguaje: "AC = {BLOQUEAR, PERMITIR, REVISAR}",
    notacion: "AC",
    automata: "accion",
  },
  {
    token: "OP_LOGICO",
    descripcion: "Conjunción, disyunción y negación",
    lexemas: ["Y", "O", "NO"],
    lexemasFinitos: true,
    regex: "Y|O|NO",
    lenguaje: "LG = {Y, O, NO}",
    notacion: "LG",
    automata: "op_logico",
  },
  {
    token: "OP_RELACIONAL",
    descripcion: "Comparación entre dos expresiones",
    lexemas: [">", "<", ">=", "<=", "==", "!="],
    lexemasFinitos: true,
    regex: ">=|<=|==|!=|>|<",
    lenguaje: "M = {>, <} · I = {=} · A = {!}",
    notacion: "M I? ∪ (I ∪ A) I",
    automata: "op_relacional",
  },
  {
    token: "OP_ARITMETICO",
    descripcion: "Suma, resta, multiplicación y división",
    lexemas: ["+", "-", "*", "/"],
    lexemasFinitos: true,
    regex: "[+\\-*/]",
    lenguaje: "AR = {+, -, *, /}",
    notacion: "AR",
    automata: "op_aritmetico",
  },
  {
    token: "DELIMITADOR",
    descripcion: "Paréntesis, corchetes, coma y dos puntos",
    lexemas: ["(", ")", "[", "]", ",", ":"],
    lexemasFinitos: true,
    regex: "[()\\[\\],:]",
    lenguaje: "S = {(, ), [, ], ,, :}",
    notacion: "S",
    automata: "delimitador",
  },
  {
    token: "IDENTIFICADOR",
    descripcion: "Campos de la transacción",
    lexemas: CATALOGO.map((c) => c.identificador),
    lexemasFinitos: false,
    regex: "[A-Z_][A-Z0-9_]*",
    lenguaje: "L = {A, …, Z, _} · D = {0, …, 9}",
    notacion: "L (L ∪ D)*",
    automata: "identificador",
  },
  {
    token: "NUMERO",
    descripcion: "Números enteros y decimales",
    lexemas: ["5000", "3", "250.50"],
    lexemasFinitos: false,
    regex: "[0-9]+(\\.[0-9]+)?",
    lenguaje: "D = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9} · P = {.}",
    notacion: "D⁺ (P D⁺)?",
    automata: "numero",
  },
  {
    token: "CADENA",
    descripcion: "Texto entre comillas simples",
    lexemas: ["'VE'", "'NG'", "'WEB'", "'ALTO_RIESGO'"],
    lexemasFinitos: false,
    regex: "'[^'\\r\\n]*'",
    lenguaje: "C = {'} · T = Σ − {', \\r, \\n}",
    notacion: "C T* C",
    automata: "cadena",
  },
  {
    token: "BOOLEANO",
    descripcion: "Valores lógicos",
    lexemas: ["VERDADERO", "FALSO"],
    lexemasFinitos: true,
    regex: "VERDADERO|FALSO",
    lenguaje: "B = {VERDADERO, FALSO}",
    notacion: "B",
    automata: "booleano",
  },
];

/** Lo que el lexer reconoce pero no entrega como token. */
export const IGNORADOS: {
  nombre: string;
  regex: string;
  ejemplo: string;
  tipo: "skip" | "error";
}[] = [
  { nombre: "COMENTARIO", regex: "#[^\\r\\n]*", ejemplo: "# nota", tipo: "skip" },
  { nombre: "ESPACIO", regex: "[ \\t\\r\\n]+", ejemplo: "espacio, tab, salto", tipo: "skip" },
  { nombre: "ERROR_LEXICO", regex: ".", ejemplo: "$", tipo: "error" },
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
