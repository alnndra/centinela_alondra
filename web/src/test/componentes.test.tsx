import { fireEvent, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { AutomataPanel } from "@/components/AutomataPanel";
import { DataTable } from "@/components/DataTable";
import { DerivationView } from "@/components/DerivationView";
import { DiagnosticList } from "@/components/DiagnosticList";
import { FileDropzone } from "@/components/FileDropzone";
import { PhaseStepper } from "@/components/PhaseStepper";
import { RuleBuilder } from "@/components/RuleBuilder";
import { StatusBadge } from "@/components/StatusBadge";
import { TokenTable } from "@/components/TokenTable";
import { MUESTRAS } from "@/features/estilos/muestras";
import { fasesDesdeResultado } from "@/lib/fases";

import { renderizar, respuestaJson } from "./utilidades";

const REF = MUESTRAS.referencia;

describe("PhaseStepper", () => {
  it("anuncia las fases y permite ir a los diagnósticos de la fase con error", async () => {
    const onFaseError = vi.fn();
    const fases = fasesDesdeResultado({
      ...REF,
      exitosa: false,
      traducciones: {},
      diagnosticos: MUESTRAS.diagnosticosCasos.E02,
    });
    renderizar(<PhaseStepper fases={fases} onFaseError={onFaseError} />);
    const stepper = screen.getByTestId("stepper");
    expect(stepper).toHaveAttribute("aria-live", "polite");
    expect(within(stepper).getByText(/tokens/)).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: /Semántico/ }));
    expect(onFaseError).toHaveBeenCalledWith("semantico");
  });

  it("muestra el tiempo total con coma decimal", () => {
    renderizar(<PhaseStepper fases={fasesDesdeResultado(REF)} totalMs={1.4} />);
    expect(screen.getByText("Total 1,4 ms")).toBeInTheDocument();
  });
});

describe("DiagnosticList", () => {
  it("vacía muestra 'Sin errores'", () => {
    renderizar(<DiagnosticList diagnosticos={[]} />);
    expect(screen.getByTestId("diagnosticos")).toHaveTextContent("Sin errores");
  });

  it("muestra código, posición, mensaje y sugerencia; el clic lleva al editor", async () => {
    const onIr = vi.fn();
    const [e02] = MUESTRAS.diagnosticosCasos.E02;
    renderizar(<DiagnosticList diagnosticos={[e02]} onIr={onIr} />);
    expect(screen.getByText("SEM002")).toBeInTheDocument();
    expect(screen.getByText(`Línea ${e02.linea}, columna ${e02.columna}`)).toBeInTheDocument();
    expect(screen.getByText(e02.mensaje)).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button"));
    expect(onIr).toHaveBeenCalledWith(e02);
  });
});

describe("TokenTable", () => {
  it("lista los 21 tokens de la referencia, filtra por token y selecciona con el teclado", async () => {
    const onSeleccionar = vi.fn();
    renderizar(<TokenTable tokens={REF.tokens} onSeleccionar={onSeleccionar} />);
    const tabla = screen.getByTestId("tabla-tokens");
    expect(within(tabla).getAllByRole("row")).toHaveLength(22);
    await userEvent.selectOptions(screen.getByLabelText("Filtrar por token"), "IDENTIFICADOR");
    const filas = within(tabla).getAllByRole("row").slice(1);
    expect(filas.map((f) => within(f).getAllByRole("cell")[1].textContent)).toEqual([
      "MONTO_TX",
      "PROMEDIO_30D",
      "PAIS_ORIGEN",
    ]);
    filas[0].focus();
    await userEvent.keyboard("{Enter}");
    expect(onSeleccionar).toHaveBeenCalledWith(expect.objectContaining({ lexema: "MONTO_TX" }));
  });
});

