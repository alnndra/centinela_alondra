"""Esquemas Pydantic de la API. El de compilación refleja CompilationResult (contrato único)."""

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from centinela.pipeline.servicios.puertos import EstadoRegla

Objetivo = Literal["sql", "python", "json"]

REFERENCIA = (
    "REGLA 'Monto atipico extranjero' PRIORIDAD 1:\n"
    "SI MONTO_TX > PROMEDIO_30D * 3 Y PAIS_ORIGEN EN ['VE', 'NG'] ENTONCES BLOQUEAR"
)


# ---------------------------------------------------------------- errores
class ErrorDetalle(BaseModel):
    codigo: str
    mensaje: str
    detalles: Any = None


class RespuestaError(BaseModel):
    error: ErrorDetalle


# ---------------------------------------------------------------- compilación
class CompilarPeticion(BaseModel):
    codigo: str = Field(max_length=1_048_576, examples=[REFERENCIA])
    objetivos: list[Objetivo] = Field(
        default=["sql", "python", "json"],
        description="Lista vacía: solo análisis (validación en vivo), sin traducir ni registrar.",
    )


class TokenSchema(BaseModel):
    indice: int
    lexema: str
    token: str
    linea: int
    columna: int


class NodoArbolSchema(BaseModel):
    nombre: str
    lexema: str | None = None
    hijos: list["NodoArbolSchema"] = []


class SimboloSchema(BaseModel):
    identificador: str
    tipo: str
    columna_sql: str
    dominio: str
    descripcion: str


class DiagnosticoSchema(BaseModel):
    codigo: str
    fase: str
    severidad: str
    linea: int
    columna: int
    mensaje: str
    sugerencia: str | None = None
    detalle_tecnico: str | None = None


class ResultadoCompilacion(BaseModel):
    """CompilationResult + el id con el que quedó registrada la compilación
    (None en una validación sin objetivos, que no se registra)."""

    compilacion_id: int | None
    codigo_fuente: str
    exitosa: bool
    tokens: list[TokenSchema]
    arbol_sintactico: NodoArbolSchema | None
    derivacion: list[str]
    ast: dict[str, Any] | None
    tabla_simbolos: list[SimboloSchema]
    diagnosticos: list[DiagnosticoSchema]
    traducciones: dict[str, str]
    tiempos_ms: dict[str, float]


# ---------------------------------------------------------------- reglas
class ReglaCrear(BaseModel):
    nombre: str = Field(min_length=1, max_length=120, examples=["Monto atipico extranjero"])
    codigo_fuente: str = Field(min_length=1, max_length=1_048_576, examples=[REFERENCIA])
    creado_por: str = Field(default="analista", max_length=80)


class ReglaActualizar(BaseModel):
    nombre: str | None = Field(default=None, min_length=1, max_length=120)
    codigo_fuente: str | None = Field(default=None, min_length=1, max_length=1_048_576)


class ReglaSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    codigo_fuente: str
    estado: EstadoRegla
    prioridad: int | None
    accion: str | None
    version: int
    sql_generado: str | None
    python_generado: str | None
    ast_json: str | None
    creado_por: str
    creado_en: datetime | None
    actualizado_en: datetime | None


# ---------------------------------------------------------------- autómatas y gramática
class AutomataResumen(BaseModel):
    id: str
    nombre: str
    er: str
    tiene_afnd: bool


class SimularPeticion(BaseModel):
    cadena: str = Field(max_length=200, examples=["MONTO_TX"])


class PasoSchema(BaseModel):
    desde: str
    caracter: str
    clase: str
    hacia: str | None


class SimulacionCadena(BaseModel):
    cadena: str
    aceptada: bool
    estados: list[str]
    pasos: list[PasoSchema]
    motivo: str


# ---------------------------------------------------------------- simulación y dashboard
class SimulacionPeticion(BaseModel):
    n_transacciones: int = Field(default=10_000, ge=1, le=100_000)
    semilla: int = 42


class ResumenSimulacionSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    simulacion_id: str
    n_transacciones: int
    semilla: int
    reglas_activas: int
    decisiones: dict[str, int]
    latencia_ms: dict[str, float]
    fraude: dict[str, int]
    duracion_ms: float


class MetricasSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    compilaciones: dict[str, int]
    errores_por_fase: dict[str, int]
    errores_por_codigo: dict[str, int]
    decisiones: dict[str, int]
    simulacion_id: str | None
    latencia_compilacion_ms: dict[str, float]
