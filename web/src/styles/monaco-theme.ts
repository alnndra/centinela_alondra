import type * as Monaco from "monaco-editor/esm/vs/editor/editor.api";

/** Tema "centinela-dark" (DISENO_UI §3, fila Editor). */
export const TEMA_CENTINELA: Monaco.editor.IStandaloneThemeData = {
  base: "vs-dark",
  inherit: true,
  rules: [
    { token: "keyword", foreground: "C792EA" },
    { token: "keyword.accion", foreground: "C792EA", fontStyle: "bold" },
    { token: "identifier", foreground: "82AAFF" },
    { token: "string", foreground: "ECC48D" },
    { token: "string.invalid", foreground: "F87171", fontStyle: "underline" },
    { token: "number", foreground: "F78C6C" },
    { token: "operator", foreground: "89DDFF" },
    { token: "delimiter", foreground: "89DDFF" },
    { token: "comment", foreground: "637777", fontStyle: "italic" },
    { token: "invalid", foreground: "F87171", fontStyle: "underline" },
  ],
  colors: {
    "editor.background": "#0F1726",
    "editor.foreground": "#D6DEEB",
    "editorLineNumber.foreground": "#4B5875",
    "editorLineNumber.activeForeground": "#9AA6BD",
    "editor.lineHighlightBackground": "#16213A",
    "editor.selectionBackground": "#2B4C8699",
    "editorCursor.foreground": "#82AAFF",
    "editorGutter.background": "#0F1726",
  },
};
