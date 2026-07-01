"""Lectura/escritura generica de CSV/Excel."""
from __future__ import annotations

import csv
from pathlib import Path


def resolve_inputs(path: str | Path) -> list[Path]:
    """Si es carpeta, devuelve todos los CSV/Excel (para fusionar). Si es archivo, [archivo]."""
    p = Path(path)
    if p.is_dir():
        cands = sorted(f for f in p.iterdir() if f.is_file() and f.suffix.lower() in (".csv", ".xlsx", ".xlsm"))
        if not cands:
            raise FileNotFoundError(f"No hay .csv/.xlsx en la carpeta: {p}")
        return list(cands)
    if not p.exists():
        raise FileNotFoundError(f"No existe: {p}")
    return [p]


def load_rows(path: str | Path) -> tuple[list[str], list[dict]]:
    p = Path(path)
    s = p.suffix.lower()
    if s == ".csv":
        with p.open(newline="", encoding="utf-8-sig") as fh:
            r = csv.DictReader(fh)
            return list(r.fieldnames or []), [dict(x) for x in r]
    if s in (".xlsx", ".xlsm"):
        from openpyxl import load_workbook
        wb = load_workbook(p, read_only=True, data_only=True)
        ws = wb.active
        it = ws.iter_rows(values_only=True)
        try:
            head = next(it)
        except StopIteration:
            return [], []
        headers = [str(h) if h is not None else f"col_{i}" for i, h in enumerate(head)]
        rows = []
        for raw in it:
            if raw is None or all(c is None for c in raw):
                continue
            rows.append({headers[i]: (raw[i] if i < len(raw) else None) for i in range(len(headers))})
        wb.close()
        return headers, rows
    raise ValueError(f"Formato no soportado: '{s}'. Usa .csv o .xlsx.")


def write_csv(headers: list[str], rows: list[dict], path: str | Path) -> Path:
    p = Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=headers)
        w.writeheader()
        for r in rows:
            w.writerow({h: ("" if r.get(h) is None else r.get(h)) for h in headers})
    return p


def write_excel(headers: list[str], rows: list[dict], path: str | Path) -> Path:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    p = Path(path); p.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook(); ws = wb.active; ws.title = "Datos"
    ws.append(headers)
    for c in ws[1]:
        c.fill = PatternFill("solid", fgColor="0F1720"); c.font = Font(color="FFFFFF", bold=True)
    for r in rows:
        ws.append([r.get(h) for h in headers])
    ws.freeze_panes = "A2"
    wb.save(p)
    return p
