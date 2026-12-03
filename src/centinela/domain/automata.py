"""Autómatas finitos como datos (§3.3): AFND con ε, subconjuntos, tabla δ y simulación.

El alfabeto de cada autómata se particiona en *clases de símbolos* disjuntas (p. ej. letra,
dígito, otro). Las transiciones se etiquetan con el nombre de la clase, así la construcción de
subconjuntos es correcta aunque dos expresiones se solapen ([A-Z_] y [A-Z0-9_]).

Convención de los AFD del TF: un estado que no es de aceptación envía a ``qe`` todo símbolo sin
transición; un estado de aceptación deja esas celdas indefinidas (el lexer emite el token y no
consume el símbolo: lookahead).
"""

from collections import deque
from dataclasses import dataclass
from typing import Literal

from centinela.domain.categorias import CATEGORIAS, CategoriaLexica

EPSILON = "ε"
ERROR = "qe"


@dataclass(frozen=True)
class ClaseSimbolo:
    nombre: str
    etiqueta: str
    rangos: tuple[tuple[str, str], ...] = ()
    resto: bool = False  # clase comodín: todo símbolo que no esté en otra clase

    def contiene(self, caracter: str) -> bool:
        return any(inf <= caracter <= sup for inf, sup in self.rangos)

    @property
    def simbolos(self) -> str:
        """Los símbolos como en la hoja del curso: «a, b, c, …, z», «0, 1, 2, …, 9», «.», «otro»."""
        if self.resto:
            return "otro"
        return ", ".join(_rango_visible(inf, sup) for inf, sup in self.rangos)


def _rango_visible(inf: str, sup: str) -> str:
    caracteres = [chr(c) for c in range(ord(inf), ord(sup) + 1)]
    if len(caracteres) > 4:
        caracteres = [*caracteres[:3], "…", caracteres[-1]]
    return ", ".join(_visible(c) for c in caracteres)


def _visible(caracter: str) -> str:
    return {"\n": "\\n", "\r": "\\r", "\t": "\\t"}.get(caracter, caracter)


@dataclass(frozen=True)
class Transicion:
    origen: str
    simbolo: str  # nombre de ClaseSimbolo o EPSILON
    destino: str


@dataclass(frozen=True)
class PasoSimulacion:
    desde: str
    caracter: str
    clase: str
    hacia: str | None  # None: la transición no está definida


@dataclass(frozen=True)
class ResultadoSimulacion:
    cadena: str
    aceptada: bool
    estados: tuple[str, ...]  # estados visitados, empezando por el inicial
    pasos: tuple[PasoSimulacion, ...]
    motivo: str


@dataclass(frozen=True)
class TablaTransicion:
    """δ(q, σ): una fila por estado y una columna por clase; None = no definida (—)."""

    columnas: tuple[str, ...]
    filas: dict[str, tuple[str | None, ...]]


