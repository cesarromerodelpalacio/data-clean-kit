from pathlib import Path

import pytest

from cleankit.clean import clean, merge_files
from cleankit.reader import load_rows, write_csv

EX = Path(__file__).resolve().parents[1] / "examples" / "dirty.csv"


def test_load():
    headers, rows = load_rows(EX)
    assert headers == ["name", "email", "city", "empty_col"]
    assert len(rows) == 6


def test_clean_full():
    headers, rows = load_rows(EX)
    ch, cr, rep = clean(headers, rows)
    assert rep["input_rows"] == 6
    assert rep["duplicates_removed"] == 2      # Ana y Luis repetidos
    assert rep["output_rows"] == 3             # Ana, Luis, Marta
    assert "empty_col" not in ch               # columna vacia eliminada
    # trim aplicado
    ana = [r for r in cr if r["name"] == "Ana"][0]
    assert ana["email"] == "ana@x.com"


def test_dedupe_by_column():
    headers, rows = load_rows(EX)
    ch, cr, rep = clean(headers, rows, dedupe_by=["city"])
    # ciudades unicas tras trim: Madrid, Sevilla -> 2
    assert rep["output_rows"] == 2


def test_dedupe_bad_column():
    headers, rows = load_rows(EX)
    with pytest.raises(ValueError):
        clean(headers, rows, dedupe_by=["nope"])


def test_keep_empty():
    headers, rows = load_rows(EX)
    ch, cr, rep = clean(headers, rows, drop_empty=False)
    assert "empty_col" in ch  # no se elimina


def test_merge(tmp_path):
    a = tmp_path / "a.csv"; b = tmp_path / "b.csv"
    write_csv(["name", "x"], [{"name": "A", "x": "1"}], a)
    write_csv(["name", "y"], [{"name": "B", "y": "2"}], b)
    headers, rows = merge_files([a, b])
    assert headers == ["name", "x", "y"]
    assert len(rows) == 2
    assert rows[1]["x"] is None  # B no tenia columna x
