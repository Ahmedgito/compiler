from dataclasses import dataclass


@dataclass
class LexicalError:
    message: str
    lexeme: str
    line: int
    column: int

    def __str__(self):
        return (f"[Line {self.line}, Col {self.column}] "
                f"{self.message}: '{self.lexeme}'")
