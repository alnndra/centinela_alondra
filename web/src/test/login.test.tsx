import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { RouterProvider, createMemoryRouter } from "react-router-dom";
import { beforeEach, describe, expect, it } from "vitest";

import { Providers } from "@/app/providers";
import { rutas } from "@/app/router";
import { useSesion } from "@/app/sesion";
import { componer } from "@/features/login/decodificar";

function montar(ruta: string) {
  const router = createMemoryRouter(rutas, { initialEntries: [ruta] });
  render(
    <Providers>
      <RouterProvider router={router} />
    </Providers>,
  );
  return router;
}

beforeEach(() => {
  useSesion.setState({ usuario: null });
});

describe("acceso", () => {
  it("sin sesión, cualquier pantalla lleva al acceso", async () => {
    const router = montar("/reglas");
    expect(await screen.findByRole("heading", { name: "CENTINELA" })).toBeInTheDocument();
    expect(router.state.location.pathname).toBe("/login");
  });

  it("con credenciales incorrectas avisa y no entra", async () => {
    const usuario = userEvent.setup();
    const router = montar("/login");
    await usuario.type(screen.getByLabelText("Usuario"), "otro");
    await usuario.type(screen.getByLabelText("Clave"), "mala");
    await usuario.click(screen.getByRole("button", { name: "Entrar" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("Usuario o clave incorrectos");
    expect(router.state.location.pathname).toBe("/login");
    expect(useSesion.getState().usuario).toBeNull();
  });

  it("con las credenciales correctas vuelve a la pantalla que se pidió", async () => {
    const usuario = userEvent.setup();
    const router = montar("/reglas");
    await usuario.type(await screen.findByLabelText("Usuario"), "hectorOding");
    await usuario.type(screen.getByLabelText("Clave"), "centralsoft26");
    await usuario.click(screen.getByRole("button", { name: "Entrar" }));
    expect(await screen.findByRole("navigation", { name: "Navegación principal" })).toBeVisible();
    expect(router.state.location.pathname).toBe("/reglas");
  });

  it("la clave se puede mostrar y ocultar", async () => {
    const usuario = userEvent.setup();
    montar("/login");
    const clave = screen.getByLabelText("Clave");
    expect(clave).toHaveAttribute("type", "password");
    await usuario.click(screen.getByRole("button", { name: "Mostrar clave" }));
    expect(clave).toHaveAttribute("type", "text");
  });

  it("cerrar sesión devuelve al acceso", async () => {
    const usuario = userEvent.setup();
    useSesion.setState({ usuario: "hectorOding" });
    const router = montar("/reglas");
    await usuario.click(await screen.findByRole("button", { name: "Cerrar sesión" }));
    expect(await screen.findByLabelText("Usuario")).toBeInTheDocument();
    expect(router.state.location.pathname).toBe("/login");
  });
});

describe("decodificado cinético", () => {
  it("al terminar deja el texto original y respeta espacios y saltos de línea", () => {
    expect(componer("A B\nC", 1)).toBe("A B\nC");
  });

  it("al empezar solo cambia los caracteres visibles y conserva el largo", () => {
    const ruido = componer("CENTINELA 1", 0, () => 0);
    expect(ruido).toHaveLength(11);
    expect(ruido[9]).toBe(" ");
    expect(ruido).not.toContain("C");
  });
});
