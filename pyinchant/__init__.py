"""Public one-import interface for PyInchant.

For ordinary .py files, users can write only::

    import pyinchant

    print(pyinchant.gcd(84, 30))
    print(pyinchant.math.sqrt(144))
    print(pyinchant.pjson.dumps({"ready": True}))

The .pyi runtime continues to inject these capabilities automatically, so it
requires no import statement at all.
"""
from __future__ import annotations

import json as json
import math as math
from types import SimpleNamespace

__version__ = "0.1.0.dev0"

# Grouped capability namespaces.
from pyinchant.runtime import mathx as mathx
from pyinchant.runtime import pjson as pjson
from pyinchant.runtime import performance as performance
from pyinchant.runtime.performance import *  # noqa: F403
from pyinchant.runtime.performance import __all__ as _performance_exports
from pyinchant.runtime.native import (
    dot_product,
    matrix_add,
    matrix_determinant,
    matrix_multiply,
    matrix_transpose,
    native_available,
    native_backend,
    sum_ints,
    sum_reals,
    dot_product_reals,
    vector_mean,
    vector_variance,
)

# Flat mathematical API: pyinchant.gcd(...), pyinchant.mean(...), etc.
from pyinchant.runtime.mathx import *  # noqa: F403
from pyinchant.runtime.mathx import __all__ as _mathx_exports

# Keep implementation details behind one compact namespace.
native = SimpleNamespace(
    available=native_available,
    backend=native_backend,
    sum_ints=sum_ints,
    sum_reals=sum_reals,
    dot_product_reals=dot_product_reals,
    dot_product=dot_product,
    vector_mean=vector_mean,
    vector_variance=vector_variance,
    matrix_add=matrix_add,
    matrix_determinant=matrix_determinant,
    matrix_multiply=matrix_multiply,
    matrix_transpose=matrix_transpose,
)

# Advanced runtime access is available when needed, without another import.
from pyinchant.runtime.namespace import build_namespace, execute_source

__all__ = sorted(
    set(_mathx_exports)
    | set(_performance_exports)
    | {
        "__version__",
        "build_namespace",
        "dot_product",
        "execute_source",
        "json",
        "math",
        "mathx",
        "matrix_add",
        "matrix_determinant",
        "matrix_multiply",
        "matrix_transpose",
        "native",
        "native_available",
        "native_backend",
        "pjson",
        "performance",
        "sum_ints",
        "sum_reals",
        "dot_product_reals",
        "vector_mean",
        "vector_variance",
    }
)
