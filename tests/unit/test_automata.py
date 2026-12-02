"""Autómatas del dominio: subconjuntos, tablas δ del TF y simulación (§3.3)."""

import pytest

from centinela.domain.automata import (
    AUTOMATAS,
    AUTOMATAS_DE_TOKENS,
    EPSILON,
    Automata,
    DefinicionAutomata,
    Transicion,
    a_afd,
    construir_subconjuntos,
    obtener,
)
from centinela.domain.categorias import CATEGORIAS, CategoriaLexica

N = None  # celda no definida (—)

# Tablas δ del TF: estado -> destinos por columna
TABLAS_TF = {
    "identificador": (
        ("letra", "digito", "otro"),
        {"q0": ("q1", "qe", "qe"), "q1": ("q1", "q1", N), "qe": (N, N, N)},
    ),
    "solo_numeros": (
        ("digito", "otro"),
        {"q0": ("q1", "qe"), "q1": ("q1", N), "qe": (N, N)},
    ),
    "numero": (
        ("digito", "punto", "otro"),
        {
            "q0": ("q1", "qe", "qe"),
            "q1": ("q1", "q2", N),
            "q2": ("q3", "qe", "qe"),
            "q3": ("q3", N, N),
            "qe": (N, N, N),
        },
    ),
}


def test_un_automata_por_token_y_luego_los_de_ejercicio() -> None:
    assert list(AUTOMATAS) == [
        "palabra_reservada", "accion", "op_logico", "op_relacional", "op_aritmetico",
        "delimitador", "identificador", "numero", "cadena", "booleano",
        "solo_numeros", "solo_minusculas", "solo_mayusculas", "letras",
    ]  # fmt: skip
    assert [d.token for d in AUTOMATAS_DE_TOKENS] == [c.token for c in CATEGORIAS]


@pytest.mark.parametrize("definicion", AUTOMATAS_DE_TOKENS, ids=lambda d: d.id)
def test_cada_token_tiene_afnd_y_su_afd_sale_por_subconjuntos(
    definicion: DefinicionAutomata,
) -> None:
    assert definicion.afnd is not None
    assert definicion.afd == a_afd(definicion.afnd)


@pytest.mark.parametrize("categoria", CATEGORIAS, ids=lambda c: c.token)
def test_el_afd_acepta_los_lexemas_de_su_token(categoria: CategoriaLexica) -> None:
    afd = AUTOMATAS[categoria.automata].afd
    for lexema in categoria.lexemas:
        assert afd.simular(lexema).aceptada, lexema


def test_subconjuntos_de_solo_numeros() -> None:
    construccion = construir_subconjuntos(AUTOMATAS["solo_numeros"].afnd)  # type: ignore[arg-type]
    assert construccion.subconjuntos["q0"] == frozenset({"q0"})
    assert construccion.subconjuntos["q1"] == frozenset({"q0", "q1"})
    assert construccion.afd.aceptacion == frozenset({"q1"})


@pytest.mark.parametrize("id_", TABLAS_TF)
def test_tabla_delta_igual_a_la_del_tf(id_: str) -> None:
    columnas, filas = TABLAS_TF[id_]
    tabla = AUTOMATAS[id_].afd.tabla_transicion()
    assert tabla.columnas == columnas
    assert tabla.filas == filas


def test_identificador_afd_tiene_q1_como_unico_estado_de_aceptacion() -> None:
    definicion = AUTOMATAS["identificador"]
    assert definicion.afd.estados == ("q0", "q1", "qe")
    assert definicion.afd.aceptacion == frozenset({"q1"})
    # sin minimizar, el subconjunto {q1,q2,q3} y {q2,q3} son estados distintos
    assert len(construir_subconjuntos(definicion.afnd).afd.estados) == 4  # type: ignore[arg-type]


def test_cierre_epsilon_del_afnd_de_identificador() -> None:
    afnd = AUTOMATAS["identificador"].afnd
    assert afnd is not None
    assert afnd.cierre_epsilon(frozenset({"q1"})) == frozenset({"q1", "q2", "q3"})


