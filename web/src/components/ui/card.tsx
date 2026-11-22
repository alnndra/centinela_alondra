import { forwardRef, type HTMLAttributes, type ReactNode } from "react";

import { cn } from "@/lib/utils";

export const Card = forwardRef<HTMLElement, HTMLAttributes<HTMLElement>>(function Card(
  { className, ...props },
  ref,
) {
  return (
    <section
      ref={ref}
      className={cn("vidrio overflow-hidden rounded-card", className)}
      {...props}
    />
  );
});

interface CardHeaderProps extends Omit<HTMLAttributes<HTMLDivElement>, "title"> {
  title: ReactNode;
  meta?: ReactNode;
}

/** Encabezado de tarjeta: título a la izquierda y meta (o acciones) a la derecha. */
export function CardHeader({ title, meta, className, ...props }: CardHeaderProps) {
  return (
    <div
      className={cn(
        "flex min-h-11 flex-wrap items-center justify-between gap-x-3 gap-y-1 border-b border-line px-3.5 py-2.5",
        className,
      )}
      {...props}
    >
      <h3 className="font-display text-[14px] font-bold tracking-[.01em]">{title}</h3>
      {meta && <div className="flex items-center gap-2 text-[11px] text-muted">{meta}</div>}
    </div>
  );
}

export function CardBody({ className, ...props }: HTMLAttributes<HTMLDivElement>) {
  return <div className={cn("p-3.5", className)} {...props} />;
}
