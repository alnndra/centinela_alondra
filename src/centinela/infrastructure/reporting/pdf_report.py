"""Reporte PDF de una compilación (§13), con ReportLab; los árboles se insertan con svglib.

Orden: portada → código fuente → tokens → gramática y derivación → árbol sintáctico →
tabla de símbolos y árbol semántico → diagnósticos → traducción T-SQL/Python → tiempos.
"""

from collections.abc import Callable, Sequence
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.graphics.shapes import Drawing
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import (
    Flowable,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from svglib.svglib import svg2rlg

from centinela.domain.resultado import CompilationResult
from centinela.infrastructure.reporting.fuentes import Fuentes, fuentes
from centinela.infrastructure.visualization import (
    GRAMATICA,
    render,
    svg_arbol_semantico,
    svg_arbol_sintactico,
)
from centinela.pipeline.servicios.puertos import DatosReporte

PROYECTO = "CENTINELA — compilador de reglas antifraude"
CURSO = "Trabajo Final de Compiladores (USIL)"
COLOR_BORDE = colors.HexColor(render.COLOR_BORDE)
COLOR_ERROR = colors.HexColor(render.COLOR_ERROR)
COLOR_NO_TERMINAL = colors.HexColor(render.COLOR_NO_TERMINAL)
_FONDO_CODIGO = colors.HexColor("#F5F7FA")
_MARGEN = 2 * cm
_ANCHO = A4[0] - 2 * _MARGEN
_ALTO_DIBUJO = A4[1] - 2 * _MARGEN - 3 * cm
_COLUMNAS_CODIGO = 100  # caracteres por línea con la fuente monoespaciada de 7,5 pt
_FASES = {
    "lexico": "Análisis léxico",
    "sintactico": "Análisis sintáctico",
    "ast": "Construcción del AST",
    "semantico": "Análisis semántico",
    "traduccion": "Traducción",
    "total": "Total",
}


class _Estilos:
    def __init__(self, f: Fuentes) -> None:
        self.f = f
        base = {"fontName": f.normal, "fontSize": 9.5, "leading": 13}
        self.titulo = ParagraphStyle(
            "titulo", fontName=f.negrita, fontSize=24, leading=30, textColor=COLOR_BORDE
        )
        self.subtitulo = ParagraphStyle("subtitulo", **{**base, "fontSize": 13, "leading": 18})
        self.seccion = ParagraphStyle(
            "seccion", fontName=f.negrita, fontSize=14, leading=18, textColor=COLOR_BORDE,
            spaceBefore=6, spaceAfter=8,
        )  # fmt: skip
        self.apartado = ParagraphStyle(
            "apartado", fontName=f.negrita, fontSize=11, leading=14, spaceBefore=8, spaceAfter=4
        )
        self.cuerpo = ParagraphStyle("cuerpo", **base)
        self.celda = ParagraphStyle("celda", **{**base, "fontSize": 8, "leading": 10})
        self.encabezado = ParagraphStyle(
            "encabezado", fontName=f.negrita, fontSize=8, leading=10, textColor=colors.white
        )
        self.codigo = ParagraphStyle(
            "codigo", fontName=f.mono, fontSize=7.5, leading=9.5, backColor=_FONDO_CODIGO,
            borderPadding=4, spaceBefore=4, spaceAfter=8,
        )  # fmt: skip
        self.formal = ParagraphStyle("formal", **{**base, "fontSize": 8.5, "leading": 11})

    def p(self, texto: str, estilo: ParagraphStyle | None = None) -> Paragraph:
        return Paragraph(escape(self.f.adaptar(texto)), estilo or self.cuerpo)

    def pre(self, texto: str, estilo: ParagraphStyle | None = None) -> Preformatted:
        return Preformatted(
            self.f.adaptar(texto), estilo or self.codigo,
            maxLineLength=_COLUMNAS_CODIGO, newLineChars="  ",
        )  # fmt: skip


# ---------------------------------------------------------------- piezas
def _tabla(
    e: _Estilos,
    encabezados: Sequence[str],
    filas: Sequence[Sequence[object]],
    anchos: Sequence[float],
) -> Table:
    datos = [[Paragraph(escape(h), e.encabezado) for h in encabezados]]
    datos += [[e.p(str(celda), e.celda) for celda in fila] for fila in filas]
    tabla = Table(datos, colWidths=[a * _ANCHO for a in anchos], repeatRows=1)
    tabla.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), COLOR_BORDE),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, COLOR_NO_TERMINAL]),
                ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#B4C0D3")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ]
        )
    )
    return tabla


