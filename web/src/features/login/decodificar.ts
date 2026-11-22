import { useEffect, useState } from "react";

const GLIFOS = "01{}[]<>/\\|=+*#%&";

export function prefiereMenosMovimiento(): boolean {
  return (
    typeof window !== "undefined" &&
    (window.matchMedia?.("(prefers-reduced-motion: reduce)").matches ?? false)
  );
}

/**
 * Kinetic type: el texto aparece como ruido y cada carácter se «resuelve» en su turno,
 * de izquierda a derecha, igual que un analizador léxico convierte símbolos en tokens.
 * `progreso` va de 0 a 1; espacios y saltos de línea no cambian nunca.
 */
export function componer(
  texto: string,
  progreso: number,
  azar: () => number = Math.random,
): string {
  const largo = Math.max(texto.length - 1, 1);
  return Array.from(texto, (c, i) => {
    if (c === " " || c === "\n") return c;
    const umbral = 0.25 + (i / largo) * 0.75;
    return progreso >= umbral ? c : GLIFOS[Math.floor(azar() * GLIFOS.length)];
  }).join("");
}

interface Opciones {
  retardoMs?: number;
  duracionMs?: number;
}

/** Devuelve el texto en su estado animado; con «menos movimiento» devuelve el final al instante. */
export function useDecodificar(
  texto: string,
  { retardoMs = 0, duracionMs = 1400 }: Opciones = {},
): string {
  const [salida, setSalida] = useState(() =>
    prefiereMenosMovimiento() ? texto : componer(texto, 0),
  );

  useEffect(() => {
    if (prefiereMenosMovimiento()) {
      setSalida(texto);
      return;
    }
    const inicio = performance.now() + retardoMs;
    let cuadro = 0;
    const paso = (ahora: number) => {
      const progreso = Math.min((ahora - inicio) / duracionMs, 1);
      setSalida(componer(texto, Math.max(progreso, 0)));
      if (progreso < 1) cuadro = requestAnimationFrame(paso);
    };
    cuadro = requestAnimationFrame(paso);
    return () => cancelAnimationFrame(cuadro);
  }, [texto, retardoMs, duracionMs]);

  return salida;
}
