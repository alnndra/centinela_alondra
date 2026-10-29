"""Análisis semántico: E01–E05, un caso por SEM, árbol anotado (Fig. 15), 0 falsos positivos."""

import re
from pathlib import Path

import pytest

from centinela.domain.ast import (
    Comparacion,
    Identificador,
    Lista,
    Literal,
    OpAritmetico,
    OpLogico,
    Pertenencia,
    Programa,
    recorrer,
)
from centinela.domain.catalogo import CampoCatalogo
from centinela.domain.diagnosticos import Diagnostico
from centinela.domain.tipos import Enumeracion, Severidad, TipoDato
from centinela.frontend.ast_builder import construir_ast
from centinela.frontend.lexer import analizar_lexico
from centinela.frontend.parser import analizar_sintaxis
from centinela.semantic.analyzer import analizar
from centinela.semantic.symbol_table import TablaSimbolos

CORPUS = Path(__file__).resolve().parents[1] / "corpus"

REFERENCIA = (
    "REGLA 'Monto atipico extranjero' PRIORIDAD 1:\n"
    "SI MONTO_TX > PROMEDIO_30D * 3 Y PAIS_ORIGEN EN ['VE', 'NG'] ENTONCES BLOQUEAR\n"
)


def _programa(codigo: str) -> Programa:
    lexico = analizar_lexico(codigo)
    sintactico = analizar_sintaxis(lexico.flujo)
    assert lexico.diagnosticos == [] and sintactico.diagnosticos == [], codigo
    return construir_ast(sintactico.contexto)


def _diagnosticos(codigo: str) -> list[Diagnostico]:
    return analizar(_programa(codigo)).diagnosticos


def _codigos(codigo: str) -> list[str]:
    return [d.codigo for d in _diagnosticos(codigo)]


def _regla(condicion: str, accion: str = "REVISAR") -> str:
    return f"SI {condicion} ENTONCES {accion}"


# ---------------------------------------------------------------- Anexo A: E01–E05
@pytest.mark.parametrize(
    ("codigo", "esperado", "posicion"),
    [
        ("SI MONTO_TOTAL > 100 ENTONCES REVISAR", "SEM001", (1, 3)),
        ("SI PAIS_ORIGEN == 5000 ENTONCES BLOQUEAR", "SEM002", (1, 3)),
        ("SI CANAL > 'WEB' ENTONCES REVISAR", "SEM003", (1, 3)),
        ("SI CANAL EN ['WEB', 3] ENTONCES REVISAR", "SEM005", (1, 20)),
        ("SI HORA_TX > 25 ENTONCES BLOQUEAR", "SEM007", (1, 13)),
    ],
    ids=["E01", "E02", "E03", "E04", "E05"],
)
def test_errores_del_anexo_a(codigo: str, esperado: str, posicion: tuple[int, int]) -> None:
    diagnosticos = _diagnosticos(codigo)
    assert [(d.codigo, d.linea, d.columna) for d in diagnosticos] == [(esperado, *posicion)]
    assert diagnosticos[0].severidad is Severidad.ERROR


def test_mensaje_de_e02_igual_al_del_tf() -> None:
    d = _diagnosticos("SI PAIS_ORIGEN == 5000 ENTONCES BLOQUEAR")[0]
    assert d.formato().startswith(
        "Línea 1, columna 3: PAIS_ORIGEN es un texto y no puede compararse con el número 5000."
    )


# ---------------------------------------------------------------- un caso por cada SEM
def test_sem004_aritmetica_sobre_texto() -> None:
    d = _diagnosticos(_regla("PAIS_ORIGEN * 2 > 1"))
    assert [(x.codigo, x.columna) for x in d] == [("SEM004", 3)]
    assert "PAIS_ORIGEN" in d[0].mensaje


def test_sem004_en_operando_derecho() -> None:
    assert _codigos(_regla("MONTO_TX + CANAL > 1")) == ["SEM004"]


def test_sem006_division_entre_cero_literal() -> None:
    d = _diagnosticos(_regla("MONTO_TX / 0 > 1"))
    assert [(x.codigo, x.columna) for x in d] == [("SEM006", 14)]
    assert _codigos(_regla("MONTO_TX / 0.0 > 1")) == ["SEM006"]
    assert _codigos(_regla("MONTO_TX / 2 > 1")) == []
    assert _codigos(_regla("MONTO_TX / PROMEDIO_30D > 1")) == []


def test_sem007_en_listas_y_con_el_literal_a_la_izquierda() -> None:
    assert _codigos(_regla("CANAL == 'FAX'")) == ["SEM007"]
    assert _codigos(_regla("CANAL EN ['WEB', 'FAX']")) == ["SEM007"]
    assert _codigos(_regla("25 < HORA_TX")) == ["SEM007"]
    assert _codigos(_regla("MONEDA != 'EUR'")) == ["SEM007"]


def test_sem007_mensaje_incluye_el_dominio() -> None:
    d = _diagnosticos(_regla("HORA_TX > 25"))[0]
    assert d.mensaje == "el valor 25 está fuera del dominio de HORA_TX (entre 0 y 23)."


