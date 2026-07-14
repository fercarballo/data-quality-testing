"""CLI del pipeline: `python -m dq <transactions.csv> <accounts.csv>`.

Devuelve exit code 0 si la calidad pasa, 1 si el quality gate rechaza los datos.
Pensado para usarse como paso de un pipeline de CI/CD.
"""

from __future__ import annotations

import sys

from .pipeline import DataQualityError, run_pipeline


def main(argv: list[str] | None = None) -> int:
    argv = argv if argv is not None else sys.argv[1:]
    if len(argv) != 2:
        print("uso: python -m dq <transactions.csv> <accounts.csv>", file=sys.stderr)
        return 2

    transactions_csv, accounts_csv = argv
    try:
        report = run_pipeline(transactions_csv, accounts_csv)
    except DataQualityError as exc:
        print("❌ QUALITY GATE: RECHAZADO\n", file=sys.stderr)
        print(exc, file=sys.stderr)
        return 1

    print(f"✅ QUALITY GATE: OK — {report.rows_in} filas validadas y cargadas")
    for check in report.integrity:
        print(f"   {check}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
