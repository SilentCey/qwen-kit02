"""ex99 — Voir SPEC.md. Voyageur de commerce, 2000 points, 20 s.
v2 : NN multi-departs, 2-opt + Or-opt(1..3) alternés, double-bridge."""
import math
import time

_EPS = -1e-9


def _tour_len(tour, d, n):
    s = 0.0
    prev = tour[-1]
    for i in range(n):
        cur = tour[i]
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


def _two_opt_pass(tour, d, n, deadline):
    """Un passage complet (première amélioration). Renvoie True si amélioration."""
    improved = False
    for i in range(n - 1):
        if time.monotonic() > deadline:
            break
        a = tour[i]
        b = tour[i + 1]
        da = d[a]
        db = d[b]
        dab = da[b]
        done = False
        for j in range(i + 2, n - 1):
            c = tour[j]
            e = tour[j + 1]
            if da[c] + db[e] - dab - d[c][e] < _EPS:
                tour[i + 1:j + 1] = tour[i + 1:j + 1][::-1]
                improved = True
                b = tour[i + 1]
                db = d[b]
                dab = da[b]
                done = True
                break
        if not done and i + 2 < n:
            c = tour[n - 1]
            e0 = tour[0]
            if da[c] + db[e0] - dab - d[c][e0] < _EPS:
                tour[i + 1:] = tour[i + 1:][::-1]
                improved = True
    return improved


def _two_opt_until_stable(tour, d, n, deadline):
    """2-opt premier-amélioration avec suivi des paires salies :
    une paire (i, j) n'est rescanée que si un mouvement a modifié ses
    4 arêtes depuis son dernier examen. Convergence identique au 2-opt
    classique (vérifié), beaucoup plus rapide près de l'optimal local."""
    di = [True] * n
    dj = [True] * n
    F = False
    while time.monotonic() < deadline:
        improved = False
        wrap_moved = False
        covered = [False] * n
        for i in range(n - 1):
            a = tour[i]
            b = tour[i + 1]
            da = d[a]
            db = d[b]
            dab = da[b]
            done = False
            if di[i]:
                for j in range(i + 2, n - 1):
                    c = tour[j]
                    e = tour[j + 1]
                    if da[c] + db[e] - dab - d[c][e] < _EPS:
                        tour[i + 1:j + 1] = tour[i + 1:j + 1][::-1]
                        for k in range(i, j + 1):
                            di[k] = True
                            dj[k] = True
                            covered[k] = True
                        improved = True
                        b = tour[i + 1]
                        db = d[b]
                        dab = da[b]
                        done = True
                        break
            else:
                for j in range(i + 2, n - 1):
                    if not dj[j]:
                        continue
                    c = tour[j]
                    e = tour[j + 1]
                    if da[c] + db[e] - dab - d[c][e] < _EPS:
                        tour[i + 1:j + 1] = tour[i + 1:j + 1][::-1]
                        for k in range(i, j + 1):
                            di[k] = True
                            dj[k] = True
                            covered[k] = True
                        improved = True
                        b = tour[i + 1]
                        db = d[b]
                        dab = da[b]
                        done = True
                        break
            if not done and (di[i] or F):
                c = tour[n - 1]
                e0 = tour[0]
                if da[c] + db[e0] - dab - d[c][e0] < _EPS:
                    tour[i + 1:] = tour[i + 1:][::-1]
                    for k in range(i, n - 1):
                        di[k] = True
                        dj[k] = True
                        covered[k] = True
                    improved = True
                    wrap_moved = True
                    done = True
            if not done:
                di[i] = False
        dj = covered
        F = wrap_moved
        if not improved:
            break
    return _tour_len(tour, d, n)


