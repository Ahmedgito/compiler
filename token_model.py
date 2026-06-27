from dataclasses import dataclass

from token_definitions import TokenType


@dataclass
class Token:
    type: TokenType
    lexeme: str
    line: int
    column: int

    def __str__(self):
        return (f"<{self.type.value}, '{self.lexeme}', "
                f"line {self.line}, col {self.column}>")
