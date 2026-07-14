"""Tests de la transformación: que las columnas derivadas se calculen bien."""

import pandas as pd

from dq.transform import HIGH_VALUE_THRESHOLD_ARS, USD_TO_ARS, transform_transactions


def _row(**kw):
    base = dict(
        transaction_id="TX-1",
        account_id="ACC-01",
        amount=100.0,
        currency="ARS",
        type="credit",
        status="settled",
        created_at="2026-07-01T09:00:00",
    )
    base.update(kw)
    return base


class TestAmountArs:
    def test_ars_se_mantiene(self):
        out = transform_transactions(pd.DataFrame([_row(amount=5000.0, currency="ARS")]))
        assert out.loc[0, "amount_ars"] == 5000.0

    def test_usd_se_convierte(self):
        out = transform_transactions(pd.DataFrame([_row(amount=10.0, currency="USD")]))
        assert out.loc[0, "amount_ars"] == 10.0 * USD_TO_ARS


class TestSignedAmount:
    def test_credito_positivo(self):
        out = transform_transactions(pd.DataFrame([_row(type="credit", amount=100.0)]))
        assert out.loc[0, "signed_amount_ars"] > 0

    def test_debito_negativo(self):
        out = transform_transactions(pd.DataFrame([_row(type="debit", amount=100.0)]))
        assert out.loc[0, "signed_amount_ars"] < 0


class TestHighValueFlag:
    def test_bajo_umbral_es_false(self):
        out = transform_transactions(pd.DataFrame([_row(amount=100.0, currency="ARS")]))
        assert not out.loc[0, "is_high_value"]

    def test_en_umbral_es_true(self):
        out = transform_transactions(
            pd.DataFrame([_row(amount=HIGH_VALUE_THRESHOLD_ARS, currency="ARS")])
        )
        assert bool(out.loc[0, "is_high_value"]) is True


class TestFechas:
    def test_created_at_es_datetime(self):
        out = transform_transactions(pd.DataFrame([_row()]))
        assert pd.api.types.is_datetime64_any_dtype(out["created_at"])
