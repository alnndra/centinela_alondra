import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { FileDown, ListChecks, PenLine, Plus, Power, PowerOff, X } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { toast } from "sonner";

import { api, urls } from "@/api/client";
import type { EstadoRegla, Regla } from "@/api/modelos";
import { PageHeader } from "@/app/layout/PageHeader";
import { CodeBlock } from "@/components/CodeBlock";
import { ConfirmDialog } from "@/components/ConfirmDialog";
import { DataTable, type Columna } from "@/components/DataTable";
import { EmptyState } from "@/components/EmptyState";
import { AccionBadge, StatusBadge } from "@/components/StatusBadge";
import { Button } from "@/components/ui/button";
import { Card, CardHeader } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useEditor } from "@/features/compilar/store";
import { mensajeError } from "@/features/compilar/useCompilar";
import { cn, errores, formatoFecha, formatoMs } from "@/lib/utils";

const FILTROS: { valor: EstadoRegla | ""; texto: string }[] = [
  { valor: "", texto: "Todas" },
  { valor: "ACTIVA", texto: "Activas" },
  { valor: "COMPILADA", texto: "Compiladas" },
  { valor: "BORRADOR", texto: "Borradores" },
  { valor: "INACTIVA", texto: "Inactivas" },
];

function useAccionesRegla() {
  const cliente = useQueryClient();
  const refrescar = () => {
    void cliente.invalidateQueries({ queryKey: ["reglas"] });
    void cliente.invalidateQueries({ queryKey: ["compilaciones"] });
  };
  const activar = useMutation({
    mutationFn: (r: Regla) => api.activarRegla(r.id),
    onSuccess: (r) => {
      refrescar();
      toast.success(`Regla "${r.nombre}" activa`);
    },
    onError: (e) => toast.error(mensajeError(e)),
  });
  const desactivar = useMutation({
    mutationFn: (r: Regla) => api.desactivarRegla(r.id),
    onSuccess: (r) => {
      refrescar();
      toast.success(`Regla "${r.nombre}" desactivada`);
    },
    onError: (e) => toast.error(mensajeError(e)),
  });
  return { activar, desactivar };
}

function BotonEstado({ regla }: { regla: Regla }) {
  const { activar, desactivar } = useAccionesRegla();
  if (regla.estado === "ACTIVA") {
    return (
      <ConfirmDialog
        trigger={
          <Button size="sm" variant="ghost" loading={desactivar.isPending}>
            <PowerOff /> Desactivar
          </Button>
        }
        titulo={`¿Desactivar "${regla.nombre}"?`}
        descripcion="La vista dsl.v_decision_antifraude dejará de aplicar esta regla a las transacciones."
        confirmar="Desactivar"
        peligroso
        onConfirmar={() => desactivar.mutate(regla)}
      />
    );
  }
  const activable = regla.estado === "COMPILADA" || regla.estado === "INACTIVA";
  return (
    <ConfirmDialog
      trigger={
        <Button
          size="sm"
          variant="ghost"
          disabled={!activable}
          loading={activar.isPending}
          title={activable ? undefined : "Corrige los errores de la regla antes de activarla"}
        >
          <Power /> Activar
        </Button>
      }
      titulo={`¿Activar "${regla.nombre}"?`}
      descripcion="La regla pasará a decidir sobre las transacciones en la vista T-SQL."
      confirmar="Activar"
      onConfirmar={() => activar.mutate(regla)}
    />
  );
}

function Detalle({
  regla,
  onCerrar,
  onEditar,
}: {
  regla: Regla;
  onCerrar: () => void;
  onEditar: () => void;
}) {
  const tarjeta = useRef<HTMLElement>(null);
  // bajo 1280 px el detalle queda debajo de la tabla: se lleva a la vista al elegir otra regla
  useEffect(() => {
    tarjeta.current?.scrollIntoView?.({ behavior: "smooth", block: "nearest" });
  }, [regla.id]);
  const historial = useQuery({
    queryKey: ["compilaciones", regla.id],
    queryFn: () => api.compilaciones(regla.id, 20),
  });
  return (
    <Card ref={tarjeta} aria-labelledby="titulo-detalle" className="flex scroll-mt-4 flex-col">
      <CardHeader
        title={<span id="titulo-detalle">{regla.nombre}</span>}
        meta={
          <Button size="icon" variant="ghost" onClick={onCerrar} aria-label="Cerrar detalle">
            <X />
          </Button>
        }
      />
      <div className="flex flex-wrap items-center gap-2 border-b border-line px-3.5 py-2.5 text-meta">
        <StatusBadge estado={regla.estado} />
        <AccionBadge accion={regla.accion} />
        <span className="text-muted">
          Prioridad {regla.prioridad ?? "—"} · versión {regla.version} · {regla.creado_por}
        </span>
        <Button size="sm" className="ml-auto" onClick={onEditar}>
          <PenLine /> Editar
        </Button>
      </div>
      <pre className="whitespace-pre-wrap bg-editor-bg px-3.5 py-3 text-[12px] text-editor-text">
        {regla.codigo_fuente.trim()}
      </pre>
      {regla.sql_generado && (
        <>
          <p className="border-t border-line px-3.5 pt-2.5 text-meta font-semibold">
            T-SQL generado
          </p>
          <CodeBlock
            codigo={regla.sql_generado}
            lenguaje="sql"
            nombre={`regla_${regla.id}`}
            maxAlto={200}
          />
        </>
      )}
      <p className="border-t border-line px-3.5 pb-1 pt-2.5 text-meta font-semibold">
        Historial de compilaciones
      </p>
      {historial.isLoading && <Skeleton className="m-3.5 h-20" />}
      {historial.data && (
        <ol className="divide-y divide-line">
          {historial.data.map((c, i) => (
            <li key={c.id} className="flex flex-wrap items-center gap-2 px-3.5 py-2 text-meta">
              <span className="w-10 tabular-nums text-muted">#{c.id}</span>
              <span className={cn("font-semibold", c.exitosa ? "text-success" : "text-danger")}>
                {c.exitosa ? "Sin errores" : errores(c.errores)}
              </span>
              {c.codigos.length > 0 && (
                <span className="font-mono text-[11px] text-muted">{c.codigos.join(", ")}</span>
              )}
              <span className="text-muted">
                {formatoFecha(c.creado_en)} · {formatoMs(c.tiempo_ms)}
                {i === 0 && " · última"}
              </span>
              <Button asChild size="sm" variant="ghost" className="ml-auto">
                <a
                  href={urls.pdf(c.id)}
                  download
                  aria-label={`Descargar PDF de la compilación ${c.id}`}
                >
                  <FileDown /> PDF
                </a>
              </Button>
            </li>
          ))}
        </ol>
      )}
    </Card>
  );
}

