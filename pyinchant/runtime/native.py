"""Python-facing interface for PyInchant's optional native engine."""

from __future__ import annotations

import math

try:
    from pyinchant import _native
except ImportError:
    _native = None


_INT64_MIN = -(2**63)
_INT64_MAX = 2**63 - 1



def gcd_ints(left: int, right: int) -> int:
    """Greatest common divisor with an optional C++ int64 fast path."""
    if not isinstance(left, int) or isinstance(left, bool) or not isinstance(right, int) or isinstance(right, bool):
        raise TypeError("gcd_ints accepts integers only")
    if _native is not None and _INT64_MIN <= left <= _INT64_MAX and _INT64_MIN <= right <= _INT64_MAX:
        return _native.gcd_ints(left, right)
    return math.gcd(left, right)


def is_prime_fast(value: int) -> bool:
    """Primality test with an optional C++ int64 fast path."""
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError("is_prime requires an integer")
    if _native is not None and _INT64_MIN <= value <= _INT64_MAX:
        return _native.is_prime(value)
    if value < 2:
        return False
    if value in (2, 3):
        return True
    if value % 2 == 0 or value % 3 == 0:
        return False
    divisor = 5
    while divisor <= value // divisor:
        if value % divisor == 0 or value % (divisor + 2) == 0:
            return False
        divisor += 6
    return True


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


def _matrix_values(matrix, argument_name: str) -> list[list[int]]:
    rows = [list(row) for row in matrix]
    if not rows or not rows[0]:
        raise ValueError(f"{argument_name} must be a non-empty matrix")
    columns = len(rows[0])
    if any(len(row) != columns for row in rows):
        raise ValueError(f"{argument_name} must be rectangular")
    for row in rows:
        if any(not isinstance(value, int) for value in row):
            raise TypeError(f"{argument_name} only accepts integers")
    return rows


def _matrix_fits_int64(matrix: list[list[int]]) -> bool:
    return all(_fits_int64(row) for row in matrix)



def _real_values(values, argument_name: str) -> list[float]:
    items = list(values)
    if not items:
        raise ValueError(f"{argument_name} requires at least one value")
    if any(isinstance(value, bool) or not isinstance(value, (int, float)) for value in items):
        raise TypeError(f"{argument_name} only accepts real numbers")
    try:
        converted = [float(value) for value in items]
    except OverflowError as error:
        raise OverflowError(f"{argument_name} values must fit in a finite float") from error
    if any(not math.isfinite(value) for value in converted):
        raise ValueError(f"{argument_name} requires finite numbers")
    return converted


def sum_reals(values) -> float:
    """Sum finite real values using C++ when available and math.fsum otherwise."""
    items = _real_values(values, "sum_reals")
    if _native is not None:
        try:
            return _native.sum_reals(items)
        except OverflowError:
            pass
    return math.fsum(items)


def dot_product_reals(left, right) -> float:
    """Compute a finite real-vector dot product with a native compensated path."""
    left_values = _real_values(left, "dot_product_reals")
    right_values = _real_values(right, "dot_product_reals")
    if len(left_values) != len(right_values):
        raise ValueError("dot_product_reals inputs must have equal lengths")
    if _native is not None:
        try:
            return _native.dot_product_reals(left_values, right_values)
        except OverflowError:
            pass
    return math.fsum(a * b for a, b in zip(left_values, right_values))


def vector_mean(values) -> float:
    """Return the arithmetic mean of a non-empty iterable of finite real numbers."""
    items = _real_values(values, "vector_mean")
    if _native is not None:
        return _native.vector_mean(items)
    return math.fsum(items) / len(items)


def vector_variance(values) -> float:
    """Return population variance using a numerically stable one-pass algorithm."""
    items = _real_values(values, "vector_variance")
    if _native is not None:
        return _native.vector_variance(items)
    mean = math.fsum(items) / len(items)
    return math.fsum((value - mean) ** 2 for value in items) / len(items)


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



def matrix_determinant(matrix) -> int:
    """Return the exact determinant of a square integer matrix."""
    values = _matrix_values(matrix, "matrix")
    size = len(values)
    if len(values[0]) != size:
        raise ValueError("matrix_determinant requires a square matrix")
    if _native is not None and _matrix_fits_int64(values):
        try:
            return _native.matrix_determinant(values)
        except OverflowError:
            pass
    if size == 1:
        return values[0][0]

    # Fraction-free Bareiss elimination keeps every intermediate exact.
    work = [row[:] for row in values]
    previous_pivot = 1
    sign = 1
    for pivot_index in range(size - 1):
        pivot_row = next(
            (row for row in range(pivot_index, size) if work[row][pivot_index] != 0),
            None,
        )
        if pivot_row is None:
            return 0
        if pivot_row != pivot_index:
            work[pivot_index], work[pivot_row] = work[pivot_row], work[pivot_index]
            sign = -sign
        pivot = work[pivot_index][pivot_index]
        for row in range(pivot_index + 1, size):
            for column in range(pivot_index + 1, size):
                numerator = (
                    work[row][column] * pivot
                    - work[row][pivot_index] * work[pivot_index][column]
                )
                work[row][column] = numerator // previous_pivot
            work[row][pivot_index] = 0
        previous_pivot = pivot
    return sign * work[-1][-1]


def matrix_add(left, right) -> list[list[int]]:
    """Add equal-shaped integer matrices."""
    left_values = _matrix_values(left, "left matrix")
    right_values = _matrix_values(right, "right matrix")
    if len(left_values) != len(right_values) or len(left_values[0]) != len(right_values[0]):
        raise ValueError("matrix_add requires matrices with identical shapes")
    if _native is not None and _matrix_fits_int64(left_values) and _matrix_fits_int64(right_values):
        try:
            return _native.matrix_add(left_values, right_values)
        except OverflowError:
            pass
    return [
        [a + b for a, b in zip(left_row, right_row)]
        for left_row, right_row in zip(left_values, right_values)
    ]


def matrix_transpose(matrix) -> list[list[int]]:
    """Return the transpose of a non-empty integer matrix."""
    values = _matrix_values(matrix, "matrix")
    if _native is not None and _matrix_fits_int64(values):
        return _native.matrix_transpose(values)
    return [list(column) for column in zip(*values)]


def matrix_multiply(left, right) -> list[list[int]]:
    """Multiply compatible integer matrices."""
    left_values = _matrix_values(left, "left matrix")
    right_values = _matrix_values(right, "right matrix")
    if len(left_values[0]) != len(right_values):
        raise ValueError("matrix_multiply requires left columns to equal right rows")
    if _native is not None and _matrix_fits_int64(left_values) and _matrix_fits_int64(right_values):
        try:
            return _native.matrix_multiply(left_values, right_values)
        except OverflowError:
            pass
    columns = list(zip(*right_values))
    return [
        [sum(a * b for a, b in zip(row, column)) for column in columns]
        for row in left_values
    ]


__all__ = [
    "gcd_ints",
    "is_prime_fast",
    "native_available",
    "native_backend",
    "sum_reals",
    "dot_product_reals",
    "vector_mean",
    "vector_variance",
    "sum_ints",
    "dot_product",
    "matrix_add",
    "matrix_determinant",
    "matrix_multiply",
    "matrix_transpose",
]
