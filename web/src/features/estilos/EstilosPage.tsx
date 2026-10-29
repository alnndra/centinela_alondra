import { Download, FileCode2, Moon, Play, Power, PowerOff, Save, Sun, Upload } from "lucide-react";
import { useRef, useState, type ReactNode } from "react";
import { toast } from "sonner";

import type { Diagnostico, Regla, Token } from "@/api/modelos";
import { PageHeader } from "@/app/layout/PageHeader";
import { useTema } from "@/app/tema";
import { AutomataPanel } from "@/components/AutomataPanel";
import { CodeBlock } from "@/components/CodeBlock";
import { CodeEditor, type CodeEditorHandle } from "@/components/CodeEditor";
import { ConfirmDialog } from "@/components/ConfirmDialog";
import { DataTable, type Columna } from "@/components/DataTable";
import { DerivationView } from "@/components/DerivationView";
import { DiagnosticList } from "@/components/DiagnosticList";
import { DiagramViewer } from "@/components/DiagramViewer";
import { EmptyState } from "@/components/EmptyState";
import { FileDropzone } from "@/components/FileDropzone";
import { GrammarView } from "@/components/GrammarView";
import { KpiTile } from "@/components/KpiTile";
import { PhaseStepper } from "@/components/PhaseStepper";
import { RuleBuilder } from "@/components/RuleBuilder";
import { AccionBadge, StatusBadge, TokenChip } from "@/components/StatusBadge";
import { TokenTable } from "@/components/TokenTable";
import { Button } from "@/components/ui/button";
import { Card, CardBody, CardHeader } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { fasesDesdeResultado, fasesIniciales, type Fase } from "@/lib/fases";
import { cn, formatoFecha, formatoMs } from "@/lib/utils";

import { MUESTRAS } from "./muestras";

const REF = MUESTRAS.referencia;
type Caso = "referencia" | "L01" | "S02" | "E02";

const CASOS: Record<Caso, { codigo: string; diagnosticos: Diagnostico[] }> = {
  referencia: { codigo: REF.codigo_fuente, diagnosticos: [] },
  L01: { codigo: MUESTRAS.casos.L01, diagnosticos: MUESTRAS.diagnosticosCasos.L01 },
  S02: { codigo: MUESTRAS.casos.S02, diagnosticos: MUESTRAS.diagnosticosCasos.S02 },
  E02: { codigo: MUESTRAS.casos.E02, diagnosticos: MUESTRAS.diagnosticosCasos.E02 },
};

const COLORES: { token: string; uso: string }[] = [
  { token: "primary", uso: "Botón principal, pestaña activa" },
  { token: "primary-hover", uso: "Hover del primario" },
  { token: "bg", uso: "Fondo de la app" },
  { token: "card", uso: "Tarjetas" },
  { token: "line", uso: "Bordes y divisores" },
  { token: "text", uso: "Texto principal" },
  { token: "muted", uso: "Texto secundario" },
  { token: "chip", uso: "Chips de token y constructor" },
  { token: "success", uso: "Fase OK, PERMITIR" },
  { token: "success-bg", uso: "Fondo de éxito" },
  { token: "warning", uso: "Advertencias, REVISAR" },
  { token: "warning-bg", uso: "Fondo de advertencia" },
  { token: "danger", uso: "Errores, BLOQUEAR" },
  { token: "danger-bg", uso: "Fondo de error" },
];

const DIAGRAMA = [
  ["#1F3864", "Borde"],
  ["#D9E2F3", "No terminal"],
  ["#FCE4D6", "Operación"],
  ["#E2EFDA", "Salida / lista"],
] as const;

const TIPOGRAFIA: { clase: string; muestra: string; spec: string }[] = [
  { clase: "text-kpi font-bold", muestra: "1,4 ms", spec: "24 · KPI" },
  {
    clase: "text-titulo font-bold",
    muestra: "Compilar regla antifraude",
    spec: "20 · título de página",
  },
  {
    clase: "text-subtitulo font-semibold",
    muestra: "Resultado — Traducción",
    spec: "16 · subtítulo",
  },
  {
    clase: "text-destacado font-semibold",
    muestra: "Compilación exitosa",
    spec: "14 · cuerpo destacado",
  },
  {
    clase: "text-cuerpo",
    muestra: "El analista entiende qué pasó sin leer código.",
    spec: "13 · cuerpo",
  },
  { clase: "text-meta text-muted", muestra: "reglas.cnl · UTF-8", spec: "12 · meta" },
  {
    clase: "font-mono text-[12.5px]",
    muestra: "SI MONTO_TX > PROMEDIO_30D * 3",
    spec: "JetBrains Mono · código",
  },
];

