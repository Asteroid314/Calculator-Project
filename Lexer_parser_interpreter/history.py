MAX_ENTRIES = 50

_entries = []
_count = 0


def add(expression, result):
    """Remember a line that calculated successfully."""
    global _count
    _count += 1
    _entries.append((_count, expression.strip(), result))
    if len(_entries) > MAX_ENTRIES:
        del _entries[0]

def format_entries():
    """The text printed by the history command."""
    if not _entries:
        return "No history yet."
    return "\n".join(f"{n}: {expression} = {result}" for n, expression, result in _entries)

def recall(text):
    """The expression of entry number text (the part after '!'). Raises ValueError if there is none."""
    text = text.strip()
    if not text.isdigit():
        raise ValueError("type ! followed by an entry number, for example !3")
    for n, expression, _ in _entries:
        if n == int(text):
            return expression
    raise ValueError(f"no history entry {text} (type history to see them)")
