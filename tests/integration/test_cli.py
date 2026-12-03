"""CLI: compilar y automata con los ejemplos; códigos de salida."""

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from centinela.cli.main import app

RAIZ = Path(__file__).resolve().parents[2]
EJEMPLOS = RAIZ / "ejemplos"
GOLDEN = RAIZ / "tests" / "golden"

runner = CliRunner()


def _golden(nombre: str) -> str:
    return (GOLDEN / nombre).read_text(encoding="utf-8")


# ---------------------------------------------------------------- compilar
def test_compilar_referencia_imprime_el_sql_dorado() -> None:
    r = runner.invoke(app, ["compilar", str(EJEMPLOS / "referencia.cnl")])
    assert r.exit_code == 0
    assert r.stdout == _golden("referencia.sql.golden").replace("reglas.cnl", "referencia.cnl")
    assert r.stderr == ""


def test_compilar_a_python() -> None:
    r = runner.invoke(app, ["compilar", str(EJEMPLOS / "referencia.cnl"), "--objetivo", "python"])
    assert (r.exit_code, r.stdout) == (0, _golden("referencia.py.golden"))


def test_compilar_a_json() -> None:
    r = runner.invoke(app, ["compilar", str(EJEMPLOS / "referencia.cnl"), "--objetivo", "json"])
    assert r.exit_code == 0
    assert json.loads(r.stdout)["reglas"][0]["accion"] == "BLOQUEAR"


def test_compilar_con_tokens_muestra_la_tabla_y_luego_el_codigo() -> None:
    r = runner.invoke(app, ["compilar", str(EJEMPLOS / "referencia.cnl"), "--tokens"])
    assert r.exit_code == 0
    tabla, codigo = r.stdout.split("\n\n", 1)
    lineas = tabla.splitlines()
    assert lineas[0].split() == ["#", "Lexema", "Token", "(agrupador)", "Línea", "Col"]
    assert len(lineas) == 2 + 21
    assert lineas[2].split()[1:3] == ["REGLA", "PALABRA_RESERVADA"]
    assert any(linea.split()[1:3] == ["SI", "PALABRA_RESERVADA"] for linea in lineas)
    assert codigo.startswith("-- Generado por CENTINELA")


def test_la_tabla_de_tokens_de_v1_coincide_con_el_tf() -> None:
    r = runner.invoke(app, ["compilar", str(EJEMPLOS / "v1.cnl"), "--tokens"])
    filas = [linea.split()[1:3] for linea in r.stdout.split("\n\n")[0].splitlines()[2:]]
    assert filas == [
        ["SI", "PALABRA_RESERVADA"], ["MONTO_TX", "IDENTIFICADOR"], [">", "OP_RELACIONAL"],
        ["5000", "NUMERO"], ["Y", "OP_LOGICO"], ["PAIS_ORIGEN", "IDENTIFICADOR"],
        ["==", "OP_RELACIONAL"], ["'ALTO_RIESGO'", "CADENA"], ["ENTONCES", "PALABRA_RESERVADA"],
        ["BLOQUEAR", "ACCION"],
    ]  # fmt: skip


def test_error_semantico_sale_con_codigo_1_y_mensaje_de_negocio() -> None:
    r = runner.invoke(app, ["compilar", str(EJEMPLOS / "error_semantico.cnl")])
    assert r.exit_code == 1
    assert r.stdout == ""
    assert "[SEM002] Línea 2, columna 3: PAIS_ORIGEN es un texto" in r.stderr
    assert "el número 5000" in r.stderr


def test_error_lexico_y_sintactico_salen_con_codigo_1(tmp_path: Path) -> None:
    archivo = tmp_path / "malo.cnl"
    archivo.write_text("SI MONTO_TX > 5$ ENTONCES", encoding="utf-8")
    r = runner.invoke(app, ["compilar", str(archivo)])
    assert r.exit_code == 1
    assert "[LEX001]" in r.stderr
    assert "[SIN002]" in r.stderr
    assert "mismatched" not in r.stderr and "missing" not in r.stderr  # nada crudo de ANTLR


def test_una_advertencia_se_muestra_pero_sale_con_codigo_0(tmp_path: Path) -> None:
    archivo = tmp_path / "contradictoria.cnl"
    archivo.write_text("SI MONTO_TX > 100 Y MONTO_TX < 50 ENTONCES BLOQUEAR", encoding="utf-8")
    r = runner.invoke(app, ["compilar", str(archivo)])
    assert r.exit_code == 0
    assert "[SEM009] (advertencia)" in r.stderr
    assert "CASE" in r.stdout


def test_compilar_json_imprime_el_resultado_completo() -> None:
    r = runner.invoke(app, ["compilar", str(EJEMPLOS / "error_semantico.cnl"), "--json"])
    assert r.exit_code == 1
    datos = json.loads(r.stdout)
    assert datos["exitosa"] is False
    assert datos["diagnosticos"][0]["codigo"] == "SEM002"
    assert set(datos["tiempos_ms"]) == {
        "lexico", "sintactico", "ast", "semantico", "traduccion", "total"
    }  # fmt: skip