@dataclass(frozen=True)
class Automata:
    nombre: str
    er: str
    estados: tuple[str, ...]
    inicial: str
    aceptacion: frozenset[str]
    transiciones: tuple[Transicion, ...]
    tipo: Literal["AFND", "AFD"]
    clases: tuple[ClaseSimbolo, ...] = ()

    # ------------------------------------------------------------ alfabeto
    def clase_de(self, caracter: str) -> str:
        resto: str | None = None
        for clase in self.clases:
            if clase.resto:
                resto = clase.nombre
            elif clase.contiene(caracter):
                return clase.nombre
        if resto is None:
            raise ValueError(
                f"El símbolo {caracter!r} no pertenece a ninguna clase de {self.nombre}"
            )
        return resto

    def tipo_estado(self, estado: str) -> str:
        """Rol del estado en la tabla de transición: Inicial, Aceptación, Error o Intermedio."""
        if estado == self.inicial and estado in self.aceptacion:
            return "Inicial, aceptación"
        if estado == self.inicial:
            return "Inicial"
        if estado in self.aceptacion:
            return "Aceptación"
        return "Error" if estado == ERROR else "Intermedio"

    # ------------------------------------------------------------ movimientos
    def destinos(self, estado: str, simbolo: str) -> frozenset[str]:
        return frozenset(
            t.destino for t in self.transiciones if t.origen == estado and t.simbolo == simbolo
        )

    def cierre_epsilon(self, estados: frozenset[str]) -> frozenset[str]:
        cierre = set(estados)
        pendientes = list(estados)
        while pendientes:
            for destino in self.destinos(pendientes.pop(), EPSILON):
                if destino not in cierre:
                    cierre.add(destino)
                    pendientes.append(destino)
        return frozenset(cierre)

    def mover(self, estados: frozenset[str], clase: str) -> frozenset[str]:
        return frozenset(d for estado in estados for d in self.destinos(estado, clase))

    # ------------------------------------------------------------ tabla δ y simulación
    def _delta(self) -> dict[tuple[str, str], str]:
        if self.tipo != "AFD":
            raise ValueError("Solo un AFD tiene función de transición δ determinista")
        return {(t.origen, t.simbolo): t.destino for t in self.transiciones}

    def tabla_transicion(self) -> TablaTransicion:
        delta = self._delta()
        columnas = tuple(c.nombre for c in self.clases)
        filas = {e: tuple(delta.get((e, c)) for c in columnas) for e in self.estados}
        return TablaTransicion(columnas, filas)

    def simular(self, cadena: str) -> ResultadoSimulacion:
        """Recorre la cadena completa; acepta si termina en un estado de aceptación."""
        delta = self._delta()
        estado = self.inicial
        visitados = [estado]
        pasos: list[PasoSimulacion] = []
        for caracter in cadena:
            clase = self.clase_de(caracter)
            destino = delta.get((estado, clase))
            pasos.append(PasoSimulacion(estado, caracter, clase, destino))
            if destino is None:
                motivo = f"desde {estado} no hay transición con {caracter!r} ({clase})"
                return ResultadoSimulacion(cadena, False, tuple(visitados), tuple(pasos), motivo)
            estado = destino
            visitados.append(estado)
            if estado == ERROR:
                motivo = f"el símbolo {caracter!r} lleva al estado de error"
                return ResultadoSimulacion(cadena, False, tuple(visitados), tuple(pasos), motivo)
        aceptada = estado in self.aceptacion
        motivo = (
            f"la cadena termina en {estado}, estado de aceptación"
            if aceptada
            else f"la cadena termina en {estado}, que no es de aceptación"
        )
        return ResultadoSimulacion(cadena, aceptada, tuple(visitados), tuple(pasos), motivo)


# ---------------------------------------------------------------- construcciones
@dataclass(frozen=True)
class ConstruccionSubconjuntos:
    afd: Automata
    subconjuntos: dict[str, frozenset[str]]  # estado del AFD -> conjunto de estados del AFND


def _con_estado_error(afd: Automata) -> Automata:
    """Aplica la convención del TF: los estados no aceptantes envían a qe lo no definido."""
    definidas = {(t.origen, t.simbolo) for t in afd.transiciones}
    extra = [
        Transicion(estado, clase.nombre, ERROR)
        for estado in afd.estados
        if estado not in afd.aceptacion and estado != ERROR
        for clase in afd.clases
        if (estado, clase.nombre) not in definidas
    ]
    if not extra:
        return afd
    estados = afd.estados if ERROR in afd.estados else (*afd.estados, ERROR)
    return Automata(
        afd.nombre,
        afd.er,
        estados,
        afd.inicial,
        afd.aceptacion,
        (*afd.transiciones, *extra),
        "AFD",
        afd.clases,
    )


