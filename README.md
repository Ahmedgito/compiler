# Lexical Analyzer — CS3510 Compiler Construction (Option B)

A GUI application that demonstrates the **Lexical Analysis** phase of a
compiler for a small C-like language. It performs:

1. **Tokenization** — breaks source code into a stream of tokens.
2. **Symbol Table management** — records every identifier and its information.
3. **Lexical error detection** — reports invalid characters, malformed
   numbers, unterminated strings/characters/comments with clear messages.

Built in **Python + Tkinter** (no external libraries required).

---

## How to run

You only need Python 3 (Tkinter ships with the standard Python installer).

```bash
python main.py
```

In the window:

- **Open File** — load a `.c` / `.txt` source file.
- **Load Sample** — load the bundled clean example.
- **Analyze** — run the lexical analyzer.
- **Clear** — empty the editor and result tables.

Results appear in three tabs: **Tokens**, **Symbol Table**, **Errors**.
The bottom status bar shows the token / identifier / error counts.

---

## Project structure

Each file has a single, clear responsibility so the code is easy to read and grade.

| File                     | Responsibility |
|--------------------------|----------------|
| `main.py`                | Entry point — launches the GUI. |
| `gui.py`                 | Tkinter user interface (editor, tabs, buttons). |
| `lexer.py`               | **Core scanner** — turns source text into tokens. |
| `token_definitions.py`   | Token categories, keywords, operators, punctuation. |
| `token_model.py`         | The `Token` data class. |
| `symbol_table.py`        | Symbol table creation and management. |
| `errors.py`              | The `LexicalError` data class. |
| `samples/`               | Example programs (clean and with errors). |

Data flow: `gui.py` → `lexer.py` → produces `Token`s (`token_model.py`),
fills the `SymbolTable` (`symbol_table.py`) and collects `LexicalError`s
(`errors.py`); the GUI then displays all three.

---

## The language recognised

- **Keywords:** `int float double char void bool if else while for do switch
  case default break continue return struct const true false main include
  printf scanf`
- **Identifiers:** letters/underscore followed by letters/digits/underscore.
- **Numbers:** integers (`42`) and floats (`3.14`).
- **Strings:** `"text"`  •  **Characters:** `'a'`
- **Operators:** `+ - * / % = == != < > <= >= && || ! ++ -- += -= *= /= %= ...`
- **Punctuation:** `( ) { } [ ] ; , . : #`
- **Comments:** `// line` and `/* block */` (skipped, not tokenized).

---

## Lexical errors detected

| Error message | Example that triggers it |
|---------------|--------------------------|
| Invalid character | `int x = 5 @ 3;` |
| Malformed number | `12abc`, `1.2.3` |
| Malformed number (missing digits after decimal point) | `45.` |
| Unterminated string literal | `"hello` |
| Unterminated character literal | `'a` |
| Empty character literal | `''` |
| Unterminated block comment | `/* never closed` |

Each error reports the **line**, **column**, a **meaningful message**, and the
**offending text**.

---

## How this meets the Option B requirements

1. **GUI for source code input (manual and file-based)** — the editor accepts
   typing, and **Open File** loads from disk.
2. **Token generation and token stream display** — the **Tokens** tab lists
   every token with its type, lexeme, line and column.
3. **Symbol table creation and management** — the **Symbol Table** tab shows
   each identifier with its inferred type, first location and occurrence count.
4. **Lexical error detection with meaningful messages** — the **Errors** tab
   lists each error with a clear explanation and exact location.
