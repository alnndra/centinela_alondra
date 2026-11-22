"""CLI de CENTINELA (Typer).

  centinela compilar <archivo.cnl> [--objetivo sql|python|json] [--tokens] [--json]
  centinela automata <id> [--simular CADENA]
  centinela migrar
  centinela sembrar

Códigos de salida: 0 correcto · 1 la regla tiene errores / la cadena se rechaza · 2 uso inválido.
"""

import contextlib
import json
import sys
from enum import StrEnum
from pathlib import Path
from typing import Annotated

import typer

from centinela.cli import formato
from centinela.config import obtener_configuracion
from centinela.domain.automata import AUTOMATAS, obtener
from centinela.infrastructure.composicion import crear_compilador
from centinela.infrastructure.db.migraciones import aplicar_migraciones
from centinela.infrastructure.db.repositories import UnidadDeTrabajoSql
from centinela.infrastructure.db.session import crear_motor, fabrica_sesiones
from centinela.pipeline.serializacion import a_dict
from centinela.pipeline.servicios.demo import sembrar_demo
from centinela.pipeline.servicios.reglas import ServicioReglas
from centinela.pipeline.servicios.simulacion import ServicioSimulacion
from centinela.semantic.symbol_table import TablaSimbolos

app = typer.Typer(
    help="CENTINELA: compilador de reglas antifraude (DSL .cnl → T-SQL, Python y JSON).",
    no_args_is_help=True,
    add_completion=False,
)


class Objetivo(StrEnum):
    sql = "sql"
    python = "python"
    json = "json"


def _salir(mensaje: str, codigo: int = 2) -> typer.Exit:
    typer.echo(mensaje, err=True)
    return typer.Exit(codigo)


def _preparar_consola() -> None:
    """La consola de Windows usa cp1252 por defecto y no puede escribir ε, δ o →.

    Se ejecuta al importar el módulo: un callback de Typer llegaría tarde para --help."""
    for flujo in (sys.stdout, sys.stderr):
        with contextlib.suppress(AttributeError, ValueError):
            flujo.reconfigure(encoding="utf-8", errors="replace")  # type: ignore[union-attr]


_preparar_consola()


def _leer(archivo: Path) -> str:
    try:
        return archivo.read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        raise _salir(f"No se encontró el archivo '{archivo}'.") from None
    except (OSError, UnicodeDecodeError) as error:
        raise _salir(f"No se pudo leer '{archivo}' como texto UTF-8: {error}") from None


@app.command()
def compilar(
    archivo: Annotated[Path, typer.Argument(help="Archivo con las reglas (.cnl).")],
    objetivo: Annotated[Objetivo, typer.Option(help="Código a mostrar.")] = Objetivo.sql,
    tokens: Annotated[bool, typer.Option("--tokens", help="Muestra la tabla de tokens.")] = False,
    como_json: Annotated[
        bool, typer.Option("--json", help="Imprime el resultado completo en JSON.")
    ] = False,
) -> None:
    """Compila un archivo de reglas y muestra la traducción o los errores."""
    resultado = crear_compilador().compilar(_leer(archivo), [objetivo.value], archivo.name)
    if como_json:
        typer.echo(json.dumps(a_dict(resultado), ensure_ascii=False, indent=2))
    else:
        if tokens:
            typer.echo(formato.tabla_tokens(resultado.tokens))
            typer.echo()
        for diagnostico in resultado.diagnosticos:
            typer.echo(formato.linea_diagnostico(diagnostico), err=True)
        if resultado.exitosa:
            typer.echo(resultado.traducciones[objetivo.value], nl=False)
    if not resultado.exitosa:
        raise typer.Exit(1)


@app.command()
def automata(
    identificador: Annotated[
        str, typer.Argument(metavar="ID", help=f"Uno de: {', '.join(AUTOMATAS)}.")
    ],
    simular: Annotated[
        str | None, typer.Option(help="Cadena a recorrer paso a paso en el AFD.")
    ] = None,
) -> None:
    """Muestra un autómata (ER, AFND, AFD y tabla δ) y, si se pide, simula una cadena."""
    try:
        definicion = obtener(identificador)
    except KeyError as error:
        raise _salir(str(error.args[0])) from None
    typer.echo(formato.describir_automata(definicion))
    if simular is not None:
        resultado = definicion.afd.simular(simular)
        typer.echo()
        typer.echo(formato.describir_simulacion(definicion.afd, resultado))
        if not resultado.aceptada:
            raise typer.Exit(1)


@app.command()
def migrar() -> None:
    """Crea la base si falta y aplica las migraciones (tablas, esquema dsl y catálogo de campos)."""
    aplicar_migraciones(obtener_configuracion().url_bd)
    typer.echo("La base de datos está al día.")


@app.command()
def sembrar() -> None:
    """Carga las reglas de demostración y una simulación si la base está vacía."""
    motor = crear_motor(obtener_configuracion().url_bd)
    with fabrica_sesiones(motor)() as sesion:
        uow = UnidadDeTrabajoSql(sesion)
        reglas = ServicioReglas(uow, crear_compilador(TablaSimbolos(uow.catalogo.campos())))
        resumen = sembrar_demo(reglas, ServicioSimulacion(uow, reglas))
    if resumen is None:
        typer.echo("La base ya tiene datos: no se cargó la demostración.")
    else:
        typer.echo(
            f"Demostración cargada: {resumen.reglas_activas} reglas activas y "
            f"{resumen.n_transacciones} transacciones simuladas."
        )


if __name__ == "__main__":
    app()
