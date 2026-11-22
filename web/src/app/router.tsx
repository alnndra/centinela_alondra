import { lazy } from "react";
import { createBrowserRouter, type RouteObject } from "react-router-dom";

import LoginPage from "@/features/login/LoginPage";

import { AppShell } from "./layout/AppShell";
import { Cargando, NoEncontrada } from "./layout/Auxiliares";
import { RequiereSesion } from "./layout/RequiereSesion";

const CompilarPage = lazy(() => import("@/features/compilar/CompilarPage"));
const DashboardPage = lazy(() => import("@/features/dashboard/DashboardPage"));
const ReglasPage = lazy(() => import("@/features/reglas/ReglasPage"));
const ReportesPage = lazy(() => import("@/features/reportes/ReportesPage"));
const SimulacionPage = lazy(() => import("@/features/simulacion/SimulacionPage"));
const EstilosPage = lazy(() => import("@/features/estilos/EstilosPage"));
const LenguajePage = lazy(() => import("@/features/lenguaje/LenguajePage"));
const ProcesoPage = lazy(() => import("@/features/proceso/ProcesoPage"));

export const rutas: RouteObject[] = [
  { path: "/login", element: <LoginPage /> },
  {
    path: "/",
    element: (
      <RequiereSesion>
        <AppShell />
      </RequiereSesion>
    ),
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
      {
        path: "reglas",
        element: (
          <Cargando>
            <ReglasPage />
          </Cargando>
        ),
      },
      {
        path: "simulacion",
        element: (
          <Cargando>
            <SimulacionPage />
          </Cargando>
        ),
      },
      {
        path: "dashboard",
        element: (
          <Cargando>
            <DashboardPage />
          </Cargando>
        ),
      },
      {
        path: "reportes",
        element: (
          <Cargando>
            <ReportesPage />
          </Cargando>
        ),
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