def construir_subconjuntos(afnd: Automata) -> ConstruccionSubconjuntos:
    """Subconjuntos: AFND con ε -> AFD (estados q0, q1, … en orden de descubrimiento)."""
    if afnd.tipo != "AFND":
        raise ValueError("La construcción de subconjuntos parte de un AFND")
    inicial = afnd.cierre_epsilon(frozenset({afnd.inicial}))
    nombres = {inicial: "q0"}
    pendientes = deque([inicial])
    transiciones: list[Transicion] = []
    while pendientes:
        actual = pendientes.popleft()
        for clase in afnd.clases:
            destino = afnd.cierre_epsilon(afnd.mover(actual, clase.nombre))
            if not destino:
                continue
            if destino not in nombres:
                nombres[destino] = f"q{len(nombres)}"
                pendientes.append(destino)
            transiciones.append(Transicion(nombres[actual], clase.nombre, nombres[destino]))
    aceptacion = frozenset(n for conjunto, n in nombres.items() if conjunto & afnd.aceptacion)
    afd = Automata(
        afnd.nombre,
        afnd.er,
        tuple(nombres.values()),
        "q0",
        aceptacion,
        tuple(transiciones),
        "AFD",
        afnd.clases,
    )
    return ConstruccionSubconjuntos(
        _con_estado_error(afd), {nombre: conjunto for conjunto, nombre in nombres.items()}
    )


def minimizar(afd: Automata) -> Automata:
    """Fusiona estados equivalentes (partición de Moore) y renumera q0, q1, … con qe al final."""
    delta = afd._delta()
    bloque = {e: int(e in afd.aceptacion) for e in afd.estados}
    total = len(set(bloque.values()))
    while True:
        firmas: dict[tuple[int, tuple[int, ...]], int] = {}
        nuevo: dict[str, int] = {}
        for estado in afd.estados:
            destinos = tuple(
                -1 if (d := delta.get((estado, c.nombre))) is None else bloque[d]
                for c in afd.clases
            )
            nuevo[estado] = firmas.setdefault((bloque[estado], destinos), len(firmas))
        bloque = nuevo
        if len(firmas) == total:
            break
        total = len(firmas)

    nombre_bloque: dict[int, str] = {}
    for estado in afd.estados:
        if bloque[estado] not in nombre_bloque and estado != ERROR:
            nombre_bloque[bloque[estado]] = f"q{len(nombre_bloque)}"
    if ERROR in bloque:
        nombre_bloque[bloque[ERROR]] = ERROR
    nombre = {e: nombre_bloque[b] for e, b in bloque.items()}

    transiciones = tuple(
        dict.fromkeys(
            Transicion(nombre[t.origen], t.simbolo, nombre[t.destino]) for t in afd.transiciones
        )
    )
    estados = tuple(dict.fromkeys(nombre[e] for e in afd.estados))
    aceptacion = frozenset(nombre[e] for e in afd.aceptacion)
    return Automata(
        afd.nombre,
        afd.er,
        estados,
        nombre[afd.inicial],
        aceptacion,
        transiciones,
        "AFD",
        afd.clases,
    )


def a_afd(afnd: Automata) -> Automata:
    """AFND -> AFD por construcción de subconjuntos, sin minimizar (no se reduce ningún estado).

    Cada estado del AFD corresponde a un conjunto de estados del AFND (``construir_subconjuntos``).
    """
    return construir_subconjuntos(afnd).afd


# ---------------------------------------------------------------- autómatas de los tokens (§3.3)
@dataclass(frozen=True)
class DefinicionAutomata:
    id: str
    nombre: str
    er: str
    afd: Automata
    afnd: Automata | None = None
    token: str | None = None  # token (agrupador) que reconoce; None en los de ejercicio
    acepta: str = ""  # qué cadenas acepta, en palabras («Acepta uno o más dígitos.»)
    vacio: str = EPSILON  # cómo se rotula la transición vacía en el diagrama (ε o λ, según la hoja)


_DIGITO = ClaseSimbolo("digito", "dígito [0-9]", (("0", "9"),))
_OTRO = ClaseSimbolo("otro", "otro", resto=True)

