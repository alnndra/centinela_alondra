import { TRADUCCION } from "@/lib/traduccion";

export function TablaTraduccion() {
  return (
    <div className="overflow-x-auto">
      <table className="w-full border-collapse text-meta">
        <caption className="sr-only">Reglas de traducción</caption>
        <thead className="bg-bg text-left text-[11px] uppercase tracking-wide text-muted">
          <tr>
            <th scope="col" className="px-2.5 py-2">
              DSL
            </th>
            <th scope="col" className="px-2.5 py-2">
              T-SQL
            </th>
            <th scope="col" className="px-2.5 py-2">
              Python
            </th>
          </tr>
        </thead>
        <tbody className="font-mono">
          {TRADUCCION.map(([dsl, sql, py]) => (
            <tr key={dsl} className="border-t border-line">
              <td className="px-2.5 py-1.5 text-primary">{dsl}</td>
              <td className="px-2.5 py-1.5">{sql}</td>
              <td className="px-2.5 py-1.5">{py}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
