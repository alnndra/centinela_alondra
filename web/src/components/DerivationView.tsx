import { EmptyState } from "@/components/EmptyState";
import { formasSentenciales } from "@/lib/derivacion";
import { cn } from "@/lib/utils";

interface DerivationViewProps {
  pasos: string[];
  noTerminales: string[];
  className?: string;
}

/** Derivación más a la izquierda: en cada forma se resalta el no terminal que se expande. */
export function DerivationView({ pasos, noTerminales, className }: DerivationViewProps) {
  if (!pasos.length) {
    return (
      <EmptyState
        titulo="Sin derivación"
        descripcion="La regla tiene errores léxicos o sintácticos."
      />
    );
  }
  const variables = new Set(noTerminales);
  const formas = formasSentenciales(pasos);
  return (
    <ol className={cn("flex flex-col gap-1 font-mono text-[12px]", className)}>
      {formas.map((forma, i) => {
        const expandido = forma.findIndex((s) => variables.has(s));
        return (
          <li key={i} className="flex gap-3 leading-6">
            <span className="w-7 shrink-0 text-right tabular-nums text-muted">{i}</span>
            <span className="w-4 shrink-0 text-muted">{i > 0 ? "⇒" : ""}</span>
            <span className="flex flex-wrap gap-x-1.5">
              {forma.map((s, j) => (
                <span
                  key={j}
                  className={cn(
                    variables.has(s) ? "text-diagrama-borde dark:text-primary" : "text-success",
                    j === expandido &&
                      "rounded-chip bg-diagrama-operacion px-1 font-semibold text-diagrama-borde dark:text-diagrama-borde",
                  )}
                  aria-current={j === expandido ? "step" : undefined}
                >
                  {s}
                </span>
              ))}
            </span>
          </li>
        );
      })}
    </ol>
  );
}