def test_sem008_nombre_de_regla_duplicado() -> None:
    d = _diagnosticos(
        "REGLA 'R1': SI MONTO_TX > 1 ENTONCES BLOQUEAR\n"
        "REGLA 'R1': SI MONTO_TX > 2 ENTONCES REVISAR"
    )
    assert [(x.codigo, x.linea) for x in d] == [("SEM008", 2)]
    assert d[0].severidad is Severidad.ERROR


def test_sem009_condicion_contradictoria_es_advertencia() -> None:
    d = _diagnosticos(_regla("MONTO_TX > 100 Y MONTO_TX < 50"))
    assert [(x.codigo, x.severidad) for x in d] == [("SEM009", Severidad.ADVERTENCIA)]
    assert d[0].mensaje == "la condición sobre MONTO_TX nunca se cumple."


@pytest.mark.parametrize(
    "condicion",
    [
        "MONTO_TX > 100 Y MONTO_TX < 100",
        "MONTO_TX >= 100 Y MONTO_TX < 100",
        "MONTO_TX == 5 Y MONTO_TX > 10",
        "MONTO_TX == 5 Y MONTO_TX == 6",
        "MONTO_TX == 5 Y MONTO_TX != 5",
        "CANAL == 'WEB' Y CANAL == 'APP'",
        "100 < MONTO_TX Y 50 > MONTO_TX",
        "HORA_TX > 5 Y INTENTOS_1H > 1 Y HORA_TX < 2",
        "MONTO_TX > 1 O (HORA_TX > 9 Y HORA_TX < 3)",
    ],
)
def test_sem009_detecta_contradicciones(condicion: str) -> None:
    assert _codigos(_regla(condicion)) == ["SEM009"]


@pytest.mark.parametrize(
    "condicion",
    [
        "MONTO_TX > 50 Y MONTO_TX < 100",
        "MONTO_TX >= 100 Y MONTO_TX <= 100",
        "MONTO_TX > 100 O MONTO_TX < 50",
        "MONTO_TX > 100 Y HORA_TX < 20",
        "CANAL == 'WEB' Y MONEDA == 'PEN'",
        "CANAL == 'WEB' Y CANAL != 'APP'",
        "NO (MONTO_TX > 100 Y MONTO_TX < 50)",
        "MONTO_TX > PROMEDIO_30D Y MONTO_TX < PROMEDIO_30D",
    ],
)
def test_sem009_no_marca_condiciones_posibles(condicion: str) -> None:
    assert _codigos(_regla(condicion)) == []


def test_sem009_una_advertencia_por_campo_y_conjuncion() -> None:
    cond = "MONTO_TX > 9 Y MONTO_TX < 1 Y HORA_TX > 9 Y HORA_TX < 1"
    assert _codigos(_regla(cond)) == ["SEM009", "SEM009"]


def test_sem010_misma_prioridad_acciones_distintas() -> None:
    d = _diagnosticos(
        "REGLA 'A' PRIORIDAD 1: SI MONTO_TX > 1 ENTONCES BLOQUEAR\n"
        "REGLA 'B' PRIORIDAD 1: SI MONTO_TX > 2 ENTONCES PERMITIR"
    )
    assert [(x.codigo, x.severidad, x.linea) for x in d] == [("SEM010", Severidad.ADVERTENCIA, 2)]
    assert "'A' y 'B'" in d[0].mensaje


def test_sem010_no_marca_misma_accion_ni_prioridades_distintas() -> None:
    mismas = (
        "REGLA 'A' PRIORIDAD 1: SI MONTO_TX > 1 ENTONCES BLOQUEAR\n"
        "REGLA 'B' PRIORIDAD 1: SI MONTO_TX > 2 ENTONCES BLOQUEAR"
    )
    distintas = (
        "REGLA 'A' PRIORIDAD 1: SI MONTO_TX > 1 ENTONCES BLOQUEAR\n"
        "REGLA 'B' PRIORIDAD 2: SI MONTO_TX > 2 ENTONCES PERMITIR"
    )
    sin_prioridad = "SI MONTO_TX > 1 ENTONCES BLOQUEAR\nSI MONTO_TX > 2 ENTONCES PERMITIR"
    assert _codigos(mismas) == _codigos(distintas) == _codigos(sin_prioridad) == []


# ---------------------------------------------------------------- sin errores en cascada
def test_un_identificador_inexistente_no_provoca_otros_errores() -> None:
    assert _codigos(_regla("MONTO_TOTAL == 'x' Y MONTO_TOTAL > 5")) == ["SEM001", "SEM001"]
    assert _codigos(_regla("MONTO_TOTAL EN ['A', 3]")) == ["SEM001"]
    assert _codigos(_regla("MONTO_TOTAL * 2 > 5")) == ["SEM001"]


def test_un_error_aritmetico_no_provoca_sem002() -> None:
    assert _codigos(_regla("PAIS_ORIGEN * 2 > 1")) == ["SEM004"]


def test_sem002_gana_a_sem003_en_la_misma_comparacion() -> None:
    assert _codigos(_regla("CANAL > 5")) == ["SEM002"]


