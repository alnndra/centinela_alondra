import { LogOut, Moon, Sun } from "lucide-react";
import { useRef } from "react";
import { NavLink } from "react-router-dom";

import { useSesion } from "@/app/sesion";
import { useTema } from "@/app/tema";
import { cn } from "@/lib/utils";

import { IndicadorLiquido } from "./IndicadorLiquido";
import { NAVEGACION } from "./navegacion";

/** Barra lateral fija de 220 px; bajo 1024 px se colapsa a íconos. */
export function Sidebar() {
  const { tema, alternar } = useTema();
  const oscuro = tema === "oscuro";
  const usuario = useSesion((s) => s.usuario);
  const cerrarSesion = useSesion((s) => s.cerrar);
  const nav = useRef<HTMLElement>(null);
  return (
    <aside className="sticky top-0 flex h-screen w-16 shrink-0 flex-col gap-1 border-r border-white/10 bg-gradient-to-b from-sidebar to-sidebar/95 px-2.5 py-4.5 text-sidebar-fg shadow-[inset_-1px_0_0_rgb(255_255_255/.06)] backdrop-blur-xl lg:w-sidebar lg:px-3.5">
      <div className="mb-4.5 flex items-center gap-2.5 px-1.5 lg:mx-1.5 lg:px-0">
        <span
          className="grid size-[30px] shrink-0 place-items-center rounded-control bg-white font-display text-[16px] font-bold text-[#1F3864] shadow-[0_0_18px_rgb(125_211_252/.45)]"
          aria-hidden
        >
          C
        </span>
        <span className="hidden font-display text-subtitulo font-bold tracking-[.14em] lg:inline">
          CENTINELA
        </span>
      </div>
      <nav ref={nav} aria-label="Navegación principal" className="relative flex flex-col gap-1">
        <IndicadorLiquido nav={nav} />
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
                    "relative flex items-center justify-center gap-2.5 rounded-control px-2.5 py-[9px] text-cuerpo transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white/70 lg:justify-start",
                    isActive
                      ? "font-semibold text-white"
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
        <button
          type="button"
          onClick={cerrarSesion}
          aria-label="Cerrar sesión"
          className="flex items-center justify-center gap-2.5 rounded-control px-2.5 py-2 text-meta text-sidebar-muted hover:bg-white/[.06] hover:text-white focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-white/70 lg:justify-start"
        >
          <LogOut className="size-4" aria-hidden />
          <span className="hidden lg:inline">Cerrar sesión</span>
        </button>
        <div className="hidden px-2.5 pb-1 text-meta text-sidebar-muted lg:block">
          {usuario ?? "Analista antifraude"}
          <br />
          <span className="opacity-70">Prevención del Fraude</span>
        </div>
      </div>
    </aside>
  );
}
