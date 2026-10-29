import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import type { CompilacionResumen, FilaMuestra, Regla } from "@/api/modelos";
import DashboardPage from "@/features/dashboard/DashboardPage";
import ReglasPage from "@/features/reglas/ReglasPage";
import ReportesPage from "@/features/reportes/ReportesPage";
import SimulacionPage from "@/features/simulacion/SimulacionPage";
import { esHoy, fechaLocal, histograma, porDia } from "@/lib/graficos";
import { errores } from "@/lib/utils";

import { renderizar, respuestaJson } from "./utilidades";

const AHORA = new Date().toISOString().replace("Z", "");

function regla(id: number, estado: Regla["estado"], nombre: string): Regla {
  return {
    id, nombre, estado, codigo_fuente: `REGLA '${nombre}': SI MONTO_TX > ${id} ENTONCES BLOQUEAR`,
    prioridad: id, accion: "BLOQUEAR", version: 1, sql_generado: "CREATE OR ALTER VIEW dsl.v_decision_antifraude AS SELECT 1;",
    python_generado: null, ast_json: null, creado_por: "analista", creado_en: AHORA, actualizado_en: null,
  }; // prettier-ignore
}

function compilacion(
  id: number,
  exitosa: boolean,
  regla_id: number | null = null,
): CompilacionResumen {
  return {
    id, regla_id, exitosa, objetivo: "sql,python,json", tiempo_ms: id / 2, creado_en: AHORA,
    codigo_fuente: "SI", errores: exitosa ? 0 : 1, advertencias: 0, codigos: exitosa ? [] : ["SEM002"],
  }; // prettier-ignore
}

const REGLAS = [
  regla(1, "ACTIVA", "Monto alto"),
  regla(2, "BORRADOR", "Con error"),
  regla(3, "COMPILADA", "Lista"),
];

function fila(tx_id: number, decision: FilaMuestra["decision"]): FilaMuestra {
  return {
    tx_id, monto_tx: 6000, promedio_30d: 1000, moneda: "PEN", pais_origen: "VE", canal: "WEB", hora_tx: 3,
    intentos_1h: 1, score_dispositivo: 80, es_tarjeta_nueva: false, es_internacional: true, es_fraude_simulado: decision === "BLOQUEAR",
    decision, regla_id: decision === "BLOQUEAR" ? 1 : null, regla: decision === "BLOQUEAR" ? "Monto alto" : null,
  }; // prettier-ignore
}

function simularApi() {
  return vi.spyOn(globalThis, "fetch").mockImplementation(async (url, init) => {
    const ruta = String(url);
    const id = /\/reglas\/(\d+)/.exec(ruta)?.[1];
    if (id && ruta.endsWith("/activar"))
      return respuestaJson({ ...REGLAS[Number(id) - 1], estado: "ACTIVA" });
    if (id && init?.method === "DELETE")
      return respuestaJson({ ...REGLAS[Number(id) - 1], estado: "INACTIVA" });
    if (ruta.includes("/reglas?estado=ACTIVA"))
      return respuestaJson(REGLAS.filter((r) => r.estado === "ACTIVA"));
    if (ruta.endsWith("/reglas")) return respuestaJson(REGLAS);
    if (ruta.includes("/compilaciones")) {
      const porRegla = /regla_id=(\d+)/.exec(ruta);
      return respuestaJson(
        porRegla
          ? [compilacion(9, true, 1), compilacion(8, false, 1)]
          : [compilacion(3, true), compilacion(2, false, 1), compilacion(1, true)],
      );
    }
    if (ruta.endsWith("/dashboard/metricas"))
      return respuestaJson({
        compilaciones: { total: 3, exitosas: 2, con_error: 1 },
        errores_por_fase: { LEXICO: 0, SINTACTICO: 0, SEMANTICO: 1 },
        errores_por_codigo: { SEM002: 1 },
        decisiones: { BLOQUEAR: 120, REVISAR: 30, PERMITIR: 850 },
        simulacion_id: "abc",
        simulacion_fecha: "2026-01-01T12:00:00", // anterior a los cambios de las reglas
        latencia_compilacion_ms: { p50: 1, p95: 1.4 },
      });
    if (ruta.endsWith("/simulaciones") && init?.method === "POST")
      return respuestaJson({
        simulacion_id: "abc", n_transacciones: 1000, semilla: 42, reglas_activas: 1,
        decisiones: { BLOQUEAR: 120, REVISAR: 0, PERMITIR: 880 }, latencia_ms: { p50: 0.004, p95: 0.012, max: 0.1 },
        fraude: { simulado: 40, detectado: 30, no_detectado: 10, falsas_alarmas: 90 }, duracion_ms: 85.2,
        muestra: [fila(5, "BLOQUEAR"), fila(7, "PERMITIR")],
      }); // prettier-ignore
    return respuestaJson(
      { error: { codigo: "NO_ENCONTRADO", mensaje: "no simulado", detalles: [] } },
      404,
    );
  });
}

