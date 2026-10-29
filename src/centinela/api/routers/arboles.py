"""Árbol sintáctico y semántico de una compilación registrada, en SVG."""

from typing import Literal

from fastapi import APIRouter, HTTPException
from fastapi.responses import Response

from centinela.api.deps import Reglas
from centinela.infrastructure.visualization import svg_arbol_semantico, svg_arbol_sintactico

router = APIRouter(prefix="/arboles", tags=["Proceso interno"])


@router.get(
    "/{compilacion_id}/{tipo}.svg",
    summary="Árbol sintáctico o semántico (AST anotado) en SVG",
    response_class=Response,
    responses={200: {"content": {"image/svg+xml": {}}}},
)
def arbol(
    compilacion_id: int, tipo: Literal["sintactico", "semantico"], reglas: Reglas
) -> Response:
    resultado = reglas.recompilar(compilacion_id)
    if tipo == "sintactico":
        if resultado.arbol_sintactico is None:
            raise HTTPException(409, "La regla tiene errores léxicos o sintácticos: no hay árbol.")
        svg = svg_arbol_sintactico(resultado.arbol_sintactico)
    else:
        if resultado.ast is None:
            raise HTTPException(409, "La regla no llegó al análisis semántico: no hay árbol.")
        svg = svg_arbol_semantico(resultado.ast)
    return Response(svg, media_type="image/svg+xml")
