import { render, screen, waitFor } from "@testing-library/react";
import { createRef, useEffect } from "react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import type { Diagnostico } from "@/api/modelos";
import { CodeEditor, type CodeEditorHandle } from "@/components/CodeEditor";
import {
  CONFIGURACION,
  ID_LENGUAJE,
  MONARCH,
  registrarLenguaje,
} from "@/features/compilar/editor/lenguaje";
import { CATALOGO, PALABRAS_RESERVADAS } from "@/lib/catalogo";
import { TEMA_CENTINELA } from "@/styles/monaco-theme";

// Monaco no corre en jsdom: se simulan el editor y el modelo para probar la lógica propia
const falso = vi.hoisted(() => {
  const lineas = ["SI PAIS_ORIGEN == 5000 ENTONCES BLOQUEAR"];
  const modelo = {
    getLineCount: () => lineas.length,
    getLineMaxColumn: (l: number) => lineas[l - 1].length + 1,
    getWordAtPosition: ({ lineNumber, column }: { lineNumber: number; column: number }) => {
      const texto = lineas[lineNumber - 1];
      const m = [...texto.matchAll(/[A-Z_0-9]+/g)].find(
        (x) => x.index! + 1 <= column && column <= x.index! + x[0].length,
      );
      return m
        ? { word: m[0], startColumn: m.index! + 1, endColumn: m.index! + 1 + m[0].length }
        : null;
    },
    getValueInRange: (r: { startColumn: number; endColumn: number }) =>
      lineas[0].slice(r.startColumn - 1, r.endColumn - 1),
  };
  const editor = {
    seleccion: { startLineNumber: 1, startColumn: 1, endLineNumber: 1, endColumn: 1 },
    getModel: () => modelo,
    getSelection: () => editor.seleccion,
    executeEdits: vi.fn(),
    focus: vi.fn(),
    setSelection: vi.fn(),
    revealRangeInCenter: vi.fn(),
    addCommand: vi.fn(),
  };
  const monaco = {
    KeyMod: { CtrlCmd: 2048 },
    KeyCode: { Enter: 3 },
    MarkerSeverity: { Error: 8, Warning: 4 },
    editor: { setModelMarkers: vi.fn() },
  };
  return { editor, modelo, monaco };
});

vi.mock("@/features/compilar/editor/monaco", () => ({ monaco: falso.monaco }));
vi.mock("@monaco-editor/react", () => ({
  default: function EditorFalso({
    value,
    onMount,
  }: {
    value: string;
    onMount: (e: unknown) => void;
  }) {
    useEffect(() => onMount(falso.editor), [onMount]);
    return <div data-testid="monaco-falso">{value}</div>;
  },
}));

const E02: Diagnostico = {
  codigo: "SEM002",
  fase: "SEMANTICO",
  severidad: "ERROR",
  linea: 1,
  columna: 3,
  mensaje: "PAIS_ORIGEN es un texto y no puede compararse con el número 5000.",
  sugerencia: "Compare valores del mismo tipo.",
};

async function montar(props: Partial<Parameters<typeof CodeEditor>[0]> = {}) {
  const ref = createRef<CodeEditorHandle>();
  render(<CodeEditor ref={ref} valor="SI PAIS_ORIGEN == 5000 ENTONCES BLOQUEAR" {...props} />);
  await screen.findByTestId("monaco-falso");
  return ref;
}

beforeEach(() => {
  vi.clearAllMocks();
  falso.editor.seleccion = { startLineNumber: 1, startColumn: 1, endLineNumber: 1, endColumn: 1 };
});

