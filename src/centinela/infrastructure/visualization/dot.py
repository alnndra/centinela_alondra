"""Constructor mínimo de grafos DOT con el estilo de los diagramas del TF."""

from centinela.infrastructure.visualization.render import (
    COLOR_BORDE,
    FUENTE,
    atributos,
)


class ConstructorDot:
    def __init__(self, **grafo: str) -> None:
        self._lineas: list[str] = ["digraph G {"]
        base = {"fontname": FUENTE, "bgcolor": "transparent", **grafo}
        self._lineas.append(f"  graph [{atributos(**base)}];")
        # margen interno holgado: así la punta de la flecha no pisa la primera línea del texto
        nodo = atributos(fontname=FUENTE, fontsize=11, color=COLOR_BORDE, margin="0.2,0.12")
        self._lineas.append(f"  node [{nodo}];")
        self._lineas.append(
            f"  edge [{atributos(fontname=FUENTE, fontsize=10, color=COLOR_BORDE)}];"
        )
        self._contador = 0
        self._sangria = "  "

    def nuevo_id(self, prefijo: str = "n") -> str:
        self._contador += 1
        return f"{prefijo}{self._contador}"

    def nodo(
        self,
        etiqueta: str,
        *,
        relleno: str,
        forma: str = "box",
        estilo: str = "rounded,filled",
        id_: str | None = None,
        **extra: str | int | float,
    ) -> str:
        id_ = id_ or self.nuevo_id()
        attrs = atributos(label=etiqueta, shape=forma, style=estilo, fillcolor=relleno, **extra)
        self._lineas.append(f'{self._sangria}"{id_}" [{attrs}];')
        return id_

    def arista(self, origen: str, destino: str, etiqueta: str | None = None, **extra: str) -> None:
        attrs = atributos(**({"label": etiqueta} if etiqueta else {}), **extra)
        sufijo = f" [{attrs}]" if attrs else ""
        self._lineas.append(f'{self._sangria}"{origen}" -> "{destino}"{sufijo};')

    def abrir_cluster(self, nombre: str, etiqueta: str, **extra: str) -> None:
        self._lineas.append(f'{self._sangria}subgraph "cluster_{nombre}" {{')
        self._sangria += "  "
        attrs = atributos(label=etiqueta, style="rounded", color=COLOR_BORDE, **extra)
        self._lineas.append(f"{self._sangria}graph [{attrs}];")

    def cerrar_cluster(self) -> None:
        self._sangria = self._sangria[:-2]
        self._lineas.append(f"{self._sangria}}}")

    def texto(self) -> str:
        return "\n".join([*self._lineas, "}"]) + "\n"
