"""Checks de integridad en SQL, ejecutados *después* de cargar a la base.

Por qué en SQL y no en pandas: hay propiedades que solo tienen sentido con todos los
datos ya juntos y relacionados —integridad referencial entre tablas, unicidad global,
reconciliación de sumas—. Son exactamente las que un contrato de dataframe (una tabla
a la vez) no cubre bien, y las que en producción se rompen de verdad.

Cada check es una consulta que devuelve las filas *ofensoras*. Cero filas = check OK.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass


@dataclass
class IntegrityResult:
    name: str
    passed: bool
    offending_rows: int
    detail: str

    def __str__(self) -> str:
        estado = "OK " if self.passed else "FALLA"
        return f"[{estado}] {self.name} — {self.detail}"


# Cada check: (nombre, descripción, SQL que devuelve filas que VIOLAN la regla).
_CHECKS: list[tuple[str, str, str]] = [
    (
        "integridad_referencial",
        "toda transacción referencia una cuenta existente",
        """
        SELECT t.transaction_id
        FROM transactions t
        LEFT JOIN accounts a ON t.account_id = a.account_id
        WHERE a.account_id IS NULL
        """,
    ),
    (
        "unicidad_transaction_id",
        "no hay transaction_id duplicados en la base",
        """
        SELECT transaction_id
        FROM transactions
        GROUP BY transaction_id
        HAVING COUNT(*) > 1
        """,
    ),
    (
        "montos_positivos",
        "ningún amount_ars es <= 0",
        "SELECT transaction_id FROM transactions WHERE amount_ars <= 0",
    ),
    (
        "coherencia_de_signo",
        "el signo de signed_amount_ars coincide con el tipo",
        """
        SELECT transaction_id FROM transactions
        WHERE (type = 'credit' AND signed_amount_ars <= 0)
           OR (type = 'debit'  AND signed_amount_ars >= 0)
        """,
    ),
    (
        "reconciliacion_por_cuenta",
        "el balance por cuenta = suma de montos con signo (sin pérdida de precisión)",
        """
        SELECT account_id FROM (
            SELECT account_id,
                   ROUND(SUM(signed_amount_ars), 2) AS balance,
                   ROUND(SUM(CASE WHEN type='credit'
                                  THEN amount_ars ELSE -amount_ars END), 2) AS control
            FROM transactions
            GROUP BY account_id
        ) WHERE balance <> control
        """,
    ),
]


def run_integrity_checks(conn: sqlite3.Connection) -> list[IntegrityResult]:
    """Corre todos los checks y devuelve un resultado por cada uno."""
    results: list[IntegrityResult] = []
    cur = conn.cursor()
    for name, desc, sql in _CHECKS:
        offending = cur.execute(sql).fetchall()
        n = len(offending)
        results.append(
            IntegrityResult(
                name=name,
                passed=(n == 0),
                offending_rows=n,
                detail=desc if n == 0 else f"{desc} — {n} fila(s) violan la regla",
            )
        )
    return results
