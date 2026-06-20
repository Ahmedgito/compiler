"""
lexer.py
========
The core Lexical Analyzer (scanner).

It reads raw source code one character at a time and groups characters into
Tokens. While scanning it also:
  * records every identifier in the Symbol Table,
  * collects meaningful Lexical Errors instead of crashing,
  * tracks line and column numbers for every token and error.

Usage
-----
    lexer = Lexer(source_code)
    tokens = lexer.tokenize()
    lexer.symbol_table   # -> SymbolTable filled with identifiers
    lexer.errors         # -> list of LexicalError

How it works (high level)
-------------------------
`tokenize()` looks at the current character and decides which "reader" to run:
whitespace is skipped, letters start an identifier/keyword, digits start a
number, quotes start a string/char, '/' may start a comment, and so on. Each
reader consumes exactly the characters that belong to its token.
"""

from token_definitions import (
    TokenType, KEYWORDS, TYPE_KEYWORDS,
    MULTI_CHAR_OPERATORS, SINGLE_CHAR_OPERATORS, PUNCTUATION,
)
from token_model import Token
from errors import LexicalError
from symbol_table import SymbolTable


class Lexer:
    def __init__(self, source):
        self.source = source        # the full text to scan
        self.pos = 0                # current index into source
        self.line = 1               # current line number (1-based)
        self.column = 1             # current column number (1-based)
        self.tokens = []            # list[Token] produced
        self.errors = []            # list[LexicalError] collected
        self.symbol_table = SymbolTable()

    # ------------------------------------------------------------------ #
    # Low-level character helpers
    # ------------------------------------------------------------------ #
    def _current(self):
        """Return the current character, or "" at end of input."""
        if self.pos < len(self.source):
            return self.source[self.pos]
        return ""

    def _peek(self, offset=1):
        """Look ahead without consuming. Returns "" past the end."""
        idx = self.pos + offset
        if idx < len(self.source):
            return self.source[idx]
        return ""

    def _advance(self):
        """Consume and return the current character, updating line/column."""
        ch = self.source[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return ch

    def _add_token(self, token_type, lexeme, line, column):
        self.tokens.append(Token(token_type, lexeme, line, column))

    # ------------------------------------------------------------------ #
    # Main loop
    # ------------------------------------------------------------------ #
    def tokenize(self):
        """Scan the whole source and return the list of tokens."""
        while self.pos < len(self.source):
            ch = self._current()

            if ch in " \t\r\n":                       # whitespace -> skip
                self._advance()
            elif ch == "/" and self._peek() == "/":   # // line comment
                self._skip_line_comment()
            elif ch == "/" and self._peek() == "*":   # /* block comment */
                self._skip_block_comment()
            elif ch.isalpha() or ch == "_":           # identifier / keyword
                self._read_identifier_or_keyword()
            elif ch.isdigit():                         # number
                self._read_number()
            elif ch == '"':                            # string literal
                self._read_string()
            elif ch == "'":                            # character literal
                self._read_char()
            elif self._match_operator():               # operator (multi/single)
                pass
            elif ch in PUNCTUATION:                    # punctuation
                start_col = self.column
                self._advance()
                self._add_token(TokenType.PUNCTUATION, ch, self.line, start_col)
            else:                                      # anything else is illegal
                start_col = self.column
                bad = self._advance()
                self.errors.append(LexicalError(
                    "Invalid character", bad, self.line, start_col))

        return self.tokens

    # ------------------------------------------------------------------ #
    # Token readers
    # ------------------------------------------------------------------ #
    def _read_identifier_or_keyword(self):
        """Read a run of letters/digits/underscores starting with a letter."""
        start_line, start_col = self.line, self.column
        lexeme = ""
        while self._current() and (self._current().isalnum()
                                   or self._current() == "_"):
            lexeme += self._advance()

        if lexeme in KEYWORDS:
            self._add_token(TokenType.KEYWORD, lexeme, start_line, start_col)
        else:
            self._add_token(TokenType.IDENTIFIER, lexeme, start_line, start_col)
            # Record the identifier in the symbol table, guessing its type
            # from a preceding type keyword (e.g. the `int` in `int count`).
            data_type = self._infer_type_from_previous()
            self.symbol_table.add(lexeme, start_line, start_col, data_type)

    def _infer_type_from_previous(self):
        """If the token before this identifier was a type keyword, return it."""
        if len(self.tokens) >= 2:
            prev = self.tokens[-2]   # -1 is the identifier just added
            if prev.type == TokenType.KEYWORD and prev.lexeme in TYPE_KEYWORDS:
                return prev.lexeme
        return None

    def _read_number(self):
        """Read an integer or float, reporting malformed numbers as errors."""
        start_line, start_col = self.line, self.column
        lexeme = ""

        while self._current().isdigit():
            lexeme += self._advance()

        is_float = False
        if self._current() == ".":
            is_float = True
            lexeme += self._advance()           # consume '.'
            digits_after = 0
            while self._current().isdigit():
                lexeme += self._advance()
                digits_after += 1
            if digits_after == 0:
                # e.g. "12." has no digits after the decimal point
                self.errors.append(LexicalError(
                    "Malformed number (missing digits after decimal point)",
                    lexeme, start_line, start_col))
                return

        # A letter/underscore or a second dot stuck to the number is illegal,
        # e.g. "12abc" or "1.2.3".
        if (self._current().isalpha() or self._current() == "_"
                or self._current() == "."):
            while self._current() and (self._current().isalnum()
                                       or self._current() in "._"):
                lexeme += self._advance()
            self.errors.append(LexicalError(
                "Malformed number", lexeme, start_line, start_col))
            return

        token_type = TokenType.FLOAT if is_float else TokenType.INTEGER
        self._add_token(token_type, lexeme, start_line, start_col)

    def _read_string(self):
        """Read a "double quoted" string; report it if it is never closed."""
        start_line, start_col = self.line, self.column
        lexeme = self._advance()                 # opening quote
        while self._current() and self._current() not in ('"', "\n"):
            if self._current() == "\\":          # escape sequence, e.g. \n
                lexeme += self._advance()
                if self._current():
                    lexeme += self._advance()
            else:
                lexeme += self._advance()

        if self._current() == '"':
            lexeme += self._advance()            # closing quote
            self._add_token(TokenType.STRING, lexeme, start_line, start_col)
        else:
            self.errors.append(LexicalError(
                "Unterminated string literal", lexeme, start_line, start_col))

    def _read_char(self):
        """Read a 'character' literal; validate length and closing quote."""
        start_line, start_col = self.line, self.column
        lexeme = self._advance()                 # opening quote
        while self._current() and self._current() not in ("'", "\n"):
            if self._current() == "\\":
                lexeme += self._advance()
                if self._current():
                    lexeme += self._advance()
            else:
                lexeme += self._advance()

        if self._current() == "'":
            lexeme += self._advance()            # closing quote
            inner = lexeme[1:-1]                 # text between the quotes
            if len(inner) == 0:
                self.errors.append(LexicalError(
                    "Empty character literal", lexeme, start_line, start_col))
            else:
                self._add_token(TokenType.CHAR, lexeme, start_line, start_col)
        else:
            self.errors.append(LexicalError(
                "Unterminated character literal",
                lexeme, start_line, start_col))

    # ------------------------------------------------------------------ #
    # Operators and comments
    # ------------------------------------------------------------------ #
    def _match_operator(self):
        """Try to read an operator. Returns True if one was matched."""
        start_line, start_col = self.line, self.column

        # Longest match first: try the two-character operators.
        for op in MULTI_CHAR_OPERATORS:
            if self.source.startswith(op, self.pos):
                for _ in op:
                    self._advance()
                self._add_token(TokenType.OPERATOR, op, start_line, start_col)
                return True

        # Then the single-character operators.
        ch = self._current()
        if ch in SINGLE_CHAR_OPERATORS:
            self._advance()
            self._add_token(TokenType.OPERATOR, ch, start_line, start_col)
            return True

        return False

    def _skip_line_comment(self):
        """Skip everything from // to the end of the line."""
        while self._current() and self._current() != "\n":
            self._advance()

    def _skip_block_comment(self):
        """Skip a /* ... */ comment; report it if it is never closed."""
        start_line, start_col = self.line, self.column
        self._advance()                          # '/'
        self._advance()                          # '*'
        while self._current():
            if self._current() == "*" and self._peek() == "/":
                self._advance()
                self._advance()
                return
            self._advance()
        # Reached end of file without finding the closing */
        self.errors.append(LexicalError(
            "Unterminated block comment", "/*", start_line, start_col))