const ESTADOS = ["BORRADOR", "COMPILADA", "ACTIVA", "INACTIVA"] as const;
const ACCIONES = ["BLOQUEAR", "REVISAR", "PERMITIR"] as const;

/** Reglas ficticias para mostrar la DataTable (orden, búsqueda y paginación). */
const REGLAS: Regla[] = Array.from({ length: 13 }, (_, i) => ({
  id: i + 1,
  nombre:
    ["Monto atipico extranjero", "Muchos intentos", "Madrugada internacional", "Tarjeta nueva QR"][
      i % 4
    ] + (i >= 4 ? ` ${i}` : ""),
  codigo_fuente: "",
  estado: ESTADOS[i % 4],
  prioridad: i % 5 === 4 ? null : (i % 5) + 1,
  accion: ACCIONES[i % 3],
  version: 1 + (i % 3),
  sql_generado: null,
  python_generado: null,
  ast_json: null,
  creado_por: "analista",
  creado_en: new Date(Date.UTC(2026, 9, 29 - i, 15, 30)).toISOString(),
  actualizado_en: null,
}));

const COLUMNAS: Columna<Regla>[] = [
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
    titulo: "Fecha",
    valor: (r) => r.creado_en,
    render: (r) => formatoFecha(r.creado_en),
  },
];

const AFD_PROTOTIPO = `<svg xmlns="http://www.w3.org/2000/svg" width="560" height="150" viewBox="0 0 560 150" font-family="Arial"><defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8z" fill="#1F3864"/></marker></defs><line x1="20" y1="75" x2="70" y2="75" stroke="#1F3864" stroke-width="1.6" marker-end="url(#a)"/><circle cx="100" cy="75" r="26" fill="#fff" stroke="#1F3864" stroke-width="1.6"/><text x="100" y="80" text-anchor="middle" font-size="15">q0</text><line x1="126" y1="75" x2="300" y2="75" stroke="#1F3864" stroke-width="1.6" marker-end="url(#a)"/><text x="213" y="66" text-anchor="middle" font-size="13">letra (A–Z) | '_'</text><circle cx="330" cy="75" r="26" fill="#EEF2FA" stroke="#1F3864" stroke-width="1.6"/><circle cx="330" cy="75" r="21" fill="none" stroke="#1F3864" stroke-width="1.4"/><text x="330" y="80" text-anchor="middle" font-size="15">q1</text><path d="M318,50 C305,15 355,15 342,50" fill="none" stroke="#1F3864" stroke-width="1.6" marker-end="url(#a)"/><text x="330" y="20" text-anchor="middle" font-size="12">letra | dígito | '_'</text><line x1="356" y1="75" x2="460" y2="75" stroke="#1F3864" stroke-width="1.4" stroke-dasharray="5 4" marker-end="url(#a)"/><text x="413" y="66" text-anchor="middle" font-size="12">otro</text><rect x="462" y="58" width="96" height="34" rx="8" fill="#E6F4EA" stroke="#1E7B34"/><text x="510" y="80" text-anchor="middle" font-size="11">IDENTIFICADOR</text></svg>`;

const SECCIONES = [
  ["fundamentos", "Fundamentos"],
  ["botones", "Botones y estados"],
  ["stepper", "PhaseStepper"],
  ["caso", "Editor y constructor"],
  ["resultado", "Resultado"],
  ["proceso", "Proceso interno"],
  ["tablas", "Tablas y diálogos"],
] as const;

function Seccion({
  id,
  titulo,
  descripcion,
  children,
}: {
  id: string;
  titulo: string;
  descripcion?: string;
  children: ReactNode;
}) {
  return (
    <section id={id} aria-labelledby={`${id}-titulo`} className="scroll-mt-4">
      <h2 id={`${id}-titulo`} className="text-subtitulo font-semibold">
        {titulo}
      </h2>
      {descripcion && <p className="mb-3 text-cuerpo text-muted">{descripcion}</p>}
      <div className="flex flex-col gap-grid">{children}</div>
    </section>
  );
}

