import type { ReactNode } from "react";

import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogTitle,
  AlertDialogTrigger,
} from "@/components/ui/alert-dialog";
import { Button } from "@/components/ui/button";

interface ConfirmDialogProps {
  trigger: ReactNode;
  titulo: string;
  descripcion: ReactNode;
  confirmar: string;
  peligroso?: boolean;
  onConfirmar: () => void;
}

/** Confirmación antes de activar o desactivar reglas (cambia lo que decide la vista T-SQL). */
export function ConfirmDialog({
  trigger,
  titulo,
  descripcion,
  confirmar,
  peligroso = false,
  onConfirmar,
}: ConfirmDialogProps) {
  return (
    <AlertDialog>
      <AlertDialogTrigger asChild>{trigger}</AlertDialogTrigger>
      <AlertDialogContent>
        <AlertDialogTitle className="text-subtitulo font-semibold">{titulo}</AlertDialogTitle>
        <AlertDialogDescription className="mt-2 text-cuerpo text-muted">
          {descripcion}
        </AlertDialogDescription>
        <div className="mt-5 flex justify-end gap-2">
          <AlertDialogCancel asChild>
            <Button variant="secondary">Cancelar</Button>
          </AlertDialogCancel>
          <AlertDialogAction asChild>
            <Button variant={peligroso ? "danger" : "primary"} onClick={onConfirmar}>
              {confirmar}
            </Button>
          </AlertDialogAction>
        </div>
      </AlertDialogContent>
    </AlertDialog>
  );
}
