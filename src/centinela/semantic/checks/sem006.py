"""SEM006: no se permite la división entre el literal cero."""

from centinela.domain.ast import OpAritmetico
from centinela.domain.diagnosticos import Diagnostico, crear
from centinela.semantic.checks.base import ContextoSemantico, es_numerico_literal, nodos_de


class Sem006:
    codigo = "SEM006"

    def verificar(self, contexto: ContextoSemantico) -> list[Diagnostico]:
        return [
            crear(self.codigo, o.der.pos.linea, o.der.pos.columna)
            for o in nodos_de(contexto.programa, OpAritmetico)
            if o.op == "/" and es_numerico_literal(o.der, 0)
        ]
