import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";

import { AppShell } from "@/app/layout/AppShell";
import { NAVEGACION } from "@/app/layout/navegacion";
import { useTema } from "@/app/tema";
import { PaginaPendiente } from "@/features/PaginaPendiente";
import { Route, Routes } from "react-router-dom";

import { renderizar } from "./utilidades";

function App() {
  return (
    <Routes>
      <Route element={<AppShell />}>
        <Route
          path="/"
          element={
            <PaginaPendiente grupo="Compilador" titulo="Compilar regla antifraude" paso={19} />
          }
        />
        <Route
          path="/reglas"
          element={<PaginaPendiente grupo="Operación" titulo="Reglas" paso={21} />}
        />
      </Route>
    </Routes>
  );
}

describe("AppShell", () => {
  it("tiene las 7 pantallas de DISENO_UI §4 en dos grupos", () => {
    renderizar(<App />);
    const nav = screen.getByRole("navigation", { name: "Navegación principal" });
    const enlaces = NAVEGACION.flatMap((g) => g.enlaces.map((e) => e.texto));
    expect(enlaces).toEqual([
      "Compilar regla",
      "Proceso interno",
      "Lenguaje y gramática",
      "Reglas",
      "Simulación",
      "Dashboard",
      "Reportes",
    ]);
    for (const texto of enlaces) expect(nav).toHaveTextContent(texto);
  });

  it("marca la pantalla activa y navega", async () => {
    renderizar(<App />);
    expect(screen.getByRole("link", { name: "Compilar regla" })).toHaveAttribute(
      "aria-current",
      "page",
    );
    expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent(
      "Compilar regla antifraude",
    );
    await userEvent.click(screen.getByRole("link", { name: "Reglas" }));
    expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent("Reglas");
    expect(screen.getByRole("link", { name: "Reglas" })).toHaveAttribute("aria-current", "page");
  });

  it("alterna el modo oscuro", async () => {
    useTema.setState({ tema: "claro" });
    renderizar(<App />);
    await userEvent.click(screen.getByRole("button", { name: "Cambiar a modo oscuro" }));
    expect(useTema.getState().tema).toBe("oscuro");
    expect(screen.getByRole("button", { name: "Cambiar a modo claro" })).toBeInTheDocument();
  });

  it("ofrece saltar al contenido", () => {
    renderizar(<App />);
    expect(screen.getByRole("link", { name: "Saltar al contenido" })).toHaveAttribute(
      "href",
      "#contenido",
    );
  });
});
