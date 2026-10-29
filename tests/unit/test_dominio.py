"""Tipos, AST, diagnósticos, catálogo y resultado del dominio."""

import pytest

from centinela.domain import catalogo
from centinela.domain.ast import (
    Comparacion,
    Identificador,
    Lista,
    Literal,
    Negacion,
    OpAritmetico,
    OpLogico,
    Pertenencia,
    Programa,
    Regla,
    Visitor,
    recorrer,
)
from centinela.domain.diagnosticos import CATALOGO_DIAGNOSTICOS, crear
from centinela.domain.resultado import CompilationResult, NodoArbol
from centinela.domain.tipos import (
    Abierto,
    Accion,
    Enumeracion,
    Fase,
    Posicion,
    RangoNumerico,
    Severidad,
    TipoDato,
)

P = Posicion(1, 0)


def _regla_referencia() -> Regla:
    condicion = OpLogico(
        "Y",
        Comparacion(
            ">",
            Identificador("MONTO_TX", pos=P),
            OpAritmetico(
                "*", Identificador("PROMEDIO_30D", pos=P), Literal(3, "NUMERO", pos=P), pos=P
            ),
            pos=P,
        ),
        Pertenencia(
            Identificador("PAIS_ORIGEN", pos=P),
            Lista([Literal("VE", "CADENA", pos=P), Literal("NG", "CADENA", pos=P)], pos=P),
            pos=P,
        ),
        pos=P,
    )
    return Regla("Monto atipico extranjero", 1, condicion, Accion.BLOQUEAR, pos=P)


# ---------------------------------------------------------------- tipos
def test_acciones_ordenadas_por_severidad() -> None:
    orden = sorted(Accion, key=lambda a: a.rango)
    assert orden == [Accion.BLOQUEAR, Accion.REVISAR, Accion.PERMITIR]


def test_rango_numerico() -> None:
    horas = RangoNumerico(0, 23)
    assert horas.contiene(23)
    assert not horas.contiene(25)
    assert not horas.contiene("5")
    assert not horas.contiene(True)
    assert RangoNumerico(min=0).contiene(10**9)
    assert horas.describir() == "entre 0 y 23"
    assert RangoNumerico(min=0).describir() == "mayor o igual a 0"
    assert RangoNumerico().describir() == "sin límite"


def test_enumeracion_distingue_tipos() -> None:
    canal = Enumeracion(("WEB", "APP"))
    assert canal.contiene("WEB")
    assert not canal.contiene("FAX")
    booleano = Enumeracion((True, False))
    assert booleano.contiene(True)
    assert not booleano.contiene(1)
    assert canal.describir() == "uno de 'WEB', 'APP'"
    assert booleano.describir() == "uno de VERDADERO, FALSO"


def test_dominio_abierto_acepta_todo() -> None:
    assert Abierto().contiene("ALTO_RIESGO")
    assert Abierto().describir() == "abierto"


# ---------------------------------------------------------------- AST
def test_recorrer_en_preorden_y_tipo_mutable() -> None:
    regla = _regla_referencia()
    nombres = [type(n).__name__ for n in recorrer(Programa([regla], pos=P))]
    assert nombres == [
        "Programa", "Regla", "OpLogico", "Comparacion", "Identificador", "OpAritmetico",
        "Identificador", "Literal", "Pertenencia", "Identificador", "Lista", "Literal", "Literal",
    ]  # fmt: skip
    assert regla.condicion.tipo is None
    regla.condicion.tipo = TipoDato.BOOLEANO
    assert regla.condicion.tipo is TipoDato.BOOLEANO


def test_negacion_y_lista_con_tipo_esperado() -> None:
    lista = Lista([], pos=P, tipo_esperado=TipoDato.CADENA)
    assert lista.tipo_esperado is TipoDato.CADENA
    assert Negacion(Identificador("ES_TARJETA_NUEVA", pos=P), pos=P).hijos()


class _ContarIdentificadores(Visitor[int]):
    def visitar_generico(self, nodo: object) -> int:
        return sum(self.visitar(h) for h in nodo.hijos())  # type: ignore[attr-defined]

    def visitar_Identificador(self, nodo: Identificador) -> int:  # noqa: N802
        return 1


def test_visitor_despacha_por_nombre_de_clase() -> None:
    assert _ContarIdentificadores().visitar(_regla_referencia()) == 3


