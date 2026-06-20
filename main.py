"""
main.py
=======
Entry point of the Lexical Analyzer project.

Run it from a terminal with:

    python main.py

This file simply creates the Tkinter window and starts the GUI defined in
gui.py. All of the compiler logic lives in the other modules:

    token_definitions.py  -> token categories, keywords, operators
    token_model.py        -> the Token class
    symbol_table.py       -> symbol table management
    errors.py             -> the LexicalError class
    lexer.py              -> the core scanner
    gui.py                -> the Tkinter user interface
"""

import tkinter as tk

from gui import LexicalAnalyzerGUI


def main():
    root = tk.Tk()
    LexicalAnalyzerGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()
