import animate from "tailwindcss-animate";
import type { Config } from "tailwindcss";

/** Los colores son variables CSS (canales RGB) para que funcionen los modificadores de opacidad. */
const token = (nombre: string) => `rgb(var(--${nombre}) / <alpha-value>)`;

export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        primary: {
          DEFAULT: token("primary"),
          hover: token("primary-hover"),
          fg: token("primary-fg"),
        },
        bg: token("bg"),
        card: token("card"),
        line: token("line"),
        text: token("text"),
        muted: token("muted"),
        chip: token("chip"),
        code: token("code"),
        sidebar: {
          DEFAULT: token("sidebar"),
          fg: token("sidebar-fg"),
          muted: token("sidebar-muted"),
        },
        success: { DEFAULT: token("success"), bg: token("success-bg") },
        warning: { DEFAULT: token("warning"), bg: token("warning-bg") },
        danger: { DEFAULT: token("danger"), bg: token("danger-bg") },
        editor: {
          bg: "#0F1726",
          text: "#D6DEEB",
          linea: "#4B5875",
          keyword: "#C792EA",
          id: "#82AAFF",
          cadena: "#ECC48D",
          numero: "#F78C6C",
          operador: "#89DDFF",
          comentario: "#637777",
        },
        diagrama: {
          borde: "#1F3864",
          noTerminal: "#D9E2F3",
          operacion: "#FCE4D6",
          salida: "#E2EFDA",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "ui-monospace", "monospace"],
      },
      fontSize: {
        meta: ["12px", { lineHeight: "1.5" }],
        cuerpo: ["13px", { lineHeight: "1.5" }],
        destacado: ["14px", { lineHeight: "1.5" }],
        subtitulo: ["16px", { lineHeight: "1.5" }],
        titulo: ["20px", { lineHeight: "1.3" }],
        kpi: ["24px", { lineHeight: "1.2" }],
      },
      spacing: { "3.5": "14px", "4.5": "18px", "5.5": "22px", sidebar: "220px" },
      borderRadius: { chip: "6px", control: "8px", card: "12px" },
      boxShadow: { flotante: "0 8px 24px rgba(16,24,40,.12)" },
      gap: { grid: "14px" },
      keyframes: {
        deslizar: {
          "0%": { transform: "translateX(-100%)" },
          "100%": { transform: "translateX(300%)" },
        },
      },
    },
  },
  plugins: [animate],
} satisfies Config;
