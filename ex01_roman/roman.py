"""ex01 — voir SPEC.md."""

import re

_VALUES = (
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
)

_CANON = re.compile(
    r"^M{0,3}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$"
)

_ROMAN = {
    "M": 1000, "CM": 900, "D": 500, "CD": 400,
    "C": 100, "XC": 90, "L": 50, "XL": 40,
    "X": 10, "IX": 9, "V": 5, "IV": 4, "I": 1,
}


def to_roman(n):
    if isinstance(n, bool) or not isinstance(n, int):
        raise ValueError(f"n doit être un int, pas {type(n).__name__!r}")
    if not 1 <= n <= 3999:
        raise ValueError(f"n hors bornes : {n}")
    parts = []
    for value, symbol in _VALUES:
        while n >= value:
            parts.append(symbol)
            n -= value
    return "".join(parts)


def from_roman(s):
    if not isinstance(s, str):
        raise ValueError(f"s doit être une str, pas {type(s).__name__!r}")
    if not s or not _CANON.match(s):
        raise ValueError(f"forme romaine non canonique : {s!r}")
    total = 0
    i = 0
    while i < len(s):
        if i + 1 < len(s) and s[i : i + 2] in _ROMAN:
            total += _ROMAN[s[i : i + 2]]
            i += 2
        else:
            total += _ROMAN[s[i]]
            i += 1
    return total
