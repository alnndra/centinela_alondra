"""Fuentes TrueType para el PDF con los símbolos del TF (↑ ↓ → ⇒).

Las fuentes estándar de ReportLab solo cubren Latin-1, así que se registra la primera familia
disponible (DejaVu en Linux/Docker, Segoe UI Symbol en Windows, Vera de ReportLab como último
recurso). La misma fuente se asigna a la familia de Graphviz para que svglib dibuje los árboles
con sus flechas.
"""

import os
from dataclasses import dataclass
from functools import cache
from pathlib import Path

import reportlab
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont, TTFontFile
from svglib.fonts import register_font

from centinela.infrastructure.visualization.render import FUENTE

# Si la fuente elegida no tiene un símbolo se escribe su equivalente ASCII.
_SUSTITUTOS = {"⇒": "=>", "→": "->", "↑": "^", "↓": "v"}

_WINDOWS = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
_DEJAVU = Path("/usr/share/fonts/truetype/dejavu")
_VERA = Path(reportlab.__file__).parent / "fonts"

# (normal, negrita, monoespaciada) en orden de preferencia
_FAMILIAS: tuple[tuple[Path, Path, Path | None], ...] = (
    (_DEJAVU / "DejaVuSans.ttf", _DEJAVU / "DejaVuSans-Bold.ttf", _DEJAVU / "DejaVuSansMono.ttf"),
    (_WINDOWS / "seguisym.ttf", _WINDOWS / "segoeuib.ttf", _WINDOWS / "consola.ttf"),
    (_VERA / "Vera.ttf", _VERA / "VeraBd.ttf", None),
)


@dataclass(frozen=True)
class Fuentes:
    normal: str
    negrita: str
    mono: str
    glifos: frozenset[int]

    def adaptar(self, texto: str) -> str:
        for simbolo, ascii_ in _SUSTITUTOS.items():
            if ord(simbolo) not in self.glifos:
                texto = texto.replace(simbolo, ascii_)
        return texto


def _registrar(nombre: str, ruta: Path) -> str:
    pdfmetrics.registerFont(TTFont(nombre, str(ruta)))
    return nombre


@cache
def fuentes() -> Fuentes:
    normal, negrita, mono = next(f for f in _FAMILIAS if f[0].is_file() and f[1].is_file())
    register_font(FUENTE, str(normal))
    return Fuentes(
        normal=_registrar("Centinela", normal),
        negrita=_registrar("Centinela-Negrita", negrita),
        mono=_registrar("Centinela-Mono", mono) if mono and mono.is_file() else "Courier",
        glifos=frozenset(TTFontFile(str(normal)).charToGlyph),
    )
