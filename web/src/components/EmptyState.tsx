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
      <div className="grid size-12 place-items-center rounded-full bg-chip text-primary">
        <Icono className="size-6" aria-hidden />
      </div>
      <p className="text-destacado font-semibold">{titulo}</p>
      {descripcion && <p className="max-w-sm text-cuerpo text-muted">{descripcion}</p>}
      {accion && <div className="mt-2">{accion}</div>}
    </div>
  );
}
