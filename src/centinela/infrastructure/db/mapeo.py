"""Conversión entre el dominio y las columnas de texto de la BD (dominio de un campo en JSON)."""

import json

from centinela.domain.catalogo import CampoCatalogo
from centinela.domain.tipos import Abierto, Dominio, Enumeracion, RangoNumerico, TipoDato
from centinela.infrastructure.db.models import CampoCatalogoModelo


def dominio_a_json(dominio: Dominio) -> str:
    if isinstance(dominio, RangoNumerico):
        return json.dumps({"tipo": "rango", "min": dominio.min, "max": dominio.max})
    if isinstance(dominio, Enumeracion):
        return json.dumps({"tipo": "enumeracion", "valores": list(dominio.valores)})
    return json.dumps({"tipo": "abierto"})


def dominio_desde_json(texto: str) -> Dominio:
    datos = json.loads(texto)
    if datos["tipo"] == "rango":
        return RangoNumerico(datos["min"], datos["max"])
    if datos["tipo"] == "enumeracion":
        return Enumeracion(tuple(datos["valores"]))
    return Abierto()


def campo_a_fila(campo: CampoCatalogo) -> dict[str, str]:
    return {
        "identificador": campo.identificador,
        "tipo": campo.tipo.value,
        "columna_sql": campo.columna_sql,
        "dominio": dominio_a_json(campo.dominio),
        "descripcion": campo.descripcion,
    }


def campo_desde_modelo(fila: CampoCatalogoModelo) -> CampoCatalogo:
    return CampoCatalogo(
        fila.identificador,
        TipoDato(fila.tipo),
        fila.columna_sql,
        dominio_desde_json(fila.dominio),
        fila.descripcion,
    )
