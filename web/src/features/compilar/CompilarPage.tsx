import { useMutation, useQueryClient } from "@tanstack/react-query";
import { FilePlus2, Play, Save, Upload } from "lucide-react";
import { useCallback, useEffect, useRef, useState, type ReactNode } from "react";
import { toast } from "sonner";

import { api } from "@/api/client";
import type { Diagnostico, Regla, Token } from "@/api/modelos";
import { PageHeader } from "@/app/layout/PageHeader";
import type { CodeEditorHandle } from "@/components/CodeEditor";
import { PhaseStepper } from "@/components/PhaseStepper";
import { Button } from "@/components/ui/button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { validarArchivo } from "@/lib/archivos";
import { fasesDesdeResultado, fasesIniciales, type ClaveFase } from "@/lib/fases";
import { useMediaQuery } from "@/lib/hooks";

import { GuardarReglaDialog } from "./GuardarReglaDialog";
import { SeccionCaso } from "./SeccionCaso";
import { SeccionProceso } from "./SeccionProceso";
import { SeccionResultado } from "./SeccionResultado";
import { prepararFragmento, useEditor } from "./store";
import { mensajeError, useCompilacion, useValidacionEnVivo } from "./useCompilar";

const TAB_DE_FASE: Record<ClaveFase, string> = {
  lexico: "lexico",
  sintactico: "sintactico",
  semantico: "semantico",
  traduccion: "traduccion",
};

/** < 768 px: A, B y C en pestañas (DISENO_UI §4). */
function Movil({ a, b, c }: { a: ReactNode; b: ReactNode; c: ReactNode }) {
  return (
    <Tabs defaultValue="a">
      <TabsList aria-label="Secciones" className="mb-3 rounded-card border border-line bg-card">
        <TabsTrigger value="a">A) Caso</TabsTrigger>
        <TabsTrigger value="b">B) Resultado</TabsTrigger>
        <TabsTrigger value="c">C) Proceso</TabsTrigger>
      </TabsList>
      <TabsContent value="a">{a}</TabsContent>
      <TabsContent value="b">{b}</TabsContent>
      <TabsContent value="c">{c}</TabsContent>
    </Tabs>
  );
}

