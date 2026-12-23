"""ex15 — voir SPEC.md."""
import sys

sys.setrecursionlimit(100000)


class LispError(Exception):
    pass


class _Closure:
    __slots__ = ("params", "body", "env")

    def __init__(self, params, body, env):
        self.params = params
        self.body = body
        self.env = env


class _Prim:
    __slots__ = ("name", "fn")

    def __init__(self, name, fn):
        self.name = name
        self.fn = fn


class Env:
    __slots__ = ("vars", "parent")

    def __init__(self, parent, vars=None):
        self.parent = parent
        self.vars = {} if vars is None else vars


_S_QUOTE = sys.intern("quote")
_S_IF = sys.intern("if")
_S_DEFINE = sys.intern("define")
_S_SET = sys.intern("set!")
_S_LAMBDA = sys.intern("lambda")
_S_LET = sys.intern("let")
_S_BEGIN = sys.intern("begin")
_S_COND = sys.intern("cond")
_S_AND = sys.intern("and")
_S_OR = sys.intern("or")
_S_ELSE = sys.intern("else")

_SPECIALS = {
    _S_QUOTE,
    _S_IF,
    _S_DEFINE,
    _S_SET,
    _S_LAMBDA,
    _S_LET,
    _S_BEGIN,
    _S_COND,
    _S_AND,
    _S_OR,
}


# ---------------- lecture ----------------

def _is_int_word(w):
    if not w:
        return False
    start = 1 if w[0] == "-" else 0
    if start == len(w):
        return False
    for ch in w[start:]:
        if ch < "0" or ch > "9":
            return False
    return True


def _read(source):
    if not isinstance(source, str):
        raise LispError("source doit être une str")
    exprs = []
    stack = []
    QUOTE = object()
    i = 0
    n = len(source)
    WS = " \t\r\n"
    while i < n:
        c = source[i]
        if c in WS:
            i += 1
            continue
        if c == ";":
            while i < n and source[i] != "\n":
                i += 1
            continue
        if c == "(":
            stack.append([])
            i += 1
            continue
        if c == ")":
            if not stack:
                raise LispError("parenthèse fermante en trop")
            top = stack.pop()
            if top is QUOTE:
                raise LispError("' sans expression")
            v = top
            while stack and stack[-1] is QUOTE:
                stack.pop()
                v = [_S_QUOTE, v]
            if stack:
                stack[-1].append(v)
            else:
                exprs.append(v)
            i += 1
            continue
        if c == "'":
            stack.append(QUOTE)
            i += 1
            continue
        j = i
        while j < n and source[j] not in WS + "();":
            j += 1
        word = source[i:j]
        i = j
        if word == "#t":
            v = True
        elif word == "#f":
            v = False
        elif _is_int_word(word):
            v = int(word)
        else:
            v = sys.intern(word)
        while stack and stack[-1] is QUOTE:
            stack.pop()
            v = [_S_QUOTE, v]
        if stack:
            stack[-1].append(v)
        else:
            exprs.append(v)
    for item in stack:
        if item is not QUOTE:
            raise LispError("parenthèse non fermée")
    if stack:
        raise LispError("' sans expression")
    return exprs


# ---------------- primitives ----------------

def _need_int(x, name):
    if type(x) is not int:
        raise LispError("%s : entier attendu" % name)


def _truthy(v):
    """Seul #f (False) est faux."""
    return v is not False


def _p_add(args, name):
    for a in args:
        _need_int(a, name)
    return sum(args)


def _p_mul(args, name):
    for a in args:
        _need_int(a, name)
    r = 1
    for a in args:
        r *= a
    return r


def _p_sub(args, name):
    for a in args:
        _need_int(a, name)
    if len(args) == 1:
        return -args[0]
    r = args[0]
    for a in args[1:]:
        r -= a
    return r


def _p_quotient(args, name):
    a, b = args
    _need_int(a, name)
    _need_int(b, name)
    if b == 0:
        raise LispError("division par zéro")
    q, r = divmod(a, b)
    if r and (a < 0) != (b < 0):
        q += 1
    return q


def _p_remainder(args, name):
    a, b = args
    _need_int(a, name)
    _need_int(b, name)
    if b == 0:
        raise LispError("division par zéro")
    q, r = divmod(a, b)
    if r and (a < 0) != (b < 0):
        r -= b
    return r


def _p_cmp(op, args, name):
    for a in args:
        _need_int(a, name)
    r = True
    for x, y in zip(args, args[1:]):
        if op == "=":
            r = x == y
        elif op == "<":
            r = x < y
        elif op == ">":
            r = x > y
        elif op == "<=":
            r = x <= y
        else:
            r = x >= y
        if not r:
            return False
    return True


