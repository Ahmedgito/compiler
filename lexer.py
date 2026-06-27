from token_definitions import (
    TokenType, KEYWORDS, TYPE_KEYWORDS,
    MULTI_CHAR_OPERATORS, SINGLE_CHAR_OPERATORS, PUNCTUATION,
)
from token_model import Token
from errors import LexicalError
from symbol_table import SymbolTable


class Lexer:
    def __init__(self, source):
        self.source = source
        self.pos = 0
        self.line = 1
        self.column = 1
        self.tokens = []
        self.errors = []
        self.symbol_table = SymbolTable()

    def _current(self):
        if self.pos < len(self.source):
            return self.source[self.pos]
        return ""

    def _peek(self, offset=1):
        idx = self.pos + offset
        if idx < len(self.source):
            return self.source[idx]
        return ""

    def _advance(self):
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

    def tokenize(self):
        while self.pos < len(self.source):
            ch = self._current()

            if ch in " \t\r\n":
                self._advance()
            elif ch == "/" and self._peek() == "/":
                self._skip_line_comment()
            elif ch == "/" and self._peek() == "*":
                self._skip_block_comment()
            elif ch.isalpha() or ch == "_":
                self._read_identifier_or_keyword()
            elif ch.isdigit():
                self._read_number()
            elif ch == '"':
                self._read_string()
            elif ch == "'":
                self._read_char()
            elif self._match_operator():
                pass
            elif ch in PUNCTUATION:
                start_col = self.column
                self._advance()
                self._add_token(TokenType.PUNCTUATION, ch, self.line, start_col)
            else:
                start_col = self.column
                bad = self._advance()
                self.errors.append(LexicalError(
                    "Invalid character", bad, self.line, start_col))

        return self.tokens

    def _read_identifier_or_keyword(self):
        start_line, start_col = self.line, self.column
        lexeme = ""
        while self._current() and (self._current().isalnum()
                                   or self._current() == "_"):
            lexeme += self._advance()

        if lexeme in KEYWORDS:
            self._add_token(TokenType.KEYWORD, lexeme, start_line, start_col)
        else:
            self._add_token(TokenType.IDENTIFIER, lexeme, start_line, start_col)
            data_type = self._infer_type_from_previous()
            self.symbol_table.add(lexeme, start_line, start_col, data_type)

    def _infer_type_from_previous(self):
        if len(self.tokens) >= 2:
            prev = self.tokens[-2]
            if prev.type == TokenType.KEYWORD and prev.lexeme in TYPE_KEYWORDS:
                return prev.lexeme
        return None

    def _read_number(self):
        start_line, start_col = self.line, self.column
        lexeme = ""

        while self._current().isdigit():
            lexeme += self._advance()

        is_float = False
        if self._current() == ".":
            is_float = True
            lexeme += self._advance()
            digits_after = 0
            while self._current().isdigit():
                lexeme += self._advance()
                digits_after += 1
            if digits_after == 0:
                self.errors.append(LexicalError(
                    "Malformed number (missing digits after decimal point)",
                    lexeme, start_line, start_col))
                return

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
        start_line, start_col = self.line, self.column
        lexeme = self._advance()
        while self._current() and self._current() not in ('"', "\n"):
            if self._current() == "\\":
                lexeme += self._advance()
                if self._current():
                    lexeme += self._advance()
            else:
                lexeme += self._advance()

        if self._current() == '"':
            lexeme += self._advance()
            self._add_token(TokenType.STRING, lexeme, start_line, start_col)
        else:
            self.errors.append(LexicalError(
                "Unterminated string literal", lexeme, start_line, start_col))

    def _read_char(self):
        start_line, start_col = self.line, self.column
        lexeme = self._advance()
        while self._current() and self._current() not in ("'", "\n"):
            if self._current() == "\\":
                lexeme += self._advance()
                if self._current():
                    lexeme += self._advance()
            else:
                lexeme += self._advance()

        if self._current() == "'":
            lexeme += self._advance()
            inner = lexeme[1:-1]
            if len(inner) == 0:
                self.errors.append(LexicalError(
                    "Empty character literal", lexeme, start_line, start_col))
            else:
                self._add_token(TokenType.CHAR, lexeme, start_line, start_col)
        else:
            self.errors.append(LexicalError(
                "Unterminated character literal",
                lexeme, start_line, start_col))

    def _match_operator(self):
        start_line, start_col = self.line, self.column

        for op in MULTI_CHAR_OPERATORS:
            if self.source.startswith(op, self.pos):
                for _ in op:
                    self._advance()
                self._add_token(TokenType.OPERATOR, op, start_line, start_col)
                return True

        ch = self._current()
        if ch in SINGLE_CHAR_OPERATORS:
            self._advance()
            self._add_token(TokenType.OPERATOR, ch, start_line, start_col)
            return True

        return False

    def _skip_line_comment(self):
        while self._current() and self._current() != "\n":
            self._advance()

    def _skip_block_comment(self):
        start_line, start_col = self.line, self.column
        self._advance()
        self._advance()
        while self._current():
            if self._current() == "*" and self._peek() == "/":
                self._advance()
                self._advance()
                return
            self._advance()
        self.errors.append(LexicalError(
            "Unterminated block comment", "/*", start_line, start_col))
