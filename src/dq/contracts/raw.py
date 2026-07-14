"""Contratos de entrada: qué esperamos de los datos crudos.

El schema crudo es deliberadamente estricto en los *tipos y dominios* pero acepta
la realidad de un archivo externo. Su trabajo es **rechazar en la puerta** lo que
no cumple, con un error que dice exactamente qué fila y qué regla falló.
"""

from __future__ import annotations

import pandas as pd
from pandera.pandas import Check, Column, DataFrameSchema

CURRENCIES = ["ARS", "USD"]
TX_TYPES = ["credit", "debit"]
TX_STATUS = ["settled", "pending", "reversed"]

# Regex de identificadores del ecosistema Nexo Finanzas.
_TX_ID = r"^TX-\d{3,}$"
_ACC_ID = r"^ACC-\d{2,}$"

RAW_TRANSACTIONS_SCHEMA = DataFrameSchema(
    name="raw_transactions",
    strict=True,          # columnas de más = error (esquema cerrado)
    coerce=True,          # normaliza tipos donde es seguro (str→float, etc.)
    columns={
        "transaction_id": Column(str, Check.str_matches(_TX_ID), nullable=False, unique=True),
        "account_id": Column(str, Check.str_matches(_ACC_ID), nullable=False),
        # amount debe ser estrictamente positivo: el signo lo lleva `type`, no el monto.
        "amount": Column(float, Check.gt(0), nullable=False),
        "currency": Column(str, Check.isin(CURRENCIES), nullable=False),
        "type": Column(str, Check.isin(TX_TYPES), nullable=False),
        "status": Column(str, Check.isin(TX_STATUS), nullable=False),
        # created_at: debe parsear como fecha. Se valida con un Check custom.
        "created_at": Column(
            str,
            Check(
                lambda s: pd.to_datetime(s, errors="coerce", format="ISO8601").notna(),
                element_wise=False,
                error="created_at debe ser una fecha/hora ISO válida",
            ),
            nullable=False,
        ),
    },
)

ACCOUNTS_SCHEMA = DataFrameSchema(
    name="accounts",
    strict=True,
    coerce=True,
    columns={
        "account_id": Column(str, Check.str_matches(_ACC_ID), nullable=False, unique=True),
        "holder": Column(str, Check.str_length(min_value=1), nullable=False),
        "opened_at": Column(str, nullable=False),
    },
)
