"""Orquestación del pipeline con validación en cada frontera (quality gate).

Flujo:

    CSV crudo ──▶ [contrato entrada] ──▶ transform ──▶ [contrato salida]
                                                              │
                                                              ▼
                                                     cargar a SQLite
                                                              │
                                                              ▼
                                                   [checks integridad SQL]

Si cualquier etapa falla, el pipeline aborta con un error accionable. Ese es el
comportamiento de "quality gate": los datos malos no avanzan.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
import pandera.errors

from .checks import IntegrityResult, run_integrity_checks
from .contracts import ACCOUNTS_SCHEMA, CLEAN_TRANSACTIONS_SCHEMA, RAW_TRANSACTIONS_SCHEMA
from .transform import transform_transactions


class DataQualityError(Exception):
    """Se lanza cuando una frontera de calidad rechaza los datos."""


@dataclass
class PipelineReport:
    rows_in: int
    rows_out: int
    integrity: list[IntegrityResult]

    @property
    def ok(self) -> bool:
        return all(r.passed for r in self.integrity)


def _validate(df: pd.DataFrame, schema, etapa: str) -> pd.DataFrame:
    """Aplica un contrato Pandera y convierte su error en uno de dominio, legible."""
    try:
        return schema.validate(df, lazy=True)  # lazy=True junta TODAS las violaciones
    except pandera.errors.SchemaErrors as exc:
        n = len(exc.failure_cases)
        raise DataQualityError(
            f"Contrato '{schema.name}' rechazó los datos en la etapa '{etapa}': "
            f"{n} violación(es).\n{exc.failure_cases.to_string(index=False)}"
        ) from exc


def load_to_sqlite(
    transactions: pd.DataFrame, accounts: pd.DataFrame, conn: sqlite3.Connection
) -> None:
    """Carga los datos limpios a SQLite para los checks relacionales."""
    accounts.to_sql("accounts", conn, if_exists="replace", index=False)
    transactions.to_sql("transactions", conn, if_exists="replace", index=False)


def run_pipeline(
    transactions_csv: str | Path,
    accounts_csv: str | Path,
    conn: sqlite3.Connection | None = None,
) -> PipelineReport:
    """Ejecuta el pipeline completo con todas las verificaciones."""
    raw_tx = pd.read_csv(transactions_csv)
    raw_acc = pd.read_csv(accounts_csv)

    # Frontera 1: contrato de entrada.
    raw_tx = _validate(raw_tx, RAW_TRANSACTIONS_SCHEMA, "entrada:transactions")
    raw_acc = _validate(raw_acc, ACCOUNTS_SCHEMA, "entrada:accounts")

    # Transformación.
    clean_tx = transform_transactions(raw_tx)

    # Frontera 2: contrato de salida.
    clean_tx = _validate(clean_tx, CLEAN_TRANSACTIONS_SCHEMA, "salida:transactions")

    # Carga + Frontera 3: integridad relacional en SQL.
    # Si creamos la conexión nosotros, es nuestra responsabilidad cerrarla.
    owns_conn = conn is None
    conn = conn or sqlite3.connect(":memory:")
    try:
        load_to_sqlite(clean_tx, raw_acc, conn)
        integrity = run_integrity_checks(conn)
    finally:
        if owns_conn:
            conn.close()

    report = PipelineReport(rows_in=len(raw_tx), rows_out=len(clean_tx), integrity=integrity)
    if not report.ok:
        fallidos = "\n".join(str(r) for r in integrity if not r.passed)
        raise DataQualityError(f"Checks de integridad SQL fallaron:\n{fallidos}")
    return report
