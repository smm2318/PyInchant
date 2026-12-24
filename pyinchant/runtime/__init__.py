"""PyInchant runtime interface.

The Python package interface is for PyInchant's implementation and tooling.
Programs executed as .pyi files receive runtime built-ins automatically and
do not need to import this package.
"""

from pyinchant.runtime.native import native_available, native_backend, sum_ints
from pyinchant.runtime.namespace import build_namespace, execute_source

__all__ = [
    "build_namespace",
    "execute_source",
    "native_available",
    "native_backend",
    "sum_ints",
]