def _dibujo(svg: str) -> Drawing:
    dibujo = svg2rlg(BytesIO(svg.encode("utf-8")))
    if dibujo is None:
        raise ValueError("No se pudo convertir el diagrama SVG.")
    escala = min(1.0, _ANCHO / dibujo.width, _ALTO_DIBUJO / dibujo.height)
    dibujo.width, dibujo.height = dibujo.width * escala, dibujo.height * escala
    dibujo.scale(escala, escala)
    return dibujo


def _sin_datos(e: _Estilos, motivo: str) -> Paragraph:
    return e.p(motivo, ParagraphStyle("aviso", parent=e.cuerpo, textColor=COLOR_ERROR))


# ---------------------------------------------------------------- secciones
def _portada(e: _Estilos, datos: DatosReporte) -> list[Flowable]:
    r = datos.resultado
    reglas = len(r.ast.reglas) if r.ast is not None else 0
    estado = "Compilación exitosa" if r.exitosa else f"Con errores ({len(r.errores)})"
    filas = [
        ("Proyecto", PROYECTO),
        ("Compilación N.º", datos.compilacion_id),
        ("Fecha", datos.fecha.strftime("%d/%m/%Y %H:%M UTC")),
        ("Usuario", datos.usuario),
        ("Estado", estado),
        ("Reglas", reglas),
        ("Tiempo total", f"{r.tiempos_ms.get('total', 0.0):.3f} ms"),
    ]
    return [
        Spacer(1, 5 * cm),
        Paragraph("Reporte de compilación", e.titulo),
        Spacer(1, 0.3 * cm),
        e.p(f"{PROYECTO} · {CURSO}", e.subtitulo),
        Spacer(1, 1.5 * cm),
        _tabla(e, ("Dato", "Valor"), filas, (0.3, 0.7)),
        PageBreak(),
    ]


def _codigo_fuente(e: _Estilos, r: CompilationResult) -> list[Flowable]:
    lineas = r.codigo_fuente.splitlines() or [""]
    numerado = "\n".join(f"{i:>3} │ {linea}" for i, linea in enumerate(lineas, start=1))
    return [Paragraph("1. Código fuente", e.seccion), e.pre(numerado)]


def _tokens(e: _Estilos, r: CompilationResult) -> list[Flowable]:
    filas = [(t.indice, t.lexema, t.token, t.linea, t.columna) for t in r.tokens]
    titulo = Paragraph("2. Análisis léxico: tabla de tokens", e.seccion)
    if not filas:
        return [titulo, _sin_datos(e, "No se reconocieron tokens.")]
    encabezados = ("#", "Lexema", "Token", "Línea", "Columna")
    return [titulo, _tabla(e, encabezados, filas, (0.08, 0.37, 0.31, 0.12, 0.12))]


def _gramatica(e: _Estilos, r: CompilationResult) -> list[Flowable]:
    piezas: list[Flowable] = [
        Paragraph("3. Análisis sintáctico: gramática y derivación", e.seccion),
        Paragraph("Gramática G = (V, T, P, S)", e.apartado),
        e.pre(GRAMATICA.a_texto(), ParagraphStyle("g", parent=e.codigo, fontName=e.f.normal)),
        Paragraph("Derivación más a la izquierda (primera regla)", e.apartado),
    ]
    if not r.derivacion:
        return [*piezas, _sin_datos(e, "No hay derivación: la regla tiene errores.")]
    return [*piezas, *(e.p(paso, e.formal) for paso in r.derivacion)]


def _arbol_sintactico(e: _Estilos, r: CompilationResult) -> list[Flowable]:
    titulo = Paragraph("4. Árbol sintáctico", e.seccion)
    if r.arbol_sintactico is None:
        return [PageBreak(), titulo, _sin_datos(e, "No hay árbol: la regla tiene errores.")]
    return [PageBreak(), titulo, _dibujo(svg_arbol_sintactico(r.arbol_sintactico))]


