/** Colores de las gráficas, validados con el script de la guía de visualización
 * (validate_palette.js): la paleta de estado de la UI no separa rojo/ámbar en claro, así que
 * las gráficas usan pasos propios de las mismas familias. Rojo y verde siguen sin separarse
 * para deuteranopía: por eso las gráficas nunca dependen solo del color (etiquetas directas,
 * leyenda con ícono y texto, trama en BLOQUEAR y línea punteada para los errores). */
import type { Accion } from "@/api/modelos";
import type { Tema } from "@/app/tema";

export interface PaletaGraficos {
  estado: Record<Accion, string>;
  ok: string;
  error: string;
  serie: string; // una sola serie de magnitud
  rejilla: string;
  eje: string;
  superficie: string;
}

const CLARO: PaletaGraficos = {
  estado: { BLOQUEAR: "#A11D1D", REVISAR: "#C98A00", PERMITIR: "#6CC070" },
  ok: "#1E7B34",
  error: "#A11D1D",
  serie: "#1F3864",
  rejilla: "#E3E8F0",
  eje: "#5B6578",
  superficie: "#FFFFFF",
};

const OSCURO: PaletaGraficos = {
  estado: { BLOQUEAR: "#D64545", REVISAR: "#B8862A", PERMITIR: "#5FB37E" },
  ok: "#5FB37E",
  error: "#D64545",
  serie: "#8FB3FF",
  rejilla: "#26314A",
  eje: "#9AA6BD",
  superficie: "#151D2E",
};

export function paleta(tema: Tema): PaletaGraficos {
  return tema === "oscuro" ? OSCURO : CLARO;
}

export interface Contenedor {
  inicio: number;
  fin: number;
  etiqueta: string;
  cantidad: number;
}

/** Histograma con ~`n` contenedores de ancho "redondo" (0,5 · 1 · 2 · 5 · 10 … ms). */
export function histograma(valores: number[], n = 10): Contenedor[] {
  if (!valores.length) return [];
  const max = Math.max(...valores);
  const crudo = max / n || 1;
  const potencia = 10 ** Math.floor(Math.log10(crudo));
  const ancho = [1, 2, 5, 10].map((m) => m * potencia).find((a) => a >= crudo) ?? crudo;
  const total = Math.max(1, Math.ceil(max / ancho + 1e-9));
  const fmt = (x: number) => x.toLocaleString("es", { maximumFractionDigits: 2 });
  const contenedores = Array.from({ length: total }, (_, i) => ({
    inicio: i * ancho,
    fin: (i + 1) * ancho,
    etiqueta: `${fmt(i * ancho)}–${fmt((i + 1) * ancho)}`,
    cantidad: 0,
  }));
  for (const v of valores) contenedores[Math.min(total - 1, Math.floor(v / ancho))].cantidad += 1;
  return contenedores;
}

export interface PuntoDia {
  dia: string; // AAAA-MM-DD local
  etiqueta: string; // dd/mm
  ok: number;
  error: number;
}

function claveDia(fecha: Date): string {
  const p = (n: number) => String(n).padStart(2, "0");
  return `${fecha.getFullYear()}-${p(fecha.getMonth() + 1)}-${p(fecha.getDate())}`;
}

/** La API guarda UTC sin zona: se marca como UTC para agrupar por el día local del analista. */
export function fechaLocal(iso: string): Date {
  // con zona explícita al final (Z o ±hh:mm) se respeta; si no, es UTC sin zona
  return new Date(/(?:[zZ]|[+-]\d\d:\d\d)$/.test(iso) ? iso : `${iso}Z`);
}

/** Compilaciones por día (ok / con error), con los días sin actividad en cero. */
export function porDia(
  compilaciones: { creado_en: string | null; exitosa: boolean }[],
): PuntoDia[] {
  const fechas = compilaciones
    .filter((c) => c.creado_en)
    .map((c) => ({ dia: fechaLocal(c.creado_en!), ok: c.exitosa }));
  if (!fechas.length) return [];
  const minimo = new Date(Math.min(...fechas.map((f) => f.dia.getTime())));
  const maximo = new Date(Math.max(...fechas.map((f) => f.dia.getTime())));
  const puntos = new Map<string, PuntoDia>();
  for (
    let d = new Date(minimo.getFullYear(), minimo.getMonth(), minimo.getDate());
    d <= maximo;
    d.setDate(d.getDate() + 1)
  ) {
    const clave = claveDia(d);
    puntos.set(clave, {
      dia: clave,
      etiqueta: `${clave.slice(8)}/${clave.slice(5, 7)}`,
      ok: 0,
      error: 0,
    });
  }
  for (const f of fechas) {
    const punto = puntos.get(claveDia(f.dia));
    if (punto) punto[f.ok ? "ok" : "error"] += 1;
  }
  return [...puntos.values()];
}

export function esHoy(iso: string | null, hoy = new Date()): boolean {
  return iso !== null && claveDia(fechaLocal(iso)) === claveDia(hoy);
}