_Arista = tuple[str, str, str]


def _afnd(
    nombre: str,
    er: str,
    clases: tuple[ClaseSimbolo, ...],
    estados: tuple[str, ...],
    aceptacion: frozenset[str],
    aristas: list[_Arista],
) -> Automata:
    transiciones = tuple(Transicion(o, s, d) for o, s, d in aristas)
    return Automata(nombre, er, estados, "q0", aceptacion, transiciones, "AFND", clases)


def _afd(
    nombre: str,
    er: str,
    clases: tuple[ClaseSimbolo, ...],
    aceptacion: frozenset[str],
    aristas: list[_Arista],
) -> Automata:
    nombres = {"q0", *(o for o, _, _ in aristas), *(d for _, _, d in aristas)} - {ERROR}
    estados = tuple(sorted(nombres, key=lambda e: int(e[1:])))
    transiciones = tuple(Transicion(o, s, d) for o, s, d in aristas)
    return _con_estado_error(
        Automata(nombre, er, estados, "q0", aceptacion, transiciones, "AFD", clases)
    )


def _identificador() -> DefinicionAutomata:
    letra = ClaseSimbolo("letra", "letra (A–Z) | '_'", (("A", "Z"), ("_", "_")))
    er = "[A-Z_][A-Z0-9_]*"
    afnd = _afnd(
        "IDENTIFICADOR",
        er,
        (letra, _DIGITO, _OTRO),
        ("q0", "q1", "q2", "q3"),
        frozenset({"q3"}),
        [
            ("q0", "letra", "q1"),
            ("q1", EPSILON, "q2"),
            ("q2", "letra", "q2"),
            ("q2", "digito", "q2"),
            ("q2", EPSILON, "q3"),
        ],
    )
    return DefinicionAutomata(
        "identificador",
        "IDENTIFICADOR",
        er,
        a_afd(afnd),
        afnd,
        "IDENTIFICADOR",
        "Acepta una letra mayúscula o _ seguida de cero o más letras, dígitos o _.",
    )


def _numero() -> DefinicionAutomata:
    """D⁺ (P D⁺)?: la parte decimal es opcional (ε hacia la aceptación)."""
    punto = ClaseSimbolo("punto", "'.'", ((".", "."),))
    er = "[0-9]+(\\.[0-9]+)?"
    afnd = _afnd(
        "NUMERO",
        er,
        (_DIGITO, punto, _OTRO),
        ("q0", "q1", "q2", "q3", "q4"),
        frozenset({"q4"}),
        [
            ("q0", "digito", "q1"),
            ("q1", "digito", "q1"),
            ("q1", EPSILON, "q4"),
            ("q1", "punto", "q2"),
            ("q2", "digito", "q3"),
            ("q3", "digito", "q3"),
            ("q3", EPSILON, "q4"),
        ],
    )
    acepta = "Acepta uno o más dígitos, con parte decimal opcional (punto y uno o más dígitos)."
    return DefinicionAutomata("numero", "NUMERO", er, a_afd(afnd), afnd, "NUMERO", acepta)


def _cadena() -> DefinicionAutomata:
    """C T* C: comilla, texto sin comillas ni saltos de línea, comilla."""
    comilla = ClaseSimbolo("comilla", "comilla (')", (("'", "'"),))
    salto = ClaseSimbolo("salto", "salto de línea", (("\n", "\n"), ("\r", "\r")))
    otro = ClaseSimbolo("otro", "cualquier símbolo excepto ' y salto de línea", resto=True)
    er = "'[^'\\r\\n]*'"
    afnd = _afnd(
        "CADENA",
        er,
        (comilla, salto, otro),
        ("q0", "q1", "q2", "q3"),
        frozenset({"q3"}),
        [
            ("q0", "comilla", "q1"),
            ("q1", EPSILON, "q2"),
            ("q2", "otro", "q2"),
            ("q2", "comilla", "q3"),
        ],
    )
    acepta = "Acepta texto entre comillas simples, sin comillas ni saltos de línea dentro."
    return DefinicionAutomata("cadena", "CADENA", er, a_afd(afnd), afnd, "CADENA", acepta)


