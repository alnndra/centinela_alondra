"""CompilationResult: contrato único de salida (§8.1)."""

from dataclasses import dataclass, field

from centinela.domain.ast import Programa
from centinela.domain.catalogo import CampoCatalogo
from centinela.domain.diagnosticos import Diagnostico

Simbolo = CampoCatalogo  # una entrada de la tabla de símbolos es un campo del catálogo


@dataclass(frozen=True)
class TokenInfo:
    indice: int
    lexema: str
    token: str
    linea: int
    columna: int


@dataclass
class NodoArbol:
    """Nodo del árbol sintáctico concreto: no terminales de G en MAYÚSCULAS; hojas con lexema."""

    nombre: str
    lexema: str | None = None
    hijos: list["NodoArbol"] = field(default_factory=list)

    @property
    def es_hoja(self) -> bool:
        return not self.hijos


@dataclass
class CompilationResult:
    codigo_fuente: str
    exitosa: bool = False  # sin diagnósticos de severidad ERROR
    tokens: list[TokenInfo] = field(default_factory=list)
    arbol_sintactico: NodoArbol | None = None
    derivacion: list[str] = field(default_factory=list)
    ast: Programa | None = None
    tabla_simbolos: list[Simbolo] = field(default_factory=list)
    diagnosticos: list[Diagnostico] = field(default_factory=list)
    traducciones: dict[str, str] = field(default_factory=dict)
    tiempos_ms: dict[str, float] = field(default_factory=dict)

    @property
    def errores(self) -> list[Diagnostico]:
        return [d for d in self.diagnosticos if d.es_error]

    @property
    def advertencias(self) -> list[Diagnostico]:
        return [d for d in self.diagnosticos if not d.es_error]
