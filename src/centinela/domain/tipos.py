"""Tipos básicos del dominio: enumeraciones, posición y dominios de valores de los campos."""

from dataclasses import dataclass
from enum import Enum


class TipoDato(Enum):
    NUMERICO = "NUMERICO"
    CADENA = "CADENA"
    BOOLEANO = "BOOLEANO"


class Accion(Enum):
    BLOQUEAR = "BLOQUEAR"
    PERMITIR = "PERMITIR"
    REVISAR = "REVISAR"

    @property
    def rango(self) -> int:
        """Orden de severidad al desempatar reglas: BLOQUEAR > REVISAR > PERMITIR."""
        return _RANGO_ACCION[self]


_RANGO_ACCION = {Accion.BLOQUEAR: 0, Accion.REVISAR: 1, Accion.PERMITIR: 2}


class Fase(Enum):
    LEXICO = "LEXICO"
    SINTACTICO = "SINTACTICO"
    SEMANTICO = "SEMANTICO"


class Severidad(Enum):
    ERROR = "ERROR"
    ADVERTENCIA = "ADVERTENCIA"


@dataclass(frozen=True)
class Posicion:
    """Línea (base 1) y columna (base 0, convención ANTLR)."""

    linea: int
    columna: int


ValorDominio = str | int | float | bool


@dataclass(frozen=True)
class RangoNumerico:
    """Intervalo cerrado; un extremo en None significa sin límite."""

    min: float | None = None
    max: float | None = None

    def contiene(self, valor: ValorDominio) -> bool:
        if isinstance(valor, bool | str):
            return False
        return (self.min is None or valor >= self.min) and (self.max is None or valor <= self.max)

    def describir(self) -> str:
        if self.min is not None and self.max is not None:
            return f"entre {self.min:g} y {self.max:g}"
        return f"mayor o igual a {self.min:g}" if self.min is not None else "sin límite"


@dataclass(frozen=True)
class Enumeracion:
    valores: tuple[str | bool, ...]

    def contiene(self, valor: ValorDominio) -> bool:
        return any(valor == v and type(valor) is type(v) for v in self.valores)

    def describir(self) -> str:
        return "uno de " + ", ".join(_texto_valor(v) for v in self.valores)


@dataclass(frozen=True)
class Abierto:
    """Dominio sin restricción (p. ej. PAIS_ORIGEN: código ISO o categoría)."""

    def contiene(self, valor: ValorDominio) -> bool:
        return True

    def describir(self) -> str:
        return "abierto"


Dominio = RangoNumerico | Enumeracion | Abierto


def _texto_valor(valor: str | bool) -> str:
    if isinstance(valor, bool):
        return "VERDADERO" if valor else "FALSO"
    return f"'{valor}'"