function Fundamentos() {
  return (
    <Seccion
      id="fundamentos"
      titulo="Fundamentos"
      descripcion="Tokens de DISENO_UI §3: cambian solos con el modo oscuro."
    >
      <div className="grid gap-grid xl:grid-cols-2">
        <Card>
          <CardHeader title="Color" meta="variables CSS · claro/oscuro" />
          <CardBody className="grid grid-cols-2 gap-2 sm:grid-cols-3">
            {COLORES.map(({ token, uso }) => (
              <div key={token} className="flex items-center gap-2">
                <span
                  className="size-9 shrink-0 rounded-control border border-line"
                  style={{ background: `rgb(var(--${token}))` }}
                />
                <span className="min-w-0">
                  <span className="block font-mono text-[11px]">--{token}</span>
                  <span className="block truncate text-[11px] text-muted">{uso}</span>
                </span>
              </div>
            ))}
            <div className="col-span-full mt-2 flex flex-wrap gap-2 border-t border-line pt-3">
              {DIAGRAMA.map(([color, nombre]) => (
                <span key={color} className="flex items-center gap-1.5 text-[11px]">
                  <span
                    className="size-5 rounded-chip border border-line"
                    style={{ background: color }}
                  />
                  {nombre} <span className="font-mono text-muted">{color}</span>
                </span>
              ))}
            </div>
          </CardBody>
        </Card>
        <Card>
          <CardHeader title="Tipografía" meta="Inter · JetBrains Mono" />
          <CardBody className="flex flex-col gap-2.5">
            {TIPOGRAFIA.map(({ clase, muestra, spec }) => (
              <div
                key={spec}
                className="flex items-baseline justify-between gap-4 border-b border-line pb-2 last:border-0"
              >
                <span className={cn("min-w-0 truncate", clase)}>{muestra}</span>
                <span className="shrink-0 text-[11px] text-muted">{spec}</span>
              </div>
            ))}
            <div className="flex flex-wrap gap-2 pt-1 text-[11px] text-muted">
              Radios:
              {[
                ["6", "rounded-chip"],
                ["8", "rounded-control"],
                ["12", "rounded-card"],
                ["999", "rounded-full"],
              ].map(([px, r]) => (
                <span
                  key={r}
                  className={cn("border border-primary/50 bg-chip px-2.5 py-1 text-primary", r)}
                >
                  {px} px
                </span>
              ))}
            </div>
          </CardBody>
        </Card>
      </div>
    </Seccion>
  );
}

function Botones() {
  const [cargando, setCargando] = useState(false);
  return (
    <Seccion
      id="botones"
      titulo="Botones y estados"
      descripcion="Foco visible de 2 px; el color nunca es la única señal (ícono + texto)."
    >
      <Card>
        <CardBody className="flex flex-col gap-4">
          <div className="flex flex-wrap items-center gap-2">
            <Button variant="primary">
              Compilar{" "}
              <kbd className="rounded bg-white/20 px-1.5 text-[10.5px] dark:bg-black/20">
                Ctrl ↵
              </kbd>
            </Button>
            <Button>
              <Upload /> Cargar .cnl
            </Button>
            <Button>
              <Save /> Guardar regla
            </Button>
            <Button variant="ghost">Cancelar</Button>
            <Button variant="danger">
              <PowerOff /> Desactivar
            </Button>
            <Button
              variant="primary"
              loading={cargando}
              onClick={() => {
                setCargando(true);
                setTimeout(() => setCargando(false), 1500);
              }}
            >
              {cargando ? "Compilando…" : "Probar loading"}
            </Button>
            <Button disabled>Deshabilitado</Button>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <Button size="sm" variant="primary">
              Pequeño
            </Button>
            <Button size="sm">Secundario sm</Button>
            <Button size="icon" aria-label="Descargar">
              <Download />
            </Button>
          </div>
          <div className="flex flex-wrap items-center gap-2 border-t border-line pt-4">
            {ESTADOS.map((e) => (
              <StatusBadge key={e} estado={e} />
            ))}
            <span className="mx-1 h-5 border-l border-line" aria-hidden />
            {ACCIONES.map((a) => (
              <AccionBadge key={a} accion={a} />
            ))}
            <span className="mx-1 h-5 border-l border-line" aria-hidden />
            <TokenChip>PR_REGLA</TokenChip>
            <TokenChip>IDENTIFICADOR</TokenChip>
          </div>
          <div className="grid grid-cols-2 gap-2 border-t border-line pt-4 md:grid-cols-5">
            <KpiTile etiqueta="Reglas" valor={1} testId="kpi-reglas" />
            <KpiTile etiqueta="Errores" valor={0} tono="success" />
            <KpiTile etiqueta="Advertencias" valor={1} tono="warning" />
            <KpiTile etiqueta="Bloqueadas" valor="1 284" tono="danger" detalle="12,8 % del lote" />
            <KpiTile etiqueta="Cargando" valor="—" cargando />
          </div>
        </CardBody>
      </Card>
    </Seccion>
  );
}

