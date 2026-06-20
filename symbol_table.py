"""
symbol_table.py
===============
Symbol Table management.

The symbol table records every identifier (variable / function name) seen
during lexical analysis. For each identifier we keep:
  * name         -> the identifier text
  * data_type    -> inferred type when declared like `int count;`
  * first_line   -> line of the FIRST appearance
  * first_column -> column of the FIRST appearance
  * occurrences  -> how many times the identifier appears in total

The table is the classic data structure a real compiler maintains so that
later phases (parser, semantic analyzer) can look up information about names.
"""


class SymbolTableEntry:
    """Information stored about one identifier."""

    def __init__(self, name, line, column, data_type="unknown"):
        self.name = name
        self.data_type = data_type
        self.first_line = line
        self.first_column = column
        self.occurrences = 1


class SymbolTable:
    """A collection of identifiers keyed by name."""

    def __init__(self):
        # Ordinary dict preserves insertion order (Python 3.7+), so the GUI
        # shows identifiers in the order they first appear in the code.
        self._entries = {}

    def add(self, name, line, column, data_type=None):
        """Record an occurrence of `name`.

        First time     -> create a new entry.
        Already known  -> just increase the occurrence counter (and fill in
                          the data type if we now know it and didn't before).
        """
        if name in self._entries:
            entry = self._entries[name]
            entry.occurrences += 1
            if data_type and entry.data_type == "unknown":
                entry.data_type = data_type
        else:
            self._entries[name] = SymbolTableEntry(
                name, line, column, data_type or "unknown")

    def entries(self):
        """Return all entries as a list (in first-seen order)."""
        return list(self._entries.values())

    def __len__(self):
        return len(self._entries)
