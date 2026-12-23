"""ex17 — voir SPEC.md."""


class _Lit:
    __slots__ = ("ch",)

    def __init__(self, ch):
        self.ch = ch


class _Dot:
    __slots__ = ()


class _Class:
    __slots__ = ("codes", "neg")

    def __init__(self, codes, neg):
        self.codes = codes
        self.neg = neg

    def matches(self, c):
        return (ord(c) in self.codes) != self.neg


class _AStart:
    __slots__ = ()


class _AEnd:
    __slots__ = ()


class _Seq:
    __slots__ = ("items",)

    def __init__(self, items):
        self.items = items


class _Alt:
    __slots__ = ("branches",)

    def __init__(self, branches):
        self.branches = branches


class _Quant:
    __slots__ = ("atom", "kind")

    def __init__(self, atom, kind):
        self.atom = atom
        self.kind = kind


# ---------------- analyseur ----------------

def _parse(pattern):
    if not isinstance(pattern, str):
        raise ValueError("motif invalide")
    n = len(pattern)
    pos = 0

    def err(msg):
        raise ValueError(msg)

    def parse_seq():
        nonlocal pos
        items = []
        while pos < n and pattern[pos] not in ")|":
            items.append(parse_quant())
        return items

    def parse_branches():
        nonlocal pos
        branches = [parse_seq()]
        while pos < n and pattern[pos] == "|":
            pos += 1
            branches.append(parse_seq())
        return branches

    def parse_group():
        # pos juste après le '('
        nonlocal pos
        branches = parse_branches()
        if pos >= n or pattern[pos] != ")":
            err("parenthèse non fermée")
        pos += 1
        if len(branches) == 1:
            seq = branches[0]
            if not seq:
                return _Seq([])
            if len(seq) == 1:
                return seq[0]
            return _Seq(seq)
        return _Alt(branches)

    def parse_quant():
        nonlocal pos
        atom = parse_primary()
        if pos < n and pattern[pos] in "*+?":
            kind = pattern[pos]
            pos += 1
            if pos < n and pattern[pos] in "*+?":
                err("quantificateur multiple")
            return _Quant(atom, kind)
        return atom

    def parse_class():
        # pos juste après le '['
        nonlocal pos
        neg = False
        if pos < n and pattern[pos] == "^":
            neg = True
            pos += 1
        codes = set()
        closed = False
        while pos < n:
            c = pattern[pos]
            if c == "]":
                pos += 1
                closed = True
                break
            if c == "\\":
                pos += 1
                if pos >= n:
                    err("backslash final")
                c1 = pattern[pos]
                pos += 1
            else:
                c1 = c
                pos += 1
            if pos + 1 < n and pattern[pos] == "-" and pattern[pos + 1] != "]":
                pos += 1
                if pattern[pos] == "\\":
                    pos += 1
                    if pos >= n:
                        err("backslash final")
                    c2 = pattern[pos]
                    pos += 1
                else:
                    c2 = pattern[pos]
                    pos += 1
                o1, o2 = ord(c1), ord(c2)
                if o1 > o2:
                    err("mauvaise plage dans la classe")
                codes.update(range(o1, o2 + 1))
            else:
                codes.add(ord(c1))
                if pos + 1 < n and pattern[pos] == "-" and pattern[pos + 1] == "]":
                    codes.add(ord("-"))
                    pos += 1
        if not closed:
            err("classe non fermée")
        return _Class(codes, neg)

    def parse_primary():
        nonlocal pos
        c = pattern[pos]
        if c == "(":
            pos += 1
            return parse_group()
        if c == "[":
            pos += 1
            return parse_class()
        if c == ".":
            pos += 1
            return _Dot()
        if c == "^":
            pos += 1
            return _AStart()
        if c == "$":
            pos += 1
            return _AEnd()
        if c == "\\":
            pos += 1
            if pos >= n:
                err("backslash final")
            ch = pattern[pos]
            pos += 1
            return _Lit(ch)
        if c in "*+?":
            err("quantificateur sans rien à quantifier")
        pos += 1
        return _Lit(c)

    branches = parse_branches()
    if pos != n:
        err("parenthèse en trop")
    if len(branches) == 1:
        return branches[0]
    return [_Alt(branches)]


# ---------------- matching : première correspondance (sémantique re) ----------------

# ---------------- matching : toutes les fins possibles (ordre re) ----------------

def _all(items, text, i):
    n = len(text)
    if not items:
        yield i
        return
    it = items[0]
    rest = items[1:]
    t = it.__class__
    if t is _Lit:
        if i < n and text[i] == it.ch:
            yield from _all(rest, text, i + 1)
    elif t is _Dot:
        if i < n and text[i] != "\n":
            yield from _all(rest, text, i + 1)
    elif t is _Class:
        if i < n and it.matches(text[i]):
            yield from _all(rest, text, i + 1)
    elif t is _AStart:
        if i == 0:
            yield from _all(rest, text, i)
    elif t is _AEnd:
        if i == n:
            yield from _all(rest, text, i)
    elif t is _Seq:
        yield from _all(it.items + rest, text, i)
    elif t is _Alt:
        seen = set()
        for br in it.branches:
            for r in _all(br + rest, text, i):
                if r not in seen:
                    seen.add(r)
                    yield r
    else:  # _Quant
        atom = it.atom
        minrep = 1 if it.kind == "+" else 0
        if it.kind == "?":
            seen = set()
            for r in _all([atom] + rest, text, i):
                if r not in seen:
                    seen.add(r)
                    yield r
            for r in _all(rest, text, i):
                if r not in seen:
                    seen.add(r)
                    yield r
            return
        # * ou + : DFS itératif calqué sur le backtracking glouton de re
        # (on essaie d'abord une répétition de plus, on recule en dernier)
        def atom_ends(p):
            return list(_all([atom], text, p))

        stack = [(i, 0, 0, atom_ends(i))]
        while stack:
            pos, count, idx, ends = stack[-1]
            if idx < len(ends):
                r = ends[idx]
                stack[-1] = (pos, count, idx + 1, ends)
                if r > pos:
                    stack.append((r, count + 1, 0, atom_ends(r)))
                continue
            stack.pop()
            if count >= minrep:
                yield from _all(rest, text, pos)
        return


# ---------------- API ----------------

def search(pattern, text):
    items = _parse(pattern)
    if items and type(items[0]) is _AStart:
        starts = (0,)
    else:
        starts = range(len(text) + 1)
    for s in starts:
        gen = _all(items, text, s)
        r = next(gen, None)
        if r is not None:
            return (s, r)
    return None


def fullmatch(pattern, text):
    items = _parse(pattern)
    target = len(text)
    for r in _all(items, text, 0):
        if r == target:
            return True
    return False
