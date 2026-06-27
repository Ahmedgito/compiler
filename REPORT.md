# Project Report — Lexical Analyzer

**Course:** CS3510 — Compiler Construction
**Project Category:** Option B — Lexical Analysis Phase
**Language / GUI:** Python + Tkinter
**Group Members:** Muhammad Ahmed (FA22-BSCS-0194), Syed Ahmed Rehmani (FA22-BSCS-0101)

---

## 1. Problem Description

Every compiler begins by reading raw source code as a plain stream of
characters. Before any grammar checking or code generation can happen, that
character stream must be converted into a structured sequence of **tokens** —
the smallest meaningful units of a program (keywords, identifiers, numbers,
operators, etc.). This first stage is the **Lexical Analysis** phase, and it is
the foundation on which all later phases depend.

The problem addressed by this project is to build a working **lexical analyzer**
with a Graphical User Interface that, given source code written in a small
C-like language, will:

1. Break the code into a stream of tokens and display them.
2. Build and manage a **symbol table** of all identifiers.
3. Detect **lexical errors** (illegal characters, malformed numbers,
   unterminated strings/characters/comments) and report them with meaningful
   messages and exact locations.

The application must accept input both manually (typed in the GUI) and from a
file, and must clearly demonstrate the internal working of the phase.

---

## 2. Selected Compiler Phase

The selected phase is **Lexical Analysis (Option B)**, covering all three of its
sub-parts as required by the specification:

- **Tokenization** — grouping characters into typed tokens.
- **Symbol Table Management** — recording each identifier and its attributes.
- **Lexical Error Detection** — finding and reporting invalid lexemes.

The lexical analyzer sits between the source file and the parser. Its job is to
read characters, discard whitespace and comments, recognise valid lexemes,
classify them into token categories, and pass a clean token stream onward while
reporting anything that cannot be tokenized.

```
Source code  ──►  [ Lexical Analyzer ]  ──►  Token stream  ──►  (Parser)
                         │
                         ├──►  Symbol Table
                         └──►  Lexical Errors
```

---

## 3. Design and Implementation Overview

The project is written in **Python 3** using the built-in **Tkinter** GUI
toolkit, so it runs with no external dependencies. The code is split into small,
single-responsibility files to keep it readable and easy to maintain.

### 3.1 Module structure

| File | Responsibility |
|------|----------------|
| `main.py` | Program entry point; launches the GUI. |
| `gui.py` | Tkinter interface: editor, toolbar, result tabs, status bar. |
| `lexer.py` | **Core scanner** — converts source text into tokens. |
| `token_definitions.py` | Token categories, keywords, operators, punctuation. |
| `token_model.py` | The `Token` data class. |
| `symbol_table.py` | Symbol table creation and management. |
| `errors.py` | The `LexicalError` data class. |
| `samples/` | Example programs (clean and with errors). |

### 3.2 How the scanner works

The `Lexer` class reads the source **one character at a time**, tracking the
current line and column. On each step it inspects the current character and
chooses a "reader":

- **Whitespace** → skipped.
- **`//` or `/* */`** → comments are skipped (an unclosed block comment is an error).
- **Letter / `_`** → read an identifier; if it matches a reserved word it becomes a **keyword**, otherwise it is an **identifier** and is added to the symbol table.
- **Digit** → read a number; classify as **INTEGER** or **FLOAT**, or report a malformed number.
- **`"`** → read a **string** literal (error if never closed).
- **`'`** → read a **character** literal (error if empty or never closed).
- **Operators** → try multi-character operators first (`==`, `&&`, `++`, …) then single-character ones, so `==` is not split into two `=`.
- **Punctuation** → `( ) { } ; , …`
- **Anything else** → reported as an *invalid character*.

Importantly, the scanner **never crashes on bad input**. Every problem is stored
as a `LexicalError` (with message, lexeme, line and column) and scanning
continues, so the user sees *all* errors in one run.

### 3.3 Symbol table

For each identifier the table stores its name, **inferred data type** (taken from
a preceding type keyword, e.g. the `int` in `int count;`), the line and column of
its **first appearance**, and how many times it **occurs** in total.

### 3.4 Graphical User Interface

The window has a source-code editor on the left and a tabbed results area on the
right with three tables — **Tokens**, **Symbol Table**, and **Errors**. A toolbar
provides **Open File**, **Load Sample**, **Analyze**, and **Clear**, and a status
bar at the bottom shows summary counts.

---

## 4. Sample Inputs

### 4.1 Clean sample (`samples/sample_clean.c`)

```c
int main() {
    int count = 0;
    float average = 0.0;
    int total = 100;

    for (int i = 1; i <= total; i++) {
        count = count + i;
    }

    average = count / 2.0;

    if (average >= 50.0 && count != 0) {
        printf("Average is high");
    } else {
        printf("Average is low");
    }

    char grade = 'A';
    return 0;
}
```

### 4.2 Sample with errors (`samples/sample_with_errors.c`)

