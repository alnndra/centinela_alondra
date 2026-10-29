import { Plus } from "lucide-react";
import { useState, type FormEvent, type ReactNode } from "react";

import { Button } from "@/components/ui/button";
import { Popover, PopoverContent, PopoverTrigger } from "@/components/ui/popover";
import { ACCIONES, CATALOGO, OPERADORES_POR_TIPO, buscarCampo, type Campo } from "@/lib/catalogo";
import { comparacion, listaEn } from "@/lib/dsl";
import { cn } from "@/lib/utils";

const CHIP =
  "inline-flex items-center gap-1 rounded-full border border-[#CBD5E6] bg-chip px-2.5 py-1 text-meta font-medium text-primary transition-colors hover:border-primary focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary dark:border-line";
const CHIP_ACCION: Record<(typeof ACCIONES)[number], string> = {
  BLOQUEAR: "border-[#F5C2C2] bg-danger-bg text-danger hover:border-danger dark:border-danger/40",
  REVISAR:
    "border-[#F6D58E] bg-warning-bg text-warning hover:border-warning dark:border-warning/40",
  PERMITIR:
    "border-[#B7DFC2] bg-success-bg text-success hover:border-success dark:border-success/40",
};

const CONTROL = "h-8 w-full rounded-control border border-line bg-card px-2 text-meta";

function SelectorCampo({
  valor,
  onCambiar,
  tipos,
}: {
  valor: string;
  onCambiar: (v: string) => void;
  tipos?: string[];
}) {
  const campos = tipos ? CATALOGO.filter((c) => tipos.includes(c.tipo)) : CATALOGO;
  return (
    <label className="flex flex-col gap-1 text-[11px] font-semibold text-muted">
      Campo
      <select value={valor} onChange={(e) => onCambiar(e.target.value)} className={CONTROL}>
        {campos.map((c) => (
          <option key={c.identificador} value={c.identificador}>
            {c.identificador} · {c.tipo.toLowerCase()}
          </option>
        ))}
      </select>
    </label>
  );
}

function EntradaValor({
  campo,
  valor,
  onCambiar,
}: {
  campo: Campo;
  valor: string;
  onCambiar: (v: string) => void;
}) {
  const opciones = campo.tipo === "BOOLEANO" ? ["VERDADERO", "FALSO"] : campo.valores;
  return (
    <label className="flex flex-col gap-1 text-[11px] font-semibold text-muted">
      Valor <span className="font-normal">({campo.dominio})</span>
      {opciones ? (
        <select value={valor} onChange={(e) => onCambiar(e.target.value)} className={CONTROL}>
          {opciones.map((o) => (
            <option key={o}>{o}</option>
          ))}
        </select>
      ) : (
        <input
          required
          value={valor}
          onChange={(e) => onCambiar(e.target.value)}
          inputMode={campo.tipo === "NUMERICO" ? "decimal" : "text"}
          pattern={campo.tipo === "NUMERICO" ? String.raw`[0-9]+(\.[0-9]+)?` : undefined}
          placeholder={campo.tipo === "NUMERICO" ? "5000" : "VE"}
          className={CONTROL}
        />
      )}
    </label>
  );
}

function valorInicial(campo: Campo): string {
  if (campo.tipo === "BOOLEANO") return "VERDADERO";
  return campo.valores?.[0] ?? "";
}

function ChipPopover({
  etiqueta,
  children,
  abierto,
  onAbierto,
}: {
  etiqueta: string;
  children: ReactNode;
  abierto: boolean;
  onAbierto: (v: boolean) => void;
}) {
  return (
    <Popover open={abierto} onOpenChange={onAbierto}>
      <PopoverTrigger className={CHIP}>
        <Plus className="size-3" aria-hidden />
        {etiqueta}
      </PopoverTrigger>
      <PopoverContent className="w-72 p-3">{children}</PopoverContent>
    </Popover>
  );
}

function PopoverComparacion({ onInsertar }: { onInsertar: (t: string) => void }) {
  const [abierto, setAbierto] = useState(false);
  const [id, setId] = useState(CATALOGO[0].identificador);
  const campo = buscarCampo(id) ?? CATALOGO[0];
  const operadores = OPERADORES_POR_TIPO[campo.tipo];
  const [operador, setOperador] = useState(operadores[0]);
  const [valor, setValor] = useState(valorInicial(campo));

  const cambiarCampo = (nuevo: string) => {
    const c = buscarCampo(nuevo) ?? CATALOGO[0];
    setId(nuevo);
    setOperador(OPERADORES_POR_TIPO[c.tipo][0]);
    setValor(valorInicial(c));
  };
  const enviar = (e: FormEvent) => {
    e.preventDefault();
    onInsertar(comparacion(campo, operador, valor));
    setAbierto(false);
  };

  return (
    <ChipPopover etiqueta="Comparación" abierto={abierto} onAbierto={setAbierto}>
      <form onSubmit={enviar} className="flex flex-col gap-2.5">
        <SelectorCampo valor={id} onCambiar={cambiarCampo} />
        <fieldset>
          <legend className="mb-1 text-[11px] font-semibold text-muted">
            Operador válido para {campo.tipo.toLowerCase()}
          </legend>
          <div className="flex flex-wrap gap-1">
            {operadores.map((op) => (
              <button
                key={op}
                type="button"
                aria-pressed={op === operador}
                onClick={() => setOperador(op)}
                className={cn(
                  "min-w-9 rounded-chip border px-2 py-1 font-mono text-meta",
                  op === operador
                    ? "border-primary bg-primary text-primary-fg"
                    : "border-line hover:border-primary",
                )}
              >
                {op}
              </button>
            ))}
          </div>
        </fieldset>
        <EntradaValor campo={campo} valor={valor} onCambiar={setValor} />
        <p className="rounded-chip bg-code px-2 py-1 font-mono text-[11.5px]">
          {comparacion(campo, operador, valor || "…")}
        </p>
        <Button type="submit" variant="primary" size="sm">
          Insertar comparación
        </Button>
      </form>
    </ChipPopover>
  );
}

