"""Python-facing interface for PyInchant's optional native engine."""

from __future__ import annotations

try:
    from pyinchant import _native
except ImportError:
    _native = None


def native_available() -> bool:
    """Return whether the compiled C++ extension is available."""
    return _native is not None


def native_backend() -> str:
    """Return the active backend name."""
    return "c++" if native_available() else "python"


def sum_ints(values) -> int:
    """Sum integers, using C++ when available and Python otherwise.

    The native implementation uses signed 64-bit integers. Values outside
    that range transparently use Python's arbitrary-precision integer sum.
    """
    items = list(values)
    if any(not isinstance(value, int) for value in items):
        raise TypeError("sum_ints only accepts integers")

    if _native is not None and all(-(2**63) <= value < 2**63 for value in items):
        try:
            return _native.sum_ints(items)
        except OverflowError:
            # Preserve Python's arbitrary-precision integer behavior.
            pass

    return sum(items)


__all__ = ["native_available", "native_backend", "sum_ints"]
