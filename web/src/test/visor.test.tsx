import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { RouterProvider, createMemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { Providers } from "@/app/providers";
import { rutas } from "@/app/router";
import { useSesion } from "@/app/sesion";
import { useTema } from "@/app/tema";
import { DiagramViewer } from "@/components/DiagramViewer";
import { TablaSimbolos } from "@/components/TablaSimbolos";
import { MUESTRAS } from "@/features/estilos/muestras";
import { render } from "@testing-library/react";

import { renderizar, respuestaJson } from "./utilidades";

const SVG =
  '<svg xmlns="http://www.w3.org/2000/svg" width="200" height="80"><g class="node"><text>q0</text></g></svg>';

beforeEach(() => {
  // jsdom no implementa URL.createObjectURL (descarga de SVG)
  URL.createObjectURL = vi.fn(() => "blob:falso");
  URL.revokeObjectURL = vi.fn();
});

afterEach(() => {
  document.documentElement.classList.remove("dark");
});

describe("DiagramViewer", () => {
  it("dibuja un SVG en memoria con zoom, ajuste y descarga", async () => {
    const clic = vi.spyOn(HTMLAnchorElement.prototype, "click").mockImplementation(() => {});
    renderizar(<DiagramViewer svg={SVG} nombre="afd_identificador" testId="visor" />);
    const visor = screen.getByTestId("visor");
    expect(visor.querySelector("svg g.node")).not.toBeNull();
    for (const nombre of ["Acercar", "Alejar", "Ajustar a la vista"]) {
      await userEvent.click(within(visor).getByRole("button", { name: nombre }));
    }
    await userEvent.click(within(visor).getByRole("button", { name: "Descargar SVG" }));
    expect(URL.createObjectURL).toHaveBeenCalledTimes(1);
    expect(clic).toHaveBeenCalledTimes(1);
  });

  it("carga el SVG desde la API y, si falla, muestra el error con Reintentar", async () => {
    const fetch = vi
      .spyOn(globalThis, "fetch")
      .mockResolvedValueOnce(
        respuestaJson(
          {
            error: {
              codigo: "GRAPHVIZ_NO_DISPONIBLE",
              mensaje: "Graphviz no está instalado.",
              detalles: [],
            },
          },
          503,
        ),
      )
      .mockResolvedValueOnce(new Response(SVG, { headers: { "Content-Type": "image/svg+xml" } }));
    renderizar(
      <DiagramViewer
        url="/api/v1/automatas/identificador?formato=svg&parte=afd"
        nombre="afd"
        testId="visor"
      />,
    );
    expect(await screen.findByRole("alert")).toHaveTextContent("Graphviz no está instalado.");
    await userEvent.click(screen.getByRole("button", { name: /Reintentar/ }));
    await waitFor(() => expect(screen.getByTestId("visor").querySelector("svg")).not.toBeNull());
    expect(fetch).toHaveBeenCalledTimes(2);
  });
});

describe("TablaSimbolos", () => {
  it("lista el catálogo y marca los campos que usa la regla", () => {
    const ref = MUESTRAS.referencia;
    renderizar(<TablaSimbolos simbolos={ref.tabla_simbolos} tokens={ref.tokens} />);
    const fila = (campo: string) => screen.getByRole("rowheader", { name: campo }).closest("tr")!;
    expect(screen.getAllByRole("row")).toHaveLength(ref.tabla_simbolos.length + 1);
    expect(fila("MONTO_TX")).toHaveTextContent("Sí");
    expect(fila("PAIS_ORIGEN")).toHaveTextContent("Sí");
    expect(fila("CANAL")).toHaveTextContent("No");
  });
});

describe("router y providers", () => {
  it("una ruta inexistente muestra 'Página no encontrada' dentro del shell", async () => {
    useSesion.setState({ usuario: "hectorOding" });
    const router = createMemoryRouter(rutas, { initialEntries: ["/no-existe"] });
    render(
      <Providers>
        <RouterProvider router={router} />
      </Providers>,
    );
    expect(await screen.findByText("Página no encontrada")).toBeInTheDocument();
    expect(screen.getByRole("navigation", { name: "Navegación principal" })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Ir a Compilar regla" })).toHaveAttribute("href", "/");
    expect(router.state.location.pathname).toBe("/no-existe");
  });

  it("el tema oscuro se aplica al documento", async () => {
    useTema.setState({ tema: "oscuro" });
    render(<Providers>contenido</Providers>);
    await waitFor(() => expect(document.documentElement).toHaveClass("dark"));
    useTema.setState({ tema: "claro" });
    await waitFor(() => expect(document.documentElement).not.toHaveClass("dark"));
  });
});
