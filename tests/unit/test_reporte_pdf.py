"""Reporte PDF (§13): contenido, orden de secciones y símbolos del TF."""

from datetime import datetime
from io import BytesIO
from pathlib import Path

import pytest
from pypdf import PdfReader

from centinela.domain.resultado import CompilationResult
from centinela.infrastructure.composicion import crear_compilador
from centinela.infrastructure.reporting.fuentes import Fuentes, fuentes
from centinela.infrastructure.reporting.pdf_report import generar_pdf
from centinela.pipeline.servicios.puertos import DatosReporte

RAIZ = Path(__file__).resolve().parents[2]
REFERENCIA = (RAIZ / "ejemplos" / "referencia.cnl").read_text(encoding="utf-8")

SECCIONES = (
    "Reporte de compilación",
    "1. Código fuente",
    "2. Análisis léxico: tabla de tokens",
    "3. Análisis sintáctico: gramática y derivación",
    "4. Árbol sintáctico",
    "5. Análisis semántico",
    "6. Diagnósticos",
    "7. Traducción",
    "8. Métricas de tiempo",
)


def _pdf(codigo: str) -> tuple[PdfReader, str]:
    resultado: CompilationResult = crear_compilador().compilar(codigo)
    datos = DatosReporte(42, resultado, datetime(2026, 10, 29, 15, 30), "analista")
    lector = PdfReader(BytesIO(generar_pdf(datos)))
    return lector, "\n".join(pagina.extract_text() for pagina in lector.pages)


@pytest.fixture(scope="module")
def referencia() -> tuple[PdfReader, str]:
    return _pdf(REFERENCIA)


def test_criterio_del_plan(referencia: tuple[PdfReader, str]) -> None:
    lector, texto = referencia
    assert len(lector.pages) > 1
    assert "v_decision_antifraude" in texto


def test_secciones_en_el_orden_de_la_especificacion(referencia: tuple[PdfReader, str]) -> None:
    _, texto = referencia
    posiciones = [texto.index(seccion) for seccion in SECCIONES]
    assert posiciones == sorted(posiciones)


def test_portada_y_contenido(referencia: tuple[PdfReader, str]) -> None:
    lector, texto = referencia
    assert "Compilación N.º 42" in texto
    assert "29/10/2026 15:30 UTC" in texto
    assert "Compilación exitosa" in texto
    assert "PROGRAMA ⇒ REGLA" in texto  # derivación con el símbolo del TF
    assert "tipo ↑ = BOOLEANO" in texto  # el árbol semántico conserva sus flechas
    assert "def evaluar(tx: dict) -> str:" in texto
    assert "La regla no tiene errores ni advertencias." in texto
    assert lector.metadata is not None and lector.metadata.title == "Compilación 42"


def test_regla_con_error_semantico() -> None:
    _, texto = _pdf("SI PAIS_ORIGEN == 5000 ENTONCES BLOQUEAR")
    assert "Con errores (1)" in texto
    assert "SEM002" in texto
    assert "No se generó traducción porque la regla tiene errores." in texto


def test_regla_con_error_sintactico_no_tiene_arboles() -> None:
    lector, texto = _pdf("SI MONTO_TX > 5000 ENTONCES")
    assert "SIN002" in texto
    assert "No hay árbol: la regla tiene errores." in texto
    assert "No hay AST: la regla tiene errores léxicos o sintácticos." in texto
    assert len(lector.pages) > 1


def test_fuentes_registradas_cubren_los_simbolos() -> None:
    f = fuentes()
    assert f.adaptar("A ⇒ B ↑ ↓ →") == "A ⇒ B ↑ ↓ →"


def test_sin_glifos_se_usa_el_equivalente_ascii() -> None:
    latin1 = Fuentes("Helvetica", "Helvetica-Bold", "Courier", frozenset(range(256)))
    assert latin1.adaptar("A ⇒ B → C ↑ ↓ ñ") == "A => B -> C ^ v ñ"