def _semantico(e: _Estilos, r: CompilationResult) -> list[Flowable]:
    usados = {t.lexema for t in r.tokens}
    filas = [
        (s.identificador, s.tipo.value, s.columna_sql, s.dominio.describir(),
         "Sí" if s.identificador in usados else "No")
        for s in r.tabla_simbolos
    ]  # fmt: skip
    piezas: list[Flowable] = [
        PageBreak(),
        Paragraph("5. Análisis semántico", e.seccion),
        Paragraph("Tabla de símbolos", e.apartado),
        _tabla(e, ("Campo", "Tipo", "Columna SQL", "Dominio", "Usado"), filas,
               (0.22, 0.14, 0.2, 0.32, 0.12)),
        Paragraph("Árbol semántico (tipo ↑ sintetizado, ↓ heredado)", e.apartado),
    ]  # fmt: skip
    if r.ast is None:
        return [*piezas, _sin_datos(e, "No hay AST: la regla tiene errores léxicos o sintácticos.")]
    return [*piezas, _dibujo(svg_arbol_semantico(r.ast))]


def _diagnosticos(e: _Estilos, r: CompilationResult) -> list[Flowable]:
    titulo = Paragraph("6. Diagnósticos", e.seccion)
    if not r.diagnosticos:
        return [titulo, e.p("La regla no tiene errores ni advertencias.")]
    filas = [
        (d.codigo, d.fase.value, d.severidad.value, f"{d.linea}:{d.columna}",
         f"{d.mensaje} {d.sugerencia or ''}".strip())
        for d in r.diagnosticos
    ]  # fmt: skip
    encabezados = ("Código", "Fase", "Severidad", "Lín:col", "Mensaje")
    return [titulo, _tabla(e, encabezados, filas, (0.1, 0.14, 0.14, 0.08, 0.54))]


def _traduccion(e: _Estilos, r: CompilationResult) -> list[Flowable]:
    piezas: list[Flowable] = [PageBreak(), Paragraph("7. Traducción", e.seccion)]
    if not r.traducciones:
        return [*piezas, _sin_datos(e, "No se generó traducción porque la regla tiene errores.")]
    for objetivo, nombre in (("sql", "T-SQL (SQL Server)"), ("python", "Python")):
        if objetivo in r.traducciones:
            piezas += [Paragraph(nombre, e.apartado), e.pre(r.traducciones[objetivo])]
    return piezas


def _tiempos(e: _Estilos, r: CompilationResult) -> list[Flowable]:
    filas = [(n, f"{r.tiempos_ms[c]:.3f}") for c, n in _FASES.items() if c in r.tiempos_ms]
    return [
        Paragraph("8. Métricas de tiempo", e.seccion),
        _tabla(e, ("Fase", "Tiempo (ms)"), filas, (0.6, 0.4)),
    ]


# ---------------------------------------------------------------- documento
def _pie(compilacion_id: int, f: Fuentes) -> Callable[[Canvas, SimpleDocTemplate], None]:
    def dibujar(canvas: Canvas, doc: SimpleDocTemplate) -> None:
        canvas.saveState()
        canvas.setFont(f.normal, 8)
        canvas.setFillColor(colors.grey)
        texto = f"CENTINELA · Compilación N.º {compilacion_id} · Página {doc.page}"
        canvas.drawRightString(A4[0] - _MARGEN, 1.2 * cm, texto)
        canvas.restoreState()

    return dibujar


def generar_pdf(datos: DatosReporte) -> bytes:
    """Implementa GeneradorReporte: devuelve el PDF de la compilación en bytes."""
    e = _Estilos(fuentes())
    r = datos.resultado
    secciones = (_codigo_fuente, _tokens, _gramatica, _arbol_sintactico, _semantico,
                 _diagnosticos, _traduccion, _tiempos)  # fmt: skip
    historia = _portada(e, datos) + [pieza for seccion in secciones for pieza in seccion(e, r)]
    salida = BytesIO()
    doc = SimpleDocTemplate(
        salida, pagesize=A4, leftMargin=_MARGEN, rightMargin=_MARGEN, topMargin=_MARGEN,
        bottomMargin=_MARGEN, title=f"Compilación {datos.compilacion_id}", author=datos.usuario,
        subject=PROYECTO, creator="CENTINELA",
    )  # fmt: skip
    pie = _pie(datos.compilacion_id, e.f)
    doc.build(historia, onFirstPage=pie, onLaterPages=pie)
    return salida.getvalue()
