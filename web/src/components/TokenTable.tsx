import { useMemo, useState } from "react";

import type { Token } from "@/api/modelos";
import { EmptyState } from "@/components/EmptyState";
import { TokenChip } from "@/components/StatusBadge";
import { cn } from "@/lib/utils";

interface TokenTableProps {
  tokens: Token[];
  /** Clic (o Enter) en una fila: resalta el rango del token en el editor. */
  onSeleccionar?: (token: Token) => void;
  seleccionado?: number | null;
  className?: string;
}

const TODOS = "";

export function TokenTable({ tokens, onSeleccionar, seleccionado, className }: TokenTableProps) {
  const [filtro, setFiltro] = useState(TODOS);
  const tipos = useMemo(
    () => [...new Set(tokens.map((t) => t.token))].sort((a, b) => a.localeCompare(b)),
    [tokens],
  );
  const visibles = filtro ? tokens.filter((t) => t.token === filtro) : tokens;

  if (!tokens.length) {
    return (
      <EmptyState
        titulo="Sin tokens"
        descripcion="Compila una regla para ver su análisis léxico."
      />
    );
  }

  return (
    <div className={cn("flex min-w-0 flex-col", className)}>
      <div className="flex items-center justify-between gap-2 border-b border-line px-3.5 py-2">
        <label htmlFor="filtro-token" className="text-meta text-muted">
          {visibles.length} de {tokens.length} tokens
        </label>
        <select
          id="filtro-token"
          value={filtro}
          onChange={(e) => setFiltro(e.target.value)}
          className="h-7 rounded-chip border border-line bg-card px-2 text-meta text-text"
          aria-label="Filtrar por token"
        >
          <option value={TODOS}>Todos los tokens</option>
          {tipos.map((tipo) => (
            <option key={tipo} value={tipo}>
              {tipo}
            </option>
          ))}
        </select>
      </div>
      <div className="max-h-[340px] overflow-auto">
        <table data-testid="tabla-tokens" className="w-full border-collapse text-meta">
          <thead className="sticky top-0 bg-bg">
            <tr className="text-left text-[11px] uppercase tracking-wide text-muted">
              <th scope="col" className="px-2.5 py-2 font-semibold">
                #
              </th>
              <th scope="col" className="px-2.5 py-2 font-semibold">
                Lexema
              </th>
              <th scope="col" className="px-2.5 py-2 font-semibold">
                Token
              </th>
              <th scope="col" className="px-2.5 py-2 font-semibold">
                Línea:Col
              </th>
            </tr>
          </thead>
          <tbody>
            {visibles.map((t) => (
              <tr
                key={t.indice}
                tabIndex={onSeleccionar ? 0 : undefined}
                aria-selected={seleccionado === t.indice || undefined}
                onClick={() => onSeleccionar?.(t)}
                onKeyDown={(e) => {
                  if (onSeleccionar && (e.key === "Enter" || e.key === " ")) {
                    e.preventDefault();
                    onSeleccionar(t);
                  }
                }}
                className={cn(
                  "border-t border-line",
                  onSeleccionar &&
                    "cursor-pointer hover:bg-chip/60 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-primary",
                  seleccionado === t.indice && "bg-chip",
                )}
              >
                <td className="px-2.5 py-1.5 tabular-nums text-muted">{t.indice}</td>
                <td className="max-w-[260px] truncate px-2.5 py-1.5 font-mono">{t.lexema}</td>
                <td className="px-2.5 py-1.5">
                  <TokenChip
                    className={t.token === "ERROR_LEXICO" ? "bg-danger-bg text-danger" : undefined}
                  >
                    {t.token}
                  </TokenChip>
                </td>
                <td className="px-2.5 py-1.5 tabular-nums">
                  {t.linea}:{t.columna}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
