"""Traductores: salida dorada de §9.1, orden de evaluación, escape y precedencias."""

import json
from pathlib import Path

import pytest

from centinela.backend import OBJETIVOS, traductor_para
from centinela.backend.orden import ordenar_reglas
from centinela.backend.python_gen import TraductorPython
from centinela.backend.sql_server import TraductorSql
from centinela.domain.ast import Comparacion, Identificador, Literal, Programa, Regla
from centinela.domain.tipos import Accion, Posicion
from centinela.frontend.ast_builder import construir_ast
from centinela.frontend.lexer import analizar_lexico
from centinela.frontend.parser import analizar_sintaxis
from centinela.semantic.analyzer import analizar

GOLDEN = Path(__file__).resolve().parents[1] / "golden"
P = Posicion(1, 0)

REFERENCIA = (
    "REGLA 'Monto atipico extranjero' PRIORIDAD 1:\n"
    "SI MONTO_TX > PROMEDIO_30D * 3 Y PAIS_ORIGEN EN ['VE', 'NG'] ENTONCES BLOQUEAR\n"
)


def _programa(codigo: str) -> Programa:
    lexico = analizar_lexico(codigo)
    sintactico = analizar_sintaxis(lexico.flujo)
    assert lexico.diagnosticos == [] and sintactico.diagnosticos == [], codigo
    programa = construir_ast(sintactico.contexto)
    errores = [
        d for d in analizar(programa).diagnosticos if d.es_error
    ]  # advertir no impide traducir
    assert errores == [], codigo
    return programa


def _sql(codigo: str) -> str:
    return TraductorSql().traducir(_programa(codigo))


def _condicion_sql(condicion: str) -> str:
    """La línea WHEN de una regla con una sola condición."""
    lineas = _sql(f"SI {condicion} ENTONCES REVISAR").splitlines()
    return next(linea for linea in lineas if linea.strip().startswith("WHEN")).strip()[5:]


def _condicion_python(condicion: str) -> str:
    lineas = TraductorPython().traducir(_programa(f"SI {condicion} ENTONCES REVISAR")).splitlines()
    return next(linea for linea in lineas if linea.strip().startswith("if ")).strip()[3:-1]


# ---------------------------------------------------------------- salida dorada (§9.1)
def test_sql_identico_al_golden() -> None:
    esperado = (GOLDEN / "referencia.sql.golden").read_text(encoding="utf-8")
    assert _sql(REFERENCIA) == esperado


def test_python_identico_al_golden() -> None:
    esperado = (GOLDEN / "referencia.py.golden").read_text(encoding="utf-8")
    assert TraductorPython().traducir(_programa(REFERENCIA)) == esperado


def test_el_origen_aparece_en_el_encabezado_sql_y_se_sanea() -> None:
    sql = TraductorSql().traducir(_programa(REFERENCIA), origen="mis reglas.cnl")
    assert sql.startswith("-- Generado por CENTINELA a partir de mis reglas.cnl\n")
    inyectado = TraductorSql().traducir(_programa(REFERENCIA), origen="a.cnl\nDROP TABLE x;--")
    assert "\nDROP TABLE" not in inyectado


def test_el_python_generado_es_valido_y_decide() -> None:
    codigo = TraductorPython().traducir(_programa(REFERENCIA))
    espacio: dict[str, object] = {}
    exec(compile(codigo, "<generado>", "exec"), espacio)
    evaluar = espacio["evaluar"]
    base = {"monto_tx": 400, "promedio_30d": 100, "pais_origen": "VE"}
    assert evaluar(base) == "BLOQUEAR"  # type: ignore[operator]
    assert evaluar({**base, "pais_origen": "PE"}) == "PERMITIR"  # type: ignore[operator]
    assert evaluar({**base, "monto_tx": 300}) == "PERMITIR"  # type: ignore[operator]


