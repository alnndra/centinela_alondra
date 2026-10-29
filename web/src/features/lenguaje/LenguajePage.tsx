import { useQuery } from "@tanstack/react-query";
import { ArrowRightLeft, Copy, PenLine } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { toast } from "sonner";

import { api } from "@/api/client";
import { PageHeader } from "@/app/layout/PageHeader";
import { GrammarView } from "@/components/GrammarView";
import { TokenChip } from "@/components/StatusBadge";
import { Button } from "@/components/ui/button";
import { Card, CardBody, CardHeader } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useEditor } from "@/features/compilar/store";
import { CATALOGO } from "@/lib/catalogo";
import { ALFABETO, EJEMPLOS, PRECEDENCIA, TOKENS, type Ejemplo } from "@/lib/lenguaje";
import { cn } from "@/lib/utils";

const TH = "px-2.5 py-2 text-left text-[11px] font-semibold uppercase tracking-wide text-muted";
const TD = "border-t border-line px-2.5 py-1.5";

function Simbolos({ titulo, simbolos }: { titulo: string; simbolos: string[] }) {
  return (
    <div>
      <p className="mb-1.5 text-meta font-semibold">{titulo}</p>
      <div className="flex flex-wrap gap-1.5">
        {simbolos.map((s) => (
          <code key={s} className="rounded-chip border border-line bg-chip px-1.5 py-px text-meta">
            {s}
          </code>
        ))}
      </div>
    </div>
  );
}

function TarjetaEjemplo({ ejemplo }: { ejemplo: Ejemplo }) {
  const navegar = useNavigate();
  const setCodigo = useEditor((s) => s.setCodigo);
  const setReglaId = useEditor((s) => s.setReglaId);
  const abrir = () => {
    setCodigo(ejemplo.codigo, `${ejemplo.id}.cnl`);
    setReglaId(null);
    navegar("/");
    toast.success(`${ejemplo.titulo} cargada en el editor`);
  };
  const copiar = async () => {
    try {
      await navigator.clipboard.writeText(ejemplo.codigo);
      toast.success("Regla copiada al portapapeles");
    } catch {
      toast.error("No se pudo copiar: el navegador no dio permiso.");
    }
  };
  return (
    <Card className="flex flex-col">
      <CardHeader title={ejemplo.titulo} />
      <pre className="flex-1 whitespace-pre-wrap bg-editor-bg px-3.5 py-3 text-[12px] text-editor-text">
        {ejemplo.codigo.trim()}
      </pre>
      <div className="flex gap-2 p-3">
        <Button size="sm" variant="primary" onClick={abrir}>
          <PenLine /> Abrir en el editor
        </Button>
        <Button size="sm" onClick={copiar}>
          <Copy /> Copiar
        </Button>
      </div>
    </Card>
  );
}

