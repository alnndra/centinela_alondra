import { useMutation, useQuery } from "@tanstack/react-query";
import { CheckCircle2, Play, XCircle } from "lucide-react";
import { useEffect, useState, type FormEvent } from "react";

import { api, ApiError, urls } from "@/api/client";
import type { DatosAutomataParte, SimulacionCadena, TablaTransiciones } from "@/api/modelos";
import { DiagramViewer } from "@/components/DiagramViewer";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { cn } from "@/lib/utils";

type Vista = "er" | "afnd_afd" | "afnd" | "afd" | "tabla_afnd" | "delta" | "simular";

const VISTAS: { id: Vista; texto: string }[] = [
  { id: "er", texto: "ER" },
  { id: "afnd_afd", texto: "AFND → AFD" },
  { id: "afnd", texto: "AFND" },
  { id: "afd", texto: "AFD" },
  { id: "tabla_afnd", texto: "Tabla AFND" },
  { id: "delta", texto: "Tabla AFD" },
  { id: "simular", texto: "Simular cadena" },
];

const EJEMPLOS: Record<string, string> = {
  palabra_reservada: "ENTONCES",
  accion: "BLOQUEAR",
  op_logico: "NO",
  op_aritmetico: "*",
  delimitador: "[",
  booleano: "VERDADERO",
  identificador: "MONTO_TX",
  solo_numeros: "5000",
  solo_minusculas: "hola",
  solo_mayusculas: "SI",
  letras: "Regla",
  numero: "1500.50",
  cadena: "'VE'",
  op_relacional: ">=",
};

const PASO_MS = 450;

