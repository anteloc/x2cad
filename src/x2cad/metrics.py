"""Per-run cache counters for draw diagnostics, including optional modules."""

from collections import Counter
from contextlib import contextmanager
from contextvars import ContextVar

_current = ContextVar("drawing_caches", default=None)


@contextmanager
def measure_caches():
    counts = Counter()
    token = _current.set(counts)
    try:
        yield counts
    finally:
        _current.reset(token)


def record_cache(name, hit):
    counts = _current.get()
    if counts is not None:
        counts[name + ("_hits" if hit else "_misses")] += 1
