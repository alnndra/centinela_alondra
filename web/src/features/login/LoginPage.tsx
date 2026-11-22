import { AlertCircle, Eye, EyeOff } from "lucide-react";
import { useEffect, useId, useState, type FormEvent } from "react";
import { Navigate, useLocation, useNavigate } from "react-router-dom";

import { useSesion } from "@/app/sesion";
import { cn } from "@/lib/utils";

import { useDecodificar } from "./decodificar";
import { ParticulasRed } from "./ParticulasRed";
import { PipelineIsometrico } from "./PipelineIsometrico";

/** Un ojo dentro de un escudo: el centinela que vigila las transacciones. */
const ESCUDO = String.raw`    _.-=========-._
  .'   .-"""""-.   '.
 /    /  .---.  \    \
|    |  ( (O) )  |    |
 \    \  '---'  /    /
  '.   '-.....-'   .'
    '-._       _.-'
        '-._.-'`;

const campo =
  "h-11 w-full rounded-control border border-white/15 bg-white/[.06] px-3 text-[14px] text-white placeholder:text-slate-400 outline-none transition-colors focus-visible:border-sky-300 focus-visible:ring-2 focus-visible:ring-sky-300/60";

export default function LoginPage() {
  const usuario = useSesion((s) => s.usuario);
  const iniciar = useSesion((s) => s.iniciar);
  const navegar = useNavigate();
  const ubicacion = useLocation();
  const idUsuario = useId();
  const idClave = useId();
  const idError = useId();

  const [nombre, setNombre] = useState("");
  const [clave, setClave] = useState("");
  const [verClave, setVerClave] = useState(false);
  const [fallo, setFallo] = useState(false);

  const escudo = useDecodificar(ESCUDO, { duracionMs: 1300 });
  const titulo = useDecodificar("CENTINELA", { retardoMs: 1100, duracionMs: 900 });

  useEffect(() => {
    document.title = "Acceso · CENTINELA";
  }, []);

  const destino = (ubicacion.state as { desde?: string } | null)?.desde ?? "/";
  if (usuario) return <Navigate to={destino} replace />;

  const enviar = (e: FormEvent) => {
    e.preventDefault();
    if (iniciar(nombre, clave)) navegar(destino, { replace: true });
    else setFallo(true);
  };

  return (
    <div className="relative isolate min-h-screen overflow-hidden bg-[#070B16] font-sans text-white">
      {/* gradient mesh con gotas que cambian de forma (liquid morph) */}
      <div aria-hidden className="absolute inset-0 -z-30 overflow-hidden">
        <div className="absolute -left-40 -top-40 size-[34rem] animate-morph bg-blue-600/30 blur-3xl" />
        <div
          className="absolute -right-32 top-1/4 size-[30rem] animate-morph bg-cyan-400/20 blur-3xl"
          style={{ animationDelay: "-3s" }}
        />
        <div
          className="absolute -bottom-48 left-1/3 size-[32rem] animate-morph bg-indigo-500/25 blur-3xl"
          style={{ animationDelay: "-5s" }}
        />
      </div>
      {/* blueprint: retícula que se desvanece hacia los bordes */}
      <div
        aria-hidden
        className="plano-acceso absolute inset-0 -z-20 [mask-image:radial-gradient(ellipse_at_center,black_35%,transparent_85%)]"
      />
      <ParticulasRed className="absolute inset-0 -z-10 size-full" />

      <main className="mx-auto grid min-h-screen max-w-6xl items-center gap-12 px-6 py-10 lg:grid-cols-[minmax(0,26rem)_1fr]">
        <section
          aria-labelledby="titulo-acceso"
          className="rounded-[20px] border border-white/15 bg-slate-900/55 p-7 shadow-[0_24px_80px_rgba(0,0,0,.45)] backdrop-blur-xl"
        >
          <pre
            aria-hidden
            className="mb-4 select-none overflow-hidden whitespace-pre font-mono text-[11px] leading-[1.15] text-sky-300"
          >
            {escudo}
          </pre>
          <h1
            id="titulo-acceso"
            aria-label="CENTINELA"
            className="font-display text-[34px] font-bold tracking-[.16em]"
          >
            <span aria-hidden>{titulo}</span>
          </h1>
          <p className="mt-2 max-w-[34ch] text-[13.5px] leading-6 text-slate-300">
            Escribe una regla antifraude en lenguaje de negocio y obtén su código en T-SQL, Python y
            JSON.
          </p>

          <form onSubmit={enviar} className="mt-6 flex flex-col gap-4" noValidate>
            <div className="flex flex-col gap-1.5">
              <label htmlFor={idUsuario} className="text-[12.5px] font-medium text-slate-200">
                Usuario
              </label>
              <input
                id={idUsuario}
                name="usuario"
                autoComplete="username"
                autoFocus
                value={nombre}
                onChange={(e) => {
                  setNombre(e.target.value);
                  setFallo(false);
                }}
                aria-invalid={fallo}
                aria-describedby={fallo ? idError : undefined}
                className={campo}
              />
            </div>
            <div className="flex flex-col gap-1.5">
              <label htmlFor={idClave} className="text-[12.5px] font-medium text-slate-200">
                Clave
              </label>
              <div className="relative">
                <input
                  id={idClave}
                  name="clave"
                  type={verClave ? "text" : "password"}
                  autoComplete="current-password"
                  value={clave}
                  onChange={(e) => {
                    setClave(e.target.value);
                    setFallo(false);
                  }}
                  aria-invalid={fallo}
                  aria-describedby={fallo ? idError : undefined}
                  className={cn(campo, "pr-11")}
                />
                <button
                  type="button"
                  onClick={() => setVerClave((v) => !v)}
                  aria-pressed={verClave}
                  aria-label={verClave ? "Ocultar clave" : "Mostrar clave"}
                  className="absolute right-1 top-1 grid size-9 place-items-center rounded-control text-slate-300 outline-none hover:bg-white/10 hover:text-white focus-visible:ring-2 focus-visible:ring-sky-300/60"
                >
                  {verClave ? (
                    <EyeOff className="size-4" aria-hidden />
                  ) : (
                    <Eye className="size-4" aria-hidden />
                  )}
                </button>
              </div>
            </div>

            {fallo && (
              <p
                id={idError}
                role="alert"
                className="flex items-start gap-2 rounded-control border border-rose-400/40 bg-rose-500/10 px-3 py-2 text-[12.5px] text-rose-200"
              >
                <AlertCircle className="mt-px size-4 shrink-0" aria-hidden />
                Usuario o clave incorrectos. Revisa los datos e inténtalo de nuevo.
              </p>
            )}

            <button
              type="submit"
              className="h-11 rounded-control bg-sky-300 text-[14px] font-semibold text-slate-950 outline-none transition-colors hover:bg-sky-200 focus-visible:ring-2 focus-visible:ring-sky-200 focus-visible:ring-offset-2 focus-visible:ring-offset-slate-900"
            >
              Entrar
            </button>
          </form>
          <p className="mt-6 text-[11.5px] text-slate-400">Trabajo Final de Compiladores, USIL</p>
        </section>

        <aside className="hidden lg:block">
          <PipelineIsometrico className="mx-auto w-full max-w-[34rem] animate-flotar" />
          <p className="mx-auto mt-2 max-w-[34rem] text-center font-display text-[15px] text-slate-300">
            De la regla escrita al código listo para producción
          </p>
        </aside>
      </main>
    </div>
  );
}
