"""Línea base del TF (OE5): las 30 reglas inválidas del corpus escritas a mano en T-SQL.

Cada `XNN.sql` es la vista que escribiría un analista sin CENTINELA, con el mismo defecto de la
regla del corpus. Se despliega en la base de pruebas (`centinela_pruebas`) con 10 000
transacciones (semilla 42) y se clasifica:

- error_al_desplegar: SQL Server rechaza la vista;
- error_en_ejecucion: la vista se crea, pero falla al consultarla;
- decision_incorrecta: corre, pero decide distinto de la INTENCION (o devuelve una acción que
  no existe);
- correcta: el defecto no afecta al T-SQL.

Uso: python tests/baseline/linea_base.py   (requiere SQL Server levantado y .env)
"""

import json
import re
import sys
from pathlib import Path
from typing import Any

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine, make_url

from centinela.config import obtener_configuracion
from centinela.infrastructure.composicion import crear_compilador
from centinela.infrastructure.db.migraciones import aplicar_migraciones
from centinela.infrastructure.db.repositories import UnidadDeTrabajoSql
from centinela.infrastructure.db.session import crear_motor, fabrica_sesiones
from centinela.runtime.evaluator import Evaluador
from centinela.runtime.transacciones import generar_transacciones

CARPETA = Path(__file__).resolve().parent
RAIZ = CARPETA.parents[1]
BASE_PRUEBAS = "centinela_pruebas"
N_TRANSACCIONES = 10_000
SEMILLA = 42
ACCIONES = {"BLOQUEAR", "REVISAR", "PERMITIR"}
VISTA = "dsl.v_linea_base"


def casos() -> list[dict[str, str]]:
    """Los .sql con su cabecera: -- DEFECTO: … y -- INTENCION: … (una o más líneas)."""
    salida = []
    for archivo in sorted(CARPETA.glob("*.sql")):
        texto = archivo.read_text(encoding="utf-8")
        defecto = re.search(r"^-- DEFECTO: (.+)$", texto, re.M)
        intencion = re.findall(r"^-- INTENCION: (.+)$", texto, re.M)
        assert defecto and intencion, f"{archivo.name}: falta DEFECTO o INTENCION"
        sql = "\n".join(linea for linea in texto.splitlines() if not linea.startswith("-- "))
        salida.append(
            {
                "id": archivo.stem,
                "defecto": defecto.group(1),
                "intencion": "\n".join(intencion),
                "sql": sql,
            }
        )
    return salida


def _url_pruebas() -> str:
    url = make_url(obtener_configuracion().url_bd)
    if url.get_backend_name() != "mssql":
        raise RuntimeError("La línea base necesita SQL Server (revise URL de la base en .env).")
    return url.set(database=BASE_PRUEBAS).render_as_string(hide_password=False)


def preparar_base() -> Engine:
    """Crea la base de pruebas si falta, aplica migraciones y carga el lote de transacciones."""
    url = _url_pruebas()
    maestro = create_engine(make_url(url).set(database="master"), isolation_level="AUTOCOMMIT")
    with maestro.connect() as conexion:
        conexion.execute(
            text(f"IF DB_ID(N'{BASE_PRUEBAS}') IS NULL CREATE DATABASE [{BASE_PRUEBAS}]")
        )
    maestro.dispose()
    aplicar_migraciones(url)
    motor = crear_motor(url)
    with fabrica_sesiones(motor)() as sesion:
        uow = UnidadDeTrabajoSql(sesion)
        uow.simulaciones.reemplazar_transacciones(generar_transacciones(N_TRANSACCIONES, SEMILLA))
        uow.commit()
    return motor


def _intencion(codigo: str) -> dict[int, str]:
    resultado = crear_compilador().compilar(codigo)
    assert resultado.exitosa and resultado.ast is not None, f"la intención no compila: {codigo}"
    evaluador = Evaluador(resultado.ast)
    return {
        tx["tx_id"]: evaluador.decidir(tx).accion.value
        for tx in generar_transacciones(N_TRANSACCIONES, SEMILLA)
    }


