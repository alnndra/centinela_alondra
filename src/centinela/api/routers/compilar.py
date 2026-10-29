"""POST /compilar y /compilar/archivo."""

from typing import Annotated

from fastapi import APIRouter, File, UploadFile

from centinela.api.archivos import leer_cnl
from centinela.api.deps import Reglas
from centinela.api.schemas import CompilarPeticion, ResultadoCompilacion
from centinela.backend import OBJETIVOS
from centinela.domain.resultado import CompilationResult
from centinela.pipeline.serializacion import a_dict

router = APIRouter(prefix="/compilar", tags=["Compilación"])


def _respuesta(resultado: CompilationResult, compilacion_id: int | None) -> ResultadoCompilacion:
    return ResultadoCompilacion.model_validate(
        {**a_dict(resultado), "compilacion_id": compilacion_id}
    )


@router.post("", summary="Compila una regla escrita en el DSL")
def compilar(peticion: CompilarPeticion, reglas: Reglas) -> ResultadoCompilacion:
    """Devuelve tokens, árbol, derivación, AST, diagnósticos y traducciones. Una regla con
    errores responde 200 con `exitosa: false` y sus diagnósticos."""
    return _respuesta(*reglas.compilar(peticion.codigo, peticion.objetivos))


@router.post("/archivo", summary="Compila un archivo .cnl (máximo 1 MB)")
async def compilar_archivo(
    archivo: Annotated[UploadFile, File(description="Archivo de reglas .cnl")], reglas: Reglas
) -> ResultadoCompilacion:
    codigo = await leer_cnl(archivo)
    origen = archivo.filename or "reglas.cnl"
    return _respuesta(*reglas.compilar(codigo, OBJETIVOS, origen=origen))
