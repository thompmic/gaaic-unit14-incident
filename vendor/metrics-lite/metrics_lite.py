"""metrics-lite 2.3.0 - a tiny counter library.

Vendored because it has no dependencies of its own and the API is three functions.
"""
__version__ = "2.3.0"

_COUNTS: dict[str, int] = {}


def count(name: str, n: int = 1) -> None:
    _COUNTS[name] = _COUNTS.get(name, 0) + n


def get(name: str) -> int:
    return _COUNTS.get(name, 0)


def dump() -> dict[str, int]:
    return dict(_COUNTS)
