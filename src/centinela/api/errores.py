"""Errores uniformes: toda respuesta de error es {"error": {codigo, mensaje, detalles}}."""

import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from centinela.infrastructure.visualization import GraphvizNoDisponibleError
from centinela.pipeline.servicios.reglas import (
    CompilacionNoEncontradaError,
    ReglaDuplicadaError,
    ReglaNoActivableError,
    ReglaNoEncontradaError,
)

log = logging.getLogger("centinela.api")

_CODIGOS_HTTP = {
    400: "SOLICITUD_INVALIDA",
    404: "NO_ENCONTRADO",
    405: "METODO_NO_PERMITIDO",
    409: "CONFLICTO",
    413: "DEMASIADO_GRANDE",
    415: "TIPO_NO_SOPORTADO",
    422: "SOLICITUD_INVALIDA",
    503: "SERVICIO_NO_DISPONIBLE",
}

# excepción del dominio/servicios -> (estado HTTP, código)
_MAPA: dict[type[Exception], tuple[int, str]] = {
    ReglaNoEncontradaError: (404, "REGLA_NO_ENCONTRADA"),
    CompilacionNoEncontradaError: (404, "COMPILACION_NO_ENCONTRADA"),
    ReglaDuplicadaError: (409, "REGLA_DUPLICADA"),
    ReglaNoActivableError: (409, "REGLA_NO_ACTIVABLE"),
    GraphvizNoDisponibleError: (503, "GRAPHVIZ_NO_DISPONIBLE"),
}


def respuesta_error(
    estado: int, codigo: str, mensaje: str, detalles: object = None
) -> JSONResponse:
    contenido = {"error": {"codigo": codigo, "mensaje": mensaje, "detalles": detalles}}
    return JSONResponse(status_code=estado, content=contenido)


def registrar_manejadores(app: FastAPI) -> None:
    @app.exception_handler(HTTPException)
    async def _http(_: Request, error: HTTPException) -> JSONResponse:
        codigo = _CODIGOS_HTTP.get(error.status_code, "ERROR")
        return respuesta_error(error.status_code, codigo, str(error.detail))

    @app.exception_handler(RequestValidationError)
    async def _validacion(_: Request, error: RequestValidationError) -> JSONResponse:
        detalles = [
            {"campo": ".".join(str(p) for p in e["loc"][1:]), "mensaje": e["msg"]}
            for e in error.errors()
        ]
        return respuesta_error(422, "SOLICITUD_INVALIDA", "La solicitud no es válida.", detalles)

    for clase, (estado, codigo) in _MAPA.items():

        async def _dominio(
            _: Request, error: Exception, estado: int = estado, codigo: str = codigo
        ) -> JSONResponse:
            return respuesta_error(estado, codigo, str(error))

        app.add_exception_handler(clase, _dominio)

    @app.exception_handler(ValueError)
    async def _valor(_: Request, error: ValueError) -> JSONResponse:
        return respuesta_error(422, "SOLICITUD_INVALIDA", str(error))

    @app.exception_handler(Exception)
    async def _inesperado(_: Request, error: Exception) -> JSONResponse:
        log.exception("Error no controlado", exc_info=error)
        return respuesta_error(500, "ERROR_INTERNO", "Ocurrió un error inesperado en el servidor.")
