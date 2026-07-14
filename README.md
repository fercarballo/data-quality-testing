# data-quality-testing

[![CI](https://github.com/fercarballo/data-quality-testing/actions/workflows/ci.yml/badge.svg)](https://github.com/fercarballo/data-quality-testing/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11%20|%203.12%20|%203.13-blue)
![Coverage](https://img.shields.io/badge/coverage-100%25-brightgreen)

**Validar datos también es testear.** Este repo trata un pipeline ETL como un sistema que
merece pruebas: contratos de datos con **Pandera** en cada frontera + **checks de integridad
SQL** post-carga, todo como un **quality gate** que frena los datos malos antes de que
lleguen a una base o un dashboard.

> Dominio: transacciones de **Nexo Finanzas** (fintech ficticia). Datos 100% inventados.

---

## La idea en un diagrama

```text
   transactions.csv                accounts.csv
        │                               │
        ▼                               ▼
 ┌──────────────────────────────────────────────┐
 │  FRONTERA 1 — Contrato de ENTRADA (Pandera)   │  ← ¿los datos crudos cumplen
 │  tipos, dominios, unicidad, no-nulos, fechas  │     tipo/dominio/unicidad?
 └──────────────────────────────────────────────┘
        │  (si algo no cumple → RECHAZO con detalle de fila y regla)
        ▼
 ┌──────────────────────────────────────────────┐
 │  TRANSFORM — reglas de negocio                │  ← amount_ars, signed_amount,
 │  (solo transforma, no valida)                 │     is_high_value, fechas
 └──────────────────────────────────────────────┘
        │
        ▼
 ┌──────────────────────────────────────────────┐
 │  FRONTERA 2 — Contrato de SALIDA (Pandera)    │  ← ¿la transformación
 │  garantías sobre columnas derivadas           │     produjo datos válidos?
 └──────────────────────────────────────────────┘
        │
        ▼   cargar a SQLite
 ┌──────────────────────────────────────────────┐
 │  FRONTERA 3 — Integridad SQL (relacional)     │  ← integridad referencial,
 │  lo que un contrato de UNA tabla no ve        │     unicidad global, reconciliación
 └──────────────────────────────────────────────┘
        │
        ▼
   ✅ datos confiables   /   ❌ quality gate rechaza (exit 1)
```

**Por qué tres fronteras y no una:** cada nivel atrapa una clase distinta de problema.

| Frontera | Herramienta | Atrapa | Ejemplo que SOLO este nivel ve |
|---|---|---|---|
| Entrada | Pandera | tipo/dominio/unicidad por columna | `currency = "BTC"`, monto negativo |
| Salida | Pandera | bugs de la transformación | un `amount_ars` derivado negativo |
| SQL | SQL relacional | integridad **entre tablas** | transacción que apunta a una cuenta inexistente |

El caso más ilustrativo: una transacción con `account_id = "ACC-77"` **pasa** los contratos
de dataframe (tiene el formato correcto), pero **falla** el check SQL de integridad
referencial porque esa cuenta no existe. Un contrato de una tabla no puede verlo; SQL sí.

---

## Cómo correrlo

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# Tests + cobertura
pytest --cov

# El quality gate como CLI (exit 0 = ok, 1 = rechazado)
python -m dq data/raw/transactions_clean.csv  data/raw/accounts.csv   # ✅ pasa
python -m dq data/raw/transactions_orphan.csv data/raw/accounts.csv   # ❌ rechaza
```

---

## Estructura

```text
src/dq/
  contracts/
    raw.py          contrato de ENTRADA (transacciones + cuentas)
    transformed.py  contrato de SALIDA (columnas derivadas + invariantes)
  checks/
    sql_integrity.py  5 checks relacionales en SQL
  transform.py      reglas de negocio (solo transforma)
  pipeline.py       orquesta las 3 fronteras (el quality gate)
  __main__.py       CLI

tests/
  test_contracts.py      acepta lo válido / rechaza cada tipo de inválido
  test_transform.py      columnas derivadas correctas
  test_sql_integrity.py  incl. el caso de la transacción huérfana
  test_pipeline.py       end-to-end del gate

data/raw/
  transactions_clean.csv   pasa todo
  transactions_dirty.csv   falla en el contrato de entrada (6 problemas)
  transactions_orphan.csv  pasa contratos, falla integridad SQL
```

## Documentación

- [`docs/las-tres-fronteras.md`](docs/las-tres-fronteras.md) — qué atrapa cada nivel y por qué no alcanza con uno.
- [`docs/contract-vs-integrity.md`](docs/contract-vs-integrity.md) — Pandera vs SQL: cuándo usar cada uno.

## Repos relacionados

- [`pytest-api-suite`](https://github.com/fercarballo/pytest-api-suite) — la misma filosofía de testing por niveles, aplicada a una API REST.

---

_Autor: Fernando Carballo · QA Automation / SDET — [fercarballo.com](https://fercarballo.com)_