function Steppers() {
  const ejemplos: { titulo: string; fases: Fase[]; total?: number }[] = [
    { titulo: "Regla de referencia", fases: fasesDesdeResultado(REF), total: REF.tiempos_ms.total },
    {
      titulo: "L01 · error léxico",
      fases: fasesDesdeResultado({
        ...REF,
        exitosa: false,
        diagnosticos: MUESTRAS.diagnosticosCasos.L01,
        traducciones: {},
      }),
    },
    {
      titulo: "E02 · error semántico",
      fases: fasesDesdeResultado({
        ...REF,
        exitosa: false,
        diagnosticos: MUESTRAS.diagnosticosCasos.E02,
        traducciones: {},
      }),
    },
    { titulo: "Compilando", fases: fasesIniciales("en-curso") },
    { titulo: "Sin compilar", fases: fasesIniciales() },
  ];
  return (
    <Seccion
      id="stepper"
      titulo="PhaseStepper"
      descripcion="Pendiente, en curso, correcto y con errores (clic → diagnósticos)."
    >
      {ejemplos.map(({ titulo, fases, total }) => (
        <div key={titulo}>
          <p className="mb-1 text-meta text-muted">{titulo}</p>
          <PhaseStepper
            fases={fases}
            totalMs={total}
            onFaseError={(f) => toast.info(`Ir a los diagnósticos de la fase ${f}`)}
          />
        </div>
      ))}
    </Seccion>
  );
}

function SeccionCaso() {
  const editor = useRef<CodeEditorHandle>(null);
  const [caso, setCaso] = useState<Caso>("referencia");
  const [codigo, setCodigo] = useState(CASOS.referencia.codigo);
  const [seleccionado, setSeleccionado] = useState<number | null>(null);

  const elegir = (c: Caso) => {
    setCaso(c);
    setCodigo(CASOS[c].codigo);
  };
  const irAToken = (t: Token) => {
    setSeleccionado(t.indice);
    editor.current?.irA(t.linea, t.columna, t.lexema.length);
  };

  return (
    <Seccion
      id="caso"
      titulo="Editor y constructor"
      descripcion="CodeEditor (Monaco, lenguaje centinela), RuleBuilder, FileDropzone, DiagnosticList y TokenTable."
    >
      <div className="grid gap-grid xl:grid-cols-[1.05fr_1fr]">
        <Card>
          <CardHeader
            title="A) Caso — Regla en el DSL"
            meta={
              <select
                aria-label="Caso de ejemplo"
                value={caso}
                onChange={(e) => elegir(e.target.value as Caso)}
                className="h-7 rounded-chip border border-line bg-card px-2 text-meta text-text"
              >
                <option value="referencia">Regla de referencia</option>
                <option value="L01">L01 · LEX001</option>
                <option value="S02">S02 · SIN002</option>
                <option value="E02">E02 · SEM002</option>
              </select>
            }
          />
          <CodeEditor
            ref={editor}
            valor={codigo}
            onCambiar={setCodigo}
            diagnosticos={CASOS[caso].diagnosticos}
            onCompilar={() =>
              toast.success(`Regla compilada en ${formatoMs(REF.tiempos_ms.total)}`)
            }
          />
          <div className="border-t border-line px-3.5 py-3">
            <RuleBuilder onInsertar={(f) => editor.current?.insertar(f)} />
          </div>
          <div className="px-3.5 pb-3.5">
            <FileDropzone
              onArchivo={async (archivo) => {
                setCodigo(await archivo.text());
                toast.success(`Se cargó ${archivo.name}`);
              }}
            />
          </div>
        </Card>
        <div className="flex flex-col gap-grid">
          <Card>
            <CardHeader
              title="DiagnosticList"
              meta={`${CASOS[caso].diagnosticos.length} diagnósticos`}
            />
            <DiagnosticList
              diagnosticos={[
                ...CASOS[caso].diagnosticos,
                ...(caso === "referencia" ? [] : MUESTRAS.advertencia),
              ]}
              onIr={(d) => editor.current?.irA(d.linea, d.columna)}
            />
          </Card>
          <Card>
            <CardHeader title="DiagnosticList · vacía" />
            <DiagnosticList diagnosticos={[]} />
          </Card>
          <Card>
            <CardHeader title="TokenTable" meta="clic en un token → se resalta en el editor" />
            <TokenTable tokens={REF.tokens} seleccionado={seleccionado} onSeleccionar={irAToken} />
          </Card>
        </div>
      </div>
    </Seccion>
  );
}