describe("RuleBuilder", () => {
  it("las acciones y conectores insertan su texto DSL", async () => {
    const onInsertar = vi.fn();
    renderizar(<RuleBuilder onInsertar={onInsertar} />);
    await userEvent.click(screen.getByRole("button", { name: /\+?Y$/ }));
    await userEvent.click(screen.getByRole("button", { name: "BLOQUEAR" }));
    expect(onInsertar.mock.calls).toEqual([["Y"], ["ENTONCES BLOQUEAR"]]);
  });

  it("la comparación solo ofrece operadores válidos para el tipo del campo", async () => {
    const onInsertar = vi.fn();
    renderizar(<RuleBuilder onInsertar={onInsertar} />);
    await userEvent.click(screen.getByRole("button", { name: /Comparación/ }));
    expect(screen.getByRole("button", { name: ">=" })).toBeInTheDocument();
    await userEvent.selectOptions(screen.getByLabelText("Campo"), "CANAL");
    expect(screen.queryByRole("button", { name: ">=" })).not.toBeInTheDocument();
    expect(screen.getByRole("button", { name: "!=" })).toBeInTheDocument();
    await userEvent.selectOptions(screen.getByLabelText(/Valor/), "QR");
    await userEvent.click(screen.getByRole("button", { name: "Insertar comparación" }));
    expect(onInsertar).toHaveBeenCalledWith("CANAL == 'QR'");
  });
});

describe("FileDropzone", () => {
  it("rechaza archivos que no son .cnl y acepta los válidos", async () => {
    const onArchivo = vi.fn();
    renderizar(<FileDropzone onArchivo={onArchivo} />);
    const entrada = screen.getByTestId("input-archivo");
    fireEvent.change(entrada, { target: { files: [new File(["x"], "reglas.txt")] } });
    expect(screen.getByText(/no es un archivo de reglas/)).toBeInTheDocument();
    expect(onArchivo).not.toHaveBeenCalled();
    const valido = new File(["SI MONTO_TX > 1 ENTONCES BLOQUEAR"], "reglas.cnl");
    fireEvent.change(entrada, { target: { files: [valido] } });
    expect(onArchivo).toHaveBeenCalledWith(valido);
    expect(screen.getByText("reglas.cnl")).toBeInTheDocument();
  });
});

describe("DataTable", () => {
  const filas = Array.from({ length: 12 }, (_, i) => ({
    id: i + 1,
    nombre: `Regla ${String(i + 1).padStart(2, "0")}`,
  }));
  const columnas = [
    { clave: "nombre", titulo: "Nombre", valor: (f: { nombre: string }) => f.nombre },
  ];

  it("pagina, busca y ordena", async () => {
    renderizar(
      <DataTable
        columnas={columnas}
        filas={filas}
        claveFila={(f) => f.id}
        busqueda="Buscar"
        tamPagina={5}
        testId="t"
      />,
    );
    const cuerpo = () => within(screen.getByTestId("t")).getAllByRole("row").slice(1);
    expect(cuerpo()).toHaveLength(5);
    expect(screen.getByText("Página 1 de 3")).toBeInTheDocument();
    await userEvent.click(screen.getByRole("button", { name: /Nombre/ }));
    await userEvent.click(screen.getByRole("button", { name: /Nombre/ }));
    expect(cuerpo()[0]).toHaveTextContent("Regla 12");
    await userEvent.type(screen.getByPlaceholderText("Buscar"), "07");
    expect(cuerpo()).toHaveLength(1);
  });

  it("muestra el error con Reintentar", async () => {
    const onReintentar = vi.fn();
    renderizar(
      <DataTable
        columnas={columnas}
        filas={[] as typeof filas}
        claveFila={(f) => f.id}
        error="Sin conexión"
        onReintentar={onReintentar}
      />,
    );
    expect(screen.getByRole("alert")).toHaveTextContent("Sin conexión");
    await userEvent.click(screen.getByRole("button", { name: /Reintentar/ }));
    expect(onReintentar).toHaveBeenCalled();
  });
});

describe("StatusBadge y DerivationView", () => {
  it("el estado lleva texto además del color", () => {
    renderizar(<StatusBadge estado="ACTIVA" />);
    expect(screen.getByText("Activa")).toBeInTheDocument();
  });

  it("resalta el no terminal que se expande en cada forma", () => {
    renderizar(<DerivationView pasos={REF.derivacion} noTerminales={MUESTRAS.gramatica.V} />);
    const actuales = document.querySelectorAll('[aria-current="step"]');
    expect(actuales[0]).toHaveTextContent("PROGRAMA");
    expect(actuales[1]).toHaveTextContent("REGLA");
    expect(actuales.length).toBe(REF.derivacion.length); // la última forma ya no tiene no terminales
  });
});

