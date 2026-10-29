"""Corpus del TF (§14): 30 reglas válidas y 30 inválidas (10 LEX, 10 SIN y 10 SEM).

Cada inválida declara en su primera línea `# ESPERA: <CÓDIGO>`: el compilador debe rechazarla,
su primer diagnóstico debe ser ese código y no puede haber errores de otra fase."""

import re
from pathlib import Path

import pytest

from centinela.domain.resultado import CompilationResult
from centinela.infrastructure.composicion import crear_compilador
from centinela.pipeline.compiler import Compilador

CORPUS = Path(__file__).resolve().parents[1] / "corpus"
VALIDAS = sorted((CORPUS / "validas").glob("*.cnl"))
INVALIDAS = sorted((CORPUS / "invalidas").glob("*/*.cnl"))
FASE_DE_CARPETA = {"lexicas": "LEXICO", "sintacticas": "SINTACTICO", "semanticas": "SEMANTICO"}
PREFIJO_DE_FASE = {"LEXICO": "LEX", "SINTACTICO": "SIN", "SEMANTICO": "SEM"}
ANEXO_A = {"V01", "V02", "V03", "V04", "L01", "L02", "S01", "S02", "S03"} | {
    f"E0{i}" for i in range(1, 6)
}


def _espera(archivo: Path) -> str:
    primera = archivo.read_text(encoding="utf-8").splitlines()[0]
    coincidencia = re.fullmatch(r"# ESPERA: ((?:LEX|SIN|SEM)\d{3})", primera.strip())
    assert coincidencia, f"{archivo.name}: la primera línea debe ser '# ESPERA: <CÓDIGO>'"
    return coincidencia.group(1)


@pytest.fixture(scope="module")
def compilador() -> Compilador:
    return crear_compilador()


def _compilar(compilador: Compilador, archivo: Path) -> CompilationResult:
    return compilador.compilar(archivo.read_text(encoding="utf-8"), origen=archivo.name)


def test_composicion_del_corpus() -> None:
    assert len(VALIDAS) == 30
    por_carpeta = {c: len(list((CORPUS / "invalidas" / c).glob("*.cnl"))) for c in FASE_DE_CARPETA}
    assert por_carpeta == {"lexicas": 10, "sintacticas": 10, "semanticas": 10}
    assert {a.stem for a in VALIDAS + INVALIDAS} >= ANEXO_A  # incluye el Anexo A del TF


@pytest.mark.parametrize("archivo", INVALIDAS, ids=lambda p: p.stem)
def test_cada_invalida_declara_un_codigo_de_su_fase(archivo: Path) -> None:
    fase = FASE_DE_CARPETA[archivo.parent.name]
    assert _espera(archivo).startswith(PREFIJO_DE_FASE[fase])


@pytest.mark.parametrize("archivo", VALIDAS, ids=lambda p: p.stem)
def test_regla_valida_compila_y_traduce_sin_diagnosticos(
    compilador: Compilador, archivo: Path
) -> None:
    resultado = _compilar(compilador, archivo)
    assert resultado.exitosa
    assert resultado.diagnosticos == []  # ni errores ni advertencias: sin falsos positivos
    assert set(resultado.traducciones) == {"sql", "python", "json"}
    assert resultado.ast is not None and resultado.ast.reglas


@pytest.mark.parametrize("archivo", INVALIDAS, ids=lambda p: p.stem)
def test_regla_invalida_se_rechaza_con_el_codigo_esperado(
    compilador: Compilador, archivo: Path
) -> None:
    resultado = _compilar(compilador, archivo)
    assert not resultado.exitosa
    assert resultado.traducciones == {}
    assert resultado.diagnosticos, "una regla inválida debe tener al menos un diagnóstico"
    assert resultado.diagnosticos[0].codigo == _espera(archivo)
    fase = FASE_DE_CARPETA[archivo.parent.name]
    assert {d.fase.value for d in resultado.diagnosticos} == {fase}
    assert all(d.linea >= 1 and d.columna >= 0 and d.mensaje for d in resultado.diagnosticos)
