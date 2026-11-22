import type { ReactNode } from "react";

import { Skeleton } from "@/components/ui/skeleton";
import { cn } from "@/lib/utils";

export type Tono = "default" | "success" | "warning" | "danger";

const TONOS: Record<Tono, string> = {
  default: "text-text",
  success: "text-success",
  warning: "text-warning",
  danger: "text-danger",
};

interface KpiTileProps {
  etiqueta: string;
  valor: ReactNode;
  tono?: Tono;
  detalle?: ReactNode;
  cargando?: boolean;
  testId?: string;
  className?: string;
}

export function KpiTile({
  etiqueta,
  valor,
  tono = "default",
  detalle,
  cargando = false,
  testId,
  className,
}: KpiTileProps) {
  return (
    <div className={cn("vidrio min-w-0 rounded-[10px] px-3 py-2", className)} data-testid={testId}>
      <p className="truncate text-[11px] text-muted">{etiqueta}</p>
      {cargando ? (
        <Skeleton className="mt-1 h-7 w-16" />
      ) : (
        <p
          className={cn(
            "mt-0.5 truncate font-display text-kpi font-bold tabular-nums",
            TONOS[tono],
          )}
        >
          {valor}
        </p>
      )}
      {detalle && !cargando && <p className="truncate text-[11px] text-muted">{detalle}</p>}
    </div>
  );
}
