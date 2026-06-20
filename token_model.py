"""
token_model.py
==============
Defines the Token data structure produced by the lexical analyzer.

A Token is the smallest meaningful unit of source code, together with the
information needed to display it and locate it in the source file:
  * type    -> the category of the token (see TokenType)
  * lexeme  -> the exact text that was matched
  * line    -> 1-based line number where the token starts
  * column  -> 1-based column number where the token starts
"""

from dataclasses import dataclass

from token_definitions import TokenType


@dataclass
class Token:
    """One token recognised in the source code."""
    type: TokenType
    lexeme: str
    line: int
    column: int

    def __str__(self):
        # Readable form, e.g. <KEYWORD, 'int', line 1, col 1>
        return (f"<{self.type.value}, '{self.lexeme}', "
                f"line {self.line}, col {self.column}>")
