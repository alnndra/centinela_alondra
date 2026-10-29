import { lazy } from "react";
import { createBrowserRouter, type RouteObject } from "react-router-dom";

import { PaginaPendiente } from "@/features/PaginaPendiente";

import { AppShell } from "./layout/AppShell";
import { Cargando, NoEncontrada } from "./layout/Auxiliares";

const CompilarPage = lazy(() => import("@/features/compilar/CompilarPage"));
const EstilosPage = lazy(() => import("@/features/estilos/EstilosPage"));
const LenguajePage = lazy(() => import("@/features/lenguaje/LenguajePage"));
const ProcesoPage = lazy(() => import("@/features/proceso/ProcesoPage"));

export const rutas: RouteObject[] = [
  {
    path: "/",
    element: <AppShell />,
    children: [
      {
        index: true,
        element: (
          <Cargando>
            <CompilarPage />
          </Cargando>
        ),
      },
      {
        path: "proceso/:compilacionId?",
        element: (
          <Cargando>
            <ProcesoPage />
          </Cargando>
        ),
      },
      {
        path: "lenguaje",
        element: (
          <Cargando>
            <LenguajePage />
          </Cargando>
        ),
      },
      { path: "reglas", element: <PaginaPendiente grupo="Operación" titulo="Reglas" paso={21} /> },
      {
        path: "simulacion",
        element: <PaginaPendiente grupo="Operación" titulo="Simulación" paso={21} />,
      },
      {
        path: "dashboard",
        element: <PaginaPendiente grupo="Operación" titulo="Dashboard" paso={21} />,
      },
      {
        path: "reportes",
        element: <PaginaPendiente grupo="Operación" titulo="Reportes" paso={21} />,
      },
      {
        path: "estilos",
        element: (
          <Cargando>
            <EstilosPage />
          </Cargando>
        ),
      },
      { path: "*", element: <NoEncontrada /> },
    ],
  },
];

export const router = createBrowserRouter(rutas, {
  future: { v7_relativeSplatPath: true },
});
