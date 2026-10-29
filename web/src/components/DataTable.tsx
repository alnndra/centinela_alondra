import {
  ArrowDown,
  ArrowUp,
  ArrowUpDown,
  ChevronLeft,
  ChevronRight,
  RefreshCw,
  Search,
} from "lucide-react";
import { useMemo, useState, type ReactNode } from "react";

import { EmptyState } from "@/components/EmptyState";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { cn } from "@/lib/utils";

export interface Columna<T> {
  clave: string;
  titulo: string;
  /** Valor para ordenar y buscar; si falta, la columna no se ordena. */
  valor?: (fila: T) => string | number | null;
  render?: (fila: T) => ReactNode;
  className?: string;
}

interface DataTableProps<T> {
  columnas: Columna<T>[];
  filas: T[];
  claveFila: (fila: T) => string | number;
  acciones?: (fila: T) => ReactNode;
  onFila?: (fila: T) => void;
  /** Fila marcada (p. ej. la que se ve en el panel de detalle). */
  seleccionada?: string | number | null;
  busqueda?: string; // placeholder del buscador; sin él no hay buscador
  tamPagina?: number;
  cargando?: boolean;
  error?: string | null;
  onReintentar?: () => void;
  vacio?: ReactNode;
  testId?: string;
}

type Orden = { clave: string; asc: boolean } | null;

function comparar(a: string | number | null, b: string | number | null): number {
  if (a === b) return 0;
  if (a === null) return 1;
  if (b === null) return -1;
  return typeof a === "number" && typeof b === "number"
    ? a - b
    : String(a).localeCompare(String(b), "es");
}

