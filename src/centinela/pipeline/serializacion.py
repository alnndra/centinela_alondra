"""CompilationResult -> diccionario JSON (lo consumen la CLI --json y, después, la API)."""

from typing import Any

from centinela.backend.json_gen import SerializadorAst
from centinela.domain.catalogo import CampoCatalogo
from centinela.domain.diagnosticos import Diagnostico
from centinela.domain.resultado import CompilationResult, NodoArbol, TokenInfo

Json = dict[str, Any]


def _token(t: TokenInfo) -> Json:
    return {
        "indice": t.indice,
        "lexema": t.lexema,
        "token": t.token,
        "linea": t.linea,
        "columna": t.columna,
    }


def _arbol(nodo: NodoArbol) -> Json:
    return {"nombre": nodo.nombre, "lexema": nodo.lexema, "hijos": [_arbol(h) for h in nodo.hijos]}


def _simbolo(campo: CampoCatalogo) -> Json:
    return {
        "identificador": campo.identificador,
        "tipo": campo.tipo.value,
        "columna_sql": campo.columna_sql,
        "dominio": campo.dominio.describir(),
        "descripcion": campo.descripcion,
    }


def _diagnostico(d: Diagnostico) -> Json:
    return {
        "codigo": d.codigo,
        "fase": d.fase.value,
        "severidad": d.severidad.value,
        "linea": d.linea,
        "columna": d.columna,
        "mensaje": d.mensaje,
        "sugerencia": d.sugerencia,
        "detalle_tecnico": d.detalle_tecnico,
    }


def a_dict(resultado: CompilationResult) -> Json:
    return {
        "codigo_fuente": resultado.codigo_fuente,
        "exitosa": resultado.exitosa,
        "tokens": [_token(t) for t in resultado.tokens],
        "arbol_sintactico": _arbol(resultado.arbol_sintactico)
        if resultado.arbol_sintactico
        else None,
        "derivacion": resultado.derivacion,
        "ast": SerializadorAst().visitar(resultado.ast) if resultado.ast is not None else None,
        "tabla_simbolos": [_simbolo(c) for c in resultado.tabla_simbolos],
        "diagnosticos": [_diagnostico(d) for d in resultado.diagnosticos],
        "traducciones": resultado.traducciones,
        "tiempos_ms": resultado.tiempos_ms,
    }
