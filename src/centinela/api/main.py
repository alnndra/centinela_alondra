"""Aplicación FastAPI de CENTINELA (prefijo /api/v1)."""

from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware

from centinela import __version__
from centinela.api.errores import registrar_manejadores, respuesta_error
from centinela.api.routers import (
    arboles,
    automatas,
    compilaciones,
    compilar,
    dashboard,
    gramatica,
    reglas,
    reportes,
    simulaciones,
)
from centinela.config import obtener_configuracion

PREFIJO = "/api/v1"
_HOLGURA_MULTIPART = 64 * 1024  # cabeceras del formulario alrededor de un archivo de 1 MB

DESCRIPCION = """
Compilador (transpilador) del DSL antifraude: analiza una regla en las fases léxica, sintáctica
y semántica y la traduce a T-SQL, Python y JSON. Todos los errores tienen la forma
`{"error": {"codigo", "mensaje", "detalles"}}`.
"""


def _limite(request: Request, maximo: int) -> int:
    """Un formulario multipart lleva cabeceras alrededor del archivo; un JSON no."""
    es_multipart = request.headers.get("content-type", "").startswith("multipart/")
    return maximo + _HOLGURA_MULTIPART if es_multipart else maximo


def crear_app() -> FastAPI:
    config = obtener_configuracion()
    app = FastAPI(
        title="CENTINELA API",
        version=__version__,
        description=DESCRIPCION,
        docs_url="/docs",
        openapi_url="/openapi.json",
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=config.api_cors_origins,
        allow_origin_regex=config.api_cors_origin_regex or None,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    maximo = config.max_tamano_archivo_bytes

    @app.middleware("http")
    async def _limitar_tamano(
        request: Request, siguiente: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        longitud = request.headers.get("content-length")
        if longitud is not None and longitud.isdigit() and int(longitud) > _limite(request, maximo):
            return respuesta_error(
                413, "DEMASIADO_GRANDE", "La solicitud supera el máximo de 1 MB."
            )
        return await siguiente(request)

    registrar_manejadores(app)
    routers = [compilar, compilaciones, reglas, automatas, gramatica, arboles, simulaciones]
    routers += [dashboard, reportes]
    for modulo in routers:
        app.include_router(modulo.router, prefix=PREFIJO)

    @app.get(f"{PREFIJO}/salud", tags=["Sistema"], summary="Comprueba que la API responde")
    def salud() -> dict[str, str]:
        return {"estado": "ok", "version": __version__}

    return app


app = crear_app()
