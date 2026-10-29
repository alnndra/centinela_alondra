import { clsx, type ClassValue } from "clsx";
import { extendTailwindMerge } from "tailwind-merge";

// Sin esto, tailwind-merge confunde los tamaños propios (text-meta, text-kpi…) con colores
// y descarta uno de los dos al combinar clases.
const twMerge = extendTailwindMerge({
  extend: {
    classGroups: {
      "font-size": [{ text: ["meta", "cuerpo", "destacado", "subtitulo", "titulo", "kpi"] }],
    },
  },
});

export function cn(...clases: ClassValue[]): string {
  return twMerge(clsx(clases));
}

// "es" usa coma decimal como el prototipo ("1,4 ms"); "es-PE" usaría punto
const MILISEGUNDOS = new Intl.NumberFormat("es", {
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
});
const ENTERO = new Intl.NumberFormat("es");

const SUBMILISEGUNDO = new Intl.NumberFormat("es", {
  minimumFractionDigits: 1,
  maximumFractionDigits: 3,
});

/** 1.4 → "1,4 ms", como el prototipo; bajo 1 ms se ven hasta 3 decimales ("0,004 ms"). */
export function formatoMs(ms: number): string {
  return `${(ms > 0 && ms < 1 ? SUBMILISEGUNDO : MILISEGUNDOS).format(ms)} ms`;
}

/** 1 → "1 error", 2 → "2 errores". */
export function errores(n: number): string {
  return `${n} ${n === 1 ? "error" : "errores"}`;
}

export function formatoEntero(n: number): string {
  return ENTERO.format(n);
}

export function formatoFecha(iso: string | null | undefined): string {
  if (!iso) return "—";
  const fecha = new Date(iso.endsWith("Z") ? iso : `${iso}Z`);
  return fecha.toLocaleString("es-PE", { dateStyle: "short", timeStyle: "short" });
}

/** Descarga un texto o blob como archivo desde el navegador. */
export function descargar(contenido: BlobPart, nombre: string, tipo: string): void {
  const url = URL.createObjectURL(new Blob([contenido], { type: tipo }));
  const enlace = document.createElement("a");
  enlace.href = url;
  enlace.download = nombre;
  enlace.click();
  URL.revokeObjectURL(url);
}
