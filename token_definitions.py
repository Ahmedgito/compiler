"""
token_definitions.py
====================
Central definitions for every kind of token the lexical analyzer can produce.

Why this file exists
--------------------
All token categories, language keywords, operators and punctuation are kept in
ONE place. This keeps the rest of the project easy to read and easy to extend:
to teach the lexer a new keyword or operator you only edit this single file.

The language we analyse is a small "C-like" language (int/float/char, if/while,
arithmetic and logical operators, etc.).
"""

from enum import Enum


class TokenType(Enum):
    """All token categories recognised by the lexer."""
    KEYWORD     = "KEYWORD"      # reserved words such as int, if, while
    IDENTIFIER  = "IDENTIFIER"   # user-defined names such as count, total
    INTEGER     = "INTEGER"      # whole numbers such as 42
    FLOAT       = "FLOAT"        # real numbers such as 3.14
    STRING      = "STRING"       # text in double quotes "hello"
    CHAR        = "CHAR"         # single character in quotes 'a'
    OPERATOR    = "OPERATOR"     # + - * / == && etc.
    PUNCTUATION = "PUNCTUATION"  # ( ) { } ; , etc.


# ---------------------------------------------------------------------------
# Reserved words of the language.
# An identifier that matches one of these is classified as a KEYWORD instead.
# ---------------------------------------------------------------------------
KEYWORDS = {
    "int", "float", "double", "char", "void", "bool",
    "if", "else", "while", "for", "do", "switch", "case", "default",
    "break", "continue", "return", "struct", "const",
    "true", "false", "main", "include", "printf", "scanf",
}

# Keywords that name a data type. Used by the symbol table to guess the type
# of an identifier in a declaration such as `int count;`.
TYPE_KEYWORDS = {
    "int", "float", "double", "char", "void", "bool", "const", "struct",
}

# Multi-character operators. These MUST be tested before single-character
# operators, and longest-first, so that "==" is not read as two "=" tokens.
MULTI_CHAR_OPERATORS = [
    "==", "!=", "<=", ">=", "&&", "||",
    "++", "--", "+=", "-=", "*=", "/=", "%=",
    "->", "<<", ">>",
]

# Single-character operators.
SINGLE_CHAR_OPERATORS = {
    "+", "-", "*", "/", "%", "=", "<", ">", "!", "&", "|", "^", "~",
}

# Punctuation / separators.
PUNCTUATION = {
    "(", ")", "{", "}", "[", "]", ";", ",", ".", ":", "#",
}
