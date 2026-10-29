"""Modelos SQLAlchemy de las 6 tablas de la Fig. 18 (esquema dbo; la vista vive en dsl)."""

from datetime import UTC, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    Numeric,
    SmallInteger,
    String,
    Unicode,
    UnicodeText,
)
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def ahora() -> datetime:
    """UTC sin zona (DATETIME2 de SQL Server no guarda la zona)."""
    return datetime.now(UTC).replace(tzinfo=None)


class Base(DeclarativeBase):
    pass


class CampoCatalogoModelo(Base):
    __tablename__ = "campo_catalogo"

    identificador: Mapped[str] = mapped_column(String(40), primary_key=True)
    tipo: Mapped[str] = mapped_column(String(10))
    columna_sql: Mapped[str] = mapped_column(String(40), unique=True)
    dominio: Mapped[str] = mapped_column(Unicode(400))  # JSON (ver mapeo.py)
    descripcion: Mapped[str] = mapped_column(Unicode(200))


class ReglaModelo(Base):
    __tablename__ = "regla"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nombre: Mapped[str] = mapped_column(Unicode(120), unique=True)
    codigo_fuente: Mapped[str] = mapped_column(UnicodeText)
    prioridad: Mapped[int | None] = mapped_column(Integer)
    accion: Mapped[str | None] = mapped_column(String(10))
    estado: Mapped[str] = mapped_column(String(10), index=True)
    version: Mapped[int] = mapped_column(Integer, default=1)
    sql_generado: Mapped[str | None] = mapped_column(UnicodeText)
    python_generado: Mapped[str | None] = mapped_column(UnicodeText)
    ast_json: Mapped[str | None] = mapped_column(UnicodeText)
    creado_por: Mapped[str] = mapped_column(Unicode(80))
    creado_en: Mapped[datetime] = mapped_column(DateTime, default=ahora)
    actualizado_en: Mapped[datetime] = mapped_column(DateTime, default=ahora, onupdate=ahora)


class CompilacionModelo(Base):
    __tablename__ = "compilacion"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    regla_id: Mapped[int | None] = mapped_column(ForeignKey("regla.id"), index=True)
    codigo_fuente: Mapped[str] = mapped_column(UnicodeText)
    exitosa: Mapped[bool] = mapped_column(Boolean)
    objetivo: Mapped[str] = mapped_column(String(30))
    tiempo_ms: Mapped[float] = mapped_column(Float)
    creado_en: Mapped[datetime] = mapped_column(DateTime, default=ahora)

    diagnosticos: Mapped[list["DiagnosticoModelo"]] = relationship(
        back_populates="compilacion", cascade="all, delete-orphan", order_by="DiagnosticoModelo.id"
    )


class DiagnosticoModelo(Base):
    __tablename__ = "diagnostico"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    compilacion_id: Mapped[int] = mapped_column(
        ForeignKey("compilacion.id", ondelete="CASCADE"), index=True
    )
    fase: Mapped[str] = mapped_column(String(12))
    codigo: Mapped[str] = mapped_column(String(6), index=True)
    severidad: Mapped[str] = mapped_column(String(12))
    linea: Mapped[int] = mapped_column(Integer)
    columna: Mapped[int] = mapped_column(Integer)
    mensaje: Mapped[str] = mapped_column(Unicode(500))

    compilacion: Mapped[CompilacionModelo] = relationship(back_populates="diagnosticos")


class TransaccionModelo(Base):
    __tablename__ = "transaccion"

    tx_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=False)
    monto_tx: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    promedio_30d: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    moneda: Mapped[str] = mapped_column(String(3))
    pais_origen: Mapped[str] = mapped_column(String(20))
    canal: Mapped[str] = mapped_column(String(5))
    hora_tx: Mapped[int] = mapped_column(SmallInteger)
    intentos_1h: Mapped[int] = mapped_column(Integer)
    score_dispositivo: Mapped[int] = mapped_column(SmallInteger)
    es_tarjeta_nueva: Mapped[bool] = mapped_column(Boolean)
    es_internacional: Mapped[bool] = mapped_column(Boolean)
    es_fraude_simulado: Mapped[bool] = mapped_column(Boolean)
    creado_en: Mapped[datetime] = mapped_column(DateTime, default=ahora)


class DecisionModelo(Base):
    __tablename__ = "decision"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tx_id: Mapped[int] = mapped_column(ForeignKey("transaccion.tx_id"), index=True)
    regla_id: Mapped[int | None] = mapped_column(ForeignKey("regla.id"))
    decision: Mapped[str] = mapped_column(String(10))
    latencia_ms: Mapped[float] = mapped_column(Float)
    simulacion_id: Mapped[str] = mapped_column(String(32), index=True)
    creado_en: Mapped[datetime] = mapped_column(DateTime, default=ahora)
