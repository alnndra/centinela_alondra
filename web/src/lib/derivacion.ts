/** Formas sentenciales de la derivación: ["PROGRAMA ⇒ REGLA", "⇒ CABECERA SI …"] →
 * [["PROGRAMA"], ["REGLA"], ["CABECERA", "SI", …]]. */
export function formasSentenciales(pasos: string[]): string[][] {
  const formas: string[][] = [];
  pasos.forEach((paso, i) => {
    const partes = paso.split("⇒").map((p) => p.trim());
    if (i === 0 && partes[0]) formas.push(partes[0].split(/\s+/));
    const derecha = partes[partes.length - 1];
    if (derecha) formas.push(derecha.split(/\s+/));
  });
  return formas;
}