def _p_not(args, name):
    return args[0] is False


def _p_list(args, name):
    return list(args)


def _p_cons(args, name):
    a, b = args
    if not isinstance(b, list):
        raise LispError("cons : le 2e argument doit être une liste")
    return [a] + b


def _p_car(args, name):
    x = args[0]
    if not isinstance(x, list) or not x:
        raise LispError("car : liste non vide attendue")
    return x[0]


def _p_cdr(args, name):
    x = args[0]
    if not isinstance(x, list) or not x:
        raise LispError("cdr : liste non vide attendue")
    return x[1:]


def _p_null(args, name):
    return isinstance(args[0], list) and not args[0]


def _p_pair(args, name):
    return isinstance(args[0], list) and bool(args[0])


def _p_length(args, name):
    x = args[0]
    if not isinstance(x, list):
        raise LispError("length : liste attendue")
    return len(x)


def _p_eq(args, name):
    a, b = args
    if type(a) is int and type(b) is int:
        return a == b
    if type(a) is bool and type(b) is bool:
        return a == b
    if isinstance(a, str) and isinstance(b, str):
        return a == b
    if (
        isinstance(a, list)
        and isinstance(b, list)
        and not a
        and not b
    ):
        return True
    return a is b


def _make_global():
    prims = {
        "+": _Prim("+", _p_add),
        "*": _Prim("*", _p_mul),
        "-": _Prim("-", _p_sub),
        "quotient": _Prim("quotient", _p_quotient),
        "remainder": _Prim("remainder", _p_remainder),
        "=": _Prim("=", lambda a, n: _p_cmp("=", a, n)),
        "<": _Prim("<", lambda a, n: _p_cmp("<", a, n)),
        ">": _Prim(">", lambda a, n: _p_cmp(">", a, n)),
        "<=": _Prim("<=", lambda a, n: _p_cmp("<=", a, n)),
        ">=": _Prim(">=", lambda a, n: _p_cmp(">=", a, n)),
        "not": _Prim("not", _p_not),
        "list": _Prim("list", _p_list),
        "cons": _Prim("cons", _p_cons),
        "car": _Prim("car", _p_car),
        "cdr": _Prim("cdr", _p_cdr),
        "null?": _Prim("null?", _p_null),
        "pair?": _Prim("pair?", _p_pair),
        "length": _Prim("length", _p_length),
        "eq?": _Prim("eq?", _p_eq),
    }
    return Env(None, prims)


# ---------------- évaluation ----------------

def _lookup(env, name):
    e = env
    while e is not None:
        if name in e.vars:
            return e.vars[name]
        e = e.parent
    raise LispError("symbole non lié : %s" % name)


def _set(env, name, value):
    e = env
    while e is not None:
        if name in e.vars:
            e.vars[name] = value
            return
        e = e.parent
    raise LispError("set! : symbole non lié : %s" % name)


def _check_params(params):
    if not isinstance(params, list):
        raise LispError("lambda : paramètres non valides")
    for p in params:
        if not isinstance(p, str):
            raise LispError("lambda : paramètre non symbole")
    return params


