export const MAX_BYTES = 1024 * 1024;

/** Valida un archivo de reglas: extensión .cnl y tamaño ≤ 1 MB. Devuelve el mensaje de error o null. */
export function validarArchivo(archivo: File, maxBytes = MAX_BYTES): string | null {
  if (!archivo.name.toLowerCase().endsWith(".cnl")) {
    return `"${archivo.name}" no es un archivo de reglas: use la extensión .cnl.`;
  }
  if (archivo.size > maxBytes) return `"${archivo.name}" supera el máximo de 1 MB.`;
  return null;
}
