"""CLI de Data Clean Kit."""
from __future__ import annotations

import argparse
import sys
from datetime import datetime
from pathlib import Path

from . import __version__
from .clean import clean, merge_files
from .reader import load_rows, resolve_inputs, write_csv, write_excel


def build_parser():
    p = argparse.ArgumentParser(prog="cleankit",
        description="Limpia y fusiona CSV/Excel: dedupe, normaliza, quita vacios, une hojas.")
    p.add_argument("input", help="Archivo o carpeta (carpeta = fusiona todos los CSV/Excel)")
    p.add_argument("--dedupe-by", action="append", dest="dedupe_by",
                   help="Columna clave para duplicados (repetible). Si se omite, usa toda la fila.")
    p.add_argument("--no-trim", action="store_true", help="No recortar espacios.")
    p.add_argument("--lower", action="store_true", help="Pasar texto a minusculas.")
    p.add_argument("--keep-empty", action="store_true", help="No eliminar filas/columnas vacias.")
    p.add_argument("-o", "--output", default="outputs", help="Carpeta de salida.")
    p.add_argument("--excel", action="store_true", help="Salida tambien en .xlsx.")
    p.add_argument("--version", action="version", version=f"cleankit {__version__}")
    return p


def run(args):
    paths = resolve_inputs(args.input)
    if len(paths) > 1:
        headers, rows = merge_files(paths)
        print(f"[cleankit] Fusionados {len(paths)} archivos -> {len(rows)} filas, {len(headers)} columnas.")
    else:
        headers, rows = load_rows(paths[0])

    ch, cr, rep = clean(headers, rows, dedupe_by=args.dedupe_by, trim=not args.no_trim,
                        lower=args.lower, drop_empty=not args.keep_empty)

    out = Path(args.output); stamp = datetime.now().strftime("%Y%m%d_%H%M")
    csv_path = write_csv(ch, cr, out / f"clean_{stamp}.csv")
    print(f"[cleankit] CSV -> {csv_path}")
    if args.excel:
        print(f"[cleankit] Excel -> {write_excel(ch, cr, out / f'clean_{stamp}.xlsx')}")
    print(f"[cleankit] Entrada: {rep['input_rows']} filas | duplicados: {rep['duplicates_removed']} | "
          f"quitadas: {rep['rows_removed_total']} | salida: {rep['output_rows']} filas.")
    if rep["dropped_columns"]:
        print(f"[cleankit] Columnas vacias eliminadas: {rep['dropped_columns']}")
    return 0


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        return run(args)
    except (FileNotFoundError, ValueError) as e:
        print(f"[cleankit] Error: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
