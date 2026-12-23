"""ex02 — voir SPEC.md."""

_DIGITS = "0123456789"


def encode(s):
    if not isinstance(s, str):
        raise ValueError(f"s doit être une str, pas {type(s).__name__!r}")
    out = []
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c in _DIGITS:
            raise ValueError(f"chiffre interdit en entrée : {c!r}")
        j = i + 1
        while j < n and s[j] == c:
            j += 1
        out.append(f"{j - i}{c}")
        i = j
    return "".join(out)


def decode(s):
    if not isinstance(s, str):
        raise ValueError(f"s doit être une str, pas {type(s).__name__!r}")
    out = []
    i = 0
    n = len(s)
    while i < n:
        j = i
        while j < n and s[j] in _DIGITS:
            j += 1
        num = s[i:j]
        if not num:
            raise ValueError(f"nombre manquant à la position {i} : {s!r}")
        if num[0] == "0":
            raise ValueError(f"zéro initial interdit : {s!r}")
        if j >= n:
            raise ValueError(f"caractère manquant après {num!r} : {s!r}")
        out.append(s[j] * int(num))
        i = j + 1
    return "".join(out)
