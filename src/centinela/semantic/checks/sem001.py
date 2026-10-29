"""SEM001: todo identificador debe existir en la tabla de símbolos."""

from centinela.domain.ast import Identificador
from centinela.domain.diagnosticos import Diagnostico, crear
from centinela.semantic.checks.base import ContextoSemantico, nodos_de


class Sem001:
    codigo = "SEM001"

    def verificar(self, contexto: ContextoSemantico) -> list[Diagnostico]:
        return [
            crear(self.codigo, n.pos.linea, n.pos.columna, identificador=n.nombre)
            for n in nodos_de(contexto.programa, Identificador)
            if contexto.tabla.buscar(n.nombre) is None
        ]
