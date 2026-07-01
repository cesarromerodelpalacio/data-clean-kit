"""App de escritorio de Data Clean Kit (tkinter)."""
from __future__ import annotations

import os
import sys
import traceback
from datetime import datetime
from pathlib import Path
from tkinter import (Tk, StringVar, BooleanVar, filedialog, messagebox, Frame,
                     Label, Entry, Button, Listbox, MULTIPLE, END, Checkbutton)
from tkinter import ttk

from cleankit.reader import load_rows, resolve_inputs, write_csv, write_excel
from cleankit.clean import clean, merge_files

BG = "#0f1720"; CARD = "#1b2836"; INK = "#eaf2f7"; ACC = "#2dd4bf"; MUT = "#8aa0b2"


class App:
    def __init__(self, root: Tk) -> None:
        self.root = root
        root.title("Data Clean Kit"); root.configure(bg=BG); root.geometry("600x600")
        self.path = StringVar()
        self.trim = BooleanVar(value=True); self.lower = BooleanVar(value=False)
        self.drop_empty = BooleanVar(value=True); self.excel = BooleanVar(value=True)
        self.headers: list[str] = []
        s = ttk.Style()
        try: s.theme_use("clam")
        except Exception: pass
        s.configure("Accent.TButton", background=ACC, foreground="#06231f", font=("Segoe UI", 11, "bold"), borderwidth=0, padding=10)
        s.map("Accent.TButton", background=[("active", "#26b8a6")])
        self._build()

    def _lbl(self, t):
        Label(self.root, text=t, bg=BG, fg=INK, font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=22, pady=(12, 4))

    def _build(self):
        Label(self.root, text="Data Clean Kit", bg=BG, fg=INK, font=("Segoe UI", 18, "bold")).pack(anchor="w", padx=22, pady=(18, 0))
        Label(self.root, text="Limpia y fusiona hojas: duplicados, espacios, vacios.", bg=BG, fg=MUT, font=("Segoe UI", 10)).pack(anchor="w", padx=22)

        self._lbl("1. Archivo o carpeta (carpeta = fusiona)")
        row = Frame(self.root, bg=BG); row.pack(fill="x", padx=22)
        Entry(row, textvariable=self.path, bg=CARD, fg=INK, insertbackground=INK, relief="flat", font=("Segoe UI", 10)).pack(side="left", fill="x", expand=True, ipady=6)
        Button(row, text="Archivo", command=self.pick_file, bg=CARD, fg=ACC, relief="flat", font=("Segoe UI", 10, "bold"), padx=10).pack(side="left", padx=(8, 0))
        Button(row, text="Carpeta", command=self.pick_dir, bg=CARD, fg=ACC, relief="flat", font=("Segoe UI", 10, "bold"), padx=10).pack(side="left", padx=(6, 0))

        self._lbl("2. Duplicados por columnas (opcional; nada = fila entera)")
        self.lst = Listbox(self.root, selectmode=MULTIPLE, bg=CARD, fg=INK, height=5,
                           relief="flat", highlightthickness=0, selectbackground=ACC, selectforeground="#06231f")
        self.lst.pack(fill="x", padx=22)

        opts = Frame(self.root, bg=BG); opts.pack(anchor="w", padx=20, pady=(12, 0))
        for txt, var in (("Recortar espacios", self.trim), ("Minusculas", self.lower),
                         ("Quitar vacios", self.drop_empty), ("Tambien Excel", self.excel)):
            Checkbutton(opts, text=txt, variable=var, bg=BG, fg=INK, selectcolor=CARD,
                        activebackground=BG, activeforeground=INK, font=("Segoe UI", 10)).pack(side="left", padx=(0, 12))

        ttk.Button(self.root, text="Limpiar", style="Accent.TButton", command=self.go).pack(fill="x", padx=22, pady=(22, 8))
        self.status = Label(self.root, text="Elige un archivo o carpeta.", bg=BG, fg=MUT, font=("Segoe UI", 9), wraplength=540, justify="left")
        self.status.pack(anchor="w", padx=22)

    def _load_headers(self, path):
        try:
            paths = resolve_inputs(path)
            self.headers, _ = (merge_files(paths) if len(paths) > 1 else load_rows(paths[0]))
            self.lst.delete(0, END)
            for h in self.headers:
                self.lst.insert(END, h)
            self.status.config(text=f"{len(self.headers)} columnas ({len(paths)} archivo/s).", fg=ACC)
        except Exception as e:
            self.status.config(text=f"No se pudo leer: {e}", fg="#ff7a7a")

    def pick_file(self):
        f = filedialog.askopenfilename(filetypes=[("Datos", "*.csv *.xlsx *.xlsm"), ("Todos", "*.*")])
        if f: self.path.set(f); self._load_headers(f)

    def pick_dir(self):
        d = filedialog.askdirectory()
        if d: self.path.set(d); self._load_headers(d)

    def go(self):
        if not self.path.get().strip():
            messagebox.showwarning("Falta ruta", "Elige un archivo o carpeta."); return
        try:
            paths = resolve_inputs(self.path.get())
            headers, rows = (merge_files(paths) if len(paths) > 1 else load_rows(paths[0]))
            dedupe = [self.lst.get(i) for i in self.lst.curselection()] or None
            ch, cr, rep = clean(headers, rows, dedupe_by=dedupe, trim=self.trim.get(),
                                lower=self.lower.get(), drop_empty=self.drop_empty.get())
            base = (Path(paths[0]).parent if len(paths) == 1 else Path(self.path.get())) / "cleankit_outputs"
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            csvp = write_csv(ch, cr, base / f"clean_{stamp}.csv")
            if self.excel.get():
                write_excel(ch, cr, base / f"clean_{stamp}.xlsx")
            self.status.config(text=f"Entrada {rep['input_rows']} -> salida {rep['output_rows']} "
                                     f"(dupes {rep['duplicates_removed']}). Abriendo...", fg=ACC)
            try: os.startfile(base)  # type: ignore[attr-defined]
            except Exception: pass
        except Exception as e:
            messagebox.showerror("Error", f"{e}\n\n{traceback.format_exc()}")
            self.status.config(text=f"Error: {e}", fg="#ff7a7a")


def main() -> int:
    root = Tk(); App(root); root.mainloop(); return 0


if __name__ == "__main__":
    sys.exit(main())