function PopoverLista({ onInsertar }: { onInsertar: (t: string) => void }) {
  const [abierto, setAbierto] = useState(false);
  const candidatos = CATALOGO.filter((c) => c.tipo !== "BOOLEANO");
  const [id, setId] = useState("PAIS_ORIGEN");
  const campo = buscarCampo(id) ?? candidatos[0];
  const [texto, setTexto] = useState("VE, NG");
  const [marcados, setMarcados] = useState<string[]>([]);

  const valores = campo.valores
    ? marcados
    : texto
        .split(",")
        .map((v) => v.trim())
        .filter(Boolean);
  const enviar = (e: FormEvent) => {
    e.preventDefault();
    if (!valores.length) return;
    onInsertar(listaEn(campo, valores));
    setAbierto(false);
  };

  return (
    <ChipPopover etiqueta="Lista EN" abierto={abierto} onAbierto={setAbierto}>
      <form onSubmit={enviar} className="flex flex-col gap-2.5">
        <SelectorCampo
          valor={id}
          tipos={["NUMERICO", "CADENA"]}
          onCambiar={(v) => {
            setId(v);
            setMarcados([]);
          }}
        />
        {campo.valores ? (
          <fieldset className="flex flex-wrap gap-2">
            <legend className="mb-1 text-[11px] font-semibold text-muted">
              Valores ({campo.dominio})
            </legend>
            {campo.valores.map((v) => (
              <label key={v} className="flex items-center gap-1 text-meta">
                <input
                  type="checkbox"
                  checked={marcados.includes(v)}
                  onChange={(e) =>
                    setMarcados((m) => (e.target.checked ? [...m, v] : m.filter((x) => x !== v)))
                  }
                />
                {v}
              </label>
            ))}
          </fieldset>
        ) : (
          <label className="flex flex-col gap-1 text-[11px] font-semibold text-muted">
            Valores separados por coma
            <input value={texto} onChange={(e) => setTexto(e.target.value)} className={CONTROL} />
          </label>
        )}
        <p className="rounded-chip bg-code px-2 py-1 font-mono text-[11.5px]">
          {valores.length ? listaEn(campo, valores) : "Elige al menos un valor"}
        </p>
        <Button type="submit" variant="primary" size="sm" disabled={!valores.length}>
          Insertar lista
        </Button>
      </form>
    </ChipPopover>
  );
}

function PopoverCampo({ onInsertar }: { onInsertar: (t: string) => void }) {
  const [abierto, setAbierto] = useState(false);
  return (
    <ChipPopover etiqueta="Campo" abierto={abierto} onAbierto={setAbierto}>
      <p className="mb-1.5 px-1 text-[11px] font-semibold uppercase tracking-wide text-muted">
        Catálogo de la transacción
      </p>
      <ul className="max-h-64 overflow-auto">
        {CATALOGO.map((c) => (
          <li key={c.identificador}>
            <button
              type="button"
              onClick={() => {
                onInsertar(c.identificador);
                setAbierto(false);
              }}
              className="flex w-full flex-col rounded-chip px-2 py-1.5 text-left hover:bg-chip focus-visible:bg-chip focus-visible:outline-none"
            >
              <span className="flex items-center justify-between gap-2">
                <span className="font-mono text-meta font-medium">{c.identificador}</span>
                <span className="rounded-chip bg-chip px-1.5 text-[10.5px] text-primary">
                  {c.tipo}
                </span>
              </span>
              <span className="text-[11px] text-muted">{c.descripcion}</span>
            </button>
          </li>
        ))}
      </ul>
    </ChipPopover>
  );
}

interface RuleBuilderProps {
  /** Recibe el fragmento DSL que se debe insertar en el cursor del editor. */
  onInsertar: (fragmento: string) => void;
  className?: string;
}

/** Constructor visual: el analista arma la regla con botones y nunca escribe código. */
export function RuleBuilder({ onInsertar, className }: RuleBuilderProps) {
  return (
    <div className={cn("flex flex-col gap-2", className)}>
      <p className="text-[11.5px] font-semibold uppercase tracking-[0.6px] text-muted">
        Constructor visual — sin escribir código
      </p>
      <div
        className="flex flex-wrap gap-1.5"
        role="toolbar"
        aria-label="Constructor visual de reglas"
      >
        <PopoverCampo onInsertar={onInsertar} />
        <PopoverComparacion onInsertar={onInsertar} />
        <PopoverLista onInsertar={onInsertar} />
        {(["Y", "O", "NO"] as const).map((op) => (
          <button key={op} type="button" className={CHIP} onClick={() => onInsertar(op)}>
            <Plus className="size-3" aria-hidden />
            {op}
          </button>
        ))}
        {ACCIONES.map((accion) => (
          <button
            key={accion}
            type="button"
            className={cn(CHIP, CHIP_ACCION[accion])}
            onClick={() => onInsertar(`ENTONCES ${accion}`)}
            title={`Termina la regla con ENTONCES ${accion}`}
          >
            {accion}
          </button>
        ))}
      </div>
    </div>
  );
}