export default function CompilarPage() {
  const editor = useRef<CodeEditorHandle>(null);
  const seccionC = useRef<HTMLDivElement>(null);
  const entradaArchivo = useRef<HTMLInputElement>(null);
  const cliente = useQueryClient();
  const movil = useMediaQuery("(max-width: 767px)");

  const { codigo, archivo, resultado, reglaId, setCodigo, nueva } = useEditor();
  const { compilar, compilarArchivo, enCurso } = useCompilacion();
  const { validacion, validando } = useValidacionEnVivo(codigo);
  const [tabProceso, setTabProceso] = useState("lexico");
  const [guardarAbierto, setGuardarAbierto] = useState(false);
  const [activarAlGuardar, setActivarAlGuardar] = useState(false);

  const desactualizado = resultado !== null && resultado.codigo_fuente !== codigo;
  // la validación en vivo manda mientras se escribe; si no, la última compilación
  const vigente = desactualizado || !resultado ? (validacion ?? null) : resultado;
  const fases = enCurso
    ? fasesIniciales("en-curso")
    : vigente
      ? fasesDesdeResultado(vigente)
      : fasesIniciales();
  const diagnosticos = vigente?.diagnosticos ?? [];

  // candado síncrono: isPending tarda un render y dos Ctrl+Enter seguidos compilarían dos veces
  const enVuelo = useRef(false);
  const ejecutar = useCallback(() => {
    if (enVuelo.current) return;
    if (!codigo.trim()) {
      toast.info("Escribe tu primera regla o carga un archivo .cnl.");
      return;
    }
    enVuelo.current = true;
    compilar.mutate(codigo, { onSettled: () => (enVuelo.current = false) });
  }, [codigo, compilar]);

  useEffect(() => {
    // Ctrl+Enter también fuera del editor, pero no dentro de un diálogo ni con la tecla mantenida
    const alPulsar = (e: KeyboardEvent) => {
      if (e.defaultPrevented || e.repeat || !(e.ctrlKey || e.metaKey) || e.key !== "Enter") return;
      if (e.target instanceof Element && e.target.closest("[role=alertdialog], [role=dialog]"))
        return;
      e.preventDefault();
      ejecutar();
    };
    window.addEventListener("keydown", alPulsar);
    return () => window.removeEventListener("keydown", alPulsar);
  }, [ejecutar]);

  const activar = useMutation({
    mutationFn: (id: number) => api.activarRegla(id),
    onSuccess: (r: Regla) => {
      void cliente.invalidateQueries({ queryKey: ["reglas"] });
      toast.success(`Regla "${r.nombre}" activa: la vista dsl.v_decision_antifraude ya la aplica`);
    },
    onError: (e) => toast.error(mensajeError(e)),
  });

  const pedirActivacion = () => {
    if (reglaId) activar.mutate(reglaId);
    else {
      setActivarAlGuardar(true);
      setGuardarAbierto(true);
    }
  };

  const cargarArchivo = (f: File) => {
    const error = validarArchivo(f);
    if (error) toast.error(error);
    else compilarArchivo.mutate(f);
  };

  const irA = (d: Diagnostico) => editor.current?.irA(d.linea, d.columna);
  const irAToken = (t: Token) => editor.current?.irA(t.linea, t.columna, t.lexema.length);
  const verFase = (fase: ClaveFase) => {
    setTabProceso(TAB_DE_FASE[fase]);
    seccionC.current?.scrollIntoView({ behavior: "smooth", block: "start" });
  };

  const a = (
    <SeccionCaso
      editorRef={editor}
      codigo={codigo}
      archivo={archivo}
      diagnosticos={diagnosticos}
      onCambiar={(c) => setCodigo(c)}
      onCompilar={ejecutar}
      onInsertar={(f) => editor.current?.insertar(prepararFragmento(codigo, f))}
      onArchivo={cargarArchivo}
    />
  );
  const b = (
    <SeccionResultado
      resultado={resultado}
      desactualizado={desactualizado}
      onIr={irA}
      onActivar={pedirActivacion}
      activando={activar.isPending}
    />
  );
  const c = (
    <div ref={seccionC} className="scroll-mt-4">
      <SeccionProceso
        resultado={resultado}
        tab={tabProceso}
        onTab={setTabProceso}
        onToken={irAToken}
        onIr={irA}
      />
    </div>
  );

  return (
    <>
      <PageHeader
        migas={["Compilador", "Compilar regla"]}
        titulo="Compilar regla antifraude"
        acciones={
          <>
            <Button variant="ghost" onClick={nueva} title="Empezar una regla nueva">
              <FilePlus2 /> Nueva
            </Button>
            <Button onClick={() => entradaArchivo.current?.click()}>
              <Upload /> Cargar .cnl
            </Button>
            <input
              ref={entradaArchivo}
              type="file"
              accept=".cnl"
              className="sr-only"
              tabIndex={-1}
              aria-hidden
              onChange={(e) => {
                const f = e.target.files?.[0];
                if (f) cargarArchivo(f);
                e.target.value = "";
              }}
            />
            <Button onClick={() => setGuardarAbierto(true)} disabled={!codigo.trim()}>
              <Save /> {reglaId ? "Guardar versión" : "Guardar regla"}
            </Button>
            <Button
              variant="primary"
              onClick={ejecutar}
              loading={enCurso}
              data-testid="btn-compilar"
            >
              {!enCurso && <Play />} Compilar
              <kbd className="rounded bg-white/20 px-1.5 font-mono text-[10.5px] dark:bg-black/20">
                Ctrl ↵
              </kbd>
            </Button>
          </>
        }
      />

      <PhaseStepper
        className="mb-3.5"
        fases={fases}
        totalMs={vigente?.tiempos_ms.total}
        onFaseError={verFase}
      />
      <p className="sr-only" aria-live="polite">
        {validando ? "Validando la regla…" : ""}
      </p>

      {movil ? (
        <Movil a={a} b={b} c={c} />
      ) : (
        <div className="grid gap-grid xl:grid-cols-[1.05fr_1fr]">
          {a}
          {b}
          <div className="xl:col-span-2">{c}</div>
        </div>
      )}

      <GuardarReglaDialog
        abierto={guardarAbierto}
        onAbierto={(v) => {
          setGuardarAbierto(v);
          if (!v) setActivarAlGuardar(false);
        }}
        onGuardada={(r) => {
          if (activarAlGuardar && r.estado === "COMPILADA") activar.mutate(r.id);
          setActivarAlGuardar(false);
        }}
      />
    </>
  );
}