# ---------------------------------------------------------------- reglas de traducción (§7.1)
@pytest.mark.parametrize(
    ("condicion", "sql", "python"),
    [
        (
            "MONTO_TX > 1 O HORA_TX < 2",
            "(t.monto_tx > 1) OR (t.hora_tx < 2)",
            '(tx["monto_tx"] > 1) or (tx["hora_tx"] < 2)',
        ),
        (
            "MONTO_TX > 1 Y HORA_TX < 2",
            "(t.monto_tx > 1) AND (t.hora_tx < 2)",
            '(tx["monto_tx"] > 1) and (tx["hora_tx"] < 2)',
        ),
        (
            "MONTO_TX > 1 Y HORA_TX < 2 O CANAL == 'WEB'",
            "((t.monto_tx > 1) AND (t.hora_tx < 2)) OR (t.canal = N'WEB')",
            '((tx["monto_tx"] > 1) and (tx["hora_tx"] < 2)) or (tx["canal"] == "WEB")',
        ),
        (
            "NO (MONEDA == 'PEN')",
            "NOT (t.moneda = N'PEN')",
            'not (tx["moneda"] == "PEN")',
        ),
        ("MONEDA != 'PEN'", "t.moneda <> N'PEN'", 'tx["moneda"] != "PEN"'),
        ("MONTO_TX >= 10", "t.monto_tx >= 10", 'tx["monto_tx"] >= 10'),
        (
            "ES_TARJETA_NUEVA == VERDADERO",
            "t.es_tarjeta_nueva = 1",
            'tx["es_tarjeta_nueva"] == True',
        ),
        (
            "ES_INTERNACIONAL != FALSO",
            "t.es_internacional <> 0",
            'tx["es_internacional"] != False',
        ),
        (
            "CANAL EN ['WEB', 'APP', 'QR']",
            "t.canal IN (N'WEB', N'APP', N'QR')",
            'tx["canal"] in ("WEB", "APP", "QR")',
        ),
        ("MONTO_TX > 250.50", "t.monto_tx > 250.5", 'tx["monto_tx"] > 250.5'),
    ],
)
def test_reglas_de_traduccion(condicion: str, sql: str, python: str) -> None:
    assert _condicion_sql(condicion) == sql
    assert _condicion_python(condicion) == python


def test_lista_de_un_solo_elemento_es_tupla_en_python() -> None:
    assert _condicion_python("CANAL EN ['WEB']") == 'tx["canal"] in ("WEB",)'
    assert _condicion_sql("CANAL EN ['WEB']") == "t.canal IN (N'WEB')"


@pytest.mark.parametrize(
    ("condicion", "esperado"),
    [
        ("(MONTO_TX + PROMEDIO_30D) * 3 > 10", "(t.monto_tx + t.promedio_30d) * 3 > 10"),
        ("MONTO_TX + PROMEDIO_30D * 3 > 10", "t.monto_tx + t.promedio_30d * 3 > 10"),
        ("MONTO_TX - (PROMEDIO_30D - 1) > 0", "t.monto_tx - (t.promedio_30d - 1) > 0"),
        ("MONTO_TX - PROMEDIO_30D - 1 > 0", "t.monto_tx - t.promedio_30d - 1 > 0"),
        (
            "MONTO_TX / (PROMEDIO_30D / 2) > 1",
            "CAST(t.monto_tx AS FLOAT) / (CAST(t.promedio_30d AS FLOAT) / 2) > 1",
        ),
        ("(MONTO_TX * 2) / 4 > 1", "CAST(t.monto_tx * 2 AS FLOAT) / 4 > 1"),
        ("MONTO_TX > (PROMEDIO_30D)", "t.monto_tx > t.promedio_30d"),
    ],
)
def test_parentesis_solo_cuando_cambian_el_significado(condicion: str, esperado: str) -> None:
    assert _condicion_sql(condicion) == esperado


# ---------------------------------------------------------------- escape de literales (RNF6)
def _regla_con_texto(texto: str) -> Programa:
    comparacion = Comparacion(
        "==",
        Identificador("CANAL", pos=P),
        Literal(texto, "CADENA", pos=P),
        pos=P,
    )
    return Programa([Regla("R", None, comparacion, Accion.BLOQUEAR, pos=P)], pos=P)


def test_la_comilla_se_duplica_en_sql() -> None:
    sql = TraductorSql().traducir(_regla_con_texto("O'Brien"))
    assert "t.canal = N'O''Brien'" in sql


