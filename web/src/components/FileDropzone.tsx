import { FileCheck2, FileWarning, Upload } from "lucide-react";
import { useRef, useState, type DragEvent } from "react";

import { MAX_BYTES, validarArchivo } from "@/lib/archivos";
import { cn } from "@/lib/utils";

type Estado =
  { tipo: "inicial" } | { tipo: "cargado"; nombre: string } | { tipo: "invalido"; mensaje: string };

interface FileDropzoneProps {
  onArchivo: (archivo: File) => void;
  maxBytes?: number;
  className?: string;
}

export function FileDropzone({ onArchivo, maxBytes = MAX_BYTES, className }: FileDropzoneProps) {
  const entrada = useRef<HTMLInputElement>(null);
  const [arrastrando, setArrastrando] = useState(false);
  const [estado, setEstado] = useState<Estado>({ tipo: "inicial" });

  const recibir = (archivo: File | undefined) => {
    if (!archivo) return;
    const error = validarArchivo(archivo, maxBytes);
    if (error) {
      setEstado({ tipo: "invalido", mensaje: error });
      return;
    }
    setEstado({ tipo: "cargado", nombre: archivo.name });
    onArchivo(archivo);
  };

  const soltar = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setArrastrando(false);
    recibir(e.dataTransfer.files[0]);
  };

  const Icono =
    estado.tipo === "invalido" ? FileWarning : estado.tipo === "cargado" ? FileCheck2 : Upload;

  return (
    <div
      role="button"
      tabIndex={0}
      aria-label="Cargar archivo .cnl"
      aria-describedby="dropzone-estado"
      onClick={() => entrada.current?.click()}
      onKeyDown={(e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          entrada.current?.click();
        }
      }}
      onDragOver={(e) => {
        e.preventDefault();
        setArrastrando(true);
      }}
      onDragLeave={() => setArrastrando(false)}
      onDrop={soltar}
      data-estado={arrastrando ? "arrastrando" : estado.tipo}
      className={cn(
        "flex cursor-pointer items-center justify-center gap-2 rounded-[10px] border-[1.5px] border-dashed px-3 py-2.5 text-center text-meta transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary",
        arrastrando
          ? "border-primary bg-chip text-primary"
          : estado.tipo === "invalido"
            ? "border-danger/60 bg-danger-bg text-danger"
            : estado.tipo === "cargado"
              ? "border-success/60 bg-success-bg text-success"
              : "border-[#B8C4DA] text-muted hover:border-primary hover:text-text dark:border-line",
        className,
      )}
    >
      <Icono className="size-4 shrink-0" aria-hidden />
      <span id="dropzone-estado" aria-live="polite">
        {arrastrando ? (
          "Suelta el archivo para cargarlo"
        ) : estado.tipo === "invalido" ? (
          estado.mensaje
        ) : estado.tipo === "cargado" ? (
          <>
            Cargado <b>{estado.nombre}</b> · haz clic para cambiarlo
          </>
        ) : (
          <>
            Arrastra un archivo <b className="text-text">.cnl</b> aquí o haz clic para seleccionarlo
            (máx. 1 MB)
          </>
        )}
      </span>
      <input
        ref={entrada}
        type="file"
        accept=".cnl"
        className="sr-only"
        tabIndex={-1}
        aria-hidden
        data-testid="input-archivo"
        onChange={(e) => {
          recibir(e.target.files?.[0]);
          e.target.value = "";
        }}
      />
    </div>
  );
}
