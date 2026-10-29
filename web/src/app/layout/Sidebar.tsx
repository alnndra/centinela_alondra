import { Moon, Sun } from "lucide-react";
import { NavLink } from "react-router-dom";

import { useTema } from "@/app/tema";
import { cn } from "@/lib/utils";

import { NAVEGACION } from "./navegacion";

/** Barra lateral fija de 220 px; bajo 1024 px se colapsa a íconos. */
export function Sidebar() {
  const { tema, alternar } = useTema();
  const oscuro = tema === "oscuro";
  return (
    <aside className="sticky top-0 flex h-screen w-16 shrink-0 flex-col gap-1 bg-sidebar px-2.5 py-4.5 text-sidebar-fg lg:w-sidebar lg:px-3.5">
      <div className="mb-4.5 flex items-center gap-2.5 px-1.5 lg:mx-1.5 lg:px-0">
        <span
          className="grid size-[30px] shrink-0 place-items-center rounded-control bg-white text-[15px] font-extrabold text-[#1F3864]"
          aria-hidden
        >
          C
        </span>
        <span className="hidden text-subtitulo font-bold tracking-[.5px] lg:inline">CENTINELA</span>
      </div>
      <nav aria-label="Navegación principal" className="flex flex-col gap-1">
        {NAVEGACION.map(({ grupo, enlaces }) => (
          <div key={grupo} className="flex flex-col gap-1">
            <p className="mx-2.5 mb-1.5 mt-4 hidden text-[10.5px] uppercase tracking-[1px] text-[#8FA2C7] lg:block">
              {grupo}
            </p>
            <div className="my-2 border-t border-white/10 lg:hidden" aria-hidden />
            {enlaces.map(({ a, texto, icono: Icono, fin }) => (
              <NavLink
                key={a}
                to={a}
                end={fin}
                title={texto}
                className={({ isActive }) =>
                  cn(
                    "flex items-center justify-center gap-2.5 rounded-control px-2.5 py-[9px] text-cuerpo transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white/70 lg:justify-start",
                    isActive
                      ? "bg-white/[.12] font-semibold text-white"
                      : "text-sidebar-muted hover:bg-white/[.06] hover:text-white",
                  )
                }
              >
                <Icono className="size-4 shrink-0" aria-hidden />
                <span className="sr-only lg:not-sr-only">{texto}</span>
              </NavLink>
            ))}
          </div>
        ))}
      </nav>
      <div className="mt-auto flex flex-col gap-2 border-t border-white/[.12] pt-2.5">
        <button
          type="button"
          onClick={alternar}
          aria-label={oscuro ? "Cambiar a modo claro" : "Cambiar a modo oscuro"}
          className="flex items-center justify-center gap-2.5 rounded-control px-2.5 py-2 text-meta text-sidebar-muted hover:bg-white/[.06] hover:text-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white/70 lg:justify-start"
        >
          {oscuro ? (
            <Sun className="size-4" aria-hidden />
          ) : (
            <Moon className="size-4" aria-hidden />
          )}
          <span className="hidden lg:inline">{oscuro ? "Modo claro" : "Modo oscuro"}</span>
        </button>
        <div className="hidden px-2.5 pb-1 text-meta text-sidebar-muted lg:block">
          Analista antifraude
          <br />
          <span className="opacity-70">Prevención del Fraude</span>
        </div>
      </div>
    </aside>
  );
}
