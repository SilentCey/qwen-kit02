"""ex04 — voir SPEC.md."""

_OPENERS = "([{"
_MATCH = {")": "(", "]": "[", "}": "{"}


def check(s):
    if not isinstance(s, str):
        raise ValueError(f"s doit être une str, pas {type(s).__name__!r}")
    stack = []  # [(index, ouvrant), ...]
    in_str = False
    str_start = -1
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if in_str:
            if c == "\\":
                i += 2  # échappe le caractère suivant
                continue
            if c == '"':
                in_str = False
                str_start = -1
            i += 1
            continue
        if c == '"':
            in_str = True
            str_start = i
        elif c in _OPENERS:
            stack.append((i, c))
        elif c in _MATCH:
            if not stack or stack[-1][1] != _MATCH[c]:
                return i
            stack.pop()
        i += 1
    if in_str:
        return str_start
    if stack:
        return stack[0][0]
    return None