```c
int main() {
    int value = 12abc;          // malformed number (digits + letters)
    float ratio = 1.2.3;        // malformed number (two decimal points)
    float bad = 45.;            // malformed number (no digits after '.')

    int amount = 50 @ 3;        // '@' is an invalid character
    int price = 99 $ 2;         // '$' is an invalid character

    char letter = 'x;           // unterminated character literal
    char empty  = '';           // empty character literal

    printf("hello world);       // unterminated string literal

    /* this block comment is never closed
}
```

---

## 5. Manual Working / Example

Consider the single declaration line:

```c
int count = 0;
```

The lexer scans it character by character and produces the following tokens:

| Step | Characters read | Decision | Token produced |
|------|-----------------|----------|----------------|
| 1 | `i n t` | letters → identifier; matches a reserved word | `<KEYWORD, "int">` |
| 2 | space | whitespace | *(skipped)* |
| 3 | `c o u n t` | letters → identifier; not reserved | `<IDENTIFIER, "count">` |
| 4 | space | whitespace | *(skipped)* |
| 5 | `=` | single-char operator | `<OPERATOR, "=">` |
| 6 | space | whitespace | *(skipped)* |
| 7 | `0` | digit, no `.` → integer | `<INTEGER, "0">` |
| 8 | `;` | punctuation | `<PUNCTUATION, ";">` |

Because the keyword **`int`** appears immediately before **`count`**, the symbol
table infers the type and stores:

```
Name = count | Type = int | First seen = line 1, col 5 | Occurrences = 1
```

**Manual error example** — for the lexeme `12abc`, the scanner first reads the
digits `1 2`, then meets the letter `a`. Since a letter cannot legally follow a
number, the whole run `12abc` is consumed and reported as:

```
[Line 6, Col 17] Malformed number: '12abc'
```

---

## 6. Results and Screenshots

The analyzer was run on both sample files. The results below were produced by the
program itself.

### 6.1 Clean sample

```
Tokens: 82    Identifiers: 5    Errors: 0
```

**Symbol Table:**

| # | Name | Type | First Line | First Col | Count |
|---|------|------|-----------|-----------|-------|
| 1 | count | int | 5 | 9 | 5 |
| 2 | average | float | 6 | 11 | 3 |
| 3 | total | int | 7 | 9 | 2 |
| 4 | i | int | 10 | 14 | 4 |
| 5 | grade | char | 22 | 10 | 1 |

### 6.2 Sample with errors

```
Tokens: 38    Identifiers: 7    Errors: 9
```

**Errors detected:**

| # | Message | Lexeme | Line | Col |
|---|---------|--------|------|-----|
| 1 | Malformed number | `12abc` | 6 | 17 |
| 2 | Malformed number | `1.2.3` | 7 | 19 |
| 3 | Malformed number (missing digits after decimal point) | `45.` | 8 | 17 |
| 4 | Invalid character | `@` | 10 | 21 |
| 5 | Invalid character | `$` | 11 | 20 |
| 6 | Unterminated character literal | `'x...` | 13 | 19 |
| 7 | Empty character literal | `''` | 14 | 19 |
| 8 | Unterminated string literal | `"hello world...` | 16 | 12 |
| 9 | Unterminated block comment | `/*` | 18 | 5 |

### 6.3 Screenshots

**Figure 1 — Main window with the sample loaded and the Tokens tab open:**

![Figure 1 — Token stream](ss1.png)

**Figure 2 — Symbol Table tab showing the identifiers and their attributes:**

![Figure 2 — Symbol table](aa2.png)

**Figure 3 — Errors tab after analyzing the file with lexical errors:**

![Figure 3 — Lexical errors](ss3.png)

---

## 7. Challenges and Observations

- **Tracking line and column accurately.** Every character advance must update
  the position, with newlines resetting the column to 1. Centralising this in a
  single `_advance()` helper kept the bookkeeping correct and consistent.

- **Longest-match for operators.** Naively reading one character at a time would
  split `==` into two `=` tokens. The fix was to test multi-character operators
  **before** single-character ones.

- **Recovering from errors instead of stopping.** A good analyzer should report
  *all* problems, not just the first. We chose to collect errors in a list and
  keep scanning, which is far more useful for the user.

- **Defining what counts as "malformed."** Deciding that `12abc`, `1.2.3` and
  `45.` are all number errors (rather than partial tokens) required care so that
  the scanner consumes the whole bad lexeme and resumes cleanly afterwards.

- **Type inference for the symbol table.** True data types are normally resolved
  in later phases, but a simple, useful approximation at the lexical stage is to
  look at the type keyword immediately preceding an identifier in a declaration.

- **Keeping the code modular.** Splitting token definitions, the token model, the
  symbol table, the errors, the scanner and the GUI into separate files made the
  project much easier to read, test and extend — adding a new keyword or operator
  only requires editing `token_definitions.py`.

**Overall**, the project successfully demonstrates the complete lexical analysis
phase: it tokenizes source code, manages a symbol table, and detects a range of
lexical errors with clear, located messages, all through an interactive GUI.
