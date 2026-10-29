"""SEM002: los operandos de una comparación deben ser del mismo tipo."""

from centinela.domain.ast import Comparacion
from centinela.domain.diagnosticos import Diagnostico, crear
from centinela.semantic.checks.base import (
    ContextoSemantico,
    nodos_de,
    nombre_tipo,
    texto_con_articulo,
    texto_nodo,
)


def tipos_incompatibles(comparacion: Comparacion) -> bool:
    """Ambos tipos se conocen y difieren (si uno es desconocido ya hay otro error)."""
    izq, der = comparacion.izq.tipo, comparacion.der.tipo
    return izq is not None and der is not None and izq is not der


class Sem002:
    codigo = "SEM002"

    def verificar(self, contexto: ContextoSemantico) -> list[Diagnostico]:
        diagnosticos: list[Diagnostico] = []
        for c in nodos_de(contexto.programa, Comparacion):
            if c.izq.tipo is not None and tipos_incompatibles(c):
                diagnosticos.append(
                    crear(
                        self.codigo,
                        c.pos.linea,
                        c.pos.columna,
                        izq=texto_nodo(c.izq),
                        tipo_izq=nombre_tipo(c.izq.tipo),
                        der=texto_con_articulo(c.der),
                    )
                )
        return diagnosticos
