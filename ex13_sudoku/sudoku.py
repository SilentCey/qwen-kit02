"""ex13 — voir SPEC.md."""

_ALL = 0x1FF

_ROWS = [[r * 9 + c for c in range(9)] for r in range(9)]
_COLS = [[r * 9 + c for r in range(9)] for c in range(9)]
_BOXES = [
    [(br * 3 + dr) * 9 + (bc * 3 + dc) for dr in range(3) for dc in range(3)]
    for br in range(3)
    for bc in range(3)
]
_UNITS = _ROWS + _COLS + _BOXES


def _build_peers():
    peers = []
    for p in range(81):
        s = set()
        for u in _UNITS:
            if p in u:
                s.update(u)
        s.discard(p)
        peers.append(list(s))
    return peers


_PEERS = _build_peers()


def _propagate(cands):
    """Réduit par singles nus et cachés ; False si contradiction."""
    while True:
        progressed = False
        for p in range(81):
            m = cands[p]
            if not (m & (m - 1)):
                if m == 0:
                    return False
                for q in _PEERS[p]:
                    if cands[q] & m:
                        cands[q] &= ~m
                        if not cands[q]:
                            return False
                        progressed = True
        for unit in _UNITS:
            for d in range(9):
                bit = 1 << d
                n = 0
                last = -1
                for p in unit:
                    if cands[p] & bit:
                        n += 1
                        last = p
                        if n > 1:
                            break
                if n == 0:
                    return False
                if n == 1 and cands[last] != bit:
                    cands[last] = bit
                    progressed = True
        if not progressed:
            return True


def _search(cands):
    best_p = -1
    best_n = 10
    for p in range(81):
        m = cands[p]
        if m & (m - 1):
            n = m.bit_count()
            if n < best_n:
                best_n = n
                best_p = p
                if n == 2:
                    break
    if best_p < 0:
        return cands
    m = cands[best_p]
    for d in range(9):
        bit = 1 << d
        if m & bit:
            trial = cands[:]
            trial[best_p] = bit
            if _propagate(trial):
                res = _search(trial)
                if res is not None:
                    return res
    return None


_WS = " \t\r\n"


def solve(puzzle):
    if not isinstance(puzzle, str):
        raise ValueError("puzzle doit être une str")
    cells = []
    for ch in puzzle:
        if ch in _WS:
            continue
        if "1" <= ch <= "9":
            cells.append(ord(ch) - 48)
        elif ch == "0" or ch == ".":
            cells.append(0)
        else:
            raise ValueError("caractère invalide : %r" % ch)
    if len(cells) != 81:
        raise ValueError("attendu 81 cases, lu %d" % len(cells))

    cands = [0] * 81
    used_r = [0] * 9
    used_c = [0] * 9
    used_b = [0] * 9
    for p, d in enumerate(cells):
        if d:
            r = p // 9
            c = p % 9
            b = (r // 3) * 3 + c // 3
            bit = 1 << (d - 1)
            if (used_r[r] | used_c[c] | used_b[b]) & bit:
                return None
            used_r[r] |= bit
            used_c[c] |= bit
            used_b[b] |= bit
            cands[p] = bit
    for p in range(81):
        if cands[p]:
            continue
        r = p // 9
        c = p % 9
        b = (r // 3) * 3 + c // 3
        m = _ALL & ~(used_r[r] | used_c[c] | used_b[b])
        if not m:
            return None
        cands[p] = m
    if not _propagate(cands):
        return None
    done = _search(cands)
    if done is None:
        return None
    return "".join(str(m.bit_length()) for m in done)
