import { screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { Route, Routes } from "react-router-dom";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { useEditor } from "@/features/compilar/store";
import { MUESTRAS } from "@/features/estilos/muestras";
import LenguajePage from "@/features/lenguaje/LenguajePage";
import ProcesoPage from "@/features/proceso/ProcesoPage";
import { EJEMPLOS, TOKENS } from "@/lib/lenguaje";

import { renderizar, respuestaJson } from "./utilidades";

const REF = { ...MUESTRAS.referencia, compilacion_id: 65 };
const AUTOMATAS: [string, string | null][] = [
  ["palabra_reservada", "PALABRA_RESERVADA"],
  ["accion", "ACCION"],
  ["op_logico", "OP_LOGICO"],
  ["op_relacional", "OP_RELACIONAL"],
  ["op_aritmetico", "OP_ARITMETICO"],
  ["delimitador", "DELIMITADOR"],
  ["identificador", "IDENTIFICADOR"],
  ["numero", "NUMERO"],
  ["cadena", "CADENA"],
  ["booleano", "BOOLEANO"],
  ["solo_numeros", null],
  ["solo_minusculas", null],
  ["solo_mayusculas", null],
  ["letras", null],
];

function simularApi() {
  return vi.spyOn(globalThis, "fetch").mockImplementation(async (url) => {
    const ruta = String(url);
    if (ruta.endsWith("/gramatica")) return respuestaJson(MUESTRAS.gramatica);
    if (ruta.endsWith("/automatas"))
      return respuestaJson(
        AUTOMATAS.map(([id, token]) => ({
          id,
          nombre: id.toUpperCase(),
          er: "…",
          tiene_afnd: true,
          token,
        })),
      );
    return new Response("<svg></svg>", { headers: { "Content-Type": "image/svg+xml" } });
  });
}

function Rutas() {
  return (
    <Routes>
      <Route path="/" element={<p>Editor</p>} />
      <Route path="/proceso/:compilacionId?" element={<ProcesoPage />} />
      <Route path="/lenguaje" element={<LenguajePage />} />
    </Routes>
  );
}

beforeEach(() => {
  useEditor.setState({ codigo: "", archivo: "reglas.cnl", reglaId: null, resultado: null });
});

describe("Proceso interno", () => {
  it("sin compilación invita a compilar", () => {
    simularApi();
    renderizar(<Rutas />, { ruta: "/proceso" });
    expect(screen.getByText("Aún no hay una compilación")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Ir a Compilar regla" })).toHaveAttribute("href", "/");
  });

  it("/proceso abre la última compilación y muestra los autómatas, las 4 fases y el PDF", async () => {
    simularApi();
    useEditor.setState({ resultado: REF });
    renderizar(<Rutas />, { ruta: "/proceso" });
    expect(screen.getByRole("heading", { level: 1 })).toHaveTextContent(
      "Proceso interno · compilación 65",
    );
    const galeria = await screen.findByRole("list", { name: "Autómatas del lenguaje" });
    expect(within(galeria).getAllByRole("button")).toHaveLength(14);
    expect(screen.getByTestId("tabla-tokens")).toBeInTheDocument();
    const lenguaje = screen.getByTestId("tabla-tokens-lenguaje");
    expect(within(lenguaje).getByText("Token (agrupador)")).toBeInTheDocument();
    expect(
      within(lenguaje).getByRole("list", { name: "Lexemas de PALABRA_RESERVADA" }),
    ).toHaveTextContent("REGLAPRIORIDADSIENTONCESEN");
    expect(screen.getByTestId("btn-pdf")).toHaveAttribute(
      "href",
      "/api/v1/reportes/compilacion/65.pdf",
    );
    for (const tab of ["tab-lexico", "tab-sintactico", "tab-semantico", "tab-traduccion"]) {
      expect(screen.getByTestId(tab)).toBeInTheDocument();
    }
    await userEvent.click(screen.getByTestId("tab-traduccion"));
    expect(
      await screen.findByRole("heading", { name: "Reglas de traducción" }),
    ).toBeInTheDocument();
  });

  it("una compilación de otra sesión no se puede mostrar", () => {
    simularApi();
    useEditor.setState({ resultado: REF });
    renderizar(<Rutas />, { ruta: "/proceso/999" });
    expect(screen.getByText("Esta compilación no está en la sesión")).toBeInTheDocument();
  });
});

describe("Lenguaje y gramática", () => {
  it("muestra los tokens, la gramática y abre un ejemplo en el editor", async () => {
    simularApi();
    renderizar(<Rutas />, { ruta: "/lenguaje" });
    expect(TOKENS.map((t) => t.token)).toEqual([
      "PALABRA_RESERVADA",
      "ACCION",
      "OP_LOGICO",
      "OP_RELACIONAL",
      "OP_ARITMETICO",
      "DELIMITADOR",
      "IDENTIFICADOR",
      "NUMERO",
      "CADENA",
      "BOOLEANO",
    ]);
    // «SI» es un lexema de PALABRA_RESERVADA, no un token
    expect(TOKENS.find((t) => t.token === "SI")).toBeUndefined();
    expect(screen.getByText("IDENTIFICADOR")).toBeInTheDocument();
    for (const columna of ["Lexemas", "Notación regex", "Lenguaje"]) {
      expect(screen.getByText(columna)).toBeInTheDocument();
    }
    expect(await screen.findByText("G = (V, T, P, S)", { selector: "p" })).toBeInTheDocument();
    const botones = screen.getAllByRole("button", { name: /Abrir en el editor/ });
    expect(botones).toHaveLength(EJEMPLOS.length);
    await userEvent.click(botones[1]);
    expect(screen.getByText("Editor")).toBeInTheDocument();
    expect(useEditor.getState().codigo).toBe(EJEMPLOS[1].codigo);
    expect(useEditor.getState().archivo).toBe("V01.cnl");
  });
});
