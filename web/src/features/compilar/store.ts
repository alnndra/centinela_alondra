import { create } from "zustand";
import { createJSONStorage, persist } from "zustand/middleware";

import type { ResultadoCompilacion } from "@/api/modelos";

export const REGLA_INICIAL = `# Bloquear montos atípicos desde países de alto riesgo
REGLA 'Monto atipico extranjero' PRIORIDAD 1:
  SI MONTO_TX > PROMEDIO_30D * 3
    Y PAIS_ORIGEN EN ['VE', 'NG']
  ENTONCES BLOQUEAR
`;

interface EstadoEditor {
  codigo: string;
  archivo: string;
  /** Regla guardada que se está editando (Guardar la actualiza en vez de crear otra). */
  reglaId: number | null;
  /** Última compilación completa (con traducción y registrada). */
  resultado: ResultadoCompilacion | null;
  setCodigo: (codigo: string, archivo?: string) => void;
  setResultado: (resultado: ResultadoCompilacion | null) => void;
  setReglaId: (id: number | null) => void;
  nueva: () => void;
}

/** Estado del editor (Zustand): sobrevive al cambio de pantalla y a recargar la pestaña. */
export const useEditor = create<EstadoEditor>()(
  persist(
    (set) => ({
      codigo: REGLA_INICIAL,
      archivo: "reglas.cnl",
      reglaId: null,
      resultado: null,
      setCodigo: (codigo, archivo) => set((s) => ({ codigo, archivo: archivo ?? s.archivo })),
      setResultado: (resultado) => set({ resultado }),
      setReglaId: (reglaId) => set({ reglaId }),
      nueva: () => set({ codigo: "", archivo: "reglas.cnl", reglaId: null, resultado: null }),
    }),
    {
      name: "centinela-editor",
      storage: createJSONStorage(() => sessionStorage),
      // la API no expone una compilación por id: el resultado se guarda en la sesión para /proceso/:id
      partialize: ({ codigo, archivo, reglaId, resultado }) => ({
        codigo,
        archivo,
        reglaId,
        resultado,
      }),
    },
  ),
);

/** Nombre declarado en `REGLA '...'` (para proponerlo al guardar). */
export function nombreDeclarado(codigo: string): string {
  return /REGLA\s+'([^'\r\n]+)'/.exec(codigo)?.[1] ?? "";
}

/** Al insertar desde el constructor en un editor vacío, la regla empieza con SI. */
export function prepararFragmento(codigo: string, fragmento: string): string {
  const vacio = !codigo.replace(/#[^\n]*/g, "").trim();
  const comienzaRegla = /^(SI|REGLA)\b/.test(fragmento);
  return vacio && !comienzaRegla ? `SI ${fragmento}` : fragmento;
}
