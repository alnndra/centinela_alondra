/** Autómata del contexto §3.3 que reconoce cada tipo de token. */
export const AUTOMATA_DE_TOKEN: Record<string, string> = {
  IDENTIFICADOR: "identificador",
  NUMERO: "numero",
  CADENA: "cadena",
  OP_RELACIONAL: "op_relacional",
};
