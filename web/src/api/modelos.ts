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
export type CompilacionResumen = Esquemas["CompilacionResumen"];
export type Objetivo = Esquemas["CompilarPeticion"]["objetivos"][number];

export type Severidad = "ERROR" | "ADVERTENCIA";
export type Fase = "LEXICO" | "SINTACTICO" | "SEMANTICO";
export type Accion = "BLOQUEAR" | "REVISAR" | "PERMITIR";

export interface ClaseSimbolo {
  nombre: string;
  etiqueta: string;
  /** Símbolos tal como se rotulan en el diagrama: «0-9», «A-Z, _», «.» u «otro». */
  simbolos?: string;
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
  /** Ficha del autómata: Q sin el estado de error, Σ y δ escrita como función. */
  Q?: string[];
  sigma?: string[];
  delta?: string[];
  /** Tabla «Desde | Símbolo | Hacia» de la hoja de tips: una fila por flecha del diagrama. */
  filas_transiciones?: { desde: string; simbolo: string; hacia: string }[];
  con_estado_error?: boolean;
}

export interface FilaDelta {
  estado: string;
  tipo: string;
  inicial: boolean;
  aceptacion: boolean;
  destinos: (string | null)[];
}

export interface TablaTransiciones {
  columnas: ClaseSimbolo[];
  filas: FilaDelta[];
}

export interface DatosAutomata {
  id: string;
  nombre: string;
  er: string;
  /** Token (agrupador) que reconoce; null en los autómatas de ejercicio. */
  token: string | null;
  /** Qué cadenas acepta, en palabras. */
  acepta?: string;
  /** Estado del AFD → conjunto de estados del AFND (construcción de subconjuntos, sin minimizar). */
  subconjuntos?: { estado: string; conjunto: string[] }[] | null;
  afnd: DatosAutomataParte | null;
  /** Tabla del AFND: celdas con conjuntos de estados («{q1, q2}») y columna ε. */
  tabla_afnd: TablaTransiciones | null;
  afd: DatosAutomataParte;
  tabla_delta: TablaTransiciones;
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

/** Una transacción de la muestra de /simulaciones (columnas de dbo.transaccion + decisión). */
export interface FilaMuestra {
  tx_id: number;
  monto_tx: number;
  promedio_30d: number;
  moneda: string;
  pais_origen: string;
  canal: string;
  hora_tx: number;
  intentos_1h: number;
  score_dispositivo: number;
  es_tarjeta_nueva: boolean;
  es_internacional: boolean;
  es_fraude_simulado: boolean;
  decision: Accion;
  regla_id: number | null;
  regla: string | null;
}
