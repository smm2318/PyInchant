"""Python-facing interface for PyInchant's optional native engine."""

from __future__ import annotations

try:
    from pyinchant import _native
except ImportError:
    _native = None


_INT64_MIN = -(2**63)
_INT64_MAX = 2**63 - 1


def native_available() -> bool:
    """Return whether the compiled C++ extension is available."""
    return _native is not None


def native_backend() -> str:
    """Return the active backend name."""
    return "c++" if native_available() else "python"


def _integer_values(values, argument_name: str) -> list[int]:
    items = list(values)
    if any(not isinstance(value, int) for value in items):
        raise TypeError(f"{argument_name} only accepts integers")
    return items


def _fits_int64(values: list[int]) -> bool:
    return all(_INT64_MIN <= value <= _INT64_MAX for value in values)


def sum_ints(values) -> int:
    """Sum integers, using C++ when available and Python otherwise."""
    items = _integer_values(values, "sum_ints")
    if _native is not None and _fits_int64(items):
        try:
            return _native.sum_ints(items)
        except OverflowError:
            pass
    return sum(items)


def dot_product(left, right) -> int:
    """Return the integer dot product, preserving Python's big-int semantics."""
    left_values = _integer_values(left, "dot_product")
    right_values = _integer_values(right, "dot_product")

    if len(left_values) != len(right_values):
        raise ValueError("dot_product inputs must have equal lengths")

    if _native is not None and _fits_int64(left_values) and _fits_int64(right_values):
        try:
            return _native.dot_product(left_values, right_values)
        except OverflowError:
            pass

    return sum(a * b for a, b in zip(left_values, right_values))


__all__ = [
    "native_available",
    "native_backend",
    "sum_ints",
    "dot_product",
]
