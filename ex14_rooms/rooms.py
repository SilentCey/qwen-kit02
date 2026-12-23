"""ex14 — voir SPEC.md."""
import bisect
import heapq


def _check_meeting(m, nfields, what):
    if not isinstance(m, (tuple, list)) or len(m) != nfields:
        raise ValueError("%s : attendu un %d-uple d'entiers" % (what, nfields))
    for x in m:
        if type(x) is not int:
            raise ValueError("%s : valeurs non entières" % what)
    if not m[0] < m[1]:
        raise ValueError("%s : start < end requis" % what)
    return m


def assign_rooms(meetings):
    try:
        items = list(meetings)
    except TypeError:
        raise ValueError("meetings doit être une liste de (start, end)")
    parsed = []
    for idx, m in enumerate(items):
        s, e = _check_meeting(m, 2, "assign_rooms")
        parsed.append((s, e, idx))
    parsed.sort(key=lambda t: t[0])
    heap = []  # (end, salle)
    room_of = [0] * len(items)
    next_room = 0
    for s, e, idx in parsed:
        if heap and heap[0][0] <= s:
            _, room = heapq.heappop(heap)
            heapq.heappush(heap, (e, room))
        else:
            room = next_room
            next_room += 1
            heapq.heappush(heap, (e, room))
        room_of[idx] = room
    return room_of


def best_schedule(meetings):
    try:
        items = list(meetings)
    except TypeError:
        raise ValueError("meetings doit être une liste de (start, end, value)")
    parsed = []
    for idx, m in enumerate(items):
        s, e, v = _check_meeting(m, 3, "best_schedule")
        if v < 0:
            raise ValueError("best_schedule : value doit être >= 0")
        parsed.append((s, e, v, idx))
    parsed.sort(key=lambda t: t[1])
    n = len(parsed)
    ends = [t[1] for t in parsed]
    dp = [0] * (n + 1)
    take = [0] * (n + 1)
    for i in range(1, n + 1):
        s, e, v, idx = parsed[i - 1]
        p = bisect.bisect_right(ends, s)
        without = dp[i - 1]
        with_it = dp[p] + v
        if with_it > without:
            dp[i] = with_it
            take[i] = 1
        else:
            dp[i] = without
    chosen = []
    i = n
    while i > 0:
        if take[i]:
            chosen.append(parsed[i - 1][3])
            i = bisect.bisect_right(ends, parsed[i - 1][0])
        else:
            i -= 1
    chosen.sort()
    return dp[n], chosen
