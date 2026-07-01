"""Limpieza y fusion de datos (determinista, sin dependencias externas)."""
from __future__ import annotations

from .reader import load_rows


def _norm(v, trim, lower):
    if v is None:
        return None
    s = str(v)
    if trim:
        s = s.strip()
    if lower:
        s = s.lower()
    return s


def _empty(v) -> bool:
    return v is None or (isinstance(v, str) and v.strip() == "")


def clean(headers, rows, *, dedupe_by=None, trim=True, lower=False, drop_empty=True):
    """Limpia filas. Devuelve (headers_limpios, filas_limpias, reporte)."""
    if dedupe_by:
        for k in dedupe_by:
            if k not in headers:
                raise ValueError(f"La columna '{k}' no existe. Disponibles: {headers}")

    report = {"input_rows": len(rows)}
    norm = [{h: _norm(r.get(h), trim, lower) for h in headers} for r in rows]

    if drop_empty:
        norm = [r for r in norm if not all(_empty(r.get(h)) for h in headers)]
    report["rows_after_empty"] = len(norm)

    keys = dedupe_by if dedupe_by else headers
    seen = set(); out = []; dups = 0
    for r in norm:
        sig = tuple(r.get(k) for k in keys)
        if sig in seen:
            dups += 1
            continue
        seen.add(sig); out.append(r)
    report["duplicates_removed"] = dups

    clean_headers = list(headers)
    dropped_cols = []
    if drop_empty:
        clean_headers = [h for h in headers if any(not _empty(r.get(h)) for r in out)]
        dropped_cols = [h for h in headers if h not in clean_headers]
    report["dropped_columns"] = dropped_cols
    report["output_rows"] = len(out)
    report["rows_removed_total"] = len(rows) - len(out)
    return clean_headers, out, report


def merge_files(paths):
    """Fusiona varios archivos: union de columnas (orden de aparicion) + concat de filas."""
    headers: list[str] = []
    rows: list[dict] = []
    for p in paths:
        h, rs = load_rows(p)
        for col in h:
            if col not in headers:
                headers.append(col)
        rows.extend(rs)
    rows = [{h: r.get(h) for h in headers} for r in rows]
    return headers, rows
