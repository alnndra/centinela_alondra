import { Check, Copy, Download } from "lucide-react";
import { useMemo, useState } from "react";
import { toast } from "sonner";

import { Button } from "@/components/ui/button";
import { resaltar, type ClaseResaltado, type Lenguaje } from "@/lib/resaltado";
import { cn, descargar } from "@/lib/utils";

const CLASES: Record<Exclude<ClaseResaltado, null>, string> = {
  clave: "font-semibold text-[#7C3AED] dark:text-[#C792EA]",
  cadena: "text-[#B45309] dark:text-[#ECC48D]",
  numero: "text-[#C2410C] dark:text-[#F78C6C]",
  comentario: "text-[#8792A6] dark:text-[#7F8CA3]",
  propiedad: "text-primary",
};

const EXTENSIONES: Record<Lenguaje, string> = {
  sql: "sql",
  python: "py",
  json: "json",
  texto: "txt",
};

interface CodeBlockProps {
  codigo: string;
  lenguaje: Lenguaje;
  /** Nombre del archivo al descargar (sin extensión). */
  nombre?: string;
  testId?: string;
  className?: string;
  maxAlto?: number;
}

export function CodeBlock({
  codigo,
  lenguaje,
  nombre = "centinela",
  testId,
  className,
  maxAlto = 360,
}: CodeBlockProps) {
  const [copiado, setCopiado] = useState(false);
  const segmentos = useMemo(() => resaltar(codigo, lenguaje), [codigo, lenguaje]);

  const copiar = async () => {
    try {
      await navigator.clipboard.writeText(codigo);
      setCopiado(true);
      toast.success("Código copiado al portapapeles");
      setTimeout(() => setCopiado(false), 1500);
    } catch {
      toast.error("No se pudo copiar: el navegador no dio permiso.");
    }
  };

  return (
    <div className={cn("group relative bg-code", className)}>
      <div className="absolute right-2 top-2 z-10 flex gap-1 opacity-80 transition-opacity group-hover:opacity-100">
        <Button size="icon" variant="secondary" onClick={copiar} aria-label="Copiar código">
          {copiado ? <Check /> : <Copy />}
        </Button>
        <Button
          size="icon"
          variant="secondary"
          aria-label="Descargar código"
          onClick={() =>
            descargar(codigo, `${nombre}.${EXTENSIONES[lenguaje]}`, "text/plain;charset=utf-8")
          }
        >
          <Download />
        </Button>
      </div>
      <pre
        data-testid={testId}
        className="overflow-auto px-3.5 py-3 pr-24 font-mono text-[12px] leading-[1.7] text-[#1B2A4A] dark:text-[#D6DEEB]"
        style={{ maxHeight: maxAlto }}
      >
        <code>
          {segmentos.map((s, i) =>
            s.clase ? (
              <span key={i} className={CLASES[s.clase]}>
                {s.texto}
              </span>
            ) : (
              s.texto
            ),
          )}
        </code>
      </pre>
    </div>
  );
}
