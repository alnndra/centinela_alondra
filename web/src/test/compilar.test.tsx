import { act, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { forwardRef } from "react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import type { CodeEditorProps } from "@/components/CodeEditor";
import CompilarPage from "@/features/compilar/CompilarPage";
import { GuardarReglaDialog } from "@/features/compilar/GuardarReglaDialog";
import { nombreDeclarado, prepararFragmento, useEditor } from "@/features/compilar/store";
import { MUESTRAS } from "@/features/estilos/muestras";

import { renderizar, respuestaJson } from "./utilidades";

// Monaco no funciona en jsdom: el editor se sustituye por un textarea con la misma API
vi.mock("@/components/CodeEditor", () => ({
  CodeEditor: forwardRef<unknown, CodeEditorProps>(function Editor(
    { valor, onCambiar, diagnosticos = [] },
    ref,
  ) {
    void ref; // el textarea no necesita insertar ni irA
    return (
      <div data-testid="editor">
        <textarea aria-label="Editor" value={valor} onChange={(e) => onCambiar?.(e.target.value)} />
        <output data-testid="marcadores">{diagnosticos.map((d) => d.codigo).join(",")}</output>
      </div>
    );
  }),
}));

const REF = { ...MUESTRAS.referencia, compilacion_id: 7 };
const REGLA = {
  id: 3,
  nombre: "Monto atipico extranjero",
  codigo_fuente: "",
  estado: "COMPILADA",
  prioridad: 1,
  accion: "BLOQUEAR",
  version: 1,
  sql_generado: null,
  python_generado: null,
  ast_json: null,
  creado_por: "analista",
  creado_en: null,
  actualizado_en: null,
};
const E02 = MUESTRAS.casos.E02;

function resultadoE02(validacion: boolean) {
  return {
    ...REF,
    codigo_fuente: E02,
    exitosa: false,
    traducciones: {},
    diagnosticos: MUESTRAS.diagnosticosCasos.E02,
    compilacion_id: validacion ? null : 8,
  };
}

/** API simulada: /compilar responde según el código y los objetivos. */
function simularApi() {
  return vi.spyOn(globalThis, "fetch").mockImplementation(async (url, init) => {
    const ruta = String(url);
    if (ruta.endsWith("/gramatica")) return respuestaJson(MUESTRAS.gramatica);
    if (ruta.endsWith("/reglas") && init?.method === "POST")
      return respuestaJson({
        ...REGLA,
        ...JSON.parse(String(init.body)),
        id: 3,
        estado: "COMPILADA",
      });
    if (ruta.endsWith("/reglas/3/activar"))
      return respuestaJson({ ...REGLA, id: 3, estado: "ACTIVA" });
    if (ruta.includes("/automatas"))
      return respuestaJson(
        { error: { codigo: "X", mensaje: "sin autómatas en la prueba", detalles: [] } },
        503,
      );
    const cuerpo = JSON.parse(String(init?.body ?? "{}")) as {
      codigo: string;
      objetivos?: string[];
    };
    const validacion = Array.isArray(cuerpo.objetivos) && cuerpo.objetivos.length === 0;
    if (cuerpo.codigo === E02) return respuestaJson(resultadoE02(validacion));
    return respuestaJson({
      ...REF,
      codigo_fuente: cuerpo.codigo,
      ...(validacion ? { traducciones: {}, compilacion_id: null } : {}),
    });
  });
}

beforeEach(() => {
  sessionStorage.clear();
  useEditor.setState({
    codigo: REF.codigo_fuente,
    archivo: "reglas.cnl",
    reglaId: null,
    resultado: null,
  });
});

describe("store del editor", () => {
  it("propone el nombre declarado en REGLA '...'", () => {
    expect(nombreDeclarado(REF.codigo_fuente)).toBe("Monto atipico extranjero");
    expect(nombreDeclarado("SI MONTO_TX > 1 ENTONCES BLOQUEAR")).toBe("");
  });

  it("en un editor vacío el constructor empieza la regla con SI", () => {
    expect(prepararFragmento("", "MONTO_TX > 5000")).toBe("SI MONTO_TX > 5000");
    expect(prepararFragmento("# comentario\n", "MONTO_TX > 5000")).toBe("SI MONTO_TX > 5000");
    expect(prepararFragmento("SI MONTO_TX > 1", "Y")).toBe("Y");
  });
});

describe("GuardarReglaDialog", () => {
  it("al abrirse enfoca el nombre y propone el declarado en REGLA '...'", async () => {
    renderizar(<GuardarReglaDialog abierto onAbierto={() => {}} />);
    const campo = await screen.findByRole("textbox", { name: "Nombre de la regla" });
    await waitFor(() => expect(campo).toHaveFocus());
    expect(campo).toHaveValue("Monto atipico extranjero");
  });
});

describe("Compilar regla", () => {
  it("compila la referencia: stepper en verde, T-SQL con la vista, KPIs y PDF", async () => {
    simularApi();
    renderizar(<CompilarPage />);
    expect(screen.getByText("Aún no hay traducción")).toBeInTheDocument();
    await userEvent.click(screen.getByTestId("btn-compilar"));

    expect(await screen.findByTestId("codigo-sql")).toHaveTextContent("dsl.v_decision_antifraude");
    const stepper = screen.getByTestId("stepper");
    expect(
      within(stepper)
        .getAllByRole("listitem")
        .map((li) => li.dataset.estado),
    ).toEqual(["ok", "ok", "ok", "ok"]);
    expect(screen.getByTestId("kpi-errores")).toHaveTextContent("0");
    expect(screen.getByTestId("kpi-reglas")).toHaveTextContent("1");
    expect(screen.getByTestId("btn-pdf")).toHaveAttribute(
      "href",
      "/api/v1/reportes/compilacion/7.pdf",
    );
    expect(screen.getByText("Compilación exitosa")).toBeInTheDocument();
  });

  it("con E02 la validación en vivo marca el editor y Compilar muestra los diagnósticos en B", async () => {
    const fetch = simularApi();
    renderizar(<CompilarPage />);
    const editor = screen.getByLabelText("Editor");
    await userEvent.clear(editor);
    await userEvent.type(editor, E02);

    await waitFor(() => expect(screen.getByTestId("marcadores")).toHaveTextContent("SEM002"), {
      timeout: 2000,
    });
    const validaciones = fetch.mock.calls.filter(([, init]) =>
      String(init?.body).includes('"objetivos":[]'),
    );
    expect(validaciones.length).toBeGreaterThan(0);
    // el debounce evita una petición por tecla
    expect(validaciones.length).toBeLessThan(E02.length / 2);

    await userEvent.click(screen.getByTestId("btn-compilar"));
    const diagnosticos = await screen.findByTestId("diagnosticos");
    expect(diagnosticos).toHaveTextContent("SEM002");
    expect(diagnosticos).toHaveTextContent("PAIS_ORIGEN");
    expect(screen.getByTestId("kpi-errores")).toHaveTextContent("1");
    expect(screen.getByRole("button", { name: /Activar regla/ })).toBeDisabled();
    expect(
      within(screen.getByTestId("stepper")).getByRole("button", { name: /Semántico/ }),
    ).toBeInTheDocument();
  });

  it("Activar sin haber guardado pide el nombre, guarda la regla y la activa", async () => {
    const fetch = simularApi();
    renderizar(<CompilarPage />);
    await userEvent.click(screen.getByTestId("btn-compilar"));
    await screen.findByTestId("codigo-sql");
    await userEvent.click(screen.getByRole("button", { name: /Activar regla/ }));
    const campo = await screen.findByRole("textbox", { name: "Nombre de la regla" });
    expect(campo).toHaveValue("Monto atipico extranjero");
    await userEvent.click(screen.getByRole("button", { name: "Guardar" }));
    await waitFor(() =>
      expect(fetch.mock.calls.some(([u]) => String(u).endsWith("/reglas/3/activar"))).toBe(true),
    );
    const creacion = fetch.mock.calls.find(
      ([u, i]) => String(u).endsWith("/reglas") && i?.method === "POST",
    );
    expect(JSON.parse(String(creacion?.[1]?.body))).toMatchObject({
      nombre: "Monto atipico extranjero",
    });
    expect(useEditor.getState().reglaId).toBe(3);
    expect(await screen.findByRole("button", { name: /Guardar versión/ })).toBeInTheDocument();
  });

  it("avisa cuando el código cambió después de compilar", async () => {
    simularApi();
    renderizar(<CompilarPage />);
    await userEvent.click(screen.getByTestId("btn-compilar"));
    await screen.findByTestId("codigo-sql");
    await userEvent.type(screen.getByLabelText("Editor"), " ");
    expect(screen.getByText(/El código cambió/)).toBeInTheDocument();
  });

  it("Ctrl+Enter compila desde cualquier parte de la pantalla", async () => {
    const fetch = simularApi();
    renderizar(<CompilarPage />);
    await act(async () => {
      window.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", ctrlKey: true }));
    });
    await screen.findByTestId("codigo-sql");
    const completas = fetch.mock.calls.filter(
      ([url, init]) =>
        String(url).endsWith("/compilar") && !String(init?.body).includes('"objetivos":[]'),
    );
    expect(completas).toHaveLength(1);
  });

  it("varios Ctrl+Enter a la vez compilan una sola vez", async () => {
    const fetch = simularApi();
    renderizar(<CompilarPage />);
    await act(async () => {
      for (let i = 0; i < 3; i++) {
        window.dispatchEvent(new KeyboardEvent("keydown", { key: "Enter", ctrlKey: true }));
      }
    });
    await screen.findByTestId("codigo-sql");
    const completas = fetch.mock.calls.filter(
      ([url, init]) =>
        String(url).endsWith("/compilar") && !String(init?.body).includes('"objetivos":[]'),
    );
    expect(completas).toHaveLength(1);
  });
});
