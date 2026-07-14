"""Contrato de salida: qué *garantizamos* aguas abajo.

Este schema valida el resultado de la transformación. Si el transform introduce un
bug (un `amount_ars` negativo, una columna derivada mal calculada), este contrato lo
frena antes de que los datos malos lleguen a la base o a un dashboard.
"""

from __future__ import annotations

from pandera.pandas import Check, Column, DataFrameSchema

CLEAN_TRANSACTIONS_SCHEMA = DataFrameSchema(
    name="clean_transactions",
    strict=True,
    coerce=True,
    columns={
        "transaction_id": Column(str, nullable=False, unique=True),
        "account_id": Column(str, nullable=False),
        "amount": Column(float, Check.gt(0), nullable=False),
        "currency": Column(str, Check.isin(["ARS", "USD"]), nullable=False),
        "type": Column(str, Check.isin(["credit", "debit"]), nullable=False),
        "status": Column(str, nullable=False),
        "created_at": Column("datetime64[ns]", nullable=False),
        # Columna derivada: monto normalizado a ARS. Debe ser positiva.
        "amount_ars": Column(float, Check.gt(0), nullable=False),
        # Flag derivado de negocio.
        "is_high_value": Column(bool, nullable=False),
        # Signo contable derivado de `type` (+credit / -debit).
        "signed_amount_ars": Column(float, nullable=False),
    },
    checks=[
        # Invariante de dataset: un crédito nunca es negativo y un débito nunca positivo.
        Check(
            lambda df: (
                ((df["type"] == "credit") & (df["signed_amount_ars"] > 0))
                | ((df["type"] == "debit") & (df["signed_amount_ars"] < 0))
            ),
            error="signed_amount_ars no respeta el signo de `type`",
        ),
    ],
)
