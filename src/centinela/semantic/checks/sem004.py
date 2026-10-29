"""SEM004: + - * / solo se aplican a operandos NUMERICO."""

from centinela.domain.ast import OpAritmetico
from centinela.domain.diagnosticos import Diagnostico, crear
from centinela.domain.tipos import TipoDato
from centinela.semantic.checks.base import ContextoSemantico, nodos_de, nombre_tipo, texto_nodo


class Sem004:
    codigo = "SEM004"

    def verificar(self, contexto: ContextoSemantico) -> list[Diagnostico]:
        diagnosticos: list[Diagnostico] = []
        for o in nodos_de(contexto.programa, OpAritmetico):
            for operando in (o.izq, o.der):
                if operando.tipo is not None and operando.tipo is not TipoDato.NUMERICO:
                    diagnosticos.append(
                        crear(
                            self.codigo,
                            o.pos.linea,
                            o.pos.columna,
                            operador=o.op,
                            operando=texto_nodo(operando),
                            tipo=nombre_tipo(operando.tipo),
                        )
                    )
                    break
        return diagnosticos
