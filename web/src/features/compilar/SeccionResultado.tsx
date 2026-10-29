import { AlertTriangle, Copy, FileDown, FileCode2, Power } from "lucide-react";
import { useState } from "react";
import { toast } from "sonner";

import { urls } from "@/api/client";
import type { Diagnostico, ResultadoCompilacion } from "@/api/modelos";
import { CodeBlock } from "@/components/CodeBlock";
import { DiagnosticList } from "@/components/DiagnosticList";
import { EmptyState } from "@/components/EmptyState";
import { KpiTile } from "@/components/KpiTile";
import { Button } from "@/components/ui/button";
import { Card, CardHeader } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import type { Lenguaje } from "@/lib/resaltado";
import { cn, formatoMs } from "@/lib/utils";

const SALIDAS: {
  id: "sql" | "python" | "json";
  texto: string;
  lenguaje: Lenguaje;
  archivo: string;
}[] = [
  { id: "sql", texto: "T-SQL", lenguaje: "sql", archivo: "v_decision_antifraude" },
  { id: "python", texto: "Python", lenguaje: "python", archivo: "reglas" },
  { id: "json", texto: "JSON", lenguaje: "json", archivo: "ast" },
];

function Estado({ resultado }: { resultado: ResultadoCompilacion | null }) {
  if (!resultado) return <span className="text-muted">Sin compilar</span>;
  const ok = resultado.exitosa;
  return (
    <span
      className={cn("flex items-center gap-1.5 font-semibold", ok ? "text-success" : "text-danger")}
    >
      <span className={cn("size-2 rounded-full", ok ? "bg-success" : "bg-danger")} aria-hidden />
      {ok ? "Compilación exitosa" : "Compilación con errores"}
    </span>
  );
}

interface SeccionResultadoProps {
  resultado: ResultadoCompilacion | null;
  /** El código cambió después de la última compilación. */
  desactualizado: boolean;
  onIr: (d: Diagnostico) => void;
  onActivar: () => void;
  activando: boolean;
}

export function SeccionResultado({
  resultado,
  desactualizado,
  onIr,
  onActivar,
  activando,
}: SeccionResultadoProps) {
  const [salida, setSalida] = useState<(typeof SALIDAS)[number]["id"]>("sql");

  const errores = resultado?.diagnosticos.filter((d) => d.severidad === "ERROR") ?? [];
  const advertencias = resultado?.diagnosticos.filter((d) => d.severidad !== "ERROR") ?? [];
  const reglas = Array.isArray(resultado?.ast?.reglas)
    ? (resultado.ast.reglas as unknown[]).length
    : 0;

  const copiar = async () => {
    const texto = resultado?.traducciones[salida];
    if (!texto) return;
    try {
      await navigator.clipboard.writeText(texto);
      toast.success(`${SALIDAS.find((s) => s.id === salida)?.texto} copiado al portapapeles`);
    } catch {
      toast.error("No se pudo copiar: el navegador no dio permiso.");
    }
  };

  return (
    <Card aria-labelledby="titulo-resultado" className="flex flex-col">
      <CardHeader
        title={<span id="titulo-resultado">B) Resultado — Traducción</span>}
        meta={<Estado resultado={resultado} />}
      />
      {desactualizado && resultado && (
        <p
          role="status"
          className="flex items-center gap-2 border-b border-line bg-warning-bg px-3.5 py-1.5 text-meta text-warning"
        >
          <AlertTriangle className="size-3.5" aria-hidden />
          El código cambió: pulsa Compilar para actualizar la traducción.
        </p>
      )}

      {!resultado && (
        <EmptyState
          icono={FileCode2}
          titulo="Aún no hay traducción"
          descripcion="Escribe tu regla o carga un archivo .cnl y pulsa Compilar (Ctrl + Enter)."
          className="flex-1"
        />
      )}

      {resultado && !resultado.exitosa && (
        <div className="max-h-[360px] flex-1 overflow-auto">
          <DiagnosticList diagnosticos={resultado.diagnosticos} onIr={onIr} />
        </div>
      )}

      {resultado?.exitosa && (
        <Tabs
          value={salida}
          onValueChange={(v) => setSalida(v as typeof salida)}
          className="flex-1"
        >
          <TabsList aria-label="Lenguaje de salida">
            {SALIDAS.map((s) => (
              <TabsTrigger key={s.id} value={s.id} data-testid={`tab-${s.id}`}>
                {s.texto}
              </TabsTrigger>
            ))}
          </TabsList>
          {SALIDAS.map((s) => (
            <TabsContent key={s.id} value={s.id}>
              <CodeBlock
                codigo={resultado.traducciones[s.id] ?? ""}
                lenguaje={s.lenguaje}
                nombre={s.archivo}
                testId={`codigo-${s.id}`}
                maxAlto={300}
              />
            </TabsContent>
          ))}
          {advertencias.length > 0 && (
            <div className="border-t border-line">
              <DiagnosticList diagnosticos={advertencias} onIr={onIr} />
            </div>
          )}
        </Tabs>
      )}

      <div className="grid grid-cols-2 gap-2 px-3.5 py-3 sm:grid-cols-4">
        <KpiTile etiqueta="Reglas" valor={resultado ? reglas : "—"} testId="kpi-reglas" />
        <KpiTile
          etiqueta="Errores"
          valor={resultado ? errores.length : "—"}
          tono={!resultado ? "default" : errores.length ? "danger" : "success"}
          testId="kpi-errores"
        />
        <KpiTile
          etiqueta="Advertencias"
          valor={resultado ? advertencias.length : "—"}
          tono={advertencias.length ? "warning" : "default"}
          testId="kpi-advertencias"
        />
        <KpiTile
          etiqueta="Tiempo total"
          valor={resultado ? formatoMs(resultado.tiempos_ms.total ?? 0) : "—"}
          testId="kpi-tiempo"
        />
      </div>
      <div className="flex flex-wrap gap-2 px-3.5 pb-3.5">
        {resultado?.compilacion_id != null ? (
          <Button asChild variant="primary" data-testid="btn-pdf">
            <a href={urls.pdf(resultado.compilacion_id)} download>
              <FileDown /> Descargar reporte PDF
            </a>
          </Button>
        ) : (
          <Button variant="primary" disabled data-testid="btn-pdf">
            <FileDown /> Descargar reporte PDF
          </Button>
        )}
        <Button onClick={copiar} disabled={!resultado?.exitosa}>
          <Copy /> Copiar
        </Button>
        <Button
          onClick={onActivar}
          disabled={!resultado?.exitosa || desactualizado}
          loading={activando}
          title={!resultado?.exitosa ? "Solo se activa una regla compilada sin errores" : undefined}
        >
          <Power /> Activar regla
        </Button>
      </div>
    </Card>
  );
}
