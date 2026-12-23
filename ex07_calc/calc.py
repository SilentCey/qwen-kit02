"""ex07 — voir SPEC.md."""

_DIGITS = "0123456789"
_MULTIPLICATIVE = {"*", "/", "//", "%", "**"}


class CalcError(ValueError):
    """Erreur de syntaxe ; l'attribut ``pos`` pointe dans l'expression."""

    def __init__(self, message, pos):
        super().__init__(message)
        self.pos = pos


def _tokenize(expr):
    tokens = []
    i = 0
    n = len(expr)
    while i < n:
        c = expr[i]
        if c in " \t":
            i += 1
            continue
        if c in _DIGITS:
            j = i
            while j < n and expr[j] in _DIGITS:
                j += 1
            if j < n and expr[j] == ".":
                j += 1
                while j < n and expr[j] in _DIGITS:
                    j += 1
            text = expr[i:j]
            if "." in text:
                tokens.append(("num", float(text), i, j))
            else:
                if text[0] == "0" and len(text) > 1 and any(ch != "0" for ch in text):
                    raise CalcError("zéro initial interdit dans un entier", i)
                tokens.append(("num", int(text), i, j))
            i = j
            continue
        if c == ".":
            if i + 1 < n and expr[i + 1] in _DIGITS:
                j = i + 1
                while j < n and expr[j] in _DIGITS:
                    j += 1
                tokens.append(("num", float(expr[i:j]), i, j))
                i = j
                continue
            raise CalcError("caractère invalide", i)
        if c in "*/" and i + 1 < n and expr[i + 1] == c:
            tokens.append(("op", c + c, i, i + 2))
            i += 2
            continue
        if c == "(":
            tokens.append(("lparen", c, i, i + 1))
            i += 1
            continue
        if c == ")":
            tokens.append(("rparen", c, i, i + 1))
            i += 1
            continue
        if c in "+-*/%":
            tokens.append(("op", c, i, i + 1))
            i += 1
            continue
        raise CalcError("caractère invalide", i)
    return tokens


class _Parser:
    def __init__(self, tokens, length):
        self.tokens = tokens
        self.length = length
        self.i = 0

    def peek(self):
        if self.i < len(self.tokens):
            return self.tokens[self.i]
        return None

    def advance(self):
        tok = self.tokens[self.i]
        self.i += 1
        return tok

    def _unexpected_element(self, tok):
        raise CalcError("élément inattendu", tok[2])

    def _unexpected_end(self):
        raise CalcError("fin de texte inattendue", self.length)

    def expression(self):
        value = self.term()
        while True:
            tok = self.peek()
            if tok is not None and tok[0] == "op" and tok[1] in "+-":
                self.advance()
                rhs = self.term()
                value = value + rhs if tok[1] == "+" else value - rhs
            else:
                return value

    def term(self):
        value = self.factor()
        while True:
            tok = self.peek()
            if tok is not None and tok[0] == "op" and tok[1] in _MULTIPLICATIVE:
                self.advance()
                rhs = self.factor()
                op = tok[1]
                if op == "*":
                    value *= rhs
                elif op == "/":
                    value = value / rhs
                elif op == "//":
                    value = value // rhs
                else:
                    value = value % rhs
            else:
                return value

    def factor(self):
        sign = 1
        while True:
            tok = self.peek()
            if tok is not None and tok[0] == "op" and tok[1] in "+-":
                self.advance()
                if tok[1] == "-":
                    sign = -sign
            else:
                break
        value = self.power()
        return -value if sign < 0 else value

    def power(self):
        base = self.atom()
        tok = self.peek()
        if tok is not None and tok[0] == "op" and tok[1] == "**":
            self.advance()
            exponent = self.factor()
            return base ** exponent
        return base

    def atom(self):
        tok = self.peek()
        if tok is None:
            self._unexpected_end()
        if tok[0] == "num":
            self.advance()
            return tok[1]
        if tok[0] == "lparen":
            self.advance()
            value = self.expression()
            tok = self.peek()
            if tok is None:
                self._unexpected_end()
            if tok[0] != "rparen":
                self._unexpected_element(tok)
            self.advance()
            return value
        self._unexpected_element(tok)


def evaluate(expr):
    if not isinstance(expr, str):
        raise CalcError("une chaine est attendue", 0)
    tokens = _tokenize(expr)
    parser = _Parser(tokens, len(expr))
    value = parser.expression()
    tok = parser.peek()
    if tok is not None:
        parser._unexpected_element(tok)
    return value
