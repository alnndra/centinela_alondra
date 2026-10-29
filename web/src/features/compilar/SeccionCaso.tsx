import { ChevronDown, HelpCircle } from "lucide-react";
import type { Ref } from "react";

import type { Diagnostico } from "@/api/modelos";
import { CodeEditor, type CodeEditorHandle } from "@/components/CodeEditor";
import { FileDropzone } from "@/components/FileDropzone";
import { RuleBuilder } from "@/components/RuleBuilder";
import { Card, CardHeader } from "@/components/ui/card";
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "@/components/ui/collapsible";

const FASES = [
  [
    "Léxico",
    "separa el texto en tokens (palabras reservadas, campos, números, cadenas) con autómatas finitos.",
  ],
  ["Sintáctico", "comprueba que los tokens sigan la gramática G y arma el árbol sintáctico."],
  ["Semántico", "verifica que los campos existan en el catálogo y que los tipos sean compatibles."],
  ["Traducción", "genera la vista T-SQL para SQL Server, una función Python y el AST en JSON."],
] as const;

function Explicacion() {
  return (
    <Collapsible className="border-b border-line">
      <CollapsibleTrigger className="group flex w-full items-center gap-2 px-3.5 py-2 text-left text-meta font-semibold text-primary hover:bg-chip/50 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-inset focus-visible:ring-primary">
        <HelpCircle className="size-4" aria-hidden />
        ¿Qué hace el compilador?
        <ChevronDown
          className="ml-auto size-4 transition-transform group-data-[state=open]:rotate-180"
          aria-hidden
        />
      </CollapsibleTrigger>
      <CollapsibleContent className="px-3.5 pb-3 text-meta text-muted">
        <p className="mb-2">
          CENTINELA es un <b className="text-text">transpilador</b>: traduce la regla escrita en el
          lenguaje del negocio a código que el banco ejecuta. Pasa por cuatro fases y se detiene en
          la primera que encuentre errores:
        </p>
        <ol className="flex list-decimal flex-col gap-1 pl-5">
          {FASES.map(([fase, texto]) => (
            <li key={fase}>
              <b className="text-text">{fase}:</b> {texto}
            </li>
          ))}
        </ol>
      </CollapsibleContent>
    </Collapsible>
  );
}

interface SeccionCasoProps {
  editorRef: Ref<CodeEditorHandle>;
  codigo: string;
  archivo: string;
  diagnosticos: Diagnostico[];
  onCambiar: (codigo: string) => void;
  onCompilar: () => void;
  onInsertar: (fragmento: string) => void;
  onArchivo: (archivo: File) => void;
}

export function SeccionCaso({
  editorRef,
  codigo,
  archivo,
  diagnosticos,
  onCambiar,
  onCompilar,
  onInsertar,
  onArchivo,
}: SeccionCasoProps) {
  return (
    <Card aria-labelledby="titulo-caso">
      <CardHeader
        title={<span id="titulo-caso">A) Caso — Regla en el DSL</span>}
        meta={`${archivo} · UTF-8`}
      />
      <Explicacion />
      <CodeEditor
        ref={editorRef}
        valor={codigo}
        onCambiar={onCambiar}
        diagnosticos={diagnosticos}
        onCompilar={onCompilar}
        alto={250}
        etiqueta="Regla antifraude en el DSL (Ctrl+Enter compila)"
      />
      <div className="border-t border-line px-3.5 py-3">
        <RuleBuilder onInsertar={onInsertar} />
      </div>
      <div className="px-3.5 pb-3.5">
        <FileDropzone onArchivo={onArchivo} />
      </div>
    </Card>
  );
}