def test_archivo_inexistente_sale_con_codigo_2() -> None:
    r = runner.invoke(app, ["compilar", "no_existe.cnl"])
    assert r.exit_code == 2
    assert "No se encontró el archivo 'no_existe.cnl'" in r.stderr


def test_archivo_con_bom_se_lee_bien(tmp_path: Path) -> None:
    archivo = tmp_path / "bom.cnl"
    archivo.write_bytes(b"\xef\xbb\xbfSI MONTO_TX > 1 ENTONCES BLOQUEAR")
    assert runner.invoke(app, ["compilar", str(archivo)]).exit_code == 0


def test_archivo_que_no_es_utf8_sale_con_codigo_2(tmp_path: Path) -> None:
    archivo = tmp_path / "latin1.cnl"
    archivo.write_bytes("SI X == 'ñ'".encode("latin-1"))
    r = runner.invoke(app, ["compilar", str(archivo)])
    assert r.exit_code == 2
    assert "UTF-8" in r.stderr


def test_objetivo_invalido_sale_con_codigo_2() -> None:
    r = runner.invoke(app, ["compilar", str(EJEMPLOS / "v1.cnl"), "--objetivo", "cobol"])
    assert r.exit_code == 2


# ---------------------------------------------------------------- automata
def test_automata_identificador_acepta_monto_tx() -> None:
    r = runner.invoke(app, ["automata", "identificador", "--simular", "MONTO_TX"])
    assert r.exit_code == 0
    assert "IDENTIFICADOR   ER: [A-Z_][A-Z0-9_]*" in r.stdout
    assert "AFND  estados: q0, q1, q2, q3" in r.stdout
    assert "q1 --ε--> q2" in r.stdout
    assert "→q0  q1" in r.stdout
    assert "ACEPTADA: la cadena termina en q2, estado de aceptación" in r.stdout
    assert r.stdout.count("--'") == 8  # un paso por cada carácter de MONTO_TX


def test_automata_rechaza_y_sale_con_codigo_1() -> None:
    r = runner.invoke(app, ["automata", "identificador", "--simular", "monto"])
    assert r.exit_code == 1
    assert "RECHAZADA" in r.stdout


def test_automata_sin_simular_solo_describe() -> None:
    r = runner.invoke(app, ["automata", "numero"])
    assert r.exit_code == 0
    assert "Simulación" not in r.stdout
    assert "q3*" in r.stdout
    assert "AFND" in r.stdout  # cada token parte de su AFND


@pytest.mark.parametrize(
    "id_",
    [
        "palabra_reservada",
        "accion",
        "op_logico",
        "op_relacional",
        "op_aritmetico",
        "delimitador",
        "identificador",
        "numero",
        "cadena",
        "booleano",
        "solo_numeros",
        "letras",
    ],
)
def test_los_automatas_se_pueden_mostrar(id_: str) -> None:
    r = runner.invoke(app, ["automata", id_])
    assert r.exit_code == 0
    assert "Tabla de transición" in r.stdout


def test_automata_inexistente_sale_con_codigo_2() -> None:
    r = runner.invoke(app, ["automata", "nada"])
    assert r.exit_code == 2
    assert "Disponibles:" in r.stderr


def test_sin_argumentos_muestra_la_ayuda() -> None:
    r = runner.invoke(app, [])
    assert "compilar" in r.output
    assert "automata" in r.output


# ---------------------------------------------------------------- migrar
def test_migrar_crea_las_tablas(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from sqlalchemy import create_engine, inspect

    from centinela.config import obtener_configuracion

    url = f"sqlite:///{(tmp_path / 'centinela.db').as_posix()}"
    monkeypatch.setenv("DATABASE_URL", url)
    obtener_configuracion.cache_clear()
    try:
        r = runner.invoke(app, ["migrar"])
    finally:
        obtener_configuracion.cache_clear()
    assert (r.exit_code, r.stdout.strip()) == (0, "La base de datos está al día.")
    assert "campo_catalogo" in inspect(create_engine(url)).get_table_names()


def test_sembrar_carga_la_demo_una_sola_vez(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from centinela.config import obtener_configuracion

    monkeypatch.setenv("DATABASE_URL", f"sqlite:///{(tmp_path / 'centinela.db').as_posix()}")
    obtener_configuracion.cache_clear()
    try:
        assert runner.invoke(app, ["migrar"]).exit_code == 0
        primera = runner.invoke(app, ["sembrar"])
        segunda = runner.invoke(app, ["sembrar"])
    finally:
        obtener_configuracion.cache_clear()
    assert primera.exit_code == 0
    assert "5 reglas activas y 10000 transacciones simuladas" in primera.stdout
    assert (segunda.exit_code, "ya tiene datos" in segunda.stdout) == (0, True)
