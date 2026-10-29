"""Constructor del AST: formas doradas (Fig. 15), asociatividad y agrupaciones."""

from centinela.domain.ast import (
    Comparacion,
    Identificador,
    Literal,
    Nodo,
    OpAritmetico,
    OpLogico,
    Pertenencia,
    Programa,
    Regla,
    recorrer,
)
from centinela.domain.tipos import Accion, Posicion
from centinela.frontend.ast_builder import construir_ast
from centinela.frontend.lexer import analizar_lexico
from centinela.frontend.parser import analizar_sintaxis

REFERENCIA = (
    "REGLA 'Monto atipico extranjero' PRIORIDAD 1:\n"
    "SI MONTO_TX > PROMEDIO_30D * 3 Y PAIS_ORIGEN EN ['VE', 'NG'] ENTONCES BLOQUEAR\n"
)


def _ast(codigo: str) -> Programa:
    lexico = analizar_lexico(codigo)
    sintactico = analizar_sintaxis(lexico.flujo)
    assert lexico.diagnosticos == [] and sintactico.diagnosticos == []
    return construir_ast(sintactico.contexto)


def _condicion(codigo: str) -> Nodo:
    return _ast(codigo).reglas[0].condicion


def forma(nodo: Nodo) -> object:
    """Proyección del AST sin posiciones ni tipos, para comparar su estructura."""
    match nodo:
        case Identificador(nombre=nombre):
            return nombre
        case Literal(valor=valor):
            return valor
        case OpLogico(op=op, izq=izq, der=der) | Comparacion(op=op, izq=izq, der=der):
            return (op, forma(izq), forma(der))
        case OpAritmetico(op=op, izq=izq, der=der):
            return (op, forma(izq), forma(der))
        case Pertenencia(expr=expr, lista=lista):
            return ("EN", forma(expr), [forma(v) for v in lista.valores])
        case _:
            return (type(nodo).__name__, *[forma(h) for h in nodo.hijos()])


# ---------------------------------------------------------------- regla de referencia (Fig. 15)
def test_ast_de_la_regla_de_referencia_tiene_la_forma_de_la_figura_15() -> None:
    programa = _ast(REFERENCIA)
    assert len(programa.reglas) == 1
    regla = programa.reglas[0]
    assert (regla.nombre, regla.prioridad, regla.accion) == (
        "Monto atipico extranjero",
        1,
        Accion.BLOQUEAR,
    )
    assert forma(regla.condicion) == (
        "Y",
        (">", "MONTO_TX", ("*", "PROMEDIO_30D", 3)),
        ("EN", "PAIS_ORIGEN", ["VE", "NG"]),
    )


def test_posiciones_de_la_regla_de_referencia() -> None:
    regla = _ast(REFERENCIA).reglas[0]
    assert regla.pos == Posicion(2, 0)  # posición del SI
    y = regla.condicion
    assert isinstance(y, OpLogico)
    assert y.pos == Posicion(2, 3)  # empieza donde empieza su operando izquierdo
    comparacion, pertenencia = y.izq, y.der
    assert isinstance(comparacion, Comparacion)
    assert isinstance(pertenencia, Pertenencia)
    assert comparacion.izq.pos == Posicion(2, 3)
    assert pertenencia.pos == Posicion(2, 33)  # donde empieza PAIS_ORIGEN
    assert pertenencia.lista.pos == Posicion(2, 48)  # el '['


def test_el_ast_sale_sin_tipos_asignados() -> None:
    assert all(n.tipo is None for n in recorrer(_ast(REFERENCIA)))


# ---------------------------------------------------------------- asociatividad izquierda
def test_a_y_b_o_c_se_agrupa_como_a_y_b_o_c() -> None:
    cond = _condicion(
        "SI MONTO_TX > 1 Y HORA_TX < 2 O CANAL == 'WEB' ENTONCES REVISAR",
    )
    assert forma(cond) == (
        "O",
        ("Y", (">", "MONTO_TX", 1), ("<", "HORA_TX", 2)),
        ("==", "CANAL", "WEB"),
    )


def test_a_o_b_y_c_da_prioridad_a_y() -> None:
    cond = _condicion("SI MONTO_TX > 1 O HORA_TX < 2 Y CANAL == 'WEB' ENTONCES REVISAR")
    assert forma(cond) == (
        "O",
        (">", "MONTO_TX", 1),
        ("Y", ("<", "HORA_TX", 2), ("==", "CANAL", "WEB")),
    )


def test_cadenas_de_o_se_encadenan_a_la_izquierda() -> None:
    cond = _condicion("SI A > 1 O B > 2 O C > 3 O D > 4 ENTONCES REVISAR")
    assert forma(cond) == (
        "O",
        ("O", ("O", (">", "A", 1), (">", "B", 2)), (">", "C", 3)),
        (">", "D", 4),
    )


