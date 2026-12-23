"""ex03 — voir SPEC.md."""

_APOSTROPHES = ("'", "’")


def _iter_words(text):
    i = 0
    n = len(text)
    while i < n:
        if not text[i].isalpha():
            i += 1
            continue
        j = i
        while j < n and text[j].isalpha():
            j += 1
        # apostrophes incluses seulement si elles sont entre deux lettres
        while j + 1 < n and text[j] in _APOSTROPHES and text[j + 1].isalpha():
            j += 2
            while j < n and text[j].isalpha():
                j += 1
        yield text[i:j]
        i = j


def top_words(text, k):
    if not isinstance(text, str):
        raise ValueError(f"text doit être une str, pas {type(text).__name__!r}")
    if isinstance(k, bool) or not isinstance(k, int):
        raise ValueError(f"k doit être un int, pas {type(k).__name__!r}")
    if k <= 0:
        return []
    counts = {}
    for raw in _iter_words(text):
        word = raw.lower().replace("’", "'")
        counts[word] = counts.get(word, 0) + 1
    ordered = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    return ordered[:k]
