import { useEffect, type ReactNode } from "react";

interface PageHeaderProps {
  migas: string[];
  titulo: string;
  /** Botones a la derecha; el primario va al final. */
  acciones?: ReactNode;
}

export function PageHeader({ migas, titulo, acciones }: PageHeaderProps) {
  useEffect(() => {
    document.title = `${titulo} · CENTINELA`;
  }, [titulo]);

  return (
    <header className="mb-3.5 flex flex-wrap items-center justify-between gap-3">
      <div className="min-w-0">
        <nav aria-label="Ruta de navegación" className="text-meta text-muted">
          <ol className="flex flex-wrap items-center gap-1">
            {migas.map((miga, i) => (
              <li key={miga} className="flex items-center gap-1">
                {i > 0 && <span aria-hidden>/</span>}
                <span aria-current={i === migas.length - 1 ? "page" : undefined}>{miga}</span>
              </li>
            ))}
          </ol>
        </nav>
        <h1 className="mt-0.5 font-display text-titulo font-bold tracking-[.005em]">{titulo}</h1>
      </div>
      {acciones && <div className="flex flex-wrap items-center gap-2">{acciones}</div>}
    </header>
  );
}
