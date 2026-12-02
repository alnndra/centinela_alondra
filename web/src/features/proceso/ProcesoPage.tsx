import { useQuery } from "@tanstack/react-query";
import { ArrowLeft, Code2, FileDown, Network } from "lucide-react";
import { useState } from "react";
import { Link, Navigate, useParams } from "react-router-dom";

import { api, urls } from "@/api/client";
import type { ResultadoCompilacion, Token } from "@/api/modelos";
import { PageHeader } from "@/app/layout/PageHeader";
import { AutomataPanel } from "@/components/AutomataPanel";
import { CodeBlock } from "@/components/CodeBlock";
import { DerivationView } from "@/components/DerivationView";
import { DiagnosticList } from "@/components/DiagnosticList";
import { DiagramViewer } from "@/components/DiagramViewer";
import { EmptyState } from "@/components/EmptyState";
import { GrammarView } from "@/components/GrammarView";
import { PhaseStepper } from "@/components/PhaseStepper";
import { TablaSimbolos } from "@/components/TablaSimbolos";
import { TablaTokensLenguaje } from "@/components/TablaTokensLenguaje";
import { TablaTraduccion } from "@/components/TablaTraduccion";
import { TokenTable } from "@/components/TokenTable";
import { Button } from "@/components/ui/button";
import { Card, CardBody, CardHeader } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { useEditor } from "@/features/compilar/store";
import { AUTOMATA_DE_TOKEN } from "@/lib/automatas";
import { fasesDesdeResultado, type ClaveFase } from "@/lib/fases";
import { cn } from "@/lib/utils";

function GaleriaAutomatas({
  actual,
  onElegir,
}: {
  actual: string;
  onElegir: (id: string) => void;
}) {
  const lista = useQuery({ queryKey: ["automatas"], queryFn: api.automatas, staleTime: Infinity });
  if (!lista.data) return <Skeleton className="h-16 w-full" />;
  return (
    <ul className="grid grid-cols-2 gap-2 sm:grid-cols-4" aria-label="Autómatas del lenguaje">
      {lista.data.map((a) => (
        <li key={a.id}>
          <button
            type="button"
            onClick={() => onElegir(a.id)}
            aria-pressed={a.id === actual}
            className={cn(
              "flex w-full flex-col gap-0.5 rounded-control border px-2.5 py-2 text-left transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary",
              a.id === actual ? "border-primary bg-chip" : "border-line hover:border-primary",
            )}
          >
            <span className="text-meta font-semibold">{a.nombre}</span>
            <code className="truncate text-[11px] text-muted">{a.er}</code>
            <span className="text-[10.5px] text-muted">{a.tiene_afnd ? "AFND → AFD" : "AFD"}</span>
          </button>
        </li>
      ))}
    </ul>
  );
}

function Lexico({ resultado }: { resultado: ResultadoCompilacion }) {
  const [automata, setAutomata] = useState("identificador");
  const [seleccionado, setSeleccionado] = useState<number | null>(null);
  const elegir = (t: Token) => {
    setSeleccionado(t.indice);
    if (AUTOMATA_DE_TOKEN[t.token]) setAutomata(AUTOMATA_DE_TOKEN[t.token]);
  };
  return (
    <div className="flex flex-col gap-grid">
      <Card>
        <CardHeader
          title="Tokens del lenguaje"
          meta="token (agrupador) · lexemas · expresiones regulares"
        />
        <TablaTokensLenguaje tokens={resultado.tokens} />
      </Card>
      <div className="grid gap-grid xl:grid-cols-[1fr_1.4fr]">
        <Card>
          <CardHeader title="Tabla de tokens" meta="clic en un token → su autómata" />
          <TokenTable
            tokens={resultado.tokens}
            seleccionado={seleccionado}
            onSeleccionar={elegir}
          />
        </Card>
        <Card>
          <CardHeader title="Autómatas finitos" meta="ER · AFND · AFD · tabla δ · simulador" />
          <CardBody className="flex flex-col gap-3">
            <GaleriaAutomatas actual={automata} onElegir={setAutomata} />
            <AutomataPanel automataId={automata} />
          </CardBody>
        </Card>
      </div>
    </div>
  );
}

function Sintactico({ resultado, id }: { resultado: ResultadoCompilacion; id: number }) {
  const gramatica = useQuery({
    queryKey: ["gramatica"],
    queryFn: api.gramatica,
    staleTime: Infinity,
  });
  return (
    <div className="grid gap-grid xl:grid-cols-2">
      <Card>
        <CardHeader title="Gramática G = (V, T, P, S)" meta="libre de contexto" />
        <CardBody>
          {gramatica.data ? (
            <GrammarView gramatica={gramatica.data} />
          ) : (
            <Skeleton className="h-96" />
          )}
        </CardBody>
      </Card>
      <Card>
        <CardHeader title="Derivación más a la izquierda" meta="primera regla" />
        <CardBody className="max-h-[640px] overflow-auto">
          <DerivationView pasos={resultado.derivacion} noTerminales={gramatica.data?.V ?? []} />
        </CardBody>
      </Card>
      <Card className="xl:col-span-2">
        <CardHeader title="Árbol sintáctico" meta="no terminales de G · hojas con su lexema" />
        <CardBody>
          {resultado.arbol_sintactico ? (
            <DiagramViewer
              url={urls.arbolSvg(id, "sintactico")}
              nombre={`arbol_sintactico_${id}`}
              alto={560}
              testId="arbol-sintactico"
            />
          ) : (
            <EmptyState
              icono={Network}
              titulo="Sin árbol"
              descripcion="La regla tiene errores léxicos o sintácticos."
            />
          )}
        </CardBody>
      </Card>
    </div>
  );
}

