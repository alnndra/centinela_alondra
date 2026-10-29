"""SEM005: los elementos de ``EN [...]`` deben tener el tipo del operando izquierdo (↓)."""

from centinela.domain.ast import Pertenencia
from centinela.domain.diagnosticos import Diagnostico, crear
from centinela.semantic.checks.base import ContextoSemantico, nodos_de, texto_nodo


class Sem005:
    codigo = "SEM005"

    def verificar(self, contexto: ContextoSemantico) -> list[Diagnostico]:
        diagnosticos: list[Diagnostico] = []
        for p in nodos_de(contexto.programa, Pertenencia):
            esperado = p.lista.tipo_esperado
            if esperado is None:
                continue
            diagnosticos.extend(
                crear(
                    self.codigo,
                    v.pos.linea,
                    v.pos.columna,
                    elemento=texto_nodo(v),
                    campo=texto_nodo(p.expr),
                )
                for v in p.lista.valores
                if v.tipo is not esperado
            )
        return diagnosticos