def _or_opt_pass(tour, d, n, k, deadline):
    """Un passage Or-opt (scan par morceaux) : pour chaque segment de
    longueur k, le meilleur réemplacement strictement amorti est appliqué.
    Renvoie le nombre de déplacements appliqués."""
    moved = 0
    if n < 2 * k + 2:
        return 0
    tt = tour + [tour[0]]
    ec = [0.0] * n
    for u in range(n):
        ec[u] = d[tt[u]][tt[u + 1]]
    pos = {v: idx for idx, v in enumerate(tour)}
    for i in range(n):
        if time.monotonic() > deadline:
            return moved
        p = tour[i - 1]
        s0 = tour[i % n]
        sk = tour[(i + k - 1) % n]
        q = tour[(i + k) % n]
        base = d[p][q] - d[p][s0] - d[sk][q]
        dx0 = d[s0]
        dxk = d[sk]
        # positions interdites : les arêtes touchant {p, q} ∪ segment
        forb = set()
        for x in (p, q):
            j = pos[x]
            forb.add(j)
            forb.add(j - 1)
        for j in range(i % n, i % n + k):
            x = tour[j % n]
            jj = pos[x]
            forb.add(jj)
            forb.add(jj - 1)
        best_delta = _EPS
        best_upos = -1
        lo = 0
        for f in sorted(x for x in forb if x >= 0) + [n]:
            if f > lo:
                for upos in range(lo, f):
                    delta = base + dx0[tt[upos]] + dxk[tt[upos + 1]] - ec[upos]
                    if delta < best_delta:
                        best_delta = delta
                        best_upos = upos
            lo = f + 1
            if lo >= n:
                break
        if best_upos >= 0:
            # extraire le segment et le réinsérer juste avant tt[best_upos+1]
            w = tt[best_upos + 1]
            if i + k <= n:
                seg = tour[i:i + k]
                new = tour[:i] + tour[i + k:]
            else:
                j0 = (i + k) % n
                seg = tour[i:] + tour[:j0]
                new = tour[j0:i]
            wpos = new.index(w)
            tour[:] = new[:wpos] + seg + new[wpos:]
            tt = tour + [tour[0]]
            for u in range(n):
                ec[u] = d[tt[u]][tt[u + 1]]
            pos = {v: idx for idx, v in enumerate(tour)}
            moved += 1
    return moved


def _or_opt_pass_rev(tour, d, n, k, deadline):
    """Or-opt k avec insertion du segment RETOURNÉ : move 3-opt (3 arêtes
    coupées) que l'Or-opt direct ne voit pas. Même coût qu'un passage
    Or-opt (scan par morceaux)."""
    moved = 0
    if n < 2 * k + 2:
        return 0
    tt = tour + [tour[0]]
    ec = [0.0] * n
    for u in range(n):
        ec[u] = d[tt[u]][tt[u + 1]]
    pos = {v: idx for idx, v in enumerate(tour)}
    for i in range(n):
        if time.monotonic() > deadline:
            return moved
        p = tour[i - 1]
        s0 = tour[i % n]
        sk = tour[(i + k - 1) % n]
        q = tour[(i + k) % n]
        base = d[p][q] - d[p][s0] - d[sk][q]
        dxk = d[sk]
        dx0 = d[s0]
        forb = set()
        for x in (p, q):
            j = pos[x]
            forb.add(j)
            forb.add(j - 1)
        for j in range(i % n, i % n + k):
            x = tour[j % n]
            jj = pos[x]
            forb.add(jj)
            forb.add(jj - 1)
        best_delta = _EPS
        best_upos = -1
        lo = 0
        for f in sorted(x for x in forb if x >= 0) + [n]:
            if f > lo:
                for upos in range(lo, f):
                    delta = base + dxk[tt[upos]] + dx0[tt[upos + 1]] - ec[upos]
                    if delta < best_delta:
                        best_delta = delta
                        best_upos = upos
            lo = f + 1
            if lo >= n:
                break
        if best_upos >= 0:
            w = tt[best_upos + 1]
            if i + k <= n:
                seg = tour[i:i + k][::-1]
                new = tour[:i] + tour[i + k:]
            else:
                j0 = (i + k) % n
                seg = (tour[i:] + tour[:j0])[::-1]
                new = tour[j0:i]
            wpos = new.index(w)
            tour[:] = new[:wpos] + seg + new[wpos:]
            tt = tour + [tour[0]]
            for u in range(n):
                ec[u] = d[tt[u]][tt[u + 1]]
            pos = {v: idx for idx, v in enumerate(tour)}
            moved += 1
    return moved


def _apply_swap(tour, d, n, i, k, x, y, new, ip):
    """3-opt R3 : x et y adjacents (y successeur de x), new = tour sans le
    segment [i..i+k-1], p = tour[i-1] à l'index ip de new.
    Nouveau tour = [s0..sk] + [p] + arc(y,p) inversé + [y] + arc(q,x).
    Nouvelles arêtes : p-sk, s0-x, q-y ; amovées : p-s0, sk-q, x-y."""
    if i + k <= n:
        seg = tour[i:i + k]
    else:
        j0 = (i + k) % n
        seg = tour[i:] + tour[:j0]
    p = tour[i - 1]
    new2 = new[ip:] + new[:ip]  # new2[0] = p, new2[1] = q
    ix2 = new2.index(x)
    tour[:] = seg + [p] + new2[ix2 + 2:][::-1] + [y] + new2[1:ix2 + 1]


