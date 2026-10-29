import type { Gramatica } from "@/api/modelos";
import { cn } from "@/lib/utils";

const CLASE_NO_TERMINAL =
  "rounded-chip bg-diagrama-noTerminal px-1.5 py-px font-mono text-[11.5px] font-medium text-diagrama-borde";
const CLASE_TERMINAL =
  "rounded-chip bg-success-bg px-1.5 py-px font-mono text-[11.5px] text-success";

export function Simbolo({ simbolo, esNoTerminal }: { simbolo: string; esNoTerminal: boolean }) {
  return <span className={esNoTerminal ? CLASE_NO_TERMINAL : CLASE_TERMINAL}>{simbolo}</span>;
}

function Conjunto({
  nombre,
  simbolos,
  noTerminales,
}: {
  nombre: string;
  simbolos: string[];
  noTerminales: boolean;
}) {
  return (
    <div>
      <p className="mb-1.5 text-meta font-semibold">
        {nombre} <span className="font-normal text-muted">({simbolos.length})</span>
      </p>
      <div className="flex flex-wrap gap-1.5">
        {simbolos.map((s) => (
          <Simbolo key={s} simbolo={s} esNoTerminal={noTerminales} />
        ))}
      </div>
    </div>
  );
}

/** G = (V, T, P, S): no terminales en azul de diagrama y terminales en verde. */
export function GrammarView({
  gramatica,
  className,
}: {
  gramatica: Gramatica;
  className?: string;
}) {
  const variables = new Set(gramatica.V);
  return (
    <div className={cn("flex flex-col gap-4", className)}>
      <p className="font-mono text-destacado font-semibold">G = (V, T, P, S)</p>
      <Conjunto nombre="V — no terminales" simbolos={gramatica.V} noTerminales />
      <Conjunto nombre="T — terminales (tokens)" simbolos={gramatica.T} noTerminales={false} />
      <p className="text-meta">
        <span className="font-semibold">S — símbolo inicial:</span>{" "}
        <Simbolo simbolo={gramatica.S} esNoTerminal />
      </p>
      <div>
        <p className="mb-1.5 text-meta font-semibold">
          P — producciones <span className="font-normal text-muted">({gramatica.P.length})</span>
        </p>
        <ol className="flex flex-col gap-1.5">
          {gramatica.P.map((p) => (
            <li key={p.cabeza} className="flex flex-wrap items-center gap-1 leading-7">
              <Simbolo simbolo={p.cabeza} esNoTerminal />
              <span className="px-1 text-muted">→</span>
              {p.alternativas.map((alternativa, i) => (
                <span key={i} className="inline-flex flex-wrap items-center gap-1">
                  {i > 0 && <span className="px-1 font-semibold text-muted">|</span>}
                  {alternativa.map((s, j) => (
                    <Simbolo key={j} simbolo={s} esNoTerminal={variables.has(s)} />
                  ))}
                </span>
              ))}
            </li>
          ))}
        </ol>
      </div>
    </div>
  );
}
