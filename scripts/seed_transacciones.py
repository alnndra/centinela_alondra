"""Genera transacciones sintéticas reproducibles y las guarda en CSV.

Uso: python scripts/seed_transacciones.py [--n 10000] [--semilla 42] [--salida RUTA.csv]
"""

import argparse
import csv
from pathlib import Path

from centinela.runtime.transacciones import generar_transacciones


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--n", type=int, default=10_000, help="cantidad de transacciones")
    parser.add_argument("--semilla", type=int, default=42, help="semilla del generador")
    parser.add_argument("--salida", type=Path, default=Path("reports/transacciones.csv"))
    args = parser.parse_args()

    transacciones = generar_transacciones(args.n, args.semilla)
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    with args.salida.open("w", newline="", encoding="utf-8") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(transacciones[0]))
        escritor.writeheader()
        escritor.writerows(transacciones)
    print(f"{len(transacciones)} transacciones (semilla {args.semilla}) en {args.salida}")


if __name__ == "__main__":
    main()
