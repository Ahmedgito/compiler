class SymbolTableEntry:

    def __init__(self, name, line, column, data_type="unknown"):
        self.name = name
        self.data_type = data_type
        self.first_line = line
        self.first_column = column
        self.occurrences = 1


class SymbolTable:

    def __init__(self):
        self._entries = {}

    def add(self, name, line, column, data_type=None):
        if name in self._entries:
            entry = self._entries[name]
            entry.occurrences += 1
            if data_type and entry.data_type == "unknown":
                entry.data_type = data_type
        else:
            self._entries[name] = SymbolTableEntry(
                name, line, column, data_type or "unknown")

    def entries(self):
        return list(self._entries.values())

    def __len__(self):
        return len(self._entries)
