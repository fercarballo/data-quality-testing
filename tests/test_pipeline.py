"""Tests end-to-end del pipeline (el quality gate completo)."""

import pytest

from dq import DataQualityError, run_pipeline


class TestPipelineFelizPath:
    def test_dataset_limpio_produce_reporte_ok(self, clean_csv, accounts_csv):
        report = run_pipeline(clean_csv, accounts_csv)
        assert report.ok
        assert report.rows_in == report.rows_out == 8
        assert all(c.passed for c in report.integrity)


class TestPipelineFalla:
    def test_dataset_sucio_aborta_en_contrato_de_entrada(self, dirty_csv, accounts_csv):
        with pytest.raises(DataQualityError) as exc:
            run_pipeline(dirty_csv, accounts_csv)
        assert "raw_transactions" in str(exc.value)

    def test_dataset_huerfano_aborta_en_integridad_sql(self, orphan_csv, accounts_csv):
        # Pasa los contratos de dataframe pero cae en el gate de integridad SQL.
        with pytest.raises(DataQualityError) as exc:
            run_pipeline(orphan_csv, accounts_csv)
        assert "integridad" in str(exc.value).lower()
