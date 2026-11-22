import { create } from "zustand";
import { createJSONStorage, persist } from "zustand/middleware";

/**
 * Acceso de demostración para un solo usuario. Es solo de presentación: corre en el
 * navegador, así que las credenciales viajan en el JavaScript y no protegen la API.
 */
const USUARIO_DEMO = "hectorOding";
const CLAVE_DEMO = "centralsoft26";

export const CLAVE_SESION = "centinela-sesion";

interface EstadoSesion {
  usuario: string | null;
  /** Devuelve true si las credenciales son correctas y abre la sesión. */
  iniciar: (usuario: string, clave: string) => boolean;
  cerrar: () => void;
}

export const useSesion = create<EstadoSesion>()(
  persist(
    (set) => ({
      usuario: null,
      iniciar: (usuario, clave) => {
        const correcto = usuario.trim() === USUARIO_DEMO && clave === CLAVE_DEMO;
        if (correcto) set({ usuario: USUARIO_DEMO });
        return correcto;
      },
      cerrar: () => set({ usuario: null }),
    }),
    // sessionStorage: al cerrar la pestaña hay que volver a entrar
    { name: CLAVE_SESION, storage: createJSONStorage(() => sessionStorage) },
  ),
);
