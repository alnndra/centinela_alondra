"""Prueba de humo de la gramática ANTLR generada (Paso 04)."""

import pytest
from antlr4 import CommonTokenStream, InputStream
from antlr4.error.ErrorListener import ErrorListener

from centinela.frontend.generated.AntifraudeLexer import AntifraudeLexer
from centinela.frontend.generated.AntifraudeParser import AntifraudeParser

REFERENCIA = (
    "REGLA 'Monto atipico extranjero' PRIORIDAD 1:\n"
    "SI MONTO_TX > PROMEDIO_30D * 3 Y PAIS_ORIGEN EN ['VE', 'NG'] ENTONCES BLOQUEAR\n"
)
DERIVACION = "SI MONTO_TX > PROMEDIO_30D * 3 ENTONCES REVISAR"
V1 = "SI MONTO_TX > 5000 Y PAIS_ORIGEN == 'ALTO_RIESGO' ENTONCES BLOQUEAR"


class _ContadorErrores(ErrorListener):  # type: ignore[misc]
    def __init__(self) -> None:
        self.errores = 0

    def syntaxError(self, recognizer, simbolo, line, column, msg, e) -> None:  # type: ignore[no-untyped-def]  # noqa: N802
        self.errores += 1


def _contar_errores(codigo: str) -> int:
    contador = _ContadorErrores()
    lexer = AntifraudeLexer(InputStream(codigo))
    lexer.removeErrorListeners()
    parser = AntifraudeParser(CommonTokenStream(lexer))
    parser.removeErrorListeners()
    parser.addErrorListener(contador)
    parser.programa()
    return contador.errores


# Anexo A del TF: reglas válidas (V) y sintácticas inválidas (S)
VALIDAS = {
    "V01": V1,
    "V02": "SI INTENTOS_1H >= 5 O SCORE_DISPOSITIVO < 30 ENTONCES REVISAR",
    "V03": (
        "SI CANAL EN ['WEB', 'APP'] Y ES_TARJETA_NUEVA == VERDADERO Y MONTO_TX > 1500 "
        "ENTONCES REVISAR"
    ),
    "V04": "SI NO (MONEDA == 'PEN') Y MONTO_TX > PROMEDIO_30D * 5 ENTONCES BLOQUEAR",
}
SINTACTICAS = {
    "S01": "MONTO_TX > 5000 ENTONCES BLOQUEAR",
    "S02": "SI MONTO_TX > 5000 ENTONCES",
    "S03": "SI (MONTO_TX > 5000 ENTONCES BLOQUEAR",
}


@pytest.mark.parametrize(
    "codigo",
    [REFERENCIA, DERIVACION, *VALIDAS.values()],
    ids=["9.1", "9.2", *VALIDAS],
)
def test_reglas_validas_parsean(codigo: str) -> None:
    assert _contar_errores(codigo) == 0


@pytest.mark.parametrize("codigo", SINTACTICAS.values(), ids=SINTACTICAS.keys())
def test_reglas_sintacticas_invalidas_dan_error(codigo: str) -> None:
    assert _contar_errores(codigo) >= 1
