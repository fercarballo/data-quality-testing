"""Tests de los contratos Pandera (entrada y salida).

Verifican dos cosas: que el contrato ACEPTA datos válidos y —más importante— que
RECHAZA cada tipo de dato inválido con la violación específica. Un contrato que
solo se prueba con datos buenos no prueba nada.
"""

import pandas as pd
import pandera.errors
import pytest

from dq.contracts import RAW_TRANSACTIONS_SCHEMA


class TestRawContractAcepta:
    def test_dataset_limpio_pasa(self, clean_df):
        validated = RAW_TRANSACTIONS_SCHEMA.validate(clean_df)
        assert len(validated) == len(clean_df)


class TestRawContractRechaza:
    """Un caso por regla, para que el fallo diga exactamente qué se rompió."""

    def _fallas(self, df: pd.DataFrame) -> pd.DataFrame:
        with pytest.raises(pandera.errors.SchemaErrors) as exc:
            RAW_TRANSACTIONS_SCHEMA.validate(df, lazy=True)
        return exc.value.failure_cases

    def test_rechaza_monto_negativo(self, clean_df):
        clean_df.loc[0, "amount"] = -100.0
        fallas = self._fallas(clean_df)
        assert (fallas["check"].str.contains("greater_than")).any()

    def test_rechaza_moneda_no_soportada(self, clean_df):
        clean_df.loc[0, "currency"] = "BTC"
        fallas = self._fallas(clean_df)
        assert (fallas["failure_case"] == "BTC").any()

    def test_rechaza_transaction_id_duplicado(self, clean_df):
        clean_df.loc[1, "transaction_id"] = clean_df.loc[0, "transaction_id"]
        fallas = self._fallas(clean_df)
        assert (fallas["check"] == "field_uniqueness").any()

    def test_rechaza_account_id_nulo(self, clean_df):
        clean_df.loc[0, "account_id"] = None
        fallas = self._fallas(clean_df)
        assert (fallas["check"] == "not_nullable").any()

    def test_rechaza_fecha_invalida(self, clean_df):
        clean_df.loc[0, "created_at"] = "ayer a la tarde"
        fallas = self._fallas(clean_df)
        assert (fallas["column"] == "created_at").any()

    def test_rechaza_columna_extra(self, clean_df):
        clean_df["columna_fantasma"] = 1
        fallas = self._fallas(clean_df)
        assert (fallas["failure_case"] == "columna_fantasma").any()