def test_intento_de_inyeccion_queda_dentro_del_literal() -> None:
    sql = TraductorSql().traducir(_regla_con_texto("x' OR 1=1; DROP TABLE dbo.transaccion;--"))
    assert "N'x'' OR 1=1; DROP TABLE dbo.transaccion;--'" in sql
    assert sql.count("DROP TABLE") == 1


def test_python_escapa_comillas_y_barras() -> None:
    codigo = TraductorPython().traducir(_regla_con_texto("a\"b\\c'd"))
    espacio: dict[str, object] = {}
    exec(compile(codigo, "<generado>", "exec"), espacio)
    assert espacio["evaluar"]({"canal": "a\"b\\c'd"}) == "BLOQUEAR"  # type: ignore[operator]


def test_un_campo_fuera_del_catalogo_no_se_traduce() -> None:
    comparacion = Comparacion(
        "==", Identificador("DROP_TABLE", pos=P), Literal(1, "NUMERO", pos=P), pos=P
    )
    programa = Programa([Regla(None, None, comparacion, Accion.BLOQUEAR, pos=P)], pos=P)
    with pytest.raises(ValueError, match="catálogo"):
        TraductorSql().traducir(programa)
    with pytest.raises(ValueError, match="catálogo"):
        TraductorPython().traducir(programa)


# ---------------------------------------------------------------- orden de evaluación
def _orden(codigo: str) -> list[str | None]:
    return [r.nombre for r in ordenar_reglas(_programa(codigo).reglas)]


def test_orden_por_prioridad_ascendente_y_sin_prioridad_al_final() -> None:
    codigo = (
        "SI MONTO_TX > 1 ENTONCES BLOQUEAR\n"
        "REGLA 'tres' PRIORIDAD 3: SI MONTO_TX > 3 ENTONCES BLOQUEAR\n"
        "REGLA 'uno' PRIORIDAD 1: SI MONTO_TX > 5 ENTONCES BLOQUEAR\n"
        "REGLA 'dos' PRIORIDAD 2: SI MONTO_TX > 4 ENTONCES BLOQUEAR\n"
    )
    assert _orden(codigo) == ["uno", "dos", "tres", None]


def test_empate_de_prioridad_se_resuelve_por_severidad_y_luego_por_aparicion() -> None:
    codigo = (
        "REGLA 'permitir' PRIORIDAD 1: SI MONTO_TX > 1 ENTONCES PERMITIR\n"
        "REGLA 'revisar' PRIORIDAD 1: SI MONTO_TX > 2 ENTONCES REVISAR\n"
        "REGLA 'bloquear_a' PRIORIDAD 1: SI MONTO_TX > 3 ENTONCES BLOQUEAR\n"
        "REGLA 'bloquear_b' PRIORIDAD 1: SI MONTO_TX > 4 ENTONCES BLOQUEAR\n"
    )
    assert _orden(codigo) == ["bloquear_a", "bloquear_b", "revisar", "permitir"]


def test_sin_prioridad_tambien_ordena_por_severidad() -> None:
    codigo = (
        "REGLA 'p': SI MONTO_TX > 1 ENTONCES PERMITIR\n"
        "REGLA 'b': SI MONTO_TX > 2 ENTONCES BLOQUEAR\n"
    )
    assert _orden(codigo) == ["b", "p"]


def test_el_sql_y_el_python_siguen_el_orden_de_evaluacion() -> None:
    codigo = (
        "REGLA 'segunda' PRIORIDAD 2: SI MONTO_TX > 1 ENTONCES REVISAR\n"
        "REGLA 'primera' PRIORIDAD 1: SI MONTO_TX > 2 ENTONCES BLOQUEAR\n"
    )
    sql = _sql(codigo)
    assert sql.index("'primera'") < sql.index("'segunda'")
    py = TraductorPython().traducir(_programa(codigo))
    assert py.index("'primera'") < py.index("'segunda'")
    assert sql.count("WHEN") == 2
    assert sql.rstrip().endswith("FROM dbo.transaccion AS t;")


def test_regla_sin_cabecera_se_describe_por_su_linea() -> None:
    sql = _sql("SI MONTO_TX > 1 ENTONCES BLOQUEAR")
    assert "THEN N'BLOQUEAR'   -- regla de la línea 1" in sql


