"""Contratos de datos (schemas Pandera).

Separar el contrato de *entrada* (lo que llega, potencialmente sucio) del contrato
de *salida* (lo que garantizamos aguas abajo) es la idea central: cada frontera del
pipeline tiene su verificación explícita.
"""

from .raw import ACCOUNTS_SCHEMA, RAW_TRANSACTIONS_SCHEMA
from .transformed import CLEAN_TRANSACTIONS_SCHEMA

__all__ = ["RAW_TRANSACTIONS_SCHEMA", "ACCOUNTS_SCHEMA", "CLEAN_TRANSACTIONS_SCHEMA"]
