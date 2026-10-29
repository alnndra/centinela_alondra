import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { forwardRef } from "react";
import { describe, expect, it, vi } from "vitest";

import type { CodeEditorProps } from "@/components/CodeEditor";
import EstilosPage from "@/features/estilos/EstilosPage";
import { useTema } from "@/app/tema";

import { renderizar, respuestaJson } from "./utilidades";

// Monaco no funciona en jsdom: el editor se sustituye por un textarea con los marcadores visibles
vi.mock("@/components/CodeEditor", () => ({
  CodeEditor: forwardRef<unknown, CodeEditorProps>(function Editor(
    { valor, onCambiar, diagnosticos = [] },
    ref,
  ) {
    void ref;
    return (
      <div data-testid="editor">
        <textarea aria-label="Editor" value={valor} onChange={(e) => onCambiar?.(e.target.value)} />
        <output data-testid="marcadores">{diagnosticos.map((d) => d.codigo).join(",")}</output>
      </div>
    );
  }),
}));

function simularApi() {
  return vi.spyOn(globalThis, "fetch").mockImplementation(async (url) => {
    const ruta = String(url);
    if (ruta.endsWith("/automatas"))
      return respuestaJson([
        { id: "identificador", nombre: "IDENTIFICADOR", er: "[A-Z_][A-Z0-9_]*", tiene_afnd: true },
      ]);
    if (ruta.includes("formato=svg"))
      return new Response("<svg></svg>", { headers: { "Content-Type": "image/svg+xml" } });
    return respuestaJson({
      id: "identificador",
      nombre: "IDENTIFICADOR",
      er: "[A-Z_][A-Z0-9_]*",
      afnd: null,
      afd: {
        tipo: "AFD",
        estados: ["q0", "q1", "qe"],
        inicial: "q0",
        aceptacion: ["q1"],
        clases: [],
        transiciones: [],
      },
      tabla_delta: { columnas: [], filas: [] },
    });
  });
}

describe("Sistema de diseño (/estilos)", () => {
  it("muestra todas las secciones del catálogo de componentes", async () => {
    simularApi();
    renderizar(<EstilosPage />);
    for (const seccion of [
      "Fundamentos",
      "Botones y estados",
      "PhaseStepper",
      "Editor y constructor",
      "Resultado",
      "Proceso interno",
      "Tablas y diálogos",
    ]) {
      expect(screen.getByRole("heading", { level: 2, name: seccion })).toBeInTheDocument();
    }
    expect(screen.getAllByTestId("stepper")).toHaveLength(5);
    expect(screen.getByTestId("codigo-sql")).toHaveTextContent("dsl.v_decision_antifraude");
    expect(await screen.findByRole("tab", { name: "AFD" })).toBeInTheDocument();
  });

  it("el selector de casos lleva los diagnósticos de E02 al editor y a la lista", async () => {
    simularApi();
    renderizar(<EstilosPage />);
    await userEvent.selectOptions(screen.getByLabelText("Caso de ejemplo"), "E02");
    expect(screen.getByTestId("marcadores")).toHaveTextContent("SEM002");
    expect(screen.getAllByTestId("diagnosticos")[0]).toHaveTextContent("SEM002");
    expect(screen.getByLabelText("Editor")).toHaveValue("SI PAIS_ORIGEN == 5000 ENTONCES BLOQUEAR");
  });

  it("la tabla de reglas cambia entre datos, carga, error y vacío", async () => {
    simularApi();
    renderizar(<EstilosPage />);
    const tabla = () => screen.getByTestId("tabla-reglas");
    expect(within(tabla()).getAllByRole("row").length).toBeGreaterThan(1);
    await userEvent.click(screen.getByRole("button", { name: "error" }));
    expect(within(tabla()).getByRole("alert")).toHaveTextContent("No se pudo conectar");
    await userEvent.click(screen.getByRole("button", { name: /Reintentar/ }));
    await userEvent.click(screen.getByRole("button", { name: "vacio" }));
    expect(tabla()).toHaveTextContent("Aún no hay reglas");
    await userEvent.click(screen.getByRole("button", { name: "cargando" }));
    expect(tabla().querySelectorAll(".animate-pulse").length).toBeGreaterThan(0);
  });

  it("alterna el modo oscuro desde el encabezado", async () => {
    simularApi();
    useTema.setState({ tema: "claro" });
    renderizar(<EstilosPage />);
    await userEvent.click(screen.getByRole("button", { name: /Modo oscuro/ }));
    expect(useTema.getState().tema).toBe("oscuro");
    useTema.setState({ tema: "claro" });
  });
});
