"""Servicio de reglas: compilar y registrar, CRUD con estados y programa activo (RF12)."""

from collections.abc import Sequence
from dataclasses import dataclass, replace

from centinela.backend import OBJETIVOS
from centinela.backend.sql_server import TraductorSql
from centinela.domain.ast import Programa, Regla
from centinela.domain.resultado import CompilationResult
from centinela.domain.tipos import Posicion
from centinela.pipeline.compiler import Compilador
from centinela.pipeline.servicios.puertos import (
    CompilacionRegistro,
    EstadoRegla,
    ReglaRegistro,
    UnidadDeTrabajo,
)

VISTA_SIN_REGLAS = (
    "-- Generado por CENTINELA: no hay reglas activas\n"
    "CREATE OR ALTER VIEW dsl.v_decision_antifraude AS\n"
    "SELECT t.tx_id, N'PERMITIR' AS decision\n"
    "FROM dbo.transaccion AS t;\n"
)


class ReglaNoEncontradaError(LookupError):
    pass


class ReglaDuplicadaError(ValueError):
    pass


class CompilacionNoEncontradaError(LookupError):
    pass


class ReglaNoActivableError(ValueError):
    """La última compilación de la regla tiene errores (la API responde 409)."""


@dataclass(frozen=True)
class ProgramaActivo:
    programa: Programa
    regla_id_de: dict[int, int]  # id(nodo Regla del AST) -> id de la regla en la BD

    def regla_id(self, regla: Regla | None) -> int | None:
        return None if regla is None else self.regla_id_de[id(regla)]


