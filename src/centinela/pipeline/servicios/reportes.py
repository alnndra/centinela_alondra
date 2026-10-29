"""Servicio de reportes: el PDF de una compilación registrada (§13)."""

from datetime import UTC, datetime

from centinela.pipeline.servicios.puertos import DatosReporte, GeneradorReporte, UnidadDeTrabajo
from centinela.pipeline.servicios.reglas import ServicioReglas

USUARIO_POR_DEFECTO = "analista"


class ServicioReportes:
    def __init__(
        self, uow: UnidadDeTrabajo, reglas: ServicioReglas, generador: GeneradorReporte
    ) -> None:
        self._uow = uow
        self._reglas = reglas
        self._generador = generador

    def pdf_compilacion(self, compilacion_id: int) -> bytes:
        compilacion = self._reglas.compilacion(compilacion_id)
        datos = DatosReporte(
            compilacion_id=compilacion_id,
            resultado=self._reglas.recompilar(compilacion_id),
            fecha=compilacion.creado_en or datetime.now(UTC).replace(tzinfo=None),
            usuario=self._usuario(compilacion.regla_id),
        )
        return self._generador(datos)

    def _usuario(self, regla_id: int | None) -> str:
        regla = self._uow.reglas.obtener(regla_id) if regla_id is not None else None
        return regla.creado_por if regla is not None else USUARIO_POR_DEFECTO
