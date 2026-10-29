"""Graphviz: localiza ``dot``, escapa texto DOT y convierte DOT a SVG.

El instalador de Windows no agrega Graphviz al PATH de las terminales ya abiertas, así que si
``dot`` no se encuentra se prueban las carpetas de instalación habituales.
"""

import os
import shutil
from pathlib import Path

import graphviz

# Paleta de los diagramas del TF (docs/DISENO_UI.md)
COLOR_BORDE = "#1F3864"
COLOR_NO_TERMINAL = "#D9E2F3"
COLOR_OPERACION = "#FCE4D6"
COLOR_SALIDA = "#E2EFDA"
COLOR_ERROR = "#C00000"
COLOR_ERROR_FONDO = "#FDECEC"
FUENTE = "Arial"


class GraphvizNoDisponibleError(RuntimeError):
    """No se encontró el ejecutable ``dot``."""


def _carpetas_candidatas() -> list[Path]:
    bases = [os.environ.get("PROGRAMFILES"), os.environ.get("PROGRAMFILES(X86)")]
    carpetas = [Path(base) / "Graphviz" / "bin" for base in bases if base]
    carpetas += [Path("/usr/bin"), Path("/usr/local/bin"), Path("/opt/homebrew/bin")]
    return carpetas


def asegurar_graphviz() -> str:
    """Ruta de ``dot``; si no está en el PATH, agrega su carpeta de instalación a este proceso."""
    if ruta := shutil.which("dot"):
        return ruta
    for carpeta in _carpetas_candidatas():
        if any((carpeta / nombre).is_file() for nombre in ("dot.exe", "dot")):
            os.environ["PATH"] = f"{carpeta}{os.pathsep}{os.environ.get('PATH', '')}"
            if ruta := shutil.which("dot"):
                return ruta
    raise GraphvizNoDisponibleError(
        "No se encontró Graphviz (dot). Instálelo con 'winget install Graphviz.Graphviz' "
        "y abra una terminal nueva."
    )


def a_svg(dot: str) -> str:
    asegurar_graphviz()
    svg: str = graphviz.Source(dot).pipe(format="svg", encoding="utf-8")
    return svg


def esc(texto: str) -> str:
    """Texto seguro dentro de una cadena entre comillas de DOT (el \\n se conserva como salto)."""
    return texto.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def atributos(**valores: str | int | float) -> str:
    return ", ".join(f'{clave}="{esc(str(valor))}"' for clave, valor in valores.items())
