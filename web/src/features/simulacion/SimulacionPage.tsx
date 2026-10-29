import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { AlertTriangle, FlaskConical, Play } from "lucide-react";
import { useEffect, useState, type FormEvent } from "react";
import { Link } from "react-router-dom";

import { api } from "@/api/client";
import type { FilaMuestra, ResumenSimulacion } from "@/api/modelos";
import { PageHeader } from "@/app/layout/PageHeader";
import { DataTable, type Columna } from "@/components/DataTable";
import { EmptyState } from "@/components/EmptyState";
import { KpiTile } from "@/components/KpiTile";
import { AccionBadge } from "@/components/StatusBadge";
import { Button } from "@/components/ui/button";
import { Card, CardBody, CardHeader } from "@/components/ui/card";
import { mensajeError } from "@/features/compilar/useCompilar";
import { formatoEntero, formatoMs } from "@/lib/utils";

const MAX = 100_000;
const DINERO = new Intl.NumberFormat("es", { minimumFractionDigits: 2, maximumFractionDigits: 2 });

function porcentaje(parte: number, total: number): string {
  return total
    ? `${((parte / total) * 100).toLocaleString("es", { maximumFractionDigits: 1 })} % del lote`
    : "";
}

const COLUMNAS: Columna<FilaMuestra>[] = [
  { clave: "tx", titulo: "Tx", valor: (f) => f.tx_id, className: "tabular-nums text-muted" },
  {
    clave: "monto",
    titulo: "Monto (S/)",
    valor: (f) => f.monto_tx,
    render: (f) => DINERO.format(f.monto_tx),
    className: "tabular-nums",
  },
  {
    clave: "promedio",
    titulo: "Promedio 30 d",
    valor: (f) => f.promedio_30d,
    render: (f) => DINERO.format(f.promedio_30d),
    className: "tabular-nums text-muted",
  },
  { clave: "pais", titulo: "País", valor: (f) => f.pais_origen, className: "font-mono" },
  { clave: "canal", titulo: "Canal", valor: (f) => f.canal },
  { clave: "hora", titulo: "Hora", valor: (f) => f.hora_tx, className: "tabular-nums" },
  {
    clave: "decision",
    titulo: "Decisión",
    valor: (f) => f.decision,
    render: (f) => <AccionBadge accion={f.decision} />,
  },
  {
    clave: "regla",
    titulo: "Regla aplicada",
    valor: (f) => f.regla ?? (f.regla_id ? `#${f.regla_id}` : null),
    render: (f) =>
      f.regla_id ? (
        (f.regla ?? `Regla #${f.regla_id}`)
      ) : (
        <span className="text-muted">ninguna (PERMITIR por defecto)</span>
      ),
  },
  {
    clave: "fraude",
    titulo: "Fraude simulado",
    valor: (f) => (f.es_fraude_simulado ? "Sí" : "No"),
    render: (f) =>
      f.es_fraude_simulado ? (
        <b className="text-danger">Sí</b>
      ) : (
        <span className="text-muted">No</span>
      ),
  },
];

function Progreso({ n }: { n: number }) {
  const [inicio] = useState(() => performance.now());
  const [ms, setMs] = useState(0);
  useEffect(() => {
    const t = setInterval(() => setMs(performance.now() - inicio), 100);
    return () => clearInterval(t);
  }, [inicio]);
  return (
    <div role="status" aria-live="polite" className="flex flex-col gap-1.5">
      <div
        className="h-1.5 overflow-hidden rounded-full bg-chip"
        role="progressbar"
        aria-label="Simulación en curso"
        aria-busy="true"
      >
        <div className="h-full w-1/3 animate-[deslizar_1.2s_ease-in-out_infinite] rounded-full bg-primary" />
      </div>
      <p className="text-meta text-muted">
        Evaluando {formatoEntero(n)} transacciones…{" "}
        {(ms / 1000).toLocaleString("es", { maximumFractionDigits: 1 })} s
      </p>
    </div>
  );
}