def _eval(expr, env, tail=False):
    while True:
        if not isinstance(expr, list):
            if type(expr) is int or type(expr) is bool:
                return expr
            if type(expr) is str:
                return _lookup(env, expr)
            raise LispError("expression inattendue")
        if not expr:
            raise LispError("() en position d'expression")
        head = expr[0]
        rest = expr[1:]
        if type(head) is str and head in _SPECIALS:
            if head is _S_QUOTE:
                if len(rest) != 1:
                    raise LispError("quote : 1 argument attendu")
                return rest[0]
            if head is _S_IF:
                if len(rest) not in (2, 3):
                    raise LispError("if : 2 ou 3 arguments attendus")
                t = _eval(rest[0], env)
                if _truthy(t):
                    expr, env, tail = rest[1], env, True
                elif len(rest) == 3:
                    expr, env, tail = rest[2], env, True
                else:
                    return []
                continue
            if head is _S_DEFINE:
                if len(rest) < 2:
                    raise LispError("define : forme invalide")
                if isinstance(rest[0], str):
                    if len(rest) != 2:
                        raise LispError("define : forme invalide")
                    env.vars[rest[0]] = _eval(rest[1], env)
                    return None
                if isinstance(rest[0], list) and rest[0]:
                    name = rest[0][0]
                    if not isinstance(name, str):
                        raise LispError("define : nom non symbole")
                    params = _check_params(rest[0][1:])
                    body = rest[1:]
                    if not body:
                        raise LispError("define : corps manquant")
                    env.vars[name] = _Closure(params, body, env)
                    return None
                raise LispError("define : forme invalide")
            if head is _S_SET:
                if len(rest) != 2 or not isinstance(rest[0], str):
                    raise LispError("set! : (set! nom expr) attendu")
                _set(env, rest[0], _eval(rest[1], env))
                return None
            if head is _S_LAMBDA:
                if len(rest) < 2 or not isinstance(rest[0], list):
                    raise LispError("lambda : (lambda (params) corps...) attendu")
                params = _check_params(rest[0])
                body = rest[1:]
                if not body:
                    raise LispError("lambda : corps manquant")
                return _Closure(params, body, env)
            if head is _S_LET:
                if len(rest) < 2 or not isinstance(rest[0], list):
                    raise LispError("let : forme invalide")
                bindings = []
                for b in rest[0]:
                    if (
                        not isinstance(b, list)
                        or len(b) != 2
                        or not isinstance(b[0], str)
                    ):
                        raise LispError("let : liaison invalide")
                    bindings.append((b[0], b[1]))
                body = rest[1:]
                if not body:
                    raise LispError("let : corps manquant")
                vs = {}
                for name, e in bindings:
                    vs[name] = _eval(e, env)
                env = Env(env, vs)
                for e in body[:-1]:
                    _eval(e, env)
                expr, env, tail = body[-1], env, True
                continue
            if head is _S_BEGIN:
                if not rest:
                    raise LispError("begin : au moins 1 expression attendue")
                for e in rest[:-1]:
                    _eval(e, env)
                expr, env, tail = rest[-1], env, True
                continue
            if head is _S_COND:
                for clause in rest:
                    if not isinstance(clause, list) or not clause:
                        raise LispError("cond : clause invalide")
                    t = clause[0]
                    body = clause[1:]
                    if t is _S_ELSE:
                        if not body:
                            return True
                        for e in body[:-1]:
                            _eval(e, env)
                        expr, env, tail = body[-1], env, True
                        break
                    tv = _eval(t, env)
                    if _truthy(tv):
                        if not body:
                            return True
                        for e in body[:-1]:
                            _eval(e, env)
                        expr, env, tail = body[-1], env, True
                        break
                else:
                    return []
                continue
            if head is _S_AND:
                for k, a in enumerate(rest):
                    if k == len(rest) - 1:
                        expr, env, tail = a, env, True
                        break
                    v = _eval(a, env)
                    if v is False:
                        return v
                else:
                    return True
                continue
            # head is _S_OR
            for k, a in enumerate(rest):
                if k == len(rest) - 1:
                    expr, env, tail = a, env, True
                    break
                v = _eval(a, env)
                if v is not False:
                    return v
            else:
                return False
            continue
        # appel
        proc = _eval(head, env)
        if isinstance(proc, _Prim):
            args = [_eval(a, env) for a in rest]
            nargs = len(args)
            name = proc.name
            if name in ("+", "*"):
                pass
            elif name == "-":
                if nargs < 1:
                    raise LispError("- : au moins 1 argument attendu")
            elif name == "not":
                if nargs != 1:
                    raise LispError("not : 1 argument attendu")
            elif name in ("quotient", "remainder", "cons", "eq?"):
                if nargs != 2:
                    raise LispError("%s : 2 arguments attendus" % name)
            elif name in ("car", "cdr", "null?", "pair?", "length"):
                if nargs != 1:
                    raise LispError("%s : 1 argument attendu" % name)
            elif name in ("=", "<", ">", "<=", ">="):
                if nargs < 2:
                    raise LispError("%s : au moins 2 arguments attendus" % name)
            return proc.fn(args, name)
        if isinstance(proc, _Closure):
            if len(rest) != len(proc.params):
                raise LispError(
                    "mauvais nombre d'arguments : %d attendus, %d donnés"
                    % (len(proc.params), len(rest))
                )
            args = [_eval(a, env) for a in rest]
            vs = {}
            for p, a in zip(proc.params, args):
                vs[p] = a
            env = Env(proc.env, vs)
            body = proc.body
            for e in body[:-1]:
                _eval(e, env)
            expr, env, tail = body[-1], env, True
            continue
        raise LispError("appel de quelque chose qui n'est pas une procédure")


def run(source):
    exprs = _read(source)
    env = _make_global()
    result = None
    for e in exprs:
        result = _eval(e, env)
    return result


def to_str(value):
    if value is True:
        return "#t"
    if value is False:
        return "#f"
    if type(value) is int:
        return str(value)
    if type(value) is str:
        return value
    if isinstance(value, list):
        if not value:
            return "()"
        return "(" + " ".join(to_str(x) for x in value) + ")"
    if isinstance(value, (_Prim, _Closure)):
        return "#<procedure>"
    raise LispError("valeur inconnue")
