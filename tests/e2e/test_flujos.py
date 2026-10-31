"""Flujos E2E de la interfaz (§14, RF1/RF8/RF10/RF11): escribir → compilar → SQL → proceso → PDF,
y el flujo de una regla con error semántico."""

import time
from pathlib import Path

import pytest
from pypdf import PdfReader
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support.ui import WebDriverWait

from .conftest import WEB

pytestmark = pytest.mark.e2e

VALIDA = "SI MONTO_TX > PROMEDIO_30D * 3 Y INTENTOS_1H >= 5 ENTONCES BLOQUEAR"
E02 = "SI PAIS_ORIGEN == 5000 ENTONCES BLOQUEAR"


def _esperar(driver: WebDriver, segundos: float = 30) -> WebDriverWait:
    return WebDriverWait(driver, segundos)


def _texto_editor(driver: WebDriver) -> str:
    texto = driver.execute_script(
        "return document.querySelector('.monaco-editor .view-lines').innerText"
    )
    return " ".join(str(texto).replace(" ", " ").split())


def _escribir_regla(driver: WebDriver, codigo: str) -> None:
    """Escribe en Monaco como lo haría el analista: borra todo y teclea la regla."""
    driver.get(WEB + "/")
    _esperar(driver).until(lambda d: d.find_elements(By.CSS_SELECTOR, ".monaco-editor .view-lines"))
    lineas = driver.find_element(By.CSS_SELECTOR, ".monaco-editor .view-lines")
    acciones = (
        ActionChains(driver)
        .click(lineas)
        .key_down(Keys.CONTROL)
        .send_keys("a")
        .key_up(Keys.CONTROL)
    )
    acciones.send_keys(Keys.DELETE).send_keys(codigo).perform()
    _esperar(driver, 10).until(lambda d: _texto_editor(d) == codigo)


def _estados_stepper(driver: WebDriver) -> list[str]:
    return [
        li.get_attribute("data-estado") or ""
        for li in driver.find_elements(By.CSS_SELECTOR, "[data-testid=stepper] li")
    ]


def _errores_de_consola(driver: WebDriver) -> list[str]:
    return [
        registro["message"]
        for registro in driver.get_log("browser")
        if registro["level"] == "SEVERE"
    ]


def test_regla_valida_de_la_escritura_al_pdf(navegador: WebDriver, descargas: Path) -> None:
    _escribir_regla(navegador, VALIDA)
    navegador.find_element(By.CSS_SELECTOR, "[data-testid=btn-compilar]").click()

    sql = _esperar(navegador).until(
        lambda d: d.find_element(By.CSS_SELECTOR, "[data-testid=codigo-sql]")
    )
    assert "CREATE OR ALTER VIEW dsl.v_decision_antifraude" in sql.text
    assert "THEN N'BLOQUEAR'" in sql.text
    assert _estados_stepper(navegador) == ["ok", "ok", "ok", "ok"]

    # proceso interno: tokens, árbol sintáctico y árbol semántico
    navegador.find_element(By.CSS_SELECTOR, "[data-testid=tab-lexico]").click()
    tokens = navegador.find_elements(By.CSS_SELECTOR, "[data-testid=tabla-tokens] tbody tr")
    # SI MONTO_TX > PROMEDIO_30D * 3 Y INTENTOS_1H >= 5 ENTONCES BLOQUEAR
    assert len(tokens) == 12
    for pestana, arbol in (
        ("tab-sintactico", "arbol-sintactico"),
        ("tab-semantico", "arbol-semantico"),
    ):
        navegador.find_element(By.CSS_SELECTOR, f"[data-testid={pestana}]").click()
        _esperar(navegador).until(
            lambda d, a=arbol: d.find_elements(By.CSS_SELECTOR, f"[data-testid={a}] svg g.node")
        )

    # reporte PDF descargado desde la interfaz
    navegador.find_element(By.CSS_SELECTOR, "[data-testid=btn-pdf]").click()
    pdfs = _esperar(navegador).until(
        lambda d: [p for p in descargas.glob("*.pdf") if not p.name.endswith(".crdownload")] or None
    )
    time.sleep(0.5)  # que Chrome termine de cerrar el archivo
    lector = PdfReader(pdfs[0])
    assert len(lector.pages) > 1
    assert "v_decision_antifraude" in "".join(p.extract_text() for p in lector.pages)
    assert _errores_de_consola(navegador) == []


