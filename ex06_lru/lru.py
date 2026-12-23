"""ex06 — voir SPEC.md."""

from collections import OrderedDict


def _check_capacity(capacity):
    if isinstance(capacity, bool) or not isinstance(capacity, int):
        raise ValueError(f"capacity doit être un int, pas {type(capacity).__name__!r}")
    if capacity < 1:
        raise ValueError(f"capacity doit être >= 1, pas {capacity}")
    return capacity


class LRUCache:
    def __init__(self, capacity, on_evict=None):
        self._capacity = _check_capacity(capacity)
        self._on_evict = on_evict
        self._data = OrderedDict()
        self._hits = 0
        self._misses = 0
        self._evictions = 0

    def get(self, key, default=None):
        if key in self._data:
            self._hits += 1
            self._data.move_to_end(key)
            return self._data[key]
        self._misses += 1
        return default

    def put(self, key, value):
        if key in self._data:
            self._data[key] = value
            self._data.move_to_end(key)
        else:
            self._data[key] = value
            if len(self._data) > self._capacity:
                self._evict_one()

    def delete(self, key):
        if key in self._data:
            del self._data[key]
            return True
        return False

    def peek(self, key, default=None):
        return self._data.get(key, default)

    def resize(self, capacity):
        self._capacity = _check_capacity(capacity)
        while len(self._data) > self._capacity:
            self._evict_one()

    def stats(self):
        return {
            "hits": self._hits,
            "misses": self._misses,
            "evictions": self._evictions,
        }

    def keys(self):
        return list(self._data.keys())

    def __len__(self):
        return len(self._data)

    def __contains__(self, key):
        return key in self._data

    def _evict_one(self):
        key, value = self._data.popitem(last=False)
        self._evictions += 1
        if self._on_evict is not None:
            self._on_evict(key, value)
