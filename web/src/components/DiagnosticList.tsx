import { AlertTriangle, CheckCircle2, XCircle } from "lucide-react";

import type { Diagnostico } from "@/api/modelos";
import { cn } from "@/lib/utils";

interface DiagnosticListProps {
  diagnosticos: Diagnostico[];
  /** Clic en un diagnóstico: lleva al editor a esa línea y columna. */
  onIr?: (diagnostico: Diagnostico) => void;
  className?: string;
}

export function DiagnosticList({ diagnosticos, onIr, className }: DiagnosticListProps) {
  if (!diagnosticos.length) {
    return (
      <div
        data-testid="diagnosticos"
        className={cn(
          "flex items-center gap-2 p-3.5 text-cuerpo font-semibold text-success",
          className,
        )}
      >
        <CheckCircle2 className="size-4" aria-hidden />
        Sin errores
      </div>
    );
  }
  return (
    <ul data-testid="diagnosticos" className={cn("divide-y divide-line", className)}>
      {diagnosticos.map((d, i) => {
        const esError = d.severidad === "ERROR";
        const Icono = esError ? XCircle : AlertTriangle;
        const contenido = (
          <>
            <Icono
              className={cn("mt-0.5 size-4 shrink-0", esError ? "text-danger" : "text-warning")}
              aria-label={esError ? "Error" : "Advertencia"}
            />
            <div className="min-w-0 flex-1 text-left">
              <div className="flex flex-wrap items-center gap-2">
                <span
                  className={cn(
                    "rounded-chip px-1.5 py-px font-mono text-[11px] font-medium",
                    esError ? "bg-danger-bg text-danger" : "bg-warning-bg text-warning",
                  )}
                >
                  {d.codigo}
                </span>
                <span className="text-meta text-muted">
                  Línea {d.linea}, columna {d.columna}
                </span>
              </div>
              <p className="mt-1 text-cuerpo">{d.mensaje}</p>
              {d.sugerencia && <p className="mt-0.5 text-meta text-muted">{d.sugerencia}</p>}
            </div>
          </>
        );
        return (
          <li key={`${d.codigo}-${d.linea}-${d.columna}-${i}`}>
            {onIr ? (
              <button
                type="button"
                onClick={() => onIr(d)}
                className="flex w-full items-start gap-2.5 px-3.5 py-2.5 hover:bg-chip/60 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-primary"
              >
                {contenido}
              </button>
            ) : (
              <div className="flex items-start gap-2.5 px-3.5 py-2.5">{contenido}</div>
            )}
          </li>
        );
      })}
    </ul>
  );
}
