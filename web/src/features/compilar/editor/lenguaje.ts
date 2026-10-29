/** Lenguaje Monaco "centinela": los tokens son los de grammar/AntifraudeLexer.g4. */
import type * as Monaco from "monaco-editor/esm/vs/editor/editor.api";

import { ACCIONES, CATALOGO, PALABRAS_RESERVADAS } from "@/lib/catalogo";

export const ID_LENGUAJE = "centinela";

const PALABRAS = PALABRAS_RESERVADAS.filter((p) => !(ACCIONES as readonly string[]).includes(p));

export const MONARCH: Monaco.languages.IMonarchLanguage = {
  defaultToken: "invalid",
  keywords: PALABRAS,
  acciones: [...ACCIONES],
  tokenizer: {
    root: [
      // COMENTARIO, misma ER que AntifraudeLexer.g4. Monarch aplica cada regla anclada en la
      // posición actual, así que no hay retroceso cuadrático (falso positivo de S8786).
      [/#[^\r\n]*/, "comment"], // NOSONAR
      [/'[^'\r\n]*'/, "string"], // CADENA
      [/'[^'\r\n]*$/, "string.invalid"], // cadena sin cerrar → LEX002
      [/\d+(\.\d+)?/, "number"], // NUMERO
      [
        /[A-Z_][A-Z0-9_]*/,
        {
          cases: {
            "@keywords": "keyword",
            "@acciones": "keyword.accion",
            "@default": "identifier",
          },
        },
      ],
      [/>=|<=|==|!=|>|<|[+\-*/]/, "operator"], // OP_RELACIONAL, OP_SUMA, OP_MULT
      [/[()[\],:]/, "delimiter"], // PAR, COR, COMA, DOS_PUNTOS
      [/[ \t\r\n]+/, "white"], // ESPACIO
      [/./, "invalid"], // ERROR_LEXICO
    ],
  },
};

export const CONFIGURACION: Monaco.languages.LanguageConfiguration = {
  comments: { lineComment: "#" },
  brackets: [
    ["(", ")"],
    ["[", "]"],
  ],
  autoClosingPairs: [
    { open: "(", close: ")" },
    { open: "[", close: "]" },
    { open: "'", close: "'", notIn: ["string", "comment"] },
  ],
};

function sugerencias(
  monaco: typeof Monaco,
  rango: Monaco.IRange,
): Monaco.languages.CompletionItem[] {
  const campos = CATALOGO.map((c) => ({
    label: c.identificador,
    kind: monaco.languages.CompletionItemKind.Field,
    detail: c.tipo,
    documentation: `${c.descripcion}. Dominio: ${c.dominio}.`,
    insertText: c.identificador,
    range: rango,
  }));
  const palabras = PALABRAS_RESERVADAS.map((p) => ({
    label: p,
    kind: monaco.languages.CompletionItemKind.Keyword,
    detail: "palabra reservada",
    insertText: p,
    range: rango,
  }));
  return [...campos, ...palabras];
}

let registrado = false;

export function registrarLenguaje(monaco: typeof Monaco): void {
  if (registrado) return;
  registrado = true;
  monaco.languages.register({ id: ID_LENGUAJE, extensions: [".cnl"] });
  monaco.languages.setMonarchTokensProvider(ID_LENGUAJE, MONARCH);
  monaco.languages.setLanguageConfiguration(ID_LENGUAJE, CONFIGURACION);
  monaco.languages.registerCompletionItemProvider(ID_LENGUAJE, {
    provideCompletionItems: (modelo, posicion) => {
      const palabra = modelo.getWordUntilPosition(posicion);
      const rango = {
        startLineNumber: posicion.lineNumber,
        endLineNumber: posicion.lineNumber,
        startColumn: palabra.startColumn,
        endColumn: palabra.endColumn,
      };
      return { suggestions: sugerencias(monaco, rango) };
    },
  });
}