def test_nombre_de_regla_con_caracteres_de_control_no_rompe_el_comentario() -> None:
    comparacion = Comparacion(
        "==", Identificador("CANAL", pos=P), Literal("WEB", "CADENA", pos=P), pos=P
    )
    regla = Regla("a\nDROP TABLE x;", None, comparacion, Accion.BLOQUEAR, pos=P)
    sql = TraductorSql().traducir(Programa([regla], pos=P))
    assert "\nDROP TABLE" not in sql


# ---------------------------------------------------------------- JSON (§7.2)
def test_json_serializa_el_ast_anotado() -> None:
    programa = _programa(REFERENCIA)
    datos = json.loads(traductor_para("json").traducir(programa))
    assert datos["nodo"] == "Programa"
    regla = datos["reglas"][0]
    assert {k: regla[k] for k in ("nodo", "nombre", "prioridad", "accion")} == {
        "nodo": "Regla",
        "nombre": "Monto atipico extranjero",
        "prioridad": 1,
        "accion": "BLOQUEAR",
    }
    assert regla["pos"] == {"linea": 2, "columna": 0}
    y = regla["condicion"]
    assert (y["nodo"], y["op"], y["tipo"]) == ("OpLogico", "Y", "BOOLEANO")
    mayor, en = y["izq"], y["der"]
    assert (mayor["nodo"], mayor["op"], mayor["tipo"]) == ("Comparacion", ">", "BOOLEANO")
    assert (mayor["izq"]["nombre"], mayor["izq"]["tipo"]) == ("MONTO_TX", "NUMERICO")
    producto = mayor["der"]
    assert (producto["nodo"], producto["op"], producto["tipo"]) == ("OpAritmetico", "*", "NUMERICO")
    assert (producto["der"]["valor"], producto["der"]["tipo"]) == (3, "NUMERICO")
    assert (en["nodo"], en["tipo"]) == ("Pertenencia", "BOOLEANO")
    assert en["expr"]["tipo"] == "CADENA"
    assert en["lista"]["tipo_esperado"] == "CADENA"
    assert [v["valor"] for v in en["lista"]["valores"]] == ["VE", "NG"]


def test_json_respeta_el_orden_de_aparicion_y_el_orden_de_claves() -> None:
    codigo = (
        "REGLA 'segunda' PRIORIDAD 2: SI MONTO_TX > 1 ENTONCES REVISAR\n"
        "REGLA 'primera' PRIORIDAD 1: SI MONTO_TX > 2 ENTONCES BLOQUEAR\n"
    )
    datos = json.loads(traductor_para("json").traducir(_programa(codigo)))
    assert [r["nombre"] for r in datos["reglas"]] == ["segunda", "primera"]
    assert list(datos["reglas"][0]) == ["nodo", "nombre", "prioridad", "accion", "condicion", "pos"]


def test_json_sin_analisis_semantico_deja_tipo_nulo() -> None:
    lexico = analizar_lexico("SI MONTO_TX > 1 ENTONCES BLOQUEAR")
    programa = construir_ast(analizar_sintaxis(lexico.flujo).contexto)
    datos = json.loads(traductor_para("json").traducir(programa))
    assert datos["reglas"][0]["condicion"]["tipo"] is None


def test_json_conserva_tildes_sin_escapar() -> None:
    comparacion = Comparacion(
        "==", Identificador("CANAL", pos=P), Literal("ñandú", "CADENA", pos=P), pos=P
    )
    programa = Programa([Regla("R", None, comparacion, Accion.BLOQUEAR, pos=P)], pos=P)
    assert "ñandú" in traductor_para("json").traducir(programa)


# ---------------------------------------------------------------- registro
def test_registro_de_objetivos() -> None:
    assert OBJETIVOS == ("sql", "python", "json")
    assert [traductor_para(o).nombre for o in OBJETIVOS] == ["sql", "python", "json"]
    with pytest.raises(ValueError, match="desconocido"):
        traductor_para("cobol")


def test_la_division_en_sql_es_real_como_en_python() -> None:
    assert _condicion_sql("INTENTOS_1H / 2 > 1") == "CAST(t.intentos_1h AS FLOAT) / 2 > 1"
    assert _condicion_python("INTENTOS_1H / 2 > 1") == 'tx["intentos_1h"] / 2 > 1'
