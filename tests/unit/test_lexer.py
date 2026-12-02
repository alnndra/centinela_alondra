"""Analizador léxico: tabla de tokens (§9.3) y errores LEX001/LEX002."""

import pytest

from centinela.domain.categorias import AGRUPADOR_DE_TIPO, CATEGORIAS, CategoriaLexica
from centinela.frontend.generated.AntifraudeLexer import AntifraudeLexer
from centinela.frontend.lexer import analizar_lexico

V1 = "SI MONTO_TX > 5000 Y PAIS_ORIGEN == 'ALTO_RIESGO' ENTONCES BLOQUEAR"

# Tabla de tokens de la regla v1 (lexema, token agrupador)
TABLA_TF = [
    ("SI", "PALABRA_RESERVADA"),
    ("MONTO_TX", "IDENTIFICADOR"),
    (">", "OP_RELACIONAL"),
    ("5000", "NUMERO"),
    ("Y", "OP_LOGICO"),
    ("PAIS_ORIGEN", "IDENTIFICADOR"),
    ("==", "OP_RELACIONAL"),
    ("'ALTO_RIESGO'", "CADENA"),
    ("ENTONCES", "PALABRA_RESERVADA"),
    ("BLOQUEAR", "ACCION"),
]


def _pares(codigo: str) -> list[tuple[str, str]]:
    return [(t.lexema, t.token) for t in analizar_lexico(codigo).tokens]


def test_tabla_de_tokens_identica_a_la_del_tf() -> None:
    resultado = analizar_lexico(V1)
    assert [(t.lexema, t.token) for t in resultado.tokens] == TABLA_TF
    assert resultado.diagnosticos == []


def test_tokens_llevan_indice_linea_y_columna() -> None:
    tokens = analizar_lexico("SI MONTO_TX\n> 5").tokens
    assert [(t.indice, t.lexema, t.linea, t.columna) for t in tokens] == [
        (1, "SI", 1, 0),
        (2, "MONTO_TX", 1, 3),
        (3, ">", 2, 0),
        (4, "5", 2, 2),
    ]


def test_comentarios_y_espacios_se_ignoran() -> None:
    assert _pares("# nota\n\tSI   # otro\nENTONCES") == [
        ("SI", "PALABRA_RESERVADA"),
        ("ENTONCES", "PALABRA_RESERVADA"),
    ]


def test_palabra_reservada_gana_ante_identificador_solo_si_coincide_completa() -> None:
    assert _pares("SI SIEMPRE Y YA O OTRO NO NOTA EN ENVIO") == [
        ("SI", "PALABRA_RESERVADA"),
        ("SIEMPRE", "IDENTIFICADOR"),
        ("Y", "OP_LOGICO"),
        ("YA", "IDENTIFICADOR"),
        ("O", "OP_LOGICO"),
        ("OTRO", "IDENTIFICADOR"),
        ("NO", "OP_LOGICO"),
        ("NOTA", "IDENTIFICADOR"),
        ("EN", "PALABRA_RESERVADA"),
        ("ENVIO", "IDENTIFICADOR"),
    ]


def test_los_10_tokens_agrupadores() -> None:
    codigo = (
        "REGLA PRIORIDAD SI ENTONCES BLOQUEAR PERMITIR REVISAR Y O NO EN VERDADERO FALSO "
        ">= <= == != > < + - * / ( ) [ ] , : MONTO_TX 250.50 'x'"
    )
    tipos = {t.token for t in analizar_lexico(codigo).tokens}
    assert tipos == {c.token for c in CATEGORIAS}
    assert len(tipos) == 10


@pytest.mark.parametrize("categoria", CATEGORIAS, ids=lambda c: c.token)
def test_cada_lexema_pertenece_a_su_agrupador(categoria: CategoriaLexica) -> None:
    for lexema in categoria.lexemas:
        assert _pares(lexema) == [(lexema, categoria.token)]


def test_todo_tipo_interno_del_lexer_tiene_agrupador() -> None:
    internos = set(AntifraudeLexer.symbolicNames[1:]) - {
        "COMENTARIO", "ESPACIO", "ERROR_LEXICO",
    }  # fmt: skip
    assert internos == set(AGRUPADOR_DE_TIPO)


@pytest.mark.parametrize(
    ("codigo", "esperado"),
    [
        ("250.50", [("250.50", "NUMERO")]),
        ("250", [("250", "NUMERO")]),
        (">=", [(">=", "OP_RELACIONAL")]),
        ("=>", [("=", "ERROR_LEXICO"), (">", "OP_RELACIONAL")]),
        ("'a b'", [("'a b'", "CADENA")]),
        ("VERDADERO", [("VERDADERO", "BOOLEANO")]),
    ],
)
def test_coincidencia_mas_larga(codigo: str, esperado: list[tuple[str, str]]) -> None:
    assert _pares(codigo) == esperado


def test_l01_simbolo_ajeno_es_lex001() -> None:
    resultado = analizar_lexico("SI MONTO_TX > 50$0 ENTONCES BLOQUEAR")
    assert [(d.codigo, d.linea, d.columna) for d in resultado.diagnosticos] == [("LEX001", 1, 16)]
    assert "'$'" in resultado.diagnosticos[0].mensaje
    assert resultado.diagnosticos[0].sugerencia == "Elimínelo o escríbalo entre comillas."


def test_l02_cadena_sin_cerrar_es_lex002() -> None:
    resultado = analizar_lexico("SI PAIS_ORIGEN == 'PE ENTONCES PERMITIR")
    assert [(d.codigo, d.linea, d.columna) for d in resultado.diagnosticos] == [("LEX002", 1, 18)]


def test_cadena_sin_cerrar_no_cruza_el_salto_de_linea() -> None:
    resultado = analizar_lexico("SI X == 'PE\nENTONCES PERMITIR")
    assert [d.codigo for d in resultado.diagnosticos] == ["LEX002"]


def test_minusculas_y_decimal_incompleto_son_lex001() -> None:
    assert [d.codigo for d in analizar_lexico("si").diagnosticos] == ["LEX001", "LEX001"]
    assert [d.codigo for d in analizar_lexico("250.").diagnosticos] == ["LEX001"]


def test_informa_todos_los_errores_lexicos_en_una_pasada() -> None:
    resultado = analizar_lexico("SI A > 1$ Y B @ 2 ENTONCES 'X")
    assert [d.codigo for d in resultado.diagnosticos] == ["LEX001", "LEX001", "LEX002"]


def test_los_tokens_de_error_aparecen_en_la_tabla() -> None:
    assert ("$", "ERROR_LEXICO") in _pares("A $ B")


def test_texto_vacio() -> None:
    resultado = analizar_lexico("")
    assert resultado.tokens == []
    assert resultado.diagnosticos == []
