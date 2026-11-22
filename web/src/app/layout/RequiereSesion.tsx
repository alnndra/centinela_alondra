import type { ReactNode } from "react";
import { Navigate, useLocation } from "react-router-dom";

import { useSesion } from "@/app/sesion";

/** Deja pasar solo con sesión abierta; si no, manda al acceso y recuerda a dónde iba. */
export function RequiereSesion({ children }: { children: ReactNode }) {
  const usuario = useSesion((s) => s.usuario);
  const ubicacion = useLocation();
  if (!usuario) return <Navigate to="/login" replace state={{ desde: ubicacion.pathname }} />;
  return <>{children}</>;
}
