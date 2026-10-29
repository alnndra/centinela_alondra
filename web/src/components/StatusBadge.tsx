import {
  Ban,
  CheckCircle2,
  CircleDashed,
  CircleOff,
  Eye,
  FileCode2,
  ShieldCheck,
  type LucideIcon,
} from "lucide-react";
import type { ReactNode } from "react";

import type { Accion, EstadoRegla } from "@/api/modelos";
import { cn } from "@/lib/utils";

interface Estilo {
  clase: string;
  icono: LucideIcon;
  texto: string;
}

const ESTADOS: Record<EstadoRegla, Estilo> = {
  BORRADOR: { clase: "border-line bg-chip text-muted", icono: CircleDashed, texto: "Borrador" },
  COMPILADA: {
    clase: "border-primary/30 bg-chip text-primary",
    icono: FileCode2,
    texto: "Compilada",
  },
  ACTIVA: {
    clase: "border-success/30 bg-success-bg text-success",
    icono: CheckCircle2,
    texto: "Activa",
  },
  INACTIVA: { clase: "border-line bg-bg text-muted", icono: CircleOff, texto: "Inactiva" },
};

const ACCIONES: Record<Accion, Estilo> = {
  BLOQUEAR: { clase: "border-danger/30 bg-danger-bg text-danger", icono: Ban, texto: "BLOQUEAR" },
  REVISAR: { clase: "border-warning/30 bg-warning-bg text-warning", icono: Eye, texto: "REVISAR" },
  PERMITIR: {
    clase: "border-success/30 bg-success-bg text-success",
    icono: ShieldCheck,
    texto: "PERMITIR",
  },
};

function Pildora({ estilo, className }: { estilo: Estilo; className?: string }) {
  const Icono = estilo.icono;
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 whitespace-nowrap rounded-full border px-2 py-0.5 text-[11px] font-semibold",
        estilo.clase,
        className,
      )}
    >
      <Icono className="size-3" aria-hidden />
      {estilo.texto}
    </span>
  );
}

/** Estado de una regla: el color nunca es la única señal (ícono + texto). */
export function StatusBadge({ estado, className }: { estado: EstadoRegla; className?: string }) {
  return <Pildora estilo={ESTADOS[estado]} className={className} />;
}

export function AccionBadge({ accion, className }: { accion: string | null; className?: string }) {
  if (!accion || !(accion in ACCIONES)) return <span className="text-muted">—</span>;
  return <Pildora estilo={ACCIONES[accion as Accion]} className={className} />;
}

/** Chip monoespaciado para nombres de token (PR_REGLA, IDENTIFICADOR…). */
export function TokenChip({ children, className }: { children: ReactNode; className?: string }) {
  return (
    <span
      className={cn(
        "inline-block rounded-[5px] bg-chip px-1.5 py-px font-mono text-[11px] text-primary",
        className,
      )}
    >
      {children}
    </span>
  );
}
