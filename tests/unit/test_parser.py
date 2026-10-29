"""Analizador sintáctico: árbol, SIN001/SIN002/SIN003 y convivencia con LEX."""

import pytest

from centinela.domain.diagnosticos import Diagnostico
from centinela.domain.resultado import NodoArbol
from centinela.frontend.lexer import analizar_lexico
from centinela.frontend.parser import ResultadoSintactico, analizar_sintaxis

REFERENCIA = (
    "REGLA 'Monto atipico extranjero' PRIORIDAD 1:\n"
    "SI MONTO_TX > PROMEDIO_30D * 3 Y PAIS_ORIGEN EN ['VE', 'NG'] ENTONCES BLOQUEAR\n"
)
DERIVACION = "SI MONTO_TX > PROMEDIO_30D * 3 ENTONCES REVISAR"


def _sintaxis(codigo: str) -> ResultadoSintactico:
    return analizar_sintaxis(analizar_lexico(codigo).flujo)


def _posiciones(diagnosticos: list[Diagnostico]) -> list[tuple[str, int, int]]:
    return [(d.codigo, d.linea, d.columna) for d in diagnosticos]


def _nombres(nodo: NodoArbol) -> list[str]:
    return [h.nombre for h in nodo.hijos]


# ---------------------------------------------------------------- árbol
def test_arbol_sintactico_de_la_derivacion_del_tf() -> None:
    resultado = _sintaxis(DERIVACION)
    assert resultado.diagnosticos == []
    raiz = resultado.arbol
    assert raiz is not None
    assert raiz.nombre == "PROGRAMA"
    assert _nombres(raiz) == ["REGLA"]  # sin nodo EOF: PROGRAMA ⇒ REGLA
    regla = raiz.hijos[0]
    assert _nombres(regla) == ["SI", "CONDICION", "ENTONCES", "ACCION"]
    assert regla.hijos[0].lexema == "SI"


def test_arbol_baja_por_la_cadena_de_no_terminales_de_la_figura_14() -> None:
    nodo = _sintaxis(DERIVACION).arbol
    assert nodo is not None
    camino = []
    nodo = nodo.hijos[0].hijos[1]  # CONDICION
    while nodo.nombre != "EXPR_ARIT":
        camino.append(nodo.nombre)
        nodo = nodo.hijos[0]
    assert camino == ["CONDICION", "TERMINO_LOGICO", "FACTOR_LOGICO", "COMPARACION"]
    assert _nombres(nodo) == ["TERMINO"]
    assert _nombres(nodo.hijos[0]) == ["FACTOR"]


def test_los_nombres_de_los_no_terminales_pertenecen_a_v() -> None:
    v = {
        "PROGRAMA", "REGLA", "CABECERA", "CONDICION", "TERMINO_LOGICO", "FACTOR_LOGICO",
        "COMPARACION", "LISTA", "EXPR_ARIT", "TERMINO", "FACTOR", "VALOR", "ACCION",
    }  # fmt: skip

    def internos(n: NodoArbol) -> set[str]:
        return set() if n.lexema is not None else {n.nombre}.union(*map(internos, n.hijos))

    raiz = _sintaxis(REFERENCIA).arbol
    assert raiz is not None
    assert internos(raiz) <= v
    assert {"CABECERA", "LISTA", "VALOR"} <= internos(raiz)


def test_regla_de_referencia_sin_errores() -> None:
    resultado = _sintaxis(REFERENCIA)
    assert resultado.diagnosticos == []
    assert resultado.arbol is not None


# ---------------------------------------------------------------- errores sintácticos
def test_s01_no_empieza_con_si_es_sin001() -> None:
    d = _sintaxis("MONTO_TX > 5000 ENTONCES BLOQUEAR").diagnosticos
    assert _posiciones(d) == [("SIN001", 1, 0)]
    assert d[0].mensaje == "la regla debe comenzar con SI o con REGLA 'nombre':."


def test_s02_falta_la_accion_es_sin002() -> None:
    d = _sintaxis("SI MONTO_TX > 5000 ENTONCES").diagnosticos
    assert _posiciones(d) == [("SIN002", 1, 27)]
    assert d[0].mensaje == "la regla debe terminar con BLOQUEAR, PERMITIR o REVISAR."


def test_s03_parentesis_sin_cerrar_es_sin003() -> None:
    d = _sintaxis("SI (MONTO_TX > 5000 ENTONCES BLOQUEAR").diagnosticos
    assert _posiciones(d) == [("SIN003", 1, 20)]
    assert d[0].mensaje == "falta cerrar el paréntesis abierto en la columna 3."


