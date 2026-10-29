import { useQuery } from "@tanstack/react-query";
import { AlertTriangle, BarChart3, Play, RefreshCw, Table2 } from "lucide-react";
import { useState, type ReactNode } from "react";
import { Link } from "react-router-dom";
import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  LabelList,
  Line,
  LineChart,
  Pie,
  PieChart,
  ReferenceLine,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

import { api } from "@/api/client";
import type { Accion, Regla } from "@/api/modelos";
import { PageHeader } from "@/app/layout/PageHeader";
import { useTema } from "@/app/tema";
import { EmptyState } from "@/components/EmptyState";
import { KpiTile } from "@/components/KpiTile";
import { Button } from "@/components/ui/button";
import { Card, CardHeader } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { mensajeError } from "@/features/compilar/useCompilar";
import { esHoy, fechaLocal, histograma, paleta, porDia } from "@/lib/graficos";
import { formatoEntero, formatoFecha, formatoMs } from "@/lib/utils";

const ALTO = 240;
const FASES: Record<string, string> = {
  LEXICO: "Léxico",
  SINTACTICO: "Sintáctico",
  SEMANTICO: "Semántico",
};
const ACCIONES: Accion[] = ["BLOQUEAR", "REVISAR", "PERMITIR"];
const TOOLTIP = {
  contentStyle: {
    background: "rgb(var(--card))",
    border: "1px solid rgb(var(--line))",
    borderRadius: 8,
    fontSize: 12,
    color: "rgb(var(--text))",
  },
  labelStyle: { color: "rgb(var(--text))", fontWeight: 600 },
  cursor: { fill: "rgb(var(--chip))", stroke: "rgb(var(--line))" },
};

interface Fila {
  etiqueta: string;
  valores: (string | number)[];
}

