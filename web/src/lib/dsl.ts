import type { Campo } from "./catalogo";

/** Texto DSL de un valor según el tipo del campo: números tal cual, cadenas entre comillas. */
export function literal(campo: Campo, valor: string): string {
  if (campo.tipo === "CADENA") return `'${valor.replaceAll("'", "")}'`; // una CADENA no admite '
  return valor;
}

export function comparacion(campo: Campo, operador: string, valor: string): string {
  return `${campo.identificador} ${operador} ${literal(campo, valor)}`;
}

export function listaEn(campo: Campo, valores: string[]): string {
  return `${campo.identificador} EN [${valores.map((v) => literal(campo, v)).join(", ")}]`;
}
