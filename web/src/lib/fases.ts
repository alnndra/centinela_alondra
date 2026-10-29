/** Estado de cada fase del compilador a partir de un ResultadoCompilacion (PhaseStepper). */
import type { Diagnostico, ResultadoCompilacion } from "@/api/modelos";

export type ClaveFase = "lexico" | "sintactico" | "semantico" | "traduccion";
export type EstadoFase = "pendiente" | "en-curso" | "ok" | "error";

export interface Fase {
  clave: ClaveFase;
  nombre: string;
  estado: EstadoFase;
  detalle: string;
}

const NOMBRES: Record<ClaveFase, string> = {
  lexico: "Léxico",
  sintactico: "Sintáctico",
  semantico: "Semántico",
  traduccion: "Traducción",
};

const OBJETIVOS: Record<string, string> = { sql: "SQL", python: "Python", json: "JSON" };

const CLAVES: ClaveFase[] = ["lexico", "sintactico", "semantico", "traduccion"];

function errores(diagnosticos: Diagnostico[], fase: string): number {
  return diagnosticos.filter((d) => d.fase === fase && d.severidad === "ERROR").length;
}

function plural(n: number, palabra: string): string {
  return `${n} ${palabra}${n === 1 ? "" : "es"}`;
}

export function fasesIniciales(estado: EstadoFase = "pendiente"): Fase[] {
  return CLAVES.map((clave) => ({ clave, nombre: NOMBRES[clave], estado, detalle: "" }));
}

export function fasesDesdeResultado(r: ResultadoCompilacion): Fase[] {
  const lex = errores(r.diagnosticos, "LEXICO");
  const sin = errores(r.diagnosticos, "SINTACTICO");
  const sem = errores(r.diagnosticos, "SEMANTICO");
  const advertencias = r.diagnosticos.filter((d) => d.severidad === "ADVERTENCIA").length;
  const bloqueado = lex + sin > 0; // el compilador no hace análisis semántico ni traduce

  const fase = (clave: ClaveFase, estado: EstadoFase, detalle: string): Fase => ({
    clave,
    nombre: NOMBRES[clave],
    estado,
    detalle,
  });

  const objetivos = Object.keys(r.traducciones).map((o) => OBJETIVOS[o] ?? o);
  return [
    lex
      ? fase("lexico", "error", plural(lex, "error"))
      : fase("lexico", "ok", `${r.tokens.length} tokens`),
    sin
      ? fase("sintactico", "error", plural(sin, "error"))
      : fase("sintactico", lex ? "pendiente" : "ok", lex ? "sin analizar" : "0 errores"),
    bloqueado
      ? fase("semantico", "pendiente", "sin analizar")
      : sem
        ? fase("semantico", "error", plural(sem, "error"))
        : fase("semantico", "ok", advertencias ? `tipos OK · ${advertencias} advert.` : "tipos OK"),
    r.exitosa && objetivos.length
      ? fase("traduccion", "ok", objetivos.join(" · "))
      : fase("traduccion", "pendiente", "sin traducir"),
  ];
}
