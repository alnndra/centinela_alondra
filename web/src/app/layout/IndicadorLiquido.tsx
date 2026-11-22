import { useLayoutEffect, useState, type RefObject } from "react";
import { useLocation } from "react-router-dom";

interface Posicion {
  y: number;
  alto: number;
}

/**
 * Liquid morph: el resaltado de la pantalla activa se desliza entre enlaces como una gota.
 * Son dos manchas con distinta velocidad; el filtro SVG las fusiona mientras se separan.
 * Es decorativo (aria-hidden): el estado real lo da `aria-current` en cada enlace.
 */
export function IndicadorLiquido({ nav }: { nav: RefObject<HTMLElement> }) {
  const { pathname } = useLocation();
  const [pos, setPos] = useState<Posicion | null>(null);
  const [animar, setAnimar] = useState(false);

  useLayoutEffect(() => {
    const medir = () => {
      const activo = nav.current?.querySelector<HTMLElement>('[aria-current="page"]');
      setPos(activo ? { y: activo.offsetTop, alto: activo.offsetHeight } : null);
    };
    medir();
    window.addEventListener("resize", medir);
    // la primera colocación es instantánea: solo se anima al cambiar de pantalla
    const cuadro = requestAnimationFrame(() => setAnimar(true));
    return () => {
      window.removeEventListener("resize", medir);
      cancelAnimationFrame(cuadro);
    };
  }, [nav, pathname]);

  if (!pos) return null;
  const estilo = (duracion: number) => ({
    height: pos.alto,
    transform: `translateY(${pos.y}px)`,
    transition: animar ? `transform ${duracion}ms cubic-bezier(.3,1.25,.5,1)` : "none",
  });

  return (
    <>
      <svg width="0" height="0" className="absolute" aria-hidden focusable="false">
        <defs>
          <filter id="liquido">
            <feGaussianBlur in="SourceGraphic" stdDeviation="5" result="difuso" />
            <feColorMatrix
              in="difuso"
              mode="matrix"
              values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 18 -8"
            />
          </filter>
        </defs>
      </svg>
      {/* la opacidad va fuera del filtro: el contraste del «goo» necesita manchas opacas */}
      <div aria-hidden className="pointer-events-none absolute inset-0 opacity-[.16]">
        <div className="absolute inset-0" style={{ filter: "url(#liquido)" }}>
          <span className="absolute inset-x-0 top-0 rounded-control bg-white" style={estilo(420)} />
          <span className="absolute inset-x-0 top-0 rounded-control bg-white" style={estilo(760)} />
        </div>
      </div>
    </>
  );
}