export default function LenguajePage() {
  const gramatica = useQuery({
    queryKey: ["gramatica"],
    queryFn: api.gramatica,
    staleTime: Infinity,
  });
  return (
    <>
      <PageHeader
        migas={["Compilador", "Lenguaje y gramática"]}
        titulo="Lenguaje y gramática del DSL"
      />
      <div className="flex flex-col gap-grid">
        <Card>
          <CardHeader
            title="Compilador y transpilador"
            meta={<ArrowRightLeft className="size-4" aria-hidden />}
          />
          <CardBody className="grid gap-4 text-cuerpo md:grid-cols-2">
            <p>
              Un <b>compilador</b> traduce un lenguaje de alto nivel a uno de bajo nivel (por
              ejemplo, de C a código máquina). Un <b>transpilador</b> traduce entre lenguajes de
              nivel parecido.
            </p>
            <p>
              <b>CENTINELA es un transpilador</b>: recibe reglas en un lenguaje del negocio (el DSL)
              y produce T-SQL para SQL Server, una función Python y el AST en JSON, pasando por las
              mismas fases de un compilador: léxico, sintáctico, semántico y traducción.
            </p>
          </CardBody>
        </Card>

        <div className="grid gap-grid xl:grid-cols-[1fr_1.4fr]">
          <Card>
            <CardHeader title="Alfabeto Σ" meta="§3.1" />
            <CardBody className="flex flex-col gap-3">
              <Simbolos titulo="Σ (v1)" simbolos={ALFABETO.v1} />
              <Simbolos titulo="Σ₂ (v2) = Σ ∪" simbolos={ALFABETO.v2} />
              <p className="text-meta text-muted">
                Identificadores y palabras reservadas van solo en MAYÚSCULAS; las minúsculas solo
                dentro de una cadena
                <code className="mx-1">'…'</code>. Dentro de una cadena se acepta cualquier carácter
                imprimible.
              </p>
              <p className="mb-1 mt-2 text-meta font-semibold">
                Precedencia (mayor → menor) · asociatividad izquierda
              </p>
              <table className="w-full border-collapse text-meta">
                <thead className="bg-bg">
                  <tr>
                    <th scope="col" className={TH}>
                      Nivel
                    </th>
                    <th scope="col" className={TH}>
                      Operadores
                    </th>
                    <th scope="col" className={TH}>
                      Producción
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {PRECEDENCIA.map((p) => (
                    <tr key={p.nivel}>
                      <td className={cn(TD, "text-muted")}>{p.nivel}</td>
                      <td className={cn(TD, "font-mono font-semibold")}>{p.operadores}</td>
                      <td className={cn(TD, "font-mono text-[11px] text-muted")}>{p.produccion}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </CardBody>
          </Card>
          <Card>
            <CardHeader
              title="Tokens y expresiones regulares"
              meta="conjunto T · 24 tipos (§3.2)"
            />
            <div className="overflow-x-auto">
              <table className="w-full border-collapse text-meta">
                <thead className="bg-bg">
                  <tr>
                    <th scope="col" className={TH}>
                      Token
                    </th>
                    <th scope="col" className={TH}>
                      Expresión regular
                    </th>
                    <th scope="col" className={TH}>
                      Ejemplo
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {TOKENS.map((t) => (
                    <tr key={t.token}>
                      <td className={TD}>
                        <TokenChip
                          className={cn(
                            t.tipo === "error" && "bg-danger-bg text-danger",
                            t.tipo === "skip" && "text-muted",
                          )}
                        >
                          {t.token}
                        </TokenChip>
                        {t.tipo && (
                          <span className="ml-1.5 text-[11px] text-muted">
                            ({t.tipo === "skip" ? "se descarta" : "error"})
                          </span>
                        )}
                      </td>
                      <td className={cn(TD, "font-mono")}>{t.er}</td>
                      <td className={cn(TD, "font-mono text-muted")}>{t.ejemplo}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="border-t border-line px-3.5 py-2 text-meta text-muted">
              Desempate: gana la coincidencia más larga; ante un empate gana la palabra reservada,
              que se declara antes que IDENTIFICADOR.
            </p>
          </Card>
        </div>

        <Card>
          <CardHeader title="Gramática libre de contexto" meta="G = (V, T, P, S)" />
          <CardBody>
            {gramatica.data ? (
              <GrammarView gramatica={gramatica.data} />
            ) : (
              <Skeleton className="h-80" />
            )}
          </CardBody>
        </Card>

        <Card>
          <CardHeader
            title="Catálogo de campos"
            meta="la tabla de símbolos parte de este catálogo"
          />
          <div className="overflow-x-auto">
            <table className="w-full border-collapse text-meta">
              <thead className="bg-bg">
                <tr>
                  <th scope="col" className={TH}>
                    Campo
                  </th>
                  <th scope="col" className={TH}>
                    Tipo
                  </th>
                  <th scope="col" className={TH}>
                    Dominio
                  </th>
                  <th scope="col" className={TH}>
                    Descripción
                  </th>
                </tr>
              </thead>
              <tbody>
                {CATALOGO.map((c) => (
                  <tr key={c.identificador}>
                    <td className={cn(TD, "font-mono font-medium")}>{c.identificador}</td>
                    <td className={TD}>
                      <TokenChip>{c.tipo}</TokenChip>
                    </td>
                    <td className={TD}>{c.dominio}</td>
                    <td className={cn(TD, "text-muted")}>{c.descripcion}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>

        <section aria-labelledby="titulo-ejemplos">
          <h2 id="titulo-ejemplos" className="mb-2 text-subtitulo font-semibold">
            Ejemplos válidos (Anexo A)
          </h2>
          <div className="grid gap-grid md:grid-cols-2 xl:grid-cols-3">
            {EJEMPLOS.map((e) => (
              <TarjetaEjemplo key={e.id} ejemplo={e} />
            ))}
          </div>
        </section>
      </div>
    </>
  );
}
