import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useEffect, useState, type ReactNode } from "react";
import { Toaster } from "sonner";

import { ApiError } from "@/api/client";
import { TooltipProvider } from "@/components/ui/tooltip";

import { aplicarTema, useTema } from "./tema";

export function crearClienteConsultas(): QueryClient {
  return new QueryClient({
    defaultOptions: {
      queries: {
        refetchOnWindowFocus: false,
        // los 4xx son definitivos (la regla no existe, datos inválidos): no se reintentan
        retry: (intentos, error) =>
          !(error instanceof ApiError && error.estado >= 400 && error.estado < 500) && intentos < 2,
      },
    },
  });
}

export function Providers({ children }: { children: ReactNode }) {
  const [cliente] = useState(crearClienteConsultas);
  const tema = useTema((s) => s.tema);

  useEffect(() => aplicarTema(tema), [tema]);

  return (
    <QueryClientProvider client={cliente}>
      <TooltipProvider delayDuration={300}>
        {children}
        <Toaster
          position="bottom-right"
          theme={tema === "oscuro" ? "dark" : "light"}
          richColors
          closeButton
          toastOptions={{ className: "font-sans" }}
        />
      </TooltipProvider>
    </QueryClientProvider>
  );
}