function Semantico({ resultado, id }: { resultado: ResultadoCompilacion; id: number }) {
  return (
    <div className="grid gap-grid xl:grid-cols-[1fr_1.3fr]">
      <div className="flex flex-col gap-grid">
        <Card>
          <CardHeader title="Tabla de símbolos" meta="catálogo de la transacción" />
          <TablaSimbolos simbolos={resultado.tabla_simbolos} tokens={resultado.tokens} />
        </Card>
        <Card>
          <CardHeader title="Diagnósticos" meta={`${resultado.diagnosticos.length} en total`} />
          <DiagnosticList diagnosticos={resultado.diagnosticos} />
        </Card>
      </div>
      <Card>
        <CardHeader title="Árbol semántico" meta="tipo ↑ sintetizado · tipo ↓ heredado" />
        <CardBody>
          {resultado.ast ? (
            <DiagramViewer
              url={urls.arbolSvg(id, "semantico")}
              nombre={`arbol_semantico_${id}`}
              alto={560}
              testId="arbol-semantico"
            />
          ) : (
            <EmptyState
              icono={Network}
              titulo="Sin AST"
              descripcion="La regla no llegó al análisis semántico."
            />
          )}
        </CardBody>
      </Card>
    </div>
  );
}

function Traduccion({ resultado }: { resultado: ResultadoCompilacion }) {
  const salidas = [
    ["sql", "T-SQL (vista dsl.v_decision_antifraude)", "sql"],
    ["python", "Python (función evaluar)", "python"],
    ["json", "JSON (AST anotado)", "json"],
  ] as const;
  return (
    <div className="grid gap-grid xl:grid-cols-[1fr_1.3fr]">
      <Card>
        <CardHeader title="Reglas de traducción" meta="esquema dirigido por la sintaxis" />
        <TablaTraduccion />
      </Card>
      <div className="flex flex-col gap-grid">
        {resultado.exitosa ? (
          salidas.map(([clave, titulo, lenguaje]) => (
            <Card key={clave}>
              <CardHeader title={titulo} />
              <CodeBlock
                codigo={resultado.traducciones[clave] ?? ""}
                lenguaje={lenguaje}
                nombre={
                  clave === "sql" ? "v_decision_antifraude" : clave === "python" ? "reglas" : "ast"
                }
                maxAlto={320}
              />
            </Card>
          ))
        ) : (
          <Card>
            <EmptyState
              icono={Code2}
              titulo="Sin traducción"
              descripcion="La regla tiene errores: corrígelos y vuelve a compilar."
            />
          </Card>
        )}
      </div>
    </div>
  );
}

const TABS: { valor: ClaveFase; texto: string }[] = [
  { valor: "lexico", texto: "3.1 Léxico" },
  { valor: "sintactico", texto: "3.2 Sintáctico" },
  { valor: "semantico", texto: "3.3 Semántico" },
  { valor: "traduccion", texto: "Traducción" },
];

export default function ProcesoPage() {
  const { compilacionId } = useParams();
  const resultado = useEditor((s) => s.resultado);
  const [tab, setTab] = useState<string>("lexico");
  const id = compilacionId ? Number(compilacionId) : null;

  // /proceso sin id: abre la última compilación de la sesión
  if (id === null && resultado?.compilacion_id != null) {
    return <Navigate to={`/proceso/${resultado.compilacion_id}`} replace />;
  }

  const disponible = resultado !== null && id !== null && resultado.compilacion_id === id;

  return (
    // blueprint: la pantalla del compilador se ve como un plano técnico
    <div className="plano -mx-4 -my-4.5 min-h-screen px-4 py-4.5 sm:-mx-5.5 sm:px-5.5">
      <PageHeader
        migas={["Compilador", "Proceso interno"]}
        titulo={id ? `Proceso interno · compilación ${id}` : "Proceso interno"}
        acciones={
          <>
            <Button asChild>
              <Link to="/">
                <ArrowLeft /> Volver al editor
              </Link>
            </Button>
            {disponible && (
              <Button asChild variant="primary" data-testid="btn-pdf">
                <a href={urls.pdf(id)} download>
                  <FileDown /> Descargar PDF
                </a>
              </Button>
            )}
          </>
        }
      />
      {!disponible ? (
        <Card>
          <EmptyState
            icono={Network}
            titulo={id ? "Esta compilación no está en la sesión" : "Aún no hay una compilación"}
            descripcion="Compila una regla en el editor: aquí verás sus tokens, autómatas, gramática, derivación, árboles y traducción."
            accion={
              <Button asChild variant="primary">
                <Link to="/">Ir a Compilar regla</Link>
              </Button>
            }
          />
        </Card>
      ) : (
        <>
          <PhaseStepper
            className="mb-3.5"
            fases={fasesDesdeResultado(resultado)}
            totalMs={resultado.tiempos_ms.total}
            onFaseError={setTab}
          />
          <Tabs value={tab} onValueChange={setTab}>
            <TabsList aria-label="Fases" className="mb-3.5 rounded-card border border-line bg-card">
              {TABS.map((t) => (
                <TabsTrigger key={t.valor} value={t.valor} data-testid={`tab-${t.valor}`}>
                  {t.texto}
                </TabsTrigger>
              ))}
            </TabsList>
            <TabsContent value="lexico">
              <Lexico resultado={resultado} />
            </TabsContent>
            <TabsContent value="sintactico">
              <Sintactico resultado={resultado} id={id} />
            </TabsContent>
            <TabsContent value="semantico">
              <Semantico resultado={resultado} id={id} />
            </TabsContent>
            <TabsContent value="traduccion">
              <Traduccion resultado={resultado} />
            </TabsContent>
          </Tabs>
        </>
      )}
    </div>
  );
}