describe("utilidades de gráficas", () => {
  it("histograma con contenedores de ancho redondo que suman todo", () => {
    const h = histograma([0.4, 1.2, 1.9, 6.3, 9.9]);
    expect(h[0].inicio).toBe(0);
    expect(h.reduce((s, c) => s + c.cantidad, 0)).toBe(5);
    expect(h[1].fin - h[1].inicio).toBe(1);
  });

  it("agrupa por día local y rellena los días sin actividad", () => {
    const dias = porDia([
      { creado_en: "2026-10-27T15:00:00", exitosa: true },
      { creado_en: "2026-10-29T15:00:00", exitosa: false },
    ]);
    expect(dias.map((d) => [d.ok, d.error])).toEqual([
      [1, 0],
      [0, 0],
      [0, 1],
    ]);
    expect(esHoy(AHORA)).toBe(true);
  });

  it("respeta la zona horaria solo si está al final de la fecha", () => {
    expect(fechaLocal("2026-10-29T12:00:00").toISOString()).toBe("2026-10-29T12:00:00.000Z");
    expect(fechaLocal("2026-10-29T12:00:00Z").toISOString()).toBe("2026-10-29T12:00:00.000Z");
    expect(fechaLocal("2026-10-29T12:00:00-05:00").toISOString()).toBe("2026-10-29T17:00:00.000Z");
  });

  it("plural de errores", () => {
    expect(errores(1)).toBe("1 error");
    expect(errores(2)).toBe("2 errores");
  });
});

describe("Reglas", () => {
  it("lista, filtra por estado y abre el detalle con su historial", async () => {
    const fetch = simularApi();
    renderizar(<ReglasPage />);
    const tabla = await screen.findByTestId("tabla-reglas");
    await waitFor(() => expect(within(tabla).getAllByRole("row")).toHaveLength(4));
    expect(within(tabla).getByRole("button", { name: /Desactivar/ })).toBeInTheDocument();
    expect(
      within(tabla)
        .getAllByRole("button", { name: /Activar/ })
        .find((b) => b.textContent?.includes("Activar") && !b.textContent.includes("Des")),
    ).toBeDefined();

    await userEvent.click(within(tabla).getByText("Monto alto"));
    expect(await screen.findByText("Historial de compilaciones")).toBeInTheDocument();
    expect(await screen.findByText("1 error")).toBeInTheDocument();
    expect(screen.getByRole("link", { name: "Descargar PDF de la compilación 9" })).toHaveAttribute(
      "href",
      "/api/v1/reportes/compilacion/9.pdf",
    );

    await userEvent.click(screen.getByRole("button", { name: "Activas" }));
    await waitFor(() =>
      expect(fetch.mock.calls.some(([u]) => String(u).includes("/reglas?estado=ACTIVA"))).toBe(
        true,
      ),
    );
  });

  it("desactivar pide confirmación", async () => {
    const fetch = simularApi();
    renderizar(<ReglasPage />);
    await userEvent.click(await screen.findByRole("button", { name: /Desactivar/ }));
    expect(screen.getByRole("alertdialog")).toHaveTextContent('¿Desactivar "Monto alto"?');
    expect(fetch.mock.calls.some(([, init]) => init?.method === "DELETE")).toBe(false);
  });
});

