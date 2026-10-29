"""Repositorios de catálogo, reglas y compilaciones."""

from collections import Counter

from sqlalchemy import Integer, func, select
from sqlalchemy.orm import Session, selectinload

from centinela.domain.catalogo import CATALOGO, CampoCatalogo
from centinela.domain.diagnosticos import Diagnostico
from centinela.domain.tipos import Fase, Severidad
from centinela.infrastructure.db.mapeo import campo_desde_modelo
from centinela.infrastructure.db.models import (
    CampoCatalogoModelo,
    CompilacionModelo,
    DiagnosticoModelo,
    ReglaModelo,
)
from centinela.pipeline.servicios.puertos import (
    CompilacionRegistro,
    EstadoRegla,
    ReglaRegistro,
    ResumenCompilaciones,
)

_CAMPOS_REGLA = (
    "nombre", "codigo_fuente", "prioridad", "accion", "version", "sql_generado",
    "python_generado", "ast_json", "creado_por",
)  # fmt: skip


class RepositorioCatalogoSql:
    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def campos(self) -> list[CampoCatalogo]:
        filas = self._sesion.scalars(select(CampoCatalogoModelo))
        por_id = {f.identificador: campo_desde_modelo(f) for f in filas}
        # respeta el orden del catálogo del TF; los campos nuevos van al final
        orden = [c.identificador for c in CATALOGO if c.identificador in por_id]
        orden += sorted(set(por_id) - set(orden))
        return [por_id[i] for i in orden]


def _regla_desde_modelo(fila: ReglaModelo) -> ReglaRegistro:
    return ReglaRegistro(
        **{campo: getattr(fila, campo) for campo in _CAMPOS_REGLA},
        estado=EstadoRegla(fila.estado),
        id=fila.id,
        creado_en=fila.creado_en,
        actualizado_en=fila.actualizado_en,
    )


class RepositorioReglasSql:
    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def agregar(self, regla: ReglaRegistro) -> ReglaRegistro:
        fila = ReglaModelo(
            **{campo: getattr(regla, campo) for campo in _CAMPOS_REGLA}, estado=regla.estado.value
        )
        self._sesion.add(fila)
        self._sesion.flush()
        return _regla_desde_modelo(fila)

    def actualizar(self, regla: ReglaRegistro) -> ReglaRegistro:
        fila = self._sesion.get(ReglaModelo, regla.id)
        if fila is None:
            raise LookupError(f"No existe la regla {regla.id}.")
        for campo in _CAMPOS_REGLA:
            setattr(fila, campo, getattr(regla, campo))
        fila.estado = regla.estado.value
        self._sesion.flush()
        return _regla_desde_modelo(fila)

    def obtener(self, regla_id: int) -> ReglaRegistro | None:
        fila = self._sesion.get(ReglaModelo, regla_id)
        return _regla_desde_modelo(fila) if fila is not None else None

    def por_nombre(self, nombre: str) -> ReglaRegistro | None:
        fila = self._sesion.scalar(select(ReglaModelo).where(ReglaModelo.nombre == nombre))
        return _regla_desde_modelo(fila) if fila is not None else None

    def listar(self, estado: EstadoRegla | None = None) -> list[ReglaRegistro]:
        consulta = select(ReglaModelo).order_by(ReglaModelo.id)
        if estado is not None:
            consulta = consulta.where(ReglaModelo.estado == estado.value)
        return [_regla_desde_modelo(f) for f in self._sesion.scalars(consulta)]


def _diagnostico_desde_modelo(fila: DiagnosticoModelo) -> Diagnostico:
    return Diagnostico(
        fila.codigo, Fase(fila.fase), Severidad(fila.severidad), fila.linea, fila.columna,
        fila.mensaje,
    )  # fmt: skip


def _compilacion_desde_modelo(fila: CompilacionModelo) -> CompilacionRegistro:
    return CompilacionRegistro(
        codigo_fuente=fila.codigo_fuente,
        exitosa=fila.exitosa,
        objetivo=fila.objetivo,
        tiempo_ms=fila.tiempo_ms,
        regla_id=fila.regla_id,
        diagnosticos=[_diagnostico_desde_modelo(d) for d in fila.diagnosticos],
        id=fila.id,
        creado_en=fila.creado_en,
    )


class RepositorioCompilacionesSql:
    def __init__(self, sesion: Session) -> None:
        self._sesion = sesion

    def agregar(self, compilacion: CompilacionRegistro) -> CompilacionRegistro:
        fila = CompilacionModelo(
            regla_id=compilacion.regla_id,
            codigo_fuente=compilacion.codigo_fuente,
            exitosa=compilacion.exitosa,
            objetivo=compilacion.objetivo,
            tiempo_ms=compilacion.tiempo_ms,
            diagnosticos=[
                DiagnosticoModelo(
                    fase=d.fase.value,
                    codigo=d.codigo,
                    severidad=d.severidad.value,
                    linea=d.linea,
                    columna=d.columna,
                    mensaje=d.mensaje[:500],
                )
                for d in compilacion.diagnosticos
            ],
        )
        self._sesion.add(fila)
        self._sesion.flush()
        return _compilacion_desde_modelo(fila)

    def obtener(self, compilacion_id: int) -> CompilacionRegistro | None:
        fila = self._sesion.get(
            CompilacionModelo,
            compilacion_id,
            options=[selectinload(CompilacionModelo.diagnosticos)],
        )
        return _compilacion_desde_modelo(fila) if fila is not None else None

    def ultima_de_regla(self, regla_id: int) -> CompilacionRegistro | None:
        fila = self._sesion.scalar(
            select(CompilacionModelo)
            .where(CompilacionModelo.regla_id == regla_id)
            .order_by(CompilacionModelo.id.desc())
            .limit(1)
        )
        return _compilacion_desde_modelo(fila) if fila is not None else None

    def listar(self, regla_id: int | None, limite: int) -> list[CompilacionRegistro]:
        """Las más recientes primero; con ``regla_id``, solo el historial de esa regla."""
        consulta = (
            select(CompilacionModelo)
            .options(selectinload(CompilacionModelo.diagnosticos))
            .order_by(CompilacionModelo.id.desc())
            .limit(limite)
        )
        if regla_id is not None:
            consulta = consulta.where(CompilacionModelo.regla_id == regla_id)
        return [_compilacion_desde_modelo(fila) for fila in self._sesion.scalars(consulta)]

    def resumen(self) -> ResumenCompilaciones:
        total, exitosas = self._sesion.execute(
            select(
                func.count(CompilacionModelo.id),
                func.coalesce(func.sum(func.cast(CompilacionModelo.exitosa, Integer)), 0),
            )
        ).one()
        errores = select(DiagnosticoModelo.fase, DiagnosticoModelo.codigo).where(
            DiagnosticoModelo.severidad == Severidad.ERROR.value
        )
        por_fase: Counter[str] = Counter()
        por_codigo: Counter[str] = Counter()
        for fase, codigo in self._sesion.execute(errores):
            por_fase[fase] += 1
            por_codigo[codigo] += 1
        tiempos = list(self._sesion.scalars(select(CompilacionModelo.tiempo_ms)))
        return ResumenCompilaciones(
            int(total), int(exitosas), dict(por_fase), dict(por_codigo), tiempos
        )