def test_visitor_sin_metodo_falla() -> None:
    with pytest.raises(NotImplementedError, match="visitar_Literal"):
        Visitor[int]().visitar(Literal(1, "NUMERO", pos=P))


# ---------------------------------------------------------------- diagnósticos
def test_lex001_reproduce_el_mensaje_del_tf() -> None:
    d = crear("LEX001", 1, 17, simbolo="$")
    assert d.fase is Fase.LEXICO
    assert d.formato() == (
        "Línea 1, columna 17: el símbolo '$' no pertenece al lenguaje. "
        "Elimínelo o escríbalo entre comillas."
    )


def test_mensajes_del_tf() -> None:
    assert crear("LEX002", 2, 20).formato() == (
        "Línea 2, columna 20: falta cerrar el texto con una comilla simple (')."
    )
    assert crear("SIN002", 1, 27).formato() == (
        "Línea 1, columna 27: la regla debe terminar con BLOQUEAR, PERMITIR o REVISAR."
    )
    assert crear("SIN003", 1, 21, delimitador="paréntesis", columna_apertura=3).formato() == (
        "Línea 1, columna 21: falta cerrar el paréntesis abierto en la columna 3."
    )
    sem002 = crear("SEM002", 1, 3, izq="PAIS_ORIGEN", tipo_izq="un texto", der="el número 5000")
    assert sem002.mensaje == "PAIS_ORIGEN es un texto y no puede compararse con el número 5000."


def test_catalogo_cubre_todos_los_codigos() -> None:
    esperados = {"LEX001", "LEX002", "SIN001", "SIN002", "SIN003"} | {
        f"SEM{n:03d}" for n in range(1, 11)
    }
    assert set(CATALOGO_DIAGNOSTICOS) == esperados


def test_advertencias_son_sem009_y_sem010() -> None:
    advertencias = {
        c for c, p in CATALOGO_DIAGNOSTICOS.items() if p.severidad is Severidad.ADVERTENCIA
    }
    assert advertencias == {"SEM009", "SEM010"}


def test_detalle_tecnico_no_aparece_en_el_texto_al_analista() -> None:
    d = crear(
        "SIN001", 1, 0, encontrado="'MONTO_TX'", esperado="SI", detalle_tecnico="mismatched input"
    )
    assert d.detalle_tecnico not in d.formato()
    assert d.es_error


# ---------------------------------------------------------------- catálogo
def test_catalogo_tiene_los_diez_campos() -> None:
    assert [c.identificador for c in catalogo.CATALOGO] == [
        "MONTO_TX", "PROMEDIO_30D", "MONEDA", "PAIS_ORIGEN", "CANAL", "HORA_TX",
        "INTENTOS_1H", "SCORE_DISPOSITIVO", "ES_TARJETA_NUEVA", "ES_INTERNACIONAL",
    ]  # fmt: skip


def test_buscar_campo() -> None:
    hora = catalogo.buscar("HORA_TX")
    assert hora is not None
    assert hora.tipo is TipoDato.NUMERICO
    assert hora.columna_sql == "hora_tx"
    assert hora.dominio.contiene(23)
    assert not hora.dominio.contiene(25)
    assert catalogo.buscar("MONTO_TOTAL") is None


# ---------------------------------------------------------------- resultado
def test_compilation_result_separa_errores_de_advertencias() -> None:
    resultado = CompilationResult("SI ...")
    resultado.diagnosticos = [
        crear("SEM001", 1, 3, identificador="X"),
        crear("SEM009", 1, 0, campo="X"),
    ]
    assert [d.codigo for d in resultado.errores] == ["SEM001"]
    assert [d.codigo for d in resultado.advertencias] == ["SEM009"]
    assert not resultado.exitosa


def test_nodo_arbol_hoja() -> None:
    assert NodoArbol("IDENTIFICADOR", "MONTO_TX").es_hoja
    assert not NodoArbol("REGLA", hijos=[NodoArbol("SI", "SI")]).es_hoja


def test_variante_de_inicio_de_regla_usa_el_mensaje_del_tf() -> None:
    d = crear("SIN001", 1, 0, variante="inicio")
    assert d.codigo == "SIN001"
    assert d.formato() == "Línea 1, columna 0: la regla debe comenzar con SI o con REGLA 'nombre':."
