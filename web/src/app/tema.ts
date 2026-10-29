import { create } from "zustand";
import { persist } from "zustand/middleware";

export type Tema = "claro" | "oscuro";

interface EstadoTema {
  tema: Tema;
  alternar: () => void;
}

function temaDelSistema(): Tema {
  return typeof window !== "undefined" &&
    window.matchMedia?.("(prefers-color-scheme: dark)").matches
    ? "oscuro"
    : "claro";
}

export function aplicarTema(tema: Tema): void {
  document.documentElement.classList.toggle("dark", tema === "oscuro");
}

export const useTema = create<EstadoTema>()(
  persist(
    (set, get) => ({
      tema: temaDelSistema(),
      alternar: () => set({ tema: get().tema === "oscuro" ? "claro" : "oscuro" }),
    }),
    { name: "centinela-tema" },
  ),
);
