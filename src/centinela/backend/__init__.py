"""Traductores del AST anotado: T-SQL, Python y JSON (§7)."""

from centinela.backend.base import Traductor
from centinela.backend.json_gen import TraductorJson
from centinela.backend.python_gen import TraductorPython
from centinela.backend.sql_server import TraductorSql

TRADUCTORES: dict[str, Traductor] = {
    t.nombre: t for t in (TraductorSql(), TraductorPython(), TraductorJson())
}
OBJETIVOS = tuple(TRADUCTORES)


def traductor_para(objetivo: str) -> Traductor:
    try:
        return TRADUCTORES[objetivo]
    except KeyError:
        raise ValueError(
            f"Objetivo de traducción desconocido: '{objetivo}'. Use: {', '.join(OBJETIVOS)}"
        ) from None


__all__ = ["OBJETIVOS", "TRADUCTORES", "Traductor", "traductor_para"]
