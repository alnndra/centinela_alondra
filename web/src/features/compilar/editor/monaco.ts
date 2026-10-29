/** Monaco empaquetado localmente (sin CDN): núcleo del editor, su worker, el lenguaje y el tema. */
import { loader } from "@monaco-editor/react";
import "monaco-editor/esm/vs/editor/editor.all.js";
import * as monaco from "monaco-editor/esm/vs/editor/editor.api";
import EditorWorker from "monaco-editor/esm/vs/editor/editor.worker?worker";

import { TEMA_CENTINELA } from "@/styles/monaco-theme";

import { registrarLenguaje } from "./lenguaje";

self.MonacoEnvironment = { getWorker: () => new EditorWorker() };

loader.config({ monaco });
registrarLenguaje(monaco);
monaco.editor.defineTheme("centinela-dark", TEMA_CENTINELA);

export { monaco };