@pytest.mark.parametrize(
    ("id_", "cadena", "acepta"),
    [
        ("identificador", "MONTO_TX", True),
        ("identificador", "_X1", True),
        ("identificador", "monto", False),
        ("identificador", "1ABC", False),
        ("identificador", "", False),
        ("solo_numeros", "5000", True),
        ("solo_numeros", "50a", False),
        ("solo_minusculas", "abc", True),
        ("solo_minusculas", "aBc", False),
        ("solo_mayusculas", "ABC", True),
        ("letras", "aBc", True),
        ("letras", "ab1", False),
        ("numero", "5000", True),
        ("numero", "250.50", True),
        ("numero", "250.", False),
        ("numero", "250.5.1", False),
        ("cadena", "'ALTO_RIESGO'", True),
        ("cadena", "''", True),
        ("cadena", "'PE", False),
        ("cadena", "'a\nb'", False),
        ("op_relacional", ">", True),
        ("op_relacional", ">=", True),
        ("op_relacional", "==", True),
        ("op_relacional", "!=", True),
        ("op_relacional", "=", False),
        ("op_relacional", "!", False),
        ("op_relacional", "=>", False),
        ("palabra_reservada", "SI", True),
        ("palabra_reservada", "ENTONCES", True),
        ("palabra_reservada", "EN", True),
        ("palabra_reservada", "SIEMPRE", False),
        ("palabra_reservada", "ENT", False),
        ("accion", "REVISAR", True),
        ("accion", "BLOQUEA", False),
        ("op_logico", "NO", True),
        ("op_logico", "N", False),
        ("op_aritmetico", "*", True),
        ("op_aritmetico", "**", False),
        ("delimitador", "[", True),
        ("delimitador", "()", False),
        ("booleano", "FALSO", True),
        ("booleano", "VERDAD", False),
    ],
)
def test_simulacion(id_: str, cadena: str, acepta: bool) -> None:
    assert AUTOMATAS[id_].afd.simular(cadena).aceptada is acepta


def test_simulacion_devuelve_estados_visitados() -> None:
    resultado = AUTOMATAS["solo_numeros"].afd.simular("50")
    assert resultado.estados == ("q0", "q1", "q1")
    assert [p.clase for p in resultado.pasos] == ["digito", "digito"]
    assert "aceptación" in resultado.motivo


def test_simulacion_en_estado_aceptante_sin_transicion_rechaza_la_cadena_completa() -> None:
    resultado = AUTOMATAS["solo_numeros"].afd.simular("5 ")
    assert not resultado.aceptada
    assert resultado.pasos[-1].hacia is None


def test_simulacion_que_cae_en_error_se_detiene() -> None:
    resultado = AUTOMATAS["identificador"].afd.simular("1AB")
    assert resultado.estados == ("q0", "qe")
    assert "error" in resultado.motivo


def test_solo_un_afd_tiene_delta() -> None:
    afnd = AUTOMATAS["solo_numeros"].afnd
    assert afnd is not None
    with pytest.raises(ValueError, match="AFD"):
        afnd.simular("1")
    with pytest.raises(ValueError, match="AFND"):
        construir_subconjuntos(AUTOMATAS["solo_numeros"].afd)


def test_clase_de_sin_clase_resto_falla() -> None:
    automata = Automata("X", "x", ("q0",), "q0", frozenset(), (), "AFD", ())
    with pytest.raises(ValueError, match="clase"):
        automata.clase_de("a")


def test_a_afd_equivale_a_minimizar_los_subconjuntos() -> None:
    afnd = AUTOMATAS["letras"].afnd
    assert afnd is not None
    assert a_afd(afnd) == AUTOMATAS["letras"].afd


def test_minimizar_fusiona_estados_equivalentes() -> None:
    afnd = AUTOMATAS["identificador"].afnd
    assert afnd is not None
    sin_minimizar = construir_subconjuntos(afnd).afd
    assert Transicion("q1", "letra", "q2") in sin_minimizar.transiciones
    assert Transicion("q1", "letra", "q1") in AUTOMATAS["identificador"].afd.transiciones


def test_epsilon_no_es_una_clase_del_alfabeto() -> None:
    for definicion in AUTOMATAS.values():
        assert EPSILON not in {c.nombre for c in definicion.afd.clases}


def test_obtener_automata_inexistente() -> None:
    assert obtener("cadena").nombre == "CADENA"
    with pytest.raises(KeyError, match="No existe"):
        obtener("nada")
