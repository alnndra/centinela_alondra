"""Orquestador: contrato CompilationResult, tiempos por fase y corte ante errores."""

import json
from pathlib import Path

import pytest

from centinela.domain.resultado import NodoArbol
from centinela.pipeline.compiler import FASES, Compilador
from centinela.pipeline.serializacion import a_dict

RAIZ = Path(__file__).resolve().parents[2]
GOLDEN = RAIZ / "tests" / "golden"
REFERENCIA = (RAIZ / "ejemplos" / "referencia.cnl").read_text(encoding="utf-8")


def _compilar(codigo: str, **kw: object):  # type: ignore[no-untyped-def]
    return Compilador().compilar(codigo, **kw)  # type: ignore[arg-type]


# ---------------------------------------------------------------- éxito
def test_regla_de_referencia_compila_con_todo_el_contrato() -> None:
    r = _compilar(REFERENCIA, origen="reglas.cnl")
    assert r.exitosa
    assert r.diagnosticos == []
    assert r.codigo_fuente == REFERENCIA
    assert len(r.tokens) == 21
    assert r.arbol_sintactico is not None
    assert r.arbol_sintactico.nombre == "PROGRAMA"
    assert r.ast is not None
    assert len(r.tabla_simbolos) == 10
    assert set(r.traducciones) == {"sql", "python", "json"}


def test_las_traducciones_son_las_doradas() -> None:
    r = _compilar(REFERENCIA, origen="reglas.cnl")
    assert r.traducciones["sql"] == (GOLDEN / "referencia.sql.golden").read_text(encoding="utf-8")
    assert r.traducciones["python"] == (GOLDEN / "referencia.py.golden").read_text(encoding="utf-8")
    assert json.loads(r.traducciones["json"])["nodo"] == "Programa"


def test_tiempos_por_fase() -> None:
    tiempos = _compilar(REFERENCIA).tiempos_ms
    assert set(tiempos) == {*FASES, "total"}
    assert all(t > 0 for t in tiempos.values())
    assert tiempos["total"] >= max(tiempos[f] for f in FASES)


def test_solo_se_traduce_a_los_objetivos_pedidos() -> None:
    assert set(_compilar(REFERENCIA, objetivos=["python"]).traducciones) == {"python"}


def test_objetivo_desconocido_falla_antes_de_compilar() -> None:
    with pytest.raises(ValueError, match="desconocido"):
        _compilar(REFERENCIA, objetivos=["cobol"])


def test_la_derivacion_se_inyecta_sin_que_el_nucleo_dependa_de_infraestructura() -> None:
    def derivacion(arbol: NodoArbol) -> list[str]:
        return [f"{arbol.nombre} ⇒ …"]

    r = Compilador(derivacion=derivacion).compilar(REFERENCIA)
    assert r.derivacion == ["PROGRAMA ⇒ …"]
    assert _compilar(REFERENCIA).derivacion == []


# ---------------------------------------------------------------- errores y corte
def test_error_lexico_corta_el_proceso() -> None:
    r = _compilar("SI MONTO_TX > 50$0 ENTONCES BLOQUEAR")
    assert [d.codigo for d in r.diagnosticos] == ["LEX001"]
    assert not r.exitosa
    assert r.ast is None
    assert r.tabla_simbolos == []
    assert r.traducciones == {}
    assert r.arbol_sintactico is None
    assert r.tiempos_ms["semantico"] == r.tiempos_ms["traduccion"] == 0.0
    assert len(r.tokens) > 0  # la tabla de tokens se muestra igual


def test_error_sintactico_no_ejecuta_semantico_aunque_haya_otro_error_de_tipos() -> None:
    r = _compilar("SI MONTO_TOTAL > 5000 ENTONCES")  # SEM001 + SIN002
    assert [d.codigo for d in r.diagnosticos] == ["SIN002"]
    assert r.ast is None


def test_informa_errores_lexicos_y_sintacticos_en_una_sola_compilacion() -> None:
    r = _compilar("SI MONTO_TX > 5$ ENTONCES\nSI (HORA_TX > 3 ENTONCES BLOQUEAR")
    assert [d.codigo for d in r.diagnosticos] == ["LEX001", "SIN002", "SIN003"]
    assert [(d.linea, d.columna) for d in r.diagnosticos] == sorted(
        (d.linea, d.columna) for d in r.diagnosticos
    )


def test_error_semantico_conserva_el_ast_anotado_pero_no_traduce() -> None:
    r = _compilar("SI PAIS_ORIGEN == 5000 ENTONCES BLOQUEAR")
    assert [d.codigo for d in r.diagnosticos] == ["SEM002"]
    assert not r.exitosa
    assert r.ast is not None
    assert r.ast.reglas[0].condicion.tipo is not None
    assert r.traducciones == {}
    assert len(r.tabla_simbolos) == 10
    assert r.tiempos_ms["traduccion"] == 0.0


def test_una_advertencia_no_impide_traducir() -> None:
    r = _compilar("SI MONTO_TX > 100 Y MONTO_TX < 50 ENTONCES BLOQUEAR")
    assert [d.codigo for d in r.diagnosticos] == ["SEM009"]
    assert r.exitosa
    assert r.advertencias and not r.errores
    assert "sql" in r.traducciones


def test_texto_vacio_es_un_error_sintactico() -> None:
    r = _compilar("")
    assert [d.codigo for d in r.diagnosticos] == ["SIN001"]
    assert not r.exitosa


def test_solo_comentarios_es_un_error_sintactico() -> None:
    assert [d.codigo for d in _compilar("# nada que compilar\n").diagnosticos] == ["SIN001"]


# ---------------------------------------------------------------- serialización
def test_a_dict_es_json_valido_con_todos_los_campos() -> None:
    datos = a_dict(_compilar(REFERENCIA))
    texto = json.dumps(datos, ensure_ascii=False)
    assert json.loads(texto) == datos
    assert list(datos) == [
        "codigo_fuente", "exitosa", "tokens", "arbol_sintactico", "derivacion", "ast",
        "tabla_simbolos", "diagnosticos", "traducciones", "tiempos_ms",
    ]  # fmt: skip
    assert datos["tokens"][0] == {
        "indice": 1, "lexema": "REGLA", "token": "PALABRA_RESERVADA", "linea": 1, "columna": 0
    }  # fmt: skip
    assert datos["tabla_simbolos"][5]["dominio"] == "entre 0 y 23"
    assert datos["ast"]["reglas"][0]["nombre"] == "Monto atipico extranjero"
    assert datos["arbol_sintactico"]["hijos"][0]["nombre"] == "REGLA"


def test_a_dict_de_una_compilacion_fallida_incluye_el_detalle_tecnico() -> None:
    datos = a_dict(_compilar("SI MONTO_TX > 5000 ENTONCES"))
    assert datos["exitosa"] is False
    assert datos["ast"] is None
    assert datos["arbol_sintactico"] is None
    diagnostico = datos["diagnosticos"][0]
    assert diagnostico["codigo"] == "SIN002"
    assert diagnostico["fase"] == "SINTACTICO"
    assert diagnostico["detalle_tecnico"]
    assert "ANTLR" not in diagnostico["mensaje"]