export default function ReglasPage() {
  const navegar = useNavigate();
  const editor = useEditor();
  const [filtro, setFiltro] = useState<EstadoRegla | "">("");
  const [seleccionada, setSeleccionada] = useState<number | null>(null);
  const reglas = useQuery({
    queryKey: ["reglas", filtro],
    queryFn: () => api.reglas(filtro || undefined),
  });
  const detalle = reglas.data?.find((r) => r.id === seleccionada);

  const editar = (r: Regla) => {
    editor.setCodigo(r.codigo_fuente, `regla_${r.id}.cnl`);
    editor.setReglaId(r.id);
    editor.setResultado(null);
    navegar("/");
  };
  const nueva = () => {
    editor.nueva();
    navegar("/");
  };

  const columnas: Columna<Regla>[] = [
    { clave: "nombre", titulo: "Nombre", valor: (r) => r.nombre, className: "font-medium" },
    {
      clave: "prioridad",
      titulo: "Prioridad",
      valor: (r) => r.prioridad,
      render: (r) => r.prioridad ?? "—",
    },
    {
      clave: "accion",
      titulo: "Acción",
      valor: (r) => r.accion,
      render: (r) => <AccionBadge accion={r.accion} />,
    },
    {
      clave: "estado",
      titulo: "Estado",
      valor: (r) => r.estado,
      render: (r) => <StatusBadge estado={r.estado} />,
    },
    { clave: "version", titulo: "Versión", valor: (r) => r.version },
    {
      clave: "fecha",
      titulo: "Actualizada",
      valor: (r) => r.actualizado_en ?? r.creado_en,
      render: (r) => formatoFecha(r.actualizado_en ?? r.creado_en),
    },
  ];

  return (
    <>
      <PageHeader
        migas={["Operación", "Reglas"]}
        titulo="Reglas antifraude"
        acciones={
          <Button variant="primary" onClick={nueva}>
            <Plus /> Nueva regla
          </Button>
        }
      />
      <div className={cn("grid gap-grid", detalle && "xl:grid-cols-[1.5fr_1fr]")}>
        <Card>
          <CardHeader
            title="Reglas registradas"
            meta={
              <div role="group" aria-label="Filtrar por estado" className="flex flex-wrap gap-1">
                {FILTROS.map((f) => (
                  <Button
                    key={f.texto}
                    size="sm"
                    variant={filtro === f.valor ? "primary" : "secondary"}
                    aria-pressed={filtro === f.valor}
                    onClick={() => setFiltro(f.valor)}
                  >
                    {f.texto}
                  </Button>
                ))}
              </div>
            }
          />
          <DataTable
            testId="tabla-reglas"
            columnas={columnas}
            filas={reglas.data ?? []}
            claveFila={(r) => r.id}
            busqueda="Buscar por nombre, acción o estado…"
            cargando={reglas.isLoading}
            error={reglas.isError ? mensajeError(reglas.error) : null}
            onReintentar={() => reglas.refetch()}
            onFila={(r) => setSeleccionada(r.id)}
            seleccionada={seleccionada}
            vacio={
              <EmptyState
                icono={ListChecks}
                titulo={filtro ? "No hay reglas con ese estado" : "Aún no hay reglas"}
                descripcion="Escribe tu primera regla o carga un archivo .cnl."
                accion={
                  <Button variant="primary" onClick={nueva}>
                    <Plus /> Nueva regla
                  </Button>
                }
              />
            }
            acciones={(r) => (
              <>
                <Button
                  size="sm"
                  variant="ghost"
                  onClick={() => editar(r)}
                  aria-label={`Editar ${r.nombre}`}
                >
                  <PenLine />
                </Button>
                <BotonEstado regla={r} />
              </>
            )}
          />
        </Card>
        {detalle && (
          <Detalle
            regla={detalle}
            onCerrar={() => setSeleccionada(null)}
            onEditar={() => editar(detalle)}
          />
        )}
      </div>
    </>
  );
}