class ServicioReglas:
    def __init__(self, uow: UnidadDeTrabajo, compilador: Compilador) -> None:
        self._uow = uow
        self._compilador = compilador

    # ------------------------------------------------------------ compilación
    def compilar(
        self,
        codigo: str,
        objetivos: Sequence[str] = OBJETIVOS,
        regla_id: int | None = None,
        origen: str = "reglas.cnl",
    ) -> tuple[CompilationResult, int | None]:
        """Compila, registra la compilación con sus diagnósticos y devuelve (resultado, id).

        Sin objetivos es una validación en vivo del editor: solo analiza y no se registra
        (no cuenta en el dashboard)."""
        resultado = self._compilador.compilar(codigo, objetivos, origen)
        if not objetivos:
            return resultado, None
        registro = self._uow.compilaciones.agregar(
            CompilacionRegistro(
                codigo_fuente=codigo,
                exitosa=resultado.exitosa,
                objetivo=",".join(objetivos),
                tiempo_ms=resultado.tiempos_ms["total"],
                regla_id=regla_id,
                diagnosticos=list(resultado.diagnosticos),
            )
        )
        self._uow.commit()
        assert registro.id is not None
        return resultado, registro.id

    def compilacion(self, compilacion_id: int) -> CompilacionRegistro:
        compilacion = self._uow.compilaciones.obtener(compilacion_id)
        if compilacion is None:
            raise CompilacionNoEncontradaError(f"No existe la compilación {compilacion_id}.")
        return compilacion

    def compilaciones(
        self, regla_id: int | None = None, limite: int = 50
    ) -> list[CompilacionRegistro]:
        """Compilaciones registradas, de la más reciente a la más antigua."""
        if regla_id is not None:
            self.obtener(regla_id)  # 404 si la regla no existe
        return self._uow.compilaciones.listar(regla_id, limite)

    def recompilar(self, compilacion_id: int) -> CompilationResult:
        """Vuelve a compilar el código de una compilación guardada (es determinista)."""
        return self._compilador.compilar(self.compilacion(compilacion_id).codigo_fuente, OBJETIVOS)

    def _aplicar_compilacion(self, regla: ReglaRegistro) -> ReglaRegistro:
        assert regla.id is not None
        resultado, _ = self.compilar(regla.codigo_fuente, OBJETIVOS, regla.id)
        primera = resultado.ast.reglas[0] if resultado.ast is not None else None
        traducciones = resultado.traducciones
        return replace(
            regla,
            estado=EstadoRegla.COMPILADA if resultado.exitosa else EstadoRegla.BORRADOR,
            prioridad=primera.prioridad if primera else None,
            accion=primera.accion.value if primera else None,
            sql_generado=traducciones.get("sql"),
            python_generado=traducciones.get("python"),
            ast_json=traducciones.get("json"),
        )

    # ------------------------------------------------------------ CRUD
    def crear(self, nombre: str, codigo_fuente: str, creado_por: str = "analista") -> ReglaRegistro:
        if self._uow.reglas.por_nombre(nombre) is not None:
            raise ReglaDuplicadaError(f"Ya existe una regla llamada '{nombre}'.")
        regla = self._uow.reglas.agregar(
            ReglaRegistro(nombre, codigo_fuente, creado_por=creado_por)
        )
        regla = self._uow.reglas.actualizar(self._aplicar_compilacion(regla))
        self._uow.commit()
        return regla

    def obtener(self, regla_id: int) -> ReglaRegistro:
        regla = self._uow.reglas.obtener(regla_id)
        if regla is None:
            raise ReglaNoEncontradaError(f"No existe la regla {regla_id}.")
        return regla

    def listar(self, estado: EstadoRegla | None = None) -> list[ReglaRegistro]:
        return self._uow.reglas.listar(estado)

    def actualizar(
        self, regla_id: int, nombre: str | None = None, codigo_fuente: str | None = None
    ) -> ReglaRegistro:
        """Cada edición crea una nueva versión y vuelve a compilar; hay que reactivarla."""
        regla = self.obtener(regla_id)
        if nombre is not None and nombre != regla.nombre:
            if self._uow.reglas.por_nombre(nombre) is not None:
                raise ReglaDuplicadaError(f"Ya existe una regla llamada '{nombre}'.")
            regla = replace(regla, nombre=nombre)
        estaba_activa = regla.estado is EstadoRegla.ACTIVA
        if codigo_fuente is not None:
            regla = replace(regla, codigo_fuente=codigo_fuente)
        regla = self._aplicar_compilacion(replace(regla, version=regla.version + 1))
        regla = self._uow.reglas.actualizar(regla)
        self._uow.commit()
        if estaba_activa:
            self.publicar_vista()
        return regla

    def activar(self, regla_id: int) -> ReglaRegistro:
        regla = self.obtener(regla_id)
        ultima = self._uow.compilaciones.ultima_de_regla(regla_id)
        if ultima is None or not ultima.exitosa:
            raise ReglaNoActivableError(
                f"La regla '{regla.nombre}' no se puede activar: "
                "su última compilación tiene errores."
            )
        regla = self._uow.reglas.actualizar(replace(regla, estado=EstadoRegla.ACTIVA))
        self._uow.commit()
        self.publicar_vista()
        return regla

    def desactivar(self, regla_id: int) -> ReglaRegistro:
        """Borrado lógico: la regla queda INACTIVA y deja de evaluarse."""
        regla = self.obtener(regla_id)
        regla = self._uow.reglas.actualizar(replace(regla, estado=EstadoRegla.INACTIVA))
        self._uow.commit()
        self.publicar_vista()
        return regla

    # ------------------------------------------------------------ reglas activas
    def programa_activo(self) -> ProgramaActivo:
        """Une las reglas ACTIVAS en un solo programa (el orden de evaluación lo fija el AST)."""
        reglas_ast: list[Regla] = []
        regla_id_de: dict[int, int] = {}
        for registro in self._uow.reglas.listar(EstadoRegla.ACTIVA):
            resultado = self._compilador.compilar(registro.codigo_fuente, ["json"])
            if resultado.ast is None or not resultado.exitosa:
                continue  # no debería ocurrir: solo se activa lo que compila
            for regla in resultado.ast.reglas:
                assert registro.id is not None
                regla_id_de[id(regla)] = registro.id
                reglas_ast.append(regla)
        return ProgramaActivo(Programa(reglas_ast, pos=Posicion(1, 0)), regla_id_de)

    def sql_vista_activa(self) -> str:
        programa = self.programa_activo().programa
        if not programa.reglas:
            return VISTA_SIN_REGLAS
        return TraductorSql().traducir(programa, "reglas activas")

    def publicar_vista(self) -> bool:
        """Regenera dsl.v_decision_antifraude con las reglas activas (solo en SQL Server)."""
        publicada = self._uow.simulaciones.publicar_vista(self.sql_vista_activa())
        self._uow.commit()
        return publicada