def test_regla_con_error_semantico(navegador: WebDriver) -> None:
    _escribir_regla(navegador, E02)
    # la validación en vivo subraya el error antes de compilar
    _esperar(navegador).until(
        lambda d: d.find_elements(By.CSS_SELECTOR, ".monaco-editor .squiggly-error")
    )
    assert _estados_stepper(navegador)[:3] == ["ok", "ok", "error"]

    ActionChains(navegador).key_down(Keys.CONTROL).send_keys(Keys.ENTER).key_up(
        Keys.CONTROL
    ).perform()
    diagnosticos = _esperar(navegador).until(
        lambda d: next(
            (
                x
                for x in d.find_elements(By.CSS_SELECTOR, "[data-testid=diagnosticos]")
                if "SEM002" in x.text
            ),
            None,
        )
    )
    assert "PAIS_ORIGEN es un texto y no puede compararse con el número 5000" in diagnosticos.text
    assert not navegador.find_elements(By.CSS_SELECTOR, "[data-testid=codigo-sql]")
    assert not navegador.find_element(
        By.XPATH, "//button[contains(., 'Activar regla')]"
    ).is_enabled()
    assert _errores_de_consola(navegador) == []


@pytest.mark.parametrize(
    ("ruta", "titulo"),
    [
        ("/", "Compilar regla antifraude"),
        ("/proceso", "Proceso interno"),
        ("/lenguaje", "Lenguaje y gramática del DSL"),
        ("/reglas", "Reglas antifraude"),
        ("/simulacion", "Simulación de reglas activas"),
        ("/dashboard", "Dashboard"),
        ("/reportes", "Reportes PDF"),
    ],
)
def test_cada_pantalla_carga_sin_errores(navegador: WebDriver, ruta: str, titulo: str) -> None:
    navegador.get(WEB + ruta)
    encabezado = _esperar(navegador).until(lambda d: d.find_element(By.TAG_NAME, "h1"))
    assert encabezado.text.startswith(titulo)
    time.sleep(1)  # que terminen las consultas a la API
    assert _errores_de_consola(navegador) == []


def test_archivo_cnl_y_constructor_visual_generan_el_codigo(
    navegador: WebDriver, tmp_path: Path
) -> None:
    """RF8: el código llega al editor desde un archivo .cnl o desde los botones del constructor."""
    navegador.get(WEB + "/")
    _esperar(navegador).until(
        lambda d: d.find_elements(By.CSS_SELECTOR, ".monaco-editor .view-lines")
    )

    archivo = tmp_path / "regla.cnl"
    archivo.write_text(VALIDA, encoding="utf-8")
    navegador.find_element(By.CSS_SELECTOR, "[data-testid=input-archivo]").send_keys(str(archivo))
    _esperar(navegador, 10).until(lambda d: _texto_editor(d) == VALIDA)

    # constructor: vaciar el editor y armar «MONTO_TX ENTONCES BLOQUEAR» solo con botones
    _escribir_regla(navegador, "")
    barra = navegador.find_element(By.CSS_SELECTOR, "[role=toolbar]")
    barra.find_element(By.XPATH, ".//button[contains(., 'Campo')]").click()
    _esperar(navegador, 10).until(
        lambda d: d.find_element(By.XPATH, "//button[.//span[text()='MONTO_TX']]")
    ).click()
    barra.find_element(By.XPATH, ".//button[normalize-space()='BLOQUEAR']").click()
    _esperar(navegador, 10).until(lambda d: "MONTO_TX" in _texto_editor(d))
    assert "ENTONCES BLOQUEAR" in _texto_editor(navegador)
    assert _errores_de_consola(navegador) == []
