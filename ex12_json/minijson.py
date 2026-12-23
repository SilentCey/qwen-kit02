"""ex12 — voir SPEC.md."""

_WS = set(" \t\n\r")
_HEX = set("0123456789abcdefABCDEF")


class JSONError(ValueError):
    def __init__(self, message, pos):
        super().__init__(message)
        self.pos = pos


def _parse_string(s, i, n):
    """s[i] == '"' ; renvoie (valeur, nouvelle position)."""
    i += 1
    out = []
    while True:
        if i >= n:
            raise JSONError("chaîne non terminée", n)
        c = s[i]
        if c == '"':
            return "".join(out), i + 1
        if c == "\\":
            bs = i
            i += 1
            if i >= n:
                raise JSONError("échappement invalide", bs)
            e = s[i]
            if e == '"':
                out.append('"')
                i += 1
            elif e == "\\":
                out.append("\\")
                i += 1
            elif e == "/":
                out.append("/")
                i += 1
            elif e == "b":
                out.append("\b")
                i += 1
            elif e == "f":
                out.append("\f")
                i += 1
            elif e == "n":
                out.append("\n")
                i += 1
            elif e == "r":
                out.append("\r")
                i += 1
            elif e == "t":
                out.append("\t")
                i += 1
            elif e == "u":
                h = s[i + 1 : i + 5]
                if len(h) < 4 or any(ch not in _HEX for ch in h):
                    raise JSONError("échappement \\u invalide", bs)
                cp = int(h, 16)
                i += 5
                if 0xD800 <= cp <= 0xDBFF and s[i : i + 2] == "\\u":
                    h2 = s[i + 2 : i + 6]
                    if len(h2) == 4 and all(ch in _HEX for ch in h2):
                        cp2 = int(h2, 16)
                        if 0xDC00 <= cp2 <= 0xDFFF:
                            out.append(
                                chr(0x10000 + ((cp - 0xD800) << 10) + (cp2 - 0xDC00))
                            )
                            i += 6
                            continue
                out.append(chr(cp))
            else:
                raise JSONError("échappement invalide", bs)
        elif ord(c) < 0x20:
            raise JSONError("caractère de contrôle non échappé", i)
        else:
            out.append(c)
            i += 1


def _parse_number(s, i, n):
    """s[i] est '-' ou un chiffre ; renvoie (valeur, nouvelle position)."""
    j = i
    if s[j] == "-":
        j += 1
    if j >= n or not s[j].isdigit():
        raise JSONError("nombre invalide", j if j < n else n)
    if s[j] == "0":
        j += 1
    else:
        while j < n and s[j].isdigit():
            j += 1
    is_float = False
    if j < n and s[j] == ".":
        is_float = True
        j += 1
        if j >= n or not s[j].isdigit():
            raise JSONError("nombre invalide", j)
        while j < n and s[j].isdigit():
            j += 1
    if j < n and s[j] in "eE":
        is_float = True
        j += 1
        if j < n and s[j] in "+-":
            j += 1
        if j >= n or not s[j].isdigit():
            raise JSONError("nombre invalide", j)
        while j < n and s[j].isdigit():
            j += 1
    text = s[i:j]
    if is_float:
        return float(text), j
    return int(text), j


def loads(s):
    if not isinstance(s, str):
        raise JSONError("attendu une str", 0)
    n = len(s)
    i = 0
    # pile de cadres : ["arr", liste, _] | ["objkey", dict, _] | ["objval", dict, clé]
    stack = []
    pending = None
    have = False
    vstart = 0

    while True:
        if not have:
            # analyser une valeur
            while i < n and s[i] in _WS:
                i += 1
            if i >= n:
                raise JSONError("fin de texte inattendue", n)
            vstart = i
            c = s[i]
            if c == "{":
                i += 1
                while i < n and s[i] in _WS:
                    i += 1
                if i < n and s[i] == "}":
                    i += 1
                    pending, have = {}, True
                else:
                    stack.append(["objkey", {}, None])
                    continue
            elif c == "[":
                i += 1
                while i < n and s[i] in _WS:
                    i += 1
                if i < n and s[i] == "]":
                    i += 1
                    pending, have = [], True
                else:
                    stack.append(["arr", [], None])
                    continue
            elif c == '"':
                pending, i = _parse_string(s, i, n)
                have = True
            elif c == "t":
                if not s.startswith("true", i):
                    raise JSONError("littéral invalide", i)
                i += 4
                pending, have = True, True
            elif c == "f":
                if not s.startswith("false", i):
                    raise JSONError("littéral invalide", i)
                i += 5
                pending, have = False, True
            elif c == "n":
                if not s.startswith("null", i):
                    raise JSONError("littéral invalide", i)
                i += 4
                pending, have = None, True
            elif c == "-" or "0" <= c <= "9":
                pending, i = _parse_number(s, i, n)
                have = True
            else:
                raise JSONError("caractère inattendu", i)

        # transmettre la valeur au cadre parent (ou terminer)
        while True:
            if not stack:
                while i < n and s[i] in _WS:
                    i += 1
                if i != n:
                    raise JSONError("données restantes", i)
                return pending
            frame = stack[-1]
            kind = frame[0]
            if kind == "arr":
                frame[1].append(pending)
                while i < n and s[i] in _WS:
                    i += 1
                if i >= n:
                    raise JSONError("fin de texte inattendue", n)
                c = s[i]
                if c == ",":
                    i += 1
                    have = False
                    break
                if c == "]":
                    i += 1
                    pending = frame[1]
                    stack.pop()
                    continue
                raise JSONError("virgule ou ] attendus", i)
            if kind == "objkey":
                if not isinstance(pending, str):
                    raise JSONError("clé d'objet non string", vstart)
                while i < n and s[i] in _WS:
                    i += 1
                if i >= n or s[i] != ":":
                    raise JSONError("':' attendu", i if i < n else n)
                i += 1
                stack[-1] = ["objval", frame[1], pending]
                have = False
                break
            # objval
            frame[1][frame[2]] = pending
            while i < n and s[i] in _WS:
                i += 1
            if i >= n:
                raise JSONError("fin de texte inattendue", n)
            c = s[i]
            if c == ",":
                i += 1
                stack[-1] = ["objkey", frame[1], None]
                have = False
                break
            if c == "}":
                i += 1
                pending = frame[1]
                stack.pop()
                continue
            raise JSONError("virgule ou } attendus", i)
