import { useQuery } from "@tanstack/react-query";
import {
  AlertCircle,
  Download,
  Image as ImageIcon,
  Maximize,
  Minus,
  Plus,
  RefreshCw,
} from "lucide-react";
import { TransformComponent, TransformWrapper } from "react-zoom-pan-pinch";

import { api, ApiError } from "@/api/client";
import { Skeleton } from "@/components/ui/skeleton";
import { Button } from "@/components/ui/button";
import { cn, descargar } from "@/lib/utils";

/** Convierte un SVG en PNG (2×) dibujándolo en un canvas. */
async function svgAPng(svg: string): Promise<Blob> {
  const url = URL.createObjectURL(new Blob([svg], { type: "image/svg+xml" }));
  try {
    const imagen = new Image();
    await new Promise<void>((resolver, rechazar) => {
      imagen.onload = () => resolver();
      imagen.onerror = () => rechazar(new Error("No se pudo dibujar el diagrama."));
      imagen.src = url;
    });
    const canvas = document.createElement("canvas");
    canvas.width = imagen.naturalWidth * 2;
    canvas.height = imagen.naturalHeight * 2;
    const ctx = canvas.getContext("2d");
    if (!ctx) throw new Error("El navegador no permite exportar PNG.");
    ctx.fillStyle = "#fff";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(imagen, 0, 0, canvas.width, canvas.height);
    return await new Promise<Blob>((resolver, rechazar) =>
      canvas.toBlob((b) => (b ? resolver(b) : rechazar(new Error("PNG vacío."))), "image/png"),
    );
  } finally {
    URL.revokeObjectURL(url);
  }
}

interface DiagramViewerProps {
  /** URL de un SVG del backend (autómatas, árboles) o el SVG ya en memoria. */
  url?: string;
  svg?: string;
  nombre: string;
  alto?: number;
  testId?: string;
  className?: string;
}

export function DiagramViewer({
  url,
  svg: svgDirecto,
  nombre,
  alto = 320,
  testId,
  className,
}: DiagramViewerProps) {
  const consulta = useQuery({
    queryKey: ["svg", url],
    queryFn: () => api.texto(url ?? ""),
    enabled: Boolean(url) && svgDirecto === undefined,
    staleTime: Infinity,
  });
  const svg = svgDirecto ?? consulta.data;

  if (!svg && consulta.isError) {
    const mensaje =
      consulta.error instanceof ApiError
        ? consulta.error.message
        : "No se pudo cargar el diagrama.";
    return (
      <div
        role="alert"
        className={cn(
          "flex flex-col items-center justify-center gap-2 rounded-control border border-line p-6 text-center text-danger",
          className,
        )}
        style={{ height: alto }}
      >
        <AlertCircle className="size-5" aria-hidden />
        <p className="text-cuerpo">{mensaje}</p>
        <Button size="sm" variant="secondary" onClick={() => consulta.refetch()}>
          <RefreshCw /> Reintentar
        </Button>
      </div>
    );
  }
  if (!svg) return <Skeleton className={cn("w-full", className)} style={{ height: alto }} />;

  return (
    <div
      data-testid={testId}
      className={cn(
        "plano relative overflow-hidden rounded-control border border-line bg-white",
        className,
      )}
      style={{ height: alto }}
    >
      <TransformWrapper
        minScale={0.2}
        maxScale={8}

        limitToBounds={false}
        wheel={{ step: 0.15 }}
      >
        {({ zoomIn, zoomOut, resetTransform }) => (
          <>
            <div className="absolute bottom-2 right-2 z-10 flex gap-1 rounded-control border border-line bg-card/95 p-1 shadow-flotante">
              <Button size="icon" variant="ghost" aria-label="Acercar" onClick={() => zoomIn()}>
                <Plus />
              </Button>
              <Button size="icon" variant="ghost" aria-label="Alejar" onClick={() => zoomOut()}>
                <Minus />
              </Button>
              <Button
                size="icon"
                variant="ghost"
                aria-label="Ajustar a la vista"
                onClick={() => resetTransform()}
              >
                <Maximize />
              </Button>
              <Button
                size="icon"
                variant="ghost"
                aria-label="Descargar SVG"
                onClick={() => descargar(svg, `${nombre}.svg`, "image/svg+xml")}
              >
                <Download />
              </Button>
              <Button
                size="icon"
                variant="ghost"
                aria-label="Descargar PNG"
                onClick={async () => descargar(await svgAPng(svg), `${nombre}.png`, "image/png")}
              >
                <ImageIcon />
              </Button>
            </div>
            <TransformComponent
              wrapperStyle={{ width: "100%", height: "100%" }}
              contentStyle={{ width: "100%", height: "100%" }}
            >
              {/* SVG generado por Graphviz en el backend propio (contenido confiable) */}
              <div
                className="flex h-full w-full items-center justify-center p-4 [&_svg]:h-auto [&_svg]:max-h-full [&_svg]:w-auto [&_svg]:max-w-full"
                dangerouslySetInnerHTML={{ __html: svg }}
              />
            </TransformComponent>
          </>
        )}
      </TransformWrapper>
    </div>
  );
}