def test_1_menos_2_menos_3_se_agrupa_como_1_menos_2_menos_3() -> None:
    cond = _condicion("SI 1 - 2 - 3 > 0 ENTONCES REVISAR")
    assert forma(cond) == (">", ("-", ("-", 1, 2), 3), 0)


def test_multiplicacion_tiene_mas_precedencia_que_suma() -> None:
    cond = _condicion("SI 1 + 2 * 3 - 4 / 5 > 0 ENTONCES REVISAR")
    assert forma(cond) == (">", ("-", ("+", 1, ("*", 2, 3)), ("/", 4, 5)), 0)


# ---------------------------------------------------------------- agrupaciones
def test_los_parentesis_no_generan_nodo_pero_cambian_la_estructura() -> None:
    cond = _condicion("SI (1 + 2) * 3 > 0 ENTONCES REVISAR")
    assert forma(cond) == (">", ("*", ("+", 1, 2), 3), 0)
    assert not any(type(n).__name__ == "Agrupacion" for n in recorrer(cond))


def test_agrupacion_logica_y_negacion() -> None:
    cond = _condicion("SI NO (MONEDA == 'PEN') Y MONTO_TX > PROMEDIO_30D * 5 ENTONCES BLOQUEAR")
    assert forma(cond) == (
        "Y",
        ("Negacion", ("==", "MONEDA", "PEN")),
        (">", "MONTO_TX", ("*", "PROMEDIO_30D", 5)),
    )
    y = cond
    assert isinstance(y, OpLogico)
    assert y.izq.pos == Posicion(1, 3)  # la negación se ubica en el NO


def test_parentesis_cambian_la_asociatividad_logica() -> None:
    cond = _condicion("SI A > 1 Y (B > 2 O C > 3) ENTONCES REVISAR")
    assert forma(cond) == ("Y", (">", "A", 1), ("O", (">", "B", 2), (">", "C", 3)))


def test_doble_negacion() -> None:
    cond = _condicion("SI NO NO ES_TARJETA_NUEVA == VERDADERO ENTONCES REVISAR")
    assert forma(cond) == ("Negacion", ("Negacion", ("==", "ES_TARJETA_NUEVA", True)))


# ---------------------------------------------------------------- literales
def test_literales_tipados() -> None:
    cond = _condicion(
        "SI MONTO_TX > 250.50 Y CANAL == 'WEB' Y ES_TARJETA_NUEVA == FALSO ENTONCES REVISAR"
    )
    literales = [(n.valor, n.tipo_lexico) for n in recorrer(cond) if isinstance(n, Literal)]
    assert literales == [(250.5, "NUMERO"), ("WEB", "CADENA"), (False, "BOOLEANO")]
    assert isinstance(literales[0][0], float)


def test_enteros_son_int_y_cadena_vacia_es_valida() -> None:
    cond = _condicion("SI MONTO_TX > 5000 Y CANAL == '' ENTONCES REVISAR")
    assert [n.valor for n in recorrer(cond) if isinstance(n, Literal)] == [5000, ""]
    assert isinstance(next(n for n in recorrer(cond) if isinstance(n, Literal)).valor, int)


def test_cadena_pierde_las_comillas_y_conserva_el_contenido() -> None:
    cond = _condicion("SI PAIS_ORIGEN == 'ALTO_RIESGO' ENTONCES BLOQUEAR")
    assert forma(cond) == ("==", "PAIS_ORIGEN", "ALTO_RIESGO")


# ---------------------------------------------------------------- reglas y cabeceras
def test_regla_sin_cabecera_no_tiene_nombre_ni_prioridad() -> None:
    regla = _ast("SI MONTO_TX > 5000 ENTONCES BLOQUEAR").reglas[0]
    assert (regla.nombre, regla.prioridad) == (None, None)


def test_cabecera_sin_prioridad() -> None:
    regla = _ast("REGLA 'R1': SI MONTO_TX > 1 ENTONCES PERMITIR").reglas[0]
    assert (regla.nombre, regla.prioridad, regla.accion) == ("R1", None, Accion.PERMITIR)


def test_programa_con_varias_reglas() -> None:
    programa = _ast(
        "REGLA 'R1' PRIORIDAD 2:\nSI MONTO_TX > 1 ENTONCES BLOQUEAR\n"
        "# segunda\nREGLA 'R2' PRIORIDAD 1: SI HORA_TX < 6 ENTONCES REVISAR\n"
        "SI CANAL == 'QR' ENTONCES PERMITIR\n"
    )
    assert [(r.nombre, r.prioridad, r.accion.value) for r in programa.reglas] == [
        ("R1", 2, "BLOQUEAR"),
        ("R2", 1, "REVISAR"),
        (None, None, "PERMITIR"),
    ]
    assert [r.pos.linea for r in programa.reglas] == [2, 4, 5]
    assert all(isinstance(r, Regla) for r in programa.reglas)


def test_precio_cero_y_acciones() -> None:
    for accion in Accion:
        regla = _ast(f"SI MONTO_TX > 0 ENTONCES {accion.value}").reglas[0]
        assert regla.accion is accion
