/** Resaltado ligero de T-SQL, Python y JSON para CodeBlock (sin cargar Monaco). */

export type Lenguaje = "sql" | "python" | "json" | "texto";
export type ClaseResaltado = "clave" | "cadena" | "numero" | "comentario" | "propiedad" | null;

export interface Segmento {
  texto: string;
  clase: ClaseResaltado;
}

interface Patron {
  regex: RegExp;
  clase: ClaseResaltado | ((coincidencia: string, resto: string) => ClaseResaltado);
}

const PALABRAS_SQL = new Set(
  "CREATE OR ALTER VIEW AS SELECT CASE WHEN THEN ELSE END FROM WHERE AND NOT IN IS NULL CAST FLOAT ON JOIN".split(
    " ",
  ),
);
const PALABRAS_PY = new Set(
  "def return if elif else and or not in is True False None from import lambda for".split(" "),
);

const PATRONES: Record<Exclude<Lenguaje, "texto">, Patron[]> = {
  sql: [
    { regex: /^--[^\n]*/, clase: "comentario" },
    { regex: /^N?'(?:[^']|'')*'/, clase: "cadena" },
    { regex: /^\d+(?:\.\d+)?/, clase: "numero" },
    { regex: /^[A-Za-z_][A-Za-z0-9_]*/, clase: (p) => (PALABRAS_SQL.has(p) ? "clave" : null) },
  ],
  python: [
    { regex: /^#[^\n]*/, clase: "comentario" },
    { regex: /^(?:'(?:[^'\\\n]|\\.)*'|"(?:[^"\\\n]|\\.)*")/, clase: "cadena" },
    { regex: /^\d+(?:\.\d+)?/, clase: "numero" },
    { regex: /^[A-Za-z_][A-Za-z0-9_]*/, clase: (p) => (PALABRAS_PY.has(p) ? "clave" : null) },
  ],
  json: [
    {
      regex: /^"(?:[^"\\]|\\.)*"/,
      clase: (_p, resto) => (/^\s*:/.test(resto) ? "propiedad" : "cadena"),
    },
    { regex: /^-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?/, clase: "numero" },
    { regex: /^(?:true|false|null)\b/, clase: "clave" },
  ],
};

export function resaltar(codigo: string, lenguaje: Lenguaje): Segmento[] {
  if (lenguaje === "texto") return [{ texto: codigo, clase: null }];
  const patrones = PATRONES[lenguaje];
  const segmentos: Segmento[] = [];
  let i = 0;
  const agregar = (texto: string, clase: ClaseResaltado) => {
    const ultimo = segmentos[segmentos.length - 1];
    if (ultimo && ultimo.clase === clase) ultimo.texto += texto;
    else segmentos.push({ texto, clase });
  };
  while (i < codigo.length) {
    const resto = codigo.slice(i);
    let avance = 0;
    for (const { regex, clase } of patrones) {
      const m = regex.exec(resto);
      if (m) {
        const texto = m[0];
        agregar(
          texto,
          typeof clase === "function" ? clase(texto, resto.slice(texto.length)) : clase,
        );
        avance = texto.length;
        break;
      }
    }
    if (!avance) {
      agregar(codigo[i], null);
      avance = 1;
    }
    i += avance;
  }
  return segmentos;
}