export function DataTable<T>({
  columnas,
  filas,
  claveFila,
  acciones,
  onFila,
  seleccionada,
  busqueda,
  tamPagina = 10,
  cargando = false,
  error = null,
  onReintentar,
  vacio,
  testId,
}: DataTableProps<T>) {
  const [texto, setTexto] = useState("");
  const [orden, setOrden] = useState<Orden>(null);
  const [pagina, setPagina] = useState(0);

  const procesadas = useMemo(() => {
    const q = texto.trim().toLowerCase();
    let resultado = q
      ? filas.filter((f) =>
          columnas.some((c) =>
            String(c.valor?.(f) ?? "")
              .toLowerCase()
              .includes(q),
          ),
        )
      : filas;
    const columna = orden && columnas.find((c) => c.clave === orden.clave);
    if (orden && columna?.valor) {
      const valor = columna.valor;
      resultado = [...resultado].sort(
        (a, b) => comparar(valor(a), valor(b)) * (orden.asc ? 1 : -1),
      );
    }
    return resultado;
  }, [filas, columnas, texto, orden]);

  const paginas = Math.max(1, Math.ceil(procesadas.length / tamPagina));
  const actual = Math.min(pagina, paginas - 1);
  const visibles = procesadas.slice(actual * tamPagina, (actual + 1) * tamPagina);

  const ordenar = (clave: string) =>
    setOrden((o) =>
      o?.clave === clave ? (o.asc ? { clave, asc: false } : null) : { clave, asc: true },
    );

  const totalColumnas = columnas.length + (acciones ? 1 : 0);

  return (
    <div className="flex flex-col">
      {busqueda && (
        <div className="border-b border-line px-3.5 py-2">
          <label className="relative block max-w-xs">
            <span className="sr-only">Buscar</span>
            <Search
              className="pointer-events-none absolute left-2.5 top-1/2 size-3.5 -translate-y-1/2 text-muted"
              aria-hidden
            />
            <input
              type="search"
              value={texto}
              onChange={(e) => {
                setTexto(e.target.value);
                setPagina(0);
              }}
              placeholder={busqueda}
              className="h-8 w-full rounded-control border border-line bg-card pl-8 pr-2 text-meta placeholder:text-muted"
            />
          </label>
        </div>
      )}
      <div className="overflow-x-auto">
        <table data-testid={testId} className="w-full border-collapse text-meta">
          <thead className="bg-bg">
            <tr className="text-left text-[11px] uppercase tracking-wide text-muted">
              {columnas.map((c) => {
                const activo = orden?.clave === c.clave;
                const Flecha = !activo ? ArrowUpDown : orden.asc ? ArrowUp : ArrowDown;
                return (
                  <th
                    key={c.clave}
                    scope="col"
                    className={cn("px-3 py-2 font-semibold", c.className)}
                    aria-sort={activo ? (orden.asc ? "ascending" : "descending") : undefined}
                  >
                    {c.valor ? (
                      <button
                        type="button"
                        onClick={() => ordenar(c.clave)}
                        className="inline-flex items-center gap-1 uppercase hover:text-text"
                      >
                        {c.titulo}
                        <Flecha className={cn("size-3", !activo && "opacity-40")} aria-hidden />
                      </button>
                    ) : (
                      c.titulo
                    )}
                  </th>
                );
              })}
              {acciones && (
                <th scope="col" className="px-3 py-2 text-right font-semibold">
                  Acciones
                </th>
              )}
            </tr>
          </thead>
          <tbody>
            {cargando &&
              Array.from({ length: 4 }, (_, i) => (
                <tr key={`esqueleto-${i}`} className="border-t border-line">
                  <td colSpan={totalColumnas} className="px-3 py-2">
                    <Skeleton className="h-5 w-full" />
                  </td>
                </tr>
              ))}
            {!cargando && error && (
              <tr>
                <td colSpan={totalColumnas}>
                  <div
                    role="alert"
                    className="m-3 flex flex-wrap items-center justify-between gap-2 rounded-control bg-danger-bg px-3 py-2 text-danger"
                  >
                    <span>{error}</span>
                    {onReintentar && (
                      <Button size="sm" variant="secondary" onClick={onReintentar}>
                        <RefreshCw /> Reintentar
                      </Button>
                    )}
                  </div>
                </td>
              </tr>
            )}
            {!cargando && !error && !visibles.length && (
              <tr>
                <td colSpan={totalColumnas}>
                  {vacio ?? <EmptyState titulo={texto ? "Sin coincidencias" : "Sin registros"} />}
                </td>
              </tr>
            )}
            {!cargando &&
              !error &&
              visibles.map((fila) => (
                <tr
                  key={claveFila(fila)}
                  onClick={onFila ? () => onFila(fila) : undefined}
                  aria-selected={
                    seleccionada != null ? claveFila(fila) === seleccionada : undefined
                  }
                  className={cn(
                    "border-t border-line",
                    onFila && "cursor-pointer hover:bg-chip/60",
                    seleccionada != null &&
                      claveFila(fila) === seleccionada &&
                      "bg-chip shadow-[inset_3px_0_0_rgb(var(--primary))]",
                  )}
                >
                  {columnas.map((c) => (
                    <td key={c.clave} className={cn("px-3 py-2 align-middle", c.className)}>
                      {c.render ? c.render(fila) : String(c.valor?.(fila) ?? "—")}
                    </td>
                  ))}
                  {acciones && (
                    <td className="px-3 py-2 text-right" onClick={(e) => e.stopPropagation()}>
                      <div className="inline-flex gap-1">{acciones(fila)}</div>
                    </td>
                  )}
                </tr>
              ))}
          </tbody>
        </table>
      </div>
      {!cargando && !error && procesadas.length > tamPagina && (
        <div className="flex items-center justify-end gap-2 border-t border-line px-3.5 py-2 text-meta text-muted">
          <span>
            Página {actual + 1} de {paginas}
          </span>
          <Button
            size="icon"
            variant="ghost"
            aria-label="Página anterior"
            disabled={actual === 0}
            onClick={() => setPagina(actual - 1)}
          >
            <ChevronLeft />
          </Button>
          <Button
            size="icon"
            variant="ghost"
            aria-label="Página siguiente"
            disabled={actual >= paginas - 1}
            onClick={() => setPagina(actual + 1)}
          >
            <ChevronRight />
          </Button>
        </div>
      )}
    </div>
  );
}
