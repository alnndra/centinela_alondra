"""SEM007: un literal comparado con un campo debe pertenecer al dominio del campo.

Solo se evalúa cuando el literal tiene el tipo del campo; si no, el error es SEM002/SEM005.
"""

from collections.abc import Iterator

from centinela.domain.ast import Comparacion, Identificador, Literal, Pertenencia
from centinela.domain.catalogo import CampoCatalogo
from centinela.domain.diagnosticos import Diagnostico, crear
from centinela.semantic.checks.base import ContextoSemantico, nodos_de, texto_literal


def _pares_comparados(contexto: ContextoSemantico) -> Iterator[tuple[CampoCatalogo, Literal]]:
    """(campo, literal) de cada comparación directa campo/literal y de cada ``campo EN [...]``."""
    for c in nodos_de(contexto.programa, Comparacion):
        for campo_nodo, otro in ((c.izq, c.der), (c.der, c.izq)):
            if isinstance(campo_nodo, Identificador) and isinstance(otro, Literal):
                campo = contexto.tabla.buscar(campo_nodo.nombre)
                if campo is not None:
                    yield campo, otro
    for p in nodos_de(contexto.programa, Pertenencia):
        if isinstance(p.expr, Identificador):
            campo = contexto.tabla.buscar(p.expr.nombre)
            if campo is not None:
                yield from ((campo, v) for v in p.lista.valores)


class Sem007:
    codigo = "SEM007"

    def verificar(self, contexto: ContextoSemantico) -> list[Diagnostico]:
        return [
            crear(
                self.codigo,
                literal.pos.linea,
                literal.pos.columna,
                valor=texto_literal(literal),
                campo=campo.identificador,
                dominio=campo.dominio.describir(),
            )
            for campo, literal in _pares_comparados(contexto)
            if literal.tipo is campo.tipo and not campo.dominio.contiene(literal.valor)
        ]
