/** Catálogo de campos (CONTEXTO §5) y vocabulario del DSL para el editor y el constructor.
 * La API no expone el catálogo por separado: estos valores son el contrato y cada compilación
 * los confirma en `tabla_simbolos`. */

export type TipoDato = "NUMERICO" | "CADENA" | "BOOLEANO";

export interface Campo {
  identificador: string;
  tipo: TipoDato;
  dominio: string;
  descripcion: string;
  valores?: string[]; // dominio enumerado (para sugerir listas EN)
}

export const CATALOGO: Campo[] = [
  { identificador: "MONTO_TX", tipo: "NUMERICO", dominio: "mayor o igual a 0", descripcion: "Monto de la transacción (S/)" },
  { identificador: "PROMEDIO_30D", tipo: "NUMERICO", dominio: "mayor o igual a 0", descripcion: "Monto promedio del cliente en 30 días" },
  { identificador: "MONEDA", tipo: "CADENA", dominio: "uno de 'PEN', 'USD'", descripcion: "Moneda de la transacción", valores: ["PEN", "USD"] },
  { identificador: "PAIS_ORIGEN", tipo: "CADENA", dominio: "abierto", descripcion: "País o categoría de origen" },
  { identificador: "CANAL", tipo: "CADENA", dominio: "uno de 'WEB', 'APP', 'POS', 'QR'", descripcion: "Canal de pago", valores: ["WEB", "APP", "POS", "QR"] },
  { identificador: "HORA_TX", tipo: "NUMERICO", dominio: "entre 0 y 23", descripcion: "Hora de la transacción" },
  { identificador: "INTENTOS_1H", tipo: "NUMERICO", dominio: "mayor o igual a 0", descripcion: "Intentos de pago en la última hora" },
  { identificador: "SCORE_DISPOSITIVO", tipo: "NUMERICO", dominio: "entre 0 y 100", descripcion: "Confianza del dispositivo" },
  { identificador: "ES_TARJETA_NUEVA", tipo: "BOOLEANO", dominio: "uno de VERDADERO, FALSO", descripcion: "Tarjeta registrada hace menos de 7 días" },
  { identificador: "ES_INTERNACIONAL", tipo: "BOOLEANO", dominio: "uno de VERDADERO, FALSO", descripcion: "Tarjeta emitida fuera del Perú" },
]; // prettier-ignore

/** Palabras reservadas del lexer (grammar/AntifraudeLexer.g4). */
export const PALABRAS_RESERVADAS = [
  "REGLA", "PRIORIDAD", "SI", "ENTONCES", "BLOQUEAR", "PERMITIR", "REVISAR",
  "Y", "O", "NO", "EN", "VERDADERO", "FALSO",
]; // prettier-ignore

export const ACCIONES = ["BLOQUEAR", "REVISAR", "PERMITIR"] as const;

/** Operadores relacionales válidos por tipo (SEM002/SEM003). */
export const OPERADORES_POR_TIPO: Record<TipoDato, string[]> = {
  NUMERICO: [">", ">=", "<", "<=", "==", "!="],
  CADENA: ["==", "!="],
  BOOLEANO: ["==", "!="],
};

export function buscarCampo(identificador: string): Campo | undefined {
  return CATALOGO.find((c) => c.identificador === identificador);
}