describe("CodeEditor (Monaco simulado)", () => {
  it("marca el diagnóstico sobre la palabra completa, con su severidad y la sugerencia", async () => {
    await montar({
      diagnosticos: [
        E02,
        { ...E02, codigo: "SEM009", severidad: "ADVERTENCIA", columna: 99, sugerencia: null },
      ],
    });
    await waitFor(() => expect(falso.monaco.editor.setModelMarkers).toHaveBeenCalled());
    const [, dueno, marcas] = falso.monaco.editor.setModelMarkers.mock.calls.at(-1)!;
    expect(dueno).toBe("centinela");
    // columna base 0 → 1 en Monaco; PAIS_ORIGEN ocupa las columnas 4 a 14
    expect(marcas[0]).toMatchObject({
      startColumn: 4,
      endColumn: 15,
      severity: 8,
      code: "SEM002",
      source: "semantico",
    });
    expect(marcas[0].message).toBe(`${E02.mensaje}\n${E02.sugerencia}`);
    // una columna fuera de la línea se ajusta al final y marca al menos un carácter
    expect(marcas[1]).toMatchObject({
      severity: 4,
      startColumn: 41,
      endColumn: 42,
      message: E02.mensaje,
    });
  });

  it("Ctrl+Enter dentro del editor llama a onCompilar", async () => {
    const onCompilar = vi.fn();
    await montar({ onCompilar });
    await waitFor(() => expect(falso.editor.addCommand).toHaveBeenCalled());
    const [atajo, accion] = falso.editor.addCommand.mock.calls[0];
    expect(atajo).toBe(2048 | 3);
    accion();
    expect(onCompilar).toHaveBeenCalledTimes(1);
  });

  it("el constructor inserta en el cursor y separa con un espacio si hace falta", async () => {
    const ref = await montar();
    falso.editor.seleccion = {
      startLineNumber: 1,
      startColumn: 15,
      endLineNumber: 1,
      endColumn: 15,
    }; // tras PAIS_ORIGEN
    ref.current!.insertar("Y");
    expect(falso.editor.executeEdits).toHaveBeenLastCalledWith("constructor-visual", [
      expect.objectContaining({ text: " Y " }),
    ]);
    falso.editor.seleccion = {
      startLineNumber: 1,
      startColumn: 16,
      endLineNumber: 1,
      endColumn: 16,
    }; // tras un espacio
    ref.current!.insertar("NO");
    expect(falso.editor.executeEdits).toHaveBeenLastCalledWith("constructor-visual", [
      expect.objectContaining({ text: "NO " }),
    ]);
    expect(falso.editor.focus).toHaveBeenCalled();
  });

  it("irA selecciona el token (columna base 0) y lo muestra", async () => {
    const ref = await montar();
    ref.current!.irA(1, 3, 11);
    const rango = { startLineNumber: 1, startColumn: 4, endLineNumber: 1, endColumn: 15 };
    expect(falso.editor.setSelection).toHaveBeenCalledWith(rango);
    expect(falso.editor.revealRangeInCenter).toHaveBeenCalledWith(rango);
    ref.current!.enfocar();
    expect(falso.editor.focus).toHaveBeenCalled();
  });
});

describe("lenguaje centinela de Monaco", () => {
  it("se registra una sola vez y autocompleta campos del catálogo y palabras reservadas", () => {
    let proveedor:
      | {
          provideCompletionItems: (
            m: unknown,
            p: unknown,
          ) => { suggestions: { label: string; detail: string }[] };
        }
      | undefined;
    const languages = {
      register: vi.fn(),
      setMonarchTokensProvider: vi.fn(),
      setLanguageConfiguration: vi.fn(),
      registerCompletionItemProvider: vi.fn((_id, p) => (proveedor = p)),
      CompletionItemKind: { Field: 3, Keyword: 17 },
    };
    const monacoFalso = { languages } as never;
    registrarLenguaje(monacoFalso);
    registrarLenguaje(monacoFalso);
    expect(languages.register).toHaveBeenCalledTimes(1);
    expect(languages.register).toHaveBeenCalledWith({ id: ID_LENGUAJE, extensions: [".cnl"] });
    expect(languages.setMonarchTokensProvider).toHaveBeenCalledWith(ID_LENGUAJE, MONARCH);
    expect(languages.setLanguageConfiguration).toHaveBeenCalledWith(ID_LENGUAJE, CONFIGURACION);

    const modelo = { getWordUntilPosition: () => ({ startColumn: 4, endColumn: 6 }) };
    const { suggestions } = proveedor!.provideCompletionItems(modelo, { lineNumber: 1, column: 6 });
    const etiquetas = suggestions.map((s) => s.label);
    expect(etiquetas).toEqual([...CATALOGO.map((c) => c.identificador), ...PALABRAS_RESERVADAS]);
    expect(suggestions.find((s) => s.label === "MONTO_TX")?.detail).toBe("NUMERICO");
  });

  it("las acciones se resaltan aparte de las palabras reservadas y el tema usa los colores del diseño", () => {
    expect(MONARCH.keywords).not.toContain("BLOQUEAR");
    expect(MONARCH.acciones).toEqual(["BLOQUEAR", "REVISAR", "PERMITIR"]);
    expect(TEMA_CENTINELA.colors["editor.background"]).toBe("#0F1726");
    expect(TEMA_CENTINELA.rules.find((r) => r.token === "keyword")?.foreground).toBe("C792EA");
  });
});
