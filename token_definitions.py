from enum import Enum


class TokenType(Enum):
    KEYWORD     = "KEYWORD"
    IDENTIFIER  = "IDENTIFIER"
    INTEGER     = "INTEGER"
    FLOAT       = "FLOAT"
    STRING      = "STRING"
    CHAR        = "CHAR"
    OPERATOR    = "OPERATOR"
    PUNCTUATION = "PUNCTUATION"


KEYWORDS = {
    "int", "float", "double", "char", "void", "bool",
    "if", "else", "while", "for", "do", "switch", "case", "default",
    "break", "continue", "return", "struct", "const",
    "true", "false", "main", "include", "printf", "scanf",
}

TYPE_KEYWORDS = {
    "int", "float", "double", "char", "void", "bool", "const", "struct",
}

MULTI_CHAR_OPERATORS = [
    "==", "!=", "<=", ">=", "&&", "||",
    "++", "--", "+=", "-=", "*=", "/=", "%=",
    "->", "<<", ">>",
]

SINGLE_CHAR_OPERATORS = {
    "+", "-", "*", "/", "%", "=", "<", ">", "!", "&", "|", "^", "~",
}

PUNCTUATION = {
    "(", ")", "{", "}", "[", "]", ";", ",", ".", ":", "#",
}
