const ANCHO = 96;
const ALTO = ANCHO / 2;
const GROSOR = 22;

interface Etapa {
  nombre: string;
  salida: string;
}

const ETAPAS: Etapa[] = [
  { nombre: "Léxico", salida: "tokens" },
  { nombre: "Sintáctico", salida: "árbol de la regla" },
  { nombre: "Semántico", salida: "tipos y catálogo" },
  { nombre: "Traducción", salida: "T-SQL, Python y JSON" },
];

function puntos(...p: Array<[number, number]>): string {
  return p.map(([x, y]) => `${x},${y}`).join(" ");
}

interface LosaProps {
  cx: number;
  cy: number;
  ultima: boolean;
  retardo: number;
}

/** Una losa isométrica 2:1 centrada en (cx, cy): cara superior, izquierda y derecha. */
function Losa({ cx, cy, ultima, retardo }: LosaProps) {
  const hx = ANCHO / 2;
  const hy = ALTO / 2;
  const trazo = ultima ? "#BAE6FD" : "#7DD3FC";
  return (
    <g className="animate-encender" style={{ animationDelay: `${retardo}ms` }}>
      <polygon
        points={puntos(
          [cx - hx, cy],
          [cx, cy + hy],
          [cx, cy + hy + GROSOR],
          [cx - hx, cy + GROSOR],
        )}
        fill="rgba(59,130,246,0.28)"
        stroke={trazo}
        strokeOpacity="0.7"
      />
      <polygon
        points={puntos(
          [cx, cy + hy],
          [cx + hx, cy],
          [cx + hx, cy + GROSOR],
          [cx, cy + hy + GROSOR],
        )}
        fill="rgba(30,64,175,0.45)"
        stroke={trazo}
        strokeOpacity="0.7"
      />
      <polygon
        points={puntos([cx, cy - hy], [cx + hx, cy], [cx, cy + hy], [cx - hx, cy])}
        fill={ultima ? "rgba(186,230,253,0.34)" : "rgba(125,211,252,0.2)"}
        stroke={trazo}
        strokeWidth="1.2"
      />
    </g>
  );
}

/** Las cuatro fases del compilador como un plano isométrico (solo ilustración). */
export function PipelineIsometrico({ className }: { className?: string }) {
  const centros = ETAPAS.map((_, i) => ({ cx: 70 + i * 74, cy: 268 - i * 37 }));
  return (
    <svg
      viewBox="0 0 490 330"
      role="img"
      aria-label="Las cuatro fases del compilador: léxico, sintáctico, semántico y traducción"
      className={className}
    >
      <g stroke="#7DD3FC" strokeOpacity="0.5" strokeDasharray="3 5" fill="none">
        {centros.slice(1).map((c, i) => (
          <line key={c.cx} x1={centros[i].cx} y1={centros[i].cy} x2={c.cx} y2={c.cy} />
        ))}
      </g>
      {ETAPAS.map((etapa, i) => {
        const { cx, cy } = centros[i];
        return (
          <g key={etapa.nombre}>
            <Losa cx={cx} cy={cy} ultima={i === ETAPAS.length - 1} retardo={2200 + i * 280} />
            <g className="animate-encender" style={{ animationDelay: `${2400 + i * 280}ms` }}>
              <text
                x={cx + 54}
                y={cy + 30}
                fill="#E2E8F0"
                fontSize="13"
                fontWeight="600"
                fontFamily="Space Grotesk, Inter, sans-serif"
              >
                {i + 1}. {etapa.nombre}
              </text>
              <text
                x={cx + 54}
                y={cy + 44}
                fill="#94A3B8"
                fontSize="10.5"
                fontFamily="JetBrains Mono, monospace"
              >
                {etapa.salida}
              </text>
            </g>
          </g>
        );
      })}
    </svg>
  );
}