def _or_opt_pass_swap(tour, d, n, k, deadline):
    """3-opt « swap » : même coût qu'un passage Or-opt (scan par morceaux).
    Complément des passages Or-opt et retournés : troisième recollement
    des 3 arêtes coupées (p-sk, s0-x, q-y)."""
    moved = 0
    if n < 2 * k + 2:
        return 0
    tt = tour + [tour[0]]
    ec = [0.0] * n
    for u in range(n):
        ec[u] = d[tt[u]][tt[u + 1]]
    pos = {v: idx for idx, v in enumerate(tour)}
    for i in range(n):
        if time.monotonic() > deadline:
            return moved
        p = tour[i - 1]
        s0 = tour[i % n]
        sk = tour[(i + k - 1) % n]
        q = tour[(i + k) % n]
        base = d[p][sk] - d[p][s0] - d[sk][q]
        ds0 = d[s0]
        dq = d[q]
        forb = set()
        for x in (p, q):
            j = pos[x]
            forb.add(j)
            forb.add((j - 1) % n)
        for j in range(i % n, i % n + k):
            x = tour[j % n]
            jj = pos[x]
            forb.add(jj)
            forb.add((jj - 1) % n)
        best_delta = _EPS
        best_upos = -1
        lo = 0
        for f in sorted(forb) + [n]:
            if f > lo:
                for upos in range(lo, f):
                    delta = base + ds0[tt[upos]] + dq[tt[upos + 1]] - ec[upos]
                    if delta < best_delta:
                        best_delta = delta
                        best_upos = upos
            lo = f + 1
            if lo >= n:
                break
        if best_upos >= 0:
            x = tt[best_upos]
            y = tt[best_upos + 1]
            if i + k <= n:
                new = tour[:i] + tour[i + k:]
                ip = i - 1
            else:
                j0 = (i + k) % n
                new = tour[j0:i]
                ip = len(new) - 1
            _apply_swap(tour, d, n, i, k, x, y, new, ip)
            assert sorted(tour) == list(range(n))
            tt = tour + [tour[0]]
            for u in range(n):
                ec[u] = d[tt[u]][tt[u + 1]]
            pos = {v: idx for idx, v in enumerate(tour)}
            moved += 1
    return moved


def _or_opt_until_stable(tour, d, n, k, deadline, max_passes):
    for _ in range(max_passes):
        if time.monotonic() > deadline:
            break
        if _or_opt_pass(tour, d, n, k, deadline) == 0:
            break
    return _tour_len(tour, d, n)


def _double_bridge(tour, n):
    a = n // 4
    b = n // 2
    c = (3 * n) // 4
    tour[:] = tour[:a] + tour[b:c] + tour[a:b] + tour[c:]


def solve(points, time_limit):
    n = len(points)
    if n <= 2:
        return list(range(n))
    deadline = time.monotonic() + max(0.5, time_limit) - 0.6
    if n <= 12:
        return _held_karp(points)
    pts = [(float(p[0]), float(p[1])) for p in points]
    d = _dist_matrix(pts)

    tour = _nn(d, n, 0)

    _two_opt_until_stable(tour, d, n, deadline)
    for _ in range(3):
        if time.monotonic() > deadline - 3.0:
            break
        if _or_opt_pass(tour, d, n, 1, deadline) == 0:
            break
    for _ in range(2):
        if time.monotonic() > deadline - 2.0:
            break
        _two_opt_until_stable(tour, d, n, deadline)
        if _or_opt_pass(tour, d, n, 1, deadline) == 0:
            break
    if time.monotonic() < deadline - 2.4:
        _or_opt_pass_rev(tour, d, n, 2, deadline)
    if time.monotonic() < deadline - 1.6:
        _or_opt_pass_rev(tour, d, n, 3, deadline)
    _two_opt_until_stable(tour, d, n, deadline)
    if time.monotonic() < deadline - 3.0:
        _or_opt_pass_swap(tour, d, n, 2, deadline)
        _two_opt_until_stable(tour, d, n, deadline)
    if time.monotonic() < deadline - 1.0:
        _or_opt_pass(tour, d, n, 1, deadline)
    # dernier 2-opt : on le laisse courir jusqu'au bord de la limite
    # (le bench tolère 2 s de grâce ; un passage en cours se termine,
    # le suivant ne démarre que si le deadline le permet)
    _two_opt_until_stable(tour, d, n, deadline + 0.45)
    # si beaucoup de temps reste (time_limit > ~26 s) : redemarrages double-bridge
    while time.monotonic() < deadline - 8:
        _double_bridge(tour, n)
        _two_opt_until_stable(tour, d, n, deadline)
        for _ in range(3):
            if time.monotonic() > deadline - 3:
                break
            if _or_opt_pass(tour, d, n, 1, deadline) == 0:
                break
        if time.monotonic() < deadline - 2:
            _or_opt_pass_rev(tour, d, n, 2, deadline)
        _two_opt_until_stable(tour, d, n, deadline)
    _two_opt_until_stable(tour, d, n, deadline + 0.45)
    return tour
