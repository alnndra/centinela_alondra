import { ArrowRight, Check, Circle, Loader2, X } from "lucide-react";
import { Fragment } from "react";

import type { ClaveFase, EstadoFase, Fase } from "@/lib/fases";
import { cn, formatoMs } from "@/lib/utils";

const ESTILOS: Record<EstadoFase, { caja: string; punto: string; texto: string }> = {
  pendiente: { caja: "bg-chip text-muted", punto: "bg-line text-muted", texto: "pendiente" },
  "en-curso": {
    caja: "bg-chip text-primary",
    punto: "bg-primary text-primary-fg",
    texto: "en curso",
  },
  ok: { caja: "bg-success-bg text-success", punto: "bg-success text-card", texto: "correcto" },
  error: { caja: "bg-danger-bg text-danger", punto: "bg-danger text-card", texto: "con errores" },
};

function Icono({ estado }: { estado: EstadoFase }) {
  const clase = "size-3";
  if (estado === "ok") return <Check className={clase} strokeWidth={3} aria-hidden />;
  if (estado === "error") return <X className={clase} strokeWidth={3} aria-hidden />;
  if (estado === "en-curso") return <Loader2 className={cn(clase, "animate-spin")} aria-hidden />;
  return <Circle className="size-2" aria-hidden />;
}

interface PhaseStepperProps {
  fases: Fase[];
  totalMs?: number | null;
  /** Clic en una fase con error: lleva a sus diagnósticos. */
  onFaseError?: (fase: ClaveFase) => void;
  className?: string;
}

export function PhaseStepper({ fases, totalMs, onFaseError, className }: PhaseStepperProps) {
  return (
    <nav
      aria-label="Fases del compilador"
      aria-live="polite"
      data-testid="stepper"
      className={cn("vidrio flex flex-wrap items-center gap-2 rounded-card px-3 py-2.5", className)}
    >
      <ol className="flex flex-wrap items-center gap-2">
        {fases.map((fase, i) => {
          const estilo = ESTILOS[fase.estado];
          const contenido = (
            <>
              <span
                className={cn(
                  "grid size-[18px] shrink-0 place-items-center transition-colors duration-500",
                  // la fase en curso es una gota que cambia de forma
                  fase.estado === "en-curso" ? "animate-morph" : "rounded-full",
                  estilo.punto,
                )}
              >
                <Icono estado={fase.estado} />
              </span>
              <span>
                {fase.nombre}
                {fase.detalle && <span className="font-semibold"> · {fase.detalle}</span>}
              </span>
              <span className="sr-only">({estilo.texto})</span>
            </>
          );
          const clase = cn(
            "flex items-center gap-2 rounded-control px-2.5 py-1.5 text-meta font-semibold transition-colors duration-500",
            estilo.caja,
          );
          return (
            <Fragment key={fase.clave}>
              {i > 0 && <ArrowRight className="size-3.5 text-muted/60" aria-hidden />}
              <li data-fase={fase.clave} data-estado={fase.estado}>
                {fase.estado === "error" && onFaseError ? (
                  <button
                    type="button"
                    className={cn(clase, "hover:underline")}
                    onClick={() => onFaseError(fase.clave)}
                    title="Ver diagnósticos"
                  >
                    {contenido}
                  </button>
                ) : (
                  <div className={clase}>{contenido}</div>
                )}
              </li>
            </Fragment>
          );
        })}
      </ol>
      {totalMs != null && (
        <span className="ml-auto text-meta text-muted">Total {formatoMs(totalMs)}</span>
      )}
    </nav>
  );
}
