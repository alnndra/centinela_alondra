import { Inbox } from "lucide-react";
import type { ComponentType, ReactNode } from "react";

import { cn } from "@/lib/utils";

interface EmptyStateProps {
  titulo: string;
  descripcion?: ReactNode;
  accion?: ReactNode;
  icono?: ComponentType<{ className?: string }>;
  className?: string;
}

/** Ilustración isométrica: una losa sobre la que flota el ícono (solo decorativa). */
function Plataforma({ children }: { children: ReactNode }) {
  return (
    <div className="relative grid h-[72px] w-24 place-items-center" aria-hidden>
      <svg viewBox="0 0 96 72" className="absolute inset-0 size-full text-primary">
        <polygon points="8,44 48,64 48,72 8,52" fill="currentColor" fillOpacity=".16" />
        <polygon points="88,44 48,64 48,72 88,52" fill="currentColor" fillOpacity=".28" />
        <polygon
          points="48,24 88,44 48,64 8,44"
          fill="currentColor"
          fillOpacity=".1"
          stroke="currentColor"
          strokeOpacity=".5"
          strokeDasharray="3 3"
        />
      </svg>
      <div className="relative -mt-3 animate-flotar text-primary">{children}</div>
    </div>
  );
}

export function EmptyState({
  titulo,
  descripcion,
  accion,
  icono: Icono = Inbox,
  className,
}: EmptyStateProps) {
  return (
    <div
      className={cn(
        "flex flex-col items-center justify-center gap-2 px-6 py-10 text-center",
        className,
      )}
    >
      <Plataforma>
        <Icono className="size-8" aria-hidden />
      </Plataforma>
      <p className="font-display text-destacado font-bold">{titulo}</p>
      {descripcion && <p className="max-w-sm text-cuerpo text-muted">{descripcion}</p>}
      {accion && <div className="mt-2">{accion}</div>}
    </div>
  );
}
