import { useEffect, useRef } from "react";

import { prefiereMenosMovimiento } from "./decodificar";

interface Nodo {
  x: number;
  y: number;
  vx: number;
  vy: number;
  /** Una transacción marcada como sospechosa: se dibuja en rojo y late. */
  alerta: boolean;
}

const DISTANCIA = 130;
const DISTANCIA_RATON = 170;

function crearNodo(ancho: number, alto: number): Nodo {
  return {
    x: Math.random() * ancho,
    y: Math.random() * alto,
    vx: (Math.random() - 0.5) * 0.35,
    vy: (Math.random() - 0.5) * 0.35,
    alerta: Math.random() < 0.07,
  };
}

function mover(n: Nodo, ancho: number, alto: number): void {
  n.x += n.vx;
  n.y += n.vy;
  if (n.x < 0 || n.x > ancho) n.vx *= -1;
  if (n.y < 0 || n.y > alto) n.vy *= -1;
}

/** Red de nodos que se conectan por cercanía: evoca el flujo de transacciones que se vigila. */
export function ParticulasRed({ className }: { className?: string }) {
  const lienzo = useRef<HTMLCanvasElement>(null);

  useEffect(() => {
    const canvas = lienzo.current;
    const ctx = canvas?.getContext("2d");
    if (!canvas || !ctx) return;

    let ancho = 0;
    let alto = 0;
    let nodos: Nodo[] = [];
    let cuadro = 0;
    const raton = { x: -1000, y: -1000 };
    const estatico = prefiereMenosMovimiento();

    const preparar = () => {
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      ancho = canvas.clientWidth;
      alto = canvas.clientHeight;
      canvas.width = ancho * dpr;
      canvas.height = alto * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      const cantidad = Math.max(24, Math.min(80, Math.round((ancho * alto) / 16000)));
      nodos = Array.from({ length: cantidad }, () => crearNodo(ancho, alto));
    };

    const linea = (ax: number, ay: number, bx: number, by: number, alfa: number, rojo: boolean) => {
      ctx.strokeStyle = rojo ? `rgba(248,113,113,${alfa})` : `rgba(125,211,252,${alfa})`;
      ctx.beginPath();
      ctx.moveTo(ax, ay);
      ctx.lineTo(bx, by);
      ctx.stroke();
    };

    const dibujar = (tiempo: number) => {
      ctx.clearRect(0, 0, ancho, alto);
      ctx.lineWidth = 1;
      for (let i = 0; i < nodos.length; i++) {
        const a = nodos[i];
        for (let j = i + 1; j < nodos.length; j++) {
          const b = nodos[j];
          const d = Math.hypot(a.x - b.x, a.y - b.y);
          if (d < DISTANCIA) {
            linea(a.x, a.y, b.x, b.y, (1 - d / DISTANCIA) * 0.32, a.alerta || b.alerta);
          }
        }
        const dr = Math.hypot(a.x - raton.x, a.y - raton.y);
        if (dr < DISTANCIA_RATON) {
          linea(a.x, a.y, raton.x, raton.y, (1 - dr / DISTANCIA_RATON) * 0.45, false);
        }
      }
      for (const n of nodos) {
        const latido = n.alerta ? 1 + 0.5 * Math.sin(tiempo / 380) : 1;
        ctx.fillStyle = n.alerta ? "rgba(248,113,113,0.95)" : "rgba(186,230,253,0.8)";
        ctx.beginPath();
        ctx.arc(n.x, n.y, (n.alerta ? 2.6 : 1.8) * latido, 0, Math.PI * 2);
        ctx.fill();
      }
    };

    const paso = (tiempo: number) => {
      for (const n of nodos) mover(n, ancho, alto);
      dibujar(tiempo);
      cuadro = requestAnimationFrame(paso);
    };
    const arrancar = () => {
      if (!estatico && !cuadro) cuadro = requestAnimationFrame(paso);
    };
    const parar = () => {
      cancelAnimationFrame(cuadro);
      cuadro = 0;
    };
    const alCambiarVisibilidad = () => (document.hidden ? parar() : arrancar());
    const alMoverRaton = (e: MouseEvent) => {
      const caja = canvas.getBoundingClientRect();
      raton.x = e.clientX - caja.left;
      raton.y = e.clientY - caja.top;
    };
    const alSalirRaton = () => {
      raton.x = -1000;
      raton.y = -1000;
    };
    const alRedimensionar = () => {
      preparar();
      if (estatico) dibujar(0);
    };

    preparar();
    if (estatico) dibujar(0);
    else arrancar();

    const observador = new ResizeObserver(alRedimensionar);
    observador.observe(canvas);
    document.addEventListener("visibilitychange", alCambiarVisibilidad);
    window.addEventListener("mousemove", alMoverRaton);
    document.documentElement.addEventListener("mouseleave", alSalirRaton);
    return () => {
      parar();
      observador.disconnect();
      document.removeEventListener("visibilitychange", alCambiarVisibilidad);
      window.removeEventListener("mousemove", alMoverRaton);
      document.documentElement.removeEventListener("mouseleave", alSalirRaton);
    };
  }, []);

  return <canvas ref={lienzo} aria-hidden className={className} />;
}