/** Tarjeta de gráfica con su alternativa en tabla (accesibilidad y lectura exacta). */
function Grafica({
  titulo,
  meta,
  columnas,
  filas,
  vacio,
  aviso,
  children,
  className,
}: {
  titulo: string;
  meta?: string;
  columnas: string[];
  filas: Fila[];
  vacio?: string;
  /** Mensaje sobre los datos (p. ej. que ya no reflejan las reglas activas). */
  aviso?: ReactNode;
  children: ReactNode;
  className?: string;
}) {
  const [tabla, setTabla] = useState(false);
  return (
    <Card className={className}>
      <CardHeader
        title={titulo}
        meta={
          <>
            {meta && <span className="hidden sm:inline">{meta}</span>}
            {filas.length > 0 && (
              <Button
                size="sm"
                variant="ghost"
                aria-pressed={tabla}
                onClick={() => setTabla(!tabla)}
              >
                {tabla ? <BarChart3 /> : <Table2 />} {tabla ? "Ver gráfica" : "Ver como tabla"}
              </Button>
            )}
          </>
        }
      />
      {aviso}
      {!filas.length ? (
        <EmptyState icono={BarChart3} titulo="Sin datos" descripcion={vacio} />
      ) : tabla ? (
        <div className="max-h-[260px] overflow-auto">
          <table className="w-full border-collapse text-meta">
            <thead className="sticky top-0 bg-bg text-left text-[11px] uppercase tracking-wide text-muted">
              <tr>
                {columnas.map((c) => (
                  <th key={c} scope="col" className="px-3 py-2">
                    {c}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {filas.map((f) => (
                <tr key={f.etiqueta} className="border-t border-line">
                  <th scope="row" className="px-3 py-1.5 text-left font-medium">
                    {f.etiqueta}
                  </th>
                  {f.valores.map((v, i) => (
                    <td key={i} className="px-3 py-1.5 tabular-nums">
                      {v}
                    </td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <div className="px-2 py-3" style={{ minHeight: ALTO + 24 }}>
          {children}
        </div>
      )}
    </Card>
  );
}

/** Las decisiones son una foto de la última simulación: si después cambiaron las reglas
 * (activar, desactivar o editar), se avisa para no confundirlas con el estado actual. */
function AvisoSimulacion({ fecha, reglas }: { fecha: string | null; reglas: Regla[] }) {
  if (!fecha) return null;
  const momento = fechaLocal(fecha).getTime();
  const cambiadas = reglas.filter(
    (r) => fechaLocal(r.actualizado_en ?? r.creado_en ?? fecha).getTime() > momento,
  );
  if (!cambiadas.length) return null;
  const ejemplo = cambiadas[0];
  return (
    <div
      role="status"
      className="flex flex-wrap items-center gap-x-3 gap-y-1.5 border-b border-line bg-warning-bg px-3.5 py-2 text-meta text-warning"
    >
      <AlertTriangle className="size-4 shrink-0" aria-hidden />
      <span className="min-w-0 flex-1">
        Las reglas cambiaron después de esta simulación (
        {cambiadas.length === 1 ? "1 regla" : `${cambiadas.length} reglas`}, p. ej. «
        {ejemplo.nombre}» ahora está {ejemplo.estado.toLowerCase()}): estos resultados ya no
        reflejan las reglas activas.
      </span>
      <Button asChild size="sm">
        <Link to="/simulacion">
          <Play /> Volver a simular
        </Link>
      </Button>
    </div>
  );
}

function Leyenda({ items }: { items: { texto: string; color: string; punteado?: boolean }[] }) {
  return (
    <ul className="flex flex-wrap justify-center gap-x-4 gap-y-1 px-3 pb-1 text-meta text-muted">
      {items.map((i) => (
        <li key={i.texto} className="flex items-center gap-1.5">
          <svg width="18" height="8" aria-hidden>
            <line
              x1="1"
              y1="4"
              x2="17"
              y2="4"
              stroke={i.color}
              strokeWidth="2.5"
              strokeDasharray={i.punteado ? "4 3" : undefined}
            />
          </svg>
          {i.texto}
        </li>
      ))}
    </ul>
  );
}

export default function DashboardPage() {
  const tema = useTema((s) => s.tema);
  const colores = paleta(tema);
  const metricas = useQuery({ queryKey: ["metricas"], queryFn: api.metricas });
  const compilaciones = useQuery({
    queryKey: ["compilaciones", "dashboard"],
    queryFn: () => api.compilaciones(null, 500),
  });
  const activas = useQuery({ queryKey: ["reglas", "ACTIVA"], queryFn: () => api.reglas("ACTIVA") });
  const reglas = useQuery({ queryKey: ["reglas", ""], queryFn: () => api.reglas() });
  const cargando = metricas.isLoading || compilaciones.isLoading;
  const eje = {
    stroke: colores.rejilla,
    tick: { fill: colores.eje, fontSize: 11 },
    tickLine: false,
  };

  const m = metricas.data;
  const lista = compilaciones.data ?? [];
  const total = m?.compilaciones.total ?? 0;
  const exitosas = m?.compilaciones.exitosas ?? 0;
  const dias = porDia(lista);
  const fases = Object.entries(m?.errores_por_fase ?? {}).map(([fase, n]) => ({
    fase: FASES[fase] ?? fase,
    n,
  }));
  const codigos = Object.entries(m?.errores_por_codigo ?? {})
    .map(([codigo, n]) => ({ codigo, n }))
    .sort((a, b) => b.n - a.n);
  const decisiones = ACCIONES.map((a) => ({ accion: a, n: m?.decisiones[a] ?? 0 }));
  const totalDecisiones = decisiones.reduce((s, d) => s + d.n, 0);
  const porciones = decisiones.filter((d) => d.n > 0); // una porción en 0 dejaría una ranura vacía
  const latencias = histograma(lista.map((c) => c.tiempo_ms));
  const p50 = m?.latencia_compilacion_ms.p50 ?? 0;
  const p95 = m?.latencia_compilacion_ms.p95 ?? 0;

  const refrescar = () => {
    void metricas.refetch();
    void compilaciones.refetch();
    void activas.refetch();
    void reglas.refetch();
  };

  return (
    <>
      <PageHeader
        migas={["Operación", "Dashboard"]}
        titulo="Dashboard"
        acciones={
          <Button onClick={refrescar} loading={metricas.isFetching}>
            {!metricas.isFetching && <RefreshCw />} Actualizar
          </Button>
        }
      />
      {metricas.isError && (
        <p
          role="alert"
          className="mb-3.5 flex items-center justify-between gap-2 rounded-card bg-danger-bg px-3.5 py-2.5 text-cuerpo text-danger"
        >
          {mensajeError(metricas.error)}
          <Button size="sm" onClick={refrescar}>
            <RefreshCw /> Reintentar
          </Button>
        </p>
      )}
      <div className="mb-3.5 grid grid-cols-2 gap-grid lg:grid-cols-4">
        <KpiTile
          etiqueta="Reglas activas"
          valor={activas.data?.length ?? "—"}
          cargando={activas.isLoading}
          testId="kpi-reglas-activas"
        />
        <KpiTile
          etiqueta="Compilaciones de hoy"
          valor={formatoEntero(lista.filter((c) => esHoy(c.creado_en)).length)}
          cargando={cargando}
          detalle={`${formatoEntero(total)} en total`}
          testId="kpi-compilaciones-hoy"
        />
        <KpiTile
          etiqueta="Compilaciones exitosas"
          valor={
            total
              ? `${((exitosas / total) * 100).toLocaleString("es", { maximumFractionDigits: 1 })} %`
              : "—"
          }
          tono={total && exitosas / total >= 0.5 ? "success" : "default"}
          cargando={cargando}
          detalle={`${formatoEntero(exitosas)} de ${formatoEntero(total)}`}
          testId="kpi-exitosas"
        />
        <KpiTile
          etiqueta="p95 de compilación"
          valor={total ? formatoMs(p95) : "—"}
          tono={p95 <= 10 ? "success" : "warning"}
          cargando={cargando}
          detalle="meta RNF1 ≤ 10 ms"
          testId="kpi-p95"
        />
      </div>

      {cargando ? (
        <div className="grid gap-grid xl:grid-cols-2">
          {[0, 1, 2, 3].map((i) => (
            <Skeleton key={i} className="h-[310px]" />
          ))}
        </div>
      ) : (
        <div className="grid gap-grid xl:grid-cols-2">
          <Grafica
            titulo="Compilaciones en el tiempo"
            meta="por día · últimas 500"
            columnas={["Día", "Sin errores", "Con errores"]}
            filas={dias.map((d) => ({ etiqueta: d.etiqueta, valores: [d.ok, d.error] }))}
            vacio="Compila reglas para ver su evolución."
            className="xl:col-span-2"
          >
            {dias.length < 2 ? (
              <ResponsiveContainer width="100%" height={ALTO}>
                <BarChart
                  data={dias}
                  margin={{ top: 20, right: 24, bottom: 0, left: -12 }}
                  barCategoryGap="35%"
                  barGap={2}
                >
                  <CartesianGrid stroke={colores.rejilla} vertical={false} />
                  <XAxis dataKey="etiqueta" {...eje} />
                  <YAxis allowDecimals={false} {...eje} axisLine={false} />
                  <Tooltip {...TOOLTIP} />
                  <Bar
                    dataKey="ok"
                    name="Sin errores"
                    fill={colores.ok}
                    radius={[4, 4, 0, 0]}
                    maxBarSize={56}
                    isAnimationActive={false}
                  >
                    <LabelList dataKey="ok" position="top" fill={colores.eje} fontSize={11} />
                  </Bar>
                  <Bar
                    dataKey="error"
                    name="Con errores"
                    fill={colores.error}
                    radius={[4, 4, 0, 0]}
                    maxBarSize={56}
                    isAnimationActive={false}
                  >
                    <LabelList dataKey="error" position="top" fill={colores.eje} fontSize={11} />
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <ResponsiveContainer width="100%" height={ALTO}>
                <LineChart data={dias} margin={{ top: 16, right: 24, bottom: 0, left: -12 }}>
                  <CartesianGrid stroke={colores.rejilla} vertical={false} />
                  <XAxis dataKey="etiqueta" {...eje} />
                  <YAxis allowDecimals={false} {...eje} axisLine={false} />
                  <Tooltip {...TOOLTIP} cursor={{ stroke: colores.eje, strokeDasharray: "3 3" }} />
                  <Line
                    type="monotone"
                    dataKey="ok"
                    name="Sin errores"
                    stroke={colores.ok}
                    strokeWidth={2}
                    dot={{ r: 4, strokeWidth: 2, stroke: colores.superficie, fill: colores.ok }}
                    activeDot={{ r: 6 }}
                    isAnimationActive={false}
                  >
                    {dias.length <= 10 && (
                      <LabelList
                        dataKey="ok"
                        position="top"
                        offset={10}
                        fill={colores.eje}
                        fontSize={11}
                      />
                    )}
                  </Line>
                  <Line
                    type="monotone"
                    dataKey="error"
                    name="Con errores"
                    stroke={colores.error}
                    strokeWidth={2}
                    strokeDasharray="5 4"
                    dot={{ r: 4, strokeWidth: 2, stroke: colores.superficie, fill: colores.error }}
                    activeDot={{ r: 6 }}
                    isAnimationActive={false}
                  >
                    {dias.length <= 10 && (
                      <LabelList
                        dataKey="error"
                        position="bottom"
                        offset={10}
                        fill={colores.eje}
                        fontSize={11}
                      />
                    )}
                  </Line>
                </LineChart>
              </ResponsiveContainer>
            )}
            <Leyenda
              items={[
                { texto: "Sin errores", color: colores.ok },
                dias.length < 2
                  ? { texto: "Con errores", color: colores.error }
                  : { texto: "Con errores (punteada)", color: colores.error, punteado: true },
              ]}
            />
          </Grafica>

          <Grafica
            titulo="Errores por fase"
            meta="diagnósticos de severidad ERROR"
            columnas={["Fase", "Errores"]}
            filas={
              fases.some((f) => f.n) ? fases.map((f) => ({ etiqueta: f.fase, valores: [f.n] })) : []
            }
            vacio="Todavía no hay compilaciones con errores."
          >
            <ResponsiveContainer width="100%" height={ALTO}>
              <BarChart
                data={fases}
                margin={{ top: 20, right: 12, bottom: 0, left: -12 }}
                barCategoryGap="30%"
              >
                <CartesianGrid stroke={colores.rejilla} vertical={false} />
                <XAxis dataKey="fase" {...eje} />
                <YAxis allowDecimals={false} {...eje} axisLine={false} />
                <Tooltip {...TOOLTIP} />
                <Bar
                  dataKey="n"
                  name="Errores"
                  fill={colores.serie}
                  radius={[4, 4, 0, 0]}
                  isAnimationActive={false}
                >
                  <LabelList dataKey="n" position="top" fill={colores.eje} fontSize={11} />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </Grafica>

          <Grafica
            titulo="Errores por código"
            meta="LEX · SIN · SEM"
            columnas={["Código", "Errores"]}
            filas={codigos.map((c) => ({ etiqueta: c.codigo, valores: [c.n] }))}
            vacio="Todavía no hay compilaciones con errores."
          >
            <ResponsiveContainer width="100%" height={ALTO}>
              <BarChart
                data={codigos}
                layout="vertical"
                margin={{ top: 0, right: 32, bottom: 0, left: 4 }}
                barCategoryGap="25%"
              >
                <CartesianGrid stroke={colores.rejilla} horizontal={false} />
                <XAxis type="number" allowDecimals={false} {...eje} />
                <YAxis
                  type="category"
                  dataKey="codigo"
                  width={56}
                  {...eje}
                  tick={{ fill: colores.eje, fontSize: 11, fontFamily: "JetBrains Mono" }}
                />
                <Tooltip {...TOOLTIP} />
                <Bar
                  dataKey="n"
                  name="Errores"
                  fill={colores.serie}
                  radius={[0, 4, 4, 0]}
                  isAnimationActive={false}
                >
                  <LabelList dataKey="n" position="right" fill={colores.eje} fontSize={11} />
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </Grafica>

          <Grafica
            titulo="Decisiones de la última simulación"
            meta={
              m?.simulacion_fecha
                ? `${formatoFecha(m.simulacion_fecha)} · ${formatoEntero(totalDecisiones)} transacciones`
                : undefined
            }
            aviso={
              <AvisoSimulacion fecha={m?.simulacion_fecha ?? null} reglas={reglas.data ?? []} />
            }
            columnas={["Decisión", "Transacciones", "%"]}
            filas={
              totalDecisiones
                ? decisiones.map((d) => ({
                    etiqueta: d.accion,
                    valores: [
                      formatoEntero(d.n),
                      `${((d.n / totalDecisiones) * 100).toLocaleString("es", { maximumFractionDigits: 1 })} %`,
                    ],
                  }))
                : []
            }
            vacio="Ejecuta una simulación para ver cómo deciden las reglas activas."
          >
            <div className="grid h-full grid-cols-[1.2fr_1fr] items-center">
              <ResponsiveContainer width="100%" height={ALTO}>
                <PieChart>
                  <defs>
                    {/* trama diagonal: BLOQUEAR no depende solo del color (daltonismo rojo/verde) */}
                    <pattern
                      id="trama-bloquear"
                      width="6"
                      height="6"
                      patternUnits="userSpaceOnUse"
                      patternTransform="rotate(45)"
                    >
                      <rect width="6" height="6" fill={colores.estado.BLOQUEAR} />
                      <line
                        x1="0"
                        y1="0"
                        x2="0"
                        y2="6"
                        stroke={colores.superficie}
                        strokeWidth="1.5"
                        strokeOpacity="0.55"
                      />
                    </pattern>
                  </defs>
                  <Tooltip {...TOOLTIP} />
                  <Pie
                    data={porciones}
                    dataKey="n"
                    nameKey="accion"
                    innerRadius="55%"
                    outerRadius="85%"
                    paddingAngle={porciones.length > 1 ? 1 : 0}
                    stroke={colores.superficie}
                    strokeWidth={2}
                    isAnimationActive={false}
                  >
                    {porciones.map((d) => (
                      <Cell
                        key={d.accion}
                        fill={
                          d.accion === "BLOQUEAR"
                            ? "url(#trama-bloquear)"
                            : colores.estado[d.accion]
                        }
                      />
                    ))}
                  </Pie>
                </PieChart>
              </ResponsiveContainer>
              <ul className="flex flex-col gap-2 pr-4 text-meta">
                {decisiones.map((d) => (
                  <li key={d.accion} className="flex items-center gap-2">
                    <svg width="12" height="12" aria-hidden>
                      <rect
                        width="12"
                        height="12"
                        rx="3"
                        fill={
                          d.accion === "BLOQUEAR"
                            ? "url(#trama-bloquear)"
                            : colores.estado[d.accion]
                        }
                      />
                    </svg>
                    <span className="font-semibold">{d.accion}</span>
                    <span className="ml-auto tabular-nums text-muted">
                      {totalDecisiones
                        ? `${((d.n / totalDecisiones) * 100).toLocaleString("es", { maximumFractionDigits: 1 })} %`
                        : "—"}
                    </span>
                  </li>
                ))}
              </ul>
            </div>
          </Grafica>

          <Grafica
            titulo="Latencia de compilación"
            meta="histograma · últimas 500"
            columnas={["Rango (ms)", "Compilaciones"]}
            filas={latencias.map((c) => ({ etiqueta: c.etiqueta, valores: [c.cantidad] }))}
            vacio="Compila reglas para ver su latencia."
          >
            <ResponsiveContainer width="100%" height={ALTO}>
              <BarChart
                data={latencias}
                margin={{ top: 20, right: 12, bottom: 0, left: -12 }}
                barCategoryGap={2}
              >
                <CartesianGrid stroke={colores.rejilla} vertical={false} />
                <XAxis dataKey="etiqueta" {...eje} interval="preserveStartEnd" />
                <YAxis allowDecimals={false} {...eje} axisLine={false} />
                <Tooltip
                  {...TOOLTIP}
                  formatter={(v) => [v, "Compilaciones"]}
                  labelFormatter={(l) => `${l} ms`}
                />
                <Bar
                  dataKey="cantidad"
                  name="Compilaciones"
                  fill={colores.serie}
                  radius={[4, 4, 0, 0]}
                  isAnimationActive={false}
                />
                {latencias.length > 0 && (
                  <>
                    <ReferenceLine
                      x={latencias.find((c) => p50 < c.fin)?.etiqueta}
                      stroke={colores.eje}
                      strokeDasharray="3 3"
                      label={{ value: "p50", fill: colores.eje, fontSize: 11, position: "top" }}
                    />
                    <ReferenceLine
                      x={latencias.find((c) => p95 < c.fin)?.etiqueta}
                      stroke={colores.eje}
                      strokeDasharray="3 3"
                      label={{ value: "p95", fill: colores.eje, fontSize: 11, position: "top" }}
                    />
                  </>
                )}
              </BarChart>
            </ResponsiveContainer>
          </Grafica>
        </div>
      )}
    </>
  );
}
