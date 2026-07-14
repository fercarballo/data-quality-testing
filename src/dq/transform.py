"""Transformación: de transacciones crudas a limpias y enriquecidas.

Reglas de negocio aplicadas:
- Normalizar `created_at` a datetime real.
- Derivar `amount_ars` (monto en pesos) con un tipo de cambio de referencia.
- Derivar `signed_amount_ars` (+credit / -debit) para reconciliación contable.
- Derivar `is_high_value` (umbral de negocio).

La transformación NO valida: de eso se encargan los contratos, antes y después.
Separar transformación de validación mantiene cada pieza con una sola responsabilidad.
"""

from __future__ import annotations

import pandas as pd

# Tipo de cambio de referencia (ficticio, del ecosistema Nexo Finanzas).
USD_TO_ARS = 1000.0
HIGH_VALUE_THRESHOLD_ARS = 1_000_000.0


def transform_transactions(raw: pd.DataFrame) -> pd.DataFrame:
    """Aplica las reglas de negocio y devuelve el dataframe enriquecido."""
    df = raw.copy()

    df["created_at"] = pd.to_datetime(df["created_at"], format="ISO8601")

    # Monto normalizado a ARS.
    df["amount_ars"] = df.apply(
        lambda r: r["amount"] if r["currency"] == "ARS" else r["amount"] * USD_TO_ARS,
        axis=1,
    ).astype(float)

    # Signo contable: crédito suma, débito resta.
    df["signed_amount_ars"] = df.apply(
        lambda r: r["amount_ars"] if r["type"] == "credit" else -r["amount_ars"],
        axis=1,
    ).astype(float)

    # Flag de negocio.
    df["is_high_value"] = df["amount_ars"] >= HIGH_VALUE_THRESHOLD_ARS

    return df
