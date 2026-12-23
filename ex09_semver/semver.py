"""ex09 — voir SPEC.md."""

_DIGITS = "0123456789"
_IDENT = set(_DIGITS + "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ-")
_WILD = ("*", "x", "X")


def _num(text, ctx):
    if not all(ch in _DIGITS for ch in text):
        raise ValueError(f"version invalide : {ctx!r}")
    if len(text) > 1 and text[0] == "0":
        raise ValueError(f"zéro initial interdit : {ctx!r}")
    return int(text)


def _parse_prerelease(text, ctx):
    idents = []
    for part in text.split("."):
        if not part or any(ch not in _IDENT for ch in part):
            raise ValueError(f"prerelease invalide : {ctx!r}")
        if all(ch in _DIGITS for ch in part):
            if len(part) > 1 and part[0] == "0":
                raise ValueError(f"zéro initial interdit : {ctx!r}")
            idents.append(int(part))
        else:
            idents.append(part)
    return tuple(idents)


def _parse_build(text, ctx):
    idents = []
    for part in text.split("."):
        if not part or any(ch not in _IDENT for ch in part):
            raise ValueError(f"build invalide : {ctx!r}")
        idents.append(part)
    return tuple(idents)


def parse(s):
    if not isinstance(s, str):
        raise ValueError(f"une str est attendue, pas {type(s).__name__!r}")
    n = len(s)
    i = 0
    core = []
    for part in range(3):
        j = i
        while j < n and s[j] in _DIGITS:
            j += 1
        if j == i:
            raise ValueError(f"version invalide : {s!r}")
        core.append(_num(s[i:j], s))
        i = j
        if part < 2:
            if i >= n or s[i] != ".":
                raise ValueError(f"version invalide : {s!r}")
            i += 1
    prerelease = ()
    if i < n and s[i] == "-":
        j = i + 1
        while j < n and s[j] not in "+":
            j += 1
        prerelease = _parse_prerelease(s[i + 1 : j], s)
        i = j
    build = ()
    if i < n and s[i] == "+":
        build = _parse_build(s[i + 1 :], s)
        i = n
    if i != n:
        raise ValueError(f"version invalide : {s!r}")
    return (core[0], core[1], core[2], prerelease, build)


def _as_parsed(v):
    if isinstance(v, str):
        return parse(v)
    if isinstance(v, tuple) and len(v) == 5:
        return v
    raise ValueError(f"version invalide : {v!r}")


def _cmp_ident(a, b):
    a_num = isinstance(a, int)
    b_num = isinstance(b, int)
    if a_num == b_num:
        return (a > b) - (a < b)
    return -1 if a_num else 1


def _cmp4(a, b):
    for i in range(3):
        if a[i] != b[i]:
            return -1 if a[i] < b[i] else 1
    pra, prb = a[3], b[3]
    if not pra and not prb:
        return 0
    if pra and not prb:
        return -1
    if not pra and prb:
        return 1
    for x, y in zip(pra, prb):
        c = _cmp_ident(x, y)
        if c:
            return c
    if len(pra) != len(prb):
        return -1 if len(pra) < len(prb) else 1
    return 0


def compare(a, b):
    return _cmp4(_as_parsed(a)[:4], _as_parsed(b)[:4])


def _parse_comp_ver(text):
    n = len(text)
    i = 0
    while i < n and text[i] not in "-+":
        i += 1
    core = text[:i]
    rest = text[i:]
    parts = core.split(".")
    if len(parts) > 3 or any(p == "" for p in parts):
        raise ValueError(f"plage invalide : {text!r}")
    if len(parts) == 1:
        if parts[0] in _WILD:
            return ("any", None, None, None, (), True)
        maj = _num(parts[0], text)
        kind = "major"
        mino = pat = None
        has_wild = False
    elif len(parts) == 2:
        maj = _num(parts[0], text)
        if parts[1] in _WILD:
            kind = "major"
            mino = pat = None
            has_wild = True
        else:
            mino = _num(parts[1], text)
            kind = "minor"
            pat = None
            has_wild = False
    else:
        maj = _num(parts[0], text)
        mino = _num(parts[1], text)
        if parts[2] in _WILD:
            kind = "minor"
            pat = None
            has_wild = True
        else:
            pat = _num(parts[2], text)
            kind = "full"
            has_wild = False
    pre = ()
    if rest:
        if kind != "full":
            raise ValueError(f"prerelease interdite ici : {text!r}")
        if rest[0] == "-":
            body = rest[1:]
            if "+" in body:
                pre_s, build_s = body.split("+", 1)
                pre = _parse_prerelease(pre_s, text)
                _parse_build(build_s, text)
            else:
                pre = _parse_prerelease(body, text)
        else:
            _parse_build(rest[1:], text)
    return (kind, maj, mino, pat, pre, has_wild)