def test_sem003_con_booleanos_y_con_operando_izquierdo_literal() -> None:
    assert _codigos(_regla("ES_TARJETA_NUEVA > FALSO")) == ["SEM003"]
    assert _codigos(_regla("'WEB' < CANAL")) == ["SEM003"]


def test_varios_errores_se_informan_ordenados_por_posicion() -> None:
    d = _diagnosticos(_regla("HORA_TX > 25 Y MONTO_TOTAL > 1 Y CANAL == 5"))
    assert [(x.codigo, x.columna) for x in d] == [("SEM007", 13), ("SEM001", 18), ("SEM002", 36)]


# ---------------------------------------------------------------- árbol semántico (Fig. 15)
def test_regla_de_referencia_sin_diagnosticos_y_con_los_tipos_de_la_figura_15() -> None:
    programa = _programa(REFERENCIA)
    resultado = analizar(programa)
    assert resultado.diagnosticos == []

    y = programa.reglas[0].condicion
    assert isinstance(y, OpLogico)
    mayor, en = y.izq, y.der
    assert isinstance(mayor, Comparacion)
    assert isinstance(en, Pertenencia)
    producto = mayor.der
    assert isinstance(producto, OpAritmetico)
    assert isinstance(mayor.izq, Identificador)
    assert isinstance(producto.izq, Identificador)
    assert isinstance(producto.der, Literal)
    assert isinstance(en.expr, Identificador)

    esperados = [
        (y, TipoDato.BOOLEANO),
        (mayor, TipoDato.BOOLEANO),
        (mayor.izq, TipoDato.NUMERICO),
        (producto, TipoDato.NUMERICO),
        (producto.izq, TipoDato.NUMERICO),
        (producto.der, TipoDato.NUMERICO),
        (en, TipoDato.BOOLEANO),
        (en.expr, TipoDato.CADENA),
        *[(v, TipoDato.CADENA) for v in en.lista.valores],
    ]
    assert [(n, n.tipo) for n, _ in esperados] == esperados
    assert en.lista.tipo_esperado is TipoDato.CADENA  # atributo heredado ↓


def test_todo_nodo_de_expresion_queda_tipado_cuando_no_hay_errores() -> None:
    programa = _programa(REFERENCIA)
    analizar(programa)
    sin_tipo = [n for n in recorrer(programa) if n.tipo is None and not isinstance(n, Lista)]
    assert sin_tipo == [programa, programa.reglas[0]]  # solo Programa y Regla no tienen tipo


def test_simbolos_usados_de_la_regla_de_referencia() -> None:
    resultado = analizar(_programa(REFERENCIA))
    assert [s.identificador for s in resultado.simbolos_usados] == [
        "MONTO_TX",
        "PROMEDIO_30D",
        "PAIS_ORIGEN",
    ]


# ---------------------------------------------------------------- tabla de símbolos
def test_tabla_de_simbolos_con_catalogo_propio() -> None:
    tabla = TablaSimbolos(
        [CampoCatalogo("MARCA", TipoDato.CADENA, "marca", Enumeracion(("VISA",)), "Marca")]
    )
    assert [c.identificador for c in tabla.todos()] == ["MARCA"]
    assert tabla.buscar("MONTO_TX") is None
    programa = _programa(_regla("MARCA == 'MC'"))
    assert [d.codigo for d in analizar(programa, tabla).diagnosticos] == ["SEM007"]


def test_tabla_de_simbolos_por_defecto_tiene_los_diez_campos() -> None:
    assert len(TablaSimbolos().todos()) == 10


# ---------------------------------------------------------------- corpus
def _espera(archivo: Path) -> str:
    coincidencia = re.match(r"# ESPERA: (\w+)", archivo.read_text(encoding="utf-8"))
    assert coincidencia, f"{archivo.name} no declara # ESPERA"
    return coincidencia.group(1)


@pytest.mark.parametrize(
    "archivo", sorted((CORPUS / "validas").glob("*.cnl")), ids=lambda p: p.stem
)
def test_corpus_valido_sin_falsos_positivos(archivo: Path) -> None:
    assert _diagnosticos(archivo.read_text(encoding="utf-8")) == []


@pytest.mark.parametrize(
    "archivo", sorted((CORPUS / "invalidas" / "semanticas").glob("*.cnl")), ids=lambda p: p.stem
)
def test_corpus_semantico_da_el_codigo_esperado(archivo: Path) -> None:
    assert _codigos(archivo.read_text(encoding="utf-8")) == [_espera(archivo)]


@pytest.mark.parametrize(
    "codigo",
    [
        REFERENCIA,
        "SI MONTO_TX > 5000 Y PAIS_ORIGEN == 'ALTO_RIESGO' ENTONCES BLOQUEAR",
        "SI MONTO_TX > PROMEDIO_30D * 3 ENTONCES REVISAR",
    ],
    ids=["referencia", "v1", "derivacion"],
)
def test_ejemplos_del_tf_sin_falsos_positivos(codigo: str) -> None:
    assert _diagnosticos(codigo) == []
