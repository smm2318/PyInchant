"""PyInchant runtime interface.

This package is an implementation interface. Executed .pyi programs receive
runtime built-ins automatically and do not need to import this package.
"""

from pyinchant.runtime import pjson, mathx
from pyinchant.runtime.native import (
    dot_product,
    matrix_add,
    matrix_determinant,
    matrix_multiply,
    matrix_transpose,
    native_available,
    native_backend,
    sum_ints,
    vector_mean,
    vector_variance,
)
from pyinchant.runtime.namespace import build_namespace, execute_source

__all__ = [
    "build_namespace",
    "dot_product",
    "execute_source",
    "matrix_add",
    "matrix_determinant",
    "matrix_multiply",
    "matrix_transpose",
    "mathx",
    "native_available",
    "native_backend",
    "pjson",
    "sum_ints",
    "vector_mean",
    "vector_variance",
]