def _clase_caracter(caracter: str) -> ClaseSimbolo:
    return ClaseSimbolo(caracter, f"'{caracter}'", ((caracter, caracter),))


def _conjunto_de_lexemas(
    id_: str, token: str, er: str, lexemas: tuple[str, ...]
) -> DefinicionAutomata:
    """ER que es una unión de palabras (w1|w2|…): AFND de Thompson y su AFD.

    q0 tiene una transición ε hacia el inicio de cada palabra; cada palabra es una cadena de
    estados (uno por carácter) que termina en un estado de aceptación.
    """
    caracteres = list(dict.fromkeys(c for lexema in lexemas for c in lexema))
    clases = (*(_clase_caracter(c) for c in caracteres), _OTRO)
    estados = ["q0"]
    aceptacion: set[str] = set()
    aristas: list[_Arista] = []
    for lexema in lexemas:
        actual = f"q{len(estados)}"
        estados.append(actual)
        aristas.append(("q0", EPSILON, actual))
        for caracter in lexema:
            siguiente = f"q{len(estados)}"
            estados.append(siguiente)
            aristas.append((actual, caracter, siguiente))
            actual = siguiente
        aceptacion.add(actual)
    afnd = _afnd(token, er, clases, tuple(estados), frozenset(aceptacion), aristas)
    acepta = f"Acepta exactamente los lexemas de {token}: {'  '.join(lexemas)}."
    return DefinicionAutomata(id_, token, er, a_afd(afnd), afnd, token, acepta)


def _por_categoria(categoria: CategoriaLexica) -> DefinicionAutomata:
    especiales = {
        "identificador": _identificador,
        "numero": _numero,
        "cadena": _cadena,
    }
    if categoria.automata in especiales:
        return especiales[categoria.automata]()
    return _conjunto_de_lexemas(
        categoria.automata, categoria.token, categoria.regex, categoria.lexemas
    )


# Un autómata por cada token (agrupador), en el orden de la tabla de tokens.
AUTOMATAS_DE_TOKENS: tuple[DefinicionAutomata, ...] = tuple(_por_categoria(c) for c in CATEGORIAS)

# ---------------------------------------------------------------- autómatas de la hoja de tips
# Copiados de «5 Tips proyecto Compiladores» (láminas 17–19): mismos estados, transiciones ε/λ,
# estados de aceptación y rótulos. Únicas correcciones: el AFD de minúsculas/mayúsculas no tiene el
# bucle en q0 (con él no sería determinista) y el AFND de [0-9] tiene el ciclo en q1 que la propia
# hoja sugiere para aceptar uno o más dígitos.
_MINUSCULA = ClaseSimbolo("minuscula", "minúscula [a-z]", (("a", "z"),))
_MAYUSCULA = ClaseSimbolo("mayuscula", "mayúscula [A-Z]", (("A", "Z"),))
_LETRA = ClaseSimbolo("letra", "letra [a-zA-Z]", (("a", "z"), ("A", "Z")))


def _de_la_hoja(
    id_: str,
    nombre: str,
    er: str,
    afnd: Automata,
    afd_clases: tuple[ClaseSimbolo, ...],
    afd_aristas: list[_Arista],
    acepta: str,
    vacio: str = EPSILON,
) -> DefinicionAutomata:
    afd = _afd(nombre, er, afd_clases, frozenset({"q1"}), afd_aristas)
    return DefinicionAutomata(id_, nombre, er, afd, afnd, acepta=acepta, vacio=vacio)


