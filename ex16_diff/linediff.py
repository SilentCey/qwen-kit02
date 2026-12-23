"""ex16 — voir SPEC.md."""


def diff(a, b):
    n = len(a)
    m = len(b)
    if n == 0 and m == 0:
        return []
    if n == 0:
        return [("+", line) for line in b]
    if m == 0:
        return [("-", line) for line in a]
    if a == b:
        return [(" ", line) for line in a]

    # Algorithme de Myers : phase avant, O((N+M) * D) où D = taille du diff minimal.
    max_d = n + m
    trace = []
    v = {}
    found = None
    for d in range(max_d + 1):
        new_v = {}
        for k in range(-d, d + 1, 2):
            if d == 0:
                x = 0
            elif k == -d or (k != d and v[k - 1] < v[k + 1]):
                x = v[k + 1]
            else:
                x = v[k - 1] + 1
            y = x - k
            while x < n and y < m and a[x] == b[y]:
                x += 1
                y += 1
            new_v[k] = x
            if x == n and y == m:
                found = d
                break
        trace.append(new_v)
        v = new_v
        if found is not None:
            break

    # Backtrack : on reconstitue les opérations de (n, m) vers (0, 0).
    ops = []
    x = n
    y = m
    for d in range(found, 0, -1):
        k = x - y
        prev = trace[d - 1]
        if k == -d or (k != d and prev[k - 1] < prev[k + 1]):
            prev_k = k + 1
        else:
            prev_k = k - 1
        prev_x = prev[prev_k]
        prev_y = prev_x - prev_k
        if prev_k == k - 1:
            # suppression a[prev_x], puis serpent diagonal
            while x > prev_x + 1:
                ops.append((" ", a[x - 1]))
                x -= 1
                y -= 1
            ops.append(("-", a[prev_x]))
            x -= 1
        else:
            # insertion b[prev_y], puis serpent diagonal
            while x > prev_x:
                ops.append((" ", a[x - 1]))
                x -= 1
                y -= 1
            ops.append(("+", b[prev_y]))
            y -= 1
    # serpent initial (diagonale 0)
    while x > 0:
        ops.append((" ", a[x - 1]))
        x -= 1
        y -= 1
    ops.reverse()
    return ops
