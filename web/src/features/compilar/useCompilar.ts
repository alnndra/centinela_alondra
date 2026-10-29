import { useMutation, useQuery } from "@tanstack/react-query";
import { toast } from "sonner";

import { api, ApiError } from "@/api/client";
import type { ResultadoCompilacion } from "@/api/modelos";
import { useDebounce } from "@/lib/hooks";
import { errores, formatoMs } from "@/lib/utils";

import { useEditor } from "./store";

export const DEBOUNCE_MS = 400;

export function mensajeError(error: unknown): string {
  return error instanceof ApiError ? error.message : "Ocurrió un error inesperado.";
}

function avisar(r: ResultadoCompilacion) {
  if (r.exitosa) toast.success(`Regla compilada en ${formatoMs(r.tiempos_ms.total ?? 0)}`);
  else
    toast.error(
      `La regla tiene ${errores(r.diagnosticos.filter((d) => d.severidad === "ERROR").length)}`,
    );
}

/** Compilación completa (Ctrl+Enter, botón Compilar o carga de un archivo .cnl). */
export function useCompilacion() {
  const setResultado = useEditor((s) => s.setResultado);
  const setCodigo = useEditor((s) => s.setCodigo);

  const compilar = useMutation({
    mutationFn: (codigo: string) => api.compilar(codigo),
    onSuccess: (r) => {
      setResultado(r);
      avisar(r);
    },
    onError: (e) => toast.error(mensajeError(e)),
  });

  const compilarArchivo = useMutation({
    mutationFn: async (archivo: File) => ({ archivo, r: await api.compilarArchivo(archivo) }),
    onSuccess: ({ archivo, r }) => {
      setCodigo(r.codigo_fuente, archivo.name);
      setResultado(r);
      avisar(r);
    },
    onError: (e) => toast.error(mensajeError(e)),
  });

  return { compilar, compilarArchivo, enCurso: compilar.isPending || compilarArchivo.isPending };
}

/** Validación en vivo: 400 ms después de dejar de escribir, solo análisis (sin traducir ni registrar). */
export function useValidacionEnVivo(codigo: string) {
  const demorado = useDebounce(codigo, DEBOUNCE_MS);
  const consulta = useQuery({
    queryKey: ["validacion", demorado],
    queryFn: () => api.compilar(demorado, []),
    enabled: demorado.trim().length > 0,
    staleTime: Infinity,
    retry: false,
  });
  const vigente = consulta.data?.codigo_fuente === codigo ? consulta.data : undefined;
  return { validacion: vigente, validando: codigo !== demorado || consulta.isFetching };
}
