import {
  BarChart3,
  BookOpenText,
  Code2,
  FileText,
  FlaskConical,
  ListChecks,
  Network,
  type LucideIcon,
} from "lucide-react";

interface Enlace {
  a: string;
  texto: string;
  icono: LucideIcon;
  fin?: boolean;
}

export const NAVEGACION: { grupo: string; enlaces: Enlace[] }[] = [
  {
    grupo: "Compilador",
    enlaces: [
      { a: "/", texto: "Compilar regla", icono: Code2, fin: true },
      { a: "/proceso", texto: "Proceso interno", icono: Network },
      { a: "/lenguaje", texto: "Lenguaje y gramática", icono: BookOpenText },
    ],
  },
  {
    grupo: "Operación",
    enlaces: [
      { a: "/reglas", texto: "Reglas", icono: ListChecks },
      { a: "/simulacion", texto: "Simulación", icono: FlaskConical },
      { a: "/dashboard", texto: "Dashboard", icono: BarChart3 },
      { a: "/reportes", texto: "Reportes", icono: FileText },
    ],
  },
];
