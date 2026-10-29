"""Esquema inicial: 6 tablas de la Fig. 18, esquema dsl y semilla del catálogo.

Revision ID: 0001_inicial
Revises:
Create Date: 2026-10-29
"""

import sqlalchemy as sa
from alembic import op

from centinela.domain.catalogo import CATALOGO
from centinela.infrastructure.db.mapeo import campo_a_fila

revision = "0001_inicial"
down_revision = None
branch_labels = None
depends_on = None


def _es_sql_server() -> bool:
    return op.get_bind().dialect.name == "mssql"


def upgrade() -> None:
    if _es_sql_server():
        op.execute("IF SCHEMA_ID(N'dsl') IS NULL EXEC(N'CREATE SCHEMA dsl')")

    catalogo = op.create_table(
        "campo_catalogo",
        sa.Column("identificador", sa.String(40), primary_key=True),
        sa.Column("tipo", sa.String(10), nullable=False),
        sa.Column("columna_sql", sa.String(40), nullable=False, unique=True),
        sa.Column("dominio", sa.Unicode(400), nullable=False),
        sa.Column("descripcion", sa.Unicode(200), nullable=False),
    )
    op.create_table(
        "regla",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("nombre", sa.Unicode(120), nullable=False, unique=True),
        sa.Column("codigo_fuente", sa.UnicodeText, nullable=False),
        sa.Column("prioridad", sa.Integer),
        sa.Column("accion", sa.String(10)),
        sa.Column("estado", sa.String(10), nullable=False),
        sa.Column("version", sa.Integer, nullable=False),
        sa.Column("sql_generado", sa.UnicodeText),
        sa.Column("python_generado", sa.UnicodeText),
        sa.Column("ast_json", sa.UnicodeText),
        sa.Column("creado_por", sa.Unicode(80), nullable=False),
        sa.Column("creado_en", sa.DateTime, nullable=False),
        sa.Column("actualizado_en", sa.DateTime, nullable=False),
        sa.CheckConstraint(
            "estado IN ('BORRADOR', 'COMPILADA', 'ACTIVA', 'INACTIVA')", name="ck_regla_estado"
        ),
    )
    op.create_index("ix_regla_estado", "regla", ["estado"])
    op.create_table(
        "compilacion",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("regla_id", sa.Integer, sa.ForeignKey("regla.id")),
        sa.Column("codigo_fuente", sa.UnicodeText, nullable=False),
        sa.Column("exitosa", sa.Boolean, nullable=False),
        sa.Column("objetivo", sa.String(30), nullable=False),
        sa.Column("tiempo_ms", sa.Float, nullable=False),
        sa.Column("creado_en", sa.DateTime, nullable=False),
    )
    op.create_index("ix_compilacion_regla_id", "compilacion", ["regla_id"])
    op.create_table(
        "diagnostico",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column(
            "compilacion_id",
            sa.Integer,
            sa.ForeignKey("compilacion.id", ondelete="CASCADE"),
            nullable=False,
        ),
        sa.Column("fase", sa.String(12), nullable=False),
        sa.Column("codigo", sa.String(6), nullable=False),
        sa.Column("severidad", sa.String(12), nullable=False),
        sa.Column("linea", sa.Integer, nullable=False),
        sa.Column("columna", sa.Integer, nullable=False),
        sa.Column("mensaje", sa.Unicode(500), nullable=False),
    )
    op.create_index("ix_diagnostico_compilacion_id", "diagnostico", ["compilacion_id"])
    op.create_index("ix_diagnostico_codigo", "diagnostico", ["codigo"])
    op.create_table(
        "transaccion",
        sa.Column("tx_id", sa.Integer, primary_key=True, autoincrement=False),
        sa.Column("monto_tx", sa.Numeric(12, 2), nullable=False),
        sa.Column("promedio_30d", sa.Numeric(12, 2), nullable=False),
        sa.Column("moneda", sa.String(3), nullable=False),
        sa.Column("pais_origen", sa.String(20), nullable=False),
        sa.Column("canal", sa.String(5), nullable=False),
        sa.Column("hora_tx", sa.SmallInteger, nullable=False),
        sa.Column("intentos_1h", sa.Integer, nullable=False),
        sa.Column("score_dispositivo", sa.SmallInteger, nullable=False),
        sa.Column("es_tarjeta_nueva", sa.Boolean, nullable=False),
        sa.Column("es_internacional", sa.Boolean, nullable=False),
        sa.Column("es_fraude_simulado", sa.Boolean, nullable=False),
        sa.Column("creado_en", sa.DateTime, nullable=False),
    )
    op.create_table(
        "decision",
        sa.Column("id", sa.Integer, primary_key=True, autoincrement=True),
        sa.Column("tx_id", sa.Integer, sa.ForeignKey("transaccion.tx_id"), nullable=False),
        sa.Column("regla_id", sa.Integer, sa.ForeignKey("regla.id")),
        sa.Column("decision", sa.String(10), nullable=False),
        sa.Column("latencia_ms", sa.Float, nullable=False),
        sa.Column("simulacion_id", sa.String(32), nullable=False),
        sa.Column("creado_en", sa.DateTime, nullable=False),
    )
    op.create_index("ix_decision_tx_id", "decision", ["tx_id"])
    op.create_index("ix_decision_simulacion_id", "decision", ["simulacion_id"])

    op.bulk_insert(catalogo, [campo_a_fila(campo) for campo in CATALOGO])

    if _es_sql_server():
        op.execute(
            "CREATE OR ALTER VIEW dsl.v_decision_antifraude AS "
            "SELECT t.tx_id, N'PERMITIR' AS decision FROM dbo.transaccion AS t"
        )


def downgrade() -> None:
    if _es_sql_server():
        op.execute("DROP VIEW IF EXISTS dsl.v_decision_antifraude")
    for tabla in (
        "decision",
        "transaccion",
        "diagnostico",
        "compilacion",
        "regla",
        "campo_catalogo",
    ):
        op.drop_table(tabla)
    if _es_sql_server():
        op.execute("IF SCHEMA_ID(N'dsl') IS NOT NULL EXEC(N'DROP SCHEMA dsl')")
