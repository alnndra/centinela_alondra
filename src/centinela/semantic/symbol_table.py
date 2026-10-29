"""Tabla de símbolos = catálogo de campos de la transacción (§5.1)."""

from collections.abc import Iterable

from centinela.domain.ast import Identificador, Programa, recorrer
from centinela.domain.catalogo import CATALOGO, CampoCatalogo


class TablaSimbolos:
    """Los identificadores no se declaran en el programa: vienen de este catálogo."""

    def __init__(self, campos: Iterable[CampoCatalogo] = CATALOGO) -> None:
        self._campos = {campo.identificador: campo for campo in campos}

    def buscar(self, identificador: str) -> CampoCatalogo | None:
        return self._campos.get(identificador)

    def todos(self) -> list[CampoCatalogo]:
        return list(self._campos.values())

    def usados(self, programa: Programa) -> list[CampoCatalogo]:
        nombres = {n.nombre for n in recorrer(programa) if isinstance(n, Identificador)}
        return [campo for campo in self._campos.values() if campo.identificador in nombres]
