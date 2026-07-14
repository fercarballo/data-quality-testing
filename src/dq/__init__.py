"""dq — data quality testing para un pipeline ETL de Nexo Finanzas (ficticio).

Valida en tres fronteras: contrato de entrada, contrato de salida y checks de
integridad SQL post-carga. Ver `pipeline.run_pipeline`.
"""

from .pipeline import DataQualityError, PipelineReport, run_pipeline

__all__ = ["run_pipeline", "PipelineReport", "DataQualityError"]