function Resultados({ r }: { r: ResumenSimulacion }) {
  const d = r.decisiones;
  const f = r.fraude;
  return (
    <>
      <div className="grid grid-cols-2 gap-2 md:grid-cols-3 xl:grid-cols-6">
        <KpiTile
          etiqueta="Bloqueadas"
          valor={formatoEntero(d.BLOQUEAR ?? 0)}
          tono="danger"
          detalle={porcentaje(d.BLOQUEAR ?? 0, r.n_transacciones)}
          testId="kpi-bloqueadas"
        />
        <KpiTile
          etiqueta="En revisión"
          valor={formatoEntero(d.REVISAR ?? 0)}
          tono="warning"
          detalle={porcentaje(d.REVISAR ?? 0, r.n_transacciones)}
          testId="kpi-revision"
        />
        <KpiTile
          etiqueta="Permitidas"
          valor={formatoEntero(d.PERMITIR ?? 0)}
          tono="success"
          detalle={porcentaje(d.PERMITIR ?? 0, r.n_transacciones)}
          testId="kpi-permitidas"
        />
        <KpiTile
          etiqueta="Latencia p50"
          valor={formatoMs(r.latencia_ms.p50 ?? 0)}
          detalle="por transacción"
          testId="kpi-p50"
        />
        <KpiTile
          etiqueta="Latencia p95"
          valor={formatoMs(r.latencia_ms.p95 ?? 0)}
          tono={(r.latencia_ms.p95 ?? 0) <= 1 ? "success" : "warning"}
          detalle="meta RNF1 ≤ 1 ms"
          testId="kpi-p95"
        />
        <KpiTile
          etiqueta="Duración total"
          valor={formatoMs(r.duracion_ms)}
          detalle={`${r.reglas_activas} reglas activas`}
          testId="kpi-duracion"
        />
      </div>
      <Card>
        <CardHeader
          title="Fraude simulado frente a lo que marcaron las reglas"
          meta="lote sintético con etiqueta de fraude"
        />
        <div className="grid grid-cols-2 gap-2 p-3.5 md:grid-cols-4">
          <KpiTile etiqueta="Fraudes en el lote" valor={formatoEntero(f.simulado ?? 0)} />
          <KpiTile
            etiqueta="Detectados"
            valor={formatoEntero(f.detectado ?? 0)}
            tono="success"
            detalle={
              f.simulado
                ? porcentaje(f.detectado ?? 0, f.simulado).replace(" del lote", " de los fraudes")
                : ""
            }
          />
          <KpiTile
            etiqueta="No detectados"
            valor={formatoEntero(f.no_detectado ?? 0)}
            tono={f.no_detectado ? "danger" : "default"}
          />
          <KpiTile
            etiqueta="Falsas alarmas"
            valor={formatoEntero(f.falsas_alarmas ?? 0)}
            tono={f.falsas_alarmas ? "warning" : "default"}
          />
        </div>
      </Card>
      <Card>
        <CardHeader
          title="Muestra de transacciones"
          meta="la mitad marcadas por alguna regla · regla aplicada en cada una"
        />
        <DataTable
          testId="tabla-muestra"
          columnas={COLUMNAS}
          filas={r.muestra as unknown as FilaMuestra[]}
          claveFila={(m) => m.tx_id}
          tamPagina={10}
        />
      </Card>
    </>
  );
}

export default function SimulacionPage() {
  const cliente = useQueryClient();
  const [n, setN] = useState(10_000);
  const [semilla, setSemilla] = useState(42);
  const activas = useQuery({ queryKey: ["reglas", "ACTIVA"], queryFn: () => api.reglas("ACTIVA") });
  const simulacion = useMutation({
    mutationFn: () => api.simular(n, semilla),
    onSuccess: () => cliente.invalidateQueries({ queryKey: ["metricas"] }),
  });

  const enviar = (e: FormEvent) => {
    e.preventDefault();
    simulacion.mutate();
  };
  const sinReglas = activas.data !== undefined && activas.data.length === 0;

  return (
    <>
      <PageHeader migas={["Operación", "Simulación"]} titulo="Simulación de reglas activas" />
      <div className="flex flex-col gap-grid">
        <Card>
          <CardBody>
            <form onSubmit={enviar} className="flex flex-wrap items-end gap-3">
              <label className="flex flex-col gap-1 text-meta font-semibold">
                Transacciones
                <input
                  type="number"
                  min={1}
                  max={MAX}
                  required
                  value={n}
                  onChange={(e) => setN(Number(e.target.value))}
                  className="h-9 w-40 rounded-control border border-line bg-card px-3 text-cuerpo font-normal tabular-nums"
                />
              </label>
              <label className="flex flex-col gap-1 text-meta font-semibold">
                Semilla
                <input
                  type="number"
                  required
                  value={semilla}
                  onChange={(e) => setSemilla(Number(e.target.value))}
                  className="h-9 w-28 rounded-control border border-line bg-card px-3 text-cuerpo font-normal tabular-nums"
                />
              </label>
              <Button
                type="submit"
                variant="primary"
                loading={simulacion.isPending}
                data-testid="btn-simular"
              >
                {!simulacion.isPending && <Play />} Ejecutar simulación
              </Button>
              <p className="basis-full text-meta text-muted md:basis-auto">
                Misma semilla, mismo lote: así se comparan versiones de las reglas. Máximo{" "}
                {formatoEntero(MAX)} transacciones.
              </p>
            </form>
            {sinReglas && (
              <p
                role="status"
                className="mt-3 flex items-center gap-2 rounded-control bg-warning-bg px-3 py-2 text-meta text-warning"
              >
                <AlertTriangle className="size-4 shrink-0" aria-hidden />
                No hay reglas activas: todas las transacciones se permitirán.{" "}
                <Link to="/reglas" className="font-semibold underline">
                  Activar reglas
                </Link>
              </p>
            )}
            {simulacion.isPending && (
              <div className="mt-4">
                <Progreso n={n} />
              </div>
            )}
            {simulacion.isError && (
              <p
                role="alert"
                className="mt-3 rounded-control bg-danger-bg px-3 py-2 text-meta text-danger"
              >
                {mensajeError(simulacion.error)}
              </p>
            )}
          </CardBody>
        </Card>
        {simulacion.data ? (
          <Resultados r={simulacion.data} />
        ) : (
          !simulacion.isPending && (
            <Card>
              <EmptyState
                icono={FlaskConical}
                titulo="Aún no hay resultados"
                descripcion="Ejecuta la simulación para ver cuántas transacciones bloquean, revisan o permiten las reglas activas."
              />
            </Card>
          )
        )}
      </div>
    </>
  );
}
