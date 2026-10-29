import type { Simbolo, Token } from "@/api/modelos";
import { TokenChip } from "@/components/StatusBadge";

/** Tabla de símbolos: los campos del catálogo y si la regla los usa. */
export function TablaSimbolos({ simbolos, tokens }: { simbolos: Simbolo[]; tokens: Token[] }) {
  const usados = new Set(tokens.filter((t) => t.token === "IDENTIFICADOR").map((t) => t.lexema));
  return (
    <div className="overflow-x-auto">
      <table className="w-full border-collapse text-meta">
        <caption className="sr-only">Tabla de símbolos</caption>
        <thead className="bg-bg text-left text-[11px] uppercase tracking-wide text-muted">
          <tr>
            <th scope="col" className="px-2.5 py-2">
              Campo
            </th>
            <th scope="col" className="px-2.5 py-2">
              Tipo
            </th>
            <th scope="col" className="px-2.5 py-2">
              Columna SQL
            </th>
            <th scope="col" className="px-2.5 py-2">
              Dominio
            </th>
            <th scope="col" className="px-2.5 py-2">
              Usado
            </th>
          </tr>
        </thead>
        <tbody>
          {simbolos.map((s) => (
            <tr key={s.identificador} className="border-t border-line">
              <th
                scope="row"
                className="px-2.5 py-1.5 text-left font-mono font-medium"
                title={s.descripcion}
              >
                {s.identificador}
              </th>
              <td className="px-2.5 py-1.5">
                <TokenChip>{s.tipo}</TokenChip>
              </td>
              <td className="px-2.5 py-1.5 font-mono text-muted">{s.columna_sql}</td>
              <td className="px-2.5 py-1.5">{s.dominio}</td>
              <td className="px-2.5 py-1.5">
                {usados.has(s.identificador) ? (
                  <b className="text-success">Sí</b>
                ) : (
                  <span className="text-muted">No</span>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
