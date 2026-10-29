import Editor, { type OnMount } from "@monaco-editor/react";
import type * as Monaco from "monaco-editor/esm/vs/editor/editor.api";
import { forwardRef, useEffect, useImperativeHandle, useRef } from "react";

import type { Diagnostico } from "@/api/modelos";
import { ID_LENGUAJE } from "@/features/compilar/editor/lenguaje";
import { monaco } from "@/features/compilar/editor/monaco";

import type { CodeEditorHandle, CodeEditorProps } from "../CodeEditor";

const DUENO_MARCADORES = "centinela";

/** Rango de un diagnóstico: la palabra en la posición (columna base 0) o un carácter. */
function rangoDiagnostico(modelo: Monaco.editor.ITextModel, d: Diagnostico): Monaco.IRange {
  const linea = Math.min(Math.max(d.linea, 1), modelo.getLineCount());
  const maxColumna = modelo.getLineMaxColumn(linea);
  const inicio = Math.min(d.columna + 1, maxColumna);
  const palabra = modelo.getWordAtPosition({ lineNumber: linea, column: inicio });
  const fin =
    palabra && palabra.startColumn === inicio
      ? palabra.endColumn
      : Math.min(inicio + 1, maxColumna);
  return {
    startLineNumber: linea,
    startColumn: inicio,
    endLineNumber: linea,
    endColumn: fin > inicio ? fin : inicio + 1,
  };
}

function marcadores(
  modelo: Monaco.editor.ITextModel,
  diagnosticos: Diagnostico[],
): Monaco.editor.IMarkerData[] {
  return diagnosticos.map((d) => ({
    ...rangoDiagnostico(modelo, d),
    severity: d.severidad === "ERROR" ? monaco.MarkerSeverity.Error : monaco.MarkerSeverity.Warning,
    code: d.codigo,
    source: d.fase.toLowerCase(),
    message: d.sugerencia ? `${d.mensaje}\n${d.sugerencia}` : d.mensaje,
  }));
}

const EditorMonaco = forwardRef<CodeEditorHandle, CodeEditorProps>(function EditorMonaco(
  {
    valor,
    onCambiar,
    diagnosticos = [],
    onCompilar,
    soloLectura = false,
    alto = 230,
    etiqueta = "Editor de reglas",
  },
  ref,
) {
  const editorRef = useRef<Monaco.editor.IStandaloneCodeEditor | null>(null);
  const compilarRef = useRef(onCompilar);
  compilarRef.current = onCompilar;

  useImperativeHandle(ref, () => ({
    insertar(fragmento: string) {
      const editor = editorRef.current;
      const modelo = editor?.getModel();
      const seleccion = editor?.getSelection();
      if (!editor || !modelo || !seleccion) return;
      const anterior = modelo.getValueInRange({
        startLineNumber: seleccion.startLineNumber,
        startColumn: Math.max(1, seleccion.startColumn - 1),
        endLineNumber: seleccion.startLineNumber,
        endColumn: seleccion.startColumn,
      });
      const separador = anterior && !/\s/.test(anterior) ? " " : "";
      editor.executeEdits("constructor-visual", [
        { range: seleccion, text: `${separador}${fragmento} `, forceMoveMarkers: true },
      ]);
      editor.focus();
    },
    irA(linea: number, columna: number, longitud = 1) {
      const editor = editorRef.current;
      if (!editor) return;
      const rango = {
        startLineNumber: linea,
        startColumn: columna + 1,
        endLineNumber: linea,
        endColumn: columna + 1 + Math.max(longitud, 1),
      };
      editor.setSelection(rango);
      editor.revealRangeInCenter(rango);
      editor.focus();
    },
    enfocar() {
      editorRef.current?.focus();
    },
  }));

  const alMontar: OnMount = (editor) => {
    editorRef.current = editor;
    editor.addCommand(monaco.KeyMod.CtrlCmd | monaco.KeyCode.Enter, () => compilarRef.current?.());
  };

  useEffect(() => {
    const modelo = editorRef.current?.getModel();
    if (modelo)
      monaco.editor.setModelMarkers(modelo, DUENO_MARCADORES, marcadores(modelo, diagnosticos));
  }, [diagnosticos, valor]);

  return (
    <Editor
      height={alto}
      language={ID_LENGUAJE}
      theme="centinela-dark"
      value={valor}
      onChange={(v) => onCambiar?.(v ?? "")}
      onMount={alMontar}
      loading={<div className="h-full w-full bg-editor-bg" />}
      options={{
        readOnly: soloLectura,
        ariaLabel: etiqueta,
        fontFamily: "'JetBrains Mono', monospace",
        fontSize: 12.5,
        lineHeight: 22,
        minimap: { enabled: false },
        scrollBeyondLastLine: false,
        renderLineHighlight: soloLectura ? "none" : "line",
        padding: { top: 12, bottom: 12 },
        lineNumbersMinChars: 3,
        automaticLayout: true,
        wordWrap: "on",
        tabSize: 2,
        fixedOverflowWidgets: true,
        overviewRulerLanes: 0,
        hideCursorInOverviewRuler: true,
        scrollbar: { verticalScrollbarSize: 8, horizontalScrollbarSize: 8 },
      }}
    />
  );
});

export default EditorMonaco;
