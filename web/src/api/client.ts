/** Cliente HTTP tipado de la API (/api/v1). Todos los errores llegan como ApiError. */
import type {
  AutomataResumen,
  CompilacionResumen,
  DatosAutomata,
  ErrorApi,
  Gramatica,
  Metricas,
  Objetivo,
  Regla,
  ReglaActualizar,
  ReglaCrear,
  ResultadoCompilacion,
  ResumenSimulacion,
  SimulacionCadena,
} from "./modelos";

export const API_URL: string = import.meta.env.VITE_API_URL ?? "/api/v1";

export class ApiError extends Error {
  constructor(
    readonly estado: number,
    readonly codigo: string,
    mensaje: string,
    readonly detalles: unknown[] = [],
  ) {
    super(mensaje);
    this.name = "ApiError";
  }
}

async function errorDesde(respuesta: Response): Promise<ApiError> {
  try {
    const cuerpo = (await respuesta.json()) as { error?: ErrorApi };
    if (cuerpo.error) {
      const { codigo, mensaje, detalles } = cuerpo.error;
      return new ApiError(respuesta.status, codigo, mensaje, detalles);
    }
  } catch {
    // cuerpo vacío o no JSON
  }
  return new ApiError(respuesta.status, "ERROR_HTTP", `La API respondió ${respuesta.status}.`);
}

async function solicitar(ruta: string, init?: RequestInit): Promise<Response> {
  let respuesta: Response;
  try {
    respuesta = await fetch(`${API_URL}${ruta}`, init);
  } catch {
    throw new ApiError(0, "SIN_CONEXION", "No se pudo conectar con la API de CENTINELA.");
  }
  if (!respuesta.ok) throw await errorDesde(respuesta);
  return respuesta;
}

async function json<T>(ruta: string, init?: RequestInit): Promise<T> {
  return (await solicitar(ruta, init)).json() as Promise<T>;
}

function enviar<T>(metodo: string, ruta: string, cuerpo?: unknown): Promise<T> {
  return json<T>(ruta, {
    method: metodo,
    headers: { "Content-Type": "application/json" },
    body: cuerpo === undefined ? undefined : JSON.stringify(cuerpo),
  });
}

export const api = {
  compilar: (codigo: string, objetivos?: Objetivo[]) =>
    enviar<ResultadoCompilacion>("POST", "/compilar", { codigo, objetivos }),
  compilarArchivo: (archivo: File) => {
    const formulario = new FormData();
    formulario.append("archivo", archivo);
    return json<ResultadoCompilacion>("/compilar/archivo", { method: "POST", body: formulario });
  },

  automatas: () => json<AutomataResumen[]>("/automatas"),
  automata: (id: string) => json<DatosAutomata>(`/automatas/${id}`),
  simularCadena: (id: string, cadena: string) =>
    enviar<SimulacionCadena>("POST", `/automatas/${id}/simular`, { cadena }),
  gramatica: () => json<Gramatica>("/gramatica"),
  texto: async (url: string) => (await solicitar(url.replace(API_URL, ""))).text(),

  compilaciones: (reglaId?: number | null, limite = 50) =>
    json<CompilacionResumen[]>(
      `/compilaciones?limite=${limite}${reglaId != null ? `&regla_id=${reglaId}` : ""}`,
    ),
  pdf: async (compilacionId: number) =>
    (await solicitar(`/reportes/compilacion/${compilacionId}.pdf`)).blob(),

  reglas: (estado?: string) => json<Regla[]>(`/reglas${estado ? `?estado=${estado}` : ""}`),
  regla: (id: number) => json<Regla>(`/reglas/${id}`),
  crearRegla: (datos: ReglaCrear) => enviar<Regla>("POST", "/reglas", datos),
  actualizarRegla: (id: number, datos: ReglaActualizar) =>
    enviar<Regla>("PUT", `/reglas/${id}`, datos),
  activarRegla: (id: number) => enviar<Regla>("POST", `/reglas/${id}/activar`),
  desactivarRegla: (id: number) => enviar<Regla>("DELETE", `/reglas/${id}`),

  simular: (n_transacciones: number, semilla: number) =>
    enviar<ResumenSimulacion>("POST", "/simulaciones", { n_transacciones, semilla }),
  metricas: () => json<Metricas>("/dashboard/metricas"),
};

/** URLs de recursos que el navegador descarga o dibuja directamente. */
export const urls = {
  automataSvg: (id: string, parte: "afnd" | "afd" | "ambos") =>
    `${API_URL}/automatas/${id}?formato=svg&parte=${parte}`,
  arbolSvg: (compilacionId: number, tipo: "sintactico" | "semantico") =>
    `${API_URL}/arboles/${compilacionId}/${tipo}.svg`,
  pdf: (compilacionId: number) => `${API_URL}/reportes/compilacion/${compilacionId}.pdf`,
};
