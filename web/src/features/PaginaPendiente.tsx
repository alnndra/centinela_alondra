import { Construction } from "lucide-react";
import { Link } from "react-router-dom";

import { PageHeader } from "@/app/layout/PageHeader";
import { EmptyState } from "@/components/EmptyState";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";

interface PaginaPendienteProps {
  grupo: string;
  titulo: string;
  paso: number;
}

/** Marcador de las pantallas que se implementan en los pasos 19–21 del plan. */
export function PaginaPendiente({ grupo, titulo, paso }: PaginaPendienteProps) {
  return (
    <>
      <PageHeader migas={[grupo, titulo]} titulo={titulo} />
      <Card>
        <EmptyState
          icono={Construction}
          titulo="Pantalla en construcción"
          descripcion={`Se implementa en el paso ${paso} del plan. Mientras tanto puedes revisar el sistema de diseño.`}
          accion={
            <Button asChild variant="primary">
              <Link to="/estilos">Ver sistema de diseño</Link>
            </Button>
          }
        />
      </Card>
    </>
  );
}
