"""
errors.py
=========
Definition of a lexical error.

Instead of stopping at the first problem, the lexer collects a LexicalError
for every issue it finds (invalid character, unterminated string, malformed
number, ...). Each error carries a meaningful, human-readable message plus the
exact location, so the GUI can show the user precisely what went wrong.
"""

from dataclasses import dataclass


@dataclass
class LexicalError:
    """A single lexical error detected during scanning."""
    message: str   # human-readable explanation, e.g. "Invalid character"
    lexeme: str    # the offending text
    line: int      # 1-based line number
    column: int    # 1-based column number

    def __str__(self):
        return (f"[Line {self.line}, Col {self.column}] "
                f"{self.message}: '{self.lexeme}'")
