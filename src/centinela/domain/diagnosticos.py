"""Diagnósticos (§6) y catálogo de códigos con mensajes en lenguaje de negocio (RNF4)."""

from dataclasses import dataclass

from centinela.domain.tipos import Fase, Severidad


@dataclass(frozen=True)
class Diagnostico:
    codigo: str  # LEX001 | LEX002 | SIN001..SIN003 | SEM001..SEM010
    fase: Fase
    severidad: Severidad
    linea: int  # base 1
    columna: int  # base 0
    mensaje: str
    sugerencia: str | None = None
    detalle_tecnico: str | None = None  # mensaje crudo de ANTLR; nunca se muestra al analista

    @property
    def es_error(self) -> bool:
        return self.severidad is Severidad.ERROR

    def formato(self) -> str:
        """Texto para el analista: 'Línea 1, columna 17: <mensaje> <sugerencia>'."""
        texto = f"Línea {self.linea}, columna {self.columna}: {self.mensaje}"
        return f"{texto} {self.sugerencia}" if self.sugerencia else texto


@dataclass(frozen=True)
class Plantilla:
    fase: Fase
    severidad: Severidad
    mensaje: str
    sugerencia: str | None = None


_L, _S, _M = Fase.LEXICO, Fase.SINTACTICO, Fase.SEMANTICO
_E, _A = Severidad.ERROR, Severidad.ADVERTENCIA

CATALOGO_DIAGNOSTICOS: dict[str, Plantilla] = {
    "LEX001": Plantilla(
        _L,
        _E,
        "el símbolo '{simbolo}' no pertenece al lenguaje.",
        "Elimínelo o escríbalo entre comillas.",
    ),
    "LEX002": Plantilla(_L, _E, "falta cerrar el texto con una comilla simple (')."),
    "SIN001": Plantilla(
        _S, _E, "no se esperaba {encontrado} en este punto.", "Se esperaba {esperado}."
    ),
    "SIN002": Plantilla(_S, _E, "la regla debe terminar con BLOQUEAR, PERMITIR o REVISAR."),
    "SIN003": Plantilla(
        _S, _E, "falta cerrar el {delimitador} abierto en la columna {columna_apertura}."
    ),
    "SEM001": Plantilla(
        _M,
        _E,
        "el campo {identificador} no existe en el catálogo de la transacción.",
        "Revise el nombre o elija uno de los campos disponibles.",
    ),
    "SEM002": Plantilla(
        _M,
        _E,
        "{izq} es {tipo_izq} y no puede compararse con {der}.",
        "Compare valores del mismo tipo: número con número, texto con texto.",
    ),
    "SEM003": Plantilla(
        _M,
        _E,
        "el operador '{operador}' solo se aplica a números y {operando} es {tipo}.",
        "Para comparar textos use == o !=.",
    ),
    "SEM004": Plantilla(
        _M,
        _E,
        "el operador '{operador}' solo se aplica a números y {operando} es {tipo}.",
        "Use solo campos o valores numéricos en las operaciones.",
    ),
    "SEM005": Plantilla(
        _M,
        _E,
        "el elemento {elemento} de la lista no es del mismo tipo que {campo}.",
        "Todos los elementos de la lista deben ser del tipo de {campo}.",
    ),
    "SEM006": Plantilla(
        _M, _E, "no se puede dividir entre cero.", "Use un divisor distinto de cero."
    ),
    "SEM007": Plantilla(
        _M,
        _E,
        "el valor {valor} no es válido para {campo}: se espera {dominio}.",
        "Use un valor dentro del dominio del campo.",
    ),
    "SEM008": Plantilla(
        _M,
        _E,
        "ya existe una regla llamada {nombre} en este programa.",
        "Use un nombre distinto para cada regla.",
    ),
    "SEM009": Plantilla(
        _M,
        _A,
        "la condición sobre {campo} nunca se cumple.",
        "Revise los límites de la condición.",
    ),
    "SEM010": Plantilla(
        _M,
        _A,
        "las reglas {nombre_a} y {nombre_b} tienen la misma prioridad ({prioridad}) "
        "pero acciones distintas.",
        "Asigne prioridades distintas para que el orden de evaluación sea claro.",
    ),
}

# Redacciones específicas de un mismo código (el código no cambia): clave "CODIGO:variante".
VARIANTES_DIAGNOSTICOS: dict[str, Plantilla] = {
    "SIN001:inicio": Plantilla(_S, _E, "la regla debe comenzar con SI o con REGLA 'nombre':."),
}


def crear(
    codigo: str,
    linea: int,
    columna: int,
    *,
    variante: str | None = None,
    detalle_tecnico: str | None = None,
    **datos: object,
) -> Diagnostico:
    """Construye un Diagnostico rellenando la plantilla del código con ``datos``."""
    if variante is None:
        plantilla = CATALOGO_DIAGNOSTICOS[codigo]
    else:
        plantilla = VARIANTES_DIAGNOSTICOS[f"{codigo}:{variante}"]
    sugerencia = plantilla.sugerencia.format(**datos) if plantilla.sugerencia else None
    return Diagnostico(
        codigo=codigo,
        fase=plantilla.fase,
        severidad=plantilla.severidad,
        linea=linea,
        columna=columna,
        mensaje=plantilla.mensaje.format(**datos),
        sugerencia=sugerencia,
        detalle_tecnico=detalle_tecnico,
    )