function SeccionResultado() {
  return (
    <Seccion
      id="resultado"
      titulo="Resultado"
      descripcion="Card + Tabs + CodeBlock + KpiTile, como la sección B del prototipo."
    >
      <Card className="max-w-3xl">
        <CardHeader
          title="B) Resultado — Traducción"
          meta={
            <span className="flex items-center gap-1.5 font-semibold text-success">
              <span className="size-2 rounded-full bg-success" aria-hidden />
              Compilación exitosa
            </span>
          }
        />
        <Tabs defaultValue="sql">
          <TabsList aria-label="Lenguaje de salida">
            <TabsTrigger value="sql" data-testid="tab-sql">
              T-SQL
            </TabsTrigger>
            <TabsTrigger value="python">Python</TabsTrigger>
            <TabsTrigger value="json">JSON</TabsTrigger>
          </TabsList>
          <TabsContent value="sql">
            <CodeBlock
              codigo={REF.traducciones.sql}
              lenguaje="sql"
              nombre="v_decision_antifraude"
              testId="codigo-sql"
            />
          </TabsContent>
          <TabsContent value="python">
            <CodeBlock codigo={REF.traducciones.python} lenguaje="python" nombre="reglas" />
          </TabsContent>
          <TabsContent value="json">
            <CodeBlock codigo={REF.traducciones.json} lenguaje="json" nombre="ast" />
          </TabsContent>
        </Tabs>
        <div className="grid grid-cols-2 gap-2 px-3.5 py-3 sm:grid-cols-4">
          <KpiTile etiqueta="Reglas" valor={1} />
          <KpiTile etiqueta="Errores" valor={0} tono="success" />
          <KpiTile etiqueta="Advertencias" valor={0} />
          <KpiTile etiqueta="Tiempo total" valor={formatoMs(REF.tiempos_ms.total)} />
        </div>
        <div className="flex flex-wrap gap-2 px-3.5 pb-3.5">
          <Button variant="primary" data-testid="btn-pdf">
            <FileCode2 /> Descargar reporte PDF
          </Button>
          <Button>Copiar</Button>
          <Button>
            <Power /> Activar regla
          </Button>
        </div>
      </Card>
    </Seccion>
  );
}

function SeccionProceso() {
  const [automata, setAutomata] = useState("identificador");
  return (
    <Seccion
      id="proceso"
      titulo="Proceso interno"
      descripcion="GrammarView, DerivationView, DiagramViewer y AutomataPanel (este último usa la API en vivo)."
    >
      <div className="grid gap-grid xl:grid-cols-2">
        <Card>
          <CardHeader title="AutomataPanel" meta="8 autómatas · ER · AFND · AFD · δ · simulador" />
          <CardBody>
            <AutomataPanel automataId={automata} conSelector onCambiar={setAutomata} />
          </CardBody>
        </Card>
        <Card>
          <CardHeader title="DiagramViewer" meta="zoom · pan · ajustar · SVG/PNG" />
          <CardBody>
            <DiagramViewer svg={AFD_PROTOTIPO} nombre="afd_identificador" alto={300} />
          </CardBody>
        </Card>
        <Card>
          <CardHeader title="GrammarView" meta="G = (V, T, P, S)" />
          <CardBody>
            <GrammarView gramatica={MUESTRAS.gramatica} />
          </CardBody>
        </Card>
        <Card>
          <CardHeader
            title="DerivationView"
            meta="más a la izquierda · resaltado el no terminal expandido"
          />
          <CardBody className="max-h-[560px] overflow-auto">
            <DerivationView pasos={REF.derivacion} noTerminales={MUESTRAS.gramatica.V} />
          </CardBody>
        </Card>
      </div>
    </Seccion>
  );
}