def _bounds(op, kind, maj, mino, pat, pre, has_wild):
    if kind == "any":
        if op in ("~", "^"):
            raise ValueError(f"joker interdit avec {op}")
        return []
    if op in ("~", "^") and has_wild:
        raise ValueError(f"joker interdit avec {op}")
    if op in ("", "="):
        if kind == "full":
            return [("=", (maj, mino, pat, pre))]
        if op == "=":
            raise ValueError("version complète requise avec =")
        if kind == "major":
            return [(">=", (maj, 0, 0, ())), ("<", (maj + 1, 0, 0, ()))]
        return [(">=", (maj, mino, 0, ())), ("<", (maj, mino + 1, 0, ()))]
    if op in (">", ">=", "<", "<="):
        if kind != "full":
            raise ValueError(f"version complète requise : {op}{''}")
        return [(op, (maj, mino, pat, pre))]
    if op == "~":
        if kind == "major":
            return [(">=", (maj, 0, 0, ())), ("<", (maj + 1, 0, 0, ()))]
        if kind == "minor":
            return [(">=", (maj, mino, 0, ())), ("<", (maj, mino + 1, 0, ()))]
        return [(">=", (maj, mino, pat, pre)), ("<", (maj, mino + 1, 0, ()))]
    if op == "^":
        if kind == "major":
            return [(">=", (maj, 0, 0, ())), ("<", (maj + 1, 0, 0, ()))]
        if kind == "minor":
            upper = (maj + 1, 0, 0, ()) if maj > 0 else (0, mino + 1, 0, ())
            return [(">=", (maj, mino, 0, ())), ("<", upper)]
        if maj > 0:
            upper = (maj + 1, 0, 0, ())
        elif mino > 0:
            upper = (0, mino + 1, 0, ())
        else:
            upper = (0, 0, pat + 1, ())
        return [(">=", (maj, mino, pat, pre)), ("<", upper)]
    raise ValueError(f"opérateur inconnu : {op!r}")


def _check_bound(op, target, v):
    c = _cmp4(v, target)
    if op == "=":
        return c == 0
    if op == ">":
        return c > 0
    if op == ">=":
        return c >= 0
    if op == "<":
        return c < 0
    return c <= 0


def _parse_set(text):
    tokens = text.split()
    if not tokens:
        return []
    if len(tokens) == 3 and tokens[1] == "-":
        a = _parse_comp_ver(tokens[0])
        b = _parse_comp_ver(tokens[2])
        if a[0] != "full" or b[0] != "full":
            raise ValueError(f"bornes de plage incomplètes : {text!r}")
        return [[(">=", (a[1], a[2], a[3], a[4])), ("<=", (b[1], b[2], b[3], b[4]))]]
    comps = []
    for tok in tokens:
        op = ""
        rest = tok
        if tok[0] in "=<>~^":
            if tok[0] in "<>" and len(tok) > 1 and tok[1] == "=":
                op, rest = tok[:2], tok[2:]
            else:
                op, rest = tok[0], tok[1:]
        if not rest:
            raise ValueError(f"plage invalide : {tok!r}")
        kind, maj, mino, pat, pre, has_wild = _parse_comp_ver(rest)
        comps.append(_bounds(op, kind, maj, mino, pat, pre, has_wild))
    return comps


def _parse_range(rng):
    if not isinstance(rng, str):
        raise ValueError(f"plage attendue en str, pas {type(rng).__name__!r}")
    return [_parse_set(part) for part in rng.split("||")]


def satisfies(version, rng):
    pv = _as_parsed(version)
    v = (pv[0], pv[1], pv[2], pv[3])
    for comps in _parse_range(rng):
        if all(_check_bound(op, t, v) for bounds in comps for op, t in bounds):
            return True
    return False