def _solo_numeros() -> DefinicionAutomata:
    """Lámina 17: q0 -0..9-> q1 -ε-> q2* (con ε en q2); AFD q0 -0..9-> q1* con ciclo."""
    er = "[0-9]+"
    afnd = _afnd(
        "SOLO_NUMEROS",
        er,
        (_DIGITO, _OTRO),
        ("q0", "q1", "q2"),
        frozenset({"q2"}),
        [
            ("q0", "digito", "q1"),
            ("q1", "digito", "q1"),
            ("q1", EPSILON, "q2"),
            ("q2", EPSILON, "q2"),
        ],
    )
    return _de_la_hoja(
        "solo_numeros",
        "SOLO_NUMEROS",
        er,
        afnd,
        (_DIGITO, _OTRO),
        [("q0", "digito", "q1"), ("q1", "digito", "q1")],
        "Acepta una cadena de uno o más dígitos.",
    )


def _solo_una_clase(
    id_: str, nombre: str, er: str, clase: ClaseSimbolo, acepta: str
) -> DefinicionAutomata:
    """Lámina 18: q0 ↺ -λ-> q1* ↺ -λ-> q2 ↺ (AFND); AFD q0 -x-> q1* ↺."""
    x = clase.nombre
    afnd = _afnd(
        nombre,
        er,
        (clase, _OTRO),
        ("q0", "q1", "q2"),
        frozenset({"q1"}),
        [
            ("q0", x, "q0"),
            ("q0", EPSILON, "q1"),
            ("q1", x, "q1"),
            ("q1", EPSILON, "q2"),
            ("q2", x, "q2"),
        ],
    )
    afd_aristas: list[_Arista] = [("q0", x, "q1"), ("q1", x, "q1")]
    return _de_la_hoja(id_, nombre, er, afnd, (clase, _OTRO), afd_aristas, acepta, "λ")


def _letras() -> DefinicionAutomata:
    """Lámina 19: q0 -ε-> q1 … q52 (una letra cada uno, con su ciclo); AFD q0 -letra-> q1* ↺."""
    er = "[a-zA-Z]+"
    letras = [chr(c) for c in range(ord("a"), ord("z") + 1)]
    letras += [chr(c) for c in range(ord("A"), ord("Z") + 1)]
    clases = (*(_clase_caracter(c) for c in letras), _OTRO)
    estados = ("q0", *(f"q{i}" for i in range(1, len(letras) + 1)))
    aristas: list[_Arista] = []
    for i, letra in enumerate(letras, start=1):
        aristas += [("q0", EPSILON, f"q{i}"), (f"q{i}", letra, f"q{i}")]
    afnd = _afnd("LETRAS", er, clases, estados, frozenset(estados[1:]), aristas)
    return _de_la_hoja(
        "letras",
        "LETRAS",
        er,
        afnd,
        (_LETRA, _OTRO),
        [("q0", "letra", "q1"), ("q1", "letra", "q1")],
        "Acepta una cadena de una o más letras, minúsculas o mayúsculas (a … z, A … Z).",
    )


# Autómatas de ejercicio (§3.3) que no corresponden a un token del lenguaje.
AUTOMATAS_COMPLEMENTARIOS: tuple[DefinicionAutomata, ...] = (
    _solo_numeros(),
    _solo_una_clase(
        "solo_minusculas", "SOLO_MINUSCULAS", "[a-z]+", _MINUSCULA,
        "Acepta una o más letras minúsculas.",
    ),
    _solo_una_clase(
        "solo_mayusculas", "SOLO_MAYUSCULAS", "[A-Z]+", _MAYUSCULA,
        "Acepta una o más letras mayúsculas.",
    ),
    _letras(),
)  # fmt: skip

AUTOMATAS: dict[str, DefinicionAutomata] = {
    d.id: d for d in (*AUTOMATAS_DE_TOKENS, *AUTOMATAS_COMPLEMENTARIOS)
}


def obtener(id_: str) -> DefinicionAutomata:
    try:
        return AUTOMATAS[id_]
    except KeyError:
        raise KeyError(
            f"No existe el autómata '{id_}'. Disponibles: {', '.join(AUTOMATAS)}"
        ) from None
