"""Reporte PDF de una compilación (§13)."""

from fastapi import APIRouter
from fastapi.responses import Response

from centinela.api.deps import Reportes

router = APIRouter(prefix="/reportes", tags=["Reportes"])


@router.get(
    "/compilacion/{compilacion_id}.pdf",
    summary="Descarga el reporte PDF de una compilación",
    response_class=Response,
    responses={200: {"content": {"application/pdf": {}}}},
)
def pdf_compilacion(compilacion_id: int, reportes: Reportes) -> Response:
    """Portada, código, tokens, gramática y derivación, árboles, tabla de símbolos,
    diagnósticos, traducción T-SQL/Python y tiempos por fase."""
    pdf = reportes.pdf_compilacion(compilacion_id)
    nombre = f"centinela_compilacion_{compilacion_id}.pdf"
    return Response(
        pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{nombre}"'},
    )
