"""La gramática libre de contexto G = (V, T, P, S) tal como está en el TF (§4.1)."""

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Gramatica:
    V: tuple[str, ...]  # variables (no terminales)
    T: tuple[str, ...]  # terminales (tokens)
    P: dict[str, tuple[tuple[str, ...], ...]]  # producciones: cabeza -> alternativas
    S: str  # símbolo inicial

    def produccion(self, cabeza: str) -> str:
        alternativas = " | ".join(" ".join(alt) for alt in self.P[cabeza])
        return f"{cabeza} → {alternativas}"

    def a_texto(self) -> str:
        lineas = [
            "G = (V, T, P, S)",
            "V = { " + ", ".join(self.V) + " }",
            "T = { " + ", ".join(self.T) + " }",
            f"S = {self.S}",
            "P:",
            *[f"  {self.produccion(cabeza)}" for cabeza in self.P],
        ]
        return "\n".join(lineas)

    def a_dict(self) -> dict[str, Any]:
        return {
            "V": list(self.V),
            "T": list(self.T),
            "P": [
                {"cabeza": c, "alternativas": [list(a) for a in alts], "texto": self.produccion(c)}
                for c, alts in self.P.items()
            ],
            "S": self.S,
        }


def _p(*alternativas: str) -> tuple[tuple[str, ...], ...]:
    return tuple(tuple(a.split()) for a in alternativas)


GRAMATICA = Gramatica(
    V=(
        "PROGRAMA", "REGLA", "CABECERA", "CONDICION", "TERMINO_LOGICO", "FACTOR_LOGICO",
        "COMPARACION", "LISTA", "VALORES", "EXPR_ARIT", "TERMINO", "FACTOR", "VALOR", "ACCION",
    ),
    T=(
        "PR_REGLA", "PRIORIDAD", "SI", "ENTONCES", "BLOQUEAR", "PERMITIR", "REVISAR",
        "OP_AND", "OP_OR", "OP_NOT", "EN", "BOOLEANO", "OP_RELACIONAL", "OP_SUMA", "OP_MULT",
        "PAR_IZQ", "PAR_DER", "COR_IZQ", "COR_DER", "COMA", "DOS_PUNTOS",
        "IDENTIFICADOR", "NUMERO", "CADENA",
    ),
    P={
        "PROGRAMA": _p("REGLA PROGRAMA", "REGLA"),
        "REGLA": _p("CABECERA SI CONDICION ENTONCES ACCION", "SI CONDICION ENTONCES ACCION"),
        "CABECERA": _p("PR_REGLA CADENA PRIORIDAD NUMERO DOS_PUNTOS", "PR_REGLA CADENA DOS_PUNTOS"),
        "CONDICION": _p("CONDICION OP_OR TERMINO_LOGICO", "TERMINO_LOGICO"),
        "TERMINO_LOGICO": _p("TERMINO_LOGICO OP_AND FACTOR_LOGICO", "FACTOR_LOGICO"),
        "FACTOR_LOGICO": _p("OP_NOT FACTOR_LOGICO", "COMPARACION", "PAR_IZQ CONDICION PAR_DER"),
        "COMPARACION": _p("EXPR_ARIT OP_RELACIONAL EXPR_ARIT", "EXPR_ARIT EN LISTA"),
        "LISTA": _p("COR_IZQ VALORES COR_DER"),
        "VALORES": _p("VALORES COMA VALOR", "VALOR"),
        "EXPR_ARIT": _p("EXPR_ARIT OP_SUMA TERMINO", "TERMINO"),
        "TERMINO": _p("TERMINO OP_MULT FACTOR", "FACTOR"),
        "FACTOR": _p("IDENTIFICADOR", "VALOR", "PAR_IZQ EXPR_ARIT PAR_DER"),
        "VALOR": _p("NUMERO", "CADENA", "BOOLEANO"),
        "ACCION": _p("BLOQUEAR", "PERMITIR", "REVISAR"),
    },
    S="PROGRAMA",
)  # fmt: skip
