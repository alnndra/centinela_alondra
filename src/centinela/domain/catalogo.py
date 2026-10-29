"""Catálogo de campos de la transacción = tabla de símbolos (§5.1)."""

from dataclasses import dataclass

from centinela.domain.tipos import Abierto, Dominio, Enumeracion, RangoNumerico, TipoDato


@dataclass(frozen=True)
class CampoCatalogo:
    identificador: str
    tipo: TipoDato
    columna_sql: str
    dominio: Dominio
    descripcion: str


_N, _C, _B = TipoDato.NUMERICO, TipoDato.CADENA, TipoDato.BOOLEANO

CATALOGO: tuple[CampoCatalogo, ...] = (
    CampoCatalogo("MONTO_TX", _N, "monto_tx", RangoNumerico(min=0), "Monto de la transacción (S/)"),
    CampoCatalogo(
        "PROMEDIO_30D",
        _N,
        "promedio_30d",
        RangoNumerico(min=0),
        "Monto promedio del cliente en 30 días",
    ),
    CampoCatalogo("MONEDA", _C, "moneda", Enumeracion(("PEN", "USD")), "Moneda de la transacción"),
    CampoCatalogo("PAIS_ORIGEN", _C, "pais_origen", Abierto(), "País o categoría de origen"),
    CampoCatalogo("CANAL", _C, "canal", Enumeracion(("WEB", "APP", "POS", "QR")), "Canal de pago"),
    CampoCatalogo("HORA_TX", _N, "hora_tx", RangoNumerico(0, 23), "Hora de la transacción"),
    CampoCatalogo(
        "INTENTOS_1H", _N, "intentos_1h", RangoNumerico(min=0), "Intentos de pago en la última hora"
    ),
    CampoCatalogo(
        "SCORE_DISPOSITIVO",
        _N,
        "score_dispositivo",
        RangoNumerico(0, 100),
        "Confianza del dispositivo",
    ),
    CampoCatalogo(
        "ES_TARJETA_NUEVA",
        _B,
        "es_tarjeta_nueva",
        Enumeracion((True, False)),
        "Tarjeta registrada hace menos de 7 días",
    ),
    CampoCatalogo(
        "ES_INTERNACIONAL",
        _B,
        "es_internacional",
        Enumeracion((True, False)),
        "Tarjeta emitida fuera del Perú",
    ),
)

CAMPOS: dict[str, CampoCatalogo] = {campo.identificador: campo for campo in CATALOGO}


def buscar(identificador: str) -> CampoCatalogo | None:
    return CAMPOS.get(identificador)