function TablaDelta({ tabla }: { tabla: TablaTransiciones }) {
  const { columnas, filas } = tabla;
  return (
    <div className="overflow-x-auto">
      <table className="w-full border-collapse text-meta">
        <thead className="bg-bg text-left text-[11px] uppercase tracking-wide text-muted">
          <tr>
            <th scope="col" className="px-2.5 py-2">
              Estado
            </th>
            <th scope="col" className="px-2.5 py-2">
              Tipo
            </th>
            {columnas.map((c) => (
              <th key={c.nombre} scope="col" className="px-2.5 py-2 normal-case">
                <span title={c.etiqueta}>δ(·, {c.simbolos ?? c.etiqueta})</span>
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {filas.map((f) => (
            <tr key={f.estado} className="border-t border-line">
              <th scope="row" className="px-2.5 py-1.5 text-left font-mono font-semibold">
                {f.inicial && <span aria-label="inicial">→ </span>}
                {f.aceptacion ? (
                  <span className="rounded-full border-2 border-double border-primary px-1">
                    {f.estado}
                  </span>
                ) : (
                  f.estado
                )}
              </th>
              <td className="px-2.5 py-1.5 text-muted">{f.tipo}</td>
              {f.destinos.map((d, i) => (
                <td key={i} className={cn("px-2.5 py-1.5 font-mono", d === "qe" && "text-danger")}>
                  {d ?? <span className="text-muted">—</span>}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

const conjunto = (elementos: string[]) => `{${elementos.join(", ")}}`;

const TD = "border border-line px-2 py-1 text-center font-mono";

interface FichaProps {
  parte: DatosAutomataParte;
  er: string;
  acepta?: string;
  subconjuntos?: { estado: string; conjunto: string[] }[] | null;
}

/** Ficha como en la hoja de tips: título con la ER y Σ, Estados, Transiciones y «Acepta…». */
function FichaAutomata({ parte, er, acepta, subconjuntos }: FichaProps) {
  const Q = parte.Q ?? parte.estados.filter((e) => e !== "qe");
  const noAceptacion = Q.filter((e) => !parte.aceptacion.includes(e));
  return (
    <section
      className="flex flex-col gap-2 rounded-control border border-line p-3 text-meta"
      data-testid={`ficha-${parte.tipo.toLowerCase()}`}
    >
      <header className="text-center">
        <h4 className="font-semibold">
          {parte.tipo} de la ER: <span className="font-mono">{er}</span>
        </h4>
        <p className="font-mono text-muted">(Σ = {conjunto(parte.sigma ?? [])})</p>
      </header>
      <div className="grid gap-2 sm:grid-cols-[minmax(0,1fr)_minmax(0,1.3fr)]">
        <div className="rounded-control border border-line p-2.5">
          <h5 className="mb-1 font-semibold">Estados</h5>
          <p className="font-mono">Q = {conjunto(Q)}</p>
          <p>
            Estado inicial: <span className="font-mono">{parte.inicial}</span>
          </p>
          <p>
            Estados de aceptación: <span className="font-mono">{conjunto(parte.aceptacion)}</span>
          </p>
          <ul className="mt-1.5 flex flex-col gap-1">
            {noAceptacion.length > 0 && (
              <li className="flex items-center gap-1.5">
                <span className="inline-block size-4 shrink-0 rounded-full border border-primary bg-[#D9E2F3]" />
                <span className="font-mono">{noAceptacion.join(", ")}</span>
                <span className="text-muted">(no aceptación)</span>
              </li>
            )}
            <li className="flex items-center gap-1.5">
              <span className="inline-block size-4 shrink-0 rounded-full border-[3px] border-double border-primary bg-[#A9D18E]" />
              <span className="font-mono">{parte.aceptacion.join(", ")}</span>
              <span className="text-muted">(aceptación)</span>
            </li>
          </ul>
        </div>
        <div className="rounded-control border border-line p-2.5">
          <h5 className="mb-1 font-semibold">Transiciones</h5>
          <div className="max-h-56 overflow-auto">
            <table className="w-full border-collapse" aria-label={`Transiciones del ${parte.tipo}`}>
              <thead className="bg-bg">
                <tr>
                  <th scope="col" className={TD}>
                    Desde
                  </th>
                  <th scope="col" className={TD}>
                    Símbolo
                  </th>
                  <th scope="col" className={TD}>
                    Hacia
                  </th>
                </tr>
              </thead>
              <tbody>
                {(parte.filas_transiciones ?? []).map((f) => (
                  <tr key={`${f.desde}-${f.hacia}`}>
                    <td className={TD}>{f.desde}</td>
                    <td className={TD}>{f.simbolo}</td>
                    <td className={TD}>{f.hacia}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
      {subconjuntos && subconjuntos.length > 0 && (
        <p className="text-muted">
          Construcción de subconjuntos (sin reducir estados):{" "}
          {subconjuntos.map((s, i) => (
            <span key={s.estado} className="font-mono text-text">
              {i > 0 && " · "}
              {s.estado} = {conjunto(s.conjunto)}
            </span>
          ))}
        </p>
      )}
      {(acepta || parte.con_estado_error) && (
        <p className="rounded-control bg-chip px-3 py-2">
          {acepta}
          {parte.con_estado_error && (
            <span className="text-muted">
              {" "}
              El estado de error <span className="font-mono">qe</span> no se dibuja: aparece en la
              Tabla AFD.
            </span>
          )}
        </p>
      )}
    </section>
  );
}

function Simulador({ automataId }: { automataId: string }) {
  const [cadena, setCadena] = useState(EJEMPLOS[automataId] ?? "");
  const [paso, setPaso] = useState(0);
  const simulacion = useMutation({
    mutationFn: (texto: string) => api.simularCadena(automataId, texto),
    onSuccess: () => setPaso(0),
  });
  const resultado: SimulacionCadena | undefined = simulacion.data;
  const total = resultado?.pasos.length ?? 0;

  useEffect(() => {
    if (!resultado || paso >= total) return;
    const t = setTimeout(() => setPaso((p) => p + 1), PASO_MS);
    return () => clearTimeout(t);
  }, [resultado, paso, total]);

  useEffect(() => {
    setCadena(EJEMPLOS[automataId] ?? "");
    simulacion.reset();
    // eslint-disable-next-line react-hooks/exhaustive-deps -- reiniciar solo al cambiar de autómata
  }, [automataId]);

  const enviar = (e: FormEvent) => {
    e.preventDefault();
    simulacion.mutate(cadena);
  };
  const terminado = resultado && paso >= total;
  const actual = resultado
    ? paso === 0
      ? resultado.estados[0]
      : resultado.pasos[paso - 1]?.hacia
    : null;

  return (
    <div className="flex flex-col gap-3">
      <form onSubmit={enviar} className="flex gap-2">
        <label htmlFor={`cadena-${automataId}`} className="sr-only">
          Cadena a simular
        </label>
        <input
          id={`cadena-${automataId}`}
          value={cadena}
          onChange={(e) => setCadena(e.target.value)}
          placeholder="Escribe una cadena"
          className="h-9 min-w-0 flex-1 rounded-control border border-line bg-card px-3 font-mono text-cuerpo"
        />
        <Button type="submit" variant="primary" loading={simulacion.isPending}>
          <Play /> Simular
        </Button>
      </form>
      {simulacion.isError && (
        <p role="alert" className="text-meta text-danger">
          {simulacion.error instanceof ApiError ? simulacion.error.message : "No se pudo simular."}
        </p>
      )}
      {resultado && (
        <div aria-live="polite" className="flex flex-col gap-3">
          <ol
            className="flex flex-wrap items-center gap-1.5 font-mono text-meta"
            aria-label="Recorrido de estados"
          >
            {resultado.estados.slice(0, paso + 1).map((estado, i) => (
              <li key={i} className="flex items-center gap-1.5">
                {i > 0 && (
                  <span className="text-muted">
                    —
                    {resultado.pasos[i - 1]?.caracter === " "
                      ? "␠"
                      : resultado.pasos[i - 1]?.caracter}
                    →
                  </span>
                )}
                <span
                  className={cn(
                    "rounded-full border px-2 py-0.5",
                    i === paso
                      ? "border-primary bg-primary text-primary-fg"
                      : "border-line bg-chip",
                    estado === "qe" && "border-danger bg-danger-bg text-danger",
                  )}
                >
                  {estado}
                </span>
              </li>
            ))}
          </ol>
          <p className="text-meta text-muted">
            Paso {Math.min(paso, total)} de {total} · estado actual{" "}
            <b className="font-mono text-text">{actual ?? "—"}</b>
          </p>
          {terminado && (
            <div
              className={cn(
                "flex items-start gap-2 rounded-control px-3 py-2 text-cuerpo",
                resultado.aceptada ? "bg-success-bg text-success" : "bg-danger-bg text-danger",
              )}
            >
              {resultado.aceptada ? (
                <CheckCircle2 className="mt-0.5 size-4" aria-hidden />
              ) : (
                <XCircle className="mt-0.5 size-4" aria-hidden />
              )}
              <span>
                <b>{resultado.aceptada ? "Acepta" : "Rechaza"}</b> “{resultado.cadena}”:{" "}
                {resultado.motivo}
              </span>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

interface AutomataPanelProps {
  automataId: string;
  /** Muestra el selector de autómatas (uno por token y los de ejercicio). */
  conSelector?: boolean;
  onCambiar?: (id: string) => void;
  vistaInicial?: Vista;
  className?: string;
}

export function AutomataPanel({
  automataId,
  conSelector = false,
  onCambiar,
  vistaInicial = "afnd_afd",
  className,
}: AutomataPanelProps) {
  const [vista, setVista] = useState<Vista>(vistaInicial);
  const lista = useQuery({
    queryKey: ["automatas"],
    queryFn: api.automatas,
    enabled: conSelector,
    staleTime: Infinity,
  });
  const datos = useQuery({
    queryKey: ["automata", automataId],
    queryFn: () => api.automata(automataId),
    staleTime: Infinity,
  });
  const sinAfnd = datos.data !== undefined && datos.data.afnd === null;
  const requiereAfnd = vista === "afnd_afd" || vista === "afnd" || vista === "tabla_afnd";
  const vistaEfectiva = requiereAfnd && sinAfnd ? "afd" : vista;

  return (
    <div className={cn("flex min-w-0 flex-col gap-2.5", className)}>
      <div className="flex flex-wrap items-center gap-1.5">
        {conSelector && (
          <select
            aria-label="Autómata"
            value={automataId}
            onChange={(e) => onCambiar?.(e.target.value)}
            className="mr-1 h-7 rounded-chip border border-line bg-card px-2 text-meta"
          >
            {(lista.data ?? [{ id: automataId, nombre: automataId }]).map((a) => (
              <option key={a.id} value={a.id}>
                {a.nombre}
              </option>
            ))}
          </select>
        )}
        <div role="tablist" aria-label="Vista del autómata" className="flex flex-wrap gap-1.5">
          {VISTAS.map((v) => {
            const deshabilitada =
              (v.id === "afnd_afd" || v.id === "afnd" || v.id === "tabla_afnd") && sinAfnd;
            return (
              <button
                key={v.id}
                type="button"
                role="tab"
                aria-selected={vistaEfectiva === v.id}
                disabled={deshabilitada}
                title={
                  deshabilitada ? "Este autómata se construye directamente como AFD" : undefined
                }
                onClick={() => setVista(v.id)}
                className={cn(
                  "rounded-chip border px-2.5 py-1 text-[11.5px] transition-colors disabled:cursor-not-allowed disabled:opacity-40",
                  vistaEfectiva === v.id
                    ? "border-primary bg-primary text-primary-fg"
                    : "border-line text-muted hover:text-text",
                )}
              >
                {v.texto}
              </button>
            );
          })}
        </div>
      </div>

      {datos.isError && (
        <p role="alert" className="rounded-control bg-danger-bg px-3 py-2 text-cuerpo text-danger">
          {datos.error instanceof ApiError ? datos.error.message : "No se pudo cargar el autómata."}
        </p>
      )}
      {!datos.data && !datos.isError && <Skeleton className="h-60 w-full" />}
      {datos.data && vistaEfectiva === "er" && (
        <div className="flex flex-col gap-2 rounded-control border border-line p-4">
          <p className="text-meta text-muted">Expresión regular de {datos.data.nombre}</p>
          <code className="w-fit rounded-control bg-editor-bg px-3 py-2 text-destacado text-editor-cadena">
            {datos.data.er}
          </code>
          <p className="text-meta text-muted">
            {datos.data.afnd
              ? "Construcción: ER → AFND → AFD por construcción de subconjuntos, sin reducir estados."
              : "Este autómata se define directamente como AFD."}
          </p>
        </div>
      )}
      {datos.data && vistaEfectiva === "afnd_afd" && datos.data.afnd && (
        <>
          <DiagramViewer
            url={urls.automataSvg(automataId, "ambos")}
            nombre={`${automataId}_afnd_afd`}
            alto={300}
          />
          <div className="grid gap-3 xl:grid-cols-2">
            <FichaAutomata parte={datos.data.afnd} er={datos.data.er} acepta={datos.data.acepta} />
            <FichaAutomata
              parte={datos.data.afd}
              er={datos.data.er}
              acepta={datos.data.acepta}
              subconjuntos={datos.data.subconjuntos}
            />
          </div>
        </>
      )}
      {datos.data && (vistaEfectiva === "afnd" || vistaEfectiva === "afd") && (
        <>
          <DiagramViewer
            url={urls.automataSvg(automataId, vistaEfectiva)}
            nombre={`${automataId}_${vistaEfectiva}`}
            alto={260}
          />
          {vistaEfectiva === "afnd" && datos.data.afnd ? (
            <FichaAutomata parte={datos.data.afnd} er={datos.data.er} acepta={datos.data.acepta} />
          ) : (
            <FichaAutomata
              parte={datos.data.afd}
              er={datos.data.er}
              acepta={datos.data.acepta}
              subconjuntos={datos.data.subconjuntos}
            />
          )}
        </>
      )}
      {datos.data && vistaEfectiva === "tabla_afnd" && datos.data.tabla_afnd && (
        <TablaDelta tabla={datos.data.tabla_afnd} />
      )}
      {datos.data && vistaEfectiva === "delta" && <TablaDelta tabla={datos.data.tabla_delta} />}
      {vistaEfectiva === "simular" && <Simulador automataId={automataId} />}
    </div>
  );
}
