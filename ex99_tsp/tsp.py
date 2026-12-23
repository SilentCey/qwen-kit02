"""ex99 — Voir SPEC.md. Voyageur de commerce, 2000 points, 20 s."""
import math
import time


def _tour_len(tour, d, n):
    t = tour
    s = 0.0
    prev = t[-1]
    for i in range(n):
        cur = t[i]
        s += d[prev][cur]
        prev = cur
    return s


def _nn(d, n, start):
    unvis = [i for i in range(n) if i != start]
    tour = [start]
    cur = start
    dcur = d[cur]
    while unvis:
        best = 0
        bestv = dcur[unvis[0]]
        for k in range(1, len(unvis)):
            v = dcur[unvis[k]]
            if v < bestv:
                bestv = v
                best = k
        nxt = unvis[best]
        unvis[best] = unvis[-1]
        unvis.pop()
        tour.append(nxt)
        cur = nxt
        dcur = d[cur]
    return tour


def _held_karp(pts):
    n = len(pts)
    if n <= 2:
        return list(range(n))
    d = [[0.0] * n for _ in range(n)]
    for i in range(n - 1):
        xi, yi = pts[i]
        di = d[i]
        for j in range(i + 1, n):
            dx = xi - pts[j][0]
            dy = yi - pts[j][1]
            v = math.sqrt(dx * dx + dy * dy)
            di[j] = v
            d[j][i] = v
    full = (1 << n) - 1
    INF = float("inf")
    dp = [[INF] * n for _ in range(1 << n)]
    par = [[-1] * n for _ in range(1 << n)]
    dp[1][0] = 0.0
    for mask in range(1 << n):
        row = dp[mask]
        prow = par[mask]
        for u in range(n):
            du = row[u]
            if du == INF or not (mask >> u) & 1:
                continue
            for v in range(n):
                if (mask >> v) & 1:
                    continue
                nm = mask | (1 << v)
                nd = du + d[u][v]
                if nd < dp[nm][v]:
                    dp[nm][v] = nd
                    par[nm][v] = u
    # retour à 0
    best_v = 0
    best_l = dp[full][0]
    for v in range(1, n):
        cand = dp[full][v] + d[v][0]
        if cand < best_l:
            best_l = cand
            best_v = v
    tour = [0] * n
    pos = best_v
    mask = full
    for _ in range(n - 1, 0, -1):
        tour[_] = pos
        prev = par[mask][pos]
        mask ^= 1 << pos
        pos = prev
    tour[0] = 0
    return tour


def _dist_matrix(pts):
    n = len(pts)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    d = [[0.0] * n for _ in range(n)]
    for i in range(n - 1):
        xi = xs[i]
        yi = ys[i]
        di = d[i]
        for j in range(i + 1, n):
            dx = xi - xs[j]
            dy = yi - ys[j]
            v = math.sqrt(dx * dx + dy * dy)
            di[j] = v
            d[j][i] = v
    return d


def _two_opt_until_stable(tour, d, n, deadline):
    L = _tour_len(tour, d, n)
    while time.monotonic() < deadline:
        improved = False
        for i in range(n - 1):
            a = tour[i]
            b = tour[i + 1]
            da = d[a]
            db = d[b]
            dab = da[b]
            done = False
            for j in range(i + 2, n - 1):
                c = tour[j]
                e = tour[j + 1]
                if da[c] + db[e] - dab - d[c][e] < -1e-12:
                    tour[i + 1:j + 1] = tour[i + 1:j + 1][::-1]
                    improved = True
                    # l'arete (a,b) devient (a,c)
                    b = tour[i + 1]
                    db = d[b]
                    dab = da[b]
                    done = True
                    break
            if not done and i + 2 < n:
                c = tour[n - 1]
                e0 = tour[0]
                if da[c] + db[e0] - dab - d[c][e0] < -1e-12:
                    tour[i + 1:] = tour[i + 1:][::-1]
                    improved = True
                    b = tour[i + 1]
                    db = d[b]
                    dab = da[b]
        if not improved:
            break
        L = _tour_len(tour, d, n)
    return L


def _double_bridge(tour, n):
    a = n // 4
    b = n // 2
    c = (3 * n) // 4
    tour[:] = tour[:a] + tour[b:c] + tour[a:b] + tour[c:]


def solve(points, time_limit):
    n = len(points)
    if n <= 2:
        return list(range(n))
    budget = max(0.5, time_limit)
    deadline = time.monotonic() + budget - 0.6
    if n <= 12:
        return _held_karp(points)
    pts = [(float(p[0]), float(p[1])) for p in points]
    d = _dist_matrix(pts)

    # construction : plusieurs departs NN
    tour = _nn(d, n, 0)
    L = _tour_len(tour, d, n)
    best_tour = tour[:]
    best_L = L
    for s in (1, n // 3, n // 2, (2 * n) // 3):
        if time.monotonic() > deadline - 8:
            break
        t = _nn(d, n, s)
        l = _tour_len(t, d, n)
        if l < best_L:
            tour = t
            L = l
            best_tour = tour[:]
            best_L = l

    # 2-opt, puis perturbation double-bridge + re-2-opt
    while time.monotonic() < deadline - 3:
        L = _two_opt_until_stable(tour, d, n, deadline)
        if L < best_L:
            best_L = L
            best_tour = tour[:]
        if time.monotonic() > deadline - 3:
            break
        _double_bridge(tour, n)
    L = _two_opt_until_stable(tour, d, n, deadline)
    if L < best_L:
        best_L = L
        best_tour = tour[:]
    return best_tour
