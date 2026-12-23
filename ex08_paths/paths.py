"""ex08 — voir SPEC.md."""

import heapq


def shortest_path(grid):
    if not isinstance(grid, list) or not grid:
        raise ValueError("grille vide ou invalide")
    for row in grid:
        if not isinstance(row, str):
            raise ValueError("les lignes doivent être des str")
    n = len(grid)
    width = len(grid[0])
    for row in grid:
        if len(row) != width:
            raise ValueError("grille non rectangulaire")
    if width == 0:
        raise ValueError("S ou E absent")
    size = n * width
    start = -1
    goal = -1
    costs = [0] * size  # 0 = mur
    for r in range(n):
        row = grid[r]
        base = r * width
        for c, ch in enumerate(row):
            idx = base + c
            if ch == "S":
                if start != -1:
                    raise ValueError("plusieurs S")
                start = idx
            elif ch == "E":
                if goal != -1:
                    raise ValueError("plusieurs E")
                goal = idx
            elif ch == "#":
                continue
            elif ch == ".":
                costs[idx] = 1
            elif "1" <= ch <= "9":
                costs[idx] = ord(ch) - 48
            else:
                raise ValueError(f"caractère inconnu : {ch!r}")
    if start == -1 or goal == -1:
        raise ValueError("S ou E absent")
    costs[start] = 1  # coût d'une éventuelle ré-entrée (jamais optimal)
    costs[goal] = 1  # entrer dans E coûte 1

    INF = 10**18
    dist = [INF] * size
    prev = [-1] * size
    dist[start] = 0
    pq = [(0, start)]
    found = False
    heappush = heapq.heappush
    heappop = heapq.heappop
    while pq:
        d, pos = heappop(pq)
        if d != dist[pos]:
            continue
        if pos == goal:
            found = True
            break
        if pos >= width:
            nb = pos - width
            w = costs[nb]
            if w:
                nd = d + w
                if nd < dist[nb]:
                    dist[nb] = nd
                    prev[nb] = pos
                    heappush(pq, (nd, nb))
        if pos + width < size:
            nb = pos + width
            w = costs[nb]
            if w:
                nd = d + w
                if nd < dist[nb]:
                    dist[nb] = nd
                    prev[nb] = pos
                    heappush(pq, (nd, nb))
        if pos % width:
            nb = pos - 1
            w = costs[nb]
            if w:
                nd = d + w
                if nd < dist[nb]:
                    dist[nb] = nd
                    prev[nb] = pos
                    heappush(pq, (nd, nb))
        if pos % width != width - 1:
            nb = pos + 1
            w = costs[nb]
            if w:
                nd = d + w
                if nd < dist[nb]:
                    dist[nb] = nd
                    prev[nb] = pos
                    heappush(pq, (nd, nb))
    if not found:
        return None

    path = []
    cur = goal
    while cur != start:
        path.append((cur // width, cur % width))
        cur = prev[cur]
    path.append((start // width, start % width))
    path.reverse()
    return dist[goal], path
