"""SEM003: > < >= <= solo se aplican a operandos NUMERICO.

Si la comparación ya tiene tipos incompatibles (SEM002) no se repite: un error, un mensaje.
"""

from centinela.domain.ast import Comparacion
from centinela.domain.diagnosticos import Diagnostico, crear
from centinela.domain.tipos import TipoDato
from centinela.semantic.checks.base import ContextoSemantico, nodos_de, nombre_tipo, texto_nodo
from centinela.semantic.checks.sem002 import tipos_incompatibles

_RELACIONALES = frozenset({">", "<", ">=", "<="})


class Sem003:
    codigo = "SEM003"

    def verificar(self, contexto: ContextoSemantico) -> list[Diagnostico]:
        diagnosticos: list[Diagnostico] = []
        for c in nodos_de(contexto.programa, Comparacion):
            if c.op not in _RELACIONALES or tipos_incompatibles(c):
                continue
            for operando in (c.izq, c.der):
                if operando.tipo is not None and operando.tipo is not TipoDato.NUMERICO:
                    diagnosticos.append(
                        crear(
                            self.codigo,
                            c.pos.linea,
                            c.pos.columna,
                            operador=c.op,
                            operando=texto_nodo(operando),
                            tipo=nombre_tipo(operando.tipo),
                        )
                    )
                    break
        return diagnosticos
