"""Fixtures compartidas: rutas a datasets y helpers."""

from pathlib import Path

import pandas as pd
import pytest

DATA = Path(__file__).resolve().parent.parent / "data" / "raw"


@pytest.fixture
def clean_csv() -> Path:
    return DATA / "transactions_clean.csv"


@pytest.fixture
def dirty_csv() -> Path:
    return DATA / "transactions_dirty.csv"


@pytest.fixture
def orphan_csv() -> Path:
    """Válido fila a fila, pero con una transacción huérfana (cuenta inexistente)."""
    return DATA / "transactions_orphan.csv"


@pytest.fixture
def accounts_csv() -> Path:
    return DATA / "accounts.csv"


@pytest.fixture
def clean_df(clean_csv) -> pd.DataFrame:
    return pd.read_csv(clean_csv)
