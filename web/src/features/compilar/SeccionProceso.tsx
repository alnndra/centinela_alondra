import { useQuery } from "@tanstack/react-query";
import { ArrowRight, Network } from "lucide-react";
import { useState } from "react";
import { Link } from "react-router-dom";

import { api, urls } from "@/api/client";
import type { Diagnostico, ResultadoCompilacion, Token } from "@/api/modelos";
import { AutomataPanel } from "@/components/AutomataPanel";
import { DerivationView } from "@/components/DerivationView";
import { DiagnosticList } from "@/components/DiagnosticList";
import { DiagramViewer } from "@/components/DiagramViewer";
import { EmptyState } from "@/components/EmptyState";
import { TablaSimbolos } from "@/components/TablaSimbolos";
import { TablaTraduccion } from "@/components/TablaTraduccion";
import { TokenTable } from "@/components/TokenTable";
import { Button } from "@/components/ui/button";
import { Card, CardHeader } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";

/** Autómata del contexto §3.3 que reconoce cada tipo de token. */
const AUTOMATA_DE_TOKEN: Record<string, string> = {
  IDENTIFICADOR: "identificador",
  NUMERO: "numero",
  CADENA: "cadena",
  OP_RELACIONAL: "op_relacional",
};

function SinDatos({ texto }: { texto: string }) {
  return <EmptyState icono={Network} titulo="Sin datos" descripcion={texto} />;
}

interface SeccionProcesoProps {
  resultado: ResultadoCompilacion | null;
  tab: string;
  onTab: (tab: string) => void;
  onToken: (token: Token) => void;
  onIr: (d: Diagnostico) => void;
}

export function SeccionProceso({ resultado, tab, onTab, onToken, onIr }: SeccionProcesoProps) {
  const [automata, setAutomata] = useState("identificador");
  const [seleccionado, setSeleccionado] = useState<number | null>(null);
  const gramatica = useQuery({
    queryKey: ["gramatica"],
    queryFn: api.gramatica,
    staleTime: Infinity,
  });
  const id = resultado?.compilacion_id ?? null;

  const elegirToken = (t: Token) => {
    setSeleccionado(t.indice);
    if (AUTOMATA_DE_TOKEN[t.token]) setAutomata(AUTOMATA_DE_TOKEN[t.token]);
    onToken(t);
  };

  return (
    <Card aria-labelledby="titulo-proceso">
      <CardHeader
        title={<span id="titulo-proceso">C) Proceso interno</span>}
        meta={
          <>
            <span className="hidden sm:inline">
              Haz clic en un token para resaltarlo en el editor
            </span>
            {id != null && (
              <Button asChild size="sm" variant="ghost">
                <Link to={`/proceso/${id}`}>
                  Ver completo <ArrowRight />
                </Link>
              </Button>
            )}
          </>
        }
      />
      <Tabs value={tab} onValueChange={onTab}>
        <TabsList aria-label="Fases del proceso interno">
          <TabsTrigger value="lexico" data-testid="tab-lexico">
            3.1 Léxico
          </TabsTrigger>
          <TabsTrigger value="sintactico" data-testid="tab-sintactico">
            3.2 Sintáctico
          </TabsTrigger>
          <TabsTrigger value="semantico" data-testid="tab-semantico">
            3.3 Semántico
          </TabsTrigger>
          <TabsTrigger value="traduccion" data-testid="tab-traduccion">
            Traducción
          </TabsTrigger>
        </TabsList>

        <TabsContent value="lexico" className="grid md:grid-cols-[1fr_1.15fr]">
          {resultado ? (
            <TokenTable
              tokens={resultado.tokens}
              seleccionado={seleccionado}
              onSeleccionar={elegirToken}
            />
          ) : (
            <SinDatos texto="Compila una regla para ver su tabla de tokens." />
          )}
          <div className="border-t border-line p-3.5 md:border-l md:border-t-0">
            <AutomataPanel automataId={automata} conSelector onCambiar={setAutomata} />
          </div>
        </TabsContent>

        <TabsContent value="sintactico" className="grid lg:grid-cols-[1fr_1.2fr]">
          <div className="max-h-[420px] overflow-auto p-3.5">
            <p className="mb-2 text-meta font-semibold">
              Derivación más a la izquierda (primera regla)
            </p>
            {resultado ? (
              <DerivationView pasos={resultado.derivacion} noTerminales={gramatica.data?.V ?? []} />
            ) : (
              <SinDatos texto="Compila una regla para ver su derivación." />
            )}
          </div>
          <div className="border-t border-line p-3.5 lg:border-l lg:border-t-0">
            <p className="mb-2 text-meta font-semibold">Árbol sintáctico</p>
            {id != null && resultado?.arbol_sintactico ? (
              <DiagramViewer
                url={urls.arbolSvg(id, "sintactico")}
                nombre={`arbol_sintactico_${id}`}
                alto={380}
                testId="arbol-sintactico"
              />
            ) : (
              <SinDatos
                texto={
                  resultado
                    ? "La regla tiene errores léxicos o sintácticos: no hay árbol."
                    : "Compila una regla para ver su árbol."
                }
              />
            )}
          </div>
        </TabsContent>

        <TabsContent value="semantico" className="grid lg:grid-cols-[1fr_1.2fr]">
          <div className="flex flex-col">
            {resultado ? (
              <>
                <TablaSimbolos simbolos={resultado.tabla_simbolos} tokens={resultado.tokens} />
                <p className="border-t border-line px-3.5 pb-1 pt-3 text-meta font-semibold">
                  Diagnósticos
                </p>
                <DiagnosticList diagnosticos={resultado.diagnosticos} onIr={onIr} />
              </>
            ) : (
              <SinDatos texto="Compila una regla para ver la tabla de símbolos." />
            )}
          </div>
          <div className="border-t border-line p-3.5 lg:border-l lg:border-t-0">
            <p className="mb-2 text-meta font-semibold">
              Árbol semántico (tipo ↑ sintetizado, ↓ heredado)
            </p>
            {id != null && resultado?.ast ? (
              <DiagramViewer
                url={urls.arbolSvg(id, "semantico")}
                nombre={`arbol_semantico_${id}`}
                alto={380}
                testId="arbol-semantico"
              />
            ) : (
              <SinDatos
                texto={
                  resultado
                    ? "La regla no llegó al análisis semántico."
                    : "Compila una regla para ver su árbol semántico."
                }
              />
            )}
          </div>
        </TabsContent>

        <TabsContent value="traduccion">
          <TablaTraduccion />
          <p className="border-t border-line px-3.5 py-2.5 text-meta text-muted">
            El SQL se arma solo desde el AST validado: los campos salen del catálogo (lista blanca)
            y los textos se escapan. La simulación usa el intérprete del AST, nunca ejecuta el
            Python generado.
          </p>
        </TabsContent>
      </Tabs>
    </Card>
  );
}
