"""Tests de los checks de integridad SQL.

El caso estrella: `test_detecta_transaccion_huerfana` usa un dataset que pasa el
contrato de dataframe fila a fila, pero viola la integridad referencial entre tablas.
Es la prueba de que el nivel SQL cubre lo que el contrato no puede ver.
"""

import sqlite3

import pandas as pd
import pytest

from dq.checks import run_integrity_checks
from dq.pipeline import load_to_sqlite
from dq.transform import transform_transactions


@pytest.fixture
def conn():
    c = sqlite3.connect(":memory:")
    yield c
    c.close()


def _load(conn, tx_csv, accounts_csv):
    tx = transform_transactions(pd.read_csv(tx_csv))
    acc = pd.read_csv(accounts_csv)
    load_to_sqlite(tx, acc, conn)


class TestChecksPasanConDatosLimpios:
    def test_todos_los_checks_ok(self, conn, clean_csv, accounts_csv):
        _load(conn, clean_csv, accounts_csv)
        results = run_integrity_checks(conn)
        assert all(r.passed for r in results)
        assert len(results) == 5  # los 5 checks corren


class TestChecksDetectanProblemas:
    def test_detecta_transaccion_huerfana(self, conn, orphan_csv, accounts_csv):
        # ACC-77 no existe en accounts: pasa el contrato de fila, falla la integridad referencial.
        _load(conn, orphan_csv, accounts_csv)
        results = {r.name: r for r in run_integrity_checks(conn)}
        assert results["integridad_referencial"].passed is False
        assert results["integridad_referencial"].offending_rows == 1

    def test_detecta_duplicado_a_nivel_base(self, conn, accounts_csv):
        # Inserta el mismo id dos veces directo en la base (bypass del contrato).
        tx = transform_transactions(pd.read_csv("data/raw/transactions_clean.csv")).head(1)
        dup = pd.concat([tx, tx], ignore_index=True)
        acc = pd.read_csv(accounts_csv)
        load_to_sqlite(dup, acc, conn)
        results = {r.name: r for r in run_integrity_checks(conn)}
        assert results["unicidad_transaction_id"].passed is False