describe("Reglas: activar y desactivar", () => {
  it("al confirmar, activa una regla compilada y desactiva una activa", async () => {
    const fetch = simularApi();
    renderizar(<ReglasPage />);
    const tabla = await screen.findByTestId("tabla-reglas");
    const fila = async (nombre: string) => (await within(tabla).findByText(nombre)).closest("tr")!;

    await userEvent.click(within(await fila("Lista")).getByRole("button", { name: /^Activar$/ }));
    await userEvent.click(
      within(screen.getByRole("alertdialog")).getByRole("button", { name: "Activar" }),
    );
    await waitFor(() =>
      expect(fetch.mock.calls.some(([u]) => String(u).endsWith("/reglas/3/activar"))).toBe(true),
    );
    // la lista se vuelve a pedir para mostrar el estado nuevo
    const listas = () => fetch.mock.calls.filter(([u]) => /\/reglas(\?|$)/.test(String(u))).length;
    await waitFor(() => expect(listas()).toBeGreaterThan(1));

    await userEvent.click(
      within(await fila("Monto alto")).getByRole("button", { name: /Desactivar/ }),
    );
    await userEvent.click(
      within(screen.getByRole("alertdialog")).getByRole("button", { name: "Desactivar" }),
    );
    await waitFor(() =>
      expect(
        fetch.mock.calls.some(
          ([u, i]) => String(u).endsWith("/reglas/1") && i?.method === "DELETE",
        ),
      ).toBe(true),
    );
    const tras = listas();
    await waitFor(() => expect(listas()).toBeGreaterThanOrEqual(tras));
  });
});

describe("Simulación", () => {
  it("ejecuta y muestra KPIs y la muestra con la regla aplicada", async () => {
    simularApi();
    renderizar(<SimulacionPage />);
    await userEvent.click(screen.getByTestId("btn-simular"));
    expect(await screen.findByTestId("kpi-bloqueadas")).toHaveTextContent("120");
    expect(screen.getByTestId("kpi-p50")).toHaveTextContent("0,004 ms");
    const muestra = screen.getByTestId("tabla-muestra");
    expect(within(muestra).getByText("Monto alto")).toBeInTheDocument();
    expect(within(muestra).getByText(/ninguna/)).toBeInTheDocument();
  });
});

describe("Dashboard", () => {
  it("muestra los KPIs y cada gráfica tiene su vista en tabla", async () => {
    const fetch = simularApi();
    renderizar(<DashboardPage />);
    await waitFor(() => expect(screen.getByTestId("kpi-exitosas")).toHaveTextContent("66,7 %"));
    expect(screen.getByTestId("kpi-reglas-activas")).toHaveTextContent("1");
    expect(screen.getByTestId("kpi-compilaciones-hoy")).toHaveTextContent("3");
    const decisiones = screen
      .getByRole("heading", { name: "Decisiones de la última simulación" })
      .closest("section")!;
    await userEvent.click(within(decisiones).getByRole("button", { name: /Ver como tabla/ }));
    expect(within(decisiones).getByRole("table")).toHaveTextContent("BLOQUEAR");
    expect(within(decisiones).getByRole("table")).toHaveTextContent("12 %");
    // las reglas cambiaron después de esa simulación: se avisa y se ofrece volver a simular
    expect(within(decisiones).getByRole("status")).toHaveTextContent(
      "Las reglas cambiaron después de esta simulación",
    );
    expect(within(decisiones).getByRole("link", { name: /Volver a simular/ })).toHaveAttribute(
      "href",
      "/simulacion",
    );
    const llamadas = () =>
      fetch.mock.calls.filter(([u]) => String(u).endsWith("/dashboard/metricas")).length;
    const antes = llamadas();
    await userEvent.click(screen.getByRole("button", { name: /Actualizar/ }));
    await waitFor(() => expect(llamadas()).toBeGreaterThan(antes));
  });
});

describe("Reportes", () => {
  it("lista las compilaciones con su PDF", async () => {
    simularApi();
    renderizar(<ReportesPage />);
    const tabla = await screen.findByTestId("tabla-reportes");
    await waitFor(() => expect(within(tabla).getAllByRole("row")).toHaveLength(4));
    expect(within(tabla).getByText("Monto alto")).toBeInTheDocument();
    expect(within(tabla).getAllByText("Compilación suelta")).toHaveLength(2);
    expect(screen.getByRole("link", { name: "Descargar PDF de la compilación 3" })).toHaveAttribute(
      "href",
      "/api/v1/reportes/compilacion/3.pdf",
    );
  });
});
