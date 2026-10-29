import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useEffect, useRef, useState, type FormEvent } from "react";
import { toast } from "sonner";

import { api } from "@/api/client";
import type { Regla } from "@/api/modelos";
import {
  AlertDialog,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog";
import { Button } from "@/components/ui/button";

import { nombreDeclarado, useEditor } from "./store";
import { mensajeError } from "./useCompilar";

interface GuardarReglaDialogProps {
  abierto: boolean;
  onAbierto: (abierto: boolean) => void;
  /** Después de guardar (p. ej. para activar la regla a continuación). */
  onGuardada?: (regla: Regla) => void;
}

/** Crea la regla o, si ya se guardó en esta sesión, la actualiza (nueva versión). */
export function GuardarReglaDialog({ abierto, onAbierto, onGuardada }: GuardarReglaDialogProps) {
  const { codigo, reglaId, setReglaId } = useEditor();
  const cliente = useQueryClient();
  const [nombre, setNombre] = useState("");
  const campo = useRef<HTMLInputElement>(null);

  useEffect(() => {
    if (abierto) setNombre(nombreDeclarado(codigo));
  }, [abierto, codigo]);

  const guardar = useMutation({
    mutationFn: () =>
      reglaId
        ? api.actualizarRegla(reglaId, { nombre, codigo_fuente: codigo })
        : api.crearRegla({ nombre, codigo_fuente: codigo, creado_por: "analista" }),
    onSuccess: (regla) => {
      setReglaId(regla.id);
      void cliente.invalidateQueries({ queryKey: ["reglas"] });
      toast.success(
        regla.estado === "BORRADOR"
          ? `Regla "${regla.nombre}" guardada como borrador: tiene errores`
          : `Regla "${regla.nombre}" guardada (versión ${regla.version})`,
      );
      onAbierto(false);
      onGuardada?.(regla);
    },
  });

  const enviar = (e: FormEvent) => {
    e.preventDefault();
    if (nombre.trim()) guardar.mutate();
  };

  return (
    <AlertDialog open={abierto} onOpenChange={onAbierto}>
      <AlertDialogContent
        onOpenAutoFocus={(e) => {
          // el foco va al nombre (lo único que se escribe) y no al botón Cancelar
          e.preventDefault();
          campo.current?.focus();
        }}
      >
        <form onSubmit={enviar}>
          <AlertDialogTitle className="text-subtitulo font-semibold">
            {reglaId ? "Guardar nueva versión" : "Guardar regla"}
          </AlertDialogTitle>
          <AlertDialogDescription className="mt-1 text-cuerpo text-muted">
            La regla se compila al guardarla. Solo una regla compilada sin errores se puede activar.
          </AlertDialogDescription>
          <label className="mt-4 flex flex-col gap-1 text-meta font-semibold">
            Nombre de la regla
            <input
              ref={campo}
              required
              maxLength={200}
              value={nombre}
              onChange={(e) => setNombre(e.target.value)}
              placeholder="Monto atípico extranjero"
              className="h-9 rounded-control border border-line bg-card px-3 text-cuerpo font-normal"
            />
          </label>
          {guardar.isError && (
            <p role="alert" className="mt-2 text-meta text-danger">
              {mensajeError(guardar.error)}
            </p>
          )}
          <div className="mt-5 flex justify-end gap-2">
            <AlertDialogCancel asChild>
              <Button type="button">Cancelar</Button>
            </AlertDialogCancel>
            <Button type="submit" variant="primary" loading={guardar.isPending}>
              Guardar
            </Button>
          </div>
        </form>
      </AlertDialogContent>
    </AlertDialog>
  );
}
