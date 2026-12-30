"""Small persistent caches for pure geometry and segmentation computations."""

from contextlib import suppress
from functools import lru_cache
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path

from .metrics import record_cache


@lru_cache(maxsize=1)
def revision():
    # Include helpers as well as the top-level calculation that joblib would inspect.
    digest = sha256()
    for module in ("camera", "photo", "survey", "dsl", "curves"):
        digest.update(Path(__file__).with_name(module + ".py").read_bytes())
    for package in ("numpy", "scipy", "shapely", "pillow"):
        digest.update(version(package).encode())
    return digest.hexdigest()


def _calculate(name, inputs, code, compute):
    return compute()


@lru_cache(maxsize=3)
def _store(directory, budget):
    from joblib import Memory

    memory = Memory(directory, verbose=0)
    memory.reduce_size(bytes_limit=budget)
    return memory, memory.cache(_calculate, ignore=["compute"])


def cached(root, name, inputs, compute, *, budget="64M"):
    """Key a calculation by the numeric inputs it uses, excluding the owning photo objects."""
    try:
        memory, fn = _store(
            root / name if name in {"masks", "features"} else root / "geometry", budget
        )
    except (ImportError, OSError):
        return compute()
    args = (name, inputs, revision(), compute)
    hit = fn.check_call_in_cache(*args)
    record_cache(name, hit)
    result = fn(*args)
    if not hit:
        with suppress(OSError):  # A full or read-only cache must not lose a computed result.
            memory.reduce_size(bytes_limit=budget)
    return result
