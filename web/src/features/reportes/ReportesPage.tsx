import { useQuery } from "@tanstack/react-query";
import { Eye, FileDown, FileText, X } from "lucide-react";
import { useEffect, useRef, useState } from "react";

import { api, urls } from "@/api/client";
import type { CompilacionResumen } from "@/api/modelos";
import { PageHeader } from "@/app/layout/PageHeader";
import { DataTable, type Columna } from "@/components/DataTable";
import { EmptyState } from "@/components/EmptyState";
import { Button } from "@/components/ui/button";
import { Card, CardHeader } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { mensajeError } from "@/features/compilar/useCompilar";
import { cn, errores, formatoFecha, formatoMs } from "@/lib/utils";

/** El PDF se descarga como adjunto: para verlo en la página se carga como blob. */
function VistaPrevia({
  compilacion,
  onCerrar,
}: {
  compilacion: CompilacionResumen;
  onCerrar: () => void;
}) {
  const pdf = useQuery({
    queryKey: ["pdf", compilacion.id],
    queryFn: () => api.pdf(compilacion.id),
    staleTime: Infinity,
  });
  const [url, setUrl] = useState<string | null>(null);
  const tarjeta = useRef<HTMLElement>(null);

  // bajo 1536 px el panel queda debajo de la tabla: se lleva a la vista al abrirlo
  useEffect(() => {
    tarjeta.current?.scrollIntoView?.({ behavior: "smooth", block: "start" });
  }, []);

  useEffect(() => {
    if (!pdf.data) return;
    const objeto = URL.createObjectURL(pdf.data);
    setUrl(objeto);
    return () => URL.revokeObjectURL(objeto);
  }, [pdf.data]);

  return (
    <Card ref={tarjeta} aria-labelledby="titulo-vista" className="flex scroll-mt-4 flex-col">
      <CardHeader
        title={<span id="titulo-vista">Compilación {compilacion.id}</span>}
        meta={
          <>
            <Button asChild size="sm" variant="primary" data-testid="btn-pdf">
              <a href={urls.pdf(compilacion.id)} download>
                <FileDown /> Descargar
              </a>
            </Button>
            <Button size="icon" variant="ghost" onClick={onCerrar} aria-label="Cerrar vista previa">
              <X />
            </Button>
          </>
        }
      />
      {pdf.isError && (
        <p
          role="alert"
          className="m-3.5 rounded-control bg-danger-bg px-3 py-2 text-meta text-danger"
        >
          {mensajeError(pdf.error)}
        </p>
      )}
      {!url && !pdf.isError && <Skeleton className="m-3.5 h-[640px]" />}
      {url && (
        <iframe
          title={`Reporte PDF de la compilación ${compilacion.id}`}
          src={url}
          className="h-[70vh] min-h-[480px] w-full border-0 bg-white"
        />
      )}
    </Card>
  );
}

export default function ReportesPage() {
  const [seleccion, setSeleccion] = useState<CompilacionResumen | null>(null);
  const compilaciones = useQuery({
    queryKey: ["compilaciones", "reportes"],
    queryFn: () => api.compilaciones(null, 200),
  });
  const reglas = useQuery({ queryKey: ["reglas", ""], queryFn: () => api.reglas() });
  const nombres = new Map((reglas.data ?? []).map((r) => [r.id, r.nombre]));

  const columnas: Columna<CompilacionResumen>[] = [
    { clave: "id", titulo: "N.º", valor: (c) => c.id, className: "tabular-nums text-muted" },
    {
      clave: "fecha",
      titulo: "Fecha",
      valor: (c) => c.creado_en,
      render: (c) => formatoFecha(c.creado_en),
    },
    {
      clave: "regla",
      titulo: "Regla",
      valor: (c) =>
        c.regla_id ? (nombres.get(c.regla_id) ?? `#${c.regla_id}`) : "Compilación suelta",
      render: (c) =>
        c.regla_id ? (
          (nombres.get(c.regla_id) ?? `Regla #${c.regla_id}`)
        ) : (
          <span className="text-muted">Compilación suelta</span>
        ),
    },
    {
      clave: "estado",
      titulo: "Resultado",
      valor: (c) => (c.exitosa ? "Sin errores" : `${c.errores} errores`),
      render: (c) => (
        <span className={cn("font-semibold", c.exitosa ? "text-success" : "text-danger")}>
          {c.exitosa ? "Sin errores" : errores(c.errores)}
          {c.advertencias > 0 && (
            <span className="font-normal text-warning"> · {c.advertencias} advert.</span>
          )}
        </span>
      ),
    },
    {
      clave: "codigos",
      titulo: "Diagnósticos",
      valor: (c) => c.codigos.join(", "),
      render: (c) => (
        <span className="font-mono text-[11px] text-muted">{c.codigos.join(", ") || "—"}</span>
      ),
    },
    {
      clave: "tiempo",
      titulo: "Tiempo",
      valor: (c) => c.tiempo_ms,
      render: (c) => formatoMs(c.tiempo_ms),
      className: "tabular-nums",
    },
  ];

  return (
    <>
      <PageHeader migas={["Operación", "Reportes"]} titulo="Reportes PDF" />
      <div className={cn("grid gap-grid", seleccion && "2xl:grid-cols-[1.2fr_1fr]")}>
        <Card>
          <CardHeader
            title="Compilaciones registradas"
            meta="las 200 más recientes · un PDF por compilación"
          />
          <DataTable
            testId="tabla-reportes"
            columnas={columnas}
            filas={compilaciones.data ?? []}
            claveFila={(c) => c.id}
            busqueda="Buscar por regla, código o resultado…"
            cargando={compilaciones.isLoading}
            error={compilaciones.isError ? mensajeError(compilaciones.error) : null}
            onReintentar={() => compilaciones.refetch()}
            onFila={setSeleccion}
            seleccionada={seleccion?.id}
            vacio={
              <EmptyState
                icono={FileText}
                titulo="Aún no hay reportes"
                descripcion="Cada compilación genera un reporte PDF. Compila una regla para crear el primero."
              />
            }
            acciones={(c) => (
              <>
                <Button
                  size="sm"
                  variant="ghost"
                  onClick={() => setSeleccion(c)}
                  aria-label={`Vista previa de la compilación ${c.id}`}
                  title="Ver el PDF aquí, sin descargarlo"
                >
                  <Eye /> Ver
                </Button>
                <Button asChild size="sm" variant="ghost">
                  <a
                    href={urls.pdf(c.id)}
                    download
                    aria-label={`Descargar PDF de la compilación ${c.id}`}
                  >
                    <FileDown /> PDF
                  </a>
                </Button>
              </>
            )}
          />
        </Card>
        {seleccion && (
          <VistaPrevia
            key={seleccion.id}
            compilacion={seleccion}
            onCerrar={() => setSeleccion(null)}
          />
        )}
      </div>
    </>
  );
}
