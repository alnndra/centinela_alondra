import { Workflow } from "lucide-react";

import type { Token } from "@/api/modelos";
import { TokenChip } from "@/components/StatusBadge";
import { IGNORADOS, TOKENS } from "@/lib/lenguaje";
import { cn } from "@/lib/utils";

const TH =
  "border border-line px-2.5 py-2 text-center text-[11px] font-semibold uppercase tracking-wide text-muted";
const TD = "border border-line px-2.5 py-1.5 align-top";

interface TablaTokensLenguajeProps {
  /** Tokens de una regla compilada: sus lexemas se resaltan en la columna «Lexemas». */
  tokens?: Token[];
  /** Si se indica, cada fila tiene un botón que abre el AFND → AFD de ese token. */
  onAutomata?: (automataId: string) => void;
  automataActual?: string;
}

/** Análisis léxico: Token (agrupador) · Lexemas · Expresiones regulares (regex y conjuntos). */
export function TablaTokensLenguaje({
  tokens,
  onAutomata,
  automataActual,
}: TablaTokensLenguajeProps) {
  const enLaRegla = new Map<string, Set<string>>();
  for (const t of tokens ?? []) {
    if (!enLaRegla.has(t.token)) enLaRegla.set(t.token, new Set());
    enLaRegla.get(t.token)!.add(t.lexema);
  }

  return (
    <div className="overflow-x-auto">
      <table
        className="w-full min-w-[820px] border-collapse text-meta"
        data-testid="tabla-tokens-lenguaje"
      >
        <thead className="bg-bg">
          <tr>
            <th scope="col" rowSpan={3} className={TH}>
              Token (agrupador)
            </th>
            <th scope="col" rowSpan={3} className={TH}>
              Lexemas
            </th>
            <th scope="colgroup" colSpan={3} className={TH}>
              Expresiones regulares
            </th>
            {onAutomata && (
              <th scope="col" rowSpan={3} className={TH}>
                Máquina abstracta
              </th>
            )}
          </tr>
          <tr>
            <th scope="col" rowSpan={2} className={TH}>
              Notación regex
            </th>
            <th scope="colgroup" colSpan={2} className={TH}>
              Notación por conjuntos
            </th>
          </tr>
          <tr>
            <th scope="col" className={TH}>
              Lenguaje
            </th>
            <th scope="col" className={TH}>
              Notación por conjuntos
            </th>
          </tr>
        </thead>
        <tbody>
          {TOKENS.map((fila) => {
            const usados = enLaRegla.get(fila.token) ?? new Set<string>();
            const extra = [...usados].filter((l) => !fila.lexemas.includes(l));
            return (
              <tr key={fila.token} className={cn(automataActual === fila.automata && "bg-chip/60")}>
                <td className={TD}>
                  <TokenChip className="whitespace-nowrap">{fila.token}</TokenChip>
                  <p className="mt-1 text-[11px] text-muted">{fila.descripcion}</p>
                </td>
                <td className={TD}>
                  <ul className="flex flex-wrap gap-1" aria-label={`Lexemas de ${fila.token}`}>
                    {[...fila.lexemas, ...extra].map((lexema) => (
                      <li key={lexema}>
                        <span
                          className={cn(
                            "inline-block rounded-[5px] border px-1.5 py-px font-mono text-[11px]",
                            usados.has(lexema)
                              ? "border-primary bg-primary text-primary-fg"
                              : "border-line bg-card",
                          )}
                          title={usados.has(lexema) ? "Aparece en la regla compilada" : undefined}
                        >
                          {lexema}
                        </span>
                      </li>
                    ))}
                    {!fila.lexemasFinitos && <li className="text-muted">…</li>}
                  </ul>
                </td>
                <td className={cn(TD, "font-mono [overflow-wrap:anywhere]")}>{fila.regex}</td>
                <td className={cn(TD, "font-mono")}>{fila.lenguaje}</td>
                <td className={cn(TD, "text-center font-mono font-semibold")}>{fila.notacion}</td>
                {onAutomata && (
                  <td className={cn(TD, "text-center")}>
                    <button
                      type="button"
                      onClick={() => onAutomata(fila.automata)}
                      aria-pressed={automataActual === fila.automata}
                      className="inline-flex items-center gap-1 rounded-chip border border-line px-2 py-0.5 text-[11px] hover:border-primary hover:text-primary"
                    >
                      <Workflow className="size-3.5" aria-hidden /> AFND → AFD
                    </button>
                  </td>
                )}
              </tr>
            );
          })}
        </tbody>
      </table>
      <p className="border-t border-line px-3.5 py-2 text-meta text-muted">
        Un token agrupa lexemas: <b>SI</b> es un lexema del token PALABRA_RESERVADA y <b>&gt;=</b>{" "}
        uno de OP_RELACIONAL. Se descartan:{" "}
        {IGNORADOS.map((i, n) => (
          <span key={i.nombre}>
            {n > 0 && " · "}
            <code className="font-mono">{i.nombre}</code> (
            <code className="font-mono">{i.regex}</code>
            {i.tipo === "error" ? ", error léxico" : ""})
          </span>
        ))}
        . Ante un empate gana la palabra reservada sobre IDENTIFICADOR.
      </p>
    </div>
  );
}
