"""ex11 — voir SPEC.md."""


def justify(text, width):
    if isinstance(width, bool) or not isinstance(width, int):
        raise ValueError(f"width doit être un int ≥ 1, pas {width!r}")
    if width < 1:
        raise ValueError(f"width doit être ≥ 1, pas {width!r}")
    if not isinstance(text, str):
        raise ValueError(f"text doit être une str, pas {type(text).__name__!r}")

    # paragraphes : runs de lignes non vides (ligne vide = seulement des blancs)
    paras = []
    current = []
    for line in text.split("\n"):
        if line.strip() == "":
            if current:
                paras.append(current)
                current = []
        else:
            current.append(line)
    if current:
        paras.append(current)
    if not paras:
        return []

    result = []
    for pi, para in enumerate(paras):
        words = []
        for line in para:
            words.extend(line.split())
        # découpe des mots plus longs que width
        sw = []
        for w in words:
            if len(w) <= width:
                sw.append(w)
            else:
                for k in range(0, len(w), width):
                    sw.append(w[k : k + width])
        # remplissage glouton
        starts = [0]
        i = 0
        n = len(sw)
        while i < n:
            total = 0
            j = i
            while j < n:
                add = len(sw[j]) if total == 0 else len(sw[j]) + 1
                if total + add > width:
                    break
                total += add
                j += 1
            starts.append(j)
            i = j
        for li in range(len(starts) - 1):
            ws = sw[starts[li] : starts[li + 1]]
            if li == len(starts) - 2:
                result.append(" ".join(ws))
                continue
            spaces = width - sum(len(w) for w in ws)
            if len(ws) == 1:
                result.append(ws[0] + " " * spaces)
                continue
            gaps = len(ws) - 1
            base, extra = divmod(spaces, gaps)
            parts = []
            for gi, w in enumerate(ws):
                if gi:
                    parts.append(" " * (base + (1 if gi <= extra else 0)))
                parts.append(w)
            result.append("".join(parts))
        if pi < len(paras) - 1:
            result.append("")
    return result
