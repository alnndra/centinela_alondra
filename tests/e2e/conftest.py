"""Selenium (Chrome sin ventana) contra el front y la API ya levantados.

URLs configurables con CENTINELA_WEB_URL (por defecto http://localhost:5173) y
CENTINELA_API_URL (por defecto http://127.0.0.1:8000/api/v1). Ejecutar con `pytest -m e2e`."""

import os
import urllib.request
from collections.abc import Iterator
from pathlib import Path

import pytest
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.remote.webdriver import WebDriver

WEB = os.environ.get("CENTINELA_WEB_URL", "http://localhost:5173").rstrip("/")
API = os.environ.get("CENTINELA_API_URL", "http://127.0.0.1:8000/api/v1").rstrip("/")


def _responde(url: str) -> bool:
    try:
        with urllib.request.urlopen(url, timeout=5) as r:
            return r.status == 200
    except OSError:
        return False


@pytest.fixture(scope="session", autouse=True)
def servicios_levantados() -> None:
    faltan = [n for n, u in (("API", f"{API}/salud"), ("front", WEB)) if not _responde(u)]
    if faltan:
        pytest.fail(f"Levanta {' y '.join(faltan)} antes de las pruebas E2E ({API}, {WEB}).")


@pytest.fixture
def descargas(tmp_path: Path) -> Path:
    carpeta = tmp_path / "descargas"
    carpeta.mkdir()
    return carpeta


@pytest.fixture
def navegador(descargas: Path) -> Iterator[WebDriver]:
    opciones = Options()
    for argumento in ("--headless=new", "--window-size=1440,1300", "--force-device-scale-factor=1"):
        opciones.add_argument(argumento)
    opciones.add_experimental_option(
        "prefs",
        {"download.default_directory": str(descargas), "download.prompt_for_download": False},
    )
    opciones.set_capability("goog:loggingPrefs", {"browser": "ALL"})
    driver = webdriver.Chrome(options=opciones)
    try:
        driver.get(WEB + "/")
        # sesión limpia y tema claro: cada prueba empieza igual
        driver.execute_script(
            "sessionStorage.clear();"
            "localStorage.setItem('centinela-tema',"
            " JSON.stringify({state: {tema: 'claro'}, version: 0}));"
            # el acceso de demostración (login) ya está superado
            "sessionStorage.setItem('centinela-sesion',"
            " JSON.stringify({state: {usuario: 'hectorOding'}, version: 0}));"
        )
        driver.get(WEB + "/")  # recarga para que el front lea la sesión
        yield driver
    finally:
        driver.quit()
