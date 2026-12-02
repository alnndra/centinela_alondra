import { TOKENS } from "@/lib/lenguaje";

/** Autómata (AFND → AFD) que reconoce cada token agrupador. */
export const AUTOMATA_DE_TOKEN: Record<string, string> = Object.fromEntries(
  TOKENS.map((t) => [t.token, t.automata]),
);
