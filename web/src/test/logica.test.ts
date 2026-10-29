import { describe, expect, it } from "vitest";

import { MUESTRAS } from "@/features/estilos/muestras";
import { validarArchivo } from "@/lib/archivos";
import { buscarCampo, OPERADORES_POR_TIPO } from "@/lib/catalogo";
import { formasSentenciales } from "@/lib/derivacion";
import { comparacion, listaEn } from "@/lib/dsl";
import { fasesDesdeResultado } from "@/lib/fases";
import { resaltar } from "@/lib/resaltado";
import { formatoMs } from "@/lib/utils";

const REF = MUESTRAS.referencia;

function conDiagnosticos(caso: "L01" | "S02" | "E02") {
  return {
    ...REF,
    exitosa: false,
    traducciones: {},
    diagnosticos: MUESTRAS.diagnosticosCasos[caso],
  };
}

describe("fasesDesdeResultado", () => {
  it("la regla de referencia pasa las 4 fases como en el prototipo", () => {
    const fases = fasesDesdeResultado(REF);
    expect(fases.map((f) => f.estado)).toEqual(["ok", "ok", "ok", "ok"]);
    expect(fases[0].detalle).toBe("21 tokens");
    expect(fases[1].detalle).toBe("0 errores");
    expect(fases[2].detalle).toBe("tipos OK");
    expect(fases[3].detalle).toBe("SQL · Python · JSON");
  });

  it("L01: error léxico y el resto sin analizar", () => {
    expect(fasesDesdeResultado(conDiagnosticos("L01")).map((f) => f.estado)).toEqual([
      "error",
      "pendiente",
      "pendiente",
      "pendiente",
    ]);
  });

  it("S02: error sintáctico", () => {
    expect(fasesDesdeResultado(conDiagnosticos("S02")).map((f) => f.estado)).toEqual([
      "ok",
      "error",
      "pendiente",
      "pendiente",
    ]);
  });

  it("E02: error semántico y sin traducción", () => {
    const fases = fasesDesdeResultado(conDiagnosticos("E02"));
    expect(fases.map((f) => f.estado)).toEqual(["ok", "ok", "error", "pendiente"]);
    expect(fases[2].detalle).toBe("1 error");
  });

  it("una advertencia no detiene la compilación", () => {
    const fases = fasesDesdeResultado({ ...REF, diagnosticos: MUESTRAS.advertencia });
    expect(fases[2]).toMatchObject({ estado: "ok", detalle: "tipos OK · 1 advert." });
  });
});

describe("resaltar", () => {
  it("separa palabras clave, cadenas, números y comentarios de T-SQL", () => {
    const segmentos = resaltar("WHEN t.x > 3 THEN N'BLOQUEAR' -- prioridad 1", "sql");
    const por = (clase: string) => segmentos.filter((s) => s.clase === clase).map((s) => s.texto);
    expect(por("clave")).toEqual(["WHEN", "THEN"]);
    expect(por("numero")).toEqual(["3"]);
    expect(por("cadena")).toEqual(["N'BLOQUEAR'"]);
    expect(por("comentario")).toEqual(["-- prioridad 1"]);
    expect(segmentos.map((s) => s.texto).join("")).toBe(
      "WHEN t.x > 3 THEN N'BLOQUEAR' -- prioridad 1",
    );
  });

  it("distingue propiedades de valores en JSON", () => {
    const segmentos = resaltar('{"nodo": "Regla", "prioridad": 1}', "json");
    expect(segmentos.filter((s) => s.clase === "propiedad").map((s) => s.texto)).toEqual([
      '"nodo"',
      '"prioridad"',
    ]);
    expect(segmentos.filter((s) => s.clase === "cadena").map((s) => s.texto)).toEqual(['"Regla"']);
  });

  it("reconstruye exactamente el Python generado", () => {
    expect(
      resaltar(REF.traducciones.python, "python")
        .map((s) => s.texto)
        .join(""),
    ).toBe(REF.traducciones.python);
  });
});

describe("constructor visual", () => {
  it("solo ofrece operadores de igualdad para cadenas y booleanos", () => {
    expect(OPERADORES_POR_TIPO.CADENA).toEqual(["==", "!="]);
    expect(OPERADORES_POR_TIPO.BOOLEANO).toEqual(["==", "!="]);
    expect(OPERADORES_POR_TIPO.NUMERICO).toContain(">=");
  });

  it("genera texto DSL con el literal del tipo del campo", () => {
    expect(comparacion(buscarCampo("MONTO_TX")!, ">", "5000")).toBe("MONTO_TX > 5000");
    expect(comparacion(buscarCampo("CANAL")!, "==", "QR")).toBe("CANAL == 'QR'");
    expect(comparacion(buscarCampo("ES_INTERNACIONAL")!, "==", "VERDADERO")).toBe(
      "ES_INTERNACIONAL == VERDADERO",
    );
    expect(listaEn(buscarCampo("PAIS_ORIGEN")!, ["VE", "NG"])).toBe("PAIS_ORIGEN EN ['VE', 'NG']");
  });
});

describe("utilidades", () => {
  it("valida extensión y tamaño de los archivos .cnl", () => {
    expect(validarArchivo(new File(["SI"], "regla.cnl"))).toBeNull();
    expect(validarArchivo(new File(["SI"], "regla.txt"))).toMatch(/\.cnl/);
    expect(validarArchivo(new File(["x".repeat(20)], "g.cnl"), 10)).toMatch(/1 MB/);
  });

  it("formatea milisegundos como el prototipo", () => {
    expect(formatoMs(1.4)).toBe("1,4 ms");
    expect(formatoMs(0.0042)).toBe("0,004 ms");
    expect(formatoMs(0)).toBe("0,0 ms");
  });

  it("reconstruye las formas sentenciales de la derivación", () => {
    const formas = formasSentenciales(["PROGRAMA ⇒ REGLA", "⇒ SI CONDICION ENTONCES ACCION"]);
    expect(formas).toEqual([["PROGRAMA"], ["REGLA"], ["SI", "CONDICION", "ENTONCES", "ACCION"]]);
  });
});
