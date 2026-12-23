"""ex05 — voir SPEC.md."""


def _check(iv):
    try:
        a, b = iv
    except (TypeError, ValueError):
        raise ValueError(f"intervalle invalide : {iv!r}") from None
    for v in (a, b):
        if isinstance(v, bool) or not isinstance(v, int):
            raise ValueError(f"bornes non entières : {iv!r}")
    if a > b:
        raise ValueError(f"bornes incohérentes : {iv!r}")
    return (a, b)


def merge(intervals):
    items = sorted(_check(iv) for iv in intervals)
    out = []
    for a, b in items:
        if out and a <= out[-1][1] + 1:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


def insert(intervals, new):
    a, b = _check(new)
    out = []
    for a0, b0 in intervals:
        if b0 < a - 1:
            out.append((a0, b0))
        elif a0 > b + 1:
            out.append((a, b))
            a, b = a0, b0
        else:
            a, b = min(a, a0), max(b, b0)
    out.append((a, b))
    return out


def subtract(intervals, cut):
    c1, c2 = _check(cut)
    out = []
    for a, b in intervals:
        if c2 < a or c1 > b:
            out.append((a, b))
        else:
            if a < c1:
                out.append((a, c1 - 1))
            if b > c2:
                out.append((c2 + 1, b))
    return out


def covered(intervals):
    total = 0
    for a, b in merge(intervals):
        total += b - a + 1
    return total
