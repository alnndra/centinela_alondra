import { forwardRef, lazy, Suspense } from "react";

import type { Diagnostico } from "@/api/modelos";

export interface CodeEditorProps {
  valor: string;
  onCambiar?: (valor: string) => void;
  /** Se muestran como subrayado rojo (error) o ámbar (advertencia) con el mensaje al pasar el mouse. */
  diagnosticos?: Diagnostico[];
  /** Ctrl+Enter dentro del editor. */
  onCompilar?: () => void;
  soloLectura?: boolean;
  alto?: number;
  etiqueta?: string;
}

export interface CodeEditorHandle {
  /** Inserta un fragmento DSL en el cursor (constructor visual). */
  insertar: (fragmento: string) => void;
  /** Selecciona y muestra un rango (clic en un token o en un diagnóstico); columna base 0. */
  irA: (linea: number, columna: number, longitud?: number) => void;
  enfocar: () => void;
}

// Monaco pesa ~3 MB: solo se descarga en las pantallas que muestran el editor.
const EditorMonaco = lazy(() => import("./editor/EditorMonaco"));

/** Editor Monaco con el lenguaje `centinela` (resaltado, autocompletado y marcadores). */
export const CodeEditor = forwardRef<CodeEditorHandle, CodeEditorProps>(
  function CodeEditor(props, ref) {
    const alto = props.alto ?? 230;
    return (
      <div
        data-testid="editor"
        className="overflow-hidden bg-editor-bg"
        style={{ minHeight: alto }}
      >
        <Suspense
          fallback={
            <pre
              className="m-0 whitespace-pre-wrap p-3 pl-12 font-mono text-[12.5px] text-editor-text"
              style={{ height: alto }}
            >
              {props.valor}
            </pre>
          }
        >
          <EditorMonaco ref={ref} {...props} />
        </Suspense>
      </div>
    );
  },
);
