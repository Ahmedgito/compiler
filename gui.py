"""
gui.py
======
Graphical front-end (Tkinter) for the Lexical Analyzer.

Screen layout
-------------
  Top    : toolbar  -> Open File | Analyze | Load Sample | Clear
  Left   : source code editor (type here or load a file)
  Right  : tabbed views
             - Tokens       : the token stream
             - Symbol Table : every identifier and its information
             - Errors       : lexical errors with location and message
  Bottom : status bar with summary counts

This file only deals with presentation. All real work (tokenizing, building
the symbol table, detecting errors) is done by the Lexer in lexer.py.
"""

import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from lexer import Lexer

# Folder that holds the example programs shipped with the project.
SAMPLES_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "samples")


class LexicalAnalyzerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Lexical Analyzer  -  CS3510 Compiler Construction")
        self.root.geometry("1050x650")
        self.mono = ("Consolas", 11)

        self._build_toolbar()
        self._build_main_area()
        self._build_status_bar()

    # ------------------------------------------------------------------ #
    # Building the widgets
    # ------------------------------------------------------------------ #
    def _build_toolbar(self):
        bar = ttk.Frame(self.root, padding=6)
        bar.pack(side=tk.TOP, fill=tk.X)

        ttk.Button(bar, text="Open File",   command=self.open_file).pack(side=tk.LEFT, padx=3)
        ttk.Button(bar, text="Load Sample", command=self.load_sample).pack(side=tk.LEFT, padx=3)
        ttk.Button(bar, text="Analyze",     command=self.analyze).pack(side=tk.LEFT, padx=3)
        ttk.Button(bar, text="Clear",       command=self.clear_all).pack(side=tk.LEFT, padx=3)

    def _build_main_area(self):
        # A horizontal split: editor on the left, results on the right.
        paned = ttk.PanedWindow(self.root, orient=tk.HORIZONTAL)
        paned.pack(fill=tk.BOTH, expand=True, padx=6, pady=3)

        # ---- Left: source code editor --------------------------------- #
        left = ttk.LabelFrame(paned, text="Source Code")
        self.source_text = tk.Text(left, wrap=tk.NONE, font=self.mono,
                                   undo=True)
        y_scroll = ttk.Scrollbar(left, orient=tk.VERTICAL,
                                 command=self.source_text.yview)
        self.source_text.configure(yscrollcommand=y_scroll.set)
        y_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.source_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        paned.add(left, weight=1)

        # ---- Right: tabbed results ------------------------------------ #
        notebook = ttk.Notebook(paned)
        self.token_tree = self._make_tree(
            notebook, "Tokens",
            columns=("#", "Type", "Lexeme", "Line", "Column"),
            widths=(40, 120, 200, 60, 70))
        self.symbol_tree = self._make_tree(
            notebook, "Symbol Table",
            columns=("#", "Name", "Type", "First Line", "First Col", "Count"),
            widths=(40, 160, 90, 80, 80, 60))
        self.error_tree = self._make_tree(
            notebook, "Errors",
            columns=("#", "Message", "Lexeme", "Line", "Column"),
            widths=(40, 280, 140, 60, 70))
        paned.add(notebook, weight=1)

    def _make_tree(self, notebook, title, columns, widths):
        """Create one results tab containing a scrollable table (Treeview)."""
        frame = ttk.Frame(notebook)
        notebook.add(frame, text=title)

        tree = ttk.Treeview(frame, columns=columns, show="headings")
        for col, width in zip(columns, widths):
            tree.heading(col, text=col)
            anchor = tk.W if col in ("Type", "Lexeme", "Name", "Message") else tk.CENTER
            tree.column(col, width=width, anchor=anchor)

        y_scroll = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=y_scroll.set)
        y_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        return tree

    def _build_status_bar(self):
        self.status = tk.StringVar(value="Ready. Type or load source code, then click Analyze.")
        bar = ttk.Label(self.root, textvariable=self.status,
                        relief=tk.SUNKEN, anchor=tk.W, padding=4)
        bar.pack(side=tk.BOTTOM, fill=tk.X)

    # ------------------------------------------------------------------ #
    # Button actions
    # ------------------------------------------------------------------ #
    def open_file(self):
        path = filedialog.askopenfilename(
            title="Open source file",
            filetypes=[("Source files", "*.c *.txt *.cpp *.java"), ("All files", "*.*")])
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
        except OSError as exc:
            messagebox.showerror("Could not open file", str(exc))
            return
        self.source_text.delete("1.0", tk.END)
        self.source_text.insert("1.0", content)
        self.status.set(f"Loaded: {path}")

    def load_sample(self):
        """Load the first sample program if the samples folder exists."""
        sample = os.path.join(SAMPLES_DIR, "sample_clean.c")
        if not os.path.exists(sample):
            messagebox.showinfo("No sample found",
                                f"Expected a sample at:\n{sample}")
            return
        with open(sample, "r", encoding="utf-8") as f:
            content = f.read()
        self.source_text.delete("1.0", tk.END)
        self.source_text.insert("1.0", content)
        self.status.set(f"Loaded sample: {sample}")

    def clear_all(self):
        self.source_text.delete("1.0", tk.END)
        self._clear_tree(self.token_tree)
        self._clear_tree(self.symbol_tree)
        self._clear_tree(self.error_tree)
        self.status.set("Cleared.")

    def analyze(self):
        """Run the lexer on the current source and fill the three tables."""
        source = self.source_text.get("1.0", tk.END)
        if not source.strip():
            messagebox.showinfo("Nothing to analyze",
                                "Please type or load some source code first.")
            return

        lexer = Lexer(source)
        tokens = lexer.tokenize()

        self._show_tokens(tokens)
        self._show_symbols(lexer.symbol_table)
        self._show_errors(lexer.errors)

        self.status.set(
            f"Tokens: {len(tokens)}    "
            f"Identifiers: {len(lexer.symbol_table)}    "
            f"Errors: {len(lexer.errors)}")

    # ------------------------------------------------------------------ #
    # Filling the result tables
    # ------------------------------------------------------------------ #
    def _show_tokens(self, tokens):
        self._clear_tree(self.token_tree)
        for i, tok in enumerate(tokens, start=1):
            self.token_tree.insert(
                "", tk.END,
                values=(i, tok.type.value, tok.lexeme, tok.line, tok.column))

    def _show_symbols(self, symbol_table):
        self._clear_tree(self.symbol_tree)
        for i, entry in enumerate(symbol_table.entries(), start=1):
            self.symbol_tree.insert(
                "", tk.END,
                values=(i, entry.name, entry.data_type,
                        entry.first_line, entry.first_column, entry.occurrences))

    def _show_errors(self, errors):
        self._clear_tree(self.error_tree)
        for i, err in enumerate(errors, start=1):
            self.error_tree.insert(
                "", tk.END,
                values=(i, err.message, err.lexeme, err.line, err.column))

    @staticmethod
    def _clear_tree(tree):
        for item in tree.get_children():
            tree.delete(item)