function SeccionTablas() {
  const [modo, setModo] = useState<"datos" | "cargando" | "error" | "vacio">("datos");
  return (
    <Seccion
      id="tablas"
      titulo="Tablas y diálogos"
      descripcion="DataTable con orden, búsqueda y paginación; ConfirmDialog; EmptyState."
    >
      <Card>
        <CardHeader
          title="DataTable"
          meta={
            <div role="group" aria-label="Estado de la tabla" className="flex gap-1">
              {(["datos", "cargando", "error", "vacio"] as const).map((m) => (
                <Button
                  key={m}
                  size="sm"
                  variant={modo === m ? "primary" : "secondary"}
                  onClick={() => setModo(m)}
                >
                  {m}
                </Button>
              ))}
            </div>
          }
        />
        <DataTable
          testId="tabla-reglas"
          columnas={COLUMNAS}
          filas={modo === "vacio" ? [] : REGLAS}
          claveFila={(r) => r.id}
          busqueda="Buscar regla…"
          tamPagina={5}
          cargando={modo === "cargando"}
          error={modo === "error" ? "No se pudo conectar con la API de CENTINELA." : null}
          onReintentar={() => setModo("datos")}
          vacio={
            <EmptyState
              titulo="Aún no hay reglas"
              descripcion="Escribe tu primera regla o carga un archivo .cnl."
              accion={
                <Button variant="primary">
                  <Play /> Nueva regla
                </Button>
              }
            />
          }
          acciones={(r) =>
            r.estado === "ACTIVA" ? (
              <ConfirmDialog
                trigger={
                  <Button size="sm" variant="ghost">
                    <PowerOff /> Desactivar
                  </Button>
                }
                titulo={`¿Desactivar "${r.nombre}"?`}
                descripcion="La vista dsl.v_decision_antifraude dejará de aplicar esta regla."
                confirmar="Desactivar"
                peligroso
                onConfirmar={() => toast.success(`Regla "${r.nombre}" desactivada`)}
              />
            ) : (
              <ConfirmDialog
                trigger={
                  <Button size="sm" variant="ghost">
                    <Power /> Activar
                  </Button>
                }
                titulo={`¿Activar "${r.nombre}"?`}
                descripcion="La regla pasará a decidir sobre las transacciones en la vista T-SQL."
                confirmar="Activar"
                onConfirmar={() => toast.success(`Regla "${r.nombre}" activada`)}
              />
            )
          }
        />
      </Card>
    </Seccion>
  );
}

export default function EstilosPage() {
  const { tema, alternar } = useTema();
  return (
    <>
      <PageHeader
        migas={["Sistema de diseño", "Estilos"]}
        titulo="Sistema de diseño"
        acciones={
          <Button onClick={alternar}>
            {tema === "oscuro" ? <Sun /> : <Moon />}{" "}
            {tema === "oscuro" ? "Modo claro" : "Modo oscuro"}
          </Button>
        }
      />
      <nav aria-label="Secciones" className="mb-5 flex flex-wrap gap-1.5">
        {SECCIONES.map(([id, texto]) => (
          <a
            key={id}
            href={`#${id}`}
            className="rounded-full border border-line bg-card px-3 py-1 text-meta text-muted hover:border-primary hover:text-primary"
          >
            {texto}
          </a>
        ))}
      </nav>
      <div className="flex flex-col gap-8 pb-10">
        <Fundamentos />
        <Botones />
        <Steppers />
        <SeccionCaso />
        <SeccionResultado />
        <SeccionProceso />
        <SeccionTablas />
      </div>
    </>
  );
}