def _mensaje(error: Exception) -> str:
    """El texto útil del error de SQL Server (sin el volcado de pyodbc)."""
    crudo = str(getattr(error, "orig", error))
    m = re.search(r"\[SQL Server\]([^\[\]]+?)\s*\(\d+\)", crudo)
    return (m.group(1) if m else crudo.splitlines()[0])[:200]


def clasificar(motor: Engine, caso: dict[str, str]) -> dict[str, Any]:
    with motor.connect() as conexion:
        try:
            conexion.execute(text(caso["sql"]).execution_options(no_parameters=True))
            conexion.commit()
        except Exception as error:
            conexion.rollback()
            return {"resultado": "error_al_desplegar", "detalle": _mensaje(error)}
        try:
            filas = conexion.execute(text(f"SELECT tx_id, decision FROM {VISTA}")).all()
        except Exception as error:
            return {"resultado": "error_en_ejecucion", "detalle": _mensaje(error)}
        finally:
            conexion.execute(text(f"DROP VIEW IF EXISTS {VISTA}"))
            conexion.commit()
    esperado = _intencion(caso["intencion"])
    obtenido = {int(tx): str(d) for tx, d in filas}
    invalidas = sorted({d for d in obtenido.values() if d not in ACCIONES})
    distintas = sum(1 for tx, d in esperado.items() if obtenido.get(tx) != d)
    if invalidas or distintas:
        detalle = (
            f"{distintas} de {N_TRANSACCIONES} transacciones decididas distinto de la intención"
        )
        if invalidas:
            detalle += f"; acciones que no existen: {', '.join(invalidas)}"
        return {"resultado": "decision_incorrecta", "detalle": detalle, "distintas": distintas}
    return {"resultado": "correcta", "detalle": "el defecto no cambia el T-SQL", "distintas": 0}


def centinela_rechaza(caso_id: str) -> bool:
    """La misma regla del corpus: CENTINELA la rechaza antes de generar el T-SQL."""
    archivo = next((RAIZ / "tests" / "corpus" / "invalidas").glob(f"*/{caso_id}.cnl"))
    resultado = crear_compilador().compilar(archivo.read_text(encoding="utf-8"))
    return not resultado.exitosa and not resultado.traducciones


def ejecutar() -> dict[str, Any]:
    motor = preparar_base()
    try:
        detalle = []
        for caso in casos():
            fila = {"id": caso["id"], "defecto": caso["defecto"], **clasificar(motor, caso)}
            fila["centinela_rechaza"] = centinela_rechaza(caso["id"])
            detalle.append(fila)
    finally:
        motor.dispose()
    claves = ("error_al_desplegar", "error_en_ejecucion", "decision_incorrecta", "correcta")
    cuenta = {k: sum(1 for f in detalle if f["resultado"] == k) for k in claves}
    return {
        "reglas": len(detalle),
        "transacciones": N_TRANSACCIONES,
        **cuenta,
        # todo lo que no es correcto: el analista se entera en producción o al desplegar
        "fallas_o_decisiones_incorrectas": len(detalle) - cuenta["correcta"],
        # las que pasan el despliegue y llegan a ejecutarse mal
        "defectuosas_que_llegan_a_ejecucion": cuenta["error_en_ejecucion"]
        + cuenta["decision_incorrecta"],
        "centinela_rechazadas": sum(f["centinela_rechaza"] for f in detalle),
        "centinela_defectuosas_que_llegan_a_ejecucion": sum(
            not f["centinela_rechaza"] for f in detalle
        ),
        "detalle": detalle,
    }


if __name__ == "__main__":
    informe = ejecutar()
    for fila in informe["detalle"]:
        print(f"{fila['id']:4} {fila['resultado']:20} {fila['detalle']}")
    resumen = {k: v for k, v in informe.items() if k != "detalle"}
    print(json.dumps(resumen, indent=2, ensure_ascii=False))
    sys.exit(0)
