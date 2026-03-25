from __future__ import annotations

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from .controller import StatsController
from .model import StatsOptions


class MainWindow(tk.Tk):
    def __init__(self, controller: StatsController) -> None:
        super().__init__()
        self.controller = controller

        self.title("MSTAT Clone — Statistiques descriptives")
        self.geometry("1280x780")
        self.configure(bg="#eef2f7")

        self.selected_file = tk.StringVar(value="Aucun fichier")
        self.round_digits = tk.IntVar(value=4)
        self.include_missing = tk.BooleanVar(value=False)
        self.export_format = tk.StringVar(value="csv")

        self._apply_style()
        self._build_layout()

    def _apply_style(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background="#eef2f7")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("TLabel", background="#eef2f7", font=("Segoe UI", 10))
        style.configure("Title.TLabel", font=("Segoe UI", 18, "bold"), foreground="#1f2937")
        style.configure("Subtitle.TLabel", font=("Segoe UI", 10), foreground="#4b5563")
        style.configure("Primary.TButton", font=("Segoe UI", 10, "bold"), padding=6)

    def _build_layout(self) -> None:
        root = ttk.Frame(self)
        root.pack(fill="both", expand=True, padx=14, pady=14)

        header = ttk.Frame(root, style="Card.TFrame", padding=12)
        header.pack(fill="x", pady=(0, 10))
        ttk.Label(header, text="Module Statistiques Descriptives", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="Importer des données, sélectionner les variables, calculer puis exporter les résultats.",
            style="Subtitle.TLabel",
        ).pack(anchor="w", pady=(3, 0))

        controls = ttk.Frame(root, style="Card.TFrame", padding=12)
        controls.pack(fill="x", pady=(0, 10))

        ttk.Button(controls, text="Importer dataset", style="Primary.TButton", command=self.on_import).grid(
            row=0, column=0, padx=5, pady=4
        )
        ttk.Label(controls, textvariable=self.selected_file).grid(row=0, column=1, padx=6, sticky="w")

        ttk.Label(controls, text="Décimales").grid(row=1, column=0, sticky="w", padx=5)
        ttk.Spinbox(controls, from_=0, to=10, textvariable=self.round_digits, width=5).grid(
            row=1, column=1, sticky="w", padx=6
        )
        ttk.Checkbutton(controls, text="Inclure valeurs manquantes", variable=self.include_missing).grid(
            row=1, column=2, sticky="w", padx=8
        )

        ttk.Button(controls, text="Calculer", style="Primary.TButton", command=self.on_compute).grid(
            row=1, column=3, padx=10
        )

        notebook = ttk.Notebook(root)
        notebook.pack(fill="both", expand=True)

        self.preview_frame = ttk.Frame(notebook)
        self.result_frame = ttk.Frame(notebook)
        self.chart_frame = ttk.Frame(notebook)

        notebook.add(self.preview_frame, text="Aperçu")
        notebook.add(self.result_frame, text="Résultats")
        notebook.add(self.chart_frame, text="Graphique")

        self.columns_list = tk.Listbox(controls, selectmode=tk.MULTIPLE, width=45, height=6)
        self.columns_list.grid(row=2, column=0, columnspan=3, sticky="we", padx=6, pady=8)

        export_row = ttk.Frame(controls)
        export_row.grid(row=2, column=3, sticky="ne")
        ttk.Combobox(export_row, textvariable=self.export_format, values=["csv", "xlsx", "json"], width=8).pack(
            side="left", padx=4
        )
        ttk.Button(export_row, text="Exporter", command=self.on_export).pack(side="left", padx=4)

        self.preview_tree = self._create_tree(self.preview_frame)
        self.result_tree = self._create_tree(self.result_frame)
        self._build_chart_canvas()

    def _create_tree(self, parent: ttk.Frame) -> ttk.Treeview:
        wrapper = ttk.Frame(parent)
        wrapper.pack(fill="both", expand=True)
        tree = ttk.Treeview(wrapper, show="headings")
        ybar = ttk.Scrollbar(wrapper, orient="vertical", command=tree.yview)
        xbar = ttk.Scrollbar(wrapper, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=ybar.set, xscrollcommand=xbar.set)
        tree.pack(side="left", fill="both", expand=True)
        ybar.pack(side="right", fill="y")
        xbar.pack(side="bottom", fill="x")
        return tree

    def _build_chart_canvas(self) -> None:
        self.figure = Figure(figsize=(7, 4), dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.chart_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def _fill_tree(self, tree: ttk.Treeview, rows: list[list[str]], columns: list[str]) -> None:
        tree.delete(*tree.get_children())
        tree["columns"] = columns
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120, anchor="center")
        for row in rows:
            tree.insert("", "end", values=row)

    def on_import(self) -> None:
        path = filedialog.askopenfilename(filetypes=[("Data files", "*.csv *.txt *.xlsx *.xls")])
        if not path:
            return
        try:
            self.controller.import_dataset(path)
            self.selected_file.set(path)
            preview = self.controller.preview(12)
            self._fill_tree(self.preview_tree, preview.astype(str).values.tolist(), list(preview.columns))

            self.columns_list.delete(0, tk.END)
            for name in self.controller.numeric_columns():
                self.columns_list.insert(tk.END, name)
        except Exception as err:
            messagebox.showerror("Erreur import", str(err))

    def on_compute(self) -> None:
        indices = self.columns_list.curselection()
        columns = [self.columns_list.get(i) for i in indices]
        try:
            options = StatsOptions(
                include_missing=self.include_missing.get(),
                round_digits=self.round_digits.get(),
            )
            result = self.controller.compute_stats(columns, options)
            frame = result.summary_table.reset_index().astype(str)
            self._fill_tree(self.result_tree, frame.values.tolist(), list(frame.columns))
            self._draw_chart(result)
            messagebox.showinfo("Calcul terminé", "Les statistiques descriptives ont été calculées.")
        except Exception as err:
            messagebox.showerror("Erreur calcul", str(err))

    def _draw_chart(self, result) -> None:
        self.ax.clear()
        metric = "mean" if "mean" in result.summary_table.columns else result.summary_table.columns[0]
        values = result.summary_table[metric].dropna()
        self.ax.bar(values.index.astype(str), values.values, color="#3b82f6")
        self.ax.set_title(f"Comparaison des variables ({metric})")
        self.ax.tick_params(axis="x", labelrotation=25)
        self.ax.set_ylabel(metric)
        self.figure.tight_layout()
        self.canvas.draw_idle()

    def on_export(self) -> None:
        ext = self.export_format.get()
        target = filedialog.asksaveasfilename(defaultextension=f".{ext}", filetypes=[(ext.upper(), f"*.{ext}")])
        if not target:
            return
        try:
            path = self.controller.export_results(ext, target)
            messagebox.showinfo("Export réussi", f"Résultats exportés vers:\n{path}")
        except Exception as err:
            messagebox.showerror("Erreur export", str(err))