def test_corchete_sin_cerrar_es_sin003() -> None:
    d = _sintaxis("SI CANAL EN ['WEB', 'APP' ENTONCES BLOQUEAR").diagnosticos
    assert _posiciones(d) == [("SIN003", 1, 26)]
    assert d[0].mensaje == "falta cerrar el corchete abierto en la columna 12."


def test_sin003_apunta_a_la_apertura_pendiente_mas_interna() -> None:
    d = _sintaxis("SI (A > 1 Y (B > 2) ENTONCES BLOQUEAR").diagnosticos
    assert [x.codigo for x in d] == ["SIN003"]
    assert "columna 3" in d[0].mensaje


def test_accion_incorrecta_tambien_es_sin002() -> None:
    assert _posiciones(_sintaxis("SI MONTO_TX > 5 ENTONCES 7").diagnosticos) == [("SIN002", 1, 25)]


def test_sin001_generico_explica_que_se_esperaba() -> None:
    d = _sintaxis("SI MONTO_TX > ENTONCES BLOQUEAR").diagnosticos
    assert _posiciones(d) == [("SIN001", 1, 14)]
    assert d[0].mensaje == "no se esperaba 'ENTONCES' en este punto."
    assert d[0].sugerencia is not None
    assert d[0].sugerencia == (
        "Se esperaba un campo, un número, un texto entre comillas, "
        "un valor lógico (VERDADERO o FALSO) o '('."
    )


def test_sin001_en_la_cabecera() -> None:
    d = _sintaxis("REGLA 'x' SI MONTO_TX > 5 ENTONCES BLOQUEAR").diagnosticos
    assert _posiciones(d) == [("SIN001", 1, 10)]
    assert d[0].sugerencia == "Se esperaba PRIORIDAD o ':'."


def test_texto_vacio_pide_una_regla() -> None:
    d = _sintaxis("").diagnosticos
    assert _posiciones(d) == [("SIN001", 1, 0)]
    assert d[0].mensaje.startswith("la regla debe comenzar con SI")


def test_un_error_en_la_segunda_regla_se_ubica_en_su_linea() -> None:
    d = _sintaxis("SI A > 1 ENTONCES BLOQUEAR\nSI B > 2 ENTONCES").diagnosticos
    assert _posiciones(d) == [("SIN002", 2, 17)]


def test_informa_varios_errores_sintacticos_en_una_compilacion() -> None:
    d = _sintaxis("SI A > 1 ENTONCES 5\nSI (B > 2 ENTONCES BLOQUEAR").diagnosticos
    assert [x.codigo for x in d] == ["SIN002", "SIN003"]


def test_el_mensaje_crudo_de_antlr_queda_en_detalle_tecnico() -> None:
    d = _sintaxis("SI (A > 1 ENTONCES BLOQUEAR").diagnosticos[0]
    assert d.detalle_tecnico is not None
    assert "missing" in d.detalle_tecnico
    assert "missing" not in d.formato()


def test_con_errores_no_hay_arbol() -> None:
    assert _sintaxis("SI MONTO_TX > 5000 ENTONCES").arbol is None


# ---------------------------------------------------------------- léxico + sintáctico
@pytest.mark.parametrize(
    "codigo",
    ["SI MONTO_TX > 50$0 ENTONCES BLOQUEAR", "SI PAIS_ORIGEN == 'PE ENTONCES PERMITIR"],
    ids=["L01", "L02"],
)
def test_un_error_lexico_no_se_duplica_como_sintactico(codigo: str) -> None:
    lexico = analizar_lexico(codigo)
    sintactico = analizar_sintaxis(lexico.flujo)
    assert len(lexico.diagnosticos) == 1
    assert sintactico.diagnosticos == []
    assert sintactico.arbol is None  # hubo error: no se ofrece un árbol engañoso


def test_descripcion_de_lo_esperado() -> None:
    from centinela.frontend.error_listener import describir_esperados
    from centinela.frontend.generated.AntifraudeParser import AntifraudeParser as P

    assert describir_esperados(frozenset()) == "otro símbolo"
    assert describir_esperados(frozenset({P.ENTONCES})) == "ENTONCES"
    assert describir_esperados(frozenset({P.COR_DER, P.COMA})) == "']' o ','"
    muchos = frozenset({P.IDENTIFICADOR, P.NUMERO, P.CADENA, P.BOOLEANO, P.PAR_IZQ, P.SI, P.EN})
    assert describir_esperados(muchos) == (
        "un campo, un número, un texto entre comillas, un valor lógico (VERDADERO o FALSO), "
        "'(', EN u otro símbolo válido"
    )
