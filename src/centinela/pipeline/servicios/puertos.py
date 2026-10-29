"""Puertos de persistencia (Protocols). La infraestructura los implementa con SQLAlchemy.

Los servicios trabajan con estos registros, nunca con modelos ORM.
"""

from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from typing import Any, Protocol

from centinela.domain.catalogo import CampoCatalogo
from centinela.domain.diagnosticos import Diagnostico
from centinela.domain.resultado import CompilationResult


class EstadoRegla(StrEnum):
    BORRADOR = "BORRADOR"
    COMPILADA = "COMPILADA"
    ACTIVA = "ACTIVA"
    INACTIVA = "INACTIVA"


@dataclass
class ReglaRegistro:
    nombre: str
    codigo_fuente: str
    estado: EstadoRegla = EstadoRegla.BORRADOR
    prioridad: int | None = None
    accion: str | None = None
    version: int = 1
    sql_generado: str | None = None
    python_generado: str | None = None
    ast_json: str | None = None
    creado_por: str = "analista"
    id: int | None = None
    creado_en: datetime | None = None
    actualizado_en: datetime | None = None


@dataclass
class CompilacionRegistro:
    codigo_fuente: str
    exitosa: bool
    objetivo: str  # objetivos pedidos, separados por coma: "sql,python,json"
    tiempo_ms: float
    regla_id: int | None = None
    diagnosticos: list[Diagnostico] = field(default_factory=list)
    id: int | None = None
    creado_en: datetime | None = None


@dataclass(frozen=True)
class DecisionRegistro:
    tx_id: int
    regla_id: int | None  # None: ninguna regla se cumplió (PERMITIR por defecto)
    decision: str
    latencia_ms: float
    simulacion_id: str


@dataclass(frozen=True)
class ResumenCompilaciones:
    total: int
    exitosas: int
    errores_por_fase: dict[str, int]
    errores_por_codigo: dict[str, int]
    tiempos_ms: list[float]


@dataclass(frozen=True)
class DatosReporte:
    compilacion_id: int
    resultado: CompilationResult
    fecha: datetime
    usuario: str


class GeneradorReporte(Protocol):
    """Convierte una compilación en un documento (la infraestructura lo implementa en PDF)."""

    def __call__(self, datos: DatosReporte) -> bytes: ...


class RepositorioCatalogo(Protocol):
    def campos(self) -> list[CampoCatalogo]: ...


class RepositorioReglas(Protocol):
    def agregar(self, regla: ReglaRegistro) -> ReglaRegistro: ...
    def actualizar(self, regla: ReglaRegistro) -> ReglaRegistro: ...
    def obtener(self, regla_id: int) -> ReglaRegistro | None: ...
    def por_nombre(self, nombre: str) -> ReglaRegistro | None: ...
    def listar(self, estado: EstadoRegla | None = None) -> list[ReglaRegistro]: ...


class RepositorioCompilaciones(Protocol):
    def agregar(self, compilacion: CompilacionRegistro) -> CompilacionRegistro: ...
    def obtener(self, compilacion_id: int) -> CompilacionRegistro | None: ...
    def ultima_de_regla(self, regla_id: int) -> CompilacionRegistro | None: ...
    def listar(self, regla_id: int | None, limite: int) -> list[CompilacionRegistro]: ...
    def resumen(self) -> ResumenCompilaciones: ...


class RepositorioSimulaciones(Protocol):
    def reemplazar_transacciones(self, transacciones: Sequence[dict[str, Any]]) -> None: ...
    def guardar_decisiones(self, decisiones: Sequence[DecisionRegistro]) -> None: ...
    def ultima_simulacion(self) -> str | None: ...
    def conteo_decisiones(self, simulacion_id: str) -> dict[str, int]: ...
    def fecha_simulacion(self, simulacion_id: str) -> datetime | None: ...
    def publicar_vista(self, sql: str) -> bool: ...  # False si el motor no admite la vista


class UnidadDeTrabajo(Protocol):
    # propiedades de solo lectura: una implementación puede exponer subtipos (covarianza)
    @property
    def catalogo(self) -> RepositorioCatalogo: ...
    @property
    def reglas(self) -> RepositorioReglas: ...
    @property
    def compilaciones(self) -> RepositorioCompilaciones: ...
    @property
    def simulaciones(self) -> RepositorioSimulaciones: ...

    def commit(self) -> None: ...
    def rollback(self) -> None: ...
