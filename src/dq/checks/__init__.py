"""Checks de integridad a nivel base de datos (post-carga)."""

from .sql_integrity import IntegrityResult, run_integrity_checks

__all__ = ["run_integrity_checks", "IntegrityResult"]