describe("AutomataPanel", () => {
  it("muestra la tabla δ y simula una cadena con la API", async () => {
    const datos = {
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
      tabla_delta: {
        columnas: [{ nombre: "letra", etiqueta: "letra" }],
        filas: [
          { estado: "q0", tipo: "Inicial", inicial: true, aceptacion: false, destinos: ["q1"] },
        ],
      },
    };
    const simulacion = {
      cadena: "AB",
      aceptada: true,
      estados: ["q0", "q1", "q1"],
      pasos: [
        { desde: "q0", caracter: "A", clase: "letra", hacia: "q1" },
        { desde: "q1", caracter: "B", clase: "letra", hacia: "q1" },
      ],
      motivo: "termina en un estado de aceptación.",
    };
    vi.spyOn(globalThis, "fetch").mockImplementation(async (url) =>
      respuestaJson(String(url).endsWith("/simular") ? simulacion : datos),
    );
    renderizar(<AutomataPanel automataId="identificador" vistaInicial="delta" />);
    expect(await screen.findByText("Inicial")).toBeInTheDocument();
    expect(screen.getByRole("tab", { name: "AFND" })).toBeDisabled();
    await userEvent.click(screen.getByRole("tab", { name: "Simular cadena" }));
    const entrada = screen.getByLabelText("Cadena a simular");
    await userEvent.clear(entrada);
    await userEvent.type(entrada, "AB");
    await userEvent.click(screen.getByRole("button", { name: /Simular/ }));
    await waitFor(() => expect(screen.getByText("Acepta")).toBeInTheDocument(), { timeout: 3000 });
  });

  it("muestra la ficha del AFD como en el curso: Q, Σ, δ y qué acepta", async () => {
    const datos = {
      id: "solo_numeros",
      nombre: "SOLO_NUMEROS",
      er: "[0-9]+",
      token: null,
      acepta: "Acepta una cadena de uno o más dígitos (0-9).",
      afnd: null,
      tabla_afnd: null,
      afd: {
        tipo: "AFD",
        estados: ["q0", "q1", "qe"],
        inicial: "q0",
        aceptacion: ["q1"],
        clases: [],
        transiciones: [],
        Q: ["q0", "q1"],
        sigma: ["0-9"],
        delta: ["δ(q0, 0-9) = q1", "δ(q1, 0-9) = q1"],
        filas_transiciones: [
          { desde: "q0", simbolo: "0, 1, 2, …, 9", hacia: "q1" },
          { desde: "q1", simbolo: "0, 1, 2, …, 9", hacia: "q1" },
        ],
        con_estado_error: true,
      },
      tabla_delta: { columnas: [], filas: [] },
    };
    vi.spyOn(globalThis, "fetch").mockImplementation(async (url) =>
      String(url).includes("formato=svg")
        ? new Response("<svg></svg>", { headers: { "Content-Type": "image/svg+xml" } })
        : respuestaJson(datos),
    );
    renderizar(<AutomataPanel automataId="solo_numeros" />);
    const ficha = await screen.findByTestId("ficha-afd");
    expect(ficha).toHaveTextContent("Q = {q0, q1}");
    expect(ficha).toHaveTextContent("AFD de la ER: [0-9]+");
    expect(ficha).toHaveTextContent("Σ = {0-9}");
    expect(ficha).toHaveTextContent("q0(no aceptación)");
    expect(ficha).toHaveTextContent("q1(aceptación)");
    const filas = within(ficha).getAllByRole("row");
    expect(filas[1]).toHaveTextContent("q00, 1, 2, …, 9q1");
    expect(ficha).toHaveTextContent("Acepta una cadena de uno o más dígitos");
    expect(ficha).toHaveTextContent("qe");
    expect(screen.getByRole("tab", { name: "AFND → AFD" })).toBeDisabled();
  });
});
