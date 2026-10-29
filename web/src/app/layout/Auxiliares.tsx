import { Suspense, type ReactNode } from "react";
import { Link } from "react-router-dom";

import { EmptyState } from "@/components/EmptyState";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";

export function Cargando({ children }: { children: ReactNode }) {
  return <Suspense fallback={<Skeleton className="h-[70vh] w-full" />}>{children}</Suspense>;
}

export function NoEncontrada() {
  return (
    <EmptyState
      titulo="Página no encontrada"
      descripcion="La dirección no corresponde a ninguna pantalla de CENTINELA."
      accion={
        <Button asChild variant="primary">
          <Link to="/">Ir a Compilar regla</Link>
        </Button>
      }
    />
  );
}
