/** Alias legibles de los esquemas generados desde el OpenAPI (types.ts) y los que la API
 * devuelve como JSON libre (autómatas y gramática). */
import type { components } from "./types";

type Esquemas = components["schemas"];

export type ResultadoCompilacion = Esquemas["ResultadoCompilacion"];
export type Token = Esquemas["TokenSchema"];
export type Diagnostico = Esquemas["DiagnosticoSchema"];
export type Simbolo = Esquemas["SimboloSchema"];
export type NodoArbol = Esquemas["NodoArbolSchema"];
export type Regla = Esquemas["ReglaSchema"];
export type ReglaCrear = Esquemas["ReglaCrear"];
export type ReglaActualizar = Esquemas["ReglaActualizar"];
export type EstadoRegla = Esquemas["EstadoRegla"];
export type AutomataResumen = Esquemas["AutomataResumen"];
export type SimulacionCadena = Esquemas["SimulacionCadena"];
export type PasoSimulacion = Esquemas["PasoSchema"];
export type ResumenSimulacion = Esquemas["ResumenSimulacionSchema"];
export type Metricas = Esquemas["MetricasSchema"];
export type Objetivo = Esquemas["CompilarPeticion"]["objetivos"][number];

export type Severidad = "ERROR" | "ADVERTENCIA";
export type Fase = "LEXICO" | "SINTACTICO" | "SEMANTICO";
export type Accion = "BLOQUEAR" | "REVISAR" | "PERMITIR";

export interface ClaseSimbolo {
  nombre: string;
  etiqueta: string;
}

export interface Transicion {
  origen: string;
  simbolo: string;
  destino: string;
}

export interface DatosAutomataParte {
  tipo: "AFND" | "AFD";
  estados: string[];
  inicial: string;
  aceptacion: string[];
  clases: ClaseSimbolo[];
  transiciones: Transicion[];
}

export interface FilaDelta {
  estado: string;
  tipo: string;
  inicial: boolean;
  aceptacion: boolean;
  destinos: (string | null)[];
}

export interface DatosAutomata {
  id: string;
  nombre: string;
  er: string;
  afnd: DatosAutomataParte | null;
  afd: DatosAutomataParte;
  tabla_delta: { columnas: ClaseSimbolo[]; filas: FilaDelta[] };
}

export interface Produccion {
  cabeza: string;
  alternativas: string[][];
  texto: string;
}

export interface Gramatica {
  V: string[];
  T: string[];
  P: Produccion[];
  S: string;
}

export interface ErrorApi {
  codigo: string;
  mensaje: string;
  detalles: unknown[];
}
